import hashlib
import json
from types import SimpleNamespace

import pytest

from src.api.sys_api import kb_api
from src.knowledge_base.kb_defs import Chunk
from src.knowledge_base.knowledge_databases import base_db
from src.knowledge_base.knowledge_databases.file_db import FileDB
from test.test_api_security import login, server


SEARCH = "/kb/knowledge_retrieval"
KB = {"user_id": "alice", "kb_id": "reports"}


@pytest.fixture
def files(tmp_path, monkeypatch):
    monkeypatch.setattr(base_db, "g_config", {})
    db = FileDB(persist_directory=str(tmp_path))
    db.add_texts("reports", "a", [
        Chunk(content="unrelated", metadata={"doc_version": "v2"}) for _ in range(110)
    ] + [
        Chunk(content="INC-123456", metadata={"doc_version": "v1"}),
        Chunk(content="工单 INC-333333 重开", metadata={"doc_version": "v2"}),
        Chunk(content="INC-444444", metadata={"doc_version": "v2"}),
    ])
    db.add_texts("reports", "b", [Chunk(content="INC-999999", metadata={"doc_version": "v2"})])
    db.add_texts("private", "b", [Chunk(content="INC-000000")])
    return db


def test_regex_retrieves_directly_with_filters_and_no_ranking(server, monkeypatch, files):
    client, store, _, _ = server
    store.sadd("kbs_alice", "reports")
    alice, bob = login(client), login(client, "bob")
    monkeypatch.setattr(kb_api, "_get_knowledge_db", lambda _: files)
    monkeypatch.setattr(files, "_generate_search_keywords", lambda *_: pytest.fail("keyword preselection"))
    monkeypatch.setattr(files, "_rerank_reference", lambda *_: pytest.fail("rerank"))
    request = {**KB, "query": r"INC-\d{6}", "retrieval_type": "rt_regex", "top_k": 1,
               "retrieval_threshold": 100, "doc_ids": ["a"], "metadata": {"doc_version": "v2"}}
    res = client.post(SEARCH, headers=alice, json=request)
    assert res.status_code == 200, res.text
    hit, = res.json()["reference_list"]
    assert hit["content"] == "工单 INC-333333 重开"
    assert hit["metadata"]["retrieval_type"] == "rt_regex"
    assert res.json()["reference_len"] == len(hit["content"])
    assert client.post(SEARCH, headers=bob, json={**request, "user_id": "bob"}).status_code == 403
    assert client.post(SEARCH, headers=alice, json={**request, "query": "^INC-000000$"}).json()["reference_list"] == []
    assert client.post(SEARCH, headers=alice, json={**request, "query": "(?i)inc-444444"}).json()["reference_list"]
    for pattern in ("[", "x" * 513, "   "):
        assert client.post(SEARCH, headers=alice, json={**request, "query": pattern}).status_code == 422


def test_old_rules_do_not_filter_ordinary_search_or_expand_top_k(server, monkeypatch):
    client, store, _, _ = server
    store.sadd("kbs_alice", "reports")
    alice = login(client)
    previous = "kb:matching_rules:v1:" + hashlib.sha256(json.dumps(["alice", "reports"]).encode()).hexdigest()
    store.set(previous, {"enabled": True, "rules": [{"kind": "keyword", "pattern": "other"}]})
    calls = []

    def search(**kwargs):
        calls.append(kwargs)
        return [{"content": "ordinary"}], 8

    monkeypatch.setattr(kb_api, "_get_knowledge_db", lambda _: SimpleNamespace(search=search))
    result = client.post(SEARCH, headers=alice, json={**KB, "query": "ordinary", "retrieval_type": "rt_fulltext", "top_k": 2})
    assert result.json()["reference_list"] == [{"content": "ordinary"}]
    assert "matching" not in result.json()
    assert calls[0]["k"] == 2 and calls[0]["retrieval_type"] == "rt_keyword"
    assert store.get(previous)["enabled"]
    assert client.get("/kb/knowledge_matching_rules", headers=alice, params=KB).status_code == 404
    assert client.put("/kb/knowledge_matching_rules", headers=alice, json=KB).status_code == 404


def test_tuning_uses_the_same_regex_mode(server, monkeypatch, files):
    client, store, _, _ = server
    store.sadd("kbs_alice", "reports")
    monkeypatch.setattr(kb_api, "_get_knowledge_db", lambda _: files)
    request = {**KB, "options": {"retrieval_type": "rt_regex", "doc_version": "v2"},
               "cases": [{"query": r"INC-3{6}", "expected_text": "INC-333333"}]}
    result = client.post("/kb/knowledge_tuning/baseline", headers=login(client), json=request)
    assert result.status_code == 200, result.text
    assert result.json()["baseline"]["run"]["matched_count"] == 1


def test_embedding_initialization_does_not_log_parameters(monkeypatch):
    from src.knowledge_base.embeddings import base_embedding

    logs = []
    monkeypatch.setattr(base_embedding, "logger", SimpleNamespace(info=lambda *args: logs.append(str(args))))
    base_embedding.Embedding.__init__(SimpleNamespace(), model_name="test", params={"api_key": "private-example"})
    assert "private-example" not in str(logs)


def test_regex_timeout_is_not_a_partial_result(files, monkeypatch):
    def slow(*args, **kwargs):
        assert 0 < kwargs["timeout"] <= 0.02
        raise TimeoutError

    monkeypatch.setattr(base_db, "regex", SimpleNamespace(compile=lambda _: SimpleNamespace(search=slow)))
    with pytest.raises(base_db.RegexSearchError, match="timed out"):
        files.search("abc", kb_id="reports", retrieval_type="rt_regex")


def test_regex_faiss_does_not_embed(tmp_path, monkeypatch):
    pytest.importorskip("faiss")
    from src.knowledge_base.knowledge_databases.faiss_db import FaissDB

    monkeypatch.setattr(base_db, "g_config", {})
    db = FaissDB(persist_directory=str(tmp_path))
    db._embedding = SimpleNamespace(embed_documents=lambda texts: [[1., 0.] for _ in texts])
    db.add_texts("reports", "a", [Chunk(content="ABC-12"), Chunk(content="XYZ-34")])
    db._embedding = None
    hits, length = db.search(r"^XYZ-\d+$", kb_id="reports", doc_ids=["a"], retrieval_type="rt_regex")
    assert [hit["content"] for hit in hits] == ["XYZ-34"] and length == 6


def test_regex_chroma_pages_through_documents(tmp_path, monkeypatch):
    pytest.importorskip("chromadb")
    from src.knowledge_base.knowledge_databases.chroma_db import ChromaDB

    monkeypatch.setattr(base_db, "g_config", {})
    db = ChromaDB(persist_directory=str(tmp_path))
    collection = db._get_or_create_collection(db._get_collection_names("reports")["text"])
    collection.add(ids=[str(i) for i in range(258)], embeddings=[[1., 0.]] * 258,
                   documents=["other"] * 256 + ["工单 42", "工单 91"],
                   metadatas=[{"kn_doc_id": "a", "version": "v2"}] * 257 + [{"kn_doc_id": "b"}])
    hits, _ = db.search(r"工单 \d+", kb_id="reports", retrieval_type="rt_regex", doc_ids=["a"],
                        metadata={"doc_version": "v2"})
    assert [hit["content"] for hit in hits] == ["工单 42"]


def test_regex_elasticsearch_closes_scroll_after_top_k(monkeypatch):
    helpers = pytest.importorskip("elasticsearch.helpers")
    from src.knowledge_base.knowledge_databases.elastic_search_db import ElasticSearchDB

    db = ElasticSearchDB.__new__(ElasticSearchDB)
    base_db.BaseDB.__init__(db)
    db._es_client = SimpleNamespace(indices=SimpleNamespace(exists=lambda **_: True))
    closed = []

    def scan(client, **options):
        assert options["index"].endswith("_reports")
        assert options["query"]["_source"] == [db._content_key, "metadata"]
        try:
            for i in range(3):
                yield {"_id": str(i), "_source": {db._content_key: f"ID-{i}", "metadata": {"kn_doc_id": str(i)}}}
            pytest.fail("should stop at Top K")
        finally:
            closed.append(True)

    monkeypatch.setattr(helpers, "scan", scan)
    hits, _ = db.search(r"ID-\d", k=1, kb_id="reports", retrieval_type="rt_regex", doc_ids=["1"])
    assert [hit["content"] for hit in hits] == ["ID-1"] and closed
    with pytest.raises(base_db.RegexSearchError):
        db.search(".", kb_id="*", retrieval_type="rt_regex")
