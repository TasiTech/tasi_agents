from types import SimpleNamespace

from src.api.sys_api import kb_api
from src.knowledge_base.kb_defs import Chunk
from src.knowledge_base.knowledge_databases.file_db import FileDB
from test.test_api_security import login, server


BASELINE_URL = "/kb/knowledge_tuning/baseline"
COMPARE_URL = "/kb/knowledge_tuning/compare"
KB = {"kb_id": "handbook", "user_id": "alice"}


def test_tuning_reuses_saved_baseline_after_content_and_retrieval_changes(server, monkeypatch):
    client, db, _, _ = server
    alice = login(client)
    db.sadd("kbs_alice", "handbook")
    db.sadd("kbs_alice", "draft-handbook")
    pages = {"handbook": "Submit receipts within 15 days.", "draft-handbook": "Submit receipts within 30 days."}
    calls = []

    def search(**options):
        calls.append(options)
        text = pages[options["kb_id"]]
        return [{"content": text, "metadata": {"doc_name": "Travel", "doc_version": options["metadata"].get("doc_version"),
                                                 "path": "private/source"}}], len(text)

    monkeypatch.setattr(kb_api, "_get_knowledge_db", lambda user: SimpleNamespace(search=search))
    cases = [{"query": "When are receipts due?", "expected_text": "within ３０  days"}, {"query": "Travel receipts"}]
    assert client.get(BASELINE_URL, headers=alice, params=KB).json() == {"baseline": None}
    response = client.post(BASELINE_URL, headers=alice, json={**KB, "options": {"doc_version": "v1"}, "cases": cases})
    assert response.status_code == 200, response.text
    baseline = response.json()["baseline"]
    assert baseline["run"]["matched_count"] == 0
    assert baseline["run"]["labeled_count"] == 1
    assert baseline["run"]["results"][0]["hits"][0] == {"text": pages["handbook"], "document": "Travel", "doc_version": "v1"}
    assert calls[0]["metadata"] == {"doc_version": "v1"}

    request = {**KB, "baseline_id": baseline["id"], "candidate_kb_id": "draft-handbook",
               "options": {"retrieval_type": "rt_keyword", "top_k": 3, "retrieval_threshold": 0.2, "doc_version": "v2"}}
    response = client.post(COMPARE_URL, headers=alice, json=request)
    assert response.status_code == 200, response.text
    candidate = response.json()["candidate"]
    assert candidate["matched_count"] == candidate["labeled_count"] == 1
    assert candidate["results"][0]["first_match"] == 1
    assert candidate["results"][1]["first_match"] is None
    assert [call["query"] for call in calls[:2]] == [call["query"] for call in calls[2:]]
    assert calls[-1] == {"query": "Travel receipts", "kb_id": "draft-handbook", "doc_ids": None, "k": 3,
                         "retrieval_type": "rt_keyword", "retrieval_threshold": 0.2, "metadata": {"doc_version": "v2"}}
    assert client.get(BASELINE_URL, headers=alice, params=KB).json()["baseline"] == baseline

    pages["handbook"] = pages["draft-handbook"]
    same_kb = client.post(COMPARE_URL, headers=alice, json={**request, "candidate_kb_id": "handbook"}).json()
    assert same_kb["candidate"]["matched_count"] == 1
    assert client.get(BASELINE_URL, headers=alice, params=KB).json()["baseline"] == baseline


def test_tuning_checks_both_kbs_baseline_identity_and_case_limits(server, monkeypatch):
    client, db, _, _ = server
    alice, bob, admin = [login(client, user) for user in ("alice", "bob", "admin")]
    db.sadd("kbs_alice", "handbook")
    db.sadd("kbs_bob", "bobs-handbook")
    monkeypatch.setattr(kb_api, "_get_knowledge_db", lambda _: SimpleNamespace(search=lambda **_: ([], 0)))
    body = {**KB, "options": {}, "cases": [{"query": "question"}]}
    assert client.get(BASELINE_URL, headers=bob, params=KB).status_code == 403
    assert client.post(BASELINE_URL, headers=admin, json=body).status_code == 403
    assert client.post(BASELINE_URL, headers=alice, json={**body, "cases": body["cases"] * 11}).status_code == 422
    assert client.post(BASELINE_URL, headers=alice, json={**body, "cases": [{"query": " "}]}).status_code == 422
    baseline = client.post(BASELINE_URL, headers=alice, json=body).json()["baseline"]
    compare = {**KB, "baseline_id": baseline["id"], "options": {}}
    assert client.post(COMPARE_URL, headers=alice, json={**compare, "candidate_kb_id": "bobs-handbook"}).status_code == 403
    assert client.post(BASELINE_URL, headers=alice, json=body).status_code == 200
    assert client.post(COMPARE_URL, headers=alice, json=compare).status_code == 409


def test_tuning_compares_a_real_chunk_update_in_file_db(server, monkeypatch, tmp_path):
    client, database, _, _ = server
    alice = login(client)
    database.sadd("kbs_alice", "handbook")
    knowledge = FileDB(persist_directory=tmp_path, keyword_model="fixture")
    monkeypatch.setattr(knowledge, "_detect_search_backend", lambda: (None, None))
    monkeypatch.setattr(knowledge, "_generate_search_keywords", lambda query, metadata=None: [query])
    monkeypatch.setattr(knowledge, "_rerank_reference", lambda query, chunks: chunks)
    monkeypatch.setattr(kb_api, "_get_knowledge_db", lambda _: knowledge)
    knowledge.add_texts(kb_id="handbook", doc_id="travel", chunks=[
        Chunk(content="Receipts are due within 15 days.", metadata={"chunk_id": "deadline", "doc_name": "Travel"}),
    ], callback=None)

    options = {"retrieval_type": "rt_keyword", "top_k": 1, "retrieval_threshold": 0}
    cases = [{"query": "receipts", "expected_text": "30 days"}]
    response = client.post(BASELINE_URL, headers=alice, json={**KB, "options": options, "cases": cases})
    assert response.status_code == 200, response.text
    baseline = response.json()["baseline"]
    assert baseline["run"]["results"][0]["hits"][0]["text"] == "Receipts are due within 15 days."
    updated = client.put("/kb/knowledge_update_chunk", headers=alice, json={
        **KB, "doc_id": "travel", "chunk_id": "deadline", "content": "Receipts are due within 30 days.",
    })
    assert updated.status_code == 200, updated.text
    response = client.post(COMPARE_URL, headers=alice, json={**KB, "baseline_id": baseline["id"], "options": options})
    assert response.status_code == 200, response.text
    after = response.json()["candidate"]
    assert after["matched_count"] == 1
    assert after["results"][0]["hits"][0]["text"] == "Receipts are due within 30 days."
