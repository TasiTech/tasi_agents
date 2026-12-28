import json
from unittest.mock import AsyncMock, Mock

from fastapi import HTTPException

from src.agent import vm
from src.agent.vm import attachments
from src.api.sys_api import doc_api
from src.common import g_config, session_documents
from src.common.data_base import SQLiteClient
from test.test_api_security import login, server


def test_document_upload_and_delete_support_object_store_errors(server, monkeypatch, tmp_path):
    client, _, _, _ = server
    headers = login(client)
    database = SQLiteClient(str(tmp_path / "docs.db"))
    monkeypatch.setattr(doc_api, "database_client", database)
    monkeypatch.setattr(doc_api, "doc_config", {"doc_store_mode": "s3"})
    monkeypatch.setattr(vm, "required", lambda: False)
    storage = Mock()
    storage.obj_exist.return_value = True
    storage.put.return_value = True
    monkeypatch.setattr(doc_api, "S3Conn", lambda: storage)
    data = {"data": json.dumps({"user_id": "alice"})}
    files = {"files": ("sample.png", b"image data", "image/png")}
    try:
        result = client.post("/doc/upload_doc", headers=headers, data=data, files=files)
        assert result.status_code == 200, result.text
        doc_id, = result.json()["doc_ids"]
        storage.rm.assert_called_once_with("alice_docs", "sample.png")
        storage.put.assert_called_once_with("alice_docs", "sample.png", b"image data")
        stored = database.hget("documents_alice", doc_id)
        assert stored["doc_type"] == "image" and stored["doc_store_mode"] == "s3"

        storage.reset_mock()
        storage.obj_exist.return_value = False
        storage.put.return_value = False
        failed = client.post("/doc/upload_doc", headers=headers, data=data, files=files)
        assert failed.status_code == 400
        assert len(database.hgetall("documents_alice")) == 1
        storage.rm.assert_not_called()

        storage.obj_exist.return_value = True
        response = client.delete("/doc/delete_doc", headers=headers, params={"user_id": "alice", "doc_id": doc_id})
        assert response.status_code == 200
        storage.rm.assert_called_once_with("alice_docs", "sample.png")
        assert database.hget("documents_alice", doc_id) is None

        for entity in ({"doc_location": "alice_docs/deleted.png", "doc_store_mode": "s3"}, {"doc_store_mode": "unknown"}):
            database.hset("documents_alice", "orphan", {**entity, "user_id": "alice"})
            storage.obj_exist.return_value = False
            assert client.delete("/doc/delete_doc", headers=headers, params={"user_id": "alice", "doc_id": "orphan"}).status_code == 200
            assert database.hget("documents_alice", "orphan") is None
    finally:
        database.close()


def test_document_upload_and_session_binding_map_isolation_and_storage_errors(server, monkeypatch):
    client, _, _, _ = server
    headers = login(client)
    monkeypatch.setattr(vm, "required", lambda: True)
    upload = AsyncMock(return_value=["guest-doc"])
    monkeypatch.setattr(attachments, "upload", upload)
    data = {"data": json.dumps({"user_id": "alice"})}
    files = {"files": ("guide.txt", b"guide", "text/plain")}
    result = client.post("/doc/upload_doc", headers=headers, data=data, files=files)
    assert result.status_code == 200 and result.json()["doc_ids"] == ["guest-doc"]
    assert upload.await_args.args[0].user_id == "alice"
    for exc, code in ((HTTPException(413, "too large"), 413), (OSError("fixture node unavailable"), 503)):
        upload.side_effect = exc
        failed = client.post("/doc/upload_doc", headers=headers, data=data, files=files)
        assert failed.status_code == code
    assert client.post("/doc/upload_doc", headers=headers, data={"data": "{broken"}, files=files).status_code == 400
    monkeypatch.setattr(vm, "required", lambda: False)
    monkeypatch.setattr(doc_api, "add_docs_to_session_context", Mock(side_effect=OSError("fixture parser unavailable")))
    context = client.post("/doc/session_context_add", headers=headers, json={
        "user_id": "alice", "session_id": "report-review", "doc_ids": ["guide"],
    })
    assert context.status_code == 500 and "fixture parser unavailable" not in context.text


def test_document_upload_uses_configured_local_storage_when_no_user_workspace_is_available(server, monkeypatch, tmp_path):
    client, _, _, _ = server
    headers = login(client)
    database = SQLiteClient(str(tmp_path / "docs.db"))
    storage = tmp_path / "local-files"
    monkeypatch.setattr(doc_api, "database_client", database)
    monkeypatch.setattr(doc_api, "doc_config", {"doc_store_mode": "local", "local_doc_store": str(storage)})
    monkeypatch.setattr(doc_api, "get_user_workspace_subdir", lambda *args, **kwargs: None)
    monkeypatch.setattr(vm, "required", lambda: False)
    route = "/doc/upload_doc"
    data = {"data": "{}"}
    try:
        for name in ("manual.txt", "notes.txt"):
            response = client.post(route, headers=headers, data=data, files={"files": (name, name.encode(), "text/plain")})
            assert response.status_code == 200, response.text
            document, = response.json()["doc_ids"]
            saved = database.hget("documents_alice", document)
            assert saved["doc_location"] == str(storage / "alice_docs" / name)
            assert (storage / "alice_docs" / name).read_bytes() == name.encode()
        (storage / "alice_docs" / "notes.txt").unlink()
        assert client.delete("/doc/delete_doc", headers=headers, params={"doc_id": document}).status_code == 200
        assert client.delete("/doc/delete_doc", headers=headers, params={"doc_id": document}).status_code == 404
        monkeypatch.setattr(database, "hset", Mock(side_effect=OSError("fixture storage down")))
        failure = client.post(route, headers=headers, data=data, files={"files": ("manual.txt", b"test", "text/plain")})
        assert failure.status_code == 500 and "fixture storage down" not in failure.text
    finally:
        database.close()


def test_document_list_decodes_legacy_records_and_info_handles_store_failure(server, monkeypatch):
    client, _, _, _ = server
    headers = login(client)
    database = Mock()
    database.hgetall.return_value = {}
    monkeypatch.setattr(doc_api, "database_client", database)
    assert client.get("/doc/doc_list", headers=headers).json()["doc_infos"] == {}
    database.hgetall.return_value = {
        "valid": b'{"doc_name": "report.txt"}', "invalid": "legacy corrupt value",
    }
    documents = client.get("/doc/doc_list", headers=headers, params={"user_id": "alice"}).json()["doc_infos"]
    assert documents == {"valid": {"doc_name": "report.txt"}, "invalid": {}}
    database.hget.return_value = '{"doc_name":"report.txt"}'
    params = {"user_id": "alice", "doc_id": "valid"}
    assert client.get("/doc/doc_info", headers=headers, params=params).json()["doc_info"]["doc_name"] == "report.txt"
    database.hget.return_value = '{"doc_name":"report.txt","user_id":"alice"}'
    assert client.delete("/doc/delete_doc", headers=headers, params=params).status_code == 200
    database.hdel.assert_called_once_with("documents_alice", "valid")
    database.hget.return_value = None
    assert client.delete("/doc/delete_doc", headers=headers, params=params).status_code == 404
    database.hdel.assert_called_once()
    database.hget.side_effect = OSError("fixture DB unavailable")
    response = client.get("/doc/doc_info", headers=headers, params=params)
    assert response.status_code == 500 and "fixture DB unavailable" not in response.text


def test_document_upload_session_context_and_delete_are_user_scoped(server, monkeypatch, tmp_path):
    client, _, _, _ = server
    workspace = tmp_path / "workspace"
    database = SQLiteClient(str(tmp_path / "documents.db"))
    monkeypatch.setitem(g_config, "workspace", {"base_path": str(workspace)})
    monkeypatch.setattr(vm, "required", lambda: False)
    monkeypatch.setattr(doc_api, "doc_config", {"doc_store_mode": "local"})
    monkeypatch.setattr(doc_api, "database_client", database)
    monkeypatch.setattr(session_documents, "database_client", database)
    records = []
    monkeypatch.setattr(session_documents, "append_history_record", lambda *args, **kwargs: records.append((args, kwargs)))

    try:
        alice = login(client, "alice")
        bob = login(client, "bob")
        content = b"April report contains three completed milestones."
        upload = client.post("/doc/upload_doc", headers=alice, data={
            "data": json.dumps({"user_id": "alice", "doc_version": "v2"}),
        }, files={"files": ("report.txt", content, "text/plain")})
        assert upload.status_code == 200, upload.text
        doc_id, = upload.json()["doc_ids"]
        file = workspace / "alice" / "docs" / "report.txt"
        assert file.read_bytes() == content

        details = {"user_id": "alice", "doc_id": doc_id}
        info = client.get("/doc/doc_info", headers=alice, params=details)
        assert info.status_code == 200
        assert info.json()["doc_info"]["doc_version"] == "v2"
        assert list(client.get("/doc/doc_list", headers=alice, params={"user_id": "alice"}).json()["doc_infos"]) == [doc_id]
        assert client.get("/doc/doc_info", headers=bob, params=details).status_code == 403
        assert client.delete("/doc/delete_doc", headers=bob, params={"user_id": "bob", "doc_id": doc_id}).status_code == 404

        context = client.post("/doc/session_context_add", headers=alice, json={
            "user_id": "alice", "session_id": "report-review", "doc_ids": [doc_id],
        })
        assert context.status_code == 200, context.text
        assert context.json()["docs"][0]["status"] == "ready"
        (event, metadata), = records
        assert content.decode() in event[1]
        assert metadata["user_id"] == "alice" and metadata["session_id"] == "report-review"

        delete = client.delete("/doc/delete_doc", headers=alice, params=details)
        assert delete.status_code == 200
        assert not file.exists()
        assert client.get("/doc/doc_info", headers=alice, params=details).status_code == 404
    finally:
        database.close()
