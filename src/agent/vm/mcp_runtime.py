"""MCP protocol adapters. Only the isolated worker can start a sandbox connection."""
import asyncio
from contextlib import AsyncExitStack, asynccontextmanager
from functools import partial
import hashlib
import ipaddress
import json
import os
from pathlib import Path
import re
import socket
import ssl
import sys
import threading
from urllib.parse import parse_qsl, urlsplit

from src.agent.tools.base_tool import BaseTool, ToolResult
from . import bridge
from .mcp_demo import demo_connections, matches_example


def identifier(service, remote):
    # Function names must also work with providers restricted to [A-Za-z0-9_-]{1,64}.
    simple = f"mcp__{service}__{remote}"
    if len(simple) <= 64 and all(re.fullmatch(r"[A-Za-z0-9-]+(?:_[A-Za-z0-9-]+)*", part)
                                 for part in (service, remote)):
        return simple
    readable = re.sub(r"[^A-Za-z0-9_-]+", "_", f"{service}_{remote}")[:43]
    digest = hashlib.sha256(json.dumps([service, remote]).encode()).hexdigest()[:16]
    return f"mcp_{readable}_{digest}"


def transport(config):
    return config.get("type") or ("streamable-http" if "url" in config else "stdio")


# Only these codes can cross from an untrusted discovery worker into the UI.
DISCOVERY_ISSUES = frozenset({
    "invalid_config", "private_address", "network_disabled", "proxy", "timeout",
    "unauthorized", "forbidden", "not_found", "http_error", "tls", "dns",
    "connect", "stdio", "protocol", "too_large", "invalid_tools", "failed",
})
_PRIVATE = tuple(map(ipaddress.IPv4Network, ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16")))


def endpoint_issue(config, private_networks=(), private_endpoints=()):
    """Classify literal destinations without performing DNS on the API host."""
    if transport(config) == "stdio" or matches_example(demo_connections()[1], config):
        return None
    try:
        url = urlsplit(config["url"])
        host = (url.hostname or "").lower().rstrip(".")
        if not host or url.port == 0 or url.netloc.endswith(":"):
            return "invalid_config"
    except (ValueError, TypeError, KeyError):
        return "invalid_config"
    if host == "localhost" or host.endswith(".localhost"):
        return "private_address"
    try:
        ip = ipaddress.ip_address(host)
    except ValueError:
        return None  # The gateway checks every DNS result before connecting.
    port = url.port or (443 if url.scheme == "https" else 80)
    if ip.version == 4 and (any(ip in subnet for subnet in private_networks)
                           or any(ip == address and start <= port <= end for address, start, end in private_endpoints)):
        return None
    if not ip.is_global or ip.is_multicast or ip.is_reserved:
        return "private_address"
    if ip.version != 4:
        return "proxy"
    return None


def discovery_issue(exc, config):
    """MCP SDK errors can be nested in task groups. Never forward their text."""
    import httpx

    if not isinstance(config, dict):
        return "invalid_config"
    pending = [exc]
    seen = set()
    issue = "stdio" if transport(config) == "stdio" else "protocol"
    while pending:
        error = pending.pop()
        if id(error) in seen:
            continue
        seen.add(id(error))
        if isinstance(error, BaseExceptionGroup):
            pending.extend(error.exceptions)
        if error.__cause__ is not None:
            pending.append(error.__cause__)
        elif error.__context__ is not None and not error.__suppress_context__:
            pending.append(error.__context__)
        if isinstance(error, httpx.HTTPStatusError):
            return {401: "unauthorized", 403: "forbidden", 404: "not_found",
                    408: "timeout", 504: "timeout"}.get(error.response.status_code, "http_error")
        if isinstance(error, (TimeoutError, httpx.TimeoutException)):
            return "timeout"
        # HTTPX may wrap a failed CONNECT handshake without preserving SSLError.
        if isinstance(error, ssl.SSLError) or (
                isinstance(error, httpx.ConnectError) and "CERTIFICATE_VERIFY_FAILED" in str(error)):
            return "tls"
        if isinstance(error, socket.gaierror):
            return "dns"
        if isinstance(error, httpx.ProxyError):
            return "proxy"
        if isinstance(error, (httpx.InvalidURL, httpx.UnsupportedProtocol, UnicodeEncodeError)):
            return "invalid_config"
        if isinstance(error, (httpx.NetworkError, ConnectionError)):
            issue = "connect"
    return issue


def tls_verification(config):
    """Build a per-service HTTPX verification policy. Never accept a filesystem path."""
    mode = config.get("ssl_verify", "default")
    if mode == "default" and not config.get("ca_cert"):
        return True
    if (transport(config) not in ("streamable-http", "sse")
            or not isinstance(config.get("url"), str) or urlsplit(config["url"]).scheme != "https"):
        raise ValueError("MCP TLS options require HTTPS")
    if mode == "insecure" and not config.get("ca_cert"):
        return False
    pem = config.get("ca_cert")
    if mode != "custom" or not isinstance(pem, str) or not 0 < len(pem) <= 65536:
        raise ValueError("Invalid MCP certificate settings")
    # Reject private keys, mixed PEM objects, comments and arbitrary trailing data.
    certificate = re.compile(r"-----BEGIN CERTIFICATE-----\s++[A-Za-z0-9+/=\s]+-----END CERTIFICATE-----")
    if not pem.isascii() or not pem.strip() or certificate.sub("", pem).strip():
        raise ValueError("Expected PEM certificates only")
    try:
        from cryptography import x509
        from cryptography.hazmat.primitives.serialization import Encoding
        certs = x509.load_pem_x509_certificates(pem.encode("ascii"))
        if not certs or len(certs) > 16:
            raise ValueError
        context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
        context.load_verify_locations(cadata="".join(c.public_bytes(Encoding.PEM).decode("ascii") for c in certs))
        return context
    except (ValueError, ssl.SSLError):
        raise ValueError("Invalid MCP certificate") from None


def _http_client(**kwargs):
    import httpx
    # The gateway is fixed. Any custom trust store is scoped to this client.
    if os.getenv("TASI_MCP_NETWORK") != "1":
        raise PermissionError("MCP network disabled")

    async def check_endpoint(response):
        # The SDK treats even an initial 404 as an expired MCP session.
        if response.status_code == 404 and "mcp-session-id" not in response.request.headers:
            response.raise_for_status()

    return httpx.AsyncClient(proxy="http://127.0.0.1:18080", trust_env=False, follow_redirects=False,
                             event_hooks={"response": [check_endpoint]}, **kwargs)


def private_values(config):
    """Exclude credential echoes from untrusted service metadata and results."""
    values = set()
    for field in ("env", "headers"):
        for key, value in (config.get(field) or {}).items():
            if field == "headers" or re.search(r"(token|key|password|passwd|secret|auth|credential|cookie)", key, re.I):
                values.add(value)
            if value.lower().startswith(("bearer ", "basic ")):
                values.add(value.split(" ", 1)[1])
    for key, value in parse_qsl(urlsplit(config.get("url", "")).query):
        if re.search(r"(token|key|password|passwd|secret|auth|credential|cookie)", key, re.I):
            values.add(value)
    args = config.get("args") or []
    for i, arg in enumerate(args):
        if re.search(r"(?:token|key|password|passwd|secret|authorization|credential)", arg, re.I):
            if "=" in arg:
                values.add(arg.split("=", 1)[1])
            elif i + 1 < len(args):
                values.add(args[i + 1])
    return sorted((value for value in values if value), key=len, reverse=True)


@asynccontextmanager
async def connection(config):
    if bridge.channel is None:
        raise PermissionError("MCP sandbox connections require an isolated worker")
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client
    from mcp.client.streamable_http import streamable_http_client

    kind = transport(config)
    async with AsyncExitStack() as stack:
        enter = stack.enter_async_context
        if kind == "stdio":
            command, args = config["command"], config.get("args", [])
            if matches_example(demo_connections()[0], config):
                command = sys.executable
                args = [*args[:2], str(Path(__file__).with_name("mcp_demo_server.py").resolve()), *args[3:]]
            params = StdioServerParameters(command=command, args=args, env=config.get("env"))
            stderr = stack.enter_context(open(os.devnull, "w"))
            reader, writer = await enter(stdio_client(params, errlog=stderr))
        elif kind == "streamable-http":
            import httpx
            if matches_example(demo_connections()[1], config):
                # The offline HTTP example needs neither a listening port nor network egress.
                from .mcp_demo_server import demo_server
                app = demo_server(kind).streamable_http_app()
                await enter(app.router.lifespan_context(app))
                client = await enter(httpx.AsyncClient(transport=httpx.ASGITransport(app=app), trust_env=False))
            else:
                client = await enter(_http_client(headers=config.get("headers"), timeout=10,
                                                  verify=tls_verification(config)))
            reader, writer, _ = await enter(streamable_http_client(config["url"], http_client=client))
        elif kind == "sse":
            from mcp.client.sse import sse_client
            reader, writer = await enter(sse_client(config["url"], headers=config.get("headers"),
                                                    timeout=10, httpx_client_factory=partial(
                                                        _http_client, verify=tls_verification(config))))
        else:
            raise ValueError("Unsupported MCP transport")
        session = await enter(ClientSession(reader, writer))
        await session.initialize()
        yield session


async def list_all(session):
    seen = set()
    items = []
    page = await session.list_tools()
    while True:
        items.extend(page.tools)
        cursor = getattr(page, "nextCursor", None)
        if not cursor:
            return items
        if cursor in seen or len(seen) >= 128:
            raise ValueError("Invalid MCP pagination")
        seen.add(cursor)
        page = await session.list_tools(cursor=cursor)


def definitions(items):
    return [{"remote_name": item.name, "description": item.description or "", "parameters": item.inputSchema}
            for item in items]


async def discover(servers):
    limit = asyncio.Semaphore(4)

    async def fetch(config):
        if transport(config) != "stdio" and not matches_example(demo_connections()[1], config):
            # The API checks the configured list. The guest receives only a flag.
            # The gateway checks every resolved address against the actual list.
            private = _PRIVATE if os.getenv("TASI_MCP_PRIVATE") == "1" else ()
            if issue := endpoint_issue(config, private):
                return {"error": issue}
            if os.getenv("TASI_MCP_NETWORK") != "1":
                return {"error": "network_disabled"}
        try:
            async with limit, asyncio.timeout(10), connection(config) as session:
                result = definitions(await list_all(session))
                if len(json.dumps(result).encode()) <= 512 * 1024:
                    return result
                return {"error": "too_large"}
        except Exception as exc:
            return {"error": discovery_issue(exc, config)}

    results = await asyncio.gather(*(fetch(config) for config in servers.values()))
    return dict(zip(servers, results))


class DiscoveredTool(BaseTool):
    type = "mcp"

    def __init__(self, service, kind, definition, *, legacy_name=None, client=None):
        self.mcp_server_name = service
        self.transport = kind
        self.remote_name = definition["remote_name"]
        self._name = identifier(service, self.remote_name)
        self.display_name = f"{service} · {self.remote_name}"
        self._description = definition["description"]
        self._parameters = definition["parameters"]
        self.legacy_name = legacy_name
        self.client = client
        self._approved = threading.local()

    @property
    def name(self):
        return self._name

    @property
    def description(self):
        return self._description

    @property
    def parameters(self):
        return self._parameters

    def selected(self, names):
        return (self.name in names or f"mcps.{self.mcp_server_name}" in names
                or bool(self.legacy_name and self.legacy_name in names))

    def manifest(self):
        return {"service": self.mcp_server_name, "kind": self.transport, "legacy_name": self.legacy_name,
                "definition": {"remote_name": self.remote_name, "description": self.description,
                               "parameters": self.parameters}}

    def bind_approval(self, reply):
        # Review and execute run on the same thread. Never attach secrets to model arguments.
        self._approved.config = reply["connection"]
        return reply["receipt"]

    async def execute(self, **arguments):
        try:
            if self.client is not None:
                config = self.client._last_mcp_server
                result = await self.client.call_tool(self.remote_name, arguments)
            else:
                config = self._approved.config
                del self._approved.config
                async with asyncio.timeout(30), connection(config) as session:
                    result = await session.call_tool(self.remote_name, arguments=arguments)
            if result.isError:
                return ToolResult(success=False, error="MCP service rejected the call.")
            data = getattr(result, "structuredContent", None)
            text = (json.dumps(data, ensure_ascii=False) if data is not None else
                    "\n".join(part.text for part in result.content if hasattr(part, "text")))
            for value in private_values(config):
                text = text.replace(value, "****")
            return ToolResult(success=True, content=text[:24000], truncated=len(text) > 24000)
        except TimeoutError:
            return ToolResult(success=False, timed_out=True, error="MCP call timed out.")
        except Exception:
            return ToolResult(success=False, error="MCP service is unavailable.")
