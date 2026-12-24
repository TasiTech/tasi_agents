"""Opt-in TCP proof of HTTP streams and WebSockets across two execution nodes."""
from contextlib import contextmanager
import hashlib
import json
import os
import socket
import threading

from fastapi import FastAPI, Header, WebSocket
from fastapi.responses import StreamingResponse
import pytest
import uvicorn

from test.test_agent_runtime import until
from test.test_api_security import login, server


pytestmark = pytest.mark.skipif(os.getenv("TASI_TEST_NODE_TRANSPORT") != "1", reason="Opt in to local loopback listeners")


@contextmanager
def node(label):
    app = FastAPI()

    @app.get("/chat/runs/run-test/events")
    async def stream(authorization: str = Header()):
        assert authorization.startswith("Bearer ")

        async def events():
            for sequence in (1, 2):
                yield json.dumps({"node": label, "seq": sequence}) + "\n"

        return StreamingResponse(events(), media_type="application/x-ndjson")

    @app.websocket("/chat/bi_streaming_chat")
    async def chat(websocket: WebSocket):
        assert websocket.headers["authorization"].startswith("Bearer ")
        await websocket.accept()
        await websocket.send_json({"node": label, "received": await websocket.receive_text()})
        await websocket.close()

    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        listener.listen()
        runner = uvicorn.Server(uvicorn.Config(app, log_level="error", access_log=False))
        thread = threading.Thread(target=runner.run, kwargs={"sockets": [listener]}, daemon=True)
        thread.start()
        try:
            until(lambda: runner.started)
            yield f"http://127.0.0.1:{listener.getsockname()[1]}"
        finally:
            runner.should_exit = True
            thread.join(5)


def test_two_loopback_nodes_keep_http_and_websocket_on_the_same_account_node(server, monkeypatch):
    client, db, _, _ = server
    alice, bob = login(client, "alice"), login(client, "bob")
    with node("east") as east, node("west") as west:
        monkeypatch.setenv("TASI_EXECUTION_NODES", json.dumps({"east": east, "west": west}))
        for user, label, headers in (("alice", "east", alice), ("bob", "west", bob)):
            db.set("execution:node:" + hashlib.sha256(user.encode()).hexdigest(), label)
            response = client.get("/chat/runs/run-test/events", headers=headers)
            assert response.status_code == 200
            assert [json.loads(line) for line in response.text.splitlines()] == [
                {"node": label, "seq": 1}, {"node": label, "seq": 2},
            ]
            with client.websocket_connect("/chat/bi_streaming_chat", headers=headers) as socket_client:
                socket_client.send_text("ping")
                assert socket_client.receive_json() == {"node": label, "received": "ping"}
