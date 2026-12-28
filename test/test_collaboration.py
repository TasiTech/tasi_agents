import asyncio
import hashlib
import json
import time
from types import SimpleNamespace
from urllib.parse import parse_qs, urlsplit

import httpx
import pytest

from src.agent.agents_manager import AgentsManager
from src.agent.catalog import Catalog
from src.agent.sandbox import sandbox_service
from src.agent.sandbox.files import WorkspaceFiles
from src.common import teams
from src.common.data_base import SQLiteClient
from src.common.session_store import append_session_message
from test.test_agent_runtime import factory, request, runtime, until
from test.test_api_security import login, server


def test_monitor_sees_metadata_only_and_admin_cancellation_is_attributed(server, runtime, factory):
    client, _, _, _ = server
    alice, admin = login(client, "alice"), login(client, "admin")
    row = runtime.start(request(text="private-chat-message"), "monitor-test")
    assert factory[1].wait(3)
    target = "/chat/task_monitor"
    assert client.get(target, headers=alice).status_code == 403
    result = client.get(target + "?account=alice&status=running", headers={**admin, "Content-Type": "application/json"})
    assert result.status_code == 200 and result.json()["items"][0]["id"] == row["id"]
    assert "private-chat-message" not in result.text and "session_id" not in result.text
    assert client.post(f"{target}/{row['id']}/cancel", headers=alice).status_code == 403
    assert client.post(f"{target}/{row['id']}/cancel", headers={**admin, "Content-Type": "application/json"}).status_code == 200
    until(lambda: runtime.store().get("alice", row["id"])["worker_done"])
    events = client.get(f"{target}/{row['id']}/audit", headers=admin).json()["events"]
    assert any(event["actor"] == "admin" and event["event"] == "run_cancel_requested" for event in events)
    assert "private-chat-message" not in str(events)


def test_branch_inherits_only_earlier_messages_and_requested_artifacts(server, runtime):
    client, _, _, _ = server
    alice, bob, admin = [login(client, user) for user in ("alice", "bob", "admin")]
    append_session_message(user_id="alice", session_id="source", role="user", content="question", record_type="user_text",
                           extra={"doc_ids": ["attachment"], "private_extra": "omit"})
    append_session_message(user_id="alice", session_id="source", role="assistant", content="first answer", record_type="final_result")
    append_session_message(user_id="alice", session_id="source", role="assistant", content="later answer", record_type="final_result")
    manifest = WorkspaceFiles(sandbox_service.execution_queue())
    with manifest.queue.connect() as db:
        for name, created in (("earlier.txt", time.time() - 60), ("later.txt", time.time() + 60)):
            db.execute("INSERT INTO artifacts VALUES(?,?,?,?,?,?)",
                       (name, "alice", "source", name, json.dumps({"filename": name}), created))
    response = client.get("/history/branch_points?session_id=source", headers=alice)
    points = response.json()["points"]
    body = {"session_id": "source", "message_id": points[1]["id"], "include_artifacts": True}
    assert client.post("/history/branch", headers=bob, json=body).status_code == 404
    assert client.post("/history/branch", headers=admin, json={**body, "user_id": "alice"}).status_code == 403
    branch = client.post("/history/branch", headers=alice, json=body)
    assert branch.status_code == 200, branch.text
    session = branch.json()["session_id"]
    records = client.get(f"/history/records?session_id={session}", headers=alice).json()["records"]
    assert [record["text"] for record in records] == ["question", "first answer"]
    assert records[0]["extra"] == {"doc_ids": ["attachment"]}
    assert manifest.list("alice", session) == [{"filename": "earlier.txt"}]
    assert len(client.get("/history/records?session_id=source", headers=alice).json()["records"]) == 3


def test_team_resource_copy_search_and_revocation(server, runtime, monkeypatch, tmp_path):
    from src.api.sys_api import kb_api

    client, db, _, _ = server
    team_db = SQLiteClient(str(tmp_path / "teams.sqlite3"))
    monkeypatch.setattr(teams, "backend", lambda: team_db)
    alice, bob, admin = [login(client, user) for user in ("alice", "bob", "admin")]
    manager = AgentsManager("alice")
    manager.save_agent({"name": "analyst", "agent_class": "LoopAgent", "instruction": "public prompt",
                        "api_key": "private-key", "headers": {"Authorization": "private-header"}}, "analyst")
    Catalog().save("alice", "prompt", "summary", {"text": "Summarize the report"}, publish=True)
    db.sadd("kbs_alice", "reports")
    searched = []
    def search(**kwargs):
        searched.append(kwargs["kb_id"])
        return [
            {"content": "unmatched excerpt", "metadata": {"doc_name": "report"}},
            "legacy result without structured metadata",
            {"content": "allowed excerpt", "metadata": {"doc_name": "report", "path": "/home/secret"}},
        ], 32
    def get_kb(owner):
        assert owner == "alice"
        return SimpleNamespace(search=search)
    monkeypatch.setattr(kb_api, "_get_knowledge_db", get_kb)
    created = client.post("/teams", headers=alice, json={"name": "Analysts"})
    assert created.status_code == 200, created.text
    base = "/teams/" + created.json()["id"]
    assert client.post("/teams", headers=alice, json={"name": " "}).status_code == 400
    assert client.get(base, headers=bob).status_code == 404
    assert client.get("/teams", headers=bob).json() == {"teams": []}
    assert client.put(base + "/members/bob", headers=alice).status_code == 200
    joined = client.get("/teams", headers=bob).json()["teams"]
    assert [team["id"] for team in joined] == [created.json()["id"]]
    assert client.put(base + "/members/admin", headers=bob).status_code == 403
    shares = {}
    for kind, name in (("agent", "analyst"), ("prompt", "summary"), ("kb", "reports")):
        result = client.post(base + "/shares", headers=alice, json={"kind": kind, "name": name})
        assert result.status_code == 200, result.text
        shares[kind] = result.json()["id"]
    detail = client.get(base, headers=bob)
    assert len(detail.json()["items"]) == 3 and "private-key" not in detail.text
    for kind in ("agent", "prompt"):
        copied = client.post(f"{base}/shares/{shares[kind]}/copy", headers=bob)
        assert copied.status_code == 200, copied.text
        name = copied.json()["name"]
        if kind == "agent":
            config = AgentsManager("bob").load_agent_config(name)
            assert config["instruction"] == "public prompt" and "api_key" not in config
        else:
            assert Catalog().get("bob", "prompt", name)["payload"]["text"] == "Summarize the report"
    search_request = {"kb_id": shares["kb"], "query": "report"}
    found = client.post("/kb/knowledge_retrieval", headers=bob, json=search_request)
    assert found.status_code == 200 and "allowed excerpt" in found.text and "/home/secret" not in found.text
    assert "unmatched excerpt" in found.text
    assert len(found.json()["reference_list"]) == 2
    assert searched == ["reports"]
    assert client.post("/kb/knowledge_retrieval", headers=admin, json={**search_request, "user_id": "bob"}).status_code == 403
    revoke = f"{base}/shares/{shares['kb']}"
    assert client.delete(revoke, headers=bob).status_code == 403
    assert client.delete(revoke, headers=alice).json() == {"ok": True}
    assert len(client.get(base, headers=bob).json()["items"]) == 2
    assert client.delete(base + "/members/bob", headers=alice).status_code == 200
    assert client.post("/kb/knowledge_retrieval", headers=bob, json=search_request).status_code == 403
    assert client.post(f"{base}/shares/{shares['agent']}/copy", headers=bob).status_code == 404


def test_oauth_pkce_session_binding_refresh_and_local_disconnect(server, runtime, monkeypatch):
    from cryptography.fernet import Fernet
    from src.agent.tools import mcp_oauth

    client, _, _, _ = server
    bob, alice = login(client, "bob"), login(client, "alice")
    url = "https://tools.example.test/mcp"
    issuer = "https://login.example.test"
    monkeypatch.setenv("TASI_MCP_OAUTH_PROFILES", json.dumps({"notes": {"url": url, "issuer": issuer, "client_id": "tasi"}}))
    monkeypatch.setenv("TASI_MCP_OAUTH_REDIRECT_URI", "https://tasi.example.test/api/agent/oauth/callback")
    monkeypatch.setenv("TASI_MCP_OAUTH_KEY", Fernet.generate_key().decode())
    sent = []

    def mock_request(method, target, **kwargs):
        if target.startswith("https://tools."):
            return {"resource": url, "authorization_servers": [issuer]}
        if method == "GET":
            return {"issuer": issuer, "authorization_endpoint": issuer + "/authorize", "token_endpoint": issuer + "/token",
                    "revocation_endpoint": issuer + "/revoke", "code_challenge_methods_supported": ["S256"]}
        sent.append((target, kwargs["data"]))
        return {"access_token": "secret-first" if len(sent) == 1 else "secret-refreshed",
                "refresh_token": "private-refresh", "token_type": "Bearer", "expires_in": 1 if len(sent) == 1 else 300}

    monkeypatch.setattr(mcp_oauth, "request_json", mock_request)
    response = client.post("/agent/oauth/notes/start", headers=alice)
    params = parse_qs(urlsplit(response.json()["authorization_url"]).query)
    assert params["code_challenge_method"] == ["S256"] and params["resource"] == [url]
    callback = "/agent/oauth/callback"
    body = {"state": params["state"][0], "code": "fake-code"}
    landing = client.get(callback, params=body, headers={"Sec-Fetch-Site": "cross-site"})
    assert landing.status_code == 200 and "fake-code" not in landing.text
    assert "no-store" in landing.headers["cache-control"]
    assert client.post(callback, headers=bob, json=body).status_code == 400
    assert client.post(callback, json=body).status_code == 403
    assert not sent
    csrf = client.cookies.get("tasi_csrf")
    assert client.post(callback, headers={"X-CSRF-Token": csrf, "Origin": "http://testserver"}, json=body).status_code == 200
    assert client.post(callback, headers=alice, json=body).status_code == 400
    hash_value = hashlib.sha256(sent[0][1]["code_verifier"].encode()).digest()
    assert mcp_oauth.base64.urlsafe_b64encode(hash_value).decode().rstrip("=") == params["code_challenge"][0]
    identity = mcp_oauth.grants("alice")["notes"]
    assert mcp_oauth.token_for("alice", "notes", identity) == "secret-refreshed"
    assert sent[1][1]["grant_type"] == "refresh_token"
    assert "secret" not in client.get("/agent/oauth", headers=alice).text
    bob_connections = client.get("/agent/oauth", headers=bob).json()["connections"]
    assert all(not row["connected"] for row in bob_connections)
    assert client.delete("/agent/oauth/notes", headers=alice).json()["provider_revoked"]
    with pytest.raises(mcp_oauth.OAuthError):
        mcp_oauth.token_for("alice", "notes", identity)


def test_saved_mcp_url_can_authorize_its_own_oauth_provider(server, runtime, monkeypatch):
    from contextlib import nullcontext
    from types import SimpleNamespace

    from cryptography.fernet import Fernet
    from src.agent.tools import mcp_oauth
    from src.agent.vm import mcp_catalog

    client, _, _, _ = server
    auth = login(client, "admin")
    monkeypatch.setenv("TASI_VM_USERS", "*")
    monkeypatch.setenv("TASI_DEV_OAUTH_PORT", "5173")
    monkeypatch.delenv("TASI_MCP_OAUTH_REDIRECT_URI", raising=False)
    monkeypatch.setenv("TASI_MCP_OAUTH_KEY", Fernet.generate_key().decode())
    name = "test-mcp"
    url = "https://tools.example.test/mcp"
    issuer = "https://login.example.test"
    metadata_url = "https://tools.example.test/metadata"
    mcp_config = "/agent/update_mcp_configs"
    oauth = "/agent/oauth"
    sent = []

    def provider(method, target, **kwargs):
        assert kwargs["public"] is True
        if target == metadata_url:
            return {"resource": url, "authorization_servers": [issuer]}
        if method == "GET":
            assert target == issuer + "/.well-known/oauth-authorization-server"
            return {"issuer": issuer, "authorization_endpoint": issuer + "/authorize",
                    "token_endpoint": issuer + "/token", "registration_endpoint": issuer + "/register",
                    "code_challenge_methods_supported": ["S256"], "token_endpoint_auth_methods_supported": ["none"],
                    "authorization_response_iss_parameter_supported": True}
        sent.append((target, kwargs))
        if target == issuer + "/register":
            assert kwargs["json"]["scope"] == "notes.read"
            return {"client_id": "fixture-client"}
        return {"access_token": "fixture-access", "token_type": "Bearer", "expires_in": 300}

    discovery = []

    def discover(user, servers):
        discovery.append(servers)
        return {key: [{"remote_name": "list", "description": "", "parameters": {}}] for key in servers}

    monkeypatch.setattr(mcp_oauth, "public_response", lambda *a, **k: nullcontext(SimpleNamespace(
        status=401, headers={"WWW-Authenticate": f'Bearer resource_metadata="{metadata_url}", scope="notes.read"'},
    )))
    monkeypatch.setattr(mcp_oauth, "public_addresses", lambda *a: [])
    monkeypatch.setattr(mcp_oauth, "request_json", provider)
    monkeypatch.setattr(mcp_catalog, "_request", discover)
    assert client.get(oauth, headers=auth).json()["connections"] == []
    payload = {"mcp_servers": {name: {"type": "streamable-http", "url": url}}}
    assert client.put(mcp_config, headers=auth, json={"mcp_configs": payload}).status_code == 200
    row, = client.get(oauth, headers=auth).json()["connections"]
    assert row["name"] == name and row["configured"] and not row["connected"]

    response = client.post(f"{oauth}/{name}/start", headers=auth)
    assert response.status_code == 200
    params = parse_qs(urlsplit(response.json()["authorization_url"]).query)
    assert params["resource"] == [url] and params["scope"] == ["notes.read"]
    assert params["redirect_uri"] == ["http://127.0.0.1:5173/api/agent/oauth/callback"]
    callback = {"state": params["state"][0], "code": "fixture-code"}
    assert client.post(f"{oauth}/callback", headers=auth, json=callback).status_code == 400
    assert client.post(f"{oauth}/callback", headers=auth, json={**callback, "issuer": issuer}).status_code == 200
    assert discovery[-1][name]["headers"]["Authorization"] == "Bearer fixture-access"
    connected = client.get(oauth, headers=auth)
    assert connected.json()["connections"][0]["connected"] and "fixture-access" not in connected.text
    assert sent[-1][1]["data"]["resource"] == url

    payload["mcp_servers"][name]["url"] = "https://tools.example.test/other"
    assert client.put(mcp_config, headers=auth, json={"service_name": name, "mcp_configs": payload}).status_code == 200
    assert not client.get(oauth, headers=auth).json()["connections"][0]["connected"]
    assert not discovery[-1][name].get("headers")


@pytest.mark.parametrize("address", ["127.0.0.1", "169.254.169.254", "192.168.1.100", "::1", "fe80::1"])
def test_oauth_public_transport_does_not_connect_to_private_dns_records(address, monkeypatch):
    from src.agent.tools import mcp_oauth

    monkeypatch.setattr(mcp_oauth.socket, "getaddrinfo", lambda *a, **k: [(None, None, None, None, (address, 443))])
    with pytest.raises(mcp_oauth.OAuthError, match="public HTTPS"):
        mcp_oauth.public_addresses("tools.example.test", 443)


def test_oauth_uses_configured_proxy_without_giving_up_tls_or_address_validation(monkeypatch):
    from contextlib import ExitStack
    from functools import lru_cache
    from types import SimpleNamespace
    from src.agent.tools import mcp_oauth

    calls = []
    proxy_url = "http://127.0.0.1:7897"
    response = SimpleNamespace(status=200, close=lambda: None, release_conn=lambda: None)
    pool = SimpleNamespace(
        urlopen=lambda method, path, **kwargs: calls.append((method, path, kwargs["headers"])) or response,
        close=lambda: None,
    )

    class Proxy:
        def __init__(self, url, **kwargs):
            assert url == proxy_url
            assert kwargs["server_hostname"] == kwargs["assert_hostname"] == "tools.example.test"
            assert kwargs["use_forwarding_for_https"] is False
            calls.append("created")

        def connection_from_host(self, host, port, *, scheme):
            assert (host, port, scheme) == ("93.184.216.34", 443, "https")
            return pool

        def clear(self):
            pass

    monkeypatch.setattr(mcp_oauth, "ProxyManager", Proxy)
    monkeypatch.setattr(mcp_oauth, "public_addresses", lambda host, port: ["93.184.216.34"])
    monkeypatch.setattr(mcp_oauth.requests.utils, "get_environ_proxies", lambda url: {"https": proxy_url})
    with ExitStack() as stack:
        @lru_cache
        def pools_for(origin):
            return mcp_oauth.open_public_pools(origin, stack)

        with mcp_oauth.public_response("GET", "https://tools.example.test/mcp", pools_for=pools_for) as received:
            assert received.status == 200
        with mcp_oauth.public_response("GET", "https://tools.example.test/metadata", pools_for=pools_for) as received:
            assert received.status == 200
    headers = {"Accept": "application/json", "Host": "tools.example.test"}
    assert calls == ["created", ("GET", "/mcp", headers), ("GET", "/metadata", headers)]


@pytest.mark.parametrize("name", ["kling-ai", "kling-ai-cn"])
def test_kling_oauth_discovers_media_tools_for_the_authorizing_user(name, server, runtime, monkeypatch):
    from cryptography.fernet import Fernet
    from src.agent.tools import mcp_oauth
    from src.agent.vm import mcp_catalog

    client, _, _, _ = server
    alice, bob = login(client, "alice"), login(client, "bob")
    resource = mcp_oauth.KLING_PROFILES[name]["url"]
    issuer = mcp_oauth.KLING_PROFILES[name]["issuer"]
    redirect = "https://tasi.example.test:8501/api/agent/oauth/callback"
    monkeypatch.setenv("TASI_MCP_OAUTH_REDIRECT_URI", redirect)
    monkeypatch.setenv("TASI_MCP_OAUTH_KEY", Fernet.generate_key().decode())
    monkeypatch.setenv("TASI_VM_USERS", "*")
    requests = []

    def provider(method, url, **kwargs):
        if method == "GET" and "protected-resource" in url:
            return {"resource": resource, "authorization_servers": [issuer]}
        if method == "GET":
            return {"issuer": issuer, "authorization_endpoint": issuer + "/authorize", "token_endpoint": issuer + "/token",
                    "registration_endpoint": issuer + "/register", "code_challenge_methods_supported": ["S256"],
                    "token_endpoint_auth_methods_supported": ["none"]}
        requests.append(url)
        if url == issuer + "/register":
            assert kwargs["json"]["redirect_uris"] == [redirect]
            assert kwargs["json"]["token_endpoint_auth_method"] == "none"
            return {"client_id": "dynamic-tasi"}
        assert url == issuer + "/token"
        assert kwargs["data"]["resource"] == resource
        assert kwargs["data"]["client_id"] == "dynamic-tasi"
        refresh = kwargs["data"]["grant_type"] == "refresh_token"
        return {"token_type": "Bearer", "expires_in": 300 if refresh else 1, "refresh_token": "private-refresh",
                "access_token": "private-current-bearer" if refresh else "private-initial-bearer"}

    media = ("text_to_image", "text_to_video", "query_tasks")

    def discover(user, servers):
        assert user == "alice" and set(servers) == {name}
        assert servers[name] == {"type": "streamable-http", "url": resource,
                                 "headers": {"Authorization": "Bearer private-current-bearer"}}
        return {name: [{"remote_name": tool, "description": "", "parameters": {}} for tool in media]}

    monkeypatch.setattr(mcp_oauth, "request_json", provider)
    monkeypatch.setattr(mcp_catalog, "_request", discover)
    response = client.post(f"/agent/oauth/{name}/start", headers=alice)
    assert response.status_code == 200
    url = urlsplit(response.json()["authorization_url"])
    params = parse_qs(url.query)
    assert url.netloc == urlsplit(issuer).netloc and params["client_id"] == ["dynamic-tasi"]
    body = {"state": params["state"][0], "code": "mock-code"}
    assert client.post("/agent/oauth/callback", headers=bob, json=body).status_code == 400
    assert client.post("/agent/oauth/callback", headers=alice, json=body).status_code == 200
    tools = mcp_catalog.saved_tools("alice")
    assert {tool.remote_name for tool in tools} == set(media)
    assert not mcp_catalog.saved_tools("bob")
    assert mcp_catalog.approved_connection("alice", tools[0], include_credentials=False) is None
    assert mcp_catalog.approved_connection("alice", tools[0])["headers"]["Authorization"] == "Bearer private-current-bearer"
    assert requests == [issuer + "/register", issuer + "/token", issuer + "/token"]
    snapshot = mcp_catalog._read("alice", "tools.json")
    visible = client.get("/agent/oauth", headers=alice)
    assert "private-" not in json.dumps(snapshot) + visible.text + json.dumps(tools[0].manifest())
    assert set(next(row for row in visible.json()["connections"] if row["name"] == name)["tools"]) == set(media)
    assert client.post(f"/agent/oauth/{name}/discover", headers=bob).status_code == 404
    assert client.delete(f"/agent/oauth/{name}", headers=alice).status_code == 200
    assert not mcp_catalog.saved_tools("alice")
    with pytest.raises(PermissionError):
        mcp_catalog.approved_connection("alice", tools[0])


def test_oauth_managed_key_persists_in_private_control_storage(runtime, monkeypatch):
    import os
    from src.agent.tools import mcp_oauth

    monkeypatch.delenv("TASI_MCP_OAUTH_KEY", raising=False)
    monkeypatch.setenv("TASI_MCP_OAUTH_MANAGED_KEY", "true")
    data = mcp_oauth.seal({"value": "test"})
    assert mcp_oauth.unseal(data) == {"value": "test"}
    if os.name != "nt":
        path = runtime.path().parent / "mcp-oauth.key"
        assert path.stat().st_mode & 0o077 == 0
        path.chmod(0o644)
        with pytest.raises(mcp_oauth.OAuthError):
            mcp_oauth.cipher()


def test_wsl_dev_places_managed_oauth_key_in_private_linux_storage(runtime, tmp_path, monkeypatch):
    from pathlib import Path
    from src.agent.tools import mcp_oauth

    if not hasattr(mcp_oauth.os, "getuid"):
        pytest.skip("WSL test requires Linux paths")
    monkeypatch.setenv("WSL_DISTRO_NAME", "test")
    monkeypatch.setenv("TASI_DEV_OAUTH_PORT", "5173")
    monkeypatch.setattr(Path, "home", classmethod(lambda cls: tmp_path))
    workspace = Path("/mnt/d/tasi-oauth-development-test/.agent-control")
    path = mcp_oauth.managed_key_path(workspace)
    assert path.is_relative_to(tmp_path / ".local" / "state")
    assert path.parent.stat().st_mode & 0o777 == 0o700
    assert mcp_oauth.managed_key_path(workspace) == path
    link = mcp_oauth.os.link

    def link_in_place(source, destination):
        assert Path(source).parent == Path(destination).parent
        link(source, destination)

    monkeypatch.setattr(mcp_oauth, "managed_key_path", lambda directory: path)
    monkeypatch.setattr(mcp_oauth.os, "link", link_in_place)
    assert mcp_oauth.managed_key(lambda: b"fixture") == b"fixture"


def test_oauth_tools_use_the_authorized_account_through_the_mcp_sdk(monkeypatch, development_tools):
    from mcp.server.fastmcp import FastMCP
    from mcp.server.transport_security import TransportSecuritySettings
    from src.agent.tools import mcp_oauth

    mcp = FastMCP("notes", stateless_http=True, json_response=True,
                  transport_security=TransportSecuritySettings(allowed_hosts=["notes.example.test"]))

    @mcp.tool()
    def title() -> str:
        return "mock note"

    authorized = []
    app = mcp.streamable_http_app()

    async def check_headers(scope, receive, send):
        authorized.append(dict(scope["headers"]).get(b"authorization"))
        await app(scope, receive, send)

    monkeypatch.setattr(mcp_oauth, "profile", lambda name, user=None: {"url": "https://notes.example.test/mcp"})
    grants = {("alice", "notes", "grant-a"): "account-a-token", ("bob", "notes", "grant-b"): "account-b-token"}
    monkeypatch.setattr(mcp_oauth, "token_for", lambda user, name, identity: grants[user, name, identity])
    real = httpx.AsyncClient
    monkeypatch.setattr(httpx, "AsyncClient", lambda **kwargs: real(**kwargs, transport=httpx.ASGITransport(app=check_headers)))

    async def exercise():
        async with app.router.lifespan_context(app):
            client = mcp_oauth.OAuthClient("alice", "notes", "grant-a")
            assert [tool.name for tool in await client.list_tools()] == ["title"]
            result = await mcp_oauth.OAuthClient("bob", "notes", "grant-b").call_tool("title", {})
            assert not result.isError and "mock note" in result.content[0].text

    asyncio.run(exercise())
    assert set(authorized) == {b"Bearer account-a-token", b"Bearer account-b-token"}


def test_execution_gateway_pins_identity_and_never_switches_existing_accounts(server, monkeypatch):
    from src.api.execution_nodes import account_node, configured_nodes

    client, db, _, _ = server
    alice, bob, admin = [login(client, name) for name in ("alice", "bob", "admin")]
    nodes = {"east": "https://east.example.test", "west": "https://west.example.test"}
    monkeypatch.setenv("TASI_EXECUTION_NODES", json.dumps(nodes))
    observed = []
    real = httpx.AsyncClient

    async def worker(req):
        observed.append((req.url.host, req.url.path))
        return httpx.Response(200, stream=httpx.ByteStream(b'{"worker":true}'), headers={"content-type": "application/json"})

    monkeypatch.setattr(httpx, "AsyncClient", lambda **kwargs: real(**kwargs, transport=httpx.MockTransport(worker)))
    a = account_node(db, configured_nodes(), "alice")
    b = "east" if a == "west" else "west"
    key = "execution:node:" + hashlib.sha256(b"bob").hexdigest()
    db.set(key, b)
    assert client.get("/chat/runs?session_id=test&node=" + b, headers=alice).status_code == 200
    assert observed[-1][0] == urlsplit(nodes[a]).hostname
    assert client.get("/chat/runs?session_id=test", headers=bob).status_code == 200
    assert observed[-1][0] == urlsplit(nodes[b]).hostname
    assert client.get("/chat/task_monitor?node=" + b, headers=admin).status_code == 200
    assert observed[-1][0] == urlsplit(nodes[b]).hostname
    assert client.get("/chat/usage/rankings?node=" + b, headers=admin).status_code == 200
    assert observed[-1][0] == urlsplit(nodes[b]).hostname
    assert client.get("/chat/usage/rankings?node=" + b, headers=alice).status_code == 200
    assert observed[-1][0] == urlsplit(nodes[a]).hostname
    monkeypatch.setenv("TASI_EXECUTION_NODES", json.dumps({b: nodes[b]}))
    assert client.get("/chat/runs?session_id=test", headers=alice).status_code == 503
    assert client.get("/chat/runs?session_id=test", headers=bob).status_code == 200
    monkeypatch.delenv("TASI_EXECUTION_NODES")
    monkeypatch.setenv("TASI_EXECUTION_NODE_ID", b)
    assert client.get("/chat/runs?session_id=test", headers=alice).status_code == 403
