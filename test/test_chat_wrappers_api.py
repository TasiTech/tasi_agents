import asyncio
import importlib
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock

import pytest
from fastapi import HTTPException
from starlette.websockets import WebSocketDisconnect

from src.agent import vm
from src.common.messages import AppRequestMessage
from test.test_api_security import login, server


chat = importlib.import_module("src.api.chat_api.interact_api.interact_chat_api")
realtime = importlib.import_module("src.api.chat_api.gpt_realtime_api.gpt_realtime_chat_api")
bi = importlib.import_module("src.api.chat_api.bi_streaming_api.bi_streaming_chat_api")


def test_local_chat_streams_and_closes_an_authenticated_application(server, monkeypatch):
    client, _, _, _ = server
    headers = login(client)
    monkeypatch.setattr(vm, "required", lambda *_: False)
    app = Mock(run=Mock(return_value=iter(("hello", " world"))))
    factory = Mock(return_value=app)
    monkeypatch.setattr(chat, "InteractiveApp", factory)
    response = client.post("/chat/interact_chat", headers=headers, json={
        "session_id": "chat", "agent_name": "simple", "message": {"text": "hi"},
    })
    assert response.status_code == 200 and response.text == "hello world"
    assert factory.call_args.kwargs["req"].user_id == "alice" and app.personalize is True
    app.close.assert_called_once()


@pytest.mark.parametrize(("error", "status"), [
    (PermissionError("Tool execution is disabled"), 403),
    (ValueError("Unknown agent"), 400),
    (RuntimeError("private socket"), 503),
])
def test_remote_chat_setup_translates_runtime_failures_before_streaming(server, monkeypatch, error, status):
    client, _, _, _ = server
    headers = login(client)
    monkeypatch.setattr(vm, "required", lambda *_: True)
    monkeypatch.setattr(chat, "_get_app_instance", Mock(side_effect=error))
    response = client.post("/chat/interact_chat", headers=headers,
                           json={"session_id": "remote", "agent_name": "loop", "message": {"text": "hi"}})
    assert response.status_code == status
    assert response.headers["content-type"].startswith("application/json")
    assert "private socket" not in response.text


def test_local_in_process_chat_and_response_creation_failure(monkeypatch):
    monkeypatch.setattr(vm, "required", lambda *_: False)
    request = AppRequestMessage(user_id="alice", session_id="chat", agent_name="simple", message={"text": "hi"})
    response = asyncio.run(chat.interact_chat_api(request))
    assert response.media_type == "text/event-stream"
    monkeypatch.setattr(chat, "StreamingResponse", Mock(side_effect=RuntimeError("fixture response error")))
    with pytest.raises(HTTPException, match="fixture response error") as failure:
        asyncio.run(chat.interact_chat_api(request))
    assert failure.value.status_code == 500


@pytest.mark.parametrize("virtual, has_failure_message", [(False, True), (True, False), (True, True)])
def test_stream_error_fallback_is_only_used_for_a_remote_application(monkeypatch, virtual, has_failure_message):
    monkeypatch.setattr(vm, "required", lambda *_: virtual)
    app = SimpleNamespace(run=Mock(side_effect=RuntimeError("interrupted")), close=Mock())
    if has_failure_message:
        app.failure_message = lambda: "safe retry message"
    if virtual and has_failure_message:
        assert list(chat._stream_app(app)) == ["safe retry message"]
    else:
        with pytest.raises(RuntimeError, match="interrupted"):
            list(chat._stream_app(app))
    app.close.assert_called_once()


def test_abandoned_stream_closes_the_application():
    app = SimpleNamespace(run=lambda: iter(("first", "second")), close=Mock())
    stream = chat._stream_app(app)
    assert next(stream) == "first"
    stream.close()
    app.close.assert_called_once()


def test_authenticated_websocket_uses_bound_identity_for_each_application(server, monkeypatch):
    client, _, _, _ = server
    headers = login(client)
    realtime_app = SimpleNamespace(run=AsyncMock())
    bi_app = SimpleNamespace(run=AsyncMock())
    realtime_factory = Mock(return_value=realtime_app)
    bi_factory = Mock(return_value=bi_app)
    monkeypatch.setattr(realtime, "GptRealtimeApp", realtime_factory)
    monkeypatch.setattr(bi, "BiStreamingApp", bi_factory)
    with client.websocket_connect("/v1/realtime?model=voice&session_id=demo", headers=headers):
        pass
    assert {key: value for key, value in realtime_factory.call_args.kwargs.items() if key != "ws"} == {
        "user_id": "alice", "model": "voice", "session_id": "demo",
    }
    realtime_app.run.assert_awaited_once()
    with client.websocket_connect("/chat/bi_streaming_chat", headers=headers):
        pass
    assert bi_app.user_id == "alice"
    bi_app.run.assert_awaited_once()

    monkeypatch.setattr(vm, "required", lambda *_: True)
    realtime_app.run.side_effect = PermissionError("fixture restriction")
    with client.websocket_connect("/v1/realtime", headers=headers) as ws:
        with pytest.raises(WebSocketDisconnect) as closed:
            ws.receive_text()
    assert closed.value.code == 4403

    monkeypatch.setattr(vm, "required", lambda *_: False)
    websocket = SimpleNamespace(accept=AsyncMock())
    with pytest.raises(PermissionError):
        asyncio.run(realtime.gpt_realtime_chat_api(websocket, model="voice", user_id="alice", session_id="demo"))
