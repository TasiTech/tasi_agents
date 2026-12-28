import asyncio
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from fastapi import HTTPException

from src.api.sys_api import kb_api
from src.common import g_config
from src.common.data_base import SQLiteClient
from src.knowledge_base.kb_defs import Chunk
from src.knowledge_base.knowledge_databases.file_db import FileDB
from test.test_api_security import login, server


@pytest.fixture
def knowledge_storage(monkeypatch, tmp_path):
    database = SQLiteClient(str(tmp_path / "kb-metadata.db"))
    knowledge = FileDB(persist_directory=tmp_path / "kb", keyword_model="fixture")
    monkeypatch.setattr(kb_api, "database_client", database)
    monkeypatch.setattr(kb_api, "_get_knowledge_db_config", lambda: {"type": "file"})
    monkeypatch.setattr(kb_api, "_get_knowledge_db", lambda _: knowledge)
    try:
        yield database, knowledge
    finally:
        database.close()


def test_kb_ingestion_reports_completed_failed_and_missing_document_tasks(
    server, knowledge_storage, development_tools, monkeypatch,
):
    client, _, _, _ = server
    database, knowledge = knowledge_storage
    admin, bob = login(client, "admin"), login(client, "bob")
    target = {"user_id": "admin", "kb_id": "handbook"}
    assert client.post("/kb/knowledge_create", headers=admin, json=target).status_code == 200
    for doc in ("report", "empty", "broken"):
        database.hset("documents_admin", doc, {
            "doc_name": f"{doc}.txt", "doc_store_mode": "local", "doc_location": f"{doc}.txt", "doc_version": "v2",
        })
    database.hset("documents_admin", "incomplete", {"doc_name": "incomplete.txt"})
    reads = {}

    def parse(doc_id, filename, mode, location, callback, start, end):
        reads[doc_id] = (start, end)
        if doc_id == "empty":
            return []
        if doc_id == "broken":
            raise ValueError("fixture parser error")
        return [Chunk(content="Review complete", metadata={"chunk_id": "summary", "doc_name": filename})]

    monkeypatch.setattr(kb_api, "process_doc", parse)
    monkeypatch.setattr(kb_api, "threading", SimpleNamespace(
        Thread=lambda target, args: SimpleNamespace(start=lambda: target(*args)),
    ))
    assert client.post("/kb/knowledge_add", headers=bob, json={
        **target, "user_id": "bob", "doc_ids": ["report"],
    }).status_code == 403
    assert reads == {}
    ingestion = client.post("/kb/knowledge_add", headers=admin, json={
        **target, "doc_ids": ["report", "empty", "broken", "incomplete", "missing"], "start_ends": {"report": [1, 2]},
    })
    assert ingestion.status_code == 200, ingestion.text
    submitted = {task["doc_id"]: task for task in ingestion.json()["doc_tasks"]}
    assert {doc: row["status"] for doc, row in submitted.items()} == {
        "report": "processing", "empty": "processing", "broken": "processing",
        "incomplete": "failed", "missing": "failed",
    }
    assert reads == {"report": (1, 2), "empty": (0, 100000), "broken": (0, 100000)}
    assert knowledge.get_all_doc_ids("handbook") == ["report"]

    route = "/kb/knowledge_tasks_info"
    task_ids = [submitted[doc]["task_id"] for doc in ("broken", "report", "empty")]
    response = client.post(route, headers=admin, json={"user_id": "admin", "task_ids": [*task_ids, "unknown"]})
    assert response.status_code == 200, response.text
    tasks = response.json()["task_infos"]
    assert [task["task_id"] for task in tasks] == task_ids
    assert {task["doc_id"]: task["progress"] for task in tasks} == {"report": 100, "empty": -100, "broken": -100}
    assert "no chunks extracted" in tasks[2]["progress_msg"]
    listing = client.post(route, headers=admin, json={"user_id": "admin", "task_ids": []})
    assert listing.status_code == 200
    assert {task["task_id"] for task in listing.json()["task_infos"]} == set(task_ids)
    assert client.post(route, headers=bob, json={"user_id": "admin", "task_ids": task_ids}).status_code == 403
    assert client.post(route, headers=bob, json={"user_id": "bob", "task_ids": task_ids}).json()["task_infos"] == []


def test_kb_document_and_chunk_mutations_preserve_ownership_and_clean_saved_state(server, knowledge_storage):
    client, _, _, _ = server
    database, knowledge = knowledge_storage
    alice, bob = login(client), login(client, "bob")
    target = {"user_id": "alice", "kb_id": "handbook"}
    assert client.post("/kb/knowledge_create", headers=alice, json=target).status_code == 200
    knowledge.add_texts(kb_id="handbook", doc_id="report", chunks=[
        Chunk(content="First section", metadata={"chunk_id": "first", "doc_name": "report.txt"}),
        Chunk(content="Second section", metadata={"chunk_id": "second", "doc_name": "report.txt"}),
    ])
    assert client.get("/kb/knowledge_list", headers=alice, params={"user_id": "alice"}).json()["kb_ids"] == ["handbook"]
    docs_route = "/kb/knowledge_kb_docs"
    assert client.get(docs_route, headers=alice, params=target).json()["doc_ids"] == ["report"]
    assert client.get(docs_route, headers=bob, params=target).status_code == 403

    delete_chunk = "/kb/knowledge_delete_chunk"
    chunk = {**target, "doc_id": "report", "chunk_id": "first"}
    assert client.request("DELETE", delete_chunk, headers=bob, json={**chunk, "user_id": "bob"}).status_code == 403
    assert client.request("DELETE", delete_chunk, headers=alice, json={**chunk, "chunk_id": ""}).status_code == 400
    assert client.request("DELETE", delete_chunk, headers=alice, json=chunk).status_code == 200
    assert client.request("DELETE", delete_chunk, headers=alice, json=chunk).status_code == 400
    assert client.get(docs_route, headers=alice, params=target).json()["doc_ids"] == ["report"]
    assert client.put("/kb/knowledge_update_chunk", headers=alice, json={**chunk, "content": "old chunk"}).status_code == 400
    assert client.put("/kb/knowledge_update_chunk", headers=alice, json={**chunk, "content": None}).status_code == 422
    assert client.delete("/kb/knowledge_delete_doc", headers=alice, params={**target, "doc_id": ""}).status_code == 200
    assert client.get(docs_route, headers=alice, params=target).json()["doc_ids"] == ["report"]
    assert client.delete("/kb/knowledge_delete_doc", headers=alice, params={**target, "doc_id": "report"}).status_code == 200
    assert client.get(docs_route, headers=alice, params=target).json()["doc_ids"] == []

    baseline = kb_api.baseline_key("alice", "handbook")
    database.set(baseline, {"sentinel": True})
    assert client.delete("/kb/knowledge_delete_kb", headers=bob, params={**target, "user_id": "bob"}).status_code == 403
    assert database.get(baseline) == {"sentinel": True}
    assert client.delete("/kb/knowledge_delete_kb", headers=alice, params=target).status_code == 200
    assert client.get(docs_route, headers=alice, params=target).status_code == 403
    assert database.get(baseline) is None


def test_knowledge_backend_is_reused_by_config_and_local_paths_are_user_scoped(monkeypatch, tmp_path):
    factory = Mock(side_effect=[object(), object(), object(), object(), object()])
    monkeypatch.setattr(kb_api.KnowledgeDBFactory, "create_knowledge_db", factory)
    monkeypatch.setattr(kb_api, "_KNOWLEDGE_DB_CACHE", {})
    monkeypatch.setitem(g_config, "workspace", {"base_path": str(tmp_path)})
    monkeypatch.setitem(g_config, "knowledge_base", {"db": {"type": "file"}})
    alice = kb_api._get_knowledge_db("alice")
    assert kb_api._get_knowledge_db("alice") is alice
    bob = kb_api._get_knowledge_db("bob")
    assert bob is not alice
    assert factory.call_args_list[0].kwargs["persist_directory"] == str(tmp_path / "alice" / "kbs")
    assert factory.call_args_list[1].kwargs["persist_directory"] == str(tmp_path / "bob" / "kbs")
    monkeypatch.setitem(g_config, "knowledge_base", {"db": {"type": "file", "persist_directory": str(tmp_path / "configured")}})
    assert kb_api._get_knowledge_db("alice") is not alice
    assert factory.call_args.kwargs["persist_directory"] == str(tmp_path / "configured")
    monkeypatch.setitem(g_config, "knowledge_base", {"db": {"type": "elasticsearch", "url": "https://search.example.test"}})
    kb_api._get_knowledge_db("alice")
    assert factory.call_args.args == ("elastic_search",)
    assert "persist_directory" not in factory.call_args.kwargs
    monkeypatch.setattr(kb_api, "get_user_workspace_subdir", lambda *args, **kwargs: None)
    kb_api._build_knowledge_db("alice", {"type": "file"})
    assert factory.call_args.args == ("file",)
    assert "persist_directory" not in factory.call_args.kwargs
    assert kb_api._normalize_float(None, 0.1) == 0.1
    assert kb_api._normalize_positive_int(None, 4) == 4


def test_picture_retrieval_accepts_url_or_inline_image_and_requires_query_data(server, monkeypatch):
    client, database, _, _ = server
    alice = login(client)
    database.sadd("kbs_alice", "images")
    # The real backend returns typed Chunk objects.
    result = Chunk(content="Catalog illustration", metadata={"doc_id": "catalog"})
    legacy_result = {"content": "Supplemental image", "metadata": {"doc_id": "catalog"}}
    search = Mock(return_value=[result, legacy_result])
    monkeypatch.setattr(kb_api, "_get_knowledge_db", lambda _: SimpleNamespace(knn_picture_search=search))
    monkeypatch.setattr(kb_api, "record_activity", Mock())
    route = "/kb/knowledge_retrieval_picture"
    base = {"user_id": "alice", "kb_id": "images", "top_k": 2, "doc_ids": ["catalog"]}
    for query, expected in (
        ({"picture_url": "https://images.example.test/sample.png"}, "https://images.example.test/sample.png"),
        ({"picture_data": "data:image/png;base64,YWJj"}, b"abc"),
        ({"picture_data": "YWJj"}, b"abc"),
    ):
        response = client.post(route, headers=alice, json={**base, **query})
        assert response.status_code == 200, response.text
        assert response.json()["reference_list"] == [result.dict(), legacy_result]
        assert response.json()["reference_len"] == len(result.content) + len(legacy_result["content"])
        assert search.call_args.args == (expected,) and search.call_args.kwargs["doc_ids"] == ["catalog"]
    search.reset_mock()
    for request in (base, {**base, "kb_id": " "}):
        assert client.post(route, headers=alice, json=request).status_code == 400
    search.assert_not_called()
    monkeypatch.setattr(kb_api, "_get_knowledge_db", lambda _: None)
    empty = client.post(route, headers=alice, json={**base, "picture_data": "YWJj"})
    assert empty.status_code == 200 and empty.json()["reference_list"] == []


def test_local_kb_clients_validate_empty_identifiers_and_have_no_deletion_side_effect(monkeypatch):
    database = Mock()
    backend = Mock()
    monkeypatch.setattr(kb_api, "_get_knowledge_db", lambda user: backend)
    monkeypatch.setattr(kb_api, "database_client", database)
    for request in (
        kb_api.knowledge_retrieval_picture(kb_api.KnowledgeBasePictureRetrievalRequest(
            user_id=" ", kb_id="images", picture_url="https://images.example.test/image.png")),
        kb_api.knowledge_retrieval_picture(kb_api.KnowledgeBasePictureRetrievalRequest(
            user_id="alice", kb_id=" ", picture_url="https://images.example.test/image.png")),
        kb_api.knowledge_kb_docs(kb_api.KnowledgeBaseKBDocRequest(user_id="alice", kb_id="")),
        kb_api.knowledge_update_chunk(kb_api.KnowledgeBaseUpdateChunkRequest(
            user_id="alice", kb_id="handbook", chunk_id="", content="title")),
        kb_api.knowledge_snapshot(kb_api.KnowledgeBaseSnapshot(user_id="alice")),
    ):
        with pytest.raises(HTTPException) as invalid:
            asyncio.run(request)
        assert invalid.value.status_code == 400

    assert asyncio.run(kb_api.knowledge_delete_kb(kb_api.KnowledgeBaseDeleteRequest(user_id="alice", kb_id=""))) is None
    database.srem.assert_not_called()
    backend.delete_kb.assert_not_called()
    assert kb_api._normalize_metadata_filter({"document_version": "  v2 ", "private": "unused"}) == {"doc_version": "v2"}
    assert kb_api._normalize_metadata_filter({"version": " "}) == {}
    assert kb_api._normalize_positive_int(0, 3) == 3


def test_document_processing_preserves_backend_failure_progress_and_tolerates_unavailable_progress_store(
    development_tools, monkeypatch,
):
    database = Mock()
    database.hset.side_effect = OSError("fixture progress storage down")
    monkeypatch.setattr(kb_api, "database_client", database)
    kb_api._set_process("alice", "doc", "task", msg="queued")
    progress = database.hset.call_args.kwargs["value"]
    assert progress["progress"] == 0
    events = Mock()
    parse = Mock(return_value=[Chunk(content="Indexed text"), SimpleNamespace(metadata=None)])
    monkeypatch.setattr(kb_api, "process_doc", parse)

    def add_texts(*, doc_id, kb_id, chunks, callback):
        assert (doc_id, kb_id) == ("doc", "handbook")
        assert chunks[0].metadata["doc_version"] == "v2"
        callback(-1, "fixture index failure")

    monkeypatch.setattr(kb_api, "_get_knowledge_db", lambda user: SimpleNamespace(add_texts=add_texts))
    request = SimpleNamespace(user_id="alice", kb_id="handbook")
    kb_api.doc_process_worker(request, "doc", "report.txt", "local", "report.txt", " v2 ", "task", 0, 2, events)
    assert events.call_args.kwargs == {"prog": -1, "msg": "fixture index failure"}


def test_text_retrieval_rejects_empty_queries_and_shared_indexes_on_other_nodes(server, monkeypatch):
    from src.common import teams

    client, database, _, _ = server
    alice = login(client)
    database.sadd("kbs_alice", "handbook")
    search = Mock(return_value=(None, 0))
    monkeypatch.setattr(kb_api, "_get_knowledge_db", lambda _: SimpleNamespace(search=search))
    monkeypatch.setattr(kb_api, "record_activity", Mock())
    route = "/kb/knowledge_retrieval"
    target = {"user_id": "alice", "kb_id": "handbook"}
    assert client.post(route, headers=alice, json={**target, "query": ""}).status_code == 400
    search.assert_not_called()
    outcome = client.post(route, headers=alice, json={**target, "query": "policy"})
    assert outcome.status_code == 200 and outcome.json()["reference_list"] == []
    monkeypatch.setattr(kb_api, "_get_knowledge_db_config", lambda: {"type": "file"})
    monkeypatch.setattr(teams, "shared_knowledge", lambda *_: {"owner": "bob", "name": "handbook", "node": "other"})
    shared = client.post(route, headers=alice, json={**target, "kb_id": "teamkb_shared", "query": "policy"})
    assert shared.status_code == 409
    search.assert_called_once()
