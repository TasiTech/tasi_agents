"""Per-service MCP trust, using only ephemeral certificates and a local HTTPS fixture."""
import asyncio
from contextlib import asynccontextmanager
from datetime import datetime, timedelta, timezone
import ipaddress
import json
import ssl

import httpx
import pytest
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from fastapi import HTTPException

from src.agent.vm import bridge, mcp_catalog
from src.agent.vm.mcp_runtime import DiscoveredTool, connection, discover, tls_verification
from src.api.sys_api.agent_api import UpdateMcpConfigsRequest, get_mcps_api, update_mcp_configs_api
from test.test_agent_runtime import runtime


def make_certificate():
    key = ec.generate_private_key(ec.SECP256R1())
    subject = x509.Name([x509.NameAttribute(x509.NameOID.COMMON_NAME, "test MCP")])
    now = datetime.now(timezone.utc)
    cert = (x509.CertificateBuilder().subject_name(subject).issuer_name(subject).public_key(key.public_key())
            .serial_number(x509.random_serial_number()).not_valid_before(now - timedelta(minutes=1))
            .not_valid_after(now + timedelta(days=1)).add_extension(x509.SubjectAlternativeName(
                [x509.IPAddress(ipaddress.ip_address("10.2.3.4"))]), critical=False)
            .sign(key, hashes.SHA256()))
    return cert.public_bytes(serialization.Encoding.PEM).decode(), key


def test_mcp_certificate_only_roundtrips_as_configured_and_is_bound_to_service(runtime, monkeypatch):
    monkeypatch.setenv("TASI_VM_USERS", "alice")
    pem, _ = make_certificate()
    calls = []

    def fetch(user, servers):
        calls.append(servers)
        return {name: [{"remote_name":"read", "description":"Read", "parameters":{}}] for name in servers}

    def save(servers):
        return asyncio.run(update_mcp_configs_api(UpdateMcpConfigsRequest(
            user_id="alice", mcp_configs={"mcp_servers":servers})))

    monkeypatch.setattr(mcp_catalog, "_request", fetch)
    config = {"type":"streamable-http", "url":"https://example.org:18443/mcp",
              "ssl_verify":"custom", "ca_cert":pem, "headers":{"Authorization":"Bearer test_token"}}
    assert save({"cert":config}).result_code == 0
    assert calls[0]["cert"] == config
    tool, = mcp_catalog.saved_tools("alice")
    assert mcp_catalog.approved_connection("alice", tool) == config
    public = asyncio.run(get_mcps_api("alice")).mcp_configs["mcp_servers"]
    assert public["cert"]["ca_cert_configured"] and not public["cert"]["ca_cert"]
    assert "test_token" not in str(public) and "BEGIN CERTIFICATE" not in str(public)
    public["cert"]["url"] = "https://example.org/mcp"
    save(public)
    assert calls[-1]["cert"]["ca_cert"] == pem
    assert calls[-1]["cert"]["headers"] == config["headers"]
    for bad in (pem + "-----BEGIN PRIVATE KEY-----", "/etc/cert.pem", "not a certificate", "A"*65537):
        with pytest.raises(HTTPException) as exc:
            save({"cert": {**config, "ca_cert":bad}})
        assert exc.value.status_code == 422 and bad not in exc.value.detail
    public["cert"]["ssl_verify"] = "default"
    save(public)
    assert "ca_cert" not in calls[-1]["cert"]
    assert "ca_cert_configured" not in asyncio.run(get_mcps_api("alice")).mcp_configs["mcp_servers"]["cert"]


def test_edit_mcp_service_preserves_masked_values_and_updates_only_that_service(runtime, monkeypatch):
    monkeypatch.setenv("TASI_VM_USERS", "alice")
    pem, _ = make_certificate()
    discovery = []

    def discover(user, servers):
        discovery.append(servers)
        return {name: [{"remote_name": "read", "description": "Read", "parameters": {}}] for name in servers}

    monkeypatch.setattr(mcp_catalog, "_request", discover)

    def save(servers, **options):
        return asyncio.run(update_mcp_configs_api(UpdateMcpConfigsRequest(
            user_id="alice", mcp_configs={"mcp_servers": servers}, **options,
        )))

    headers = {"Authorization": "Bearer stored", "X-Tenant": "fixture"}
    remote = {"type": "streamable-http", "url": "https://example.org/mcp", "headers": headers,
              "ssl_verify": "custom", "ca_cert": pem, "sse_read_timeout": 45}
    local = {"type": "stdio", "command": "python", "args": ["-m", "local_mcp"], "env": {"TOKEN": "fixture"}}
    assert save({"remote": remote, "local": local}).result_code == 0

    url = "https://example.org/new-mcp"
    assert save({"remote": {"url": url, "headers": {}}}, service_name="remote").result_code == 0
    assert set(discovery[-1]) == {"remote"}
    assert discovery[-1]["remote"]["url"] == url
    assert discovery[-1]["remote"]["headers"] == headers
    assert discovery[-1]["remote"]["ca_cert"] == pem
    public = asyncio.run(get_mcps_api("alice")).mcp_configs["mcp_servers"]
    assert public["remote"]["sse_read_timeout"] == 45

    assert save({"remote": {"headers": {"X-Tenant": "new"}}}, service_name="remote").result_code == 0
    assert discovery[-1]["remote"]["headers"] == {"X-Tenant": "new"}
    assert save({"remote": {}}, service_name="remote", clear_fields=["headers"]).result_code == 0
    assert "headers" not in discovery[-1]["remote"]
    assert save({"remote": {"type": "stdio", "command": "python", "args": ["-m", "new_mcp"]}},
                service_name="remote").result_code == 0
    assert not ({"url", "ca_cert", "ssl_verify"} & discovery[-1]["remote"].keys())

    tools = {tool.mcp_server_name: tool for tool in mcp_catalog.saved_tools("alice")}
    assert mcp_catalog.approved_connection("alice", tools["local"]) == local
    public = asyncio.run(get_mcps_api("alice")).mcp_configs["mcp_servers"]
    assert public["local"]["env_configured"] and not public["local"]["env"]
    with pytest.raises(HTTPException) as exc:
        save({"missing": {}}, service_name="missing")
    assert exc.value.status_code == 404


@pytest.mark.parametrize("config", [
    {"type":"stdio", "ssl_verify":"insecure"}, {"url":"http://example.org/mcp", "ssl_verify":"insecure"},
    {"url":"https://example.org/mcp", "ssl_verify":False},
    {"url":"https://example.org/mcp", "ssl_verify":"custom"},
    {"url":"https://example.org/mcp", "ssl_verify":"custom", "ca_cert":"-----BEGIN CERTIFICATE-----\nAAAA\n-----END CERTIFICATE-----"},
])
def test_invalid_ssl_modes_are_rejected(config):
    with pytest.raises(ValueError):
        tls_verification(config)


def test_sse_uses_scoped_trust_and_the_fixed_gateway(monkeypatch):
    from mcp.client import sse
    pem, _ = make_certificate()
    monkeypatch.setattr(bridge, "channel", object())
    monkeypatch.setenv("TASI_MCP_NETWORK", "1")
    config = {"url": "https://example.org/mcp", "type": "sse", "ssl_verify": "custom", "ca_cert": pem}
    seen = {}

    class Client(httpx.AsyncClient):
        def __init__(self, **kwargs):
            seen.update(kwargs)
            super().__init__(**kwargs)

    @asynccontextmanager
    async def capture(url, *, httpx_client_factory, **kwargs):
        async with httpx_client_factory(**kwargs):
            raise RuntimeError("stop before network")
        yield

    async def check():
        with pytest.raises(RuntimeError, match="stop before network"):
            async with connection(config):
                pytest.fail("unexpected connection")

    monkeypatch.setattr(sse, "sse_client", capture)
    monkeypatch.setattr(httpx, "AsyncClient", Client)
    asyncio.run(check())
    assert seen["proxy"] == "http://127.0.0.1:18080" and not seen["trust_env"]
    assert seen["verify"].check_hostname and seen["verify"].verify_mode == ssl.CERT_REQUIRED


def test_https_discovery_and_call_through_local_proxy(tmp_path, monkeypatch):
    pem, key = make_certificate()
    certfile = tmp_path / "test.pem"
    certfile.write_bytes(pem.encode() + key.private_bytes(serialization.Encoding.PEM,
        serialization.PrivateFormat.PKCS8, serialization.NoEncryption()))
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    ctx.load_cert_chain(certfile)
    monkeypatch.setattr(bridge, "channel", object())
    monkeypatch.setenv("TASI_MCP_NETWORK", "1")
    monkeypatch.setenv("TASI_MCP_PRIVATE", "1")
    calls = []

    async def serve(reader, writer):
        try:
            tunnel = await reader.readuntil(b"\r\n\r\n")
            assert tunnel.startswith(b"CONNECT 10.2.3.")
            writer.write(b"HTTP/1.1 200 Connection established\r\n\r\n")
            await writer.start_tls(ctx)
            headers = await reader.readuntil(b"\r\n\r\n")
            size = next(int(line.split(b":")[1]) for line in headers.lower().splitlines()
                        if line.startswith(b"content-length:"))
            request = json.loads(await reader.readexactly(size))
            method = request["method"]
            calls.append(method)
            if method == "notifications/initialized":
                writer.write(b"HTTP/1.1 202 Accepted\r\nContent-Length: 0\r\nConnection: close\r\n\r\n")
            else:
                result = {
                    "initialize": {"protocolVersion":"2025-03-26", "capabilities":{"tools":{}},
                                   "serverInfo":{"name":"test", "version":"1"}},
                    "tools/list": {"tools":[{"name":"echo","inputSchema":{"type":"object","properties":{}}}]},
                    "tools/call": {"content":[{"type":"text","text":"ok"}]},
                }[method]
                body = json.dumps({"jsonrpc":"2.0", "id":request["id"], "result":result}).encode()
                writer.write(b"HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nConnection: close\r\nContent-Length: "
                             + str(len(body)).encode() + b"\r\n\r\n" + body)
            await writer.drain()
        except (OSError, asyncio.IncompleteReadError):
            pass  # Expected when the client rejects a certificate.
        finally:
            writer.close()

    async def check():
        async with await asyncio.start_server(serve, "127.0.0.1", 0) as server:
            port = server.sockets[0].getsockname()[1]

            class LocalProxyClient(httpx.AsyncClient):
                def __init__(self, **kwargs):
                    assert kwargs.pop("proxy") == "http://127.0.0.1:18080"
                    super().__init__(proxy=f"http://127.0.0.1:{port}", **kwargs)

            monkeypatch.setattr(httpx, "AsyncClient", LocalProxyClient)
            base = {"type":"streamable-http", "url":"https://10.2.3.4:18443/mcp"}
            custom = {**base, "ssl_verify":"custom", "ca_cert":pem}
            results = await discover({"default":base, "trusted":custom, "debug":{**base, "ssl_verify":"insecure"},
                                      "wrong_ip":{**custom,"url":"https://10.2.3.5:18443/mcp"}})
            assert results["default"] == results["wrong_ip"] == {"error":"tls"}, results
            assert results["trusted"] == results["debug"]
            assert calls.count("tools/list") == 2
            tool = DiscoveredTool("trusted", base["type"], results["trusted"][0])
            tool.bind_approval({"connection":custom, "receipt":"ok"})
            result = await tool.execute()
            assert result.success and result.content == "ok"
            assert calls.count("tools/call") == 1
            assert await discover({"again":base}) == {"again":{"error":"tls"}}

    asyncio.run(check())
