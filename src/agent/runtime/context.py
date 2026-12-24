from contextlib import contextmanager
from contextvars import ContextVar


current_run: ContextVar[tuple[str, str] | None] = ContextVar("agent_run", default=None)


def without_sandbox_overrides(args: dict | None) -> dict:
    """Discard legacy per-agent sandbox options, including those in saved tasks."""
    result = dict(args or {})
    for key in ("sandbox_mode", "_sandbox_mode", "sandbox_workspace_scope"):
        result.pop(key, None)
    return result


@contextmanager
def agent_run_scope(agent):
    identity = (getattr(agent, "args", None) or {}).get("_agent_run_id")
    if not identity:
        yield
        return
    from .service import run_service
    row = run_service.store().get(agent.user_id, identity)
    token = current_run.set((agent.user_id, identity))
    try:
        if row["cancel"]:
            raise RuntimeError("Agent run cancelled")
        yield
    finally:
        current_run.reset(token)


def check_agent_run(agent):
    identity = (getattr(agent, "args", None) or {}).get("_agent_run_id")
    if identity:
        from .service import run_service
        row = run_service.store().get(agent.user_id, identity)
        if row["cancel"]:
            raise RuntimeError("Agent run cancelled")
