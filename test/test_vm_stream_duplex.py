"""Exercise the API, controller and guest bridge over local socket pairs."""
import asyncio
import io
from itertools import groupby
import json
import socket
from threading import Event, Thread
from types import SimpleNamespace

import pytest

from src.agent.vm import client, server, wire
from src.agent.vm.bridge import Bridge
from src.agent.vm.model_stream import TurnStream
from src.agent.vm.server import NodeServer
from src.common.session_store import read_session_record
from test.test_agent_runtime import request, runtime
from test.test_vm_channel import SimulatedNode


@pytest.mark.parametrize("background", [False, True])
def test_long_vm_stream_drains_before_model_finishes(runtime, monkeypatch, background):
    monkeypatch.setenv("TASI_REQUIRE_VM", "true")
    monkeypatch.setenv("TASI_VM_USERS", "alice")
    app = client.RemoteApp(request(), {"agent_class": "LoopAgent", "tools": ["list_dir"]})
    if background:
        app.background = "offline-run"
    node = SimulatedNode()
    reasons = [f"step {i} 🔍 " for i in range(1034)]
    answer = [f"结果{i} " for i in range(1500)]
    received = {"reasoning_content": Event(), "text": Event()}
    chunks, order, stalled = [], [], []

    def completion(*, stream, messages, **kwargs):
        assert stream
        phase = messages[0]["content"]
        order.append(phase)
        key, parts = ("reasoning_content", reasons) if phase == "plan" else ("text", answer)
        field = "reasoning_content" if phase == "plan" else "content"
        for i, part in enumerate(parts):
            yield {"choices": [{"delta": {field: part}}]}
            # A synchronous send-all-then-read client cannot pass this gate.
            # Finish the protocol cleanly so cancellation cannot mask the failure.
            if i == 127 and not received[key].wait(3):
                stalled.append(phase)
                break
        if phase == "plan":
            tool = {"function": {"name": "list_dir", "arguments": '{"path":"."}'}}
            yield {"choices": [{"delta": {"tool_calls": [tool]}, "finish_reason": "tool_calls"}]}
        else:
            yield {"choices": [{"delta": {}, "finish_reason": "stop"}]}

    def review(agent, tool, arguments, cancelled):
        assert tool.name == "list_dir" and arguments == {"path": "."}
        order.append("review")

    app.identity.llm_provider = SimpleNamespace(chat_completion=completion)
    app.identity.model_name = "offline"
    monkeypatch.setattr(client, "_review_tool", review)

    def worker(guest):
        with guest.makefile("rb") as reader, guest.makefile("wb") as writer:
            bridge = Bridge(reader, writer)
            assert wire.read(reader)["type"] == "run"
            bridge.send({"type": "inputs"})
            assert wire.read(reader) == {"type": "end"}

            def display(key, text):
                bridge.send({"type": "chunk", "value": {
                    "chunk_type": "final_chunk" if key == "text" else "intermediate_chunk",
                    "data_type": key, "content": text, "time": "now",
                }})

            for phase in ("plan", "answer"):
                messages = [{"role": "user", "content": phase}]
                for item in bridge.chat_completion(stream=True, messages=messages):
                    delta = item.choices[0].delta
                    if delta.reasoning_content:
                        display("reasoning_content", delta.reasoning_content)
                    if delta.content:
                        display("text", delta.content)
                    for call in delta.tool_calls:
                        display("tool_call", call.function.name)
                        receipt = bridge.request("review", name=call.function.name, arguments=json.loads(call.function.arguments))
                        bridge.send({"type": "tool_status", "receipt": receipt, "status": "success"})
                        display("tool_result", "ok")
            bridge.send({"type": "done"})
            bridge.send({"type": "released"})

    def consume():
        for raw in app.run():
            chunk = json.loads(raw)["chunk_message"]
            key = chunk["data_type"]
            if key in received and chunk["content"]:
                received[key].set()
            chunks.append((key, chunk["content"]))

    async def run():
        api, host = socket.socketpair()
        relay, guest = socket.socketpair()
        api.settimeout(5)
        guest.settimeout(5)
        monkeypatch.setattr(wire, "connect", lambda: api)

        async def connect_guest(lease):
            return await asyncio.open_connection(sock=relay, limit=wire.MAX_LINE)

        service = NodeServer(node, 1, {}, connect_guest)
        try:
            channel = await asyncio.open_connection(sock=host, limit=wire.MAX_LINE)
            await asyncio.gather(service.handle(*channel), asyncio.to_thread(worker, guest),
                                 asyncio.to_thread(consume))
        finally:
            app.close()
            guest.close()
            api.close()
            service.admission.shutdown()

    asyncio.run(asyncio.wait_for(run(), 15))
    assert not stalled, f"API did not read guest chunks during model calls: {stalled}"
    assert node.released and not node.disconnected
    from src.agent.runtime.audit import tool_stats
    assert tool_stats(runtime.store()) == [{"name": "list_dir", "succeeded": 1, "failed": 0, "timed_out": 0, "blocked": 0}]
    assert order == ["plan", "review", "answer"]
    assert [(key, "".join(part for _, part in group)) for key, group in groupby(chunks, lambda c: c[0])] == [
        ("reasoning_content", "".join(reasons)), ("tool_call", "list_dir"),
        ("tool_result", "ok"), ("text", "".join(answer)),
    ]
    record = read_session_record(user_id="alice", session_id="chat")
    saved = [e for e in record["events"] if e["dataType"] == "reasoning_content"]
    assert 0 < len(saved) < len(reasons)
    assert "".join(e["content"] for e in saved) == "".join(reasons)
    assert [e["dataType"] for e in record["events"][-2:]] == ["tool_call", "tool_result"]
    final = record["messages"][-1]
    assert final["role"] == "assistant" and final["content"] == "".join(answer)
    assert final["reasoning_content"] == "".join(reasons)


@pytest.fixture
def turn(runtime, monkeypatch):
    monkeypatch.setenv("TASI_REQUIRE_VM", "true")
    monkeypatch.setenv("TASI_VM_USERS", "alice")
    app = client.RemoteApp(request(), {"agent_class": "LoopAgent"})
    api, guest = socket.socketpair()
    with api, guest:
        api.settimeout(3)
        guest.settimeout(3)
        monkeypatch.setattr(wire, "connect", lambda: api)
        guest.sendall(wire.encode({"type": "inputs"}))
        try:
            yield app, guest
        finally:
            app.close()
            if app.listener_thread is not None:
                app.listener_thread.join(3)
                assert not app.listener_thread.is_alive()


def model_request():
    return wire.encode({"type": "model", "stream": True,
                        "arguments": {"messages": [{"role": "user", "content": "test"}]}})


def display(data_type, content):
    return wire.encode({"type": "chunk", "value": {
        "chunk_type": "final_chunk" if data_type == "text" else "intermediate_chunk",
        "data_type": data_type, "content": content, "time": "now"}})


@pytest.mark.parametrize("failure", ["model", "transport"])
def test_stream_error_keeps_partial_output_and_safe_error(turn, failure):
    app, guest = turn

    def failed(**kwargs):
        raise TimeoutError("private provider diagnostic")

    app.identity.llm_provider = SimpleNamespace(chat_completion=failed)
    app.identity.model_name = "offline"
    guest.sendall(display("text", "部分🔍") + display("reasoning_content", "A")
                  + display("reasoning_content", "B"))
    if failure == "model":
        guest.sendall(model_request())
        expected = "Virtual machine model request failed"
    else:
        guest.sendall(wire.encode({"type": "error", "code": "stream_timeout"}))
        expected = "Virtual machine stream timed out"
    with pytest.raises(RuntimeError) as error:
        list(app.run())
    assert str(error.value) == expected == app.run_error
    assert "private provider diagnostic" not in app.failure_message()
    record = read_session_record(user_id="alice", session_id="chat")
    assert record["messages"][-1]["content"] == "部分🔍"
    assert "".join(e["content"] for e in record["events"]) == "AB"
    assert all(e["extra"]["reply_offset"] == 3 for e in record["events"])


def test_cancel_does_not_wait_for_stalled_provider(turn):
    app, guest = turn
    entered, release, ended = Event(), Event(), Event()
    errors = []

    def stalled(**kwargs):
        entered.set()
        release.wait(6)
        yield {"choices": []}

    def consume():
        try:
            list(app.run())
        except Exception as exc:
            errors.append(exc)
        finally:
            ended.set()

    app.identity.llm_provider = SimpleNamespace(chat_completion=stalled)
    app.identity.model_name = "offline"
    guest.sendall(model_request())
    thread = Thread(target=consume, daemon=True)
    thread.start()
    try:
        assert entered.wait(3)
        app.close()
        assert ended.wait(2) and not errors and not app.run_error
        assert app.listener_thread.is_alive()
    finally:
        release.set()
        thread.join(3)


def test_background_batches_only_adjacent_text_and_respects_tool_boundaries(turn):
    app, guest = turn
    app.background = "offline-run"
    guest.sendall(display("text", "one") + display("text", "two") +
                  display("tool_call", "search") + display("tool_result", "ok") +
                  display("text", "three") + wire.encode({"type": "done"}) + wire.encode({"type": "released"}))
    chunks = [json.loads(line)["chunk_message"]["content"] for line in app.run()]
    assert chunks == ["onetwo", "search", "ok", "three"]
    record = read_session_record(user_id="alice", session_id="chat")
    assert [e["extra"]["reply_offset"] for e in record["events"]] == [6, 6]


def test_frames_split_across_reads_keep_unicode_and_size_limit(monkeypatch):
    text = "汉字🔍" * 9000
    encoded = display("text", text)
    # The final newline counts towards the protocol limit.
    monkeypatch.setattr(wire, "MAX_LINE", len(encoded))
    frames = TurnStream(None, io.BytesIO(encoded + display("text", "!")), Event())
    source = iter(frames)
    assert next(source)["value"]["content"] == text
    assert next(source)["value"]["content"] == "!"
    with pytest.raises(ValueError, match="(frame length|size limit)"):
        next(iter(TurnStream(None, io.BytesIO(display("text", text + "!")), Event())))


def test_early_approval_cannot_overtake_model_end(turn, monkeypatch):
    app, guest = turn
    release = Event()
    reviewed = []

    def stalled(**kwargs):
        release.wait(5)
        yield {"choices": []}

    app.identity.llm_provider = SimpleNamespace(chat_completion=stalled)
    app.identity.model_name = "offline"
    monkeypatch.setattr(app, "_review", lambda *args: reviewed.append(args))
    guest.sendall(model_request() + wire.encode({"type": "review", "name": "shell", "arguments": {}}))
    try:
        with pytest.raises(RuntimeError, match="Virtual machine task failed"):
            list(app.run())
        assert not reviewed
    finally:
        app.close()
        release.set()


def test_controller_write_timeout_has_specific_public_code():
    async def stall():
        raise TimeoutError("test")
    writer = SimpleNamespace(write=lambda data: None, drain=stall)
    with pytest.raises(server.StreamTimeout) as exc:
        asyncio.run(server.send(writer, {"type": "tick"}))
    assert exc.value.code == "stream_timeout"
