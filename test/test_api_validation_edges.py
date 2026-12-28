import asyncio
import hashlib
import json
import time
from io import BytesIO
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock

import pytest
from fastapi import APIRouter, FastAPI, HTTPException, WebSocket
from fastapi.testclient import TestClient
from pypdf import PdfReader

from src.agent.cron.service import CronServiceRegistry
from src.agent.agents_manager import AgentsManager
from src.api import onlyoffice, security
from src.api.chat_api import web_embed
from src.api.settings_security import clear_secrets, redact_config
from src.api.sys_api import agent_api, doc_api, file_api, kb_api, settings_api, tasks_api, user_api
from src.routers import sandbox as sandbox_router
from test.test_api_security import login, server, web_target


def test_request_validation_rejects_malformed_json_and_unscoped_form_values(server):
    client, _, _, _ = server
    headers = login(client)
    malformed = client.put("/user/profile", headers={**headers, "Content-Type": "application/json"}, content=b"{")
    assert malformed.status_code == 400 and malformed.json()["detail"] == "Invalid JSON"
    assert client.put("/user/profile", headers=headers, json=["not a profile"]).status_code == 422
    attachments = {"files": ("file.txt", b"sample", "text/plain")}
    bad = client.post("/doc/upload_doc", headers=headers, data={"data": "[]"}, files=attachments)
    assert bad.status_code == 400 and bad.json()["detail"] == "Invalid form data"
    wrong_owner = client.post("/doc/upload_doc", headers=headers, files=attachments,
                              data={"user_id": "bob", "data": "{}"})
    assert wrong_owner.status_code == 403


def test_web_publication_rejects_excess_messages_before_agent_start(server, web_target, monkeypatch):
    client, database, _, _ = server
    headers = login(client)
    _, calls = web_target
    token = client.post("/chat/publication", headers=headers, json={"agent_name": "help"}).json()["token"]
    now = int(web_embed.time.time()) // 60
    monkeypatch.setattr(web_embed, "time", SimpleNamespace(time=lambda: now * 60 + 1))
    identifier = web_embed.security._digest(token)
    database.set(f"chat:web:rate:{identifier}:{now}", 60)
    limited = client.post("/chat/embed", headers={"Authorization": "Bearer " + token}, json={"message": "sample"})
    assert limited.status_code == 429 and limited.headers["retry-after"] == "60"
    assert calls == []


def test_legacy_user_store_location_and_failed_write_are_safe(tmp_path, monkeypatch):
    original_database = user_api._get_user_db_client()
    assert original_database is not None
    monkeypatch.setattr(user_api, "get_workspace_base_path", lambda: tmp_path)
    monkeypatch.setattr(user_api, "get_local_config_path", lambda: None)
    assert user_api.get_user_store_path() == tmp_path / "users.json"
    unavailable = Mock(set=Mock(return_value=False))
    monkeypatch.setattr(user_api, "_get_user_db_client", lambda: unavailable)
    with pytest.raises(HTTPException) as failed:
        user_api._write_user_store({"users": {}, "allowed_phones": {}})
    assert failed.value.status_code == 503
    assert not (tmp_path / "users.json").exists()


def test_admin_account_deletion_needs_another_admin_and_unprivileged_cli_calls_fail(server):
    client, _, store, _ = server
    for function, request in (
        (user_api.list_users_api, user_api.AdminListUsersRequest(actor_user_id="alice")),
        (user_api.add_user_phone_api, user_api.AdminAddUserPhoneRequest(actor_user_id="alice", phone="12345670000")),
    ):
        with pytest.raises(HTTPException) as denied:
            asyncio.run(function(request))
        assert denied.value.status_code == 403
    admin = login(client, "admin")
    store["users"]["bob"]["role"] = "admin"
    deleted = client.request("DELETE", "/user/delete", headers=admin, json={"user_id": "bob"})
    assert deleted.status_code == 200
    assert set(store["users"]) == {"admin", "alice"}
    assert store["users"]["admin"]["role"] == "admin"


def test_agent_tool_catalog_survives_schema_loading_failure_and_upload_deduplicates_skills(server, monkeypatch):
    client, _, _, _ = server
    headers = login(client)
    monkeypatch.setattr(agent_api.vm, "required", lambda *_: False)

    class LegacyTool:
        name = "legacy_tool"

        @property
        def parameters(self):
            raise ValueError("Legacy schema unavailable")

    upload = Mock(return_value={"uploaded_skills": ["report"]})
    manager = SimpleNamespace(tools=[LegacyTool()], upload_skill_archive=upload)
    monkeypatch.setattr(agent_api.ToolsManager, "get_instance", lambda **_: manager)
    listed = client.get("/agent/get_tools", headers=headers).json()["tools"]
    assert listed[0]["parameters"] == {"type": "object", "properties": {}}
    files = [SimpleNamespace(filename=f"{name}.zip", read=AsyncMock(return_value=b"sample")) for name in ("first", "second")]
    req = json.dumps({"user_id": "alice"})
    result = asyncio.run(agent_api.upload_skills_api(req, files))
    assert result.uploaded_skills == ["report"]
    assert set(result.upload_details) == {"first.zip", "second.zip"}
    assert upload.call_count == 2
    upload.side_effect = OSError("private workspace path")
    with pytest.raises(HTTPException) as failed:
        asyncio.run(agent_api.upload_skills_api(req, files))
    assert failed.value.status_code == 500
    assert "private workspace path" not in failed.value.detail["result_message"]


def test_shared_kb_index_respects_existing_ownership_and_reports_legacy_ingestion_status(server, monkeypatch):
    client, database, _, _ = server
    headers = login(client)
    database.sadd("kbs_alice", "shared-index")
    key = "security:kb_owner:" + hashlib.sha256(b"shared-index").hexdigest()
    database.set(key, "retired-owner")
    monkeypatch.setattr(kb_api, "_get_knowledge_db_config", lambda: {"type": "elastic_search"})
    backend = Mock()
    monkeypatch.setattr(kb_api, "_get_knowledge_db", backend)
    path = "/kb/knowledge_kb_docs"
    for kb_id in ("shared-index", "teamkb_handbook"):
        assert client.get(path, headers=headers, params={"kb_id": kb_id}).status_code == 403
    backend.assert_not_called()
    failing = Mock(hget=Mock(side_effect=OSError("private database path")))
    monkeypatch.setattr(kb_api, "database_client", failing)
    result = client.post("/kb/knowledge_tasks_info", headers=headers, json={"task_ids": ["missing"]})
    assert result.status_code == 200 and result.json()["task_infos"] == []
    assert "private database path" not in result.text


def test_trusted_file_document_and_scheduled_task_callers_require_an_account():
    operations = (
        doc_api.doc_list(""),
        file_api.render_file_api(""),
        tasks_api.list_tasks_api(""),
        tasks_api.create_task_api(tasks_api.CreateScheduledTaskRequest(user_id="", name="Status", prompt="Summarize")),
    )
    for operation in operations:
        with pytest.raises(HTTPException) as denied:
            asyncio.run(operation)
        assert denied.value.status_code == 400
        assert denied.value.detail["result_message"] == "user_id is required"


def test_scheduled_task_with_invalid_local_time_does_not_modify_queue(server, monkeypatch):
    client, _, _, _ = server
    headers = login(client)
    service = Mock(default_timezone="UTC")
    monkeypatch.setattr(CronServiceRegistry, "get_service", lambda account: service)
    result = client.post("/tasks/create", headers=headers, json={
        "name": "Review", "prompt": "Summarize", "scheduleType": "once", "runAt": "invalid timestamp",
    })
    assert result.status_code == 400
    service.add_job.assert_not_called()


def test_pdf_export_preserves_content_in_sparse_html_blocks(monkeypatch):
    monkeypatch.setattr(file_api, "_export_pdf_font_name", lambda: "Helvetica")
    markup = """<article> <h1></h1><h2>Review</h2><h4>Conclusion</h4><p></p><pre></pre>
    <ul><li></li><li>Next step</li></ul><table><tr></tr><tr><th>Value</th><th>Unit</th></tr>
    <tr><td>42</td></tr></table><table></table><span></span></article>"""
    content = file_api._build_message_pdf("Report", "", markup)
    text = PdfReader(BytesIO(content)).pages[0].extract_text()
    assert all(value in text for value in ("Report", "Review", "Conclusion", "Next step", "Value", "Unit", "42"))


def test_onlyoffice_source_grant_uses_the_configured_signing_key():
    viewer = onlyoffice.OnlyOffice("https://docs.example.test", "https://api.example.test", b"fixture" * 8)
    other = onlyoffice.OnlyOffice(viewer.viewer_url, viewer.storage_url, b"unrelated-fixture" * 4)
    ticket = "x" * 43
    claims = {"payload": {"url": viewer.source_url(ticket)}, "exp": int(time.time()) + 60}
    viewer.authorize_download("Bearer " + viewer.sign(claims), ticket)
    with pytest.raises(HTTPException) as invalid:
        viewer.authorize_download("Bearer " + other.sign(claims), ticket)
    assert invalid.value.status_code == 403


def test_skill_upload_rejects_oversized_archive_before_invoking_importer(monkeypatch):
    upload = Mock()
    monkeypatch.setattr(agent_api.ToolsManager, "get_instance",
                        lambda **_: SimpleNamespace(upload_skill_archive=upload))
    limit = 64 * 1024 * 1024
    file = SimpleNamespace(filename="oversized.zip", read=AsyncMock(return_value=bytes(limit + 1)))
    with pytest.raises(HTTPException) as denied:
        asyncio.run(agent_api.upload_skills_api('{"user_id":"alice"}', [file]))
    assert denied.value.status_code == 413
    file.read.assert_awaited_once_with(limit + 1)
    upload.assert_not_called()


def test_agent_deletion_reports_missing_or_unavailable_storage_without_success(server, monkeypatch):
    client, _, _, _ = server
    headers = login(client)
    remove = Mock(side_effect=[False, OSError("private path")])
    monkeypatch.setattr(AgentsManager, "delete_agent", remove)
    for name in ("missing", "unavailable"):
        response = client.request("DELETE", "/agent/delete_agents", headers=headers, json={"agent_name": name})
        assert response.status_code >= 400 and "private path" not in response.text
    assert [call.args for call in remove.call_args_list] == [("missing",), ("unavailable",)]


def test_file_listing_skips_disappeared_entries_and_unavailable_subdirectories(monkeypatch, tmp_path):
    monkeypatch.setattr(file_api, "get_user_workspace_root", lambda *args, **kwargs: tmp_path)
    gone = tmp_path / "deleted.md"
    current = tmp_path / "current.md"
    for path in (gone, current):
        path.write_text("fixture", encoding="utf-8")
    path_type = type(tmp_path)
    original_stat = path_type.stat
    original_is_file = path_type.is_file

    def stat(path, *args, **kwargs):
        if path == gone:
            raise FileNotFoundError(gone)
        return original_stat(path, *args, **kwargs)

    monkeypatch.setattr(path_type, "stat", stat)
    monkeypatch.setattr(path_type, "is_file", lambda path: path == gone or original_is_file(path))
    records = file_api._list_workspace_renderable_files("alice", limit=20)
    assert [item["name"] for item in records] == ["current.md"]


def test_configuration_ignores_stale_secret_flags_and_preserves_explicit_errors(server, monkeypatch):
    assert redact_config({"api_key": "fixture", "api_key_configured": False}) == {
        "api_key": "", "api_key_configured": True,
    }
    with pytest.raises(HTTPException) as empty_path:
        clear_secrets({"password": "fixture"}, [[]])
    assert empty_path.value.status_code == 400
    client, _, _, _ = server
    headers = login(client, "admin")
    monkeypatch.setattr(settings_api, "read_local_config", Mock(side_effect=HTTPException(409, "Settings changed")))
    response = client.get("/settings/get", headers=headers)
    assert response.status_code == 409 and response.json()["detail"] == "Settings changed"


def test_websocket_auth_preserves_text_control_frames_and_json_arrays(server):
    client, _, _, _ = server
    headers = login(client)
    app = FastAPI()
    app.add_middleware(security.AuthenticationMiddleware)

    @app.websocket("/echo")
    async def echo(ws: WebSocket):
        await ws.accept()
        for _ in range(2):
            await ws.send_text(await ws.receive_text())

    with TestClient(app) as websocket_client, websocket_client.websocket_connect("/echo?user_id=alice", headers=headers) as ws:
        for text in ("heartbeat", '["one","two"]'):
            ws.send_text(text)
            assert ws.receive_text() == text


def test_authorized_route_denies_access_when_identity_middleware_is_missing():
    router = APIRouter(route_class=security.AuthorizedRoute)
    handler = Mock()

    @router.get("/protected")
    def protected():
        return handler()

    app = FastAPI()
    app.include_router(router)
    with TestClient(app) as client:
        response = client.get("/protected")
    assert response.status_code == 401
    handler.assert_not_called()


def test_kb_empty_ingestion_and_index_changes_fail_without_mutating_backend(server, development_tools, monkeypatch):
    client, database, _, _ = server
    alice, admin = login(client), login(client, "admin")
    database.sadd("kbs_admin", "handbook")
    backend = Mock()
    monkeypatch.setattr(kb_api, "_get_knowledge_db", backend)
    route = "/kb/knowledge_add"
    assert client.post(route, headers=alice, json={"kb_id": "handbook", "doc_ids": []}).status_code == 403
    assert client.post(route, headers=admin, json={"kb_id": "handbook", "doc_ids": None}).status_code == 400
    assert client.post(route, headers=admin, json={"kb_id": "handbook", "doc_ids": []}).json()["doc_tasks"] == []
    empty = kb_api.KnowledgeBaseDeleteDocRequest(user_id="alice", kb_id="", doc_id="")
    with pytest.raises(HTTPException) as invalid:
        asyncio.run(kb_api.knowledge_delete_doc(empty))
    assert invalid.value.status_code == 400
    assert kb_api._attach_doc_version(["preserved"], "") == ["preserved"]
    backend.assert_not_called()


def test_node_settings_storage_failure_returns_unavailable_and_hides_private_details(server, monkeypatch):
    client, _, _, _ = server
    headers = login(client, "admin")
    monkeypatch.delenv("TASI_EXECUTION_BACKEND", raising=False)
    monkeypatch.setattr(sandbox_router, "required", lambda: True)
    store = sandbox_router.vm_settings
    monkeypatch.setattr(store, "update", Mock(side_effect=store.SettingsUnavailable("private configuration path")))
    result = client.put("/sandbox/vm/settings", headers=headers,
                        json={"host": "node.example.test", "port": 9743, "users": [], "revision": "0" * 64})
    assert result.status_code == 503 and "private configuration path" not in result.text


def test_pdf_text_helper_preserves_plain_inline_text():
    assert file_api._paragraph_text_from_node("  totals    < 10  ") == "totals &lt; 10"


def test_pdf_export_reuses_the_registered_font_and_file_hints_ignore_missing_folders(monkeypatch, tmp_path):
    monkeypatch.setattr(file_api.pdfmetrics, "getRegisteredFontNames", lambda: ["STSong-Light"])
    register = Mock()
    monkeypatch.setattr(file_api.pdfmetrics, "registerFont", register)
    assert file_api._export_pdf_font_name() == "STSong-Light"
    register.assert_not_called()
    path = "missing-folder/report.txt"
    assert file_api._describe_missing_workspace_file(tmp_path, path) == f"file not found: {path}"
