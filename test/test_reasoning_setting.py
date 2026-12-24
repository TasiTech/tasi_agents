from types import SimpleNamespace

import pytest

from src.agent.base_agent import BaseAgent, agent_runtime_args_from_config
from src.agent.llm_agent import LLMAgent
from src.agent.rag_agent import RAGAgent
from src.agent.loop_agent import LoopAgent
from src.agent.live_agent import LiveAgent
from src.agent.live_model import LiveModel
from src.agent.task_agent import TaskAgent
from src.agent.workflow_agent import WorkflowAgent
from src.agent.providers.llm.response import ProviderResponse, ProviderChoice, ProviderDelta
from src.api.sys_api.agent_api import _normalize_agent_settings_patch, _resolved_agent_settings
from test.test_agent_reasoning_modes import _prepare_direct_agent
from test.test_root_agent import _prepare_loop_agent_for_generate


pytestmark = pytest.mark.usefixtures("development_tools")


def _response(content=None, reasoning=None):
    return ProviderResponse(choices=[ProviderChoice(
        delta=ProviderDelta(content=content, reasoning_content=reasoning), finish_reason="stop",
    )])


@pytest.mark.parametrize("agent_class", [BaseAgent, LLMAgent, RAGAgent, LoopAgent, LiveAgent, TaskAgent, LiveModel])
@pytest.mark.parametrize("enabled", [True, False])
def test_agents_request_and_stream_configured_reasoning(agent_class, enabled):
    agent = object.__new__(agent_class)
    captured = {}
    _prepare_direct_agent(agent, captured)
    if issubclass(agent_class, LoopAgent):
        _prepare_loop_agent_for_generate(agent)
        agent._root_reasoning_llm_kwargs = LoopAgent._root_reasoning_llm_kwargs.__get__(agent)
        agent._max_iterations = 1
        agent.decide_termination = lambda *args, **kwargs: True
    agent.args = {"reasoning_enabled": enabled}
    # Legacy display flags must not override the canonical setting.
    agent.args["show_reasoning"] = not enabled
    persisted = []
    agent._persist_session_system_prompt = lambda *args: None
    agent._persist_session_usage = lambda *args: None
    agent._persist_session_assistant_message = lambda *args, **kwargs: persisted.append(kwargs)
    agent._generate_followup_questions = lambda *args, **kwargs: []
    if agent_class is RAGAgent:
        agent._retrieve_references = lambda query: []
        agent._format_references = lambda refs: "No references."
        agent.knowledge_base_only = False

    def provider(**kwargs):
        captured.update(kwargs)
        return [_response(reasoning="first "), _response(content="answer", reasoning="second")]

    agent._call_llm = lambda messages, **kwargs: provider(**kwargs)
    if agent_class is LiveModel:
        agent.temperature = None
        agent.model_name = "test"
        agent._messages = []
        agent._pending_tool_outputs = []
        agent._pending_tool_calls = {}
        agent.realtime_tools = []
        agent.realtime_tool_choice = "auto"
        agent.llm_provider = SimpleNamespace(chat_completion=provider)

    chunks = list(agent.generate("hello"))
    assert captured["reasoning_enabled"] is enabled
    reasoning = [c for c in chunks if c.data_type == "reasoning_content"]
    assert [c.content for c in reasoning] == (["first ", "second"] if enabled else [])
    assert all(c.chunk_type == "intermediate_chunk" for c in reasoning)
    assert "".join(c.content for c in chunks if c.data_type == "text") == "answer"
    assert persisted[-1]["reasoning_content"] == "first second"


@pytest.mark.parametrize("enabled", [True, False])
@pytest.mark.parametrize("stream", [True, False])
def test_workflow_streams_reasoning_for_streaming_and_buffered_nodes(enabled, stream):
    agent = WorkflowAgent.from_config({
        "agent_class": "WorkflowAgent", "name": "workflow", "reasoning_enabled": enabled,
        "workflow": {"start": "llm", "nodes": {"llm": {"type": "llm", "stream": stream}}},
    })
    captured = {}

    def call(messages, **kwargs):
        captured.update(kwargs)
        return [_response(reasoning="thinking"), _response(content="answer")]

    agent._call_llm = call
    chunks = list(agent.generate("hello"))
    assert captured["reasoning_enabled"] is enabled
    assert [c.content for c in chunks if c.data_type == "reasoning_content"] == (["thinking"] if enabled else [])
    assert "".join(c.content for c in chunks if c.chunk_type == "final_chunk") == "answer"


@pytest.mark.parametrize("agent_class", ["BaseAgent", "LLMAgent", "RAGAgent", "LoopAgent", "LiveAgent", "LiveModel", "TaskAgent", "WorkflowAgent"])
@pytest.mark.parametrize("enabled", [True, False])
def test_reasoning_is_an_agent_setting_for_every_class(agent_class, enabled):
    config = {"agent_class": agent_class, "reasoning_enabled": enabled}
    assert _resolved_agent_settings(config)["reasoning_enabled"] is enabled
    assert _normalize_agent_settings_patch({"reasoning_enabled": enabled}) == {"reasoning_enabled": enabled}
    assert agent_runtime_args_from_config(config)["reasoning_enabled"] is enabled


def test_reasoning_setting_rejects_invalid_values_and_parses_false():
    with pytest.raises(ValueError, match="boolean"):
        _normalize_agent_settings_patch({"reasoning_enabled": "invalid"})
    assert _normalize_agent_settings_patch({"reasoning_enabled": "false"}) == {"reasoning_enabled": False}


@pytest.mark.parametrize("agent_class", [BaseAgent, LLMAgent, RAGAgent, LoopAgent, LiveAgent, TaskAgent, LiveModel, WorkflowAgent])
@pytest.mark.parametrize("enabled", [True, False])
def test_agent_config_loads_reasoning_setting(monkeypatch, agent_class, enabled):
    monkeypatch.setattr("src.agent.base_agent.get_llm_provider", lambda *args, **kwargs: object())
    monkeypatch.setattr("src.agent.live_agent.ToolsManager.get_instance", lambda **kwargs: SimpleNamespace(get_tools=lambda *args, **kwargs: []))
    agent = agent_class.from_config({
        "agent_class": agent_class.__name__, "name": "test", "memory": False,
        "reasoning_enabled": enabled,
    })
    assert agent._resolve_reasoning_enabled() is enabled
    assert agent._should_emit_reasoning_content() is enabled


@pytest.mark.parametrize("enabled", [True, False])
def test_live_agent_provider_respects_reasoning_setting(enabled):
    captured = {}
    agent = object.__new__(LiveAgent)
    agent.model_name = "test"
    agent.temperature = None
    agent.tools = []
    agent.tool_choices = None
    agent.args = {"reasoning_enabled": enabled}
    agent.llm_provider = SimpleNamespace(chat_completion=lambda **kwargs: captured.update(kwargs))
    agent._call_llm([{"role": "user", "content": "hello"}])
    assert captured["reasoning_enabled"] is enabled
