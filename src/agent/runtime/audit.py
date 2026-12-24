"""Operational metadata. Prompts and tool payloads stay in their owner's run."""
import time
from contextlib import contextmanager


TOOL_EVENTS = {"success": "tool_succeeded", "failure": "tool_failed", "timeout": "tool_timed_out"}


SCHEMA = """
CREATE TABLE IF NOT EXISTS run_audit (
    id INTEGER PRIMARY KEY AUTOINCREMENT, created REAL NOT NULL, actor TEXT NOT NULL,
    owner TEXT NOT NULL, task_id TEXT NOT NULL, event TEXT NOT NULL, detail TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS audit_task ON run_audit(task_id,id);
CREATE INDEX IF NOT EXISTS audit_age ON run_audit(created);
"""


def append(db, actor, owner, task_id, event, detail=""):
    db.execute("INSERT INTO run_audit(created,actor,owner,task_id,event,detail) VALUES(?,?,?,?,?,?)",
               (time.time(), actor, owner, task_id, event, str(detail)[:240]))


def record(actor, owner, task_id, event, detail=""):
    from .service import run_service

    with run_service.store().connect() as db:
        append(db, actor, owner, task_id, event, detail)


def entries(store, task_id, before, limit):
    with store.connect() as db:
        return [dict(row) for row in db.execute(
            "SELECT * FROM run_audit WHERE task_id=? AND id<? ORDER BY id DESC LIMIT ?", (task_id, before, limit)
        )]


def tool_stats(store, *, account="", days=7):
    with store.connect() as db:
        return [dict(row) for row in db.execute("""
            SELECT detail AS name, SUM(event='tool_succeeded') AS succeeded,
                SUM(event='tool_failed') AS failed, SUM(event='tool_timed_out') AS timed_out,
                SUM(event IN ('tool_blocked', 'vm_tool_blocked')) AS blocked
            FROM run_audit
            WHERE created >= ? AND (? = '' OR owner = ?) AND event IN
                ('tool_succeeded','tool_failed','tool_timed_out','tool_blocked','vm_tool_blocked')
            GROUP BY detail ORDER BY COUNT(*) DESC, detail
        """, (time.time() - days * 86400, account, account))]


@contextmanager
def observe_tool(user, name, receipt=None):
    from src.agent.vm import bridge
    from .context import current_run

    outcome = "failure"
    signal = None

    def completion(result):
        nonlocal outcome, signal
        outcome = "timeout" if getattr(result, "timed_out", False) else (
            "success" if getattr(result, "success", True) else "failure")
        if receipt and getattr(bridge.channel, "tool_recovery", False):
            from .recovery import process_signal

            signal = process_signal(name, result, outcome)

    try:
        yield completion
    except TimeoutError:
        outcome = "timeout"
        signal = None
        raise
    finally:
        if bridge.channel is not None:
            if receipt:
                frame = {"type": "tool_status", "receipt": receipt, "status": outcome}
                if signal is not None:
                    frame["recovery"] = signal
                bridge.channel.send(frame)
        elif (run := current_run.get()) and run[0] == user:
            record(user, user, run[1], TOOL_EVENTS[outcome], name)


def failure_category(error):
    value = str(error or "").casefold()
    if not value:
        return ""
    for phrases, category in (
        (("quota", "capacity", "limit exceeded"), "limit"),
        (("timed out", "time limit", "timeout"), "timeout"),
        (("review", "permission", "denied"), "policy"),
        (("cancel",), "cancelled"),
        (("process exited", "owner exited"), "interrupted"),
    ):
        if any(phrase in value for phrase in phrases):
            return category
    return "execution_error"
