from __future__ import annotations

import json
from typing import Any, Dict, List, Optional, Union

import yaml

from src.agent.loop_agent import LoopAgent
from src.agent.base_agent import _REASONING_ARG_KEYS
from src.agent.tools.base_tool import BaseTool
from src.agent.tools.tools_manager import ToolsManager
from src.common.messages import ChunkMessage
from src.common.session_store import create_message_id, now_iso


class LiveAgent(LoopAgent):
    _LIVE_TASK_QUEUE_SYSTEM_POLICY = (
        "## Live Task Queue Policy\n"
        "- The user's system prompt / agent instruction is authoritative for deciding whether a request should become a background task.\n"
        "- Call live_task_queue only when the system prompt says this class of request should be queued or delegated.\n"
        "- If the system prompt does not indicate that the current request should be queued, answer directly in the live chat.\n"
        "- Do not create background tasks for greetings, casual conversation, or simple questions unless the system prompt explicitly requires it."
    )

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        agent_args = dict(kwargs.get("args") or {})
        agent_args.setdefault("max_iterations", 3)
        if not any(key in agent_args for key in _REASONING_ARG_KEYS):
            agent_args["reasoning_enabled"] = False
        agent_args.setdefault("suppress_tool_iteration_text", True)
        agent_args.setdefault("stop_after_live_task_queue", True)
        kwargs["args"] = agent_args
        super().__init__(*args, **kwargs)

    @staticmethod
    def _tool_config_name(tool_config: Any) -> str:
        if isinstance(tool_config, str):
            return tool_config.strip()
        if isinstance(tool_config, dict):
            return str(tool_config.get("name") or tool_config.get("tool_name") or "").strip()
        return ""

    @staticmethod
    def _with_live_task_queue_tool(config: Dict[str, Any]) -> Dict[str, Any]:
        next_config = dict(config)
        configured_tools = list(next_config.get("tools") or [])
        tool_names = {
            LiveAgent._tool_config_name(tool)
            for tool in configured_tools
        }
        if "live_task_queue" not in tool_names:
            configured_tools.insert(0, {"name": "live_task_queue"})
        next_config["tools"] = configured_tools
        return next_config

    def _get_context(self, query, use_emotion=False, language=None) -> str:
        system_prompt = super()._get_context(query, use_emotion=use_emotion, language=language)
        return f"{system_prompt}\n\n{self._LIVE_TASK_QUEUE_SYSTEM_POLICY}"

    def _call_llm(self, messages, stream=True, with_tools=True, response_format=None, **kwargs):
        kwargs.setdefault("reasoning_enabled", self._resolve_reasoning_enabled(default=False))
        return super()._call_llm(
            messages,
            stream=stream,
            with_tools=with_tools,
            response_format=response_format,
            **kwargs,
        )

    def generate(self, query: str, history: Optional[list[dict[str, Any]]] = None):
        self._current_history = history or []
        try:
            yield from super().generate(query=query, history=history)
        finally:
            self._current_history = []

    def submit_background_task(self, query: str, history: Optional[list[dict[str, Any]]] = None):
        if not query.strip():
            raise ValueError("A background task requires a request")
        tool_name = "live_task_queue"
        tool_call = {
            "id": create_message_id("call"),
            "type": "function",
            "function": {"name": tool_name, "arguments": json.dumps({"task": query}, ensure_ascii=False)},
        }
        self._current_history = history or []
        self._runtime_catalog = None
        try:
            self._persist_session_tool_calls("", [tool_call])
            result = self._execute_tool(tool_call)
            self._persist_session_tool_result(tool_call, tool_name, result)
            if not result.success:
                raise RuntimeError(result.error or "Could not submit the background task")
            reply = self._stop_after_tool_call_message(tool_name, tool_call, result)
            self._persist_session_assistant_message(reply)
            yield ChunkMessage(chunk_type="final_chunk", data_type="text", content=reply, time=now_iso(), agent_name=self.name)
        finally:
            self._current_history = []

    @classmethod
    def from_config(
        cls,
        config: Union[Dict[str, Any], str] = None,
        user_id: str = "default_user",
        session_id: str = "default_session",
        args: Optional[Dict[str, Any]] = None,
    ) -> "LiveAgent":
        from src.agent.vm.routing import block_host_tools
        block_host_tools(user_id)
        if config is None:
            raise ValueError("Config must be provided to create an agent.")

        if isinstance(config, str):
            with open(config, "r", encoding="utf-8") as f:
                config = yaml.safe_load(f)

        if not isinstance(config, dict):
            raise ValueError("Config must be a dictionary.")

        config = cls._with_live_task_queue_tool(config)

        name = config.get("name", "live_agent")
        description = config.get("description", "")
        instruction = config.get("instruction", "")
        tool_configs = config.get("tools", [])
        memory = config.get("memory", False)

        tools: List[BaseTool] = []
        if len(tool_configs) > 0:
            tools_manager = ToolsManager.get_instance(user_id=user_id)
            tools = tools_manager.get_tools(
                tool_names=[
                    cls._tool_config_name(tool_config)
                    for tool_config in tool_configs
                    if cls._tool_config_name(tool_config)
                ]
            )

        merged_args = dict(args or {})
        defaults = config.get("args") if isinstance(config.get("args"), dict) else {}
        deferred = config.get("deferred_tools", defaults.get("deferred_tools"))
        if isinstance(deferred, (bool, list)):
            merged_args.setdefault("deferred_tools", deferred)
        for key in ("temperature", *_REASONING_ARG_KEYS):
            if key in config and key not in merged_args:
                merged_args[key] = config[key]
        loop_agent_name = str(config.get("loop_agent_name") or config.get("target_agent_name") or "").strip()
        if loop_agent_name and "loop_agent_name" not in merged_args:
            merged_args["loop_agent_name"] = loop_agent_name

        return cls(
            user_id=user_id,
            session_id=session_id,
            name=name,
            description=description,
            instruction=instruction,
            memory=memory,
            tools=tools,
            sub_agents=[],
            args=merged_args,
        )
