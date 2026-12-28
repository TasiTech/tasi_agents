"""Recover supported tool-call markup emitted in OpenAI assistant content."""
from __future__ import annotations

import json
import uuid

import regex


_MARK = r"(?:｜DSML｜|\|DSML\|)[ \t]*"
_OPEN = rf"<{_MARK}(?P<group>(?:tool_|function_)?calls)[ \t]*>"
_TOOL_OPEN = r"<tool_call[ \t]*>"
_NAME = r"""name\s*=\s*(?P<quote>["'])(?P<name>[^'"\s<>]+)(?P=quote)"""
_BARE_INVOKE = rf"<invoke\s+{_NAME}\s*>"
_ATTEMPT = r"<attempt_timeout>\s*\d{1,6}\s*</attempt_timeout\s*>"
_TOKEN = regex.compile(
    r"(?P<code>\x60+|~{3,})|(?P<think>(?i:<think>))|" + _OPEN
    + rf"|(?P<tool_open>{_TOOL_OPEN})|(?P<bare_open>{_BARE_INVOKE}|{_ATTEMPT})"
)
_THINK_END = regex.compile(r"</think>", regex.I)
_TOOL_TAG = regex.compile(rf"(?:{_TOOL_OPEN}\s*)+")
_TOOL_END = regex.compile(r"(?:</tool_call[ \t]*>[ \t]*)+")
_TOOL_NAME = regex.compile(r"[\w.-]+(?=\s|<)")
_ORPHAN_FRAGMENT = regex.compile(r"---[ \t]*(?:\r?\n|\\n)\s*[\w.-]+[ \t]*:")
_NEXT_TOOL = regex.compile(rf"(?m)^---[ \t]*\r?\n\s*(?={_TOOL_OPEN}\s*{_TOOL_OPEN})")
_INVOKE = regex.compile(rf"<{_MARK}invoke\s+{_NAME}\s*>")
_PARAM = regex.compile(
    rf"""<{_MARK}parameter\s+{_NAME}(?:\s+string\s*=\s*(?P<q>["'])(?P<string>true|false)(?P=q))?\s*>"""
)
_END_PARAM = regex.compile(rf"</{_MARK}parameter\s*>")
_END_INVOKE = regex.compile(rf"</{_MARK}invoke\s*>")
_END_GROUP = regex.compile(rf"</{_MARK}((?:tool_|function_)?calls)\s*>")
_SPACE = regex.compile(r"\s*")
_NESTED = regex.compile(rf"</?{_MARK}")
_BARE_TAGS = (
    regex.compile(_BARE_INVOKE),
    regex.compile(rf"""<parameter\s+{_NAME}(?:\s+string\s*=\s*(?P<q>["'])(?P<string>true|false)(?P=q))?\s*>"""),
    regex.compile(r"</parameter\s*>"),
    regex.compile(r"</invoke\s*>"),
)
_ATTEMPT_TAG = regex.compile(_ATTEMPT)


class ToolCallFormatError(RuntimeError):
    """The provider emitted a call the agent must request again."""


def permitted_functions(tools: list[dict] | None, choice: str | dict | None) -> set[str]:
    names = {tool["function"]["name"] for tool in tools or ()
             if tool.get("type", "function") == "function" and (tool.get("function") or {}).get("name")}
    if isinstance(choice, dict):
        return names & {(choice.get("function") or {}).get("name")}
    return names if choice in (None, "auto", "required") else set()


def _call(index: int, name: str, arguments: dict) -> dict:
    return {
        "index": index, "id": "call_" + uuid.uuid4().hex, "type": "function",
        "function": {"name": name, "arguments": json.dumps(arguments, ensure_ascii=False, allow_nan=False)},
    }


def _unique_keys(pairs: list[tuple[str, object]]) -> dict:
    values = dict(pairs)
    if len(values) != len(pairs):
        raise ValueError("Duplicate JSON keys")
    return values


def _parse_tool_calls(block: str) -> tuple[list[tuple[str, dict]], str]:
    """Read JSON before matching the closing tag, preserving tags inside argument strings."""
    decoder = json.JSONDecoder(object_pairs_hook=_unique_keys)
    calls = []
    pos = 0
    while opening := _TOOL_TAG.match(block, pos):
        pos = opening.end()
        if opening.group().count("<tool_call") > 1 and _ORPHAN_FRAGMENT.match(block, pos):
            # A nameless YAML fragment from the repeated-tag format has no
            # callable target. Resume only at an explicit, separate boundary.
            boundary = _NEXT_TOOL.search(block, pos)
            if not boundary:
                raise ValueError
            pos = boundary.end()
            continue
        if header := _TOOL_NAME.match(block, pos):
            name = header.group()
            pos = _SPACE.match(block, header.end()).end()
            if separator := _TOOL_TAG.match(block, pos):
                pos = separator.end()
            args, pos = decoder.raw_decode(block, pos)
        else:
            document, pos = decoder.raw_decode(block, pos)
            if not isinstance(document, dict) or document.keys() != {"name", "arguments"}:
                raise ValueError
            name, args = document["name"], document["arguments"]
        close = _TOOL_END.match(block, _SPACE.match(block, pos).end())
        if not isinstance(name, str) or not isinstance(args, dict) or not close:
            raise ValueError
        calls.append((name, args))
        pos = _SPACE.match(block, close.end()).end()
    if not calls:
        raise ValueError
    return calls, block[close.end():]


def _read_invocations(block, pos, tags):
    invoke_tag, param_tag, end_param, end_invoke = tags
    calls = []
    while invoke := invoke_tag.match(block, pos):
        name = invoke["name"]
        pos = _SPACE.match(block, invoke.end()).end()
        args = {}
        while param := param_tag.match(block, pos):
            end = end_param.search(block, param.end())
            if not end or param["name"] in args:
                raise ValueError
            raw = block[param.end():end.start()]
            if _NESTED.search(raw):
                raise ValueError
            args[param["name"]] = json.loads(raw) if param["string"] == "false" else raw
            pos = _SPACE.match(block, end.end()).end()
        close = end_invoke.match(block, pos)
        if not close:
            raise ValueError
        calls.append((name, args))
        pos = _SPACE.match(block, close.end()).end()
    return calls, pos


def _parse_bare_tools(block: str) -> tuple[list[tuple[str, dict]], str]:
    timeout = _ATTEMPT_TAG.match(block)
    pos = _SPACE.match(block, timeout.end()).end() if timeout else 0
    calls, end = _read_invocations(block, pos, _BARE_TAGS)
    if not calls and (not timeout or block[pos:].startswith("<invoke")):
        raise ValueError
    # The provider's attempt_timeout is transport metadata, not a tool argument.
    return calls, block[end:]


def _parse(block: str, allowed: set[str]) -> list[dict]:
    """Parse the entire group atomically. Parameter bodies are raw text, not XML."""
    opening = _TOKEN.match(block)
    pos = _SPACE.match(block, opening.end()).end()
    calls, pos = _read_invocations(block, pos, (_INVOKE, _PARAM, _END_PARAM, _END_INVOKE))
    end = _END_GROUP.match(block, pos)
    if (not calls or not end or end[1] != opening["group"] or block[end.end():].strip()
            or any(name not in allowed for name, _ in calls)):
        raise ValueError
    return [_call(index, name, args) for index, (name, args) in enumerate(calls)]


class ToolCallMarkupFilter:
    """Keep serialized tool calls off the text stream and recover authorized calls."""

    def __init__(self, allowed: set[str]):
        self.allowed = allowed
        self.native = False
        self.code = ""
        self.thinking = False
        self.line_start = True
        self.prefix = ""
        self.parts: list[str] = []
        self.discarding = False
        self.tool_tags = False
        self.bare_tags = False
        self.rejected_call = False

    def _at_line_start(self, text: str) -> bool:
        # A quoted example, a blockquote or an inline mention is not a call.
        _, newline, tail = text.rpartition("\n")
        return (bool(newline) or self.line_start) and not tail.strip()

    @property
    def interrupted_marker(self) -> bool:
        return (not self.code and not self.thinking and self.line_start
                and self.prefix.startswith(("<｜DSML｜", "<|DSML|", "<tool_call", "<invoke", "<attempt_timeout")))

    def _feed(self, text: str) -> str:
        if self.parts:
            self.parts.append(text)
            return ""
        text = self.prefix + text
        self.prefix = ""
        visible = []
        while text:
            if self.discarding or self.thinking:
                end_pattern = _THINK_END if self.thinking else _END_GROUP
                close = end_pattern.search(text, partial=True)
                if close is None or close.partial:
                    self.prefix = "" if close is None else text[close.start():]
                    break
                self.discarding = False
                self.thinking = False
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
                elif token["think"]:
                    # Only hide reasoning in prose. Once tool markup begins,
                    # the argument bytes stay intact for the JSON decoder.
                    visible.append(text[:token.start()])
                    self.line_start = self._at_line_start(text[:token.start()])
                    self.thinking = True
                    text = text[token.end():]
                    break
                elif not self.code and self._at_line_start(text[:token.start()]):
                    visible.append(text[:token.start()])
                    self.tool_tags = bool(token["tool_open"])
                    self.bare_tags = bool(token["bare_open"])
                    if self.allowed or self.tool_tags or self.bare_tags:
                        self.parts.append(text[token.start():])
                        return "".join(visible)
                    # Summary and decision turns can still receive a serialized
                    # call. Discard its arguments without dispatching anything.
                    self.rejected_call = True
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
        if not self.allowed and not self.native:
            while self.parts:
                block = "".join(self.parts)
                self.parts.clear()
                try:
                    calls, tail = (_parse_bare_tools if self.bare_tags else _parse_tool_calls)(block)
                except (ValueError, RecursionError):
                    self.rejected_call = True
                    break
                self.rejected_call |= bool(calls)
                self.line_start = False
                visible = self._feed(tail)
                self.line_start = self._at_line_start(visible)
                message["content"] = (message.get("content") or "") + visible
        if self.prefix:
            interrupted = self.interrupted_marker
            if interrupted and self.allowed and not self.native:
                raise ToolCallFormatError("Model tool call was interrupted")
            self.rejected_call |= interrupted and not self.native
            if not self.discarding and not self.thinking and not interrupted:
                message["content"] = (message.get("content") or "") + self.prefix
            self.prefix = ""
        if not self.parts:
            if self.rejected_call and not self.native:
                choice["finish_reason"] = "tool_call_unavailable"
            return
        # Some servers also send native deltas after the serialized copy.
        if self.native:
            if choice.get("finish_reason") == "stop":
                choice["finish_reason"] = "tool_calls"
            return
        if choice.get("finish_reason") not in (None, "stop", "tool_calls"):
            raise ToolCallFormatError("Model tool call was interrupted")
        try:
            block = "".join(self.parts)
            if self.tool_tags or self.bare_tags:
                calls, tail = (_parse_bare_tools if self.bare_tags else _parse_tool_calls)(block)
                if not calls or tail.strip() or any(name not in self.allowed for name, _ in calls):
                    raise ValueError
                message["tool_calls"] = [_call(i, name, args) for i, (name, args) in enumerate(calls)]
            else:
                message["tool_calls"] = _parse(block, self.allowed)
        except (ValueError, RecursionError):
            raise ToolCallFormatError("Invalid or unavailable model tool call") from None
        # A whitespace-only delta can be consumed by a text filter before
        # the agent processes the tool calls carried on the same frame.
        if not (message.get("content") or "").strip():
            message["content"] = ""
        choice["finish_reason"] = "tool_calls"
