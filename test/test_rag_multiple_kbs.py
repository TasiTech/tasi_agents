import json

import pytest

from src.agent.rag_agent import RAGAgent
from src.agent.providers.llm.response import ProviderChoice, ProviderDelta, ProviderResponse


@pytest.fixture
def make_agent(monkeypatch):
    monkeypatch.setattr("src.agent.base_agent.get_llm_provider", lambda *args, **kwargs: object())

    def create(config, args=None):
        return RAGAgent.from_config({"agent_class": "RAGAgent", "name": "rag", "memory": False, **config}, user_id="tester", args=args)

    return create


@pytest.mark.parametrize("config,expected", [
    ({"kb_ids": ["kb_a", "kb_b", "kb_a"]}, ["kb_a", "kb_b"]),
    ({"kb_id": "legacy"}, ["legacy"]),
    ({"retrieval": {"kb_ids": ["kb_a", "kb_b"]}}, ["kb_a", "kb_b"]),
    ({"kb_ids": []}, []),
])
def test_rag_retrieves_every_selected_kb(make_agent, monkeypatch, config, expected):
    calls = []

    def retrieve(self, user_id, kb_id, query, doc_ids, top_k, retrieval_type, threshold):
        calls.append(kb_id)
        assert top_k == 2
        return {"reference_list": [{"content": f"source from {kb_id}", "metadata": {"doc_name": kb_id, "kn_doc_id": f"doc_{kb_id}"}}]}

    monkeypatch.setattr("src.agent.rag_agent.KnowledgeBaseClient.retrieve", retrieve)
    agent = make_agent({**config, "top_k": 2})
    references = agent._retrieve_references("question")
    assert calls == expected
    assert agent.default_kb_ids == expected
    assert [ref["metadata"]["kb_id"] for ref in references] == expected
    assert agent.use_knowledge_base is bool(expected)


def test_rag_request_can_override_saved_kb_selection(make_agent):
    assert make_agent({"kb_ids": ["saved_a", "saved_b"]}, args={"kb_id": "request"}).default_kb_ids == ["request"]
    assert make_agent({"retrieval": {"kb_ids": ["saved_a"]}}, args={"kb_id": "request"}).default_kb_ids == ["request"]
    assert make_agent({"kb_id": "legacy"}, args={"kb_ids": []}).default_kb_ids == []


def test_rag_emits_and_persists_citations_from_all_selected_kbs(make_agent, monkeypatch):
    def retrieve(self, user_id, kb_id, *args):
        return {"reference_list": [{"content": f"source from {kb_id}", "metadata": {"doc_name": kb_id, "kn_doc_id": f"doc_{kb_id}"}}]}

    monkeypatch.setattr("src.agent.rag_agent.KnowledgeBaseClient.retrieve", retrieve)
    agent = make_agent({"kb_ids": ["kb_a", "kb_b"]})
    agent._call_llm = lambda *args, **kwargs: [ProviderResponse(choices=[ProviderChoice(delta=ProviderDelta(content="Answer"))])]
    agent._generate_followup_questions = lambda *args, **kwargs: []
    agent._save_to_memory = lambda *args, **kwargs: None
    persisted = {}
    agent._persist_session_assistant_message = lambda content, **kwargs: persisted.update(kwargs)
    chunks = list(agent.generate("question"))
    citations = json.loads(next(chunk.content for chunk in chunks if chunk.data_type == "citations"))
    assert [citation["metadata"]["kb_id"] for citation in citations] == ["kb_a", "kb_b"]
    assert len({citation["id"] for citation in citations}) == 2
    assert all(citation["metadata"].get("render_url") for citation in citations)
    assert persisted["extra"]["citations"] == citations
