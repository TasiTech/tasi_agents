"""Small, host-wide FIFO admission queue shared by API and delegated processes.

SQLite transactions enforce capacity, one active command per workspace, and
one Docker command per user's shared container. Code is never replayed after
a crash. Terminal results remain available for 24 hours.
"""
import json
import os
from pathlib import Path
import sqlite3
import time
from collections import Counter
from contextlib import contextmanager


TERMINAL = {"completed", "failed", "cancelled", "interrupted"}


def process_alive(pid: int) -> bool:
    if os.name == "nt":
        import ctypes
        from ctypes import wintypes
        kernel = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
        kernel.OpenProcess.restype = wintypes.HANDLE
        kernel.GetExitCodeProcess.argtypes = [wintypes.HANDLE, ctypes.POINTER(wintypes.DWORD)]
        kernel.CloseHandle.argtypes = [wintypes.HANDLE]
        handle = kernel.OpenProcess(0x1000, False, pid)
        if not handle:
            return ctypes.get_last_error() == 5
        try:
            code = wintypes.DWORD()
            return bool(kernel.GetExitCodeProcess(handle, ctypes.byref(code))) and code.value == 259
        finally:
            kernel.CloseHandle(handle)
    try:
        os.kill(pid, 0)
        return True
    except ProcessLookupError:
        return False
    except PermissionError:
        return True


class ExecutionQueue:
    def __init__(self, path: Path):
        self.path = path
        path.parent.mkdir(parents=True, exist_ok=True)
        with self.connect() as db:
            db.execute("PRAGMA journal_mode=WAL")
            db.execute("BEGIN IMMEDIATE")
            db.execute("""CREATE TABLE IF NOT EXISTS jobs (
                id TEXT PRIMARY KEY, user_id TEXT NOT NULL, workspace TEXT NOT NULL,
                owner TEXT NOT NULL, pid INTEGER NOT NULL, created REAL NOT NULL,
                started REAL, finished REAL, status TEXT NOT NULL, cancel INTEGER DEFAULT 0,
                result TEXT, container_id TEXT, process_id INTEGER, mode TEXT NOT NULL DEFAULT 'docker')""")
            if "mode" not in {row[1] for row in db.execute("PRAGMA table_info(jobs)")}:
                db.execute("ALTER TABLE jobs ADD COLUMN mode TEXT NOT NULL DEFAULT 'docker'")
            if "run_id" not in {row[1] for row in db.execute("PRAGMA table_info(jobs)")}:
                db.execute("ALTER TABLE jobs ADD COLUMN run_id TEXT NOT NULL DEFAULT ''")
            db.execute("CREATE INDEX IF NOT EXISTS jobs_status ON jobs(status, created)")
            db.execute("""CREATE TABLE IF NOT EXISTS workspaces (
                path TEXT PRIMARY KEY,scope TEXT NOT NULL,mode TEXT NOT NULL,user_id TEXT NOT NULL,last_used REAL NOT NULL)""")
            db.execute("""CREATE TABLE IF NOT EXISTS snapshots (
                workspace TEXT PRIMARY KEY, pid INTEGER NOT NULL, created REAL NOT NULL, user_id TEXT)""")
            if "user_id" not in {row[1] for row in db.execute("PRAGMA table_info(snapshots)")}:
                # Existing reservations only cover their original workspace.
                db.execute("ALTER TABLE snapshots ADD COLUMN user_id TEXT")

    @contextmanager
    def connect(self):
        connection = sqlite3.connect(self.path, timeout=15)
        try:
            with connection:
                yield connection
        finally:
            connection.close()

    def enqueue(self, job, workspace: Path, owner: str, settings, prepare=None):
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            pending = db.execute("SELECT count(*) FROM jobs WHERE status IN ('queued','running')").fetchone()[0]
            owned = db.execute("SELECT count(*) FROM jobs WHERE user_id=? AND status IN ('queued','running')", (job.user_id,)).fetchone()[0]
            if pending >= settings.max_pending_jobs or owned >= settings.max_pending_per_user:
                raise RuntimeError("Sandbox queue is full; retry later")
            if prepare:
                prepare()  # Serialized with expiry of the same temporary directory.
            db.execute("INSERT INTO jobs(id,user_id,workspace,owner,pid,created,status,mode,run_id) VALUES(?,?,?,?,?,?,?,?,?)",
                       (job.id, job.user_id, str(workspace), owner, os.getpid(), job.created, "queued", settings.mode,
                        job.context.run_id if job.context else ""))
            scope = (job.context.scope or settings.workspace_scope) if job.context else "user"
            db.execute("INSERT INTO workspaces VALUES(?,?,?,?,?) ON CONFLICT(path) DO UPDATE SET last_used=excluded.last_used,mode=excluded.mode",
                       (str(workspace), scope, settings.mode, job.user_id, time.time()))
            db.execute("DELETE FROM jobs WHERE finished < ?", (time.time() - 86400,))

    @staticmethod
    def _busy_resources(db, *, include_queued=False):
        """Return occupied paths, Docker owners and per-user job counts in this transaction."""
        workspaces = set()
        docker_users = set()
        counts = Counter()
        now = time.time()
        snapshots = db.execute("SELECT workspace,user_id,pid,created FROM snapshots").fetchall()
        for path, user, pid, created in snapshots:
            if now - created >= 3600 or not process_alive(pid):
                db.execute("DELETE FROM snapshots WHERE workspace=?", (path,))
                continue
            workspaces.add(path)
            if user is not None:
                docker_users.add(user)

        jobs = "SELECT workspace,user_id,mode FROM jobs WHERE status='running'"
        if include_queued:
            jobs += " OR status='queued'"
        for path, user, mode in db.execute(jobs):
            workspaces.add(path)
            counts[user] += 1
            if mode == "docker":
                docker_users.add(user)
        return workspaces, docker_users, counts

    def claim_next(self, owner: str, settings) -> str | None:
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            workspaces, docker_users, counts = self._busy_resources(db)
            if counts.total() >= settings.max_concurrent_jobs:
                return None
            # Skip blocked resources so the oldest eligible job wins across processes.
            candidates = db.execute("""SELECT id,user_id,workspace,owner,mode FROM jobs
                                     WHERE status='queued' AND cancel=0 ORDER BY created,id""")
            for candidate, user, workspace, candidate_owner, mode in candidates:
                if workspace in workspaces or (mode == "docker" and user in docker_users):
                    continue
                if counts[user] >= settings.max_concurrent_per_user:
                    continue
                if candidate_owner != owner:
                    return None
                db.execute("UPDATE jobs SET status='running',started=? WHERE id=?", (time.time(), candidate))
                return candidate
            return None

    @contextmanager
    def reserve_snapshot(self, workspace: Path, user_id: str | None = None):
        """Reserve this path and, when specified, the user's Docker instance."""
        path = str(workspace)
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            workspaces, docker_users, _ = self._busy_resources(db, include_queued=True)
            if path in workspaces or user_id in docker_users:
                raise ValueError("The sandbox workspace is in use. Wait for current tasks to finish.")
            created = time.time()
            db.execute("INSERT INTO snapshots(workspace,pid,created,user_id) VALUES(?,?,?,?)",
                       (path, os.getpid(), created, user_id))
        try:
            yield
        finally:
            with self.connect() as db:
                db.execute("DELETE FROM snapshots WHERE workspace=? AND created=?", (path, created))

    def pending(self, owner):
        with self.connect() as db:
            return db.execute("SELECT id,cancel,created FROM jobs WHERE owner=? AND status='queued'", (owner,)).fetchall()

    def get(self, user_id: str, job_id: str):
        with self.connect() as db:
            db.row_factory = sqlite3.Row
            row = db.execute("SELECT * FROM jobs WHERE id=? AND user_id=?", (job_id, user_id)).fetchone()
        if row is None:
            raise ValueError("Sandbox command not found")
        return dict(row)

    def update(self, job, *, finished=False):
        result = job.snapshot()
        with self.connect() as db:
            db.execute("UPDATE jobs SET status=?,result=?,finished=?,container_id=?,process_id=? WHERE id=?",
                       (result["status"], json.dumps(result), time.time() if finished else None,
                        job.container.id if job.container is not None else None,
                        job.process.pid if job.process is not None else None, job.id))
            if finished:
                db.execute("UPDATE workspaces SET last_used=? WHERE path=(SELECT workspace FROM jobs WHERE id=?)", (time.time(), job.id))

    def request_cancel(self, user_id: str, job_id: str):
        self.get(user_id, job_id)
        with self.connect() as db:
            db.execute("UPDATE jobs SET cancel=1 WHERE id=? AND user_id=?", (job_id, user_id))

    def active(self):
        with self.connect() as db:
            db.row_factory = sqlite3.Row
            return [dict(row) for row in db.execute("SELECT * FROM jobs WHERE status IN ('queued','running')")]

    def interrupt(self, row):
        result = json.loads(row["result"]) if row["result"] else {"id": row["id"], "mode": row["mode"], "returncode": None,
                  "stdout": "", "stderr": "", "artifacts": []}
        result.update(status="interrupted", error="Execution owner exited; command was not replayed")
        with self.connect() as db:
            db.execute("UPDATE jobs SET status='interrupted',finished=?,result=? WHERE id=? AND status IN ('queued','running')",
                       (time.time(), json.dumps(result), row["id"]))

    def counts(self):
        with self.connect() as db:
            return dict(db.execute("SELECT status,count(*) FROM jobs GROUP BY status"))

    def expire_temporary(self, cutoff, remove):
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            workspaces, docker_users, _ = self._busy_resources(db, include_queued=True)
            rows = db.execute("""SELECT path,mode,user_id FROM workspaces
                                WHERE scope='temporary' AND last_used<?""", (cutoff,)).fetchall()
            for path, mode, user in rows:
                if path in workspaces or (mode == "docker" and user in docker_users):
                    continue
                remove(Path(path), mode, user)
                db.execute("DELETE FROM workspaces WHERE path=?", (path,))
