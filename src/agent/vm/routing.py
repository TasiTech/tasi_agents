"""Admission for complete Agent turns on a VM-enabled Web server."""
from __future__ import annotations

from typing import Literal
from uuid import uuid4

from src.agent import vm
from src.agent.chat_routing import AUTO_AGENT, chat_mention, requested_name, select_chat_agent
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

    if not req.user_id.strip():
        raise PermissionError("VM routing requires an authenticated user")
    if not req.session_id.strip():
        req = req.model_copy(update={"session_id": "session_" + uuid4().hex})
    name = requested_name(req.agent_name)
    sandbox_required = vm.required(req.user_id)
    if resolved_config is None and name == AUTO_AGENT and req.message:
        mentioned, text = chat_mention(req.message.text)
        if mentioned:
            if not text and not (req.message.audio or req.message.image or req.message.images):
                raise ValueError("Send a message after the agent mention")
            name = requested_name(mentioned)
            req = req.model_copy(update={"message": req.message.model_copy(update={"text": text})})
        if name == AUTO_AGENT and req.message.audio and not (req.message.text or "").strip():
            from src.apps.auto_voice_app import AutoVoiceApp
            return AutoVoiceApp(req, lambda request: route_chat(request, run_id=run_id))

    # A web publication must run the exact config already checked against its fingerprint.
    config = resolved_config
    routing_options = {}
    if config is None:
        manager = AgentsManager(user_id=req.user_id)
        if name == AUTO_AGENT:
            name, config, routing_options = select_chat_agent(manager, req, sandbox_required=sandbox_required)
        else:
            config = manager.load_agent_config(name)
    if not config:
        raise ValueError("Agent configuration not found")
    kind = config.get("agent_class")
    implementation = AgentsManager._agentsDict.get(kind)
    if not implementation:
        raise ValueError("Unknown agent type")
    local = is_local_qa(config, implementation)
    if sandbox_required and not local and kind not in {"LoopAgent", "LiveAgent", "WorkflowAgent"}:
        raise PermissionError("Unsupported Agent or tool configuration in VM mode")
    if req.queue_live_task and (not run_id or kind != "LiveAgent"):
        raise ValueError("Live tasks require a background Live Agent run")
    request = req.model_copy(update={
        "agent_name": name,
        "session_id": req.session_id.strip(),
        "agent_args": {**_request_options(req, local, run_id), **routing_options},
    })
    if local or not sandbox_required:
        from src.apps.interactive_app import InteractiveApp
        return InteractiveApp(req=request, resolved_config=config)

    require_chat_tools(request.user_id)
    from src.agent.vm.client import RemoteApp
    return RemoteApp(request, config)
