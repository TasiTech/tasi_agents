import json
import threading
import time
from types import SimpleNamespace
from pathlib import Path

import pytest

from src.agent.base_agent import (
    BaseAgent,
    delegated_agent_args,
    normalize_response_language,
    response_language_instruction,
)
from src.agent.prompt_builder import build_agent_prompt
from src.agent.loop_agent import _REASONING_ARG_KEYS
from src.agent.loop_agent import DEFAULT_TOOL_ITERATIONS, LoopAgent
from src.agent.tools.base_tool import ToolResult
from src.common.messages import ChunkMessage

pytestmark = pytest.mark.usefixtures("development_tools")


def _response_with_content(content: str):
    return SimpleNamespace(
        choices=[
            SimpleNamespace(
                message=SimpleNamespace(content=content),
            )
        ]
    )


def _stream_delta(content=None, tool_calls=None, reasoning_content=""):
    values = {"content": content, "reasoning_content": reasoning_content}
    return SimpleNamespace(
        content=content,
        tool_calls=tool_calls or [],
        get=lambda key, default=None: values.get(key, default),
    )


def _stream_chunk(content=None, tool_calls=None, finish_reason=None, reasoning_content=""):
    return SimpleNamespace(
        choices=[
            SimpleNamespace(
                delta=_stream_delta(content=content, tool_calls=tool_calls, reasoning_content=reasoning_content),
                finish_reason=finish_reason,
            )
        ]
    )


def _tool_call_chunk(tool_name="echo", arguments='{"text":"hello"}'):
    return _stream_chunk(
        tool_calls=[
            SimpleNamespace(
                index=0,
                id="call_1",
                function=SimpleNamespace(name=tool_name, arguments=arguments),
            )
        ],
        finish_reason="tool_calls",
    )


def _prepare_loop_agent_for_generate(agent):
    class EchoTool:
        name = "echo"
        description = "Echo a test message."
        type = "skill"

        def execute(self, **kwargs):
            return ToolResult(success=True, content=f"echo: {kwargs.get('text', '')}")

    agent.name = "loop"
    agent.user_id = "u"
    agent.session_id = "s"
    agent.instruction = ""
    agent.use_emotion = False
    agent.language = None
    agent.args = {}
    agent.tools = [EchoTool()]
    agent.tool_calls = []
    agent._get_context = lambda *args, **kwargs: "system"  # type: ignore[attr-defined]
    agent._build_messages = lambda *args, **kwargs: [{"role": "user", "content": "question"}]  # type: ignore[attr-defined]
    agent._root_reasoning_llm_kwargs = lambda: {}  # type: ignore[attr-defined]
    agent._persist_session_system_prompt = lambda *args, **kwargs: None  # type: ignore[attr-defined]
    agent._persist_session_usage = lambda *args, **kwargs: None  # type: ignore[attr-defined]
    agent._persist_session_tool_calls = lambda *args, **kwargs: None  # type: ignore[attr-defined]
    agent._persist_session_tool_result = lambda *args, **kwargs: None  # type: ignore[attr-defined]
    agent._extract_emotion_from_stream = lambda content, emotion, pending: {  # type: ignore[attr-defined]
        "emit": True,
        "content": content,
        "emotion": emotion,
        "pending_text": pending,
    }
    agent._save_to_memory = lambda *args, **kwargs: None  # type: ignore[attr-defined]


def test_decide_termination_accepts_plain_text_final_answer() -> None:
    agent = object.__new__(LoopAgent)
    agent._call_llm = lambda *args, **kwargs: _response_with_content(  # type: ignore[attr-defined]
        "北京今日天气已整理完毕。如需其他帮助，随时说！"
    )

    should_terminate = agent.decide_termination(
        "北京天气",
        history_messages=[
            {"role": "user", "content": "北京天气"},
            {"role": "assistant", "content": "北京今日天气已整理完毕。如需其他帮助，随时说！"},
        ],
    )

    assert should_terminate is True


def test_decide_termination_accepts_yes_answer() -> None:
    agent = object.__new__(LoopAgent)
    agent._call_llm = lambda *args, **kwargs: _response_with_content(  # type: ignore[attr-defined]
        "是"
    )

    should_terminate = agent.decide_termination(
        "北京天气",
        history_messages=[
            {"role": "assistant", "content": "北京今日天气已整理完毕。如需其他帮助，随时说！"},
        ],
    )

    assert should_terminate is True


def test_decide_termination_accepts_no_answer() -> None:
    agent = object.__new__(LoopAgent)
    agent._call_llm = lambda *args, **kwargs: _response_with_content(  # type: ignore[attr-defined]
        "否"
    )

    should_terminate = agent.decide_termination(
        "生成报告",
        history_messages=[
            {"role": "assistant", "content": "我正在处理中，请稍后。"},
        ],
    )

    assert should_terminate is False


def test_decide_termination_detects_need_user_input_from_plain_text() -> None:
    agent = object.__new__(LoopAgent)
    agent._call_llm = lambda *args, **kwargs: _response_with_content(  # type: ignore[attr-defined]
        "我可以继续，但请确认是否允许安装依赖。请回复 1 或 2。"
    )

    should_terminate = agent.decide_termination(
        "生成 PDF",
        history_messages=[
            {"role": "assistant", "content": "我可以继续，但请确认是否允许安装依赖。请回复 1 或 2。"},
        ],
    )

    assert should_terminate is True


def test_decide_termination_keeps_running_for_progress_update() -> None:
    agent = object.__new__(LoopAgent)
    agent._call_llm = lambda *args, **kwargs: _response_with_content(  # type: ignore[attr-defined]
        "我正在处理中，请稍后。"
    )

    should_terminate = agent.decide_termination(
        "生成报告",
        history_messages=[
            {"role": "assistant", "content": "我正在处理中，请稍后。"},
        ],
    )

    assert should_terminate is False


def test_base_agent_forwards_response_format_to_provider() -> None:
    captured = {}

    class DummyProvider:
        def chat_completion(self, **kwargs):
            captured.update(kwargs)
            return "ok"

    agent = object.__new__(BaseAgent)
    agent.llm_config = {}
    agent.model_name = "MiniMax-M2.7"
    agent.llm_provider = DummyProvider()
    agent.args = {"llm_timeout": 10}

    result = agent._call_llm(
        [{"role": "user", "content": "json please"}],
        stream=False,
        response_format={"type": "json_object"},
    )

    assert result == "ok"
    assert captured["response_format"] == {"type": "json_object"}


def test_base_agent_does_not_override_provider_timeout_by_default() -> None:
    captured = {}

    class DummyProvider:
        def chat_completion(self, **kwargs):
            captured.update(kwargs)
            return "ok"

    agent = object.__new__(BaseAgent)
    agent.llm_config = {"timeout": 60}
    agent.model_name = "deepseek-v4.1-flash"
    agent.llm_provider = DummyProvider()
    agent.args = {}

    result = agent._call_llm([{"role": "user", "content": "hello"}], stream=False)

    assert result == "ok"
    assert captured["timeout"] is None


def test_base_agent_forwards_explicit_llm_timeout_override() -> None:
    captured = {}

    class DummyProvider:
        def chat_completion(self, **kwargs):
            captured.update(kwargs)
            return "ok"

    agent = object.__new__(BaseAgent)
    agent.llm_config = {"timeout": 60}
    agent.model_name = "deepseek-v4.1-flash"
    agent.llm_provider = DummyProvider()
    agent.args = {"llm_timeout": 15}

    result = agent._call_llm([{"role": "user", "content": "hello"}], stream=False)

    assert result == "ok"
    assert captured["timeout"] == 15


def test_root_agent_decide_termination_forwards_configured_reasoning_mode() -> None:
    captured = {}
    agent = object.__new__(LoopAgent)
    agent.reasoning_enabled = False

    def fake_call_llm(*args, **kwargs):
        captured.update(kwargs)
        return _response_with_content("yes")

    agent._call_llm = fake_call_llm  # type: ignore[attr-defined]

    assert agent.decide_termination(
        "question",
        history_messages=[{"role": "assistant", "content": "answer"}],
    ) is True
    assert captured["reasoning_enabled"] is False


def test_base_agent_resolves_reasoning_aliases() -> None:
    agent = object.__new__(BaseAgent)
    agent.args = {"enable_thinking": "off"}

    assert agent._reasoning_llm_kwargs(default=True) == {"reasoning_enabled": False}


def test_base_agent_defaults_reasoning_off() -> None:
    agent = object.__new__(BaseAgent)
    agent.args = {}

    assert agent._reasoning_llm_kwargs(default=False) == {"reasoning_enabled": False}


def test_response_language_instruction_strongly_enforces_english() -> None:
    instruction = response_language_instruction("English")

    assert "respond only in English" in instruction
    assert "Do not answer in Chinese" in instruction


def test_response_language_auto_does_not_force_language() -> None:
    assert normalize_response_language("Auto") is None
    assert response_language_instruction("Auto") == ""


def test_delegated_agent_args_preserve_language_but_remove_runtime_flags() -> None:
    args = {
        "language": "English",
        "use_emotion": True,
        "use_knowledge_base": True,
        "reasoning_enabled": False,
        "enable_thinking": False,
    }

    delegated = delegated_agent_args(args, *_REASONING_ARG_KEYS)

    assert delegated["language"] == "English"
    assert delegated["use_knowledge_base"] is True
    assert "use_emotion" not in delegated
    assert "reasoning_enabled" not in delegated
    assert "enable_thinking" not in delegated


def test_root_agent_from_config_loads_only_configured_tools(monkeypatch) -> None:
    captured = {}

    class DummyToolsManager:
        def get_tools(self, tool_names=None):
            captured["tool_names"] = tool_names
            return [SimpleNamespace(name=name) for name in (tool_names or [])]

    monkeypatch.setattr("src.agent.loop_agent.ToolsManager.get_instance", lambda user_id=None: DummyToolsManager())

    agent = LoopAgent.from_config(
        {
            "agent_class": "LoopAgent",
            "name": "root",
            "instruction": "",
            "tools": [{"name": "python"}, {"name": "skills.travel"}],
        },
        user_id="u",
        session_id="s",
        args={},
    )

    assert captured["tool_names"] == ["python", "skills.travel"]
    assert [tool.name for tool in agent.tools] == ["python", "skills.travel"]


def test_root_agent_from_config_all_tool_marker_loads_everything(monkeypatch) -> None:
    captured = {}

    class DummyToolsManager:
        def get_tools(self, tool_names=None):
            captured["tool_names"] = tool_names
            return [SimpleNamespace(name="python"), SimpleNamespace(name="skills.travel")]

    monkeypatch.setattr("src.agent.loop_agent.ToolsManager.get_instance", lambda user_id=None: DummyToolsManager())

    agent = LoopAgent.from_config(
        {
            "agent_class": "LoopAgent",
            "name": "root",
            "instruction": "",
            "tools": [{"name": "ALL"}],
        },
        user_id="u",
        session_id="s",
        args={},
    )

    assert captured["tool_names"] is None
    assert [tool.name for tool in agent.tools] == ["python", "skills.travel"]


def test_root_agent_from_config_allows_empty_tool_selection(monkeypatch) -> None:
    class DummyToolsManager:
        def get_tools(self, tool_names=None):
            raise AssertionError("empty configured tools should not load all tools")

    monkeypatch.setattr("src.agent.loop_agent.ToolsManager.get_instance", lambda user_id=None: DummyToolsManager())

    agent = LoopAgent.from_config(
        {
            "agent_class": "LoopAgent",
            "name": "root",
            "instruction": "",
            "tools": [],
        },
        user_id="u",
        session_id="s",
        args={},
    )

    assert agent.tools == []


def test_root_agent_from_config_preserves_kb_search_settings(monkeypatch) -> None:
    class DummyToolsManager:
        def get_tools(self, tool_names=None):
            return [SimpleNamespace(name=name) for name in (tool_names or [])]

    monkeypatch.setattr("src.agent.loop_agent.ToolsManager.get_instance", lambda user_id=None: DummyToolsManager())

    agent = LoopAgent.from_config(
        {
            "agent_class": "LoopAgent",
            "name": "root",
            "instruction": "",
            "tools": [{"name": "kb_search"}],
            "kb_search": {
                "enabled": True,
                "kb_id": "kb_docs",
                "doc_ids": ["doc_1", "doc_2"],
                "top_k": 7,
                "retrieval_type": "rt_hybrid",
                "retrieval_threshold": 0.35,
            },
        },
        user_id="u",
        session_id="s",
        args={},
    )

    assert agent.args["kb_search"] == {
        "enabled": True,
        "kb_id": "kb_docs",
        "doc_ids": ["doc_1", "doc_2"],
        "top_k": 7,
        "retrieval_type": "rt_hybrid",
        "retrieval_threshold": 0.35,
    }


@pytest.mark.parametrize("summary", ["summary", ""])
def test_loop_agent_generates_fallback_summary_when_tool_call_exhausts_iterations(summary) -> None:
    agent = object.__new__(LoopAgent)
    _prepare_loop_agent_for_generate(agent)
    agent._max_iterations = 1
    persisted = {}

    agent._call_llm = lambda *args, **kwargs: [_tool_call_chunk()]  # type: ignore[attr-defined]
    agent.make_summary = lambda *args, **kwargs: [  # type: ignore[attr-defined]
        ChunkMessage(chunk_type="final_chunk", data_type="text", content=summary, time="now", agent_name="loop")
    ] if summary else []
    agent._persist_session_assistant_message = lambda content, **kwargs: persisted.update(  # type: ignore[attr-defined]
        {"content": content, "reasoning_content": kwargs.get("reasoning_content", "")}
    )

    chunks = list(agent.generate("question"))

    expected = summary or "本轮已达到工具执行轮次上限，已获取的工具结果见上方。"
    assert [chunk.content for chunk in chunks if chunk.chunk_type == "final_chunk"] == [expected]
    assert persisted == {"content": expected, "reasoning_content": ""}


@pytest.mark.parametrize("explicit_limit", [False, True])
def test_loop_repairs_failed_process_at_the_default_budget_only(explicit_limit):
    agent = object.__new__(LoopAgent)
    _prepare_loop_agent_for_generate(agent)
    agent._max_iterations = DEFAULT_TOOL_ITERATIONS
    if explicit_limit:
        agent.args["max_iterations"] = DEFAULT_TOOL_ITERATIONS
    agent._select_starting_skills = lambda *args: []
    agent._generate_followup_questions = lambda *args, **kwargs: []
    agent._persist_session_assistant_message = lambda *args, **kwargs: None
    calls = []
    executions = []

    def model(messages, *, with_tools=True, **kwargs):
        calls.append(with_tools)
        if not with_tools:
            return [_stream_chunk(content="Report ready.", finish_reason="stop")]
        if len(calls) == DEFAULT_TOOL_ITERATIONS + 1:
            assert "correcting the failed tool call" in messages[0]["content"]
            assert "chart API" in messages[-1]["content"]
        return [_tool_call_chunk(arguments=json.dumps({"text": str(len(calls))}))]

    def execute(call):
        executions.append(json.loads(call["function"]["arguments"])["text"])
        if len(executions) == DEFAULT_TOOL_ITERATIONS:
            return ToolResult.from_process(1, "", "chart API", error="chart API")
        return ToolResult(success=True, content="Verified output")

    agent._call_llm = model
    agent._execute_tool = execute
    text = "".join(chunk.content for chunk in agent.generate("Generate the report") if chunk.data_type == "text")
    if explicit_limit:
        assert calls == [True] * DEFAULT_TOOL_ITERATIONS
        assert "还有工具步骤未执行成功" in text
    else:
        assert calls == [True] * (DEFAULT_TOOL_ITERATIONS + 1) + [False]
        assert executions == [str(i) for i in range(1, DEFAULT_TOOL_ITERATIONS + 2)]
        assert text == "Report ready."


def test_loop_summary_discards_a_promise_accompanying_a_serialized_call():
    agent = object.__new__(LoopAgent)
    _prepare_loop_agent_for_generate(agent)
    agent._call_llm = lambda *args, **kwargs: [
        _stream_chunk(content="I'll fix the chart and regenerate it."),
        _stream_chunk(finish_reason="tool_call_unavailable"),
    ]
    assert list(agent.make_summary("Make a report", "System")) == []


def test_loop_agent_skips_summary_when_tool_result_gets_final_answer() -> None:
    agent = object.__new__(LoopAgent)
    _prepare_loop_agent_for_generate(agent)
    agent._max_iterations = 2
    persisted = {}
    responses = iter([[_tool_call_chunk()], [_stream_chunk(content="answer", finish_reason="stop")]])

    agent._call_llm = lambda *args, stream=True, **kwargs: (  # type: ignore[attr-defined]
        next(responses) if stream else _response_with_content('{"skills":[]}')
    )
    agent.decide_termination = lambda *args, **kwargs: True  # type: ignore[attr-defined]
    agent._generate_followup_questions = lambda *args, **kwargs: []
    agent.make_summary = lambda *args, **kwargs: (_ for _ in ()).throw(  # type: ignore[attr-defined]
        AssertionError("summary should only run when max iterations end after tool calls")
    )
    agent._persist_session_assistant_message = lambda content, **kwargs: persisted.update(  # type: ignore[attr-defined]
        {"content": content, "reasoning_content": kwargs.get("reasoning_content", "")}
    )

    chunks = list(agent.generate("question"))

    assert [chunk.content for chunk in chunks if chunk.chunk_type == "final_chunk"] == ["answer"]
    assert persisted == {"content": "answer", "reasoning_content": ""}


def test_loop_agent_counts_reasoning_only_stream_as_assistant_response() -> None:
    agent = object.__new__(LoopAgent)
    _prepare_loop_agent_for_generate(agent)
    agent._max_iterations = 1
    agent.tools = []
    persisted = {}
    termination_history = {}

    agent._call_llm = lambda *args, **kwargs: [_stream_chunk(reasoning_content="thinking", finish_reason="stop")]  # type: ignore[attr-defined]

    def decide_termination(query, history_messages):
        termination_history["messages"] = history_messages
        return True

    agent.decide_termination = decide_termination  # type: ignore[attr-defined]
    agent._generate_followup_questions = lambda *args, **kwargs: []  # type: ignore[attr-defined]
    agent._persist_session_assistant_message = lambda content, **kwargs: persisted.update(  # type: ignore[attr-defined]
        {"content": content, "reasoning_content": kwargs.get("reasoning_content", "")}
    )

    chunks = list(agent.generate("question"))

    assert [chunk.content for chunk in chunks if chunk.chunk_type == "final_chunk" and chunk.data_type == "text"] == []
    assert termination_history["messages"][-1] == {
        "role": "assistant",
        "content": "",
        "reasoning_content": "thinking",
    }
    assert persisted == {"content": "", "reasoning_content": "thinking"}


def test_loop_agent_memory_save_does_not_block_response_completion() -> None:
    agent = object.__new__(LoopAgent)
    _prepare_loop_agent_for_generate(agent)
    agent._max_iterations = 1
    agent.tools = []
    agent.memory = object()
    started = threading.Event()
    release = threading.Event()

    def blocking_memory_save(*args, **kwargs):
        started.set()
        release.wait(timeout=1)

    agent._call_llm = lambda *args, **kwargs: [_stream_chunk(content="answer", finish_reason="stop")]  # type: ignore[attr-defined]
    agent.decide_termination = lambda *args, **kwargs: True  # type: ignore[attr-defined]
    agent._generate_followup_questions = lambda *args, **kwargs: []  # type: ignore[attr-defined]
    agent._persist_session_assistant_message = lambda *args, **kwargs: None  # type: ignore[attr-defined]
    agent._save_to_memory = blocking_memory_save  # type: ignore[method-assign]

    started_at = time.monotonic()
    chunks = list(agent.generate("question"))
    elapsed = time.monotonic() - started_at
    release.set()

    assert [chunk.content for chunk in chunks if chunk.chunk_type == "final_chunk" and chunk.data_type == "text"] == ["answer"]
    assert started.wait(timeout=0.5)
    assert elapsed < 0.5


def test_loop_agent_filters_think_content_from_streamed_text() -> None:
    agent = object.__new__(LoopAgent)
    _prepare_loop_agent_for_generate(agent)
    agent._max_iterations = 1
    agent.tools = []
    agent._generate_followup_questions = lambda *args, **kwargs: []  # type: ignore[attr-defined]
    agent._persist_session_assistant_message = lambda *args, **kwargs: None  # type: ignore[attr-defined]
    agent.decide_termination = lambda *args, **kwargs: True  # type: ignore[attr-defined]
    agent._call_llm = lambda *args, **kwargs: [  # type: ignore[attr-defined]
        _stream_chunk(content="<think>hidden"),
        _stream_chunk(content="</think>answer", finish_reason="stop"),
    ]

    chunks = list(agent.generate("question"))

    assert [chunk.content for chunk in chunks if chunk.chunk_type == "final_chunk" and chunk.data_type == "text"] == ["answer"]


def test_loop_agent_does_not_stream_raw_citation_payload_as_text() -> None:
    class CitationTool:
        name = "echo"
        description = "Return a test citation."
        type = "skill"

        def execute(self, **kwargs):
            return ToolResult(
                success=True,
                content=json.dumps(
                    {
                        "items": [{"citation_id": "cite_1", "content": "Source text"}],
                        "citations": [{"id": "cite_1", "type": "kb_chunk", "content": "Source text"}],
                    }
                ),
            )

    agent = object.__new__(LoopAgent)
    _prepare_loop_agent_for_generate(agent)
    agent._max_iterations = 2
    agent.tools = [CitationTool()]
    agent.decide_termination = lambda *args, **kwargs: True  # type: ignore[attr-defined]
    agent._generate_followup_questions = lambda *args, **kwargs: []  # type: ignore[attr-defined]
    agent._persist_session_assistant_message = lambda *args, **kwargs: None  # type: ignore[attr-defined]
    responses = iter(
        [
            [_tool_call_chunk()],
            [
                _stream_chunk(content="Alpha improved.[^cite_1] "),
                _stream_chunk(content='[{"id"'),
                _stream_chunk(content=': "cite_1", "index": 1}]', finish_reason="stop"),
            ],
        ]
    )

    agent._call_llm = lambda *args, stream=True, **kwargs: (  # type: ignore[attr-defined]
        next(responses) if stream else _response_with_content('{"skills":[]}')
    )

    chunks = list(agent.generate("question"))
    text = "".join(
        chunk.content
        for chunk in chunks
        if chunk.chunk_type == "final_chunk" and chunk.data_type == "text"
    )
    citation_chunks = [
        chunk for chunk in chunks if chunk.chunk_type == "final_chunk" and chunk.data_type == "citations"
    ]

    assert text == "Alpha improved.[^cite_1]"
    assert len(citation_chunks) == 1
    assert json.loads(citation_chunks[0].content)[0]["id"] == "cite_1"


def test_kb_search_tool_uses_agent_kb_search_settings() -> None:
    captured = {}

    class CapturingKBSearchTool:
        name = "kb_search"

        def execute(self, **kwargs):
            captured.update(kwargs)
            return ToolResult(success=True, content="ok")

    agent = object.__new__(LoopAgent)
    agent.user_id = "u"
    agent.tools = [CapturingKBSearchTool()]
    agent.args = {
        "kb_search": {
            "enabled": True,
            "kb_id": "kb_docs",
            "doc_ids": ["doc_1"],
            "top_k": 5,
            "retrieval_type": "rt_keyword",
            "retrieval_threshold": 0.42,
        }
    }

    result = agent._execute_tool(
        {
            "function": {
                "name": "kb_search",
                "arguments": json.dumps({"query": "refund policy", "kb_id": "kb_model"}),
            }
        }
    )

    assert result.success is True
    assert captured == {
        "query": "refund policy",
        "user_id": "u",
        "kb_id": "kb_docs",
        "doc_ids": ["doc_1"],
        "top_k": 5,
        "retrieval_type": "rt_keyword",
        "retrieval_threshold": 0.42,
    }


def test_kb_search_tool_skips_when_agent_kb_search_is_disabled() -> None:
    class DisabledKBSearchTool:
        name = "kb_search"

        def execute(self, **kwargs):
            raise AssertionError("disabled kb_search should not execute")

    agent = object.__new__(LoopAgent)
    agent.user_id = "u"
    agent.tools = [DisabledKBSearchTool()]
    agent.args = {"kb_search": {"enabled": False}}

    result = agent._execute_tool(
        {
            "function": {
                "name": "kb_search",
                "arguments": json.dumps({"query": "refund policy"}),
            }
        }
    )

    assert result.success is False
    assert result.error == "Knowledge base search is disabled for this agent."


def test_tool_result_trace_shows_no_output_placeholder() -> None:
    agent = object.__new__(LoopAgent)

    trace = agent._format_tool_result_trace(ToolResult(success=True, content=""))

    assert trace == "Tool result:\n(no output)"


def test_tool_call_trace_includes_arguments() -> None:
    agent = object.__new__(LoopAgent)

    trace = agent._format_tool_call_trace(
        "shell",
        {"function": {"arguments": "{\"command\":\"git status\"}"}},
    )

    assert "Executing tool: shell" in trace
    assert '"command": "git status"' in trace


@pytest.mark.parametrize(
    "query, selected, should_load",
    [
        ("整理一份年度报告", ["other-user", "report-writer", "report-writer"], True),
        ("$report-writer 整理一份年度报告", None, True),
        ("你好", [], False),
        ("整理一份年度报告", ["other-user"], False),
        ("整理一份年度报告", "provider_error", False),
    ],
)
def test_loop_agent_preloads_only_matching_equipped_skills(query, selected, should_load):
    from src.agent.providers.llm.deepseek_provider import DeepSeekProvider
    from src.agent.vm.client import _model_arguments

    agent = object.__new__(LoopAgent)
    _prepare_loop_agent_for_generate(agent)
    agent._max_iterations = 1
    agent.tools = [SimpleNamespace(name="report-writer", description="Write and format reports.", type="skill")]
    image = {"type": "image_url", "image_url": {"url": "data:image/png;base64,fixture"}}
    agent._build_messages = lambda *args, **kwargs: [{"role": "user", "content": [{"type": "text", "text": query}, image]}]
    agent.decide_termination = lambda *args, **kwargs: True
    agent._generate_followup_questions = lambda *args, **kwargs: []
    agent._persist_session_assistant_message = lambda *args, **kwargs: None
    agent._save_to_memory_async = lambda *args, **kwargs: None
    calls = []
    selections = []
    loaded = "Use the organization's annual report template."

    def load(call):
        assert call["function"]["name"] == "load_skill"
        calls.append(json.loads(call["function"]["arguments"])["name"])
        return ToolResult(success=True, content=loaded)

    def completion(messages, *, stream=True, **kwargs):
        if not stream:
            assert kwargs["with_tools"] is False
            assert _model_arguments({"messages": messages, "response_format": kwargs["response_format"]})[
                "response_format"] == {"type": "json_object"}
            assert "report-writer" in json.loads(messages[-1]["content"])["available_skills"]
            assert loaded not in messages[-1]["content"]
            selections.append(True)
            if selected == "provider_error":
                raise RuntimeError("Temporary fixture outage")
            return _response_with_content(json.dumps({"skills": selected}))
        deepseek = DeepSeekProvider(model_name="fixture", config={})
        normalized = deepseek._normalize_messages_for_deepseek(messages)
        assert [message["role"] for message in normalized] == ["user"]
        parts = normalized[-1]["content"]
        assert parts[-2:] == [{"type": "text", "text": query}, image]
        assert (loaded in parts[0]["text"]) is should_load
        return [_stream_chunk(content="Done", finish_reason="stop")]

    agent._execute_tool = load
    agent._call_llm = completion
    assert [c.content for c in agent.generate(query) if c.data_type == "text"] == ["Done"]
    assert selections == ([] if selected is None else [True])
    assert calls == (["report-writer"] if should_load else [])


def test_agent_prompt_lists_skills_without_paths_or_function_schemas() -> None:
    skill_tool = SimpleNamespace(
        name="docx",
        display_name="docx",
        description="Work with DOCX files.",
        type="skill",
        metadata={"category": "docs/office"},
        _skill_dir=Path("resource/skills/docs/office/document-skills/docx").resolve(),
    )

    prompt = build_agent_prompt(
        agent_name="default",
        agent_kind="root",
        instruction="You are helpful.",
        tools=[skill_tool],
    )

    assert "Installed Skills Index" in prompt
    assert "call load_skill with the skill name" in prompt
    assert "ref_path" in prompt
    assert "- docx: Work with DOCX files." in prompt
    assert str(skill_tool._skill_dir) not in prompt


@pytest.mark.parametrize("suppress", [False, True])
def test_loop_agent_tool_reply_replay_matches_stream(suppress, tmp_path, monkeypatch) -> None:
    from src.common import session_store

    monkeypatch.setattr(session_store, "get_user_workspace_subdir", lambda *args, **kwargs: tmp_path)
    agent = object.__new__(LoopAgent)
    _prepare_loop_agent_for_generate(agent)
    del agent._persist_session_tool_calls  # Exercise the real session writer.
    agent.args["suppress_tool_iteration_text"] = suppress
    agent.tools[0].type = "tool"
    agent._max_iterations = 2
    responses = iter([
        [_stream_chunk(content="Checking…"), _tool_call_chunk()],
        [_stream_chunk(content="Done", finish_reason="stop")],
    ])
    agent._call_llm = lambda *args, **kwargs: next(responses)
    agent._generate_followup_questions = lambda *args, **kwargs: []
    agent.decide_termination = lambda *args, **kwargs: True
    agent._persist_session_assistant_message = lambda *args, **kwargs: None

    chunks = list(agent.generate("question"))
    assert [c.data_type for c in chunks] == ([] if suppress else ["text"]) + ["tool_call", "tool_result", "text"]
    record = session_store.read_session_record(user_id=agent.user_id, session_id=agent.session_id)
    history = session_store.history_records_from_session(record)
    assert len(history) == 1
    assert history[0]["type"] == "assistant_tool_calls"
    assert history[0]["text"] == "Checking…"
    assert history[0]["extra"]["suppress_reply"] is suppress
    assert record["events"][0]["extra"]["suppress_reply"] is suppress


def test_loop_agent_runs_dsml_once_and_continues_to_final_reply(monkeypatch) -> None:
    from src.agent.providers.llm.openai_provider import OpenAIProvider

    agent = object.__new__(LoopAgent)
    _prepare_loop_agent_for_generate(agent)
    agent.tools[0].type = "tool"
    agent._max_iterations = 2
    agent._generate_followup_questions = lambda *args, **kwargs: []
    agent.decide_termination = lambda *args, **kwargs: True
    agent._persist_session_assistant_message = lambda *args, **kwargs: None
    block = ('<｜DSML｜ calls>\n<｜DSML｜ invoke name="echo">\n'
             '<｜DSML｜ parameter name="text" string="true">hello</｜DSML｜ parameter>\n'
             '</｜DSML｜ invoke>\n</｜DSML｜ calls>')
    provider = OpenAIProvider(model_name="demo", config={})
    frames = [{"delta": {"content": s}} for s in ("Checking…\n<｜D", block[3:])]
    frames.append({"delta": {}, "finish_reason": "stop"})
    lines = [b"data: " + json.dumps({"choices": [frame]}).encode() for frame in frames]
    response = SimpleNamespace(iter_lines=lambda **kw: [*lines, b"data: [DONE]"])
    monkeypatch.setattr(provider, "_post_with_retries", lambda **kwargs: response)
    responses = iter([
        provider.chat_completion(messages=[], tools=[{"type": "function", "function": {"name": "echo"}}], stream=True),
        [_stream_chunk(content="Done", finish_reason="stop")],
    ])
    agent._call_llm = lambda *args, **kwargs: next(responses)
    chunks = list(agent.generate("question"))
    # The citation filter can flush the trailing newline in its own chunk.
    assert [c.data_type for c in chunks if c.content.strip()] == ["text", "tool_call", "tool_result", "text"]
    assert "".join(c.content for c in chunks if c.data_type == "text") == "Checking…\nDone"
    assert "echo: hello" in next(c.content for c in chunks if c.data_type == "tool_result")
    assert chunks[-1].content == "Done"
    assert all("DSML" not in c.content for c in chunks)


def test_loop_agent_classifies_tool_intermediate_chunks() -> None:
    for response in (
        _tool_call_chunk(tool_name="shell"),
        _stream_chunk(content='{"command":"echo hello","text":"hello"}', finish_reason="stop"),
    ):
        agent = object.__new__(LoopAgent)
        _prepare_loop_agent_for_generate(agent)
        agent.tools[0].type = "tool"
        agent.tools[0].name = "shell"
        agent._generate_followup_questions = lambda *args, **kwargs: []
        agent._max_iterations = 2
        responses = iter([[response], [_stream_chunk(content="answer", finish_reason="stop")]])
        agent._call_llm = lambda *args, **kwargs: next(responses)
        agent.decide_termination = lambda *args, **kwargs: True
        agent._persist_session_assistant_message = lambda *args, **kwargs: None

        chunks = list(agent.generate("question"))
        intermediate = [chunk for chunk in chunks if chunk.chunk_type == "intermediate_chunk"]
        assert [chunk.data_type for chunk in intermediate] == ["tool_call", "tool_result"]
        assert intermediate[0].content.startswith("Executing tool: shell")
        assert intermediate[1].content == "Tool result:\necho: hello"
