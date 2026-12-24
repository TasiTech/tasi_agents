"""Route each account to one execution node without sharing SQLite files across hosts."""
import asyncio
import hashlib
import json
import os
import re
from urllib.parse import parse_qs, urlsplit

from starlette.responses import JSONResponse, StreamingResponse


PREFIXES = ("/chat/", "/v1/realtime", "/agent/", "/history/", "/kb/", "/doc/", "/file/", "/tasks/", "/sandbox/", "/teams/", "/settings/", "/llm/")
ADMIN_NODE_PATHS = ("/chat/task_monitor", "/chat/runtime_settings", "/chat/usage/rankings", "/sandbox/")
HEADERS = {b"accept", b"accept-encoding", b"authorization", b"content-type", b"cookie", b"host",
           b"origin", b"range", b"sec-fetch-site", b"x-csrf-token"}
HOP_HEADERS = {b"connection", b"keep-alive", b"proxy-authenticate", b"proxy-authorization", b"te",
               b"trailer", b"transfer-encoding", b"upgrade"}


def configured_nodes():
    raw = os.getenv("TASI_EXECUTION_NODES", "")
    if not raw:
        return {}
    nodes = json.loads(raw)
    if not isinstance(nodes, dict) or not 1 <= len(nodes) <= 32:
        raise RuntimeError("Configure 1 to 32 named execution nodes")
    for name, endpoint in nodes.items():
        url = urlsplit(endpoint)
        if (not re.fullmatch(r"[A-Za-z0-9_-]{1,32}", name) or url.scheme not in {"https", "http"}
                or not url.hostname or url.username or url.password or url.path not in {"", "/"} or url.query or url.fragment):
            raise RuntimeError("Execution nodes must be named HTTP(S) origins")
    return {name: endpoint.rstrip("/") for name, endpoint in nodes.items()}


def assignment_key(user):
    return "execution:node:" + hashlib.sha256(user.encode()).hexdigest()


def account_node(db, nodes, user):
    key = assignment_key(user)
    assigned = db.get(key)
    if assigned is None:
        fixed = json.loads(os.getenv("TASI_EXECUTION_FIXED_ACCOUNTS", "{}"))
        candidate = fixed.get(user) or max(nodes, key=lambda node: hashlib.sha256(f"{user}\x00{node}".encode()).digest())
        if candidate not in nodes:
            raise KeyError("The configured account node is unavailable")
        db.set(key, candidate, nx=True)
        assigned = db.get(key)
    if assigned not in nodes:
        raise KeyError("The assigned execution node is unavailable")
    return assigned


def worker_access(db, node, path, actor):
    if actor["role"] == "admin" and (path.startswith(ADMIN_NODE_PATHS) or path in {"/chat/usage", "/chat/usage/quota"}):
        return True
    return db.get(assignment_key(actor["user_id"])) == node


def request_node(db, nodes, scope, actor):
    path = scope["path"]
    params = parse_qs(scope.get("query_string", b"").decode())
    account = actor["user_id"]
    if actor["role"] == "admin":
        if path.startswith(ADMIN_NODE_PATHS) and params.get("node"):
            name = params["node"][0]
            if name not in nodes:
                raise KeyError("Unknown execution node")
            return name
        if path in {"/chat/usage", "/chat/usage/quota"} and params.get("user_id"):
            account = params["user_id"][0]
    return account_node(db, nodes, account)


def origin_url(base, scope):
    path = scope.get("raw_path", scope["path"].encode()).decode("ascii")
    query = scope.get("query_string", b"").decode("ascii")
    return base + path + ("?" + query if query else "")


async def proxy_http(base, scope, receive, send):
    import httpx
    from starlette.requests import Request

    request = Request(scope, receive)
    headers = [(key, value) for key, value in scope["headers"] if key in HEADERS]
    has_body = scope["method"] not in {"GET", "HEAD"} or request.headers.get("content-length", "0") != "0"
    async with httpx.AsyncClient(follow_redirects=False, trust_env=False, timeout=httpx.Timeout(15, read=None)) as client:
        outbound = client.build_request(scope["method"], origin_url(base, scope), headers=headers,
                                        content=request.stream() if has_body else None)
        try:
            response = await client.send(outbound, stream=True)
        except httpx.RequestError:
            return await JSONResponse({"detail": "Execution node is unavailable"}, status_code=503)(scope, receive, send)
        try:
            forwarded = StreamingResponse(response.aiter_raw(), status_code=response.status_code)
            forwarded.raw_headers = [(key.lower(), value) for key, value in response.headers.raw if key.lower() not in HOP_HEADERS]
            await forwarded(scope, receive, send)
        finally:
            await response.aclose()


async def proxy_websocket(base, scope, receive, send):
    from websockets.asyncio.client import connect
    from websockets.exceptions import WebSocketException

    if (await receive())["type"] != "websocket.connect":
        return
    headers = [(key.decode("ascii"), value.decode("latin-1")) for key, value in scope["headers"]
               if key in {b"authorization", b"cookie"}]
    origin = next((value.decode("latin-1") for key, value in scope["headers"] if key == b"origin"), None)
    endpoint = "ws" + origin_url(base, scope)[4:]
    try:
        async with connect(endpoint, additional_headers=headers, origin=origin, proxy=None, open_timeout=10,
                           subprotocols=scope.get("subprotocols") or None, max_size=16 * 1024 * 1024) as upstream:
            await send({"type": "websocket.accept", "subprotocol": upstream.subprotocol})

            async def upload():
                while True:
                    message = await receive()
                    if message["type"] == "websocket.disconnect":
                        return
                    await upstream.send(message["text"] if message.get("text") is not None else message["bytes"])

            async def download():
                try:
                    async for message in upstream:
                        field = "text" if isinstance(message, str) else "bytes"
                        await send({"type": "websocket.send", field: message})
                except WebSocketException:
                    pass
                code = upstream.close_code or 1000
                if code in {1005, 1006, 1015}:
                    code = 1011
                await send({"type": "websocket.close", "code": code})

            tasks = {asyncio.create_task(upload()), asyncio.create_task(download())}
            try:
                await asyncio.wait(tasks, return_when=asyncio.FIRST_COMPLETED)
            finally:
                for task in tasks:
                    task.cancel()
                await asyncio.gather(*tasks, return_exceptions=True)
    except (OSError, TimeoutError, WebSocketException):
        await send({"type": "websocket.close", "code": 1013})


async def maybe_proxy(db, scope, receive, send, actor):
    path = scope["path"]
    if (path != "/teams" and not path.startswith(PREFIXES)) or path == "/chat/task_nodes":
        return False
    nodes = configured_nodes()
    if not nodes:
        return False
    try:
        node = await asyncio.to_thread(request_node, db, nodes, scope, actor)
    except KeyError:
        if scope["type"] == "websocket":
            await send({"type": "websocket.close", "code": 1013})
        else:
            await JSONResponse({"detail": "Execution node is unavailable"}, status_code=503)(scope, receive, send)
        return True
    proxy = proxy_websocket if scope["type"] == "websocket" else proxy_http
    await proxy(nodes[node], scope, receive, send)
    return True
