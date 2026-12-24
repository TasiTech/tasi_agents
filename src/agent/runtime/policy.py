"""Review exactly one bound tool call; decisions never replay a finished call."""
import fnmatch
import json
import os
import time
import uuid

from .context import current_run
from .service import run_service
from .store import RunConflict, encoded, fingerprint
from . import audit

READ_TOOLS = {"read_file", "list_dir", "search_files", "inspect_artifact", "shell_output", "kb_search", "tool_search",
              "update_plan"}
SECRET_PARTS = ("password", "secret", "api_key", "apikey", "authorization", "access_token", "refresh_token")


def public_arguments(value):
    if isinstance(value, dict):
        return {key: "[redacted]" if any(part in str(key).lower() for part in SECRET_PARTS) else public_arguments(item) for key, item in value.items()}
    if isinstance(value, list):
        return [public_arguments(item) for item in value]
    return value


def canonical_name(tool):
    server = getattr(tool, "mcp_server_name", "")
    return f"mcp:{server}:{getattr(tool, 'remote_name', tool.name)}" if server else tool.name


def action(tool, settings):
    name = canonical_name(tool)
    names = [name]
    if legacy := getattr(tool, "legacy_name", None):
        names.append(f"mcp:{tool.mcp_server_name}:{legacy}")
    matches = lambda patterns: any(fnmatch.fnmatchcase(key, pattern) for key in names for pattern in patterns)
    if matches(settings.deny):
        return "deny"
    if matches(settings.ask):
        return "ask"
    if matches(settings.allow):
        return "allow"
    if settings.approval_mode == "off":
        return "allow"
    readonly = (not getattr(tool, "_tasi_workspace_tool", False) and
                (getattr(tool, "type", "tool") == "skill" or name in READ_TOOLS))
    return "allow" if settings.approval_mode == "writes" and readonly else "ask"


def tool_binding(tool, agent, settings):
    from src.agent.sandbox import sandbox_service
    return fingerprint({"policy": settings.model_dump(), "tool": canonical_name(tool),
                        "parameters": getattr(tool, "parameters", {}), "description": getattr(tool, "description", ""),
                        "connection": getattr(getattr(tool, "client", None), "_last_mcp_server", None),
                        "sandbox": sandbox_service.execution_settings().model_dump(),
                        "agent": getattr(agent, "name", "")})


def public_approval(row):
    from src.agent.vm import required
    return {**{key: row[key] for key in ("id", "run_id", "session_id", "tool", "created", "expires", "status", "decision")},
            "allow_chat": not required(),
            "arguments": public_arguments(json.loads(row["arguments"]))}


def pending_approvals(user, session):
    store = run_service.store()
    run_service.recover(store)
    with store.connect() as db:
        db.execute("UPDATE approvals SET status='expired' WHERE user_id=? AND status='pending' AND expires<?", (user, time.time()))
        return [public_approval(dict(row)) for row in db.execute("SELECT * FROM approvals WHERE user_id=? AND session_id=? AND status='pending' ORDER BY created", (user, session))]


def decide(user, approval_id, decision):
    from src.agent.vm import required
    if decision not in {"approve", "reject", "allow_chat"}:
        raise ValueError("Invalid approval decision")
    if decision == "allow_chat" and required():
        raise PermissionError("VM tool approvals apply to a single call only")
    store = run_service.store()
    run_service.recover(store)
    with store.connect() as db:
        db.execute("BEGIN IMMEDIATE")
        row = db.execute("SELECT * FROM approvals WHERE id=? AND user_id=?", (approval_id, user)).fetchone()
        if not row:
            raise KeyError("Approval not found")
        row = dict(row)
        run = db.execute("SELECT cancel FROM runs WHERE id=? AND user_id=?", (row["run_id"], user)).fetchone()
        if row["decision"]:
            if row["decision"] != decision:
                raise RunConflict("Approval already has a different decision")
            return public_approval(row)
        if row["status"] != "pending" or row["expires"] < time.time() or not run or run[0]:
            raise RunConflict("Approval expired or its run was cancelled")
        status = "rejected" if decision == "reject" else "approved"
        db.execute("UPDATE approvals SET status=?,decision=? WHERE id=? AND status='pending'", (status, decision, approval_id))
        audit.append(db, user, user, row["run_id"], "approval_" + decision, row["tool"])
        if decision == "allow_chat":
            count = db.execute("SELECT count(*) FROM grants WHERE user_id=? AND session_id=? AND expires>?", (user, row["session_id"], time.time())).fetchone()[0]
            if count >= 64:
                raise RunConflict("Conversation tool grant limit reached")
            db.execute("INSERT OR REPLACE INTO grants VALUES(?,?,?,?,?)", (user, row["session_id"], row["tool"], row["binding"], time.time() + 86400))
        row.update(status=status, decision=decision)
    store.append(user, row["run_id"], {"type": "approval", "approval_id": approval_id, "status": status}, store.settings(), control=True)
    return public_approval(row)


def clear_grants(user, session):
    with run_service.store().connect() as db:
        db.execute("DELETE FROM grants WHERE user_id=? AND session_id=?", (user, session))


def before_tool(agent, tool, arguments, cancelled=None):
    from src.agent.vm import bridge, required
    if required(agent.user_id):
        raise PermissionError("Tool execution on the platform is disabled in VM mode")
    if bridge.channel is not None:
        # The KB gateway reviews each actual retrieval against its server-bound
        # target. Do not request another approval for model-supplied arguments.
        if canonical_name(tool) != "kb_search":
            from .discovery import ToolSearch
            is_search = isinstance(tool, ToolSearch)
            reply = bridge.channel.request("review", name=tool.name, arguments=arguments,
                                           **({"catalog": True} if is_search else {}))
            if isinstance(reply, dict) and (is_search or getattr(tool, "type", "") == "mcp"):
                return tool.bind_approval(reply)
            return reply
        return
    identity = current_run.get()
    try:
        _review_tool(agent, tool, arguments, cancelled)
    except (PermissionError, RunConflict):
        if identity and identity[0] == agent.user_id:
            audit.record(agent.user_id, agent.user_id, identity[1], "tool_blocked", canonical_name(tool))
        raise
    if cancelled and cancelled():
        raise RuntimeError("Calling sandbox execution ended")
    if getattr(tool, "type", "") == "mcp":
        from src.agent.tools.workspace_paths import get_workspace_base_path
        from .usage import consume

        if get_workspace_base_path() is not None:
            consume(agent.user_id, "mcp_calls", agent.name)
    if identity and identity[0] == agent.user_id:
        audit.record(agent.user_id, agent.user_id, identity[1], "tool_dispatched", canonical_name(tool))


def _review_tool(agent, tool, arguments, cancelled):
    if cancelled and cancelled():
        raise RuntimeError("Calling sandbox execution ended")
    settings = run_service.settings()
    selection = action(tool, settings)
    identity = current_run.get()
    if identity:
        user, run_id = identity
        if user != agent.user_id:
            raise PermissionError("Tool review belongs to a different user")
        store = run_service.store()
        run = store.get(user, run_id)
        if run["cancel"]:
            raise RuntimeError("Agent run cancelled")
    if selection == "deny":
        raise PermissionError(f"Tool is denied by server policy: {canonical_name(tool)}")
    if selection == "allow":
        return
    if not identity:
        raise PermissionError("This tool needs review; start it through a background chat run")
    binding = tool_binding(tool, agent, settings)
    name = canonical_name(tool)
    from src.agent.vm import required
    if not required():
        with store.connect() as db:
            grant = db.execute("SELECT 1 FROM grants WHERE user_id=? AND session_id=? AND tool=? AND binding=? AND expires>?", (user, run["session_id"], name, binding, time.time())).fetchone()
        if grant:
            return
    value = encoded(arguments)
    if len(value.encode()) > 65536:
        raise ValueError("Tool arguments exceed the review size limit")
    approval_id = "approval-" + uuid.uuid4().hex
    now = time.time()
    with store.connect() as db:
        db.execute("INSERT INTO approvals VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
                   (approval_id, run_id, user, run["session_id"], name, value, binding, os.getpid(), now,
                    now + settings.approval_timeout_seconds, "pending", ""))
        db.execute("UPDATE runs SET status='waiting_approval' WHERE id=? AND status='running' AND cancel=0", (run_id,))
        audit.append(db, user, user, run_id, "approval_requested", name)
    try:
        store.append(user, run_id, {"type": "approval", "approval_id": approval_id, "status": "pending"}, settings)
        while True:
            if cancelled and cancelled():
                raise RuntimeError("Calling sandbox execution ended")
            if store.get(user, run_id)["cancel"]:
                raise RuntimeError("Agent run cancelled")
            with store.connect() as db:
                row = dict(db.execute("SELECT * FROM approvals WHERE id=? AND user_id=?", (approval_id, user)).fetchone())
            if row["expires"] < time.time() or row["status"] in {"rejected", "cancelled", "expired"}:
                raise PermissionError("Tool review was rejected, cancelled or expired")
            if row["status"] == "approved":
                latest = run_service.settings()
                if tool_binding(tool, agent, latest) != binding or action(tool, latest) == "deny":
                    raise PermissionError("Tool policy or execution target changed; a new review is required")
                with store.connect() as db:
                    db.execute("BEGIN IMMEDIATE")
                    result = db.execute("""UPDATE approvals SET status='consumed' WHERE id=? AND status='approved' AND binding=?
                        AND NOT EXISTS(SELECT 1 FROM runs WHERE id=? AND cancel=1)""", (approval_id, binding, run_id))
                    if result.rowcount != 1:
                        raise RunConflict("Tool review was already consumed")
                return
            time.sleep(0.1)
    finally:
        with store.connect() as db:
            db.execute("UPDATE approvals SET status='cancelled' WHERE id=? AND status IN ('pending','approved')", (approval_id,))
            db.execute("""UPDATE runs SET status='running' WHERE id=? AND status='waiting_approval' AND cancel=0
                AND NOT EXISTS(SELECT 1 FROM approvals WHERE run_id=? AND status='pending')""", (run_id, run_id))
