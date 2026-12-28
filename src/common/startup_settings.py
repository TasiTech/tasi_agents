"""Structured startup preferences shared by the API and package launchers."""
from __future__ import annotations

import json
import os
import re
import sys
import tempfile
import threading
from pathlib import Path


PATH_FIELDS = {"RUNTIME_ROOT", "CONFIG_FILE", "WEBUI_TLS_CERT", "WEBUI_TLS_KEY"}
PORT_FIELDS = {"API_PORT", "WEBUI_PORT"}
IDENTITY_FIELDS = {"DEFAULT_ADMIN_USERNAME", "DEFAULT_ADMIN_PASSWORD", "DEFAULT_ADMIN_PHONE"}
LAUNCH_FIELDS = PATH_FIELDS | PORT_FIELDS | {"COMPOSE_PROJECT_NAME", "API_BIND_HOST", "WEBUI_BIND_HOST"}
FIELDS = LAUNCH_FIELDS | IDENTITY_FIELDS
FALLBACKS = {
    "COMPOSE_PROJECT_NAME": "tasi-agents", "API_PORT": 10706, "WEBUI_PORT": 8501,
    "API_BIND_HOST": "127.0.0.1", "WEBUI_BIND_HOST": "127.0.0.1",
    "RUNTIME_ROOT": "./", "CONFIG_FILE": "config/config.yaml", "DEFAULT_ADMIN_USERNAME": "admin",
}
PROFILE_NAME = ".tasi-startup.json"
_LOCK = threading.Lock()


def profile_path(root: Path | None = None):
    return (root or Path(__file__).resolve().parents[2]) / "workspace" / PROFILE_NAME


def _validate_value(key, value):
    if key in PORT_FIELDS:
        if isinstance(value, bool) or not re.fullmatch(r"[0-9]{1,5}", str(value)) or not 1 <= int(value) <= 65535:
            raise ValueError("Invalid service port")
        return int(value)
    if not isinstance(value, str) or len(value) > 2048 or any(c in value for c in "\r\n\x00"):
        raise ValueError("Invalid startup value")
    if key == "COMPOSE_PROJECT_NAME" and not re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,62}", value):
        raise ValueError("Invalid deployment name")
    if key in {"API_BIND_HOST", "WEBUI_BIND_HOST"} and not re.fullmatch(r"[A-Za-z0-9.:-]{1,253}", value):
        raise ValueError("Invalid bind address")
    return value


def read_profile(path=None):
    path = path or profile_path()
    if path.is_symlink():
        raise ValueError("Startup profile cannot be a link")
    try:
        with path.open(encoding="utf-8") as file:
            value = json.load(file)
    except FileNotFoundError:
        return {}
    if not isinstance(value, dict) or any(key not in FIELDS | {"database"} for key in value):
        raise ValueError("Invalid startup profile")
    return {key: _validate_database(val) if key == "database" else _validate_value(key, val) for key, val in value.items()}


def _validate_database(value):
    if not isinstance(value, dict) or value.get("type") not in {"sqlite", "redis"}:
        raise ValueError("Invalid database type")
    kind = value["type"]
    options = value.get(kind, {})
    if not isinstance(options, dict):
        raise ValueError("Invalid database configuration")
    if kind == "sqlite":
        return {"type": kind, kind: {"db_path": _validate_value("db_path", options.get("db_path", ""))}}
    redis = {key: _validate_value(key, options.get(key, default)) for key, default in (
        ("host", "localhost"), ("password", ""),
    )}
    for key, default, minimum, maximum in (("port", 6379, 1, 65535), ("db", 0, 0, 65535),
                                           ("max_connections", 20, 1, 10000)):
        number = options.get(key, default)
        if type(number) is not int or not minimum <= number <= maximum:
            raise ValueError("Invalid Redis connection configuration")
        redis[key] = number
    return {"type": kind, kind: redis}


def startup_values(path=None):
    configured = read_profile(path)
    return {name: configured.get(name, os.environ.get(name, FALLBACKS.get(name, ""))) for name in sorted(FIELDS)}


def save_profile(changes, path=None):
    path = path or profile_path()
    if any(key not in FIELDS | {"database"} for key in changes):
        raise ValueError("Unknown startup setting")
    with _LOCK:
        profile = read_profile(path)
        for key, value in changes.items():
            profile[key] = _validate_database(value) if key == "database" else _validate_value(key, value)
        path.parent.mkdir(parents=True, exist_ok=True)
        fd, filename = tempfile.mkstemp(prefix=".startup-", dir=path.parent)
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as file:
                json.dump(profile, file, ensure_ascii=False)
            os.replace(filename, path)
        finally:
            Path(filename).unlink(missing_ok=True)


if __name__ == "__main__":
    # Launchers parse validated key/value data without interpreting shell code.
    selected = LAUNCH_FIELDS if sys.argv[1] == "package" else {"API_PORT", "API_BIND_HOST"}
    values = read_profile(profile_path(Path.cwd()))
    for key in sorted(selected & values.keys()):
        print(f"{key}={values[key]}")
