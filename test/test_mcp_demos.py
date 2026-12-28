import asyncio
import json
import sys
from contextlib import asynccontextmanager
from datetime import timedelta
from types import SimpleNamespace

import pytest

from src.agent.runtime import audit
from src.agent.runtime.models import UsageQuota
from src.agent.runtime.store import RunCapacity
from src.agent.runtime.usage import totals, utc_day
from src.agent.tools.mcp_tool import McpClient
from src.agent.vm import client
from src.agent.vm import bridge, mcp_catalog
from src.agent.vm.mcp_demo import demo_connections
from src.agent.vm.mcp_runtime import DiscoveredTool, discover, identifier, list_all
from src.agent.tools.mcps_manager import McpManager
from src.api.sys_api.agent_api import UpdateMcpConfigsRequest, get_mcps_api, get_tools_api, update_mcp_configs_api
from src.api.settings_security import redact_config
from src.agent.tools.tools_manager import ToolsManager
from test.test_agent_runtime import request, runtime

DEMO_NAMES = (identifier("demo_stdio", "echo"), identifier("demo_http", "add"))


@pytest.fixture(autouse=True)
def isolated_catalog(monkeypatch):
    monkeypatch.setattr(ToolsManager, "_instances", {})
    monkeypatch.setattr(McpManager, "_instances", {})

    def discover_in_test_worker(user, servers):
        with monkeypatch.context() as worker:
            worker.setattr(bridge, "channel", object())
            return asyncio.run(discover(servers))
    monkeypatch.setattr(mcp_catalog, "_request", discover_in_test_worker)


def test_sdk_transports_invoke_discovered_tools(monkeypatch):
    config = {item["name"]: {"type": item["transport"], **{k: v for k, v in item.items()
              if k in ("command", "args", "url")}} for item in demo_connections()}
    assert all("error" in item for item in asyncio.run(discover(config)).values())  # No guest means no connection.
    monkeypatch.setattr(bridge, "channel", object())
    catalog = asyncio.run(discover(config))
    for name, arguments, expected in (
        ("demo_stdio", {"text": "中文 MCP"}, {"text": "中文 MCP"}),
        ("demo_http", {"a": 2, "b": 3}, {"sum": 5}),
    ):
        assert isinstance(catalog[name], list) and len(catalog[name]) == 1, (name, catalog[name])
        tool = DiscoveredTool(name, config[name]["type"], catalog[name][0])
        assert set(tool.parameters["properties"]) == set(arguments)
        tool.bind_approval({"connection": config[name], "receipt": "approved"})
        result = asyncio.run(tool.execute(**arguments))
        assert result.success, result.error
        assert json.loads(result.content) == expected
        assert not asyncio.run(tool.execute(**arguments)).success


@pytest.mark.usefixtures("development_tools")
def test_streamable_http_connection_uses_configured_headers_and_timeout(monkeypatch):
    import mcp
    from mcp.client import streamable_http

    @asynccontextmanager
    async def transport(*, url, headers, sse_read_timeout):
        assert url == "https://example.com/mcp"
        assert headers == {"Authorization": "Bearer test"}
        assert sse_read_timeout == timedelta(seconds=45)
        yield "reader", "writer", None

    class Session:
        def __init__(self, reader, writer):
            assert (reader, writer) == ("reader", "writer")

        async def __aenter__(self):
            return self

        async def __aexit__(self, *_):
            return None

        async def initialize(self):
            return None

        async def list_tools(self):
            return SimpleNamespace(tools=["first", "second"])

        async def list_resources(self):
            return SimpleNamespace(resources=[])

    async def connect():
        mcp_client = McpClient()
        async with mcp_client._exit_stack:
            await mcp_client.connect("example", {
                "type": "streamable-http",
                "url": "https://example.com/mcp",
                "headers": {"Authorization": "Bearer test"},
                "sse_read_timeout": 45,
            })
            assert mcp_client.tools == ["first", "second"]

    monkeypatch.setattr(streamable_http, "streamablehttp_client", transport)
    monkeypatch.setattr(mcp, "ClientSession", Session)
    asyncio.run(connect())


def save_connections(user_id, *names):
    servers = {}
    for example in demo_connections():
        if example["name"] in names:
            fields = {key: example[key] for key in ("command", "args", "url") if key in example}
            servers[example["name"]] = {"type": example["transport"], **fields}
    result = asyncio.run(update_mcp_configs_api(UpdateMcpConfigsRequest(user_id=user_id, mcp_configs={"mcp_servers": servers})))
    assert result.result_code == 0


def test_vm_catalog_and_explicit_selection(runtime, monkeypatch):
    monkeypatch.setenv("TASI_VM_USERS", "alice,bob")
    assert not asyncio.run(get_tools_api("unlisted")).tools
    assert not {item["name"] for item in asyncio.run(get_tools_api("alice")).tools} & set(DEMO_NAMES)
    save_connections("alice", "demo_http")
    for user, expected in (("alice", {DEMO_NAMES[1]: "streamable-http"}), ("bob", {})):
        catalog = asyncio.run(get_tools_api(user)).tools
        transports = {item["name"]: item["mcp_transport"] for item in catalog if "mcp_transport" in item}
        assert transports == expected
    assert not set(DEMO_NAMES) & set(client.guest_config({"agent_class": "LoopAgent", "tools": ["ALL"]}, "alice")["tools"])
    node = {"type": "mcp_call", "tool_name": DEMO_NAMES[1], "args": {"a": 2, "b": 3}}
    config = {"agent_class": "WorkflowAgent", "workflow": {"nodes": [node]}}
    assert set(DEMO_NAMES) & set(client.guest_config(config, "alice")["tools"]) == {DEMO_NAMES[1]}
    assert not set(DEMO_NAMES) & set(client.guest_config(config, "bob")["tools"])
    node["mcp_server"] = "untrusted-config"
    with pytest.raises(PermissionError):
        client.guest_config(config, "alice")
    save_connections("alice", "demo_stdio", "demo_http")
    catalog = asyncio.run(get_tools_api("alice")).tools
    assert {item["name"] for item in catalog if "mcp_transport" in item} == set(DEMO_NAMES)
    saved = asyncio.run(get_mcps_api("alice"))
    assert all(item["matches_saved_config"] for item in saved.managed_connections)
    assert saved.mcp_configs["mcp_servers"]["demo_stdio"]["args"] == []
    assert saved.mcp_configs["mcp_servers"]["demo_stdio"]["args_configured"] is True


def test_data_access_lists_demo_connections_without_enabling_them(runtime, monkeypatch):
    from src.agent.tools.workspace_paths import get_user_workspace_subdir

    saved = {"mcp_servers": {"demo_stdio": {"command": "python", "args": ["--token", "private-argument"]}}}
    directory = get_user_workspace_subdir("alice", "mcps", create=True)
    (directory / "mcp_config.json").write_text(json.dumps(saved), encoding="utf-8")

    def refuse_tools(**kwargs):
        pytest.fail("Reading saved MCP connections must not initialize tools")

    monkeypatch.setattr(ToolsManager, "get_instance", refuse_tools)
    monkeypatch.setenv("TASI_VM_USERS", "alice")
    config = asyncio.run(get_mcps_api("alice"))
    assert config.mcp_configs == redact_config(saved)
    assert "private-argument" not in config.model_dump_json()
    assert [item["name"] for item in config.managed_connections] == ["demo_stdio", "demo_http"]
    assert not any(item["matches_saved_config"] for item in config.managed_connections)
    stdio, http = config.managed_connections
    assert stdio["transport"] == "stdio" and stdio["args"][-1] == "stdio"
    assert http["transport"] == "streamable-http" and http["url"].endswith("/mcp")
    catalog = asyncio.run(get_tools_api("alice")).tools
    assert all("tool_name" not in item for item in config.managed_connections)
    assert not any(item.get("mcp_transport") for item in catalog)


def test_vm_mcp_approval_and_quota_are_bound_to_the_selected_tool(runtime, monkeypatch):
    monkeypatch.setenv("TASI_VM_USERS", "alice")
    save_connections("alice", "demo_http")
    app = client.RemoteApp(request(), {"agent_class": "LoopAgent", "tools": [DEMO_NAMES[1]]})
    key = "mcp:demo_http:add"
    with pytest.raises(PermissionError, match="Unassigned tool"):
        app._review(DEMO_NAMES[0], {"text": "hello"})
    arguments = {"a": 2, "b": 3}
    assert app._review(DEMO_NAMES[1], arguments) == key
    with runtime.store().connect() as db:
        assert totals(db, "alice", utc_day(), utc_day())["mcp_calls"] == 1
        db.execute("INSERT INTO usage_quotas VALUES(?,?)", ("alice", UsageQuota(daily_mcp_calls=1).model_dump_json()))
    with pytest.raises(RunCapacity):
        app._review(DEMO_NAMES[1], arguments)
    assert audit.tool_stats(runtime.store())[0]["name"] == key
    save_connections("alice")
    assert not set(DEMO_NAMES) & {item["name"] for item in asyncio.run(get_tools_api("alice")).tools}
    with pytest.raises(PermissionError, match="no longer configured"):
        app._review(DEMO_NAMES[1], arguments)


def test_mcp_search_uses_only_cached_equipped_and_current_authorized_tools(runtime, monkeypatch):
    from src.agent.runtime.discovery import ToolCatalog
    from src.agent.runtime.models import RuntimeSettings

    monkeypatch.setenv("TASI_VM_USERS", "alice")
    save_connections("alice", "demo_stdio", "demo_http")
    monkeypatch.setattr(mcp_catalog, "_request", lambda *a: pytest.fail("must use cached tool schemas"))
    app = client.RemoteApp(request(), {"agent_class": "LoopAgent", "tools": ["mcps.demo_http"]})
    catalog = ToolCatalog(app.mcp_tools.values(), {}, RuntimeSettings())
    assert [tool.name for tool in catalog.visible()] == ["tool_search"]
    assert catalog.deferred_services() == ["demo_http"]

    async def search(query):
        available = sorted(app._available_tool_names(app.config["tools"]))
        assert catalog.search.bind_approval({"receipt": "search", "available": available}) == "search"
        result = await catalog.search.execute(query)
        return [schema["name"] for schema in json.loads(result.content)["tools"]]

    assert asyncio.run(search("demo_stdio")) == []
    assert asyncio.run(search("demo_http")) == [DEMO_NAMES[1]]
    assert DEMO_NAMES[1] in [tool.name for tool in catalog.visible()]

    def publish_model_tools(**kwargs):
        exposed.append([item["function"]["name"] for item in kwargs["tools"] or []])
        return []

    exposed = []
    monkeypatch.setattr(client.usage, "metered_completion", lambda provider, **kw: publish_model_tools(**kw))
    monkeypatch.setattr(app, "_provider", lambda: None)
    message = {"stream": True, "arguments": {"messages": [{"role": "user", "content": "find"}],
               "tools": [{"type": "function", "function": {"name": name}}
                         for name in ("tool_search", *DEMO_NAMES)]}}
    app._model(message, emit=lambda _: None)
    assert exposed[-1] == ["tool_search", DEMO_NAMES[1]]

    runtime.store().save_settings(RuntimeSettings(deny=["mcp:demo_http:*"]))
    assert asyncio.run(search("demo_http")) == []
    app._model(message, emit=lambda _: None)
    assert exposed[-1] == ["tool_search"]
    denied = client.RemoteApp(request(), {"agent_class": "LoopAgent", "tools": ["mcps.demo_http"]})
    assert not denied._payload()["mcp_tools"]

    runtime.store().save_settings(RuntimeSettings())
    save_connections("alice", "demo_stdio")
    assert asyncio.run(search("demo_http")) == []
    app._model(message, emit=lambda _: None)
    assert exposed[-1] == ["tool_search"]


def test_multiple_tools_from_custom_servers_and_removed_metadata(runtime, monkeypatch):
    monkeypatch.setenv("TASI_VM_USERS", "alice")
    config = {"command": "python", "args": ["-m", "toolserver"], "env": {"TOKEN": "private_token"}}
    saved = {"mcp_servers": {"a.b": config, "a-b": config, "failed": config}}
    rows = [{"remote_name": name, "parameters": {"type": "object", "properties": {"query": {"type": "string"}}},
             "description": name} for name in ("search", "other")]
    monkeypatch.setattr(mcp_catalog, "_request", lambda user, servers: {"a.b": rows, "a-b": rows})
    asyncio.run(update_mcp_configs_api(UpdateMcpConfigsRequest(user_id="alice", mcp_configs=saved)))
    tools = [t for t in asyncio.run(get_tools_api("alice")).tools if "mcp_tool" in t]
    assert len({t["name"] for t in tools}) == 4
    assert {t["mcp_service"] for t in tools} == {"a.b", "a-b"}
    selected = {identifier("a.b", name) for name in ("search", "other")}
    app = client.RemoteApp(request(), {"agent_class": "LoopAgent", "tools": [{"name": "mcps.a.b"}]})
    assert set(app.config["tools"]) == selected
    assert "private_token" not in json.dumps(app._payload())
    tool = identifier("a.b", "search")
    assert app._review(tool, {}) == "mcp:a.b:search"
    with pytest.raises(PermissionError):
        app._review(identifier("a-b", "search"), {})
    rows[0]["description"] = "private_token"
    asyncio.run(update_mcp_configs_api(UpdateMcpConfigsRequest(user_id="alice", mcp_configs={}, refresh_only=True)))
    assert not mcp_catalog.saved_tools("alice")
    with pytest.raises(PermissionError):
        app._review(tool, {})


def test_legacy_workflow_references_are_only_aliases(runtime, monkeypatch):
    monkeypatch.setenv("TASI_VM_USERS", "alice")
    save_connections("alice", "demo_http")
    legacy = "mcp_http_add"
    config = {"agent_class": "WorkflowAgent", "workflow": {"nodes": [{"type": "tool", "tool": legacy}]}}
    assert DEMO_NAMES[1] in client.guest_config(config, "alice")["tools"]
    assert legacy not in {item["name"] for item in asyncio.run(get_tools_api("alice")).tools}
    from src.agent.runtime.policy import action
    settings = SimpleNamespace(deny=["mcp:demo_http:" + legacy], ask=[], allow=[], approval_mode="off")
    assert action(mcp_catalog.saved_tools("alice")[0], settings) == "deny"


def test_catalog_handles_pagination_and_rejects_repeated_cursor():
    class Session:
        async def list_tools(self, cursor=None):
            return SimpleNamespace(tools=[cursor or "first"], nextCursor="next" if not cursor else None)
    assert asyncio.run(list_all(Session())) == ["first", "next"]

    class Broken:
        async def list_tools(self, cursor=None):
            return SimpleNamespace(tools=[], nextCursor="same")
    with pytest.raises(ValueError):
        asyncio.run(list_all(Broken()))

def test_real_non_demo_server_can_add_multiple_commands(monkeypatch, tmp_path):
    server = tmp_path / "two.py"
    server.write_text("""from mcp.server.fastmcp import FastMCP
server = FastMCP("dynamic")
@server.tool()
def size(text: str) -> str:
    return str(len(text))
@server.tool()
def double(number: int) -> dict:
    return {"result": number * 2}
server.run()
""")
    config = {"command": sys.executable, "args": ["-I", str(server)]}
    monkeypatch.setattr(bridge, "channel", object())
    catalog = asyncio.run(discover({"new": config, "unreachable": {"command": str(tmp_path / "missing")}}))
    assert catalog["unreachable"] == {"error": "stdio"}
    assert {item["remote_name"] for item in catalog["new"]} == {"size", "double"}
    double = next(item for item in catalog["new"] if item["remote_name"] == "double")
    tool = DiscoveredTool("new", "stdio", double)
    tool.bind_approval({"connection": config, "receipt": "ok"})
    assert json.loads(asyncio.run(tool.execute(number=24)).content) == {"result": 48}


def test_refresh_failure_and_delete_do_not_relaunch_other_saved_commands(runtime, monkeypatch):
    monkeypatch.setenv("TASI_VM_USERS", "alice")
    calls = []
    def request_tools(user, servers):
        calls.append(set(servers))
        return {name: [{"remote_name": "run", "description": "", "parameters": {}}] for name in servers}
    monkeypatch.setattr(mcp_catalog, "_request", request_tools)
    save_connections("alice", "demo_http")
    save_connections("alice", "demo_stdio", "demo_http")
    save_connections("alice", "demo_http")
    assert calls == [{"demo_http"}, {"demo_stdio"}]
    assert [t.remote_name for t in mcp_catalog.saved_tools("alice")] == ["run"]
    def offline(*args):
        raise ConnectionError("offline")
    monkeypatch.setattr(mcp_catalog, "_request", offline)
    result = asyncio.run(update_mcp_configs_api(UpdateMcpConfigsRequest(user_id="alice", mcp_configs={}, refresh_only=True)))
    assert result.result_message == "MCP discovery unavailable"
    assert not mcp_catalog.saved_tools("alice")
    assert asyncio.run(get_tools_api("alice")).mcp_issues == {"demo_http": "sandbox"}
    assert "demo_http" in asyncio.run(get_mcps_api("alice")).mcp_configs["mcp_servers"]


def test_overlapping_refreshes_merge_results_without_restoring_stale_definitions(runtime, monkeypatch):
    monkeypatch.setenv("TASI_VM_USERS", "alice")
    save_connections("alice", "demo_stdio", "demo_http")
    opened = False

    def request_tools(user, servers):
        nonlocal opened
        if set(servers) == {"demo_http"} and not opened:
            opened = True
            mcp_catalog.refresh(user, only={"demo_stdio", "demo_http"})
            tag = "older"
        else:
            tag = "newer"
        return {name: [{"remote_name": tag, "description": "", "parameters": {}}] for name in servers}

    monkeypatch.setattr(mcp_catalog, "_request", request_tools)
    mcp_catalog.refresh("alice", only={"demo_http"})
    assert {(tool.mcp_server_name, tool.remote_name) for tool in mcp_catalog.saved_tools("alice")} == {
        ("demo_http", "newer"), ("demo_stdio", "newer"),
    }


def test_private_service_has_a_reason_without_sending_headers(runtime, monkeypatch):
    monkeypatch.setenv("TASI_VM_USERS", "alice,bob")
    monkeypatch.setattr(mcp_catalog, "docker_execution", lambda: True)
    monkeypatch.setattr(mcp_catalog.settings, "execution", lambda: SimpleNamespace(runtime="docker", docker={"network": True}))
    monkeypatch.setattr(mcp_catalog, "_request", lambda *_: pytest.fail("must not dispatch blocked endpoints"))
    servers = {"private": {"type": "streamable-http", "url": "https://10.1.2.3:18443/mcp",
                           "headers": {"Authorization": "Bearer private_token"}}}
    result = asyncio.run(update_mcp_configs_api(UpdateMcpConfigsRequest(user_id="alice", mcp_configs={"mcp_servers": servers})))
    assert result.result_code == 0
    assert asyncio.run(get_tools_api("alice")).mcp_issues == {"private": "private_address"}
    assert not asyncio.run(get_tools_api("bob")).mcp_issues
    assert asyncio.run(get_tools_api("charlie")).mcp_disabled
    # Existing installations may not have saved any error data.
    original = mcp_catalog._read
    monkeypatch.setattr(mcp_catalog, "_read", lambda user, name: {} if name == "tools.json" else original(user, name))
    assert asyncio.run(get_tools_api("alice")).mcp_issues == {"private": "private_address"}


def test_private_mcp_obeys_current_policy_during_discovery_and_approval(runtime, monkeypatch):
    monkeypatch.setenv("TASI_VM_USERS", "alice")
    monkeypatch.setattr(mcp_catalog, "docker_execution", lambda: True)
    policy = dict(network=True, private_network=False,
                  private_networks=["10.1.2.0/24", "192.168.1.1", "192.168.12.48:62000-62010"])
    monkeypatch.setattr(mcp_catalog.settings, "execution", lambda: SimpleNamespace(runtime="docker", docker=policy))
    calls = []

    def query(user, servers):
        calls.append(set(servers))
        return {key: [{"remote_name":"run", "description":"Run", "parameters":{}}] for key in servers}

    monkeypatch.setattr(mcp_catalog, "_request", query)
    servers = {name: {"type":"streamable-http", "url":f"https://{ip}:18443/mcp"} for name, ip in (
        ("single", "192.168.1.1"), ("inside", "10.1.2.3"), ("outside", "10.1.3.3"))}
    servers.update(
        host={"type": "streamable-http", "url": "http://192.168.12.48:62003/mcp"},
        wrong_port={"type": "streamable-http", "url": "http://192.168.12.48:62011/mcp"},
    )
    asyncio.run(update_mcp_configs_api(UpdateMcpConfigsRequest(user_id="alice", mcp_configs={"mcp_servers":servers})))
    assert not calls
    policy["private_network"] = True
    assert asyncio.run(get_tools_api("alice")).mcp_issues["inside"] == "not_checked"
    mcp_catalog.refresh("alice")
    assert calls == [{"single", "inside", "host"}]
    assert asyncio.run(get_tools_api("alice")).mcp_issues == {
        "outside": "private_address", "wrong_port": "private_address",
    }
    tool = next(tool for tool in mcp_catalog.saved_tools("alice") if tool.mcp_server_name == "inside")
    assert mcp_catalog.approved_connection("alice", tool)["url"].endswith(":18443/mcp")
    policy["private_network"] = False
    assert not mcp_catalog.saved_tools("alice")
    with pytest.raises(PermissionError):
        mcp_catalog.approved_connection("alice", tool)


def test_discovery_only_caches_known_codes_and_clears_them_on_success(runtime, monkeypatch):
    monkeypatch.setenv("TASI_VM_USERS", "alice")
    config = {"type": "streamable-http", "url": "https://service.example:18443/mcp",
              "headers": {"Authorization": "Bearer private_token"}}
    results = {"empty": [], "auth": {"error": "unauthorized"}, "bad": {"error": "Bearer private_token"},
               "invalid": {"error": ["secret"]}}
    monkeypatch.setattr(mcp_catalog, "_request", lambda *args: results)
    saved = {"mcp_servers": dict.fromkeys(results, config)}
    asyncio.run(update_mcp_configs_api(UpdateMcpConfigsRequest(user_id="alice", mcp_configs=saved)))
    assert asyncio.run(get_tools_api("alice")).mcp_issues == {
        "empty": "empty", "auth": "unauthorized", "bad": "failed", "invalid": "failed"}
    assert "private_token" not in json.dumps(mcp_catalog._read("alice", "tools.json"))
    results["auth"] = [{"remote_name": "show", "description": "Show", "parameters": {}}]
    asyncio.run(update_mcp_configs_api(UpdateMcpConfigsRequest(user_id="alice", mcp_configs={}, refresh_only=True)))
    catalog = asyncio.run(get_tools_api("alice"))
    assert "auth" not in catalog.mcp_issues
    assert any(item.get("mcp_service") == "auth" for item in catalog.tools)


@pytest.mark.parametrize("status,issue", [(401, "unauthorized"), (403, "forbidden"), (404, "not_found")])
def test_public_mcp_uses_fixed_proxy_and_classifies_errors_without_echo(monkeypatch, status, issue):
    import httpx
    monkeypatch.setattr(bridge, "channel", object())
    monkeypatch.delenv("TASI_MCP_NETWORK", raising=False)
    servers = {"example": {"type": "streamable-http", "url": "https://service.example:18443/mcp",
                           "headers": {"Authorization": "Bearer private_token"}}}
    assert asyncio.run(discover(servers)) == {"example": {"error": "network_disabled"}}
    monkeypatch.setenv("TASI_MCP_NETWORK", "1")
    monkeypatch.setenv("HTTPS_PROXY", "http://should-not-be-used.invalid")
    calls = []

    def reject(request):
        calls.append(request)
        return httpx.Response(status, text="Bearer private_token")

    class Stub(httpx.AsyncClient):
        def __init__(self, **kwargs):
            assert kwargs.pop("proxy") == "http://127.0.0.1:18080"
            assert not kwargs["trust_env"] and not kwargs["follow_redirects"]
            super().__init__(transport=httpx.MockTransport(reject), **kwargs)

    monkeypatch.setattr(httpx, "AsyncClient", Stub)
    assert asyncio.run(discover(servers)) == {"example": {"error": issue}}
    assert calls[0].url.port == 18443
    assert calls[0].headers["Authorization"] == "Bearer private_token"


@pytest.mark.parametrize("host", ["service.example", "10.2.3.4"])
def test_mcp_discovery_and_invocation_keep_custom_port(monkeypatch, host):
    import httpx
    from mcp.server.fastmcp import FastMCP

    monkeypatch.setattr(bridge, "channel", object())
    monkeypatch.setenv("TASI_MCP_NETWORK", "1")
    config = {"type": "streamable-http", "url": f"https://{host}:18443/mcp",
              "headers": {"Authorization": "Bearer test"}}
    if host == "10.2.3.4":
        monkeypatch.delenv("TASI_MCP_PRIVATE", raising=False)
        assert asyncio.run(discover({"custom": config})) == {"custom": {"error": "private_address"}}
        monkeypatch.setenv("TASI_MCP_PRIVATE", "1")
    server = FastMCP("custom", host=host, stateless_http=True, json_response=True)

    @server.tool()
    def double(number: int) -> dict[str, int]:
        return {"result": number * 2}

    app = server.streamable_http_app()
    clients = []

    class InProcessClient(httpx.AsyncClient):
        def __init__(self, **kwargs):
            clients.append(kwargs.pop("proxy"))
            super().__init__(transport=httpx.ASGITransport(app=app), **kwargs)

        async def send(self, request, **kwargs):
            assert str(request.url) == config["url"]
            assert request.headers["Authorization"] == "Bearer test"
            return await super().send(request, **kwargs)

    monkeypatch.setattr(httpx, "AsyncClient", InProcessClient)

    async def check():
        async with app.router.lifespan_context(app):
            definitions = (await discover({"custom": config}))["custom"]
            assert isinstance(definitions, list), definitions
            tool = DiscoveredTool("custom", config["type"], definitions[0])
            tool.bind_approval({"connection": config, "receipt": "approved"})
            result = await tool.execute(number=21)
            assert result.success and json.loads(result.content) == {"result": 42}

    asyncio.run(check())
    assert clients == ["http://127.0.0.1:18080"] * 2
