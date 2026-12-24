"""Trusted execution identity, kept out of model-supplied tool arguments."""
from contextlib import contextmanager, nullcontext
from contextvars import ContextVar
from dataclasses import dataclass
from functools import wraps
import uuid


@dataclass(frozen=True)
class SandboxContext:
    user_id: str
    session_id: str = ""
    agent_name: str = ""
    scope: str | None = None
    run_id: str = ""
    workspace_key: str = ""


current_context: ContextVar[SandboxContext | None] = ContextVar("sandbox_context", default=None)


@contextmanager
def creation_context(user_id: str, session_id: str, agent_name: str):
    token = current_context.set(SandboxContext(user_id, session_id or "", agent_name))
    try:
        yield
    finally:
        current_context.reset(token)


def agent_sandbox_enabled(agent) -> bool:
    from .service import sandbox_service

    return sandbox_service.enabled()


def sandbox_execution_scope(agent):
    return agent_execution(agent) if agent_sandbox_enabled(agent) else nullcontext()


@contextmanager
def agent_execution(agent, run_id: str = ""):
    from .service import sandbox_service

    identity = getattr(agent, "_sandbox_run_id", "")
    if not identity:
        identity = uuid.uuid4().hex
        agent._sandbox_run_id = identity
    runtime_id = (getattr(agent, "args", None) or {}).get("_agent_run_id")
    session_id = agent.session_id or ""
    if runtime_id and sandbox_service.enabled():
        from src.agent.runtime.service import run_service
        session_id = run_service.store().get(agent.user_id, runtime_id)["session_id"]
    context = SandboxContext(agent.user_id, session_id, agent.name, run_id=runtime_id or run_id or identity)
    token = current_context.set(context)
    try:
        yield context
    finally:
        current_context.reset(token)


def sandbox_tool_context(function):
    @wraps(function)
    def execute(agent, *args, **kwargs):
        from src.agent.runtime.context import agent_run_scope
        with agent_run_scope(agent), sandbox_execution_scope(agent):
            return function(agent, *args, **kwargs)
    return execute
