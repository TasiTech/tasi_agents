from __future__ import annotations

import asyncio
import json

import pytest

from src.agent.agents_manager import AgentsManager
from src.agent.tools.base_tool import ToolResult
from src.agent.tools.workflow_design_tool import WorkflowSubmitDesignTool, normalize_workflow_design_payload
from src.agent.workflow_agent import WorkflowAgent
from src.api.sys_api.agent_api import _extract_json_object
from src.common.messages import ChunkMessage

pytestmark = pytest.mark.usefixtures("development_tools")


def _final_text(chunks) -> str:
    return "".join(
        str(chunk.content)
        for chunk in chunks
        if chunk.chunk_type == "final_chunk" and chunk.data_type == "text"
    )


class _FakeDelta(dict):
    @property
    def content(self):
        return self.get("content")


class _FakeChoice:
    def __init__(self, content: str):
        self.delta = _FakeDelta(content=content)


class _FakeLlmChunk:
    def __init__(self, content: str):
        self.choices = [_FakeChoice(content)]


class _FakeChildAgent:
    def __init__(self, captured: dict):
        self.captured = captured

    def generate(self, query, history=None):
        self.captured["query"] = query
        self.captured["history"] = history
        yield ChunkMessage(
            chunk_type="final_chunk",
            data_type="text",
            content="child answer",
            time="t1",
            agent_name="child",
        )


def _patch_llm_stream(monkeypatch, agent: WorkflowAgent, parts: list[str]) -> None:
    monkeypatch.setattr(agent, "_call_llm", lambda messages, **kwargs: [_FakeLlmChunk(part) for part in parts])


def test_workflow_agent_runs_template_and_answer_nodes() -> None:
    agent = WorkflowAgent.from_config(
        {
            "agent_class": "WorkflowAgent",
            "name": "workflow_agent",
            "instruction": "Run workflow.",
            "workflow": {
                "start": "start",
                "nodes": {
                    "start": {"type": "start", "next": "format"},
                    "format": {
                        "type": "template",
                        "template": "Hello {{query}}",
                        "return_content": True,
                        "output_key": "draft",
                        "next": "answer",
                    },
                    "answer": {"type": "answer", "content": "{{draft}}"},
                },
            },
        },
        user_id="tester",
        session_id="session",
        args={},
    )

    chunks = list(agent.generate("world"))
    assert _final_text(chunks) == "Hello world"
    intermediate = [chunk for chunk in chunks if chunk.chunk_type == "intermediate_chunk"]
    statuses = [chunk for chunk in intermediate if chunk.data_type == "workflow_status"]
    assert len(statuses) == 6
    assert statuses[0].content == "[workflow] start started"
    assert statuses[-1].content == "[workflow] answer completed"
    outputs = [chunk for chunk in intermediate if chunk.data_type == "workflow_output"]
    assert [chunk.content for chunk in outputs] == ["Hello world"]
    assert len(intermediate) == 7


def test_workflow_agent_streams_llm_node_when_enabled(monkeypatch) -> None:
    agent = WorkflowAgent.from_config(
        {
            "agent_class": "WorkflowAgent",
            "name": "workflow_agent",
            "instruction": "Run workflow.",
            "workflow": {
                "start": "llm",
                "nodes": {
                    "llm": {
                        "type": "llm",
                        "stream": True,
                        "prompt": "{{query}}",
                        "output_key": "llm_result",
                        "next": "answer",
                    },
                    "answer": {"type": "answer", "content": "{{llm_result}}"},
                },
            },
        },
        user_id="tester",
        session_id="session",
        args={},
    )
    _patch_llm_stream(monkeypatch, agent, ["Hello ", "world"])

    final_chunks = [
        str(chunk.content)
        for chunk in agent.generate("world")
        if chunk.chunk_type == "final_chunk" and chunk.data_type == "text"
    ]

    assert final_chunks == ["Hello ", "world"]


def test_workflow_agent_buffers_llm_node_when_stream_disabled(monkeypatch) -> None:
    agent = WorkflowAgent.from_config(
        {
            "agent_class": "WorkflowAgent",
            "name": "workflow_agent",
            "instruction": "Run workflow.",
            "workflow": {
                "start": "llm",
                "nodes": {
                    "llm": {
                        "type": "llm",
                        "stream": False,
                        "prompt": "{{query}}",
                        "output_key": "llm_result",
                        "next": "answer",
                    },
                    "answer": {"type": "answer", "content": "{{llm_result}}"},
                },
            },
        },
        user_id="tester",
        session_id="session",
        args={},
    )
    _patch_llm_stream(monkeypatch, agent, ["Hello ", "world"])

    final_chunks = [
        str(chunk.content)
        for chunk in agent.generate("world")
        if chunk.chunk_type == "final_chunk" and chunk.data_type == "text"
    ]

    assert final_chunks == ["Hello world"]


def test_workflow_agent_routes_if_else_branch() -> None:
    agent = WorkflowAgent.from_config(
        {
            "agent_class": "WorkflowAgent",
            "name": "workflow_agent",
            "instruction": "Run workflow.",
            "workflow": {
                "start": "start",
                "nodes": {
                    "start": {"type": "start", "next": "format"},
                    "format": {
                        "type": "template",
                        "template": "{{query}}",
                        "output_key": "draft",
                        "next": "route",
                    },
                    "route": {
                        "type": "if_else",
                        "condition": {
                            "left": "{{draft}}",
                            "op": "contains",
                            "right": "urgent",
                            "then": "urgent",
                            "else": "normal",
                        },
                    },
                    "urgent": {"type": "answer", "content": "urgent path"},
                    "normal": {"type": "answer", "content": "normal path"},
                },
            },
        },
        user_id="tester",
        session_id="session",
        args={},
    )

    assert _final_text(agent.generate("urgent issue")) == "urgent path"
    assert _final_text(agent.generate("regular issue")) == "normal path"


def test_workflow_agent_agent_node_builds_inline_agent_config(monkeypatch) -> None:
    captured = {}

    def fake_create_agent(agent_config, user_id, session_id, args):
        captured["agent_config"] = agent_config
        captured["user_id"] = user_id
        captured["session_id"] = session_id
        captured["args"] = args
        return _FakeChildAgent(captured)

    monkeypatch.setattr(AgentsManager, "create_agent", staticmethod(fake_create_agent))

    agent = WorkflowAgent.from_config(
        {
            "agent_class": "WorkflowAgent",
            "name": "workflow_agent",
            "instruction": "Run workflow.",
            "workflow": {
                "start": "delegate",
                "nodes": {
                    "delegate": {
                        "type": "agent",
                        "agent": "researcher",
                        "input": "Please handle {{query}}",
                        "instruction": "Use workflow context for {{query}}.",
                        "max_iterations": 4,
                        "skills": ["writer", "skills.reviewer"],
                        "tools": ["web_search"],
                        "kb_id": "kb_demo",
                        "output_key": "delegate_result",
                        "next": "answer",
                    },
                    "answer": {"type": "answer", "content": "{{delegate_result}}"},
                },
            },
        },
        user_id="tester",
        session_id="session",
        args={"language": "Chinese"},
    )

    assert _final_text(agent.generate("launch plan", history=[{"role": "user", "content": "hi"}])) == "child answer"
    assert captured["query"] == "Please handle launch plan"
    assert captured["agent_config"]["agent_class"] == "LoopAgent"
    assert captured["agent_config"]["name"] == "researcher"
    assert captured["agent_config"]["instruction"] == "Use workflow context for launch plan."
    assert captured["agent_config"]["tools"] == ["web_search", "skills.writer", "skills.reviewer", "kb_search"]
    assert captured["agent_config"]["kb_id"] == "kb_demo"
    assert captured["agent_config"]["memory"] is False
    assert captured["args"]["language"] == "Chinese"
    assert captured["args"]["max_iterations"] == 4


def test_workflow_agent_routes_if_else_query_left_uses_previous_output() -> None:
    agent = WorkflowAgent.from_config(
        {
            "agent_class": "WorkflowAgent",
            "name": "workflow_agent",
            "instruction": "Run workflow.",
            "workflow": {
                "start": "start",
                "nodes": {
                    "start": {"type": "start", "next": "format"},
                    "format": {
                        "type": "template",
                        "template": "previous output",
                        "output_key": "draft",
                        "next": "route",
                    },
                    "route": {
                        "type": "if_else",
                        "condition": {
                            "left": "{{query}}",
                            "op": "contains",
                            "right": "urgent",
                            "then": "urgent",
                            "else": "normal",
                        },
                    },
                    "urgent": {"type": "answer", "content": "urgent path"},
                    "normal": {"type": "answer", "content": "normal path"},
                },
            },
        },
        user_id="tester",
        session_id="session",
        args={},
    )

    assert _final_text(agent.generate("urgent issue")) == "normal path"


def test_workflow_agent_routes_empty_contains_condition_to_else() -> None:
    agent = WorkflowAgent.from_config(
        {
            "agent_class": "WorkflowAgent",
            "name": "workflow_agent",
            "instruction": "Run workflow.",
            "workflow": {
                "start": "start",
                "nodes": {
                    "start": {"type": "start", "next": "format"},
                    "format": {
                        "type": "template",
                        "template": "{{query}}",
                        "output_key": "draft",
                        "next": "route",
                    },
                    "route": {
                        "type": "if_else",
                        "condition": {
                            "left": "{{draft}}",
                            "op": "contains",
                            "right": "",
                            "then": "matched",
                            "else": "fallback",
                        },
                    },
                    "matched": {"type": "answer", "content": "matched path"},
                    "fallback": {"type": "answer", "content": "fallback path"},
                },
            },
        },
        user_id="tester",
        session_id="session",
        args={},
    )

    assert _final_text(agent.generate("anything")) == "fallback path"


def test_workflow_agent_outputs_last_node_when_no_answer_node() -> None:
    agent = WorkflowAgent.from_config(
        {
            "agent_class": "WorkflowAgent",
            "name": "workflow_agent",
            "instruction": "Run workflow.",
            "workflow": {
                "start": "start",
                "nodes": {
                    "start": {"type": "start", "next": "format"},
                    "format": {
                        "type": "template",
                        "template": "Hello {{query}}",
                        "output_key": "draft",
                    },
                },
            },
        },
        user_id="tester",
        session_id="session",
        args={},
    )

    assert _final_text(agent.generate("world")) == "Hello world"


def test_workflow_variable_assigner_value_can_feed_answer() -> None:
    agent = WorkflowAgent.from_config(
        {
            "agent_class": "WorkflowAgent",
            "name": "workflow_agent",
            "instruction": "Run workflow.",
            "workflow": {
                "start": "assign",
                "nodes": {
                    "assign": {
                        "type": "variable_assigner",
                        "value": "你好，我不知道怎么回答你的问题",
                        "output_key": "assigned",
                        "next": "answer",
                    },
                    "answer": {"type": "answer", "content": "{{assigned}}"},
                },
            },
        },
        user_id="tester",
        session_id="session",
        args={},
    )

    assert _final_text(agent.generate("hello")) == "你好，我不知道怎么回答你的问题"


def test_workflow_variable_assigner_plain_assignment_line_outputs_text() -> None:
    agent = WorkflowAgent.from_config(
        {
            "agent_class": "WorkflowAgent",
            "name": "workflow_agent",
            "instruction": "Run workflow.",
            "workflow": {
                "start": "assign",
                "nodes": {
                    "assign": {
                        "type": "variable_assigner",
                        "assignments": {"你好，我不知道怎么回答你的问题": ""},
                        "output_key": "assigned",
                        "next": "answer",
                    },
                    "answer": {"type": "answer", "content": "{{assigned}}"},
                },
            },
        },
        user_id="tester",
        session_id="session",
        args={},
    )

    assert _final_text(agent.generate("hello")) == "你好，我不知道怎么回答你的问题"


def test_agents_manager_registers_workflow_agent() -> None:
    agent = AgentsManager.create_agent(
        {
            "agent_class": "WorkflowAgent",
            "name": "workflow_agent",
            "instruction": "Run workflow.",
            "workflow": {
                "start": "answer",
                "nodes": {
                    "answer": {"type": "answer", "content": "ok"},
                },
            },
        },
        user_id="tester",
        session_id="session",
        args={},
    )

    assert isinstance(agent, WorkflowAgent)


def test_workflow_agent_document_parse_node(monkeypatch, tmp_path) -> None:
    class FakeChunk:
        def __init__(self, content, metadata):
            self.content = content
            self.metadata = metadata

    captured = {}

    def fake_process_doc(doc_id, doc_name, doc_store_mode, doc_location, callback, start_page=0, end_page=100000):
        captured.update(
            {
                "doc_id": doc_id,
                "doc_name": doc_name,
                "doc_store_mode": doc_store_mode,
                "doc_location": doc_location,
                "start_page": start_page,
                "end_page": end_page,
            }
        )
        callback(0.5, "halfway")
        return [FakeChunk("parsed text", {"page": 1})]

    monkeypatch.setattr("src.doc_processor.doc_processor.process_doc", fake_process_doc)
    source = tmp_path / "sample.pdf"
    source.write_bytes(b"%PDF")
    agent = WorkflowAgent.from_config(
        {
            "agent_class": "WorkflowAgent",
            "name": "workflow_agent",
            "instruction": "Run workflow.",
            "workflow": {
                "start": "parse",
                "nodes": {
                    "parse": {
                        "type": "document_parse",
                        "path": str(source),
                        "output_key": "doc",
                        "next": "answer",
                    },
                    "answer": {"type": "answer", "content": "{{doc.content}}"},
                },
            },
        },
        user_id="tester",
        session_id="session",
        args={},
    )

    assert _final_text(agent.generate("parse it")) == "parsed text"
    assert captured["doc_id"] == "sample"
    assert captured["doc_name"] == "sample.pdf"
    assert captured["doc_store_mode"] == "local"


def test_workflow_agent_filters_context_args_for_tool_node(monkeypatch) -> None:
    class FakeTool:
        name = "fake_search"
        display_name = "fake_search"

        async def execute(self, query: str, user_id: str = "default_user") -> ToolResult:
            return ToolResult(success=True, content=f"{user_id}:{query}")

    class FakeToolsManager:
        def get_tools(self, tool_names):
            return [FakeTool()]

    monkeypatch.setattr(
        "src.agent.workflow.nodes.ToolsManager.get_instance",
        lambda user_id=None, refresh=False: FakeToolsManager(),
    )
    agent = WorkflowAgent.from_config(
        {
            "agent_class": "WorkflowAgent",
            "name": "workflow_agent",
            "instruction": "Run workflow.",
            "workflow": {
                "start": "search",
                "nodes": {
                    "search": {
                        "type": "tool",
                        "tool": "fake_search",
                        "args": {"query": "{{query}}"},
                        "output_key": "search_result",
                        "next": "answer",
                    },
                    "answer": {"type": "answer", "content": "{{search_result.content}}"},
                },
            },
        },
        user_id="tester",
        session_id="session",
        args={},
    )

    assert _final_text(agent.generate("hello")) == "tester:hello"


def test_workflow_design_payload_normalizes_agent_config() -> None:
    payload = normalize_workflow_design_payload(
        name="qa_flow",
        workflow={
            "start": "start",
            "max_steps": 200,
            "nodes": {
                "start": {"type": "start", "next": "answer"},
                "answer": {"type": "answer", "content": "{{query}}"},
            },
        },
    )

    assert payload["agent_config"]["agent_class"] == "WorkflowAgent"
    assert payload["agent_config"]["name"] == "qa_flow"
    assert payload["agent_config"]["workflow"]["max_steps"] == 100


def test_workflow_submit_design_tool_reports_missing_target(monkeypatch) -> None:
    monkeypatch.setattr(
        "src.agent.tools.workflow_design_tool._available_sets",
        lambda user_id: ({"read_file"}, {"docx"}, {"kb"}),
    )
    tool = WorkflowSubmitDesignTool(user_id="tester")

    result = asyncio.run(
        tool.execute(
            agent_config={
                "agent_class": "WorkflowAgent",
                "name": "broken",
                "instruction": "Run workflow.",
                "workflow": {
                    "start": "start",
                    "nodes": {
                        "start": {"type": "start", "next": "missing"},
                    },
                },
            }
        )
    )
    payload = json.loads(result.content or "{}")

    assert result.success is False
    assert payload["validation"]["valid"] is False
    assert "missing" in payload["validation"]["errors"][0]


def test_workflow_submit_design_tool_rejects_llm_conditions(monkeypatch) -> None:
    monkeypatch.setattr(
        "src.agent.tools.workflow_design_tool._available_sets",
        lambda user_id: (set(), set(), set()),
    )
    tool = WorkflowSubmitDesignTool(user_id="tester")

    result = asyncio.run(
        tool.execute(
            agent_config={
                "agent_class": "WorkflowAgent",
                "name": "bad_router",
                "instruction": "Run workflow.",
                "workflow": {
                    "start": "check",
                    "nodes": {
                        "check": {
                            "type": "llm",
                            "conditions": [{"expression": "{{references.result}} != ''", "next": "answer"}],
                            "default_next": "fallback",
                        },
                        "answer": {"type": "answer", "content": "ok"},
                        "fallback": {"type": "answer", "content": "empty"},
                    },
                },
            }
        )
    )
    payload = json.loads(result.content or "{}")

    assert result.success is False
    assert payload["validation"]["valid"] is False
    assert "if_else" in payload["validation"]["errors"][0]


def test_workflow_designer_json_extract_allows_multiline_prompt_string() -> None:
    raw = """{
      "agent_config": {
        "agent_class": "WorkflowAgent",
        "name": "draft",
        "instruction": "Run workflow.",
        "workflow": {
          "start": "llm",
          "nodes": {
            "llm": {
              "type": "llm",
              "prompt": "Question: {{query}}

Answer in Chinese.",
              "next": "answer"
            },
            "answer": {"type": "answer", "content": "{{llm_result}}"}
          }
        }
      }
    }"""

    parsed = _extract_json_object(raw)

    prompt = parsed["agent_config"]["workflow"]["nodes"]["llm"]["prompt"]
    assert "Question: {{query}}" in prompt
    assert "Answer in Chinese." in prompt
