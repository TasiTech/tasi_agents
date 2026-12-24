"""Admission for complete Agent turns on a VM-enabled Web server."""
from __future__ import annotations

from typing import Literal
from uuid import uuid4

from src.agent import vm
from src.common.messages import AppRequestMessage


_CAPABILITIES = (
    "tools", "tool_configs", "sub_agents", "sub_agent_configs", "workflow",
    "skills", "mcp_servers", "programmatic_tools", "realtime_tools",
)
_REASONING = ("reasoning_enabled", "enable_reasoning", "thinking_enabled", "enable_thinking")
ToolStatus = Literal["ready", "not_configured", "not_authorized", "unavailable"]


def chat_tool_status(user_id: str) -> ToolStatus:
    """Read configuration only. The actual connection still authenticates the node."""
    from .settings import SettingsUnavailable
    try:
        if not vm.configured():
            return "not_configured"
        vm.authorize(user_id)
    except PermissionError:
        return "not_authorized"
    except SettingsUnavailable:
        return "unavailable"
    return "ready"


def require_chat_tools(user_id: str) -> None:
    status = chat_tool_status(user_id)
    if status == "not_configured":
        raise PermissionError("Tool execution is unavailable: VM node not configured")
    if status == "not_authorized":
        raise PermissionError("Tool execution is not enabled for this account")
    if status != "ready":
        raise RuntimeError("Virtual machine service unavailable")


def block_host_tools(user_id: str | None = None) -> None:
    """Also guard legacy workers and direct entry points outside the chat API."""
    if vm.required(user_id):
        raise PermissionError("Tool execution requires the user's VM. Submit a VM chat run.")


def is_local_qa(config: dict, implementation: type) -> bool:
    from src.agent.llm_agent import LLMAgent
    from src.agent.rag_agent import RAGAgent

    # Subclasses such as LiveModel can accept tools and are deliberately excluded.
    if implementation not in (LLMAgent, RAGAgent):
        return False
    if config.get("agent_class") != implementation.__name__:
        return False
    defaults = config.get("args") or {}
    return isinstance(defaults, dict) and not any(
        source.get(key) for source in (config, defaults) for key in _CAPABILITIES
    )


def _request_options(req: AppRequestMessage, local: bool, run_id: str | None) -> dict:
    # The caller chooses presentation options, never a model, tool set, workflow,
    # execution backend, user identity or the ID of an existing background run.
    source = req.merged_agent_args()
    options = {key: source[key] for key in (*_REASONING, "use_emotion")
               if isinstance(source.get(key), bool)}
    if isinstance(source.get("language"), str):
        options["language"] = source["language"]
    if local:
        # Read-only retrieval is authorized by the KB service for the bound user.
        for key in ("use_knowledge_base", "kb_id", "kb_ids", "doc_ids"):
            if key in source:
                options[key] = source[key]
    if run_id:
        options["_agent_run_id"] = run_id
    return options


def route_chat(req: AppRequestMessage, *, run_id: str | None = None, resolved_config: dict | None = None):
    """Resolve once before creating an Agent. Only RunService supplies run_id."""
    from src.agent.agents_manager import AgentsManager
    from src.apps.constants import DEFAULT_AGENT_NAME

    if not req.user_id.strip():
        raise PermissionError("VM routing requires an authenticated user")
    name = req.agent_name.strip() or DEFAULT_AGENT_NAME
    # A web publication must run the exact config already checked against its fingerprint.
    config = resolved_config if resolved_config is not None else AgentsManager(user_id=req.user_id).load_agent_config(name)
    if not config:
        raise ValueError("Agent configuration not found")
    kind = config.get("agent_class")
    implementation = AgentsManager._agentsDict.get(kind)
    if not implementation:
        raise ValueError("Unknown agent type")
    local = is_local_qa(config, implementation)
    if not local and kind not in {"LoopAgent", "LiveAgent", "WorkflowAgent"}:
        raise PermissionError("Unsupported Agent or tool configuration in VM mode")
    if req.queue_live_task and (not run_id or kind != "LiveAgent"):
        raise ValueError("Live tasks require a background Live Agent run")
    request = req.model_copy(update={
        "agent_name": name,
        "session_id": req.session_id.strip() or "session_" + uuid4().hex,
        "agent_args": _request_options(req, local, run_id),
    })
    if local:
        from src.apps.interactive_app import InteractiveApp
        return InteractiveApp(req=request, resolved_config=config)

    require_chat_tools(request.user_id)
    from src.agent.vm.client import RemoteApp
    return RemoteApp(request, config)
