import asyncio

from src.api.sys_api import kb_api


def test_knowledge_snapshot_passes_kb_id_doc_ids_and_fields_in_order(monkeypatch):
    calls = []

    class DummyKnowledgeDB:
        def index_snapshot(self, kb_id, doc_ids=None, fields=None):
            calls.append((kb_id, doc_ids, fields))
            return {"data": []}

    monkeypatch.setattr(kb_api, "_get_knowledge_db", lambda user_id: DummyKnowledgeDB())

    req = kb_api.KnowledgeBaseSnapshot(
        user_id="user_1",
        kb_id="kb_1",
        doc_ids=["doc_1"],
        fields=["filename", "doc_id"],
    )

    result = asyncio.run(kb_api.knowledge_snapshot(req))

    assert result == {"data": []}
    assert calls == [("kb_1", ["doc_1"], ["filename", "doc_id"])]
