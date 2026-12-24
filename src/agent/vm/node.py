"""Single-host VM scheduler. The controller owns all libvirt access and the ledger."""

from __future__ import annotations

import hashlib
import json
import logging
import sqlite3
import threading
import time
import uuid
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path

from .hypervisor import Backend, Machine, valid_image_id
from .resources import DEFAULT_RESOURCES, validate_docker, validate_resources


log = logging.getLogger(__name__)


class NodeError(RuntimeError):
    def __init__(self, code: str):
        super().__init__(code)
        self.code = code


@dataclass(frozen=True)
class NodeLimits:
    max_vms: int = 4
    max_sessions: int = 2
    max_pending: int = 8
    max_total_pending: int = 64
    queue_timeout: int = 300
    idle_seconds: int = 900
    lease_seconds: int = 90
    run_seconds: int = 1800
    cancel_grace: int = 60
    max_starting: int = 2

    def __post_init__(self):
        if any(type(n) is not int or n < 1 for n in vars(self).values()):
            raise ValueError("All VM limits must be positive integers")


@dataclass(frozen=True)
class Lease:
    user_id: str
    session_id: str
    run_id: str
    vm_id: str
    generation: int
    cid: int
    expires_at: float


_SCHEMA = """
CREATE TABLE IF NOT EXISTS vms (
    user_id TEXT PRIMARY KEY, vm_id TEXT UNIQUE NOT NULL,
    status TEXT NOT NULL, generation INTEGER NOT NULL DEFAULT 0,
    cid INTEGER UNIQUE, last_used REAL NOT NULL,
    vcpus INTEGER, memory_mib INTEGER, data_gib INTEGER, image TEXT
);
CREATE TABLE IF NOT EXISTS jobs (
    seq INTEGER PRIMARY KEY AUTOINCREMENT, run_id TEXT NOT NULL UNIQUE,
    user_id TEXT NOT NULL REFERENCES vms(user_id), session_id TEXT NOT NULL,
    status TEXT NOT NULL, deadline REAL NOT NULL, heartbeat REAL,
    generation INTEGER, resources TEXT, image TEXT
);
CREATE UNIQUE INDEX IF NOT EXISTS single_session ON jobs(user_id,session_id)
    WHERE status IN ('queued','running','cancelling');
CREATE INDEX IF NOT EXISTS job_queue ON jobs(status,user_id,seq);
"""


def _machine(vm) -> Machine:
    size = {key: vm[key] for key in DEFAULT_RESOURCES} if vm["vcpus"] is not None else {}
    return Machine(vm["vm_id"], vm["generation"], vm["cid"],
                   hashlib.sha256(vm["user_id"].encode()).hexdigest(), image=vm["image"],
                   docker=json.loads(vm["docker"]) if vm["docker"] else None,
                   gpu_groups=tuple(json.loads(vm["gpu_groups"] or "[]")), **size)


class VMNode:
    """Thread-safe blocking API. Call reap periodically and close on shutdown.

    Only admissions and lease transitions run under the condition lock. Slow
    hypervisor operations run outside it, guarded by durable VM states.
    """

    def __init__(self, state_dir: str | Path, backend: Backend, limits: NodeLimits = NodeLimits(),
                 *, resource_caps: dict | None = None, clock=time.time):
        self.resources = validate_resources(getattr(backend, "resources", DEFAULT_RESOURCES))
        self.resource_caps = validate_resources(self.resources if resource_caps is None else resource_caps)
        if any(self.resource_caps[k] < v for k, v in self.resources.items()):
            raise ValueError("Resource caps must accommodate the node defaults")
        state = Path(state_dir)
        state.mkdir(parents=True, exist_ok=True, mode=0o700)
        self.backend, self.limits, self.clock = backend, limits, clock
        self._recycle_after_run = getattr(backend, "recycle_after_run", lambda machine: False)
        self._cv = threading.Condition()
        self._waiting: set[str] = set()
        self._closed = False
        # A second service process must never recover/fence the live scheduler's guests.
        self._owner = sqlite3.connect(state / "owner.lock", timeout=0, check_same_thread=False)
        try:
            self._owner.execute("BEGIN EXCLUSIVE")
        except sqlite3.OperationalError as exc:
            self._owner.close()
            raise NodeError("conflict") from exc
        self._db = sqlite3.connect(state / "node.sqlite3", check_same_thread=False)
        self._db.row_factory = sqlite3.Row
        try:
            self._db.execute("PRAGMA foreign_keys=ON")
            self._db.executescript(_SCHEMA)
            with self._db:
                for table, additions in (
                    ("vms", {**dict.fromkeys(DEFAULT_RESOURCES, "INTEGER"), "image": "TEXT",
                             "docker": "TEXT", "gpu_groups": "TEXT"}),
                    ("jobs", {"resources": "TEXT", "image": "TEXT", "docker": "TEXT"}),
                ):
                    columns = {row["name"] for row in self._db.execute(f"PRAGMA table_info({table})")}
                    for name, kind in additions.items():
                        if name not in columns:
                            self._db.execute(f"ALTER TABLE {table} ADD COLUMN {name} {kind}")
            self._recover()
            self._restore_volume_sizes()
        except BaseException:
            self._db.close()
            self._owner.close()
            raise

    def _restore_volume_sizes(self):
        # Pre-sizing ledgers did not record the original disk defaults. Read
        # legacy volume metadata once, then require the recorded size on every boot.
        rows = self._db.execute("""SELECT * FROM vms WHERE generation>0 AND data_gib IS NULL
                                  AND status='stopped'""").fetchall()
        for vm in rows:
            try:
                size = self.backend.volume_gib(_machine(vm))
            except (OSError, RuntimeError, ValueError):
                log.warning("Cannot verify legacy volume for VM %s", vm["vm_id"])
                continue
            with self._db:
                self._db.execute("UPDATE vms SET data_gib=? WHERE vm_id=?", (size, vm["vm_id"]))

    def _recover(self):
        # Queued entries retain their sequence and deadline until the authenticated
        # caller reconnects. Never replay a dispatched run after a crash.
        known = self._db.execute("SELECT * FROM vms WHERE status!='stopped'").fetchall()
        self.backend.verify_inventory([_machine(vm) for vm in known])
        for vm in known:
            self._shutdown(_machine(vm))
        with self._db:
            self._expire()

    def _vm(self, user):
        return self._db.execute("SELECT * FROM vms WHERE user_id=?", (user,)).fetchone()

    def _job(self, user, run):
        return self._db.execute("SELECT * FROM jobs WHERE user_id=? AND run_id=?", (user, run)).fetchone()

    def _expire(self):
        now = self.clock()
        self._db.execute("UPDATE jobs SET status='timeout' WHERE status='queued' AND deadline<=?", (now,))
        self._db.execute("""UPDATE jobs SET status='cancelling',deadline=?
                           WHERE status='running' AND (heartbeat<=? OR deadline<=?)""",
                         (now + self.limits.cancel_grace, now, now))

    def _enqueue(self, user, session, run, resources, image, docker=None):
        if not all(isinstance(s, str) and s.strip() and len(s) <= 256 and "\x00" not in s
                   for s in (user, session, run)):
            raise NodeError("invalid")
        db = self._db
        existing = db.execute("SELECT * FROM jobs WHERE run_id=?", (run,)).fetchone()
        if existing:
            if (existing["status"] == "queued" and existing["user_id"] == user
                    and existing["session_id"] == session and existing["resources"] == resources
                    and existing["image"] == image and existing["docker"] == docker and run not in self._waiting):
                return
            raise NodeError("conflict")
        if db.execute("""SELECT 1 FROM jobs WHERE user_id=? AND session_id=?
                         AND status IN ('queued','running','cancelling')""", (user, session)).fetchone():
            raise NodeError("conflict")
        total, own = db.execute("""SELECT count(*),count(*) FILTER (WHERE user_id=?)
                                  FROM jobs WHERE status='queued'""", (user,)).fetchone()
        if total >= self.limits.max_total_pending or own >= self.limits.max_pending:
            raise NodeError("queue_full")
        now = self.clock()
        db.execute("""INSERT OR IGNORE INTO vms(user_id,vm_id,status,last_used)
                      VALUES(?,?,'stopped',?)""", (user, str(uuid.uuid4()), now))
        db.execute("""INSERT INTO jobs(user_id,session_id,run_id,status,deadline,resources,image,docker)
                      VALUES(?,?,?,'queued',?,?,?,?)""",
                   (user, session, run, now + self.limits.queue_timeout, resources, image, docker))

    def _reserve(self, user, session, run, requested):
        """Return a lease or reserve one lifecycle operation for this thread."""
        db, now = self._db, self.clock()
        job = self._job(user, run)
        if job["status"] != "queued":
            raise NodeError(job["status"])
        vm = self._vm(user)
        if vm["status"] == "quarantined":
            raise NodeError("unavailable")
        if vm["status"] in ("starting", "stopping"):
            return None
        waiting = [r for r in db.execute("""SELECT j.seq,j.user_id,j.run_id,v.status FROM jobs j
                    JOIN vms v USING(user_id) WHERE j.status='queued' ORDER BY j.seq""")
                   if r["run_id"] in self._waiting]
        # Per-user FIFO, skipping unattached records from a previous daemon.
        if next(r["run_id"] for r in waiting if r["user_id"] == user) != run:
            return None
        if vm["status"] == "running":
            # Drain busy guests when an earlier user is waiting for the last slot.
            if (waiting[0]["status"] == "stopped"
                    and db.execute("SELECT count(*) FROM vms WHERE status!='stopped'").fetchone()[0]
                    >= self.limits.max_vms):
                return None
            active = db.execute("""SELECT count(*) FROM jobs WHERE user_id=?
                                   AND status IN ('running','cancelling')""", (user,)).fetchone()[0]
            if (vm["image"] != job["image"] or vm["docker"] != job["docker"]
                    or any(vm[key] != requested[key] for key in ("vcpus", "memory_mib"))):
                # A change of image or compute resources drains prior sessions.
                # Later sessions cannot bypass it (the FIFO check above).
                if active:
                    return None
                self._mark_stopping(vm)
                return ("stop", _machine(vm))
            if active >= self.limits.max_sessions or (active and self._recycle_after_run(_machine(vm))):
                return None
            deadline = now + self.limits.run_seconds
            db.execute("""UPDATE jobs SET status='running',generation=?,heartbeat=?,deadline=?
                          WHERE run_id=?""", (vm["generation"], now + self.limits.lease_seconds, deadline, run))
            return Lease(user, session, run, vm["vm_id"], vm["generation"], vm["cid"], deadline)

        if next(r["run_id"] for r in waiting if r["status"] == "stopped") != run:
            return None
        if vm["generation"] and vm["data_gib"] is None:
            raise NodeError("unavailable")
        busy = db.execute("SELECT * FROM vms WHERE status!='stopped' ORDER BY last_used").fetchall()
        if sum(m["status"] == "starting" for m in busy) >= self.limits.max_starting:
            return None
        # Reserve whole devices under the same ledger lock as VM admission.
        # Quarantined, starting and stopping machines still hold their GPUs.
        count = json.loads(job["docker"])["gpu_count"] if job["docker"] else 0
        held = {i for m in busy for i in json.loads(m["gpu_groups"] or "[]")}
        groups = [i for i in getattr(self.backend, "gpu_groups", ()) if i not in held][:count]
        if len(busy) >= self.limits.max_vms or len(groups) < count:
            # Capacity pressure may evict a warm but unused guest before idle timeout.
            if any(m["status"] == "stopping" for m in busy):
                return None
            older = {r["user_id"] for r in waiting if r["seq"] < job["seq"]}
            for candidate in busy:
                if len(groups) < count and not json.loads(candidate["gpu_groups"] or "[]"):
                    continue
                if (candidate["status"] == "running" and candidate["user_id"] not in older
                        and not self._busy(candidate["user_id"], active_only=True)):
                    self._mark_stopping(candidate)
                    return ("stop", _machine(candidate))
            return None
        # Never reuse a prior CID on this ledger, including after a daemon restart.
        cid = db.execute("SELECT coalesce(max(cid), 2)+1 FROM vms").fetchone()[0]
        if cid >= 2**32 - 1:
            raise NodeError("unavailable")
        # Never resize existing data volumes, even if the configured defaults change.
        db.execute("""UPDATE vms SET status='starting',generation=generation+1,cid=?,
                      vcpus=?,memory_mib=?,data_gib=coalesce(data_gib,?),image=?,docker=?,gpu_groups=? WHERE user_id=?""",
                   (cid, requested["vcpus"], requested["memory_mib"], requested["data_gib"], job["image"],
                    job["docker"], json.dumps(groups), user))
        return ("start", _machine(self._vm(user)))

    def acquire(self, user_id: str, session_id: str, run_id: str, cancelled=None, resources=None,
                image: str | None = None, docker=None) -> Lease:
        # Only the trusted controller resolves an archive to a pinned local image.
        if image is not None and (not valid_image_id(image) or not callable(getattr(self.backend, "resolve_image", None))):
            raise NodeError("image")
        try:
            requested = self.resources if resources is None else validate_resources(resources)
            caps = getattr(self.backend, "docker_capabilities", None)
            if caps is not None:
                docker = validate_docker(caps["defaults"] if docker is None else docker, caps)
            elif docker is not None:
                raise NodeError("runtime")
        except ValueError as exc:
            raise NodeError("resources") from exc
        if any(value > self.resource_caps[key] for key, value in requested.items()):
            raise NodeError("resources")
        with self._cv:
            if self._closed:
                raise NodeError("closed")
            with self._db:
                self._expire()
            with self._db:
                self._enqueue(user_id, session_id, run_id,
                              json.dumps(requested) if resources is not None else None, image,
                              json.dumps(docker) if docker is not None else None)
            self._waiting.add(run_id)
        try:
            while True:
                if cancelled and cancelled():
                    self.cancel(user_id, run_id)
                with self._cv:
                    if self._closed:
                        raise NodeError("closed")
                    with self._db:
                        self._expire()
                    with self._db:
                        operation = self._reserve(user_id, session_id, run_id, requested)
                        if isinstance(operation, Lease):
                            vm = _machine(self._vm(user_id))
                    if operation is None:
                        self._cv.wait(0.2)
                        continue
                if isinstance(operation, Lease):
                    # A warm VM can have powered off between two sessions.
                    if not self._alive(vm):
                        self.disconnect(operation)
                        raise NodeError("unavailable")
                    if not self.heartbeat(operation):
                        self.release(operation)
                        raise NodeError("cancelled")
                    return operation
                kind, machine = operation
                if kind == "start":
                    self._boot(machine)
                else:
                    self._shutdown(machine)
        finally:
            with self._cv:
                if not self._closed:
                    with self._db:
                        self._db.execute("""UPDATE jobs SET status='cancelled'
                            WHERE status='queued' AND run_id=?""", (run_id,))
                self._waiting.discard(run_id)
                self._cv.notify_all()

    def _boot(self, machine):
        try:
            self.backend.start(machine)
            if not self.backend.running(machine):
                raise RuntimeError("VM failed startup verification")
        except Exception as exc:
            log.exception("Failed to start VM %s", machine.vm_id)
            failure = "image" if isinstance(exc, NodeError) and exc.code == "image" else "unavailable"
            with self._cv, self._db:
                self._db.execute("""UPDATE jobs SET status=? WHERE status='queued'
                                  AND user_id=(SELECT user_id FROM vms WHERE vm_id=?)
                                  AND (? != 'image' OR image=?)""", (failure, machine.vm_id, failure, machine.image))
                self._db.execute("UPDATE vms SET status='stopping' WHERE vm_id=?", (machine.vm_id,))
            self._shutdown(machine)
            raise NodeError(failure) from exc
        with self._cv, self._db:
            self._db.execute("UPDATE vms SET status='running',last_used=? WHERE vm_id=?",
                             (self.clock(), machine.vm_id))
            self._cv.notify_all()

    def _alive(self, machine):
        try:
            return self.backend.running(machine)
        except Exception:
            log.exception("Unable to check VM %s", machine.vm_id)
            return False

    def _busy(self, user, *, active_only=False):
        return self._db.execute("""SELECT 1 FROM jobs WHERE user_id=?
                  AND (status IN ('running','cancelling') OR (status='queued' AND ?))""",
                  (user, not active_only)).fetchone() is not None

    def _owns(self, lease):
        vm = self._vm(lease.user_id)
        job = self._job(lease.user_id, lease.run_id)
        return (vm and job and vm["status"] == "running" and vm["vm_id"] == lease.vm_id
                and vm["cid"] == lease.cid and job["session_id"] == lease.session_id
                and vm["generation"] == job["generation"] == lease.generation
                and job["status"] in ("running", "cancelling"))

    def machine_for_lease(self, lease: Lease) -> Machine:
        with self._cv, self._db:
            self._expire()
            if not self._owns(lease) or self._job(lease.user_id, lease.run_id)["status"] != "running":
                raise NodeError("cancelled")
            return _machine(self._vm(lease.user_id))

    def heartbeat(self, lease: Lease) -> bool:
        with self._cv, self._db:
            self._expire()
            if not self._owns(lease):
                return False
            return bool(self._db.execute("""UPDATE jobs SET heartbeat=? WHERE run_id=?
                          AND status='running'""", (self.clock() + self.limits.lease_seconds, lease.run_id)).rowcount)

    def cancel(self, user_id: str, run_id: str) -> bool:
        with self._cv, self._db:
            job = self._job(user_id, run_id)
            if not job or job["status"] not in ("queued", "running", "cancelling"):
                return False
            if job["status"] != "cancelling":
                status = "cancelled" if job["status"] == "queued" else "cancelling"
                self._db.execute("UPDATE jobs SET status=?,deadline=? WHERE run_id=?",
                                 (status, self.clock() + self.limits.cancel_grace, run_id))
            self._cv.notify_all()
            return True

    def release(self, lease: Lease) -> bool:
        """Release the run after the guest is done and recycle it if required."""
        with self._cv, self._db:
            if not self._owns(lease):
                return False
            self._db.execute("""UPDATE jobs SET status=CASE status WHEN 'cancelling' THEN 'cancelled'
                               ELSE 'finished' END WHERE run_id=?""", (lease.run_id,))
            self._db.execute("UPDATE vms SET last_used=? WHERE vm_id=?", (self.clock(), lease.vm_id))
            vm = self._vm(lease.user_id)
            machine = _machine(vm)
            if self._recycle_after_run(machine):
                self._mark_stopping(vm)
            else:
                machine = None
            self._cv.notify_all()
        return machine is None or self._shutdown(machine)

    def _mark_stopping(self, vm):
        self._db.execute("UPDATE vms SET status='stopping' WHERE vm_id=?", (vm["vm_id"],))
        self._db.execute("""UPDATE jobs SET status='cancelling' WHERE user_id=?
                           AND status='running'""", (vm["user_id"],))

    def _shutdown(self, machine):
        try:
            self.backend.stop(machine)
            stopped = not self.backend.running(machine)
        except Exception:
            log.exception("Could not verify shutdown for VM %s", machine.vm_id)
            stopped = False
        with self._cv, self._db:
            if stopped:
                self._db.execute("""UPDATE jobs SET status='interrupted' WHERE status IN ('running','cancelling')
                                  AND user_id=(SELECT user_id FROM vms WHERE vm_id=?)""", (machine.vm_id,))
            self._db.execute("UPDATE vms SET status=? WHERE vm_id=?",
                             ("stopped" if stopped else "quarantined", machine.vm_id))
            self._cv.notify_all()
        return stopped

    def disconnect(self, lease: Lease) -> bool:
        """Unconfirmed cleanup makes the entire guest unsafe to reuse."""
        with self._cv, self._db:
            if not self._owns(lease):
                return False
            vm = self._vm(lease.user_id)
            self._mark_stopping(vm)
        return self._shutdown(_machine(vm))

    def stop(self, user_id: str) -> bool:
        with self._cv, self._db:
            vm = self._vm(user_id)
            if not vm:
                raise NodeError("not_found")
            if vm["status"] in ("starting", "stopping") or self._busy(user_id):
                raise NodeError("conflict")
            if vm["status"] == "stopped":
                return True
            self._mark_stopping(vm)
        if not self._shutdown(_machine(vm)):
            raise NodeError("unavailable")
        return True

    @contextmanager
    def snapshot(self, user_id, generation):
        """Fence admission, shutdown and reaping while a user's idle volume is read."""
        with self._cv, self._db:
            vm = self._vm(user_id)
            if not vm or not vm["generation"]:
                raise NodeError("not_found")
            status = vm["status"]
            if self._closed or vm["generation"] != generation or status not in ("running", "stopped") or self._busy(user_id):
                raise NodeError("conflict")
            session = self._db.execute("""SELECT session_id FROM jobs WHERE user_id=? AND status='finished'
                                       ORDER BY seq DESC LIMIT 1""", (user_id,)).fetchone()
            self._db.execute("UPDATE vms SET status='stopping' WHERE vm_id=?", (vm["vm_id"],))
        try:
            yield _machine(vm), session[0] if session else None
        finally:
            with self._cv, self._db:
                self._db.execute("UPDATE vms SET status=?,last_used=? WHERE vm_id=?",
                                 (status, self.clock(), vm["vm_id"]))
                self._cv.notify_all()

    def reap(self):
        with self._cv, self._db:
            self._expire()
            now = self.clock()
            targets = []
            check = []
            for vm in self._db.execute("SELECT * FROM vms WHERE status IN ('running','quarantined')").fetchall():
                user = vm["user_id"]
                overdue = self._db.execute("""SELECT 1 FROM jobs WHERE status='cancelling'
                                               AND deadline<=? AND user_id=?""", (now, user)).fetchone()
                idle = now - vm["last_used"] >= self.limits.idle_seconds and not self._busy(user)
                if vm["status"] == "quarantined" or overdue or idle:
                    self._mark_stopping(vm)
                    targets.append(_machine(vm))
                else:
                    check.append((user, _machine(vm)))
            self._cv.notify_all()
        for user, machine in check:
            if not self._alive(machine):
                with self._cv, self._db:
                    vm = self._vm(user)
                    if vm["status"] == "running" and _machine(vm) == machine:
                        self._mark_stopping(vm)
                        targets.append(machine)
        for machine in targets:
            self._shutdown(machine)

    def instances(self) -> list[dict]:
        with self._cv:
            result = []
            for vm in self._db.execute("SELECT * FROM vms ORDER BY last_used DESC"):
                sessions = [dict(row) for row in self._db.execute("""SELECT session_id,run_id,status FROM jobs
                          WHERE user_id=? AND status IN ('queued','running','cancelling') ORDER BY seq""",
                          (vm["user_id"],))]
                pending = sum(job["status"] == "queued" for job in sessions)
                result.append({**{key: vm[key] for key in ("user_id", "vm_id", "status", "generation", "last_used")},
                               "sessions": sessions, "pending": pending, "active_sessions": len(sessions) - pending})
                if vm["vcpus"] is not None:
                    result[-1]["resources"] = {key: vm[key] for key in DEFAULT_RESOURCES}
                if vm["docker"]:
                    result[-1]["docker"] = json.loads(vm["docker"])
            return result

    def close(self):
        with self._cv:
            if self._closed:
                return
            self._closed = True
            self._cv.notify_all()
            while self._waiting or self._db.execute("SELECT 1 FROM vms WHERE status IN ('starting','stopping')").fetchone():
                self._cv.wait(0.2)
            try:
                self._recover()
            finally:
                self._db.close()
                self._owner.close()
