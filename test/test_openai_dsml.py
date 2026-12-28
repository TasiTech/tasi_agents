import json
from unittest.mock import Mock

import pytest

from src.agent.providers.llm.openai_provider import OpenAIProvider
from src.agent.providers.llm.deepseek_provider import DeepSeekProvider
from src.agent.providers.llm.vllm_provider import VLLMProvider


TOOLS = [{"type": "function", "function": {"name": name}} for name in ("shell", "echo")]
COMMAND = 'printf "示例 <>&" 2>/dev/null | head; echo "a&b"\nls -d "/tmp/*"'
BLOCK = f"""<｜DSML｜ calls>
<｜DSML｜ invoke name="shell">
<｜DSML｜ parameter name="command" string="true">{COMMAND}</｜DSML｜ parameter>
</｜DSML｜ invoke>
</｜DSML｜ calls>"""


def completion(content, *, stream, tools=TOOLS, choice="auto", finish="stop", native=None, cls=OpenAIProvider):
    provider = cls(model_name="test", config={})
    response = Mock()
    provider._post_with_retries = Mock(return_value=response)
    usage = {"total_tokens": 42}
    if stream:
        frames = [{"choices": [{"delta": {"reasoning_content": "thinking"}}]}]
        frames.extend({"choices": [{"delta": {"content": text}}]} for text in content)
        if native:
            frames.append({"choices": [{"delta": {"tool_calls": native}}]})
        if finish:
            frames.append({"choices": [{"delta": {}, "finish_reason": finish}]})
        frames.append({"choices": [], "usage": usage})
        response.iter_lines.return_value = [
            *(b"data: " + json.dumps(frame, ensure_ascii=False).encode() for frame in frames), b"data: [DONE]",
        ]
    else:
        message = {"content": "".join(content), "reasoning_content": "thinking", "tool_calls": native}
        response.json.return_value = {"choices": [{"message": message, "finish_reason": finish}], "usage": usage}
    return provider.chat_completion(messages=[], stream=stream, tools=tools, tool_choice=choice)


@pytest.mark.parametrize("cls", [OpenAIProvider, VLLMProvider, DeepSeekProvider])
@pytest.mark.parametrize("finish", ["stop", "tool_calls", None])
def test_stream_never_emits_markup_even_one_character_at_a_time(cls, finish):
    parts = list(completion(["准备检查\n", *BLOCK], stream=True, cls=cls, finish=finish))
    choices = [choice for part in parts for choice in part.choices]
    assert "".join(c.delta.content or "" for c in choices) == "准备检查\n"
    assert choices[0].delta.reasoning_content == "thinking"
    assert [c.finish_reason for c in choices if c.finish_reason] == ["tool_calls"]
    assert any(part.usage == {"total_tokens": 42} for part in parts)
    call, = [call for c in choices for call in c.delta.tool_calls]
    assert call.index == 0 and call.id and call.function.name == "shell"
    assert json.loads(call.function.arguments) == {"command": COMMAND}


@pytest.mark.parametrize("stream", [True, False])
def test_multiple_invocations_and_typed_arguments(stream):
    block = BLOCK.replace("</｜DSML｜ calls>", """<｜DSML｜ invoke name="echo">
<｜DSML｜ parameter name="text" string="true">  001  </｜DSML｜ parameter>
<｜DSML｜ parameter name="items" string="false">[1,false,null,{"a":2}]</｜DSML｜ parameter>
</｜DSML｜ invoke></｜DSML｜ calls>""").replace("｜", "|").replace(" calls>", "function_calls>")
    result = completion([block], stream=stream)
    choice = next(c for part in (result if stream else [result]) for c in part.choices if c.finish_reason)
    assert choice.finish_reason == "tool_calls"
    message = choice.delta if stream else choice.message
    assert not message.content
    first, second = message.tool_calls
    assert (first.index, second.index) == (0, 1)
    assert first.id != second.id
    assert json.loads(second.function.arguments) == {"text": "  001  ", "items": [1, False, None, {"a": 2}]}


@pytest.mark.parametrize("stream", [True, False])
def test_native_tool_calls_win_even_if_they_arrive_late(stream):
    native = [{"id": "native", "type": "function", "function": {"name": "echo", "arguments": "{}"}}]
    result = completion([BLOCK], stream=stream, native=native, finish="tool_calls")
    messages = ([c.delta for part in result for c in part.choices] if stream else [result.choices[0].message])
    assert not any(m.content for m in messages)
    assert [t.id for m in messages for t in m.tool_calls] == ["native"]


@pytest.mark.parametrize("stream", [True, False])
@pytest.mark.parametrize("text,options", [
    (BLOCK[:-12], {}), ("<｜DSML｜ cal", {}), (BLOCK, {"finish": "length"}),
    (BLOCK.replace('"shell"', '"not_declared"'), {}),
    (BLOCK.replace(COMMAND, COMMAND + '<｜DSML｜ parameter name="missing_end">'), {}),
    (BLOCK.replace('</｜DSML｜ calls>', '<｜DSML｜ invoke name="missing"></｜DSML｜ invoke></｜DSML｜ calls>'), {}),
    (BLOCK, {"choice": {"type": "function", "function": {"name": "echo"}}}),
    (BLOCK.replace('string="true"', 'string="false"'), {}),
])
def test_bad_blocks_fail_without_running_or_disclosing_arguments(stream, text, options):
    with pytest.raises(RuntimeError, match="tool call") as error:
        result = completion([text], stream=stream, **options)
        if stream:
            for frame in result:
                assert all(not c.delta.content and not c.delta.tool_calls for c in frame.choices)
    assert COMMAND not in str(error.value)


@pytest.mark.parametrize("text,options", [
    ("引用示例 " + BLOCK, {}), ("> " + BLOCK, {}),
    ("\x60\x60\x60xml\n" + BLOCK + "\n\x60\x60\x60", {}),
    ("示例 \x60" + BLOCK + "\x60", {}), ("比较 a < b 和 <div>，未完的标签 <｜D", {}),
])
def test_literal_text_is_preserved(text, options):
    messages = [c.delta for part in completion(text, stream=True, **options) for c in part.choices]
    assert not any(m.tool_calls for m in messages)
    assert "".join(m.content or "" for m in messages) == text


@pytest.mark.parametrize("stream", [True, False])
@pytest.mark.parametrize("options", [{"tools": None}, {"choice": "none"}, {"choice": "none", "cls": DeepSeekProvider}])
@pytest.mark.parametrize("suffix", ["", "\n已有结果已汇总。"])
def test_answer_only_turn_drops_dsml_without_dispatch_and_preserves_prose(stream, options, suffix):
    text = "已获取部分结果。\n" + BLOCK + suffix
    result = completion(list(text) if stream else [text], stream=stream, **options)
    messages = [c.delta for part in result for c in part.choices] if stream else [result.choices[0].message]
    assert all(not message.tool_calls for message in messages)
    assert "".join(message.content or "" for message in messages) == "已获取部分结果。\n" + suffix


@pytest.mark.parametrize("stream", [True, False])
def test_answer_only_turn_drops_incomplete_dsml(stream):
    text = "先说明当前进度。\n" + BLOCK[:-12]
    result = completion(list(text) if stream else [text], stream=stream, tools=None)
    messages = [c.delta for part in result for c in part.choices] if stream else [result.choices[0].message]
    assert "".join(message.content or "" for message in messages) == "先说明当前进度。\n"


def test_incomplete_transport_does_not_dispatch_even_a_closed_block():
    provider = OpenAIProvider(model_name="fixture", config={})
    response = Mock()
    frame = {"choices": [{"delta": {"content": BLOCK}}]}
    response.iter_lines.return_value = [b"data: " + json.dumps(frame).encode()]
    provider._post_with_retries = Mock(return_value=response)
    with pytest.raises(RuntimeError, match="unexpectedly"):
        for part in provider.chat_completion(messages=[], tools=TOOLS, stream=True):
            assert not part.choices[0].delta.tool_calls


def test_nonstream_thinking_prose_and_command():
    text = "<think>" + BLOCK + "</think>准备检查\n" + BLOCK
    result = completion([text], stream=False)
    message = result.choices[0].message
    assert message.content == "准备检查\n" and message.reasoning_content == "thinking"
    assert len(message.tool_calls) == 1
    assert json.loads(message.tool_calls[0].function.arguments)["command"] == COMMAND
    assert result.usage == {"total_tokens": 42}


def test_calls_in_last_frame_and_independent_choices():
    provider = OpenAIProvider(model_name="fixture", config={})
    response = Mock()
    frames = [
        {"choices": [{"index": 0, "delta": {"content": "<｜DSM"}},
                     {"index": 1, "delta": {"content": "literal"}}]},
        {"choices": [{"index": 0, "delta": {"content": BLOCK[5:]}, "finish_reason": "stop"},
                     {"index": 1, "delta": {"content": " answer"}, "finish_reason": "stop"}]},
    ]
    response.iter_lines.return_value = [b"data: " + json.dumps(frame).encode() for frame in frames]
    provider._post_with_retries = Mock(return_value=response)
    start, end = provider.chat_completion(messages=[], stream=True, tools=TOOLS)
    assert not start.choices[0].delta.content and not end.choices[0].delta.content
    assert end.choices[0].finish_reason == "tool_calls"
    assert json.loads(end.choices[0].delta.tool_calls[0].function.arguments)["command"] == COMMAND
    assert start.choices[1].delta.content + end.choices[1].delta.content == "literal answer"
    assert end.choices[1].finish_reason == "stop"


XML_ARGS = {"command": 'printf "%s\\n" "</tool_call> <tool_call> &"', "timeout": 10}
XML_JSON = f'<tool_call>{json.dumps({"name": "shell", "arguments": XML_ARGS})}</tool_call>'
XML_REPEATED = f'<tool_call><tool_call>\nshell\n<tool_call><tool_call>\n{json.dumps(XML_ARGS)}\n</tool_call>'
XML_ORPHAN = '<tool_call><tool_call>\n---\\npaths: \\".skills/pptx/scripts/html2pptx.js\\"\n\n---\n\n'

BARE_XML = ('<attempt_timeout>60</attempt_timeout>\n<invoke name="echo">\n'
            '<parameter name="text">Two lines\n  keep <, > and &</parameter>\n</invoke>')


@pytest.mark.parametrize("stream", [True, False])
@pytest.mark.parametrize("prefix", ["", "<attempt_timeout>60</attempt_timeout>\n"])
def test_bare_invocation_is_recovered_only_as_an_allowed_tool(stream, prefix):
    text = "准备处理。\n" + prefix + BARE_XML.split("\n", 1)[1]
    result = completion(list(text) if stream else [text], stream=stream)
    parts = [choice for frame in (result if stream else [result]) for choice in frame.choices]
    messages = [choice.delta if stream else choice.message for choice in parts]
    assert "".join(message.content or "" for message in messages) == "准备处理。\n"
    call, = [call for message in messages for call in message.tool_calls]
    assert call.function.name == "echo"
    assert json.loads(call.function.arguments) == {"text": "Two lines\n  keep <, > and &"}
    assert parts[-1].finish_reason == "tool_calls"


@pytest.mark.parametrize("stream", [True, False])
def test_bare_invocation_is_not_executed_or_disclosed_in_summary_mode(stream):
    text = "已有结果。\n" + BARE_XML.replace('"echo"', '"python"') + "\n仍有一步未完成。"
    result = completion(list(text) if stream else [text], stream=stream, tools=None)
    parts = [choice for frame in (result if stream else [result]) for choice in frame.choices]
    messages = [choice.delta if stream else choice.message for choice in parts]
    assert all(not message.tool_calls for message in messages)
    assert "".join(message.content or "" for message in messages) == "已有结果。\n仍有一步未完成。"
    assert parts[-1].finish_reason == "tool_call_unavailable"


def test_bare_unavailable_tool_and_incomplete_invocation_are_rejected():
    for block in (BARE_XML.replace('"echo"', '"python"'), BARE_XML.removesuffix("</invoke>")):
        with pytest.raises(RuntimeError, match="tool call"):
            list(completion(list(block), stream=True))


def test_bare_invocations_in_code_examples_stay_literal():
    text = "```xml\n" + BARE_XML + "\n```"
    messages = [choice.delta for part in completion(list(text), stream=True) for choice in part.choices]
    assert not any(message.tool_calls for message in messages)
    assert "".join(message.content or "" for message in messages) == text


@pytest.mark.parametrize("text", [XML_JSON, XML_REPEATED, XML_ORPHAN + XML_REPEATED])
@pytest.mark.parametrize("stream,finish", [(False, "stop"), (True, "stop"), (True, None)])
def test_xml_tool_markup_recovers_only_the_explicit_call(text, stream, finish):
    raw = "正在准备演示文稿。\n" + text
    result = completion(list(raw) if stream else [raw], stream=stream, finish=finish)
    messages = [c.delta for part in result for c in part.choices] if stream else [result.choices[0].message]
    assert "".join(message.content or "" for message in messages) == "正在准备演示文稿。\n"
    call, = [item for message in messages for item in message.tool_calls]
    assert call.function.name == "shell" and json.loads(call.function.arguments) == XML_ARGS


@pytest.mark.parametrize("stream", [True, False])
def test_xml_can_recover_multiple_complete_calls_in_order(stream):
    another = '<tool_call>\necho\n{"text":"second"}\n</tool_call>'
    result = completion([XML_JSON, "\n", another], stream=stream)
    messages = [c.delta for part in result for c in part.choices] if stream else [result.choices[0].message]
    calls = [item for message in messages for item in message.tool_calls]
    assert [(item.index, item.function.name) for item in calls] == [(0, "shell"), (1, "echo")]
    assert json.loads(calls[1].function.arguments) == {"text": "second"}


@pytest.mark.parametrize("stream", [True, False])
@pytest.mark.parametrize("text,options", [
    (XML_ORPHAN, {}),
    (XML_JSON[:-12], {}),
    (XML_JSON, {"finish": "length"}),
    (XML_JSON, {"choice": {"type": "function", "function": {"name": "echo"}}}),
    (XML_JSON.replace('"shell"', '"unavailable"') + "\n" + XML_JSON, {}),
    ('<tool_call>shell\n{"command":"first","command":"second"}</tool_call>', {}),
    ('<tool_call><tool_call>\n{"command":"no name"}\n</tool_call>', {}),
    (XML_JSON + "\n普通正文", {}),
])
def test_xml_rejects_incomplete_or_unavailable_calls_without_leaking_markup(stream, text, options):
    with pytest.raises(RuntimeError, match="tool call") as error:
        result = completion(list(text) if stream else [text], stream=stream, **options)
        if stream:
            for frame in result:
                assert all(not c.delta.content and not c.delta.tool_calls for c in frame.choices)
    assert "html2pptx.js" not in str(error.value)


@pytest.mark.parametrize("stream", [True, False])
def test_xml_preserves_quoted_examples_and_blocks_tools_in_answer_only_turns(stream):
    displayed = "```xml\n" + XML_JSON + "\n```\n"
    content = displayed + XML_JSON + "\n继续给出结果。\n" + XML_REPEATED + "\n完成。"
    result = completion(list(content) if stream else [content], stream=stream, tools=None)
    messages = [c.delta for part in result for c in part.choices] if stream else [result.choices[0].message]
    assert "".join(message.content or "" for message in messages) == displayed + "\n继续给出结果。\n\n完成。"
    assert all(not message.tool_calls for message in messages)


@pytest.mark.parametrize("stream", [True, False])
def test_xml_does_not_interpret_hidden_thinking_or_modify_json_arguments(stream):
    command = 'printf "<think>literal code</think>"'
    visible = f'<tool_call>{json.dumps({"name": "shell", "arguments": {"command": command}})}</tool_call>'
    content = "<Think>隐藏文本\n" + XML_REPEATED + "\n</Think>准备检查\n" + visible
    result = completion(list(content) if stream else [content], stream=stream)
    messages = [c.delta for part in result for c in part.choices] if stream else [result.choices[0].message]
    assert "".join(message.content or "" for message in messages) == "准备检查\n"
    call, = [item for message in messages for item in message.tool_calls]
    assert call.function.name == "shell" and json.loads(call.function.arguments) == {"command": command}


@pytest.mark.parametrize("stream", [True, False])
def test_native_calls_beat_a_duplicate_xml_call(stream):
    native = [{"id": "native", "type": "function", "function": {"name": "echo", "arguments": "{}"}}]
    result = completion([XML_ORPHAN, XML_REPEATED], stream=stream, native=native, finish="tool_calls")
    messages = [c.delta for part in result for c in part.choices] if stream else [result.choices[0].message]
    assert [item.id for message in messages for item in message.tool_calls] == ["native"]
    assert all(not message.content for message in messages)
