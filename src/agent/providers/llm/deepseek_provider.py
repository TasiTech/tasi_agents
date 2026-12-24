from __future__ import annotations

from copy import deepcopy
from typing import Any, Optional

from .openai_provider import OpenAIProvider


class DeepSeekProvider(OpenAIProvider):
    """OpenAI-compatible provider with DeepSeek-specific schema normalization."""

    supports_tool_choice = False

    def chat_completion(
        self,
        *,
        messages: list[dict[str, Any]],
        stream: bool,
        tools: Optional[list[dict[str, Any]]] = None,
        tool_choice: Optional[str] = None,
        response_format: Optional[dict[str, Any]] = None,
        timeout: Optional[float] = None,
        **kwargs: Any,
    ) -> Any:
        normalized_messages = self._normalize_messages_for_deepseek(messages)
        normalized_tools = self._normalize_tools_for_deepseek(tools)
        return super().chat_completion(
            messages=normalized_messages,
            stream=stream,
            tools=normalized_tools,
            tool_choice=tool_choice,
            response_format=response_format,
            timeout=timeout,
            **kwargs,
        )

    def _normalize_messages_for_deepseek(self, messages: list[dict[str, Any]]) -> list[dict[str, Any]]:
        normalized: list[dict[str, Any]] = []
        dropped_tool_call_ids: set[str] = set()
        dropped_skill_call_ids: set[str] = set()

        for message in self._normalize_messages(messages):
            role = message.get("role")
            if role == "assistant":
                tool_calls = message.get("tool_calls")
                if isinstance(tool_calls, list) and tool_calls:
                    reasoning_content = message.get("reasoning_content")
                    has_reasoning = isinstance(reasoning_content, str) and bool(reasoning_content.strip())
                    if not has_reasoning:
                        message = dict(message)
                        message.pop("tool_calls", None)
                        for tool_call in tool_calls:
                            if isinstance(tool_call, dict) and tool_call.get("id"):
                                call_id = str(tool_call["id"])
                                dropped_tool_call_ids.add(call_id)
                                function = tool_call.get("function")
                                if isinstance(function, dict) and function.get("name") == "load_skill":
                                    dropped_skill_call_ids.add(call_id)
                        if not message.get("content"):
                            continue
                normalized.append(message)
                continue

            if role == "tool":
                tool_call_id = str(message.get("tool_call_id", "")).strip()
                if tool_call_id and tool_call_id in dropped_tool_call_ids:
                    # A missing reasoning field makes the tool exchange invalid
                    # for thinking mode, but its read-only guidance can survive as text.
                    if tool_call_id in dropped_skill_call_ids and isinstance(message.get("content"), str):
                        normalized.append({"role": "user", "content": "## Loaded skill guidance\n" + message["content"]})
                    continue
            normalized.append(message)

        return normalized

    def _normalize_tools_for_deepseek(
        self, tools: Optional[list[dict[str, Any]]]
    ) -> Optional[list[dict[str, Any]]]:
        if not tools:
            return tools

        normalized: list[dict[str, Any]] = []
        for tool in tools:
            tool_copy = deepcopy(tool)
            function = tool_copy.get("function") or {}
            parameters = function.get("parameters")
            function["parameters"] = self._normalize_parameters_schema(parameters)
            tool_copy["function"] = function
            normalized.append(tool_copy)
        return normalized

    @staticmethod
    def _normalize_parameters_schema(parameters: Any) -> dict[str, Any]:
        if not isinstance(parameters, dict):
            return {"type": "object", "properties": {}}

        normalized = deepcopy(parameters)
        if normalized.get("type") is None:
            normalized["type"] = "object"
        if normalized.get("type") == "object" and not isinstance(normalized.get("properties"), dict):
            normalized["properties"] = {}
        if "required" in normalized and not isinstance(normalized.get("required"), list):
            normalized["required"] = []
        return normalized
