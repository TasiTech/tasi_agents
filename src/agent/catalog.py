"""User-owned Agent/Prompt revisions. YAML is the live Agent projection."""
from contextlib import contextmanager
from datetime import datetime
import json
import re
import sqlite3
import time

from src.api.settings_security import is_secret_field, preserve_secrets
from src.agent.runtime.context import without_sandbox_overrides
from src.agent.runtime.service import run_service
from src.agent.runtime.store import encoded, fingerprint, RunConflict

RUNTIME_FIELDS = {"deferred_tools", "programmatic_tools", "prompt_ref", "prompt_variables",
                  "temperature", "reasoning_enabled", "max_iterations", "llm_model_name", "max_conversation_docs"}


def agent_prompt_reference(config):
    args = config.get("args") if isinstance(config.get("args"), dict) else {}
    return config["prompt_ref"] if "prompt_ref" in config else args.get("prompt_ref")


def public_snapshot(value):
    if isinstance(value, list):
        return [public_snapshot(item) for item in value]
    if isinstance(value, dict):
        return {key: public_snapshot(item) for key, item in value.items()
                if not key.endswith("_configured") and not is_secret_field(key, item)}
    return value


def agent_snapshot(config):
    value = public_snapshot(without_sandbox_overrides(config))
    for key in ("_config_key", "model", "model_name"):
        value.pop(key, None)
    args = config.get("args") if isinstance(config.get("args"), dict) else {}
    value["args"] = public_snapshot({key: item for key, item in args.items() if key in RUNTIME_FIELDS})
    return value


def restore_agent(snapshot, current):
    payload = without_sandbox_overrides(snapshot)
    args = payload.pop("args", {})
    result = preserve_secrets(payload, current)
    if isinstance(args, dict):
        existing = current.get("args") if isinstance(current.get("args"), dict) else {}
        result["args"] = without_sandbox_overrides({
            **{key: item for key, item in existing.items() if key not in RUNTIME_FIELDS},
            **preserve_secrets(args, existing),
        })
    return result


class Catalog:
    def __init__(self):
        path = run_service.path()
        run_service.store()  # Prepare protected control directory.
        self.path = path.with_name("catalog.sqlite3")
        if self.path.is_symlink():
            raise ValueError("Catalog storage cannot be a link")
        with self.connect() as db:
            db.execute("PRAGMA journal_mode=WAL")
            db.executescript("""
                CREATE TABLE IF NOT EXISTS resources(user_id TEXT,kind TEXT,name TEXT,production INTEGER,
                    PRIMARY KEY(user_id,kind,name));
                CREATE TABLE IF NOT EXISTS revisions(user_id TEXT,kind TEXT,name TEXT,version INTEGER,
                    payload TEXT NOT NULL,digest TEXT NOT NULL,created REAL NOT NULL,
                    PRIMARY KEY(user_id,kind,name,version));
            """)

    @contextmanager
    def connect(self):
        db = sqlite3.connect(self.path, timeout=15)
        db.row_factory = sqlite3.Row
        try:
            with db:
                yield db
        finally:
            db.close()

    @staticmethod
    def validate_identity(kind, name):
        if kind not in {"agent", "prompt"} or not name or len(name) > 128 or any(char in name for char in "/\\:\x00") or name in {".", ".."}:
            raise ValueError("Invalid resource name")

    @classmethod
    def validate(cls, kind, name, payload):
        cls.validate_identity(kind, name)
        if not isinstance(payload, dict) or len(encoded(payload).encode()) > 1024 * 1024:
            raise ValueError("Revision must be an object of at most 1 MiB")
        if kind == "prompt" and (not isinstance(payload.get("text"), str) or len(payload["text"]) > 65536):
            raise ValueError("Prompt text must contain at most 65536 characters")

    def _record(self, db, user, kind, name, payload, publish=False, preferred_version=None):
        self.validate(kind, name, payload)
        db.execute("INSERT OR IGNORE INTO resources VALUES(?,?,?,NULL)", (user, kind, name))
        digest = fingerprint(payload)
        same = None
        if kind == "agent":
            # Older revisions include local sandbox choices in their digest. Keep
            # their version IDs on sync and rollback when effective content matches.
            previous = db.execute("""
                SELECT version, digest, payload FROM revisions JOIN resources USING(user_id,kind,name)
                WHERE user_id=? AND kind='agent' AND name=? AND version=coalesce(?, production)
            """, (user, name, preferred_version)).fetchone()
            if previous and (previous["digest"] == digest or
                             fingerprint(agent_snapshot(json.loads(previous["payload"]))) == digest):
                same = previous
        if same is None:
            same = db.execute("SELECT version FROM revisions WHERE user_id=? AND kind=? AND name=? AND digest=? ORDER BY version DESC LIMIT 1", (user, kind, name, digest)).fetchone()
        if same:
            version = same[0]
        else:
            version = db.execute("SELECT coalesce(max(version),0)+1 FROM revisions WHERE user_id=? AND kind=? AND name=?", (user, kind, name)).fetchone()[0]
            db.execute("INSERT INTO revisions VALUES(?,?,?,?,?,?,?)", (user, kind, name, version, encoded(payload), digest, time.time()))
        if publish:
            db.execute("UPDATE resources SET production=? WHERE user_id=? AND kind=? AND name=?", (version, user, kind, name))
        return version

    def save(self, user, kind, name, payload, publish=False):
        self.validate(kind, name, payload)
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            if kind == "agent":
                if not publish:
                    payload = self._inline_prompt(db, user, payload)
                payload = agent_snapshot(payload)
            return self._record(db, user, kind, name, payload, publish)

    def get(self, user, kind, name, version="production"):
        self.validate_identity(kind, name)
        with self.connect() as db:
            if version == "production":
                resource = db.execute("SELECT production FROM resources WHERE user_id=? AND kind=? AND name=?", (user, kind, name)).fetchone()
                version = resource[0] if resource else None
            row = db.execute("SELECT * FROM revisions WHERE user_id=? AND kind=? AND name=? AND version=?", (user, kind, name, version)).fetchone()
        if not row:
            raise KeyError("Revision not found or no production version is published")
        payload = json.loads(row["payload"])
        if kind == "agent":
            payload = agent_snapshot(payload)
        return {**{key: row[key] for key in ("version", "created", "digest")}, "payload": payload}

    def history(self, user, kind, name):
        self.validate_identity(kind, name)
        with self.connect() as db:
            resource = db.execute("SELECT production FROM resources WHERE user_id=? AND kind=? AND name=?", (user, kind, name)).fetchone()
            rows = db.execute("SELECT version,created,digest FROM revisions WHERE user_id=? AND kind=? AND name=? ORDER BY version DESC", (user, kind, name)).fetchall()
        return {"production": resource[0] if resource else None, "versions": [dict(row) for row in rows]}

    def prompts(self, user):
        with self.connect() as db:
            return [dict(row) for row in db.execute("SELECT name,production FROM resources WHERE user_id=? AND kind='prompt' ORDER BY name", (user,))]

    def publish_prompt(self, user, name, version, expected=None):
        self.validate_identity("prompt", name)
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            current = db.execute("SELECT production FROM resources WHERE user_id=? AND kind='prompt' AND name=?", (user, name)).fetchone()
            if expected is not None and (current[0] if current and current[0] else 0) != expected:
                raise RunConflict("Prompt changed since versions were loaded; refresh before publishing")
            if not db.execute("SELECT 1 FROM revisions WHERE user_id=? AND kind='prompt' AND name=? AND version=?", (user, name, version)).fetchone():
                raise KeyError("Prompt revision not found")
            db.execute("UPDATE resources SET production=? WHERE user_id=? AND kind='prompt' AND name=?", (version, user, name))

    @staticmethod
    def _inline_prompt(db, user, config):
        reference = agent_prompt_reference(config)
        args = dict(config.get("args")) if isinstance(config.get("args"), dict) else {}
        if not reference and "prompt_ref" not in config and "prompt_ref" not in args:
            return config
        result = dict(config)
        result.pop("prompt_ref", None)
        args.pop("prompt_ref", None)
        if "args" in result:
            result["args"] = args
        if not reference:
            return result
        if not isinstance(reference, dict) or not isinstance(reference.get("name"), str):
            raise ValueError("Invalid prompt reference")
        version = reference.get("version", "production")
        if version == "production":
            row = db.execute("SELECT production FROM resources WHERE user_id=? AND kind='prompt' AND name=?", (user, reference["name"])).fetchone()
            version = row[0] if row else None
        row = None
        if isinstance(version, int) and not isinstance(version, bool) and version > 0:
            row = db.execute("SELECT payload FROM revisions WHERE user_id=? AND kind='prompt' AND name=? AND version=?", (user, reference["name"], version)).fetchone()
        if not row:
            raise ValueError("Linked prompt revision is missing or unpublished")
        result["instruction"] = json.loads(row[0])["text"]
        result["render_prompt_template"] = True
        return result

    def inline_prompt(self, user, config):
        with self.connect() as db:
            return self._inline_prompt(db, user, config)

    def save_agent(self, manager, name, config, writer, *, replace=False):
        target = str(config.get("name") or name)
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            current = manager.load_agent_config(name) or {}
            if current:
                self._record(db, manager.user_id, "agent", name, agent_snapshot(current), publish=True)
            candidate = self._inline_prompt(db, manager.user_id, config if replace else {**current, **config})
            version = self._record(db, manager.user_id, "agent", target, agent_snapshot(candidate))
            writer(candidate)
            db.execute("UPDATE resources SET production=? WHERE user_id=? AND kind='agent' AND name=?", (version, manager.user_id, target))

    def sync_agent(self, manager, name):
        current = manager.load_agent_config(name)
        if current:
            self.save(manager.user_id, "agent", name, current, publish=True)

    def publish_agent(self, manager, name, version, expected=None):
        self.validate_identity("agent", name)
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            current = manager.load_agent_config(name) or {}
            current_version = self._record(db, manager.user_id, "agent", name, agent_snapshot(current), True) if current else None
            if expected is not None and (current_version or 0) != expected:
                raise RunConflict("Agent changed since versions were loaded; refresh before publishing")
            row = db.execute("SELECT payload FROM revisions WHERE user_id=? AND kind='agent' AND name=? AND version=?", (manager.user_id, name, version)).fetchone()
            if not row:
                raise KeyError("Revision not found")
            candidate = restore_agent(json.loads(row[0]), current)
            candidate["name"] = name
            candidate = self._inline_prompt(db, manager.user_id, candidate)
            self._record(db, manager.user_id, "agent", name, agent_snapshot(candidate), publish=True,
                         preferred_version=version)
            manager.save_agent(candidate, name, _record_versions=False, _replace=True)


def resolve_prompt(user, reference, variables=None):
    if not isinstance(reference, dict) or not isinstance(reference.get("name"), str):
        raise ValueError("Prompt reference needs a name and a version")
    version = reference.get("version", "production")
    if version != "production" and (not isinstance(version, int) or isinstance(version, bool) or version < 1):
        raise ValueError("Prompt version must be production or a positive integer")
    text = Catalog().get(user, "prompt", reference["name"], version)["payload"]["text"]
    return render_prompt(user, text, variables)


def render_prompt(user, text, variables=None):
    now = datetime.now().astimezone()
    values = {**(variables if isinstance(variables, dict) else {}), "current_date": now.date().isoformat(), "current_datetime": now.isoformat(), "user_id": user}
    def render(match):
        value = values.get(match[1])
        return str(value) if isinstance(value, (str, int, float, bool)) else match[0]
    result = re.sub(r"\{\{([A-Za-z_][A-Za-z0-9_]*)\}\}", render, text)
    if len(result) > 131072:
        raise ValueError("Rendered prompt is too long")
    return result
