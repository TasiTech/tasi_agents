"""Platform-owned, account-scoped MCP discovery snapshots. No platform MCP clients."""
import hashlib
import json
import os
from tempfile import NamedTemporaryFile
import threading
import time
import uuid
from urllib.parse import urlsplit

from src.agent.sandbox.files import open_file
from src.agent.tools import mcp_oauth
from src.agent.tools.workspace_paths import get_workspace_base_path, normalize_user_id
from . import authorize, docker_execution, settings, wire
from .mcp_demo import demo_connections, matches_example
from .mcp_runtime import DISCOVERY_ISSUES, DiscoveredTool, endpoint_issue, private_values, transport
from .resources import private_routes

_ADMISSION = threading.BoundedSemaphore(4)
_SNAPSHOT_WRITE = threading.Lock()
_MAX_BYTES = 2 * 1024**2


def _digest(config):
    return hashlib.sha256(json.dumps(config, sort_keys=True, allow_nan=False).encode()).hexdigest()


def _read(user, filename):
    root = get_workspace_base_path()
    if not user or root is None:
        return {}
    try:
        with open_file(root, f"{normalize_user_id(user)}/mcps/{filename}") as stream:
            data = json.load(stream)
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def _servers(user, issues=None):
    saved = _read(user, "mcp_config.json").get("mcp_servers")
    reserved = mcp_oauth.profiles()
    servers = {}
    for name, config in (saved.items() if isinstance(saved, dict) else ()):
        if name in reserved or (isinstance(config, dict) and "oauth_grant" in config):
            continue
        if _valid(name, config):
            servers[name] = config
        elif issues is not None:
            issues[name] = "invalid_config"
    for name, identity in mcp_oauth.grants(user).items():
        config = servers.get(name)
        if config is None:
            profile = reserved.get(name)
            if profile is None:
                continue
            config = {"type": "streamable-http", "url": profile["url"]}
        servers[name] = {**config, "oauth_grant": identity}
    return servers


def _valid(name, config):
    if (not isinstance(config, dict) or not name or len(name) > 128 or name.strip() != name
            or ":" in name or not name.isprintable()):
        return False
    for field in ("env", "headers"):
        props = config.get(field, {})
        if not isinstance(props, dict) or not all(isinstance(v, str) for v in props.values()):
            return False
    if transport(config) == "stdio":
        args = config.get("args", [])
        return ("url" not in config and isinstance(config.get("command"), str) and bool(config["command"].strip())
                and isinstance(args, list) and all(isinstance(v, str) for v in args))
    if (transport(config) not in ("streamable-http", "sse") or "command" in config
            or not isinstance(config.get("url"), str)):
        return False
    try:
        url = urlsplit(config["url"])
        return url.scheme in ("http", "https") and bool(url.hostname) and not (url.username or url.password or url.fragment)
    except ValueError:
        return False


def _connection(config, user, name):
    kind = transport(config)
    keys = ("command", "args", "env") if kind == "stdio" else ("url", "headers", "ssl_verify", "ca_cert")
    connection = {"type": kind, **{key: config[key] for key in keys if key in config}}
    if identity := config.get("oauth_grant"):
        token = mcp_oauth.token_for(user, name, identity)
        headers = {key: value for key, value in connection.get("headers", {}).items() if key.casefold() != "authorization"}
        connection["headers"] = {**headers, "Authorization": f"Bearer {token}"}
    return connection


def _blocked(servers):
    # Also diagnose older deployments whose snapshots omitted failures.
    if not docker_execution():
        return {}
    remote = {name: config for name, config in servers.items()
              if transport(config) != "stdio" and not matches_example(demo_connections()[1], config)}
    if not remote:
        return {}
    try:
        execution = settings.execution()
        policy = execution.docker or {}
        offline = execution.runtime == "native" or policy.get("network") is False
    except settings.SettingsUnavailable:
        return dict.fromkeys(remote, "sandbox")
    allowed = policy["private_networks"] if not offline and policy.get("private_network") else ()
    private, endpoints = private_routes(allowed)
    blocked = {}
    for name, config in remote.items():
        if issue := endpoint_issue(config, private, endpoints):
            blocked[name] = issue
        elif offline:
            blocked[name] = "network_disabled"
    return blocked


def _request(user, servers):
    # The worker is untrusted. Only accept one bounded catalog, followed by cleanup confirmation.
    deadline = time.monotonic() + 38
    with wire.connect() as sock, sock.makefile("rb") as reader:
        sock.settimeout(5)
        sock.sendall(wire.encode({
            **settings.execution().run_fields(), "user_id": user, "session_id": "internal-mcp-discovery",
            "run_id": "mcp-" + uuid.uuid4().hex, "config": {"agent_class": "McpDiscovery"}, "servers": servers,
        }))
        result = None
        done = False
        while time.monotonic() < deadline:
            sock.settimeout(max(0.01, deadline - time.monotonic()))
            frame = wire.read(reader)
            kind = frame["type"]
            if kind == "tick":
                continue
            if kind == "chunk" and result is None and isinstance(frame.get("catalog"), dict):
                result = frame["catalog"]
            elif kind == "done" and result is not None and not done:
                done = True
            elif kind == "released" and done:
                return result
            else:
                raise RuntimeError("Invalid MCP discovery response")
    raise TimeoutError("MCP discovery timed out")


def _validated(items, config):
    if not isinstance(items, list):
        return None
    seen = set()
    values = private_values(config)
    clean = []
    for item in items:
        if not isinstance(item, dict):
            return None
        name, description, schema = item.get("remote_name"), item.get("description"), item.get("parameters")
        if (not isinstance(name, str) or not name or len(name) > 128 or not name.isprintable()
                or ":" in name or name in seen or not isinstance(description, str)
                or not isinstance(schema, dict) or schema.get("type", "object") != "object"
                or not isinstance(schema.get("properties", {}), dict)):
            return None
        seen.add(name)
        row = {"remote_name": name, "description": description[:4096], "parameters": schema}
        payload = json.dumps(row, ensure_ascii=False, allow_nan=False)
        if any(value in payload for value in values):
            return None
        clean.append(row)
    return clean


def refresh(user, only=None):
    """Refresh after an authorized save. Ignore superseded responses and never cache credentials."""
    authorize(user)
    servers = _servers(user)
    revision = time.time_ns()
    updates = {}
    pending = {name: config for name, config in servers.items() if only is None or name in only}
    for name, issue in _blocked(pending).items():
        config = pending.pop(name)
        updates[name] = {"digest": _digest(config), "revision": revision, "tools": [], "error": issue}
    results = {}
    unavailable = False
    connections = {}
    for name, config in pending.items():
        try:
            connections[name] = _connection(config, user, name)
        except mcp_oauth.OAuthError:
            updates[name] = {"digest": _digest(config), "revision": revision, "tools": [], "error": "unauthorized"}
    if connections:
        from src.agent.runtime import usage
        if not _ADMISSION.acquire(blocking=False):
            raise RuntimeError("MCP discovery is busy")
        try:
            day = usage.consume(user, "sandbox_jobs", "")
            started = time.monotonic()
            try:
                results = _request(user, connections)
            except (OSError, EOFError, RuntimeError, ValueError):
                unavailable = True
            finally:
                usage.record(user, day, "", "", {"sandbox_ms": int((time.monotonic() - started) * 1000)})
        finally:
            _ADMISSION.release()
    for name, connection in connections.items():
        config = pending[name]
        result = results.get(name)
        items = _validated(result, connection)
        entry = updates[name] = {"digest": _digest(config), "revision": revision, "tools": items or []}
        if unavailable:
            entry["error"] = "sandbox"
        elif items is None:
            code = result.get("error") if isinstance(result, dict) else None
            entry["error"] = (code if isinstance(code, str) and code in DISCOVERY_ISSUES
                              else "invalid_tools" if isinstance(result, list) else "failed")
    # Merge after discovery so two refreshes of different services retain both
    # results, and a response for superseded credentials never becomes current.
    with _SNAPSHOT_WRITE:
        current = _read(user, "tools.json")
        snapshot = {}
        for name, config in _servers(user).items():
            digest = _digest(config)
            existing = current.get(name)
            if isinstance(existing, dict) and existing.get("digest") == digest:
                snapshot[name] = existing
            item = updates.get(name)
            saved_revision = snapshot.get(name, {}).get("revision", 0)
            if item and item["digest"] == digest and (
                    type(saved_revision) is not int or item["revision"] >= saved_revision):
                snapshot[name] = item
        payload = json.dumps(snapshot, allow_nan=False).encode()
        if len(payload) > _MAX_BYTES:
            raise ValueError("MCP catalog too large")
        root = get_workspace_base_path() / normalize_user_id(user) / "mcps"
        if any(path.is_symlink() or path.is_junction() for path in (root.parent, root)):
            raise PermissionError("MCP configuration directory cannot be a link")
        root.mkdir(parents=True, exist_ok=True)
        path = None
        try:
            with NamedTemporaryFile(dir=root, delete=False) as stream:
                path = stream.name
                stream.write(payload)
            os.replace(path, root / "tools.json")
        finally:
            if path and os.path.exists(path):
                os.unlink(path)
    if unavailable:
        raise RuntimeError("MCP discovery unavailable")


def saved_tools(user, *, issues=None):
    try:
        authorize(user)
    except PermissionError:
        return []
    snapshot = _read(user, "tools.json")
    tools = []
    servers = _servers(user, issues)
    blocked = _blocked(servers)
    for name, config in servers.items():
        if name in blocked:
            if issues is not None:
                issues[name] = blocked[name]
            continue
        entry = snapshot.get(name)
        if not isinstance(entry, dict) or entry.get("digest") != _digest(config):
            if issues is not None:
                issues[name] = "not_checked"
            continue
        rows = _validated(entry.get("tools"), config)
        if not rows or "error" in entry:
            if issues is not None:
                code = entry.get("error", "empty" if rows == [] else "invalid_tools")
                if code == "private_address" and docker_execution():
                    code = "not_checked"
                issues[name] = (code if isinstance(code, str) and code in DISCOVERY_ISSUES | {"empty", "sandbox", "not_checked"}
                                else "failed")
            continue
        example = any(name == item["name"] and matches_example(item, config) for item in demo_connections())
        for row in rows:
            # Read old agent/workflow references only for their original, unchanged example.
            legacy = f"mcp_{name.removeprefix('demo_')}_{row['remote_name']}" if example else None
            tool = DiscoveredTool(name, transport(config), row, legacy_name=legacy)
            tool.binding = _digest([entry["digest"], row])
            tools.append(tool)
    return tools


def approved_connection(user, tool, *, include_credentials=True):
    authorize(user)
    service = tool.mcp_server_name
    entry = _read(user, "tools.json").get(service)
    config = _servers(user).get(service)
    if not isinstance(entry, dict) or config is None or "error" in entry or entry.get("digest") != _digest(config):
        raise PermissionError("MCP service is no longer configured")
    if _blocked({service: config}):
        raise PermissionError("MCP service is blocked by network policy")
    if not any(_digest([entry["digest"], row]) == tool.binding for row in entry.get("tools", [])):
        raise PermissionError("MCP tool changed since this run started")
    if not include_credentials:
        return None
    try:
        return _connection(config, user, service)
    except mcp_oauth.OAuthError as exc:
        raise PermissionError("MCP authorization is unavailable or expired") from exc
