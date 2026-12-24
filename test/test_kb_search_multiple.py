import asyncio
import json

import pytest

from src.agent.loop_agent import LoopAgent
from src.agent.tools.base_tool import ToolResult
from src.agent.tools.kb_search_tool import KBSearchTool


@pytest.mark.parametrize("selection,expected", [(["kb_a", "kb_b", "kb_a"], ["kb_a", "kb_b"]), ([], ["legacy"]), (None, ["legacy"])])
def test_search_queries_selected_knowledge_bases_and_merges_citations(monkeypatch, selection, expected):
    calls = []

    def retrieve(self, user_id, kb_id, query, doc_ids, top_k, retrieval_type, threshold, metadata):
        calls.append((user_id, kb_id, query, doc_ids, top_k, retrieval_type, threshold, metadata))
        return {"reference_list": [{"content": f"passage from {kb_id}", "metadata": {"doc_name": kb_id}}]}

    monkeypatch.setattr("src.agent.tools.kb_search_tool.KnowledgeBaseClient.retrieve", retrieve)
    result = asyncio.run(KBSearchTool().execute(
        "query", user_id="tester", kb_id="legacy", kb_ids=selection,
        top_k=2, doc_ids=["doc"], doc_version="v1",
    ))
    assert result.success, result.error
    payload = json.loads(result.content)
    assert sorted(call[1] for call in calls) == sorted(expected)
    assert all(call[0] == "tester" and call[4] == 2 and call[7] == {"doc_version": "v1"} for call in calls)
    assert [c["metadata"]["kb_id"] for c in payload["citations"]] == expected
    assert len(payload["items"]) == len(expected)
    assert len({c["id"] for c in payload["citations"]}) == len(expected)


@pytest.mark.parametrize("selection,expected", [(["kb_a", "kb_b"], ["kb_a", "kb_b"]), ([], [])])
def test_agent_passes_configured_kb_selection_to_tool(selection, expected, development_tools):
    captured = {}

    class Search:
        name = "kb_search"

        def execute(self, **kwargs):
            captured.update(kwargs)
            return ToolResult(success=True, content="ok")

    agent = object.__new__(LoopAgent)
    agent.user_id = "tester"
    agent.tools = [Search()]
    agent.args = {"kb_search": {"kb_ids": selection}}
    result = agent._execute_tool({"function": {"name": "kb_search", "arguments": json.dumps({
        "query": "query", "kb_ids": ["model_choice"], "kb_id": "model_choice",
    })}})
    assert result.success
    assert captured["kb_ids"] == expected
    if not selection:
        assert captured["kb_id"] == "kb_tester"
