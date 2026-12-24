"""Host-local durable event log. Live Python stacks are never replayed."""
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import sqlite3
import time
import uuid

from .models import RuntimeSettings
from src.common.conversation_projects import SCHEMA as PROJECT_SCHEMA
from .usage import SCHEMA as USAGE_SCHEMA, admit, prune_usage, utc_day
from . import audit, recovery

TERMINAL = {"completed", "failed", "cancelled", "interrupted"}


def encoded(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def fingerprint(value):
    return hashlib.sha256(encoded(value).encode()).hexdigest()


class RunConflict(ValueError):
    pass


class RunCapacity(RuntimeError):
    pass


class RunStore:
    def __init__(self, path: Path):
        self.path = path
        with self.connect() as db:
            db.execute("PRAGMA journal_mode=WAL")
            db.executescript("""
                CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY,value TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS cancelled_requests (user_id TEXT NOT NULL,request_id TEXT NOT NULL,created REAL NOT NULL,PRIMARY KEY(user_id,request_id));
                CREATE TABLE IF NOT EXISTS runs (
                    id TEXT PRIMARY KEY,user_id TEXT NOT NULL,session_id TEXT NOT NULL,agent_name TEXT NOT NULL,
                    request_id TEXT NOT NULL,digest TEXT NOT NULL,pid INTEGER NOT NULL,created REAL NOT NULL,
                    updated REAL NOT NULL,status TEXT NOT NULL,cancel INTEGER NOT NULL DEFAULT 0,
                    worker_done INTEGER NOT NULL DEFAULT 0,last_event INTEGER NOT NULL DEFAULT 0,
                    event_bytes INTEGER NOT NULL DEFAULT 0,error TEXT NOT NULL DEFAULT '',
                    UNIQUE(user_id,request_id));
                CREATE UNIQUE INDEX IF NOT EXISTS live_session ON runs(user_id,session_id)
                    WHERE worker_done=0;
                CREATE TABLE IF NOT EXISTS events (
                    run_id TEXT NOT NULL,seq INTEGER NOT NULL,payload TEXT NOT NULL,
                    PRIMARY KEY(run_id,seq));
                CREATE TABLE IF NOT EXISTS approvals (
                    id TEXT PRIMARY KEY,run_id TEXT NOT NULL,user_id TEXT NOT NULL,session_id TEXT NOT NULL,
                    tool TEXT NOT NULL,arguments TEXT NOT NULL,binding TEXT NOT NULL,pid INTEGER NOT NULL,
                    created REAL NOT NULL,expires REAL NOT NULL,status TEXT NOT NULL,decision TEXT NOT NULL DEFAULT '');
                CREATE INDEX IF NOT EXISTS pending_approvals ON approvals(user_id,session_id,status);
                CREATE TABLE IF NOT EXISTS grants (
                    user_id TEXT NOT NULL,session_id TEXT NOT NULL,tool TEXT NOT NULL,binding TEXT NOT NULL,expires REAL NOT NULL,
                    PRIMARY KEY(user_id,session_id,tool,binding));
            """ + USAGE_SCHEMA + audit.SCHEMA + PROJECT_SCHEMA + recovery.SCHEMA)

    @contextmanager
    def connect(self):
        connection = sqlite3.connect(self.path, timeout=15)
        connection.row_factory = sqlite3.Row
        try:
            with connection:
                yield connection
        finally:
            connection.close()

    def settings(self):
        with self.connect() as db:
            row = db.execute("SELECT value FROM settings WHERE key='runtime'").fetchone()
        return RuntimeSettings.model_validate(json.loads(row[0])) if row else RuntimeSettings()

    def save_settings(self, settings):
        with self.connect() as db:
            db.execute("INSERT OR REPLACE INTO settings VALUES('runtime',?)", (settings.model_dump_json(),))
        return settings.model_dump()

    def get(self, user_id, run_id):
        with self.connect() as db:
            row = db.execute("SELECT * FROM runs WHERE id=? AND user_id=?", (run_id, user_id)).fetchone()
        if not row:
            raise KeyError("Run not found")
        return dict(row)

    def create(self, request, request_id, settings):
        data = request.model_dump()
        if not data.get("queue_live_task"):
            data.pop("queue_live_task", None)
        digest = fingerprint(data)
        now = time.time()
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            if db.execute("SELECT 1 FROM cancelled_requests WHERE user_id=? AND request_id=?", (request.user_id, request_id)).fetchone():
                raise RunConflict("This start request was cancelled")
            previous = db.execute("SELECT * FROM runs WHERE user_id=? AND request_id=?", (request.user_id, request_id)).fetchone()
            if previous:
                if previous["digest"] != digest:
                    raise RunConflict("Request ID was already used with different input")
                return dict(previous), False
            active = db.execute("SELECT user_id,session_id FROM runs WHERE worker_done=0").fetchall()
            if any(row["user_id"] == request.user_id and row["session_id"] == request.session_id for row in active):
                raise RunConflict("This conversation already has an active run")
            if len(active) >= settings.max_live_runs or sum(row["user_id"] == request.user_id for row in active) >= settings.max_live_runs_per_user:
                raise RunCapacity("Background run capacity reached; retry later")
            admit(db, request.user_id, utc_day(), "runs", request.agent_name)
            run_id = "run-" + uuid.uuid4().hex
            db.execute("""INSERT INTO runs(id,user_id,session_id,agent_name,request_id,digest,pid,created,updated,status)
                VALUES(?,?,?,?,?,?,?,?,?,'running')""", (run_id, request.user_id, request.session_id, request.agent_name,
                                                       request_id, digest, os.getpid(), now, now))
            audit.append(db, request.user_id, request.user_id, run_id, "run_started")
        return self.get(request.user_id, run_id), True

    def list(self, user_id, session_id):
        with self.connect() as db:
            return [dict(row) for row in db.execute("SELECT * FROM runs WHERE user_id=? AND session_id=? ORDER BY created DESC LIMIT 20", (user_id, session_id))]

    def append(self, user_id, run_id, payload, settings, *, control=False):
        value = encoded(payload)
        size = len(value.encode())
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute("SELECT * FROM runs WHERE id=? AND user_id=?", (run_id, user_id)).fetchone()
            if not row:
                raise KeyError("Run not found")
            if not control and (row["last_event"] >= settings.max_events or row["event_bytes"] + size > settings.max_event_mb * 1024 * 1024):
                raise RunCapacity("Run event output limit exceeded")
            seq = row["last_event"] + 1
            db.execute("INSERT INTO events VALUES(?,?,?)", (run_id, seq, value))
            db.execute("UPDATE runs SET last_event=?,event_bytes=event_bytes+?,updated=? WHERE id=?", (seq, size, time.time(), run_id))
        return seq

    def events(self, user_id, run_id, after):
        self.get(user_id, run_id)
        with self.connect() as db:
            rows = db.execute("SELECT seq,payload FROM events WHERE run_id=? AND seq>? ORDER BY seq LIMIT 100", (run_id, after)).fetchall()
        return [{"seq": row[0], **json.loads(row[1])} for row in rows]

    def state(self, user_id, run_id, status, error="", *, worker_done=False):
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            previous = db.execute("SELECT status FROM runs WHERE id=? AND user_id=?", (run_id, user_id)).fetchone()
            db.execute("UPDATE runs SET status=?,error=?,updated=?,worker_done=? WHERE id=? AND user_id=?",
                       (status, error, time.time(), int(worker_done), run_id, user_id))
            if previous and previous[0] != status:
                audit.append(db, user_id, user_id, run_id, "run_" + status, audit.failure_category(error))

    def cancel(self, user_id, run_id, actor=None):
        self.get(user_id, run_id)
        with self.connect() as db:
            changed = db.execute("""UPDATE runs SET cancel=1,
                status=CASE WHEN status IN ('completed','failed','cancelled','interrupted') THEN status ELSE 'cancelling' END,
                updated=? WHERE id=? AND user_id=? AND worker_done=0 AND cancel=0""", (time.time(), run_id, user_id))
            if changed.rowcount:
                audit.append(db, actor or user_id, user_id, run_id, "run_cancel_requested")
            db.execute("UPDATE approvals SET status='cancelled' WHERE run_id=? AND user_id=? AND status IN ('pending','approved')", (run_id, user_id))

    def cancel_request(self, user, request_id):
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            db.execute("INSERT OR REPLACE INTO cancelled_requests VALUES(?,?,?)", (user, request_id, time.time()))
            row = db.execute("SELECT id FROM runs WHERE user_id=? AND request_id=?", (user, request_id)).fetchone()
        return row[0] if row else None

    def stale(self):
        with self.connect() as db:
            return [dict(row) for row in db.execute("SELECT * FROM runs WHERE worker_done=0")]

    def prune(self):
        with self.connect() as db:
            ids = [row[0] for row in db.execute("SELECT id FROM runs WHERE worker_done=1 AND updated<?", (time.time() - 86400,))]
            for run_id in ids:
                db.execute("DELETE FROM events WHERE run_id=?", (run_id,))
                db.execute("DELETE FROM approvals WHERE run_id=?", (run_id,))
                db.execute("DELETE FROM runs WHERE id=?", (run_id,))
            db.execute("DELETE FROM grants WHERE expires<?", (time.time(),))
            db.execute("DELETE FROM cancelled_requests WHERE created<?", (time.time() - 86400,))
            prune_usage(db)
            db.execute("DELETE FROM run_audit WHERE created<?", (time.time() - 30 * 86400,))
            db.execute("DELETE FROM tool_recovery WHERE verified_at<?", (time.time() - recovery.RETENTION,))
