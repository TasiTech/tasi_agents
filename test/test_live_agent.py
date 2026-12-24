import json
from types import SimpleNamespace

import pytest

from src.agent import base_agent as base_agent_module
from src.agent import live_agent as live_agent_module
from src.agent.live_agent import LiveAgent
from src.agent.live_agent_queue import LiveAgentQueue
from src.agent.live_model import LiveModel
from src.agent.providers.llm.response import (
    ProviderChoice,
    ProviderDelta,
    ProviderFunction,
    ProviderResponse,
    ProviderToolCall,
)
from src.agent.tools.base_tool import ToolResult
from src.common.messages import ChunkMessage


pytestmark = pytest.mark.usefixtures("development_tools")


class _FakeToolsManager:
    def __init__(self, captured):
        self.captured = captured

    def get_tools(self, tool_names=None):
        names = list(tool_names or [])
        self.captured["tool_names"] = names
        return [
            SimpleNamespace(name=name, description=f"{name} tool", type="tool")
            for name in names
        ]


class _RecordingLiveTaskQueueTool:
    name = "live_task_queue"
    type = "tool"

    def __init__(self):
        self.kwargs = {}

    def execute(self, **kwargs):
        self.kwargs = kwargs
        return ToolResult(success=True, content="{}")


class _SchemaTool:
    def __init__(self, name: str):
        self.name = name

    def to_openai_schema(self):
        return {"type": "function", "function": {"name": self.name, "parameters": {"type": "object"}}}


class _CapturingProvider:
    def __init__(self):
        self.kwargs = {}

    def chat_completion(self, **kwargs):
        self.kwargs = kwargs
        return []


class _TraceAgent:
    trace_data_type = "tool_result"

    def generate(self, query, history=None):
        yield ChunkMessage(
            chunk_type="intermediate_chunk",
            data_type="reasoning_content",
            content="thinking about route options",
            time="2026-07-24T12:00:00",
            agent_name="loop_agent",
        )
        yield ChunkMessage(
            chunk_type="intermediate_chunk",
            data_type=self.trace_data_type,
            content="Tool result:\nG123 has seats",
            time="2026-07-24T12:00:01",
            agent_name="loop_agent",
        )
        yield ChunkMessage(
            chunk_type="final_chunk",
            data_type="text",
            content="G123 has seats.",
            time="2026-07-24T12:00:02",
            agent_name="loop_agent",
        )

    async def close(self):
        return None


class _TraceAgentsManager:
    def __init__(self, user_id=None):
        self.user_id = user_id

    def load_agent(self, **kwargs):
        return _TraceAgent()


def _patch_live_agent_runtime(monkeypatch):
    captured = {}
    monkeypatch.setattr(
        base_agent_module,
        "resolve_model_configs_for_agent",
        lambda agent_name=None, agent_class=None: {"test-model": {}},
    )
    monkeypatch.setattr(
        base_agent_module,
        "resolve_default_model_name",
        lambda agent_name=None, model_configs=None, agent_class=None: "test-model",
    )
    monkeypatch.setattr(base_agent_module, "get_llm_provider", lambda *args, **kwargs: object())
    monkeypatch.setattr(
        live_agent_module.ToolsManager,
        "get_instance",
        staticmethod(lambda user_id=None, refresh=False: _FakeToolsManager(captured)),
    )
    return captured


def test_live_agent_adds_live_task_queue_tool_from_code(monkeypatch) -> None:
    captured = _patch_live_agent_runtime(monkeypatch)

    agent = LiveAgent.from_config(
        {
            "agent_class": "LiveAgent",
            "name": "live_agent",
            "instruction": "Use queued work when needed.",
            "memory": False,
            "tools": [{"name": "shell"}],
        },
        user_id="tester",
        session_id="session",
        args={},
    )

    assert captured["tool_names"] == ["live_task_queue", "shell"]
    assert isinstance(agent, LiveAgent)
    assert [tool.name for tool in agent.tools] == ["live_task_queue", "shell"]


def test_live_agent_does_not_duplicate_live_task_queue_tool(monkeypatch) -> None:
    captured = _patch_live_agent_runtime(monkeypatch)

    agent = LiveAgent.from_config(
        {
            "agent_class": "LiveAgent",
            "name": "live_agent",
            "instruction": "Use queued work when needed.",
            "memory": False,
            "tools": [{"name": "live_task_queue"}, {"name": "shell"}],
        },
        user_id="tester",
        session_id="session",
        args={},
    )

    assert captured["tool_names"] == ["live_task_queue", "shell"]
    assert isinstance(agent, LiveAgent)
    assert [tool.name for tool in agent.tools] == ["live_task_queue", "shell"]


def test_live_agent_ignores_sub_agents_config(monkeypatch) -> None:
    captured = _patch_live_agent_runtime(monkeypatch)

    agent = LiveAgent.from_config(
        {
            "agent_class": "LiveAgent",
            "name": "live_agent",
            "instruction": "Use queued work when needed.",
            "memory": False,
            "sub_agents": [{"config_path": "loop_agent.yml"}],
        },
        user_id="tester",
        session_id="session",
        args={},
    )

    assert captured["tool_names"] == ["live_task_queue"]
    assert isinstance(agent, LiveAgent)
    assert agent.sub_agents == []


def test_live_agent_config_ignores_iteration_and_conversation_doc_settings(monkeypatch) -> None:
    _patch_live_agent_runtime(monkeypatch)

    agent = LiveAgent.from_config(
        {
            "agent_class": "LiveAgent",
            "name": "live_agent",
            "instruction": "Use queued work when needed.",
            "memory": False,
            "max_iterations": 99,
            "max_conversation_docs": 42,
            "loop_agent_name": "research_loop",
        },
        user_id="tester",
        session_id="session",
        args={},
    )

    assert isinstance(agent, LiveAgent)
    assert agent.args["max_iterations"] == 3
    assert agent.args["suppress_tool_iteration_text"] is True
    assert agent.args["stop_after_live_task_queue"] is True
    assert "max_conversation_docs" not in agent.args
    assert agent.args["loop_agent_name"] == "research_loop"


def test_live_agent_suppresses_text_from_tool_call_iteration(monkeypatch) -> None:
    agent = object.__new__(LiveAgent)
    agent.user_id = "tester"
    agent.session_id = "session"
    agent.name = "live_agent"
    agent.args = {"suppress_tool_iteration_text": True, "stop_after_live_task_queue": True}
    agent.tools = []
    agent.tool_calls = []
    agent._max_iterations = 2
    agent.use_emotion = False
    agent.language = "Chinese"
    agent.instruction = ""

    first_response = [
        ProviderResponse(
            choices=[
                ProviderChoice(
                    delta=ProviderDelta(content="已为您提交查询北京今日天气的请求，正在处理中，请稍候片刻。")
                )
            ]
        ),
        ProviderResponse(
            choices=[
                ProviderChoice(
                    delta=ProviderDelta(
                        tool_calls=[
                            ProviderToolCall(
                                index=0,
                                id="call_1",
                                function=ProviderFunction(
                                    name="live_task_queue",
                                    arguments="{\"task\":\"查询北京今日天气\"}",
                                ),
                            )
                        ]
                    ),
                    finish_reason="tool_calls",
                )
            ]
        ),
    ]
    second_response = [
        ProviderResponse(
            choices=[
                ProviderChoice(
                    delta=ProviderDelta(content="已为您提交查询北京今日天气的请求，正在处理中，请稍候片刻。")
                )
            ]
        )
    ]
    responses = iter([first_response, second_response])
    llm_call_count = 0
    persisted = []

    monkeypatch.setattr(agent, "_get_context", lambda *args, **kwargs: "system")
    monkeypatch.setattr(agent, "_persist_session_system_prompt", lambda *args, **kwargs: None)
    monkeypatch.setattr(agent, "_build_messages", lambda query, system_instruction, history=None: [{"role": "user", "content": query}])
    def fake_call_llm(*args, **kwargs):
        nonlocal llm_call_count
        llm_call_count += 1
        return iter(next(responses))

    monkeypatch.setattr(agent, "_call_llm", fake_call_llm)
    monkeypatch.setattr(agent, "_root_reasoning_llm_kwargs", lambda: {})
    monkeypatch.setattr(agent, "_execute_tool", lambda tool_call: ToolResult(success=True, content="{\"name\":\"查询北京今日天气\"}"))
    monkeypatch.setattr(agent, "_should_emit_tool_intermediate", lambda tool_name: False)
    monkeypatch.setattr(agent, "_persist_session_tool_calls", lambda *args, **kwargs: None)
    monkeypatch.setattr(agent, "_persist_session_tool_result", lambda *args, **kwargs: None)
    monkeypatch.setattr(agent, "decide_termination", lambda query, messages: True)
    monkeypatch.setattr(
        agent,
        "_persist_session_assistant_message",
        lambda content, **kwargs: persisted.append(content),
    )
    monkeypatch.setattr(agent, "_save_to_memory", lambda *args, **kwargs: None)

    chunks = list(agent.generate("北京今日天气"))

    assert [chunk.content for chunk in chunks if chunk.chunk_type == "final_chunk"] == [
        "已为您提交查询北京今日天气任务，正在处理中..."
    ]
    assert persisted == ["已为您提交查询北京今日天气任务，正在处理中..."]
    assert llm_call_count == 1


@pytest.mark.parametrize("deferred_tools", [False, True])
def test_live_agent_offers_queue_tool_for_system_prompt_policy(deferred_tools) -> None:
    provider = _CapturingProvider()
    agent = object.__new__(LiveAgent)
    agent.model_name = "test-model"
    agent.llm_provider = provider
    agent.tools = [_SchemaTool("live_task_queue"), _SchemaTool("shell")]
    agent.tool_choices = None
    agent.args = {"deferred_tools": deferred_tools}
    agent.temperature = None

    agent._call_llm([{"role": "user", "content": "你好"}])

    tool_names = [tool["function"]["name"] for tool in provider.kwargs["tools"]]
    assert tool_names == ["live_task_queue", "tool_search" if deferred_tools else "shell"]


def test_live_agent_system_prompt_controls_queue_decision(monkeypatch) -> None:
    _patch_live_agent_runtime(monkeypatch)

    agent = LiveAgent.from_config(
        {
            "agent_class": "LiveAgent",
            "name": "live_agent",
            "instruction": "Queue travel lookup requests. Answer greetings directly.",
            "memory": False,
        },
        user_id="tester",
        session_id="session",
        args={},
    )

    system_prompt = agent._get_context("你好")

    assert "Queue travel lookup requests. Answer greetings directly." in system_prompt
    assert "Live Task Queue Policy" in system_prompt
    assert "system prompt / agent instruction is authoritative" in system_prompt
    assert "Call live_task_queue only when the system prompt says" in system_prompt


def test_live_agent_passes_configured_loop_agent_name_to_queue_tool() -> None:
    tool = _RecordingLiveTaskQueueTool()
    agent = object.__new__(LiveAgent)
    agent.user_id = "tester"
    agent.session_id = "session"
    agent.tools = [tool]
    agent.args = {
        "loop_agent_name": "research_loop",
        "max_iterations": 3,
        "temperature": 0.2,
        "max_conversation_docs": 7,
        "language": "Chinese",
    }
    agent._current_history = [{"role": "user", "content": "hello"}]

    result = agent._execute_tool(
        {
            "function": {
                "name": "live_task_queue",
                "arguments": json.dumps({
                    "task": "do work",
                    "user_id": "other-account",
                    "session_id": "other-session",
                    "agent_name": "other-worker",
                    "agent_args": {"language": "other"},
                    "history": [],
                }),
            }
        }
    )

    assert result.success is True
    assert tool.kwargs["user_id"] == "tester"
    assert tool.kwargs["session_id"] == "session"
    assert tool.kwargs["agent_name"] == "research_loop"
    assert tool.kwargs["history"] == [{"role": "user", "content": "hello"}]
    assert tool.kwargs["agent_args"] == {"language": "Chinese"}


def test_live_agent_uses_live_models_by_class_not_name(monkeypatch) -> None:
    captured = {}
    original_config = dict(base_agent_module.g_config)
    base_agent_module.g_config["llms"] = {"default-model": {"provider": "default"}}
    base_agent_module.g_config["live_models"] = {"live-model": {"provider": "live"}}
    base_agent_module.g_config["default_llm"] = "default-model"
    base_agent_module.g_config["default_live_model"] = "live-model"
    monkeypatch.setattr(base_agent_module, "get_llm_provider", lambda *args, **kwargs: object())
    monkeypatch.setattr(
        live_agent_module.ToolsManager,
        "get_instance",
        staticmethod(lambda user_id=None, refresh=False: _FakeToolsManager(captured)),
    )

    try:
        agent = LiveAgent.from_config(
            {
                "agent_class": "LiveAgent",
                "name": "front_door",
                "instruction": "Use queued work when needed.",
                "memory": False,
            },
            user_id="tester",
            session_id="session",
            args={},
        )
    finally:
        base_agent_module.g_config.clear()
        base_agent_module.g_config.update(original_config)

    assert isinstance(agent, LiveAgent)
    assert agent.name == "front_door"
    assert agent.model_name == "live-model"
    assert agent.llm_configs == {"live-model": {"provider": "live"}}


def test_non_live_agent_named_live_agent_uses_default_models(monkeypatch) -> None:
    original_config = dict(base_agent_module.g_config)
    base_agent_module.g_config["llms"] = {"default-model": {"provider": "default"}}
    base_agent_module.g_config["live_models"] = {"live-model": {"provider": "live"}}
    base_agent_module.g_config["default_llm"] = "default-model"
    base_agent_module.g_config["default_live_model"] = "live-model"
    monkeypatch.setattr(base_agent_module, "get_llm_provider", lambda *args, **kwargs: object())

    try:
        agent = base_agent_module.BaseAgent.from_config(
            {
                "agent_class": "BaseAgent",
                "name": "live_agent",
                "instruction": "Use default model settings.",
                "memory": False,
            },
            user_id="tester",
            session_id="session",
            args={},
        )
    finally:
        base_agent_module.g_config.clear()
        base_agent_module.g_config.update(original_config)

    assert not isinstance(agent, LiveAgent)
    assert agent.name == "live_agent"
    assert agent.model_name == "default-model"
    assert agent.llm_configs == {"default-model": {"provider": "default"}}


def test_live_model_uses_configured_front_and_backend_model_names(monkeypatch) -> None:
    original_config = dict(base_agent_module.g_config)
    provider_calls = []
    llm_configs = {
        "default-model": {"provider": "default"},
        "big-model": {"provider": "big"},
    }
    live_model_configs = {
        "voice-small": {"provider": "live"},
        "voice-tool": {"provider": "live"},
    }
    base_agent_module.g_config["llms"] = llm_configs
    base_agent_module.g_config["live_models"] = live_model_configs
    base_agent_module.g_config["default_llm"] = "default-model"
    base_agent_module.g_config["default_live_model"] = "voice-small"

    def fake_provider(model_name, llm_configs):
        provider_calls.append((model_name, llm_configs))
        return object()

    monkeypatch.setattr(base_agent_module, "get_llm_provider", fake_provider)
    monkeypatch.setattr("src.agent.live_model.get_llm_provider", fake_provider)

    try:
        agent = LiveModel.from_config(
            {
                "agent_class": "LiveModel",
                "name": "live_model",
                "instruction": "Realtime voice front model.",
                "memory": False,
                "live_model_name": "voice-tool",
                "llm_model_name": "big-model",
            },
            user_id="tester",
            session_id="session",
            args={},
        )
    finally:
        base_agent_module.g_config.clear()
        base_agent_module.g_config.update(original_config)

    assert isinstance(agent, LiveModel)
    assert agent.model_name == "voice-tool"
    assert agent.backend_model_name == "big-model"
    assert provider_calls[0] == ("voice-tool", live_model_configs)
    assert provider_calls[1] == ("big-model", llm_configs)


def test_live_model_policy_requires_content_with_tool_calls() -> None:
    policy = LiveModel._LIVE_MODEL_POLICY

    assert "tool_calls" in policy
    assert "non-empty user-facing content" in policy
    assert "Never emit a tool call with empty, null, or omitted content." in policy


def test_live_model_adds_fallback_content_for_empty_tool_call_message(monkeypatch) -> None:
    tool_delta = SimpleNamespace(
        index=0,
        id="call_1",
        type="function",
        function=SimpleNamespace(name="lookup_order", arguments="{\"order_id\":\"A-1\"}"),
    )
    delta = SimpleNamespace(content=None, tool_calls=[tool_delta])
    delta.get = lambda key, default=None: getattr(delta, key, default)
    response = [
        SimpleNamespace(
            choices=[
                SimpleNamespace(
                    delta=delta,
                    finish_reason="tool_calls",
                )
            ]
        )
    ]
    agent = object.__new__(LiveModel)
    agent.name = "live_model"
    agent._pending_tool_calls = {}
    persisted = {}
    monkeypatch.setattr(
        agent,
        "_persist_session_tool_calls",
        lambda content, tool_calls, **kwargs: persisted.update({"content": content, "tool_calls": tool_calls}),
    )

    messages = []
    chunks = list(
        agent._stream_response(
            response,
            messages=messages,
            query="check order",
            emit_client_tool_calls=True,
            tool_call_sink="live",
        )
    )

    assert chunks[0].data_type == "text"
    assert chunks[0].content == LiveModel._TOOL_CALL_FALLBACK_CONTENT
    assert chunks[1].data_type == "realtime_function_call"
    assert messages[0]["content"] == LiveModel._TOOL_CALL_FALLBACK_CONTENT
    assert persisted["content"] == LiveModel._TOOL_CALL_FALLBACK_CONTENT


def test_live_queue_uses_normal_session_id_and_marks_session_metadata(monkeypatch, tmp_path) -> None:
    user_root = tmp_path / "tester"
    monkeypatch.setattr(
        "src.agent.live_agent_queue.get_user_workspace_root",
        lambda user_id, create=True: user_root,
    )
    monkeypatch.setattr(
        "src.common.session_store.get_user_workspace_subdir",
        lambda user_id, name, create=True: user_root / name,
    )

    queue = LiveAgentQueue()
    monkeypatch.setattr(queue, "start", lambda: None)
    monkeypatch.setattr(queue, "_put", lambda user_id, task_id: None)

    task = queue.enqueue(
        user_id="tester",
        session_id="session_parent",
        task="do work",
        agent_name="research_loop",
    )

    assert task["session_id"].startswith("session_")
    assert not task["session_id"].startswith("live_")

    state_path = user_root / "live_tasks" / task["task_id"] / "state.json"
    session_path = user_root / "sessions" / f"{task['session_id']}.json"

    assert state_path.exists()
    assert session_path.exists()

    import json

    session_record = json.loads(session_path.read_text(encoding="utf-8"))
    assert session_record["metadata"] == {
        "session_type": "live_task",
        "live_task_id": task["task_id"],
        "parent_session_id": "session_parent",
        "agent_name": "research_loop",
    }


@pytest.mark.parametrize("data_type", ["text", "tool_call", "tool_result", "workflow_status", "workflow_output", "realtime_function_call"])
def test_live_queue_records_reasoning_and_intermediate_trace(monkeypatch, tmp_path, data_type) -> None:
    monkeypatch.setattr(_TraceAgent, "trace_data_type", data_type)
    user_root = tmp_path / "tester"
    monkeypatch.setattr(
        "src.agent.live_agent_queue.get_user_workspace_root",
        lambda user_id, create=True: user_root,
    )
    monkeypatch.setattr(
        "src.common.session_store.get_user_workspace_subdir",
        lambda user_id, name, create=True: user_root / name,
    )
    monkeypatch.setattr("src.agent.live_agent_queue.AgentsManager", _TraceAgentsManager)

    queue = LiveAgentQueue()
    monkeypatch.setattr(queue, "start", lambda: None)
    monkeypatch.setattr(queue, "_put", lambda user_id, task_id: None)

    task = queue.enqueue(
        user_id="tester",
        session_id="session_parent",
        task="check tickets",
        agent_name="loop_agent",
    )

    queue._run_task("tester", task["task_id"])

    finished = queue.get_task("tester", task["task_id"])
    assert finished["status"] == "completed"
    assert finished["result"] == "G123 has seats."
    assert finished["trace"][0]["label"] == "Reasoning"
    assert finished["trace"][0]["data_type"] == "reasoning_content"
    assert finished["trace"][0]["content"] == "thinking about route options"
    assert finished["trace"][1]["label"] == "Trace"
    assert finished["trace"][1]["data_type"] == data_type
    assert finished["trace"][1]["content"] == "Tool result:\nG123 has seats"
