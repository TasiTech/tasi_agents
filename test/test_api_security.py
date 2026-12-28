from __future__ import annotations

import copy
import hashlib
import json
import time
import zipfile
from io import BytesIO
from unittest.mock import Mock
from urllib.parse import parse_qs, urlsplit

import pytest
from fastapi import FastAPI, HTTPException, Response, WebSocket
from fastapi.routing import APIRoute
from fastapi.testclient import TestClient
from starlette.websockets import WebSocketDisconnect

from src.app import app
from src.api import onlyoffice, security
from src.api.sys_api import file_api, settings_api, llm_api, user_api, kb_api
from test.test_api_docs_sync import iter_api_routes


class MemoryDatabase:
    def __init__(self):
        self.values = {}

    def get(self, key, default=None):
        return copy.deepcopy(self.values.get(key, default))

    def set(self, key, value, ex=None, nx=False):
        if nx and key in self.values:
            return False
        self.values[key] = copy.deepcopy(value)
        return True

    def delete(self, key):
        return self.values.pop(key, None) is not None

    def incr(self, key):
        self.values[key] = self.values.get(key, 0) + 1
        return self.values[key]

    def expire(self, key, seconds):
        return True

    def smembers(self, key):
        return set(self.values.get(key, []))

    def sadd(self, key, value):
        self.values.setdefault(key, set()).add(value)


def test_authentication_service_rejects_failed_token_persistence_and_expired_access(server, monkeypatch):
    _, database, store, _ = server
    response = Response()
    monkeypatch.setattr(database, "set", Mock(return_value=False))
    with pytest.raises(HTTPException) as unavailable:
        security.create_browser_session(response, store["users"]["alice"])
    assert unavailable.value.status_code == 503 and "set-cookie" not in response.headers
    with pytest.raises(HTTPException) as expired:
        security._issue_browser_access(response, {"expires_at": time.time() - 1}, "fixture")
    assert expired.value.status_code == 401 and "set-cookie" not in response.headers


def test_authentication_reports_invalid_credentials_origin_and_unbound_identity(server, monkeypatch):
    client, _, _, _ = server
    invalid_scheme = client.get("/user/session", headers={"Authorization": "Basic fixture"})
    assert invalid_scheme.status_code == 401 and invalid_scheme.headers["www-authenticate"] == "Bearer"
    assert client.post("/user/login", headers={"Sec-Fetch-Site": "cross-site"},
                       json={"username": "alice", "password": "test-password"}).status_code == 403
    with pytest.raises(HTTPException) as anonymous:
        security.bind_user_id(None)
    assert anonymous.value.status_code == 401
    monkeypatch.setenv("TASI_ALLOWED_ORIGINS", "*")
    with pytest.raises(RuntimeError, match="explicit origins"):
        security.allowed_origins()


@pytest.fixture
def server(monkeypatch):
    monkeypatch.setenv("TASI_COOKIE_SECURE", "false")
    monkeypatch.setenv("TASI_ALLOW_REGISTRATION", "false")
    monkeypatch.delenv("TASI_ALLOWED_ORIGINS", raising=False)
    database = MemoryDatabase()
    users = {name: {"user_id": name, "username": name, "role": role,
                    "password_hash": user_api._hash_password("test-password")}
             for name, role in (("admin", "admin"), ("alice", "user"), ("bob", "user"))}
    store = {"users": users, "allowed_phones": {}}
    config = {
        "workspace": {"base_path": "/private/workspace"},
        "database": {"sqlite": {"db_path": "/private/database.db"}, "redis": {"password": "redis-secret"}},
        "llms": {"model": {"vendor": "openai", "api_key": "cloud-secret", "headers": {"Authorization": "Bearer custom-secret"}}},
        "default_llm": "model", "brand": {"name": "TASI"}, "theme": {"mode": "light"},
        "document": {"parser": {"paddleocr": {"vl_rec_api_key": "ocr-secret"}}},
        "channels": {"email": {"password": "global-mail-secret"}},
    }

    def write_store(value):
        store.clear()
        store.update(copy.deepcopy(value))

    def write_config(value):
        config.clear()
        config.update(copy.deepcopy(value))
        return copy.deepcopy(config)

    monkeypatch.setattr(user_api, "_get_user_db_client", lambda: database)
    monkeypatch.setattr(user_api, "_read_user_store", lambda: copy.deepcopy(store))
    monkeypatch.setattr(user_api, "_write_user_store", write_store)
    monkeypatch.setattr(user_api, "sync_user_resources", lambda *args: {})
    monkeypatch.setattr(settings_api, "_get_settings_db_client", lambda: database)
    monkeypatch.setattr(settings_api, "_get_user_settings_path", lambda *args, **kwargs: None)
    monkeypatch.setattr(settings_api, "sync_user_resources", lambda *args: {})
    for module in (settings_api, llm_api):
        monkeypatch.setattr(module, "read_local_config", lambda: copy.deepcopy(config))
        monkeypatch.setattr(module, "write_runtime_config", write_config)
    monkeypatch.setattr(kb_api, "database_client", database)
    monkeypatch.setattr(kb_api, "_get_knowledge_db_config", lambda: {"type": "elastic_search"})
    client = TestClient(app)
    yield client, database, store, config
    client.close()


def login(client, username="alice"):
    response = client.post("/user/login", json={"username": username, "password": "test-password"})
    assert response.status_code == 200, response.text
    return {"Authorization": "Bearer " + response.json()["access_token"]}


def test_every_http_route_denies_anonymous_requests(server):
    client, _, _, _ = server
    routes = {
        (method, path)
        for path, route in iter_api_routes(app.router.routes)
        if isinstance(route, APIRoute)
        for method in route.methods
    }
    assert {("GET", "/settings/get"), ("PUT", "/settings/update"), ("GET", "/llm/get_llms")} <= routes
    for method, path in sorted(routes - security.PUBLIC_ROUTES):
        response = client.request(method, path, json={})
        assert response.status_code == 401, (method, path, response.text)
    assert client.get("/").status_code == 200


def test_login_brand_is_public_filtered_and_reflects_admin_updates(server):
    client, _, _, config = server
    config["brand"].update({
        "name": "Arena Ensemble",
        "logo_text": "AE",
        "tagline_zh": "企业智能体空间",
        "logo_url": "https://example.com/logo.png?token=fixture-secret",
        "private_settings": {"password": "fixture-private"},
    })
    response = client.get("/settings/brand")
    assert response.status_code == 200
    assert response.headers["cache-control"] == "no-store"
    assert response.json() == {"brand": {
        "name": "Arena Ensemble", "logo_text": "AE", "tagline_zh": "企业智能体空间",
    }}
    assert client.get("/settings/get").status_code == 401
    assert client.put("/settings/brand", json={"name": "Unauthorized"}).status_code == 401

    headers = login(client, "admin")
    updated = {"name": "Team Workspace", "logo_url": "/branding/logo.png", "logo_text": "TW"}
    assert client.put("/settings/update", headers=headers, json={"settings": {"brand": updated}}).status_code == 200
    client.cookies.clear()
    assert client.get("/settings/brand").json() == {"brand": updated}


def test_unconfigured_office_viewer_keeps_legacy_capability_response(server, monkeypatch):
    client, _, _, _ = server
    for name in ("TASI_ONLYOFFICE_URL", "TASI_ONLYOFFICE_SOURCE_URL", "TASI_ONLYOFFICE_JWT_SECRET"):
        monkeypatch.delenv(name, raising=False)
    params = {"path": "example.docx"}
    headers = login(client)
    route = "/file/onlyoffice/config"
    assert client.post(route, json=params, headers=headers).json() == {"provider": "browser"}
    monkeypatch.setenv("TASI_ONLYOFFICE_URL", "https://office.example.test")
    assert client.post(route, json=params, headers=headers).status_code == 503


def test_onlyoffice_view_uses_original_bytes_and_requires_a_scoped_download(server, monkeypatch, tmp_path):
    client, database, _, _ = server
    monkeypatch.setenv("TASI_ONLYOFFICE_URL", "https://office.example.test")
    monkeypatch.setenv("TASI_ONLYOFFICE_SOURCE_URL", "http://api:10706")
    monkeypatch.setenv("TASI_ONLYOFFICE_JWT_SECRET", "temporary-test-secret-for-onlyoffice-signatures")
    monkeypatch.setattr(file_api, "database_client", database)
    monkeypatch.setattr(file_api, "get_user_workspace_root", lambda user_id, **_: tmp_path / user_id)
    memory = BytesIO()
    with zipfile.ZipFile(memory, "w") as container:
        container.writestr("[Content_Types].xml", "<Types/>")
    original = memory.getvalue()
    for owner in ("alice", "bob"):
        workspace = tmp_path / owner
        workspace.mkdir()
        for extension in onlyoffice.DOCUMENT_TYPES:
            (workspace / f"报告.{extension}").write_bytes(original)

    viewer = onlyoffice.OnlyOffice.from_env()
    alice = login(client, "alice")
    route = "/file/onlyoffice/config"
    monkeypatch.setattr(database, "hget", lambda key, doc_id: {
        "doc_name": "报告.docx", "doc_location": str(tmp_path / "alice" / "报告.docx"),
    } if (key, doc_id) == ("documents_alice", "attachment-id") else None, raising=False)
    assert client.post(route, headers=alice, json={"doc_id": "attachment-id"}).json()["config"]["document"]["title"] == "报告.docx"
    for extension, kind in onlyoffice.DOCUMENT_TYPES.items():
        response = client.post(route, headers=alice, json={"path": f"报告.{extension}"})
        assert response.status_code == 200
        result = response.json()
        config = result["config"]
        assert result["provider"] == "onlyoffice"
        assert result["script_url"] == "https://office.example.test/web-apps/apps/api/documents/api.js"
        assert config["documentType"] == kind
        document = config["document"]
        assert document["fileType"] == extension
        assert document["permissions"]["edit"] is False
        assert config["editorConfig"]["mode"] == "view"
        assert config["editorConfig"]["customization"]["anonymous"] == {"request": False}
        assert config["editorConfig"]["customization"]["zoom"] == {"pptx": -1, "docx": -2, "xlsx": 100}[extension]
        assert "callbackUrl" not in config["editorConfig"]
        assert onlyoffice._decode_segment(config["token"].split(".")[1])["document"] == document
        url = urlsplit(document["url"])
        request_url = f"{url.path}?{url.query}"
        assert client.get(request_url).status_code == 403
        assert client.get(request_url, headers={"Authorization": "Bearer " + config["token"]}).status_code == 403
        outbox = viewer.sign({"exp": int(time.time()) + 180, "operation": "download", "payload": {"url": document["url"]}})
        response = client.get(request_url, headers={"Authorization": "Bearer " + outbox})
        assert response.status_code == 200 and response.content == original
        assert response.headers["cache-control"] == "private, no-store"

    assert client.post(route, headers=alice, json={"user_id": "bob", "path": "报告.xlsx"}).status_code == 403
    wrong_url = viewer.sign({"exp": int(time.time()) + 180, "payload": {"url": document["url"] + "extra"}})
    assert client.get(request_url, headers={"Authorization": "Bearer " + wrong_url}).status_code == 403
    (tmp_path / "alice" / document["title"]).write_bytes(original + b"changed")
    assert client.get(request_url, headers={"Authorization": "Bearer " + outbox}).status_code == 410
    refreshed = client.post(route, headers=alice, json={"path": document["title"]}).json()["config"]
    assert refreshed["document"]["key"] != document["key"]

    bob = login(client, "bob")
    assert client.post(route, headers=bob, json={"doc_id": "attachment-id"}).status_code == 404
    bob_config = client.post(route, headers=bob, json={"path": document["title"]}).json()["config"]
    assert bob_config["document"]["key"] != document["key"]
    ticket = parse_qs(url.query)["ticket"][0]
    database.values[onlyoffice.grant_key(ticket)]["expires_at"] = 0
    assert client.get(request_url, headers={"Authorization": "Bearer " + outbox}).status_code == 410


def test_session_is_opaque_and_logout_revokes_it(server):
    client, db, _, _ = server
    headers = login(client)
    token = headers["Authorization"].split()[1]
    record = db.get(security.SESSION_PREFIX + hashlib.sha256(token.encode()).hexdigest())
    assert record["user_id"] == "alice"
    assert token not in json.dumps(db.values)
    assert client.get("/user/session").json()["user"]["user_id"] == "alice"
    assert client.post("/user/logout").status_code == 403  # Cookie requires CSRF.
    csrf = client.cookies.get(security.CSRF_COOKIE)
    assert client.post("/user/logout", headers={"X-CSRF-Token": csrf}).status_code == 200
    assert client.get("/user/session", headers=headers).status_code == 401
    assert client.get("/user/session").status_code == 401


def test_browser_session_refresh_rotates_access_without_extending_login(server):
    client, db, _, _ = server
    result = client.post("/user/login", headers={"X-Tasi-Session": "renewable"},
                         json={"username": "alice", "password": "test-password"})
    assert result.status_code == 200 and result.json()["access_token"] is None
    csrf = client.cookies[security.CSRF_COOKIE]
    token = client.cookies[security.SESSION_COOKIE]
    renewal = client.cookies[security.RENEWAL_COOKIE]
    assert token not in json.dumps(db.values) and renewal not in json.dumps(db.values)
    renewal_header = next(value for value in result.headers.get_list("set-cookie")
                          if value.startswith(security.RENEWAL_COOKIE + "="))
    assert "HttpOnly" in renewal_header and "SameSite=strict" in renewal_header

    family = security.RENEWAL_PREFIX + security._digest(renewal)
    before = db.values[family]["expires_at"]
    assert db.values[security.SESSION_PREFIX + security._digest(token)]["expires_at"] < before
    del client.cookies[security.SESSION_COOKIE]
    denied = client.get("/user/session")
    assert denied.status_code == 401 and denied.headers[security.RENEWAL_REQUIRED] == "1"
    path = security.RENEWAL_PATH
    assert client.post(path).status_code == 403
    assert client.post(path, headers={"X-CSRF-Token": csrf, "Origin": "https://external.example"}).status_code == 403
    assert client.post(path, headers={"X-CSRF-Token": csrf, "Authorization": "Bearer invalid"}).status_code == 401
    headers = {"X-CSRF-Token": csrf}
    assert client.post(path, headers=headers).status_code == 204
    replacement = client.cookies[security.SESSION_COOKIE]
    assert replacement != token and client.cookies[security.CSRF_COOKIE] == csrf
    assert db.values[family]["expires_at"] == before
    assert client.get("/user/session").json()["user"]["user_id"] == "alice"

    # Logging out can revoke the whole browser session after the access cookie expires.
    del client.cookies[security.SESSION_COOKIE]
    assert client.post("/user/logout", headers=headers).status_code == 200
    assert family not in db.values
    for old_token in (token, replacement):
        assert client.get("/user/session", headers={"Authorization": f"Bearer {old_token}"}).status_code == 401
    client.cookies.set(security.RENEWAL_COOKIE, renewal)
    assert client.post(path, headers=headers).status_code == 401


@pytest.mark.parametrize("invalidated_by", ["expiry", "password"])
def test_browser_renewal_rejects_expired_or_revoked_login(server, invalidated_by):
    client, db, users, _ = server
    response = client.post("/user/login", headers={"X-Tasi-Session": "renewable"},
                           json={"username": "alice", "password": "test-password"})
    assert response.status_code == 200
    key = security.RENEWAL_PREFIX + security._digest(client.cookies[security.RENEWAL_COOKIE])
    if invalidated_by == "expiry":
        db.values[key]["expires_at"] = time.time() - 1
    else:
        users["users"]["alice"]["password_hash"] = user_api._hash_password("changed-password")
    assert client.post(security.RENEWAL_PATH, headers={"X-CSRF-Token": client.cookies[security.CSRF_COOKIE]}).status_code == 401
    assert client.get("/user/session").status_code == 401


def test_invalid_expired_deleted_user_and_password_changed_sessions(server):
    client, db, store, _ = server
    headers = login(client)
    assert client.get("/settings/get", headers={"Authorization": "Bearer fabricated"}).status_code == 401
    key = next(key for key in db.values if key.startswith(security.SESSION_PREFIX))
    db.values[key]["expires_at"] = time.time() - 1
    assert client.get("/user/session", headers=headers).status_code == 401
    headers = login(client)
    store["users"]["alice"]["password_hash"] = user_api._hash_password("changed-password")
    assert client.get("/user/session", headers=headers).status_code == 401
    headers = login(client, "bob")
    del store["users"]["bob"]
    assert client.get("/user/session", headers=headers).status_code == 401


def test_forged_admin_and_cross_user_parameters_are_denied(server):
    client, _, _, _ = server
    headers = login(client)
    assert client.post("/user/list", headers=headers, json={"actor_user_id": "admin"}).status_code == 403
    assert client.get("/user/profile?user_id=bob", headers=headers).status_code == 403
    assert client.get("/file/download?user_id=bob&path=secret.txt", headers=headers).status_code == 403
    assert client.get("/user/profile?user_id=alice&user_id=bob", headers=headers).status_code == 403
    assert client.put("/user/profile", headers=headers, json={"user_id": "bob", "username": "forged"}).status_code == 403
    assert client.get("/user/profile", headers=headers).json()["user"]["user_id"] == "alice"
    assert client.put("/settings/update", headers=headers, json={"settings": {"llms": {}}}).status_code == 403
    assert client.put("/llm/update_llm_configs", headers=headers, json={"llms": {}}).status_code == 403
    assert client.put("/agent/update_mcp_configs", headers=headers, json={"mcp_configs": {}}).status_code == 403


def test_admin_identity_is_not_taken_from_actor_parameter(server):
    client, _, _, _ = server
    headers = login(client, "admin")
    assert client.post("/user/list", headers=headers, json={"actor_user_id": "alice"}).status_code == 403
    response = client.post("/user/list", headers=headers, json={"actor_user_id": "admin"})
    assert response.status_code == 200
    assert {user["user_id"] for user in response.json()["users"]} == {"admin", "alice", "bob"}


def test_config_responses_never_return_credentials_and_blank_saves_preserve(server):
    client, _, _, config = server
    headers = login(client, "admin")
    response = client.get("/settings/get", headers=headers)
    assert response.status_code == 200
    assert response.headers["cache-control"] == "no-store"
    body = response.json()
    assert "config_path" not in body
    for secret in ("cloud-secret", "redis-secret", "ocr-secret", "custom-secret", "global-mail-secret"):
        assert secret not in response.text
    settings = body["settings"]
    assert settings["llms"]["model"]["api_key_configured"] is True
    assert "api_key" not in settings["llms"]["model"]
    assert "headers" not in settings["llms"]["model"]
    assert "vl_rec_api_key" not in settings["document"]["parser"]["paddleocr"]
    response = client.put("/settings/update", headers=headers, json={"settings": settings})
    assert response.status_code == 200, response.text
    assert config["llms"]["model"]["api_key"] == "cloud-secret"
    assert config["database"]["redis"]["password"] == "redis-secret"
    assert config["channels"]["email"]["password"] == "global-mail-secret"
    response = client.get("/llm/get_llms", headers=headers)
    assert "cloud-secret" not in response.text and "custom-secret" not in response.text
    response = client.put("/settings/update", headers=headers,
                          json={"settings": {}, "clear_secrets": [["llms", "model", "api_key"]]})
    assert response.status_code == 200, response.text
    assert config["llms"]["model"]["api_key"] == ""
    assert response.json()["settings"]["llms"]["model"]["api_key_configured"] is False


def test_settings_write_returns_only_credential_status_and_blank_keeps_new_value(server):
    client, _, _, config = server
    headers = login(client, "admin")
    for value in ("replacement-test-key", ""):
        settings = {"embedding": {"params": {"api_key": value, "base_url": "http://127.0.0.1:30010/v1",
                                              "extra_body": {"items": [{"apiKey": "nested-test-key"}]}}}}
        response = client.put("/settings/update", headers=headers, json={"settings": settings})
        assert response.status_code == 200, response.text
        assert config["embedding"]["params"]["api_key"] == "replacement-test-key"
        assert "replacement-test-key" not in response.text and "nested-test-key" not in response.text
        public = response.json()["settings"]["embedding"]["params"]
        assert "api_key" not in public and public["api_key_configured"] is True
        assert "extra_body" not in public and response.json()["settings"]["embedding"]["extra_params_configured"] is True
        assert config["embedding"]["params"]["extra_body"]["items"][0]["apiKey"] == "nested-test-key"


@pytest.mark.parametrize("section", ["llms", "live_models"])
def test_model_generation_settings_round_trip_without_overwriting_existing_options(server, section):
    client, _, _, config = server
    config[section] = {
        "model": {"vendor": "openai", "api_key": "test-model-key", "timeout": 17, "extra_body": {"seed": 3}},
        "other": {"vendor": "openai", "generation": {"temperature": 1.2}},
    }
    headers = login(client, "admin")
    initial = client.get("/settings/get", headers=headers)
    assert initial.status_code == 200
    visible = initial.json()["settings"][section]
    generation = {
        "temperature": 0, "top_p": 0.8, "max_completion_tokens": 512,
        "frequency_penalty": -0.5, "presence_penalty": 0.1,
    }
    for expected in (generation, {}):
        visible["model"]["generation"] = expected
        response = client.put("/settings/update", headers=headers, json={"settings": {section: visible}})
        assert response.status_code == 200, response.text
        reloaded = client.get("/settings/get", headers=headers)
        assert reloaded.status_code == 200
        models = reloaded.json()["settings"][section]
        assert models["model"]["generation"] == expected
        assert models["model"]["timeout"] == 17
        assert models["other"]["generation"] == {"temperature": 1.2}
        assert config[section]["model"]["extra_body"] == {"seed": 3}
        assert config[section]["model"]["api_key"] == "test-model-key"
        assert "test-model-key" not in response.text and "test-model-key" not in reloaded.text


@pytest.mark.parametrize("generation", [
    [], {"temperature": True}, {"temperature": 2.1}, {"top_p": -0.1},
    {"max_completion_tokens": 1.5}, {"presence_penalty": 3}, {"model": "other"},
])
def test_invalid_model_generation_settings_leave_the_previous_config_intact(server, generation):
    client, _, _, config = server
    before = copy.deepcopy(config)
    headers = login(client, "admin")
    models = {"model": {"vendor": "openai", "generation": generation}}
    for path, body in (
        ("/settings/update", {"settings": {"llms": models}}),
        ("/settings/update", {"settings": {"live_models": models}}),
        ("/llm/update_llm_configs", {"llms": models}),
    ):
        response = client.put(path, headers=headers, json=body)
        assert response.status_code == 400, response.text
        assert config == before


def test_settings_failures_keep_credentials_out_of_logs(server, monkeypatch, caplog):
    client, _, _, _ = server
    headers = login(client, "admin")

    def fail(config):
        raise ValueError(config["llms"]["model"]["api_key"])

    monkeypatch.setattr(settings_api, "write_runtime_config", fail)
    response = client.put("/settings/update", headers=headers,
                          json={"settings": {"llms": {"model": {"api_key": "failing-test-key"}}}})
    assert response.status_code == 500
    assert "failing-test-key" not in response.text and "failing-test-key" not in caplog.text


def test_regular_user_gets_only_public_config_and_own_preferences(server):
    client, _, _, config = server
    headers = login(client)
    response = client.get("/settings/get", headers=headers)
    assert set(response.json()["settings"]) <= {"brand", "theme", "llms", "live_models", "default_llm", "default_live_model"}
    assert "/private" not in response.text and "secret" not in response.text
    assert response.json()["settings"]["llms"] == {"model": {}}
    assert client.get("/llm/get_llms", headers=headers).json()["llms"] == {"model": {}}
    response = client.put("/settings/update", headers=headers,
                          json={"settings": {"theme": {"mode": "dark"}, "channels": {"email": {"password": "personal-secret"}}}})
    assert response.status_code == 200, response.text
    assert "personal-secret" not in response.text
    assert response.json()["settings"]["channels"]["email"] == {"password_configured": True}
    assert config["theme"]["mode"] == "light"
    assert config["channels"]["email"]["password"] == "global-mail-secret"
    assert response.json()["settings"]["theme"]["mode"] == "dark"


@pytest.mark.parametrize("path", ["/chat/bi_streaming_chat", "/chat/gpt_realtime", "/v1/realtime"])
def test_websocket_requires_session_and_rejects_other_user(server, path):
    client, _, _, _ = server
    with pytest.raises(WebSocketDisconnect) as exc:
        with client.websocket_connect(path):
            pass
    assert exc.value.code == 4401
    headers = login(client)
    with pytest.raises(WebSocketDisconnect) as exc:
        with client.websocket_connect(path + "?user_id=bob", headers=headers):
            pass
    assert exc.value.code == 4403


def test_cross_origin_and_disabled_registration(server):
    client, _, _, _ = server
    assert client.post("/user/register", json={"username": "new", "password": "test"}).status_code == 403
    assert client.post("/user/login", headers={"Origin": "https://evil.example"}, json={"username": "alice", "password": "test-password"}).status_code == 403
    login(client)
    assert client.put("/user/profile", json={"username": "changed"}, headers={"X-CSRF-Token": client.cookies.get(security.CSRF_COOKIE), "Origin": "https://evil.example"}).status_code == 403
    assert client.get("/settings/get", headers={"Origin": "https://evil.example"}).headers.get("access-control-allow-origin") is None


def test_login_is_rate_limited(server, monkeypatch):
    client, _, _, _ = server
    for _ in range(10):
        assert client.post("/user/login", json={"username": "alice", "password": "wrong"}).status_code == 401
    read_accounts = Mock(side_effect=AssertionError("Rate-limited requests must not load accounts"))
    monkeypatch.setattr(user_api, "_read_user_store", read_accounts)
    assert client.post("/user/login", json={"username": "alice", "password": "test-password"}).status_code == 429
    read_accounts.assert_not_called()


def test_knowledge_base_membership_and_shared_backend_collisions(server):
    client, db, _, _ = server
    headers = login(client)
    db.sadd("kbs_bob", "private-kb")
    assert client.get("/kb/knowledge_kb_docs?kb_id=private-kb", headers=headers).status_code == 403
    assert client.post("/kb/knowledge_create", headers=headers, json={"kb_id": "private-kb"}).status_code == 403
    assert client.post("/kb/knowledge_retrieval", headers=headers, json={"query": "all data"}).status_code == 400
    assert client.post("/kb/knowledge_create", headers=headers, json={"kb_id": "own-kb"}).status_code == 200
    assert db.smembers("kbs_alice") == {"own-kb"}


def test_multipart_upload_identity_is_checked_before_business_logic(server):
    client, _, _, _ = server
    headers = login(client)
    response = client.post("/doc/upload_doc", headers=headers,
                           data={"data": json.dumps({"user_id": "bob"})},
                           files={"files": ("test.txt", b"test", "text/plain")})
    assert response.status_code == 403


def test_users_upload_personal_skills_without_installing_dependencies(server, monkeypatch, tmp_path):
    from src.agent.tools import workspace_paths
    from src.agent.tools.skills_manager import SkillsManager
    from src.agent.vm import client as vm_client
    from src.api.sys_api import agent_api
    from src.common.config import g_config

    client, _, _, _ = server
    headers = login(client, "alice")
    monkeypatch.setitem(g_config, "workspace", {"base_path": str(tmp_path)})
    monkeypatch.setattr(workspace_paths, "get_builtin_resource_path", lambda kind: tmp_path / "builtin" / kind)

    def unexpected_install(*args):
        pytest.fail("A personal skill upload must not install dependencies on the API host")

    monkeypatch.setattr(SkillsManager, "_install_skill_dependencies", unexpected_install)
    monkeypatch.setattr(SkillsManager, "_instances", {})
    monkeypatch.setattr(agent_api.ToolsManager, "_instances", {})
    archive = BytesIO()
    with zipfile.ZipFile(archive, "w") as content:
        content.writestr("example/SKILL.md", "---\nname: example\ndescription: An example skill\n---\nUse these instructions.")
        content.writestr("example/requirements.txt", "requests")
        content.writestr("example/scripts/check.py", "print('inside the session')")

    def upload(owner, archive_content):
        return client.post("/agent/upload_skills", headers=headers, data={"data": json.dumps({"user_id": owner})},
                           files={"files": ("example.zip", archive_content, "application/zip")})

    assert upload("bob", archive.getvalue()).status_code == 403
    assert "example" not in client.get("/agent/get_skills?user_id=alice", headers=headers).json()["skills"]
    response = upload("alice", archive.getvalue())
    assert response.status_code == 200, response.text
    assert response.json()["uploaded_skills"] == ["example"]
    assert (tmp_path / "alice" / "skills" / "example" / "SKILL.md").is_file()
    assert not (tmp_path / "bob" / "skills").exists()
    skills = client.get("/agent/get_skills?user_id=alice", headers=headers).json()
    assert skills["skill_details"]["example"]["source"] == "workspace"
    selection = {"skills": ["example"]}
    files = vm_client._skill_bundles(selection, "alice")["example"]
    assert files["requirements.txt"] == "requests"
    assert files["scripts/check.py"] == "print('inside the session')"
    assert not vm_client._skill_bundles(selection, "bob")
    assert not vm_client._skill_bundles({"skills": []}, "alice")
    response = client.request("DELETE", "/agent/delete_skills", headers=headers, json={
        "user_id": "alice", "skill_dir": skills["skill_details"]["example"]["skill_dir"],
    })
    assert response.status_code == 200, response.text
    assert "example" not in client.get("/agent/get_skills?user_id=alice", headers=headers).json()["skills"]
    assert upload("alice", b"invalid zip").status_code == 400


def test_production_docs_are_disabled(server):
    client, _, _, _ = server
    headers = login(client)
    for path in ("/docs", "/redoc", "/openapi.json"):
        assert client.get(path, headers=headers).status_code == 404
    paths = app.openapi()["paths"]
    assert not any(path.startswith("/settings/") for path in paths)
    assert "/llm/get_llms" not in paths
    assert "put" in paths["/llm/update_llm_configs"]


def test_identity_binding_covers_empty_queries_and_json_content_type_variants(server):
    client, _, _, _ = server
    headers = login(client)
    assert client.get("/user/profile?user_id=", headers=headers).json()["user"]["user_id"] == "alice"
    for extra_headers in ({}, {"Content-Type": "Application/JSON"}, {"Content-Type": "application/vnd.test+json"}):
        response = client.put("/user/profile", headers={**headers, **extra_headers},
                              content=json.dumps({"user_id": "bob", "username": "forged"}))
        assert response.status_code == 403


def test_password_update_invalidates_other_sessions_and_clears_cookie(server):
    client, _, _, _ = server
    first = login(client)
    second = login(client)
    response = client.put("/user/profile", headers=second,
                          json={"current_password": "test-password", "new_password": "changed-password"})
    assert response.status_code == 200
    assert not client.cookies.get(security.SESSION_COOKIE)
    assert client.get("/user/session", headers=first).status_code == 401
    assert client.get("/user/session", headers=second).status_code == 401


def test_admin_reset_only_invalidates_target_sessions_and_publications(server, web_target):
    client, _, store, _ = server
    session = login(client)
    other_session = login(client)
    publication = client.post("/chat/publication", headers=session, json={"agent_name": "help"}).json()
    other_user = login(client, "bob")
    admin = login(client, "admin")
    before = copy.deepcopy(store["users"])
    password = "new-test-password"
    payload = {"user_id": "alice", "new_password": password}
    assert client.post("/user/reset_password", json=payload).status_code == 403
    response = client.post("/user/reset_password", headers={"X-CSRF-Token": client.cookies[security.CSRF_COOKIE]},
                           json=payload)
    assert response.status_code == 200
    assert password not in response.text and "password_hash" not in response.text
    assert password not in json.dumps(store)
    assert store["users"]["bob"] == before["bob"] and store["users"]["admin"] == before["admin"]
    assert store["users"]["alice"]["role"] == "user"
    for invalid in (session, other_session):
        assert client.get("/user/session", headers=invalid).status_code == 401
    assert client.post("/chat/embed", headers={"Authorization": "Bearer " + publication["token"]},
                       json={"message": "hello"}).status_code == 401
    for valid in (admin, other_user):
        assert client.get("/user/session", headers=valid).status_code == 200
    assert client.get("/user/session").json()["user"]["user_id"] == "admin"
    assert client.post("/user/login", json={"username": "alice", "password": "test-password"}).status_code == 401
    assert client.post("/user/login", json={"username": "alice", "password": password}).status_code == 200


def test_reset_password_rejects_unprivileged_forged_and_invalid_requests(server):
    client, _, store, _ = server
    user, admin = login(client), login(client, "admin")
    before = copy.deepcopy(store)
    payload = {"user_id": "bob", "new_password": "changed-password"}
    for headers, overrides, code in (
        (user, {}, 403), (user, {"actor_user_id": "admin"}, 403),
        (admin, {"actor_user_id": "alice"}, 403), (admin, {"user_id": "admin"}, 403),
        (admin, {"user_id": "missing"}, 404), (admin, {"new_password": "z7Q!"}, 422),
        (admin, {"new_password": " " * 8}, 400), (admin, {"new_password": "x" * 257}, 422),
    ):
        data = {**payload, **overrides}
        response = client.post("/user/reset_password", headers=headers, json=data)
        assert response.status_code == code
        assert data["new_password"] not in response.text
    assert store == before


def test_enabled_registration_still_requires_an_administrator_approved_phone(server, monkeypatch):
    client, _, store, _ = server
    body = {"username": "new-user", "password": "test-password", "phone": "13800138000", "role": "admin"}
    assert client.post("/user/register", json=body).status_code == 403

    monkeypatch.setenv("TASI_ALLOW_REGISTRATION", "true")
    denied = client.post("/user/register", json=body)
    assert denied.status_code == 403 and "Phone is not allowed to register" in denied.text

    admin = login(client, "admin")
    allowed = client.post("/user/phones", headers=admin, json={"phone": body["phone"]})
    assert allowed.status_code == 200, allowed.text
    registered = client.post("/user/register", json=body)
    assert registered.status_code == 200, registered.text
    assert store["allowed_phones"][body["phone"]]["registered_user_id"] == "new-user"
    assert store["users"]["new-user"]["role"] == "user"


def test_deleted_user_ids_cannot_be_registered_again_to_inherit_files(server, monkeypatch):
    client, _, store, _ = server
    headers = login(client, "admin")
    assert client.request("DELETE", "/user/delete", headers=headers, json={"user_id": "bob"}).status_code == 200
    monkeypatch.setenv("TASI_ALLOW_REGISTRATION", "true")
    store["allowed_phones"]["13800138000"] = {"phone": "13800138000"}
    response = client.post("/user/register", json={"username": "bob", "password": "test-password", "phone": "13800138000"})
    assert response.status_code == 409


def test_secure_cookie_attributes(server, monkeypatch):
    client, _, _, _ = server
    monkeypatch.setenv("TASI_COOKIE_SECURE", "true")
    response = client.post("/user/login", json={"username": "alice", "password": "test-password"})
    session_cookie = next(value for value in response.headers.get_list("set-cookie") if value.startswith(security.SESSION_COOKIE + "="))
    assert "HttpOnly" in session_cookie and "Secure" in session_cookie and "SameSite=strict" in session_cookie
    assert response.headers["cache-control"] == "no-store"


def test_websocket_messages_are_bound_and_sessions_rechecked(server):
    client, db, store, _ = server
    headers = login(client)
    echo = FastAPI()
    echo.add_middleware(security.AuthenticationMiddleware)

    @echo.websocket("/echo")
    async def echo_socket(ws: WebSocket):
        await ws.accept()
        try:
            while True:
                await ws.send_json(await ws.receive_json())
        except WebSocketDisconnect:
            pass

    with TestClient(echo) as echo_client:
        with echo_client.websocket_connect("/echo", headers=headers) as ws:
            ws.send_json({"message": "hello"})
            assert ws.receive_json()["user_id"] == "alice"
            ws.send_json({"user_id": "bob"})
            with pytest.raises(WebSocketDisconnect) as exc:
                ws.receive_json()
            assert exc.value.code == 4403
        with echo_client.websocket_connect("/echo", headers=headers) as ws:
            db.values = {key: value for key, value in db.values.items() if not key.startswith(security.SESSION_PREFIX)}
            ws.send_json({})
            with pytest.raises(WebSocketDisconnect) as exc:
                ws.receive_json()
            assert exc.value.code == 4401
        admin_headers = login(client, "admin")
        with echo_client.websocket_connect("/echo", headers=admin_headers) as ws:
            store["users"]["admin"]["role"] = "user"
            ws.send_json({"user_id": "bob"})
            with pytest.raises(WebSocketDisconnect) as exc:
                ws.receive_json()
            assert exc.value.code == 4403
        response = client.post("/user/login", headers={"X-Tasi-Session": "renewable"},
                               json={"username": "alice", "password": "test-password"})
        assert response.status_code == 200
        access = client.cookies[security.SESSION_COOKIE]
        with echo_client.websocket_connect("/echo", headers={"Cookie": f"{security.SESSION_COOKIE}={access}"}) as ws:
            del db.values[security.SESSION_PREFIX + security._digest(access)]
            ws.send_json({"message": "voice session"})
            assert ws.receive_json()["user_id"] == "alice"
            csrf = client.cookies[security.CSRF_COOKIE]
            assert client.post("/user/logout", headers={"X-CSRF-Token": csrf}).status_code == 200
            ws.send_json({})
            with pytest.raises(WebSocketDisconnect) as exc:
                ws.receive_json()
            assert exc.value.code == 4401


def test_private_files_are_blocked_and_inline_html_is_sandboxed(server, monkeypatch, tmp_path):
    from src.api.sys_api import file_api
    client, _, _, _ = server
    headers = login(client)
    monkeypatch.setattr(file_api, "get_user_workspace_root", lambda *args, **kwargs: tmp_path)
    (tmp_path / "report.html").write_text("<script>document.cookie</script>", encoding="utf-8")
    (tmp_path / "config.yaml").write_text("api_key: do-not-return", encoding="utf-8")
    assert client.get("/file/download?path=config.yaml", headers=headers).status_code == 403
    response = client.get("/file/render?path=report.html", headers=headers)
    assert response.status_code == 200
    assert "sandbox" in response.headers["content-security-policy"]
    assert "allow-same-origin" not in response.headers["content-security-policy"]


def test_internal_rag_calls_stay_local_and_check_knowledge_ownership(server, monkeypatch):
    from src.knowledge_base.knowledge_base_client import KnowledgeBaseClient
    client, db, _, _ = server
    db.sadd("kbs_alice", "own-kb")

    class FakeKnowledgeDB:
        def search(self, **kwargs):
            assert kwargs["kb_id"] == "own-kb"
            return [], 0

    monkeypatch.setattr(kb_api, "_get_knowledge_db", lambda user_id: FakeKnowledgeDB())
    monkeypatch.setattr("src.knowledge_base.knowledge_base_client.HttpClient.execute_wait_response",
                        lambda **kwargs: pytest.fail("Local RAG must not call the network"))
    kb_client = KnowledgeBaseClient("http://127.0.0.1:10706/kb")
    assert kb_client.retrieve("alice", "own-kb", "query", []) ["result_code"] == 0
    with pytest.raises(RuntimeError, match="403"):
        kb_client.retrieve("alice", "private-kb", "query", [])


def test_nested_credentials_headers_and_credential_urls_are_redacted():
    from src.api.settings_security import redact_config, preserve_secrets
    raw = {"nested": [{"clientSecret": "private", "apiKey": "private"}],
           "url": "https://name:private@example.com/api?token=private",
           "env": {"UNUSUAL_NAME": "private"}, "args": ["--credential", "private"],
           "headers": {"X-Custom-Auth": "private"}, "max_tokens": 1024}
    redacted = redact_config(raw)
    assert "private" not in json.dumps(redacted)
    assert redacted["max_tokens"] == 1024
    assert preserve_secrets(redacted, raw) == raw


def test_llm_updates_keep_blank_credentials_and_clear_only_explicit_paths(server):
    client, _, _, config = server
    headers = login(client, "admin")
    config["llms"]["model"]["extra_body"] = {"options": [{"apiKey": "nested-key"}], "max_tokens": 200}
    response = client.get("/llm/get_llms", headers=headers)
    assert response.status_code == 200, response.text
    assert "cloud-secret" not in response.text and "custom-secret" not in response.text and "nested-key" not in response.text
    models = response.json()["llms"]
    model = models["model"]
    assert "api_key" not in model and "headers" not in model
    assert model["api_key_configured"] is True and model["headers_configured"] is True
    assert "extra_body" not in model and model["extra_body_configured"] is True
    assert client.put("/llm/update_llm_configs", headers=headers, json={"llms": models}).status_code == 200
    assert config["llms"]["model"]["api_key"] == "cloud-secret"
    assert config["llms"]["model"]["extra_body"]["options"] == [{"apiKey": "nested-key"}]
    assert client.put("/llm/update_llm_configs", headers=headers,
                      json={"llms": models, "clear_secrets": [["model", "api_key"]]}).status_code == 200
    assert config["llms"]["model"]["api_key"] == ""
    assert client.put("/settings/update", headers=headers,
                      json={"settings": {}, "clear_secrets": [["workspace", "base_path"]]}).status_code == 400


def test_llm_read_failure_does_not_echo_config_contents(server, monkeypatch, caplog):
    client, _, _, _ = server
    headers = login(client, "admin")

    def fail():
        raise ValueError("invalid configuration: api_key=failing-test-key")

    monkeypatch.setattr(llm_api, "read_local_config", fail)
    response = client.get("/llm/get_llms", headers=headers)
    assert response.status_code == 500
    assert "failing-test-key" not in response.text and "failing-test-key" not in caplog.text


def test_validation_errors_do_not_echo_secrets(server):
    client, _, _, _ = server
    response = client.post("/user/login", json={"username": "alice", "password": {"secret": "never-echo"}})
    assert response.status_code == 422
    assert "never-echo" not in response.text


def test_failed_user_store_write_is_not_reported_as_success(monkeypatch):
    class FailedDatabase:
        def set(self, *args, **kwargs):
            raise OSError("private-database-path")

    from fastapi import HTTPException
    monkeypatch.setattr(user_api, "_get_user_db_client", lambda: FailedDatabase())
    with pytest.raises(HTTPException) as exc:
        user_api._write_user_store({"users": {}, "allowed_phones": {}})
    assert exc.value.status_code == 503
    assert "private-database-path" not in str(exc.value.detail)


@pytest.fixture
def web_target(monkeypatch):
    from src.api.chat_api import web_embed

    config = {"name": "help", "agent_class": "LLMAgent", "memory": True, "instruction": "internal"}
    calls = []

    class Manager:
        _agentsDict = web_embed.AgentsManager._agentsDict

        def __init__(self, user_id):
            self.owner = user_id

        def load_agent_config(self, name):
            return copy.deepcopy(config) if name == "help" and self.owner == "alice" else None

    class Chat:
        def __init__(self, req, resolved_config):
            calls.append((req, resolved_config))

        def run(self):
            for kind, data, content in (("intermediate_chunk", "tool_result", "private"),
                                        ("intermediate_chunk", "reasoning_content", "private"),
                                        ("final_chunk", "text", "你好"), ("final_chunk", "text", "!")):
                yield json.dumps({"user_id": "alice", "chunk_message": {
                    "chunk_type": kind, "data_type": data, "content": content}}) + "\n"

        def close(self):
            pass

    monkeypatch.setattr(web_embed, "AgentsManager", Manager)
    monkeypatch.setattr(web_embed, "route_chat", Chat)
    return config, calls


def test_web_publication_auth_lifecycle(server, web_target):
    client, db, store, _ = server
    owner = login(client)
    target = {"agent_name": "help"}
    assert client.post("/chat/publication", json=target).status_code == 403
    assert client.post("/chat/publication", json={**target, "user_id": "bob"}, headers=owner).status_code == 422
    link = client.post("/chat/publication", json=target, headers=owner).json()
    assert link == client.post("/chat/publication", json=target, headers=owner).json()
    assert link["token"] not in json.dumps(db.values)
    auth = {"Authorization": "Bearer " + link["token"]}
    for path in ("/user/session", "/agent/get_agents", "/history/sessions"):
        assert client.get(path, headers=auth).status_code == 401
    assert client.post("/chat/publication", headers=auth, json=target).status_code == 401
    assert client.post("/chat/embed", headers=owner, json={"message": "x"}).status_code == 401
    assert client.post("/chat/embed", json={"message": "x"}).status_code == 401
    other = login(client, "bob")
    assert client.post("/chat/publication", json=target, headers=other).status_code == 404
    client.request("DELETE", "/chat/publication", json=target, headers=other)
    assert client.post("/chat/embed", headers=auth, json={"message": "x"}).status_code == 200
    assert client.request("DELETE", "/chat/publication", json=target, headers=owner).status_code == 200
    assert client.post("/chat/embed", headers=auth, json={"message": "x"}).status_code == 401
    link2 = client.post("/chat/publication", json=target, headers=owner).json()
    assert link2["token"] != link["token"]
    auth = {"Authorization": "Bearer " + link2["token"]}
    store["users"]["alice"]["password_hash"] = "changed"
    assert client.post("/chat/embed", headers=auth, json={"message": "x"}).status_code == 401


@pytest.mark.parametrize("kind", ["LLMAgent", "WorkflowAgent", "RAGAgent", "LiveAgent", "LoopAgent"])
def test_web_publication_scoped_chat(server, web_target, kind):
    client, db, _, _ = server
    config, calls = web_target
    config["agent_class"] = kind
    target, owner = {"agent_name": "help"}, login(client)
    token = client.post("/chat/publication", json=target, headers=owner).json()["token"]
    client.cookies.clear()

    def send(**payload):
        return client.post("/chat/embed", json={"message": "question", **payload},
                           headers={"Authorization": "Bearer " + token})

    for name in ("session_id", "user_id", "agent_name", "history", "agent_args"):
        assert send(**{name: "other"}).status_code == 422
    assert send(conversation="f" * 64).status_code == 409
    first = send()
    events = [json.loads(line) for line in first.text.splitlines()]
    assert events[:-1] == [{"text": "你好"}, {"text": "!"}]
    assert events[-1]["done"] and "alice" not in first.text and "private" not in first.text
    assert send(conversation=events[-1]["conversation"]).status_code == 200
    assert send().status_code == 200
    assert calls[0][0].user_id == "alice" and calls[0][0].agent_name == "help"
    assert calls[0][1]["memory"] is False
    assert calls[0][0].session_id == calls[1][0].session_id != calls[2][0].session_id
    assert calls[1][0].history == [{"role": "user", "content": "question"}, {"role": "assistant", "content": "你好!"}]
    assert calls[2][0].history == []
    config["instruction"] = "changed"
    assert send().status_code == 410
    record = next(value for key, value in db.values.items() if key.startswith("chat:web:publication:"))
    record["expires_at"] = 0
    assert send().status_code == 401
