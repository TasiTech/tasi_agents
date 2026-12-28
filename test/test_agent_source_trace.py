import json
import re

import pytest

from src.agent.loop_agent import LoopAgent
from src.agent.rag_agent import RAGAgent
from src.agent.tools.base_tool import ToolResult
from src.common.citations import extract_citations_from_tool_content, citation_source_links, citations_from_kb_references
from test.test_agent_reasoning_modes import _prepare_direct_agent, _stream_chunk as direct_chunk
from test.test_root_agent import _prepare_loop_agent_for_generate, _stream_chunk, _tool_call_chunk


def test_kb_document_id_and_source_links():
    citations = citations_from_kb_references([{"content": "Policy text", "metadata": {"kn_doc_id": "doc_1", "doc_name": "Policy.pdf"}}])
    linked = citation_source_links(citations, user_id="tester")
    assert linked[0]["metadata"]["doc_id"] == "doc_1"
    assert linked[0]["metadata"]["render_url"] == "/file/render?user_id=tester&doc_id=doc_1"
    assert linked[0]["metadata"]["download_url"] == "/file/download?user_id=tester&doc_id=doc_1"


@pytest.mark.parametrize("payload", [
    {"data": {"results": [{"title": "Example", "url": "https://example.com/policy", "snippet": "Policy text"}]}},
    {"content": [{"type": "text", "text": json.dumps({"results": [{"title": "Example", "url": "https://example.com/policy", "snippet": "Policy text"}]})}]},
    "stdout:\n" + json.dumps({"results": [{"title": "Example", "url": "https://example.com/policy", "snippet": "Policy text"}]}),
    "[Example](https://example.com/policy)",
])
def test_nested_web_sources_are_extracted(payload):
    citations = extract_citations_from_tool_content(payload)
    assert citations[0]["type"] == "webpage"
    assert citations[0]["metadata"]["url"] == "https://example.com/policy"


def test_document_results_are_not_misclassified_as_webpages():
    citations = extract_citations_from_tool_content({"documents": [{"content": "Policy text", "metadata": {"kn_doc_id": "doc_1", "doc_name": "Policy.pdf"}}]}, user_id="tester")
    assert citations[0]["type"] == "document"
    assert "doc_id=doc_1" in citations[0]["metadata"]["render_url"]
    assert extract_citations_from_tool_content({"content": "Just an execution log without a source"}) == []


def test_loop_does_not_repeat_older_source_passages_after_each_tool_result():
    agent = object.__new__(LoopAgent)
    agent.user_id = "tester"
    call = {"function": {"name": "read_file", "arguments": '{"path":"docs/policy.txt"}'}}
    first, sources = agent._tool_context(call, ToolResult(success=True, content="Policy text"), [])
    repeated, same_sources = agent._tool_context(call, ToolResult(success=True, content="Policy text"), sources)
    other, updated = agent._tool_context(call, ToolResult(success=True, content="Different text"), sources)
    assert "Citation ID:" in first
    assert "Citation ID:" not in repeated and same_sources == sources
    assert "Different text" in other and "Policy text" not in other
    assert len(updated) == 2


def test_loop_accepts_a_complete_stop_without_asking_the_termination_model(development_tools):
    agent = object.__new__(LoopAgent)
    _prepare_loop_agent_for_generate(agent)
    agent._max_iterations = 2
    agent._select_starting_skills = lambda *args: []
    agent._generate_followup_questions = lambda *args, **kwargs: []
    agent._call_llm = lambda *args, **kwargs: [_stream_chunk(content="Completed the report.", finish_reason="stop")]
    agent.decide_termination = lambda *args: pytest.fail("Unnecessary termination model call")

    chunks = list(agent.generate("Create a report"))
    assert "".join(chunk.content for chunk in chunks if chunk.data_type == "text") == "Completed the report."


def test_loop_does_not_treat_a_promise_as_a_complete_answer(development_tools):
    agent = object.__new__(LoopAgent)
    _prepare_loop_agent_for_generate(agent)
    agent._max_iterations = 2
    agent._select_starting_skills = lambda *args: []
    agent._generate_followup_questions = lambda *args, **kwargs: []
    replies = iter(["I'll fix the report.", "Completed the report."])
    agent._call_llm = lambda *args, **kwargs: [_stream_chunk(content=next(replies), finish_reason="stop")]
    decisions = []
    agent.decide_termination = lambda *args: decisions.append("continue") or False

    chunks = list(agent.generate("Create a report"))
    assert decisions == ["continue"]
    assert "Completed the report." in "".join(chunk.content for chunk in chunks if chunk.data_type == "text")


def test_rag_returns_and_persists_traceable_document_sources():
    agent = object.__new__(RAGAgent)
    captured = {}
    _prepare_direct_agent(agent, captured)
    agent.user_id = "tester"
    agent.args = {}
    agent.knowledge_base_only = False
    agent._retrieve_references = lambda query: [{"content": "Policy text", "metadata": {"kn_doc_id": "doc_1", "doc_name": "Policy.pdf"}}]
    agent._call_llm = lambda *args, **kwargs: [direct_chunk("Answer.[^cite_1]")]
    agent._persist_session_assistant_message = lambda content, **kwargs: captured.update(content=content, **kwargs)
    chunks = list(agent.generate("question"))
    citations = json.loads(next(chunk.content for chunk in chunks if chunk.data_type == "citations"))
    assert citations[0]["used"]
    assert "doc_id=doc_1" in citations[0]["metadata"]["render_url"]
    assert captured["extra"]["citations"] == citations
    assert citations[0]["id"] in captured["content"]


@pytest.mark.parametrize("tool_name,args,result,kind", [
    ("read_file", {"path": "docs/policy.txt"}, "Policy text", "document"),
    ("web_fetch", {"url": "https://example.com/policy"}, "Policy text", "webpage"),
    ("web_search", {"query": "policy"}, json.dumps({"data": {"results": [{"url": "https://example.com/policy", "snippet": "Policy text"}]}}), "webpage"),
])
def test_loop_supplies_source_ids_to_model_and_returns_citations(tool_name, args, result, kind, development_tools):
    agent = object.__new__(LoopAgent)
    _prepare_loop_agent_for_generate(agent)
    agent._max_iterations = 2
    agent._select_starting_skills = lambda *args: []
    agent._should_emit_tool_intermediate = lambda name: True
    agent._execute_tool = lambda call: ToolResult(success=True, content=result)
    agent.decide_termination = lambda *args, **kwargs: True
    agent._generate_followup_questions = lambda *args, **kwargs: []
    persisted = {}
    agent._persist_session_assistant_message = lambda content, **kwargs: persisted.update(content=content, **kwargs)
    calls = 0

    def llm(messages, **kwargs):
        nonlocal calls
        calls += 1
        if calls == 1:
            return [_tool_call_chunk(tool_name=tool_name, arguments=json.dumps(args))]
        source_id = re.search(r"Citation ID: (\S+)", messages[-1]["content"]).group(1)
        return [_stream_chunk(content=f"Answer.[^{source_id}]", finish_reason="stop")]

    agent._call_llm = llm
    chunks = list(agent.generate("question"))
    citations = json.loads(next(chunk.content for chunk in chunks if chunk.data_type == "citations"))
    assert citations[0]["type"] == kind
    assert citations[0]["used"]
    assert persisted["extra"]["citations"] == citations
    if kind == "document":
        assert "path=docs%2Fpolicy.txt" in citations[0]["metadata"]["render_url"]
    else:
        assert citations[0]["metadata"]["url"] == "https://example.com/policy"


def test_loop_includes_session_document_sources_without_tool_calls(development_tools):
    agent = object.__new__(LoopAgent)
    _prepare_loop_agent_for_generate(agent)
    agent._max_iterations = 1
    agent._generate_followup_questions = lambda *args, **kwargs: []
    agent._persist_session_assistant_message = lambda *args, **kwargs: None
    agent.decide_termination = lambda *args, **kwargs: True

    def llm(messages, **kwargs):
        source_id = re.search(r"Citation ID: (\S+)", messages[0]["content"]).group(1)
        return [_stream_chunk(content=f"Answer.[^{source_id}]", finish_reason="stop")]

    agent._call_llm = llm
    agent._build_messages = lambda query, system_instruction, history=None: [{"role": "system", "content": system_instruction}]
    history = [{"type": "session_context", "text": "Policy text", "extra": {
        "attachments": [{"filename": "Policy.pdf", "doc_id": "doc_1"}],
        "source_excerpts": {"doc_1": {"start": 0, "end": len("Policy text")}},
    }}]
    chunks = list(agent.generate("question", history=history))
    citations = json.loads(next(chunk.content for chunk in chunks if chunk.data_type == "citations"))
    assert citations[0]["type"] == "session_document"
    assert citations[0]["used"]


@pytest.mark.parametrize("kb_only", [True, False])
def test_rag_reports_retrieval_failure_instead_of_silently_hiding_sources(kb_only):
    agent = object.__new__(RAGAgent)
    captured = {}
    _prepare_direct_agent(agent, captured)
    agent.args = {}
    agent.knowledge_base_only = kb_only
    agent._retrieve_references = lambda query: (_ for _ in ()).throw(RuntimeError("HTTP 500"))
    agent._persist_session_assistant_message = lambda content, **kwargs: captured.update(kwargs)
    chunks = list(agent.generate("question"))
    payload = json.loads(next(chunk.content for chunk in chunks if chunk.data_type == "citations"))
    assert payload["citations"] == []
    assert payload["citation_status"]["state"] == "unavailable"
    assert captured["extra"]["citation_status"] == payload["citation_status"]


def test_knowledge_client_handles_no_response_without_attribute_error(monkeypatch):
    from src.knowledge_base.knowledge_base_client import KnowledgeBaseClient
    monkeypatch.setattr("src.knowledge_base.knowledge_base_client.HttpClient.execute_wait_response", lambda **kwargs: None)
    with pytest.raises(RuntimeError, match="did not receive a response"):
        KnowledgeBaseClient("http://localhost/kb").retrieve("tester", "kb", "question", [])


def test_knowledge_client_migrates_legacy_fulltext_mode(monkeypatch):
    from types import SimpleNamespace
    from src.knowledge_base.knowledge_base_client import KnowledgeBaseClient
    captured = {}

    def request(**kwargs):
        captured.update(kwargs["json"])
        return SimpleNamespace(status_code=200, json=lambda: {"result_code": 0, "reference_list": []})

    monkeypatch.setattr("src.knowledge_base.knowledge_base_client.HttpClient.execute_wait_response", request)
    KnowledgeBaseClient("http://localhost/kb").retrieve("tester", "kb", "question", [], retrieval_type="rt_fulltext")
    assert captured["retrieval_type"] == "rt_keyword"
