from __future__ import annotations

import datetime
from typing import Any, Dict, Iterable, List, Optional, Union

import yaml

from src.agent.base_agent import (
    agent_runtime_args_from_config,
)
from src.agent.providers.llm import get_llm_provider
from src.agent.llm_agent import LLMAgent
from src.common import g_config, logger
from src.common.messages import ChunkMessage
from src.common.session_store import append_session_tool_calls
from src.common.utils import random_uuid


class LiveModel(LLMAgent):
    """Realtime-oriented agent that exposes client-provided tools to the LLM.

    LiveModel is intentionally different from BaseAgent/LoopAgent tool handling:
    tools passed by a Realtime client are not executed on the server. The model
    emits function-call events, waits for the client to send function_call_output,
    then continues generation with the tool result in the LLM context.
    """

    _LIVE_MODEL_POLICY = (
        "## LiveModel realtime tool policy\n"
        "- You are the realtime voice model for this conversation.\n"
        "- Answer directly and briefly when the request does not require external data.\n"
        "- Use client-provided function tools when needed instead of inventing unavailable facts.\n"
        "- Function calls are executed by the client. Emit valid tool calls and wait for tool results before answering.\n"
        "- Every assistant message that emits tool_calls MUST also include non-empty user-facing content before the tool call.\n"
        "- The tool-call content should briefly state what you are checking or doing, for example: \"Let me check that now.\" Never emit a tool call with empty, null, or omitted content.\n"
        "- After a tool result is available, answer naturally and briefly."
    )
    _TOOL_CALL_FALLBACK_CONTENT = "Let me check that now."

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        backend_configs = {
            model_name: config
            for model_name, config in (g_config.get("llms", {}) or {}).items()
            if isinstance(config, dict)
        }
        configured_backend_model = str(self.args.get("llm_model_name") or "").strip()
        self.backend_model_name = (
            configured_backend_model
            if configured_backend_model and configured_backend_model in backend_configs
            else str(next(iter(backend_configs), self.model_name))
        )
        self.backend_llm_provider = (
            get_llm_provider(self.backend_model_name, backend_configs)
            if backend_configs
            else self.llm_provider
        )
        self.tools = []
        self.tool_choices = None
        self.realtime_tools: list[dict[str, Any]] = []
        self.realtime_tool_choice: Any = "auto"
        self._messages: list[dict[str, Any]] = []
        self._pending_tool_calls: dict[str, dict[str, Any]] = {}
        self._pending_tool_outputs: list[dict[str, str]] = []
        logger.info(
            "Initialized LiveModel %s with model %s.",
            self.name,
            self.model_name,
        )

    def set_realtime_tools(self, tools: Any, tool_choice: Any = "auto") -> None:
        self.realtime_tools = self._normalize_realtime_tools(tools)
        self.realtime_tool_choice = tool_choice if tool_choice is not None else "auto"

    def has_pending_realtime_tool_output(self) -> bool:
        return bool(self._pending_tool_outputs)

    def add_function_call_output(self, call_id: str, output: str) -> bool:
        call_id = str(call_id or "").strip()
        if not call_id:
            return False
        tool_call = self._pending_tool_calls.get(call_id)
        if tool_call is None:
            return False
        tool_name = str(tool_call.get("function", {}).get("name") or "")
        self._pending_tool_outputs.append(
            {
                "role": "tool",
                "tool_call_id": call_id,
                "name": tool_name,
                "content": str(output or ""),
            }
        )
        return True

    def _persist_session_tool_calls(
        self,
        content: str,
        tool_calls: List[Dict[str, Any]],
        *,
        reasoning_content: str = "",
        started_at: Any = None,
        completed_at: Any = None,
    ) -> None:
        try:
            append_session_tool_calls(
                user_id=self.user_id,
                session_id=self.session_id,
                content=content,
                tool_calls=tool_calls,
                agent_name=self.name,
                source=self.__class__.__name__,
                reasoning_content=reasoning_content,
                started_at=started_at,
                completed_at=completed_at,
            )
        except Exception as exc:
            logger.warning("Failed to persist session tool calls: %s", exc)

    def _get_context(self, query, use_emotion=False, language=None) -> str:
        system_prompt = super()._get_context(query, use_emotion=use_emotion, language=language)
        return f"{system_prompt}\n\n{self._LIVE_MODEL_POLICY}"

    def _call_live_llm(self, messages: list[dict[str, Any]], *, with_tools: bool) -> Any:
        kwargs: dict[str, Any] = self._reasoning_llm_kwargs(default=False)
        if self.temperature is not None:
            kwargs["temperature"] = self.temperature
        from src.agent.runtime.usage import metered_completion
        return metered_completion(
            self,
            messages=messages,
            stream=True,
            tools=self.realtime_tools if with_tools and self.realtime_tools else None,
            tool_choice=self.realtime_tool_choice if with_tools and self.realtime_tools else None,
            timeout=self._llm_timeout_arg(),
            **kwargs,
        )

    def _build_live_messages(
        self,
        query: str,
        history: Optional[List[Dict[str, Any]]] = None,
    ) -> list[dict[str, Any]]:
        if not self._messages:
            system_instruction = self._get_context(query, use_emotion=self.use_emotion, language=self.language)
            self._persist_session_system_prompt(system_instruction)
            self._messages = self._build_messages(query, system_instruction, history=history)
            return self._messages

        for tool_output in self._pending_tool_outputs:
            self._messages.append(dict(tool_output))
        self._pending_tool_outputs.clear()
        if query:
            self._messages.append(
                {
                    "role": "user",
                    "content": (
                        f"CurrentTime: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')} "
                        f"timezoneinfo:{datetime.datetime.now().astimezone().tzinfo}\n{query}"
                    ),
                }
            )
        return self._messages

    def generate(self, query: str, history: Optional[List[Dict[str, Any]]] = None):
        logger.info(
            "LiveModel generate starting: agent=%s model=%s query_len=%s history_len=%s realtime_tools=%s pending_tool_outputs=%s query_preview=%s",
            self.name,
            self.model_name,
            len(str(query or "")),
            len(history or []),
            len(self.realtime_tools),
            len(self._pending_tool_outputs),
            self._preview_for_log(query),
        )
        messages = self._build_live_messages(query=query, history=history)
        response = self._call_live_llm(messages, with_tools=bool(self.realtime_tools))
        yield from self._stream_response(
            response,
            messages=messages,
            query=query,
            emit_client_tool_calls=True,
            tool_call_sink="live",
        )

    def _stream_response(
        self,
        response: Any,
        *,
        messages: list[dict[str, Any]],
        query: str,
        emit_client_tool_calls: bool,
        tool_call_sink: str,
    ):
        self.tool_calls = []
        full_response_content = ""
        full_reasoning_content = ""
        emotion_value = None
        pending_emotion_text = ""
        response_started_at: str | None = None

        try:
            for chunk in response:
                if not getattr(chunk, "choices", None):
                    continue
                choice = chunk.choices[0]
                delta = getattr(choice, "delta", None)
                if not delta:
                    continue

                reasoning_delta = delta.get("reasoning_content", "")
                if reasoning_delta:
                    full_reasoning_content += str(reasoning_delta)
                    if self._should_emit_reasoning_content():
                        yield ChunkMessage(
                            chunk_type="intermediate_chunk", data_type="reasoning_content",
                            content=str(reasoning_delta), time=str(datetime.datetime.now()), agent_name=self.name,
                        )

                if delta.content:
                    content = str(delta.get("content", "")).replace("\\n", "\n")
                    result = self._extract_emotion_from_stream(content, emotion_value, pending_emotion_text)
                    emotion_value = result["emotion"]
                    pending_emotion_text = result["pending_text"]
                    if result["emit"]:
                        chunk_time = datetime.datetime.now().isoformat()
                        if response_started_at is None:
                            response_started_at = chunk_time
                        full_response_content += result["content"]
                        logger.info(
                            "LiveModel stream emitted content: agent=%s sink=%s data_type=text content_len=%s full_response_len=%s content_preview=%s",
                            self.name,
                            tool_call_sink,
                            len(str(result["content"] or "")),
                            len(full_response_content),
                            self._preview_for_log(result["content"]),
                        )
                        yield ChunkMessage(
                            chunk_type="final_chunk",
                            data_type="text",
                            content=result["content"],
                            time=chunk_time,
                            agent_name=self.name,
                            emotion=emotion_value,
                        )

                self._accumulate_tool_call_deltas(getattr(delta, "tool_calls", []) or [])
                if choice.finish_reason == "tool_calls":
                    tool_calls = [call for call in self.tool_calls if call.get("function", {}).get("name")]
                    for tool_call in tool_calls:
                        tool_call["id"] = str(tool_call.get("id") or f"call_{random_uuid()}")
                    if tool_calls:
                        if not full_response_content.strip():
                            fallback_time = datetime.datetime.now().isoformat()
                            if response_started_at is None:
                                response_started_at = fallback_time
                            full_response_content = self._TOOL_CALL_FALLBACK_CONTENT
                            yield ChunkMessage(
                                chunk_type="final_chunk",
                                data_type="text",
                                content=full_response_content,
                                time=fallback_time,
                                agent_name=self.name,
                                emotion=emotion_value,
                            )
                        response_completed_at = datetime.datetime.now().isoformat()
                        logger.info(
                            "LiveModel stream completed with tool calls: agent=%s sink=%s tool_call_count=%s content_len=%s tool_names=%s",
                            self.name,
                            tool_call_sink,
                            len(tool_calls),
                            len(full_response_content),
                            [str(call.get("function", {}).get("name") or "") for call in tool_calls],
                        )
                        messages.append(
                            {
                                "role": "assistant",
                                "content": full_response_content or None,
                                "tool_calls": tool_calls,
                            }
                        )
                        self._persist_session_tool_calls(
                            full_response_content,
                            tool_calls,
                            reasoning_content=full_reasoning_content,
                            started_at=response_started_at or response_completed_at,
                            completed_at=response_completed_at,
                        )
                        for tool_call in tool_calls:
                            call_id = str(tool_call.get("id") or "")
                            if call_id:
                                self._pending_tool_calls[call_id] = tool_call
                            if emit_client_tool_calls:
                                logger.info(
                                    "LiveModel emitting realtime function call: agent=%s call_id=%s name=%s arguments_len=%s arguments_preview=%s",
                                    self.name,
                                    call_id,
                                    str(tool_call.get("function", {}).get("name") or ""),
                                    len(str(tool_call.get("function", {}).get("arguments") or "")),
                                    self._preview_for_log(tool_call.get("function", {}).get("arguments")),
                                )
                                yield ChunkMessage(
                                    chunk_type="intermediate_chunk",
                                    data_type="realtime_function_call",
                                    content=tool_call,
                                    time=str(datetime.datetime.now()),
                                    agent_name=self.name,
                                )
                    return
        except Exception as exc:
            logger.error("Error processing LiveModel response: %s", exc)
            yield ChunkMessage(
                chunk_type="final_chunk",
                data_type="text",
                content=f"Error processing response: {str(exc)}",
                time=str(datetime.datetime.now()),
                agent_name=self.name,
            )
            return

        if full_response_content:
            response_completed_at = datetime.datetime.now().isoformat()
            logger.info(
                "LiveModel stream final content completed: agent=%s sink=%s full_response_len=%s content_preview=%s",
                self.name,
                tool_call_sink,
                len(full_response_content),
                self._preview_for_log(full_response_content),
            )
            messages.append({"role": "assistant", "content": full_response_content})
            self._persist_session_assistant_message(
                full_response_content,
                reasoning_content=full_reasoning_content,
                started_at=response_started_at or response_completed_at,
                completed_at=response_completed_at,
            )
            try:
                self._save_to_memory(
                    [
                        {"role": "user", "content": query},
                        {"role": "assistant", "content": full_response_content},
                    ]
                )
            except Exception as exc:
                logger.warning("Failed to store LiveModel memory: %s", exc)

    async def close(self):
        """Close the LiveModel provider."""
        await super().close()

    @staticmethod
    def _preview_for_log(value: Any, *, limit: int = 240) -> str:
        text = str(value or "").replace("\r", "\\r").replace("\n", "\\n")
        if len(text) <= limit:
            return text
        return f"{text[:limit]}...(truncated, total_len={len(text)})"

    def _accumulate_tool_call_deltas(self, tool_call_deltas: Iterable[Any]) -> None:
        for tool_call_delta in tool_call_deltas:
            index = getattr(tool_call_delta, "index", None)
            if index is None:
                index = len(self.tool_calls)
            while len(self.tool_calls) <= index:
                self.tool_calls.append(
                    {
                        "id": "",
                        "type": "function",
                        "function": {"name": "", "arguments": ""},
                    }
                )
            current_tool_call = self.tool_calls[index]
            if getattr(tool_call_delta, "id", None):
                current_tool_call["id"] = tool_call_delta.id
            if getattr(tool_call_delta, "type", None):
                current_tool_call["type"] = tool_call_delta.type
            function = getattr(tool_call_delta, "function", None)
            if function:
                if getattr(function, "name", None):
                    current_tool_call["function"]["name"] = function.name
                if getattr(function, "arguments", None):
                    current_tool_call["function"]["arguments"] += function.arguments

    @classmethod
    def from_config(
        cls,
        config: Union[Dict[str, Any], str] = None,
        user_id: str = "default_user",
        session_id: str = "default_session",
        args: Optional[Dict[str, Any]] = None,
    ) -> "LiveModel":
        if config is None:
            raise ValueError("Config must be provided to create an agent.")

        if isinstance(config, str):
            with open(config, "r", encoding="utf-8") as f:
                config = yaml.safe_load(f)

        if not isinstance(config, dict):
            raise ValueError("Config must be a dictionary.")

        return cls(
            user_id=user_id,
            session_id=session_id,
            name=config.get("name", "live_model"),
            description=config.get("description", ""),
            instruction=config.get("instruction", ""),
            memory=config.get("memory", False),
            tools=[],
            sub_agents=[],
            args=agent_runtime_args_from_config(config, args),
        )

    @classmethod
    def _normalize_realtime_tools(cls, tools: Any) -> list[dict[str, Any]]:
        if not isinstance(tools, list):
            return []
        normalized: list[dict[str, Any]] = []
        for tool in tools:
            normalized_tool = cls._normalize_realtime_tool(tool)
            if normalized_tool:
                normalized.append(normalized_tool)
        return normalized

    @staticmethod
    def _normalize_realtime_tool(tool: Any) -> Optional[dict[str, Any]]:
        if not isinstance(tool, dict):
            return None

        if isinstance(tool.get("function"), dict):
            function = dict(tool["function"])
            name = str(function.get("name") or "").strip()
            if not name:
                return None
            function.setdefault("parameters", {"type": "object", "properties": {}})
            return {"type": "function", "function": function}

        if tool.get("type") != "function":
            return None
        name = str(tool.get("name") or "").strip()
        if not name:
            return None
        return {
            "type": "function",
            "function": {
                "name": name,
                "description": str(tool.get("description") or ""),
                "parameters": tool.get("parameters") if isinstance(tool.get("parameters"), dict) else {"type": "object", "properties": {}},
            },
        }
