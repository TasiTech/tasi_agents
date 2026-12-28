import asyncio
import json
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock

import httpx
import pytest
from websockets.asyncio import client as ws_client
from websockets.exceptions import WebSocketException

from src.api import execution_nodes as routing
from test.test_api_security import MemoryDatabase


def test_execution_node_assignment_handles_fixed_accounts_stale_targets_and_admin_queries(monkeypatch):
    assert routing.configured_nodes() == {}
    nodes = {"first": "https://first.example.test", "second": "http://second.example.test"}
    for value in ([], {"bad name": nodes["first"]}, {"first": "https://first.example.test/path"}):
        monkeypatch.setenv("TASI_EXECUTION_NODES", json.dumps(value))
        with pytest.raises(RuntimeError):
            routing.configured_nodes()
    monkeypatch.setenv("TASI_EXECUTION_NODES", json.dumps({**nodes, "first": nodes["first"] + "/"}))
    assert routing.configured_nodes() == nodes
    monkeypatch.setenv("TASI_EXECUTION_FIXED_ACCOUNTS", json.dumps({"alice": "second", "missing": "retired"}))
    db = MemoryDatabase()
    admin = {"role": "admin", "user_id": "admin"}
    assert routing.account_node(db, nodes, "alice") == "second"
    assert routing.account_node(db, nodes, "alice") == "second"
    with pytest.raises(KeyError, match="configured account"):
        routing.account_node(db, nodes, "missing")
    with pytest.raises(KeyError, match="assigned execution"):
        routing.account_node(db, {"first": nodes["first"]}, "alice")
    assert routing.worker_access(db, "first", "/sandbox/status", admin)
    assert not routing.worker_access(db, "first", "/chat/runs", {"role": "user", "user_id": "alice"})
    assert routing.request_node(db, nodes, {"path": "/chat/usage", "query_string": b"user_id=alice"}, admin) == "second"
    assert routing.request_node(db, nodes, {"path": "/sandbox/status", "query_string": b"node=first"}, admin) == "first"
    with pytest.raises(KeyError, match="Unknown execution node"):
        routing.request_node(db, nodes, {"path": "/sandbox/status", "query_string": b"node=retired"}, admin)
    assert routing.request_node(db, nodes, {"path": "/chat/runs"}, admin) in nodes


def test_proxy_routes_only_account_requests_and_reports_missing_worker(monkeypatch):
    actor = {"role": "user", "user_id": "alice"}
    db = MemoryDatabase()
    receive = AsyncMock()
    send = AsyncMock()
    for path in ("/user/profile", "/chat/task_nodes", "/teams"):
        assert not asyncio.run(routing.maybe_proxy(db, {"path": path}, receive, send, actor))
    monkeypatch.setattr(routing, "configured_nodes", lambda: {"first": "http://worker.example.test"})
    scope = {"path": "/chat/runs", "type": "http"}
    forward = AsyncMock()
    monkeypatch.setattr(routing, "proxy_http", forward)
    assert asyncio.run(routing.maybe_proxy(db, scope, receive, send, actor))
    forward.assert_awaited_once_with("http://worker.example.test", scope, receive, send)
    db.set(routing.assignment_key("alice"), "removed")
    assert asyncio.run(routing.maybe_proxy(db, scope, receive, send, actor))
    assert send.await_args_list[-2].args[0]["status"] == 503
    forward.assert_awaited_once()
    assert asyncio.run(routing.maybe_proxy(db, {**scope, "type": "websocket"}, receive, send, actor))
    assert send.await_args.args[0] == {"type": "websocket.close", "code": 1013}


def test_http_proxy_returns_503_when_worker_transport_fails(monkeypatch):
    real_client = httpx.AsyncClient

    def error(request):
        raise httpx.ConnectError("fixture transport failure", request=request)

    monkeypatch.setattr(httpx, "AsyncClient", lambda **kw: real_client(**kw, transport=httpx.MockTransport(error)))
    scope = {"type": "http", "path": "/chat/runs", "query_string": b"", "method": "GET", "headers": []}
    send = AsyncMock()
    asyncio.run(routing.proxy_http("http://worker.example.test", scope, AsyncMock(), send))
    assert send.await_args_list[0].args[0]["status"] == 503
    assert b"fixture" not in send.await_args_list[1].args[0]["body"]


def test_http_proxy_streams_request_and_response_without_hop_headers(monkeypatch):
    real_client = httpx.AsyncClient

    class WorkerBody(httpx.AsyncByteStream):
        async def __aiter__(self):
            yield b'{"status":'
            yield b'"started"}'

    class WorkerTransport(httpx.AsyncBaseTransport):
        async def handle_async_request(self, request):
            assert str(request.url) == "http://worker.example.test/chat/runs?filter=active"
            assert request.headers["content-type"] == "application/json"
            assert "x-unrelated-header" not in request.headers
            assert await request.aread() == b'{"text":"hello"}'
            return httpx.Response(201, headers={"Connection": "close", "Content-Type": "application/json"},
                                  stream=WorkerBody())

    monkeypatch.setattr(httpx, "AsyncClient", lambda **kw: real_client(**kw, transport=WorkerTransport()))
    scope = {
        "type": "http", "asgi": {"spec_version": "2.4"}, "path": "/chat/runs",
        "query_string": b"filter=active", "method": "POST",
        "headers": [(b"content-type", b"application/json"), (b"x-unrelated-header", b"ignore")],
    }
    receive = AsyncMock(return_value={"type": "http.request", "body": b'{"text":"hello"}'})
    send = AsyncMock()
    asyncio.run(routing.proxy_http("http://worker.example.test", scope, receive, send))
    frames = [call.args[0] for call in send.await_args_list]
    assert frames[0]["status"] == 201 and b"connection" not in dict(frames[0]["headers"])
    assert b"".join(frame["body"] for frame in frames[1:]) == b'{"status":"started"}'


@pytest.mark.parametrize("close_code, raises, expected", [(None, False, 1000), (1006, True, 1011), (1001, False, 1001)])
def test_websocket_proxy_forwards_text_and_binary_frames_and_normalizes_closes(monkeypatch, close_code, raises, expected):
    async def exercise():
        finished = asyncio.Event()
        incoming = iter([
            {"type": "websocket.connect"},
            {"type": "websocket.receive", "text": "question"},
            {"type": "websocket.receive", "bytes": b"input"},
            {"type": "websocket.disconnect"},
        ])
        outgoing = []

        async def receive():
            frame = next(incoming)
            if frame["type"] == "websocket.disconnect":
                await finished.wait()
            return frame

        async def send(frame):
            outgoing.append(frame)
            if frame["type"] == "websocket.close":
                finished.set()

        class Upstream:
            subprotocol = "conversation"
            send = AsyncMock()

            async def __aiter__(self):
                yield "answer"
                yield b"audio"
                if raises:
                    raise WebSocketException("worker stopped")

        channel = Upstream()
        channel.close_code = close_code
        connection = Mock(return_value=SimpleNamespace())
        connection.return_value = AsyncMock()
        connection.return_value.__aenter__.return_value = channel
        monkeypatch.setattr(ws_client, "connect", connection)
        scope = {"path": "/chat/gpt_realtime", "query_string": b"model=voice", "type": "websocket",
                 "headers": [(b"origin", b"https://client.example.test"), (b"cookie", b"session=fixture"),
                             (b"x-extra", b"ignored")], "subprotocols": ["conversation"]}
        await routing.proxy_websocket("https://worker.example.test", scope, receive, send)
        assert [call.args[0] for call in channel.send.await_args_list] == ["question", b"input"]
        assert outgoing == [
            {"type": "websocket.accept", "subprotocol": "conversation"},
            {"type": "websocket.send", "text": "answer"},
            {"type": "websocket.send", "bytes": b"audio"},
            {"type": "websocket.close", "code": expected},
        ]
        assert connection.call_args.args[0] == "wss://worker.example.test/chat/gpt_realtime?model=voice"
        assert connection.call_args.kwargs["additional_headers"] == [("cookie", "session=fixture")]

    asyncio.run(exercise())


def test_websocket_proxy_does_not_connect_for_disconnect_and_returns_retry_on_failure(monkeypatch):
    connection = Mock(side_effect=OSError("fixture connection unavailable"))
    monkeypatch.setattr(ws_client, "connect", connection)
    scope = {"path": "/chat/gpt_realtime", "headers": []}
    send = AsyncMock()
    asyncio.run(routing.proxy_websocket("http://worker.example.test", scope,
                                        AsyncMock(return_value={"type": "websocket.disconnect"}), send))
    connection.assert_not_called()
    send.assert_not_called()
    asyncio.run(routing.proxy_websocket("http://worker.example.test", scope,
                                        AsyncMock(return_value={"type": "websocket.connect"}), send))
    send.assert_awaited_once_with({"type": "websocket.close", "code": 1013})
