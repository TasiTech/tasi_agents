"""Recover terminal DeepSeek tool blocks emitted in OpenAI assistant content."""
from __future__ import annotations

import json
import uuid

import regex


_MARK = r"(?:｜DSML｜|\|DSML\|)[ \t]*"
_OPEN = rf"<{_MARK}(?P<group>(?:tool_|function_)?calls)[ \t]*>"
_TOKEN = regex.compile(r"(?P<code>\x60+|~{3,})|" + _OPEN)
_NAME = r"""name\s*=\s*(?P<quote>["'])(?P<name>[^'"\s<>]+)(?P=quote)"""
_INVOKE = regex.compile(rf"<{_MARK}invoke\s+{_NAME}\s*>")
_PARAM = regex.compile(
    rf"""<{_MARK}parameter\s+{_NAME}(?:\s+string\s*=\s*(?P<q>["'])(?P<string>true|false)(?P=q))?\s*>"""
)
_END_PARAM = regex.compile(rf"</{_MARK}parameter\s*>")
_END_INVOKE = regex.compile(rf"</{_MARK}invoke\s*>")
_END_GROUP = regex.compile(rf"</{_MARK}((?:tool_|function_)?calls)\s*>")
_SPACE = regex.compile(r"\s*")
_NESTED = regex.compile(rf"</?{_MARK}")


def permitted_functions(tools: list[dict] | None, choice: str | dict | None) -> set[str]:
    names = {tool["function"]["name"] for tool in tools or ()
             if tool.get("type", "function") == "function" and (tool.get("function") or {}).get("name")}
    if isinstance(choice, dict):
        return names & {(choice.get("function") or {}).get("name")}
    return names if choice in (None, "auto", "required") else set()


def _parse(block: str, allowed: set[str]) -> list[dict]:
    """Parse the entire group atomically. Parameter bodies are raw text, not XML."""
    opening = _TOKEN.match(block)
    pos = _SPACE.match(block, opening.end()).end()
    calls = []
    while invoke := _INVOKE.match(block, pos):
        name = invoke["name"]
        if name not in allowed:
            raise ValueError
        pos = _SPACE.match(block, invoke.end()).end()
        args = {}
        while param := _PARAM.match(block, pos):
            end = _END_PARAM.search(block, param.end())
            if not end or param["name"] in args:
                raise ValueError
            raw = block[param.end():end.start()]
            if _NESTED.search(raw):
                raise ValueError
            args[param["name"]] = json.loads(raw) if param["string"] == "false" else raw
            pos = _SPACE.match(block, end.end()).end()
        close = _END_INVOKE.match(block, pos)
        if not close:
            raise ValueError
        pos = _SPACE.match(block, close.end()).end()
        calls.append({
            "index": len(calls), "id": "call_" + uuid.uuid4().hex, "type": "function",
            "function": {"name": name, "arguments": json.dumps(args, ensure_ascii=False, allow_nan=False)},
        })
    end = _END_GROUP.match(block, pos)
    if not calls or not end or end[1] != opening["group"] or block[end.end():].strip():
        raise ValueError
    return calls


class DSMLFilter:
    """Keep serialized tool calls off the text stream and recover authorized calls."""

    def __init__(self, allowed: set[str]):
        self.allowed = allowed
        self.native = False
        self.code = ""
        self.line_start = True
        self.prefix = ""
        self.parts: list[str] = []
        self.discarding = False

    def _at_line_start(self, text: str) -> bool:
        # A quoted example, a blockquote or an inline mention is not a call.
        _, newline, tail = text.rpartition("\n")
        return (bool(newline) or self.line_start) and not tail.strip()

    def _feed(self, text: str) -> str:
        if self.parts:
            self.parts.append(text)
            return ""
        text = self.prefix + text
        self.prefix = ""
        visible = []
        while text:
            if self.discarding:
                close = _END_GROUP.search(text, partial=True)
                if close is None or close.partial:
                    self.prefix = "" if close is None else text[close.start():]
                    break
                self.discarding = False
                text = text[close.end():]
            for token in _TOKEN.finditer(text, partial=True):
                if token.partial or (token["code"] and token.end() == len(text)):
                    self.prefix = text[token.start():]
                    visible.append(text[:token.start()])
                    return "".join(visible)
                if token["code"]:
                    if not self.code:
                        self.code = token["code"]
                    elif token["code"] == self.code:
                        self.code = ""
                elif not self.code and self._at_line_start(text[:token.start()]):
                    visible.append(text[:token.start()])
                    if self.allowed:
                        self.parts.append(text[token.start():])
                        return "".join(visible)
                    # Summary and decision turns can still receive a serialized
                    # call. Discard its arguments without dispatching anything.
                    self.line_start = True
                    self.discarding = True
                    text = text[token.end():]
                    break
            else:
                visible.append(text)
                break
        return "".join(visible)

    def update(self, choice: dict, message: dict, *, final: bool) -> None:
        self.native |= bool(message.get("tool_calls"))
        if message.get("content"):
            message["content"] = self._feed(message["content"])
            self.line_start = self._at_line_start(message["content"])
        if not final:
            return
        if self.prefix:
            interrupted = not self.code and self.line_start and self.prefix.startswith(("<｜DSML｜", "<|DSML|"))
            if interrupted and self.allowed:
                raise RuntimeError("Model tool call was interrupted")
            if not self.discarding and not interrupted:
                message["content"] = (message.get("content") or "") + self.prefix
            self.prefix = ""
        if not self.parts:
            return
        # Some servers also send native deltas after the serialized copy.
        if self.native:
            if choice.get("finish_reason") == "stop":
                choice["finish_reason"] = "tool_calls"
            return
        if choice.get("finish_reason") not in (None, "stop", "tool_calls"):
            raise RuntimeError("Model tool call was interrupted")
        try:
            message["tool_calls"] = _parse("".join(self.parts), self.allowed)
        except (ValueError, RecursionError):
            raise RuntimeError("Invalid or unavailable model tool call") from None
        # A whitespace-only delta can be consumed by a text filter before
        # the agent processes the tool calls carried on the same frame.
        if not (message.get("content") or "").strip():
            message["content"] = ""
        choice["finish_reason"] = "tool_calls"
