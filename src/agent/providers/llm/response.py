from __future__ import annotations

from dataclasses import dataclass, field
import re
from typing import Any, Optional


@dataclass
class ProviderFunction:
    name: str = ""
    arguments: str = ""


@dataclass
class ProviderToolCall:
    index: int = 0
    id: str = ""
    type: str = "function"
    function: ProviderFunction = field(default_factory=ProviderFunction)


@dataclass
class ProviderDelta:
    content: Optional[str] = None
    reasoning_content: Optional[str] = None
    tool_calls: list[ProviderToolCall] = field(default_factory=list)

    def get(self, key: str, default: Any = None) -> Any:
        return getattr(self, key, default)


@dataclass
class ProviderMessage:
    content: Optional[str] = None
    reasoning_content: Optional[str] = None
    tool_calls: list[ProviderToolCall] = field(default_factory=list)


@dataclass
class ProviderChoice:
    delta: ProviderDelta = field(default_factory=ProviderDelta)
    message: ProviderMessage = field(default_factory=ProviderMessage)
    finish_reason: Optional[str] = None


@dataclass
class ProviderResponse:
    choices: list[ProviderChoice] = field(default_factory=list)
    usage: Optional[dict[str, Any]] = None

    @classmethod
    def from_payload(cls, payload: dict[str, Any]) -> "ProviderResponse":
        return cls(
            choices=[ProviderChoice(
                delta=_parse_delta(choice.get("delta") or {}),
                message=_parse_message(choice.get("message") or {}),
                finish_reason=choice.get("finish_reason"),
            ) for choice in payload.get("choices", [])],
            usage=payload.get("usage") if isinstance(payload.get("usage"), dict) else None,
        )


def strip_think_content(text: Optional[str]) -> Optional[str]:
    """Remove <think>...</think> blocks from complete model output."""
    if text is None:
        return None
    return re.sub(r"<think>.*?</think>", "", text, flags=re.IGNORECASE | re.DOTALL)


class ThinkStreamFilter:
    """Incrementally remove <think>...</think> blocks from streaming content."""

    _open_tag = "<think>"
    _close_tag = "</think>"

    def __init__(self) -> None:
        self._buffer = ""
        self._inside_think = False

    def feed(self, text: Optional[str]) -> Optional[str]:
        if not text:
            return text

        self._buffer += text
        emitted: list[str] = []

        while self._buffer:
            lowered = self._buffer.lower()
            if self._inside_think:
                end_idx = lowered.find(self._close_tag)
                if end_idx == -1:
                    keep = len(self._close_tag) - 1
                    if len(self._buffer) > keep:
                        self._buffer = self._buffer[-keep:]
                    break
                self._buffer = self._buffer[end_idx + len(self._close_tag):]
                self._inside_think = False
                continue

            start_idx = lowered.find(self._open_tag)
            if start_idx == -1:
                keep = self._partial_open_tag_suffix_length(lowered)
                if keep:
                    emitted.append(self._buffer[:-keep])
                    self._buffer = self._buffer[-keep:]
                else:
                    emitted.append(self._buffer)
                    self._buffer = ""
                break

            emitted.append(self._buffer[:start_idx])
            self._buffer = self._buffer[start_idx + len(self._open_tag):]
            self._inside_think = True

        return "".join(emitted)

    def _partial_open_tag_suffix_length(self, lowered_buffer: str) -> int:
        max_len = min(len(self._open_tag) - 1, len(lowered_buffer))
        for size in range(max_len, 0, -1):
            if lowered_buffer.endswith(self._open_tag[:size]):
                return size
        return 0


def _parse_message(message: dict[str, Any]) -> ProviderMessage:
    return ProviderMessage(
        content=strip_think_content(message.get("content")),
        reasoning_content=message.get("reasoning_content") or message.get("reasoning"),
        tool_calls=_parse_tool_calls(message.get("tool_calls") or []),
    )


def _parse_delta(delta: dict[str, Any]) -> ProviderDelta:
    return ProviderDelta(
        content=strip_think_content(delta.get("content")),
        reasoning_content=delta.get("reasoning_content") or delta.get("reasoning"),
        tool_calls=_parse_tool_calls(delta.get("tool_calls") or []),
    )


def _parse_tool_calls(tool_calls: list[dict[str, Any]]) -> list[ProviderToolCall]:
    parsed_calls: list[ProviderToolCall] = []
    for index, tool_call in enumerate(tool_calls):
        function_data = tool_call.get("function") or {}
        parsed_calls.append(
            ProviderToolCall(
                index=tool_call.get("index", index),
                id=tool_call.get("id", ""),
                type=tool_call.get("type", "function"),
                function=ProviderFunction(
                    name=function_data.get("name", ""),
                    arguments=function_data.get("arguments", "") or "",
                ),
            )
        )
    return parsed_calls
