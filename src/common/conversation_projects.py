"""Account-owned conversation groups, stored on the account's execution node."""

import re
import uuid

from src.common.history import load_history_records
from src.common.session_store import create_session_id, normalize_session_id, now_iso, read_session_record


SCHEMA = """
    CREATE TABLE IF NOT EXISTS conversation_projects (
        user_id TEXT NOT NULL, id TEXT NOT NULL, name TEXT NOT NULL,
        PRIMARY KEY (user_id, id), UNIQUE (user_id, name COLLATE NOCASE)
    );
    CREATE TABLE IF NOT EXISTS conversation_project_sessions (
        user_id TEXT NOT NULL, session_id TEXT NOT NULL, project_id TEXT NOT NULL, added_at TEXT NOT NULL,
        PRIMARY KEY (user_id, session_id)
    );
    CREATE INDEX IF NOT EXISTS project_sessions_by_project
        ON conversation_project_sessions(user_id, project_id);
"""


def _store(*, existing=False):
    from src.agent.runtime.service import run_service

    if existing:
        try:
            if not run_service.path().is_file():
                return None
        except ValueError:
            return None
    return run_service.store()


def list_projects(user):
    with _store().connect() as db:
        return [dict(row) for row in db.execute(
            "SELECT id,name FROM conversation_projects WHERE user_id=? ORDER BY name COLLATE NOCASE,id", (user,)
        )]


def save_project(user, name, project_id=None):
    with _store().connect() as db:
        if project_id is None:
            project_id = uuid.uuid4().hex
            db.execute("INSERT INTO conversation_projects VALUES(?,?,?)", (user, project_id, name))
        else:
            updated = db.execute(
                "UPDATE conversation_projects SET name=? WHERE user_id=? AND id=?", (name, user, project_id)
            )
            if not updated.rowcount:
                raise KeyError(project_id)
    return {"id": project_id, "name": name}


def delete_project(user, project_id):
    with _store().connect() as db:
        removed = db.execute("DELETE FROM conversation_projects WHERE user_id=? AND id=?", (user, project_id))
        if not removed.rowcount:
            raise KeyError(project_id)
        db.execute("DELETE FROM conversation_project_sessions WHERE user_id=? AND project_id=?", (user, project_id))


def project_sessions(user, project_id=None):
    store = _store(existing=True)
    if store is None:
        if project_id:
            raise KeyError(project_id)
        return {}
    with store.connect() as db:
        db.execute("BEGIN")
        if project_id:
            _require_project(db, user, project_id)
        return {row["session_id"]: dict(row) for row in db.execute(
            """SELECT session_id,project_id,added_at FROM conversation_project_sessions
               WHERE user_id=? AND (? IS NULL OR project_id=?)""", (user, project_id, project_id)
        )}


def session_project(user, session_id):
    store = _store(existing=True)
    if store is None:
        return None
    with store.connect() as db:
        row = db.execute(
            "SELECT project_id FROM conversation_project_sessions WHERE user_id=? AND session_id=?",
            (user, normalize_session_id(session_id)),
        ).fetchone()
        return row["project_id"] if row else None


def _require_project(db, user, project_id):
    if not db.execute("SELECT 1 FROM conversation_projects WHERE user_id=? AND id=?", (user, project_id)).fetchone():
        raise KeyError(project_id)


def _assign(db, user, session_id, project_id):
    if project_id is None:
        db.execute("DELETE FROM conversation_project_sessions WHERE user_id=? AND session_id=?", (user, session_id))
    else:
        _require_project(db, user, project_id)
        db.execute(
            """INSERT INTO conversation_project_sessions VALUES(?,?,?,?)
               ON CONFLICT(user_id,session_id) DO UPDATE SET project_id=excluded.project_id""",
            (user, session_id, project_id, now_iso()),
        )


def new_project_session(user, project_id):
    session_id = create_session_id()
    with _store().connect() as db:
        db.execute("BEGIN IMMEDIATE")
        _assign(db, user, session_id, project_id)
    return session_id


def move_session(user, session_id, project_id, *, allow_draft=False):
    normalized = normalize_session_id(session_id)
    with _store().connect() as db:
        db.execute("BEGIN IMMEDIATE")
        if normalized.startswith("live_"):
            raise KeyError(session_id)
        session = read_session_record(user_id=user, session_id=session_id)
        metadata = session.get("metadata") if session else None
        if (session and (session["id"] != normalized or session.get("user_id") not in ("", user))
                or isinstance(metadata, dict) and metadata.get("session_type") == "live_task"):
            raise KeyError(session_id)
        existing = db.execute(
            "SELECT 1 FROM conversation_project_sessions WHERE user_id=? AND session_id=?", (user, normalized)
        ).fetchone()
        draft = allow_draft and re.fullmatch(r"session_[A-Za-z0-9](?:[A-Za-z0-9_-]*[A-Za-z0-9])?", session_id)
        if not (session or existing or draft or load_history_records(user_id=user, session_id=session_id, limit=1)):
            raise KeyError(session_id)
        _assign(db, user, normalized, project_id)


def detach_session(user, session_id):
    store = _store(existing=True)
    if store is not None:
        with store.connect() as db:
            _assign(db, user, normalize_session_id(session_id), None)


def inherit_project(user, source, target):
    store = _store(existing=True)
    if store is not None:
        with store.connect() as db:
            db.execute(
                """INSERT INTO conversation_project_sessions
                   SELECT user_id,?,project_id,? FROM conversation_project_sessions
                   WHERE user_id=? AND session_id=?""", (target, now_iso(), user, normalize_session_id(source))
            )
