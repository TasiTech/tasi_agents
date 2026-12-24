"""Real VM turn protocol, with a temporary workspace and an offline test model."""
import asyncio
from contextlib import ExitStack, contextmanager
import hashlib
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import threading
import time
import uuid
from types import SimpleNamespace

import pytest

from src.agent.sandbox import sandbox_service
from src.agent.vm import wire
from src.agent.vm.client import RemoteApp, guest_config, _model_arguments
from src.agent.vm.server import NodeServer
from src.agent.providers.llm.response import ProviderResponse
from test.test_agent_runtime import runtime, request, until
from test.test_api_security import server, login


def test_vm_api_admin_only_and_no_local_backend(server, monkeypatch):
    client, *_ = server
    monkeypatch.setenv("TASI_REQUIRE_VM", "true")
    calls = []
    def admin(op, **fields):
        calls.append((op, fields))
        return {"instances": [], "limits": {}} if op == "instances" else True
    monkeypatch.setattr(wire, "admin", admin)
    headers = login(client, "alice")
    assert client.get("/sandbox/vms", headers=headers).status_code == 403
    assert not calls
    headers = login(client, "admin")
    assert client.get("/sandbox/status", headers=headers).json()["vm_required"]
    assert client.get("/sandbox/vms", headers=headers).json()["instances"] == []
    assert client.post("/sandbox/vms/stop", json={"user_id": "alice"}, headers=headers).status_code == 200
    assert calls[-1] == ("stop", {"user_id": "alice"})
    for legacy in ("images", "instances"):
        assert client.get("/sandbox/" + legacy, headers=headers).status_code == 409
    assert client.put("/sandbox/settings", json={"settings": {"mode": "disabled"}}, headers=headers).status_code == 409
    with pytest.raises(PermissionError):
        sandbox_service.start("alice", ["not-run"])


def test_policy_and_provider_boundaries(monkeypatch):
    cfg = guest_config({"agent_class":"LoopAgent", "args":{"model":"x", "secret":"x"},
                        "tools":[{"name":"python","env":"x"}, "unavailable"]})
    assert cfg == {"agent_class":"LoopAgent", "args":{}, "tools":["python"], "skills":[]}
    args = _model_arguments({"messages":[{"role":"user","content":"hello"}],"base_url":"ignored","model":"x"})
    assert set(args) == {"messages", "timeout"}
    monkeypatch.delenv("TASI_VM_USERS", raising=False)
    with pytest.raises(PermissionError):
        RemoteApp(request(), cfg)
    monkeypatch.setenv("TASI_VM_USERS","alice")
    monkeypatch.delenv("TASI_VM_HOST", raising=False)
    with pytest.raises(RuntimeError, match="unavailable"):
        wire.connect()


def test_vm_tool_picker_matches_worker(runtime, monkeypatch):
    from src.agent.vm.client import TOOLS
    from src.api.sys_api.agent_api import get_tools_api
    monkeypatch.setenv("TASI_REQUIRE_VM", "true")
    monkeypatch.setenv("TASI_VM_USERS", "vm-catalog")
    assert not asyncio.run(get_tools_api("unlisted")).tools
    catalog = asyncio.run(get_tools_api("vm-catalog")).tools
    assert {item["name"] for item in catalog} == set(TOOLS)


def test_direct_vm_failure_is_readable_without_node_diagnostics(runtime, monkeypatch):
    from src.api.chat_api.interact_api.interact_chat_api import _stream_app
    monkeypatch.setenv("TASI_REQUIRE_VM", "true")
    monkeypatch.setenv("TASI_VM_USERS", "alice")
    monkeypatch.delenv("TASI_VM_HOST", raising=False)
    app = RemoteApp(request(), {"agent_class": "LoopAgent"})
    result, = list(_stream_app(app))
    assert "虚拟机任务未完成" in json.loads(result)["chunk_message"]["content"]
    assert "TASI_VM_HOST" not in result and app.closed.is_set()


@pytest.mark.parametrize("decision", ["approve", "reject"])
def test_vm_background_review_is_bound_to_current_run(runtime, monkeypatch, decision):
    from src.agent.runtime.policy import pending_approvals, decide
    from src.agent.runtime.models import RuntimeSettings
    from src.agent.vm import routing

    monkeypatch.setenv("TASI_REQUIRE_VM", "true")
    monkeypatch.setenv("TASI_VM_USERS", "alice")
    runtime.store().save_settings(RuntimeSettings(approval_mode="writes"))
    allowed = []

    def route(req, *, run_id):
        app = RemoteApp(req, {"agent_class": "LoopAgent", "tools": ["install_package"]})
        assert app.run_id == run_id

        def review():
            app._review("install_package", {"package": "example-data"})
            allowed.append(run_id)
            return iter(())
        app.run = review
        return app

    monkeypatch.setattr(routing, "route_chat", route)
    job = runtime.start(request())
    review = until(lambda: pending_approvals("alice", "chat"))[0]
    assert review["tool"] == "install_package" and not allowed and not review["allow_chat"]
    with pytest.raises(PermissionError):
        decide("alice", review["id"], "allow_chat")
    with pytest.raises(KeyError):
        decide("bob", review["id"], "approve")
    decide("alice", review["id"], decision)
    until(lambda: runtime.store().get("alice", job["id"])["worker_done"])
    assert allowed == ([job["id"]] if decision == "approve" else [])
    assert runtime.get("alice", job["id"])["status"] == ("completed" if allowed else "failed")


def test_vm_bound_retrieval_and_display_events(runtime, monkeypatch):
    from src.knowledge_base.knowledge_base_client import KnowledgeBaseClient
    import io
    monkeypatch.setenv("TASI_VM_USERS", "alice")
    calls, reviews = [], []
    monkeypatch.setattr(KnowledgeBaseClient, "retrieve", lambda self, *args: calls.append(args) or {})
    app = RemoteApp(request(), {"agent_class": "LoopAgent", "tools": ["kb_search"], "args": {
        "kb_search": {"kb_ids": ["one", "two"], "doc_ids": ["d"], "retrieval_type": "rt_keyword"}}})
    monkeypatch.setattr(app, "_review", lambda *args: reviews.append(args))
    reply = app._retrieve({"kb_id": "two", "query": "search", "user_id": "bob", "doc_ids": [], "top_k": 500})
    assert wire.decode(reply) == {"type": "reply", "ok": True, "value": {"reference_list": []}}
    assert calls == [("alice", "two", "search", ["d"], 10, "rt_keyword", 0.1)]
    with pytest.raises(PermissionError):
        app._retrieve({"kb_id": "three", "query": "search"})
    assert len(reviews) == len(calls) == 1
    monkeypatch.setattr(app, "_send", lambda value: None)
    data = wire.encode({"type": "inputs"}) + wire.encode({"type": "chunk", "value": {
        "chunk_type": "intermediate_chunk", "data_type": "realtime_function_call",
        "content": {}, "time": "now"}})
    with pytest.raises(ValueError, match="display event"):
        list(app._stream(io.BytesIO(data), SimpleNamespace(inputs=lambda: [])))


@pytest.mark.parametrize("failure,event", [
    (TimeoutError("private"), "tool_timed_out"),
    (RuntimeError("private"), "tool_failed"),
    ({"reference_list": "private"}, "tool_failed"),
    ({"reference_list": [{"content": "private" * 100}]}, "tool_failed"),
])
def test_vm_kb_error_only_fails_the_tool(runtime, monkeypatch, failure, event):
    from src.agent.runtime import audit
    from src.knowledge_base.knowledge_base_client import KnowledgeBaseClient

    def retrieve(*args):
        if isinstance(failure, Exception):
            raise failure
        return failure

    monkeypatch.setenv("TASI_VM_USERS", "alice")
    monkeypatch.setattr(wire, "MAX_LINE", 512)
    monkeypatch.setattr(KnowledgeBaseClient, "retrieve", retrieve)
    app = RemoteApp(request(), {"agent_class": "LoopAgent", "tools": ["kb_search"], "kb_id": "one"})
    sent = []
    app.channel = SimpleNamespace(sendall=lambda data: sent.append(wire.decode(data)))
    frames = [{"type": "inputs"}, {"type": "kb", "query": "x"},
              {"type": "chunk", "value": {"chunk_type": "final_chunk", "data_type": "text",
                                           "content": "continued", "time": "now"}},
              {"type": "done"}, {"type": "released"}]
    files = SimpleNamespace(inputs=lambda: [], commit=lambda: [])
    assert [c.content for c in app._process_frames(frames, files)] == ["continued"]
    _, reply = sent
    assert reply["type"] == "reply" and reply["ok"] is False and "private" not in str(reply)
    assert "kb_search 工具执行失败" in reply["message"]
    records = audit.entries(runtime.store(), app.run_id, 100, 10)
    assert [r["event"] for r in records] == [event, "vm_tool_approved"]


def test_vm_kb_transport_failure_is_not_a_tool_error(runtime, monkeypatch):
    from src.knowledge_base.knowledge_base_client import KnowledgeBaseClient

    def send(data):
        if wire.decode(data)["type"] == "reply":
            raise BrokenPipeError("disconnected")

    monkeypatch.setenv("TASI_VM_USERS", "alice")
    monkeypatch.setattr(KnowledgeBaseClient, "retrieve", lambda *args: {"reference_list": []})
    app = RemoteApp(request(), {"agent_class": "LoopAgent", "tools": ["kb_search"], "kb_id": "one"})
    app.channel = SimpleNamespace(sendall=send)
    with pytest.raises(BrokenPipeError, match="disconnected"):
        list(app._process_frames([{"type": "inputs"}, {"type": "kb", "query": "x"}],
                                 SimpleNamespace(inputs=lambda: [])))


def test_vm_history_tracks_reply_offsets_without_changing_stream(runtime, monkeypatch):
    from src.common.history import load_history_records

    monkeypatch.setenv("TASI_REQUIRE_VM", "true")
    monkeypatch.setenv("TASI_VM_USERS", "alice")
    app = RemoteApp(request(), {"agent_class": "LoopAgent"})
    chunks = [
        ("intermediate_chunk", "reasoning_content", "检查"),
        ("final_chunk", "text", "先"),
        ("final_chunk", "text", "看🔍\n"),
        ("intermediate_chunk", "tool_call", "lookup"),
        ("intermediate_chunk", "tool_result", "ok"),
        ("final_chunk", "text", "到了"),
        ("final_chunk", "citations", "[]"),
        ("intermediate_chunk", "reasoning_content", "复核"),
        ("final_chunk", "text", "完成"),
    ]
    client, guest = socket.socketpair()
    with client, guest:
        client.settimeout(5)
        monkeypatch.setattr(wire, "connect", lambda: client)
        guest.sendall(wire.encode({"type": "inputs"}))
        for kind, data_type, content in chunks:
            guest.sendall(wire.encode({"type": "chunk", "value": {
                "chunk_type": kind, "data_type": data_type, "content": content, "time": "now",
            }}))
        guest.sendall(wire.encode({"type": "done"}) + wire.encode({"type": "released"}))
        streamed = [json.loads(line)["chunk_message"] for line in app.run()]

    assert [(c["chunk_type"], c["data_type"], c["content"]) for c in streamed] == chunks
    records = load_history_records(user_id="alice", session_id="chat")
    events = [r for r in records if r["type"] == "intermediate_chunk"]
    assert [(e["data_type"], e["extra"]["reply_offset"]) for e in events] == [
        ("reasoning_content", 0), ("tool_call", 4), ("tool_result", 4), ("reasoning_content", 6),
    ]
    answer, = [r for r in records if r["type"] == "final_result"]
    assert answer["text"] == "先看🔍\n到了完成"
    assert answer["reasoning_content"] == "检查复核"


def test_mtls_manager_and_lease_confirmation(tmp_path, monkeypatch, server):
    """Authenticate a real TLS 1.3 loopback connection with disposable test identities."""
    import datetime
    import ipaddress
    from cryptography import x509
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import ec
    from cryptography.x509.oid import NameOID

    def issue(name, issuer=None):
        key = ec.generate_private_key(ec.SECP256R1())
        subject = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, name)])
        now = datetime.datetime.now(datetime.timezone.utc)
        cert = (x509.CertificateBuilder().subject_name(subject)
                .issuer_name(issuer[1].subject if issuer else subject)
                .public_key(key.public_key()).serial_number(x509.random_serial_number())
                .not_valid_before(now - datetime.timedelta(minutes=1))
                .not_valid_after(now + datetime.timedelta(hours=1))
                .add_extension(x509.BasicConstraints(ca=not issuer, path_length=None), critical=True)
                .add_extension(x509.SubjectAlternativeName([x509.IPAddress(ipaddress.ip_address("127.0.0.1"))]),
                               critical=False)
                .sign(issuer[0] if issuer else key, hashes.SHA256()))
        path = tmp_path / name
        path.with_suffix(".crt").write_bytes(cert.public_bytes(serialization.Encoding.PEM))
        path.with_suffix(".key").write_bytes(key.private_bytes(
            serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()))
        return key, cert

    from src.agent.vm import settings
    from src.common.data_base import SQLiteClient
    db = SQLiteClient(str(tmp_path / "vm.db"))
    monkeypatch.setattr(settings, "_store", lambda: db)
    monkeypatch.setenv("TASI_REQUIRE_VM", "true")
    client = server[0]
    headers = login(client, "admin")
    authority = issue("ca")
    issue("node", authority)
    issue("web", authority)
    monkeypatch.setenv("TASI_VM_CA", str(tmp_path / "ca.crt"))
    monkeypatch.delenv("TASI_VM_HOST", raising=False)
    monkeypatch.delenv("TASI_VM_PORT", raising=False)
    monkeypatch.delenv("TASI_VM_USERS", raising=False)
    for role in ("node", "web"):
        monkeypatch.setenv("TASI_VM_CERT", str(tmp_path / (role + ".crt")))
        monkeypatch.setenv("TASI_VM_KEY", str(tmp_path / (role + ".key")))
        if role == "node":
            context = wire.tls_context(server=True)

    async def check():
        service = NodeServer(SimpleNamespace(instances=lambda: []), 1, {"max_sessions": 2})
        listener = await asyncio.start_server(service.handle, "127.0.0.1", 0, ssl=context, limit=wire.MAX_LINE)
        candidate = {"host": "127.0.0.1", "port": listener.sockets[0].getsockname()[1],
                     "revision": settings.current().revision, "users": ["alice"]}
        async with listener:
            response = await asyncio.to_thread(client.post, "/sandbox/vm/test", json=candidate, headers=headers)
            assert response.json() == {"connected": True}, response.text
            assert settings.current().node.host == ""
            saved = await asyncio.to_thread(client.put, "/sandbox/vm/settings", json=candidate, headers=headers)
            assert saved.json()["vm_configured"], saved.text
            inventory = await asyncio.to_thread(wire.admin, "instances")
            assert inventory["limits"] == {"max_sessions": 2} and inventory["instances"] == []
            assert inventory["runtimes"] == ["docker"]
        service.admission.shutdown()
    asyncio.run(check())


@pytest.mark.parametrize("ack", [True,False])
def test_node_cancellation_requires_guest_cleanup_ack(ack):
    node = SimulatedNode()
    async def check():
        web, host = socket.socketpair()
        relay, guest = socket.socketpair()
        async def connect_guest(lease):
            return await asyncio.open_connection(sock=relay)
        service = NodeServer(node, 2, {}, connect_guest)
        reader, writer = await asyncio.open_connection(sock=web)
        incoming, outgoing = await asyncio.open_connection(sock=guest)
        task = asyncio.create_task(service.handle(*await asyncio.open_connection(sock=host)))
        writer.write(wire.encode(dict(type="run", user_id="alice", session_id="chat", run_id="one")))
        assert wire.decode(await incoming.readline())["run_id"] == "one"
        writer.close()
        assert wire.decode(await incoming.readline()) == {"type": "cancel"}
        if ack:
            outgoing.write(wire.encode({"type":"released"}))
            await outgoing.drain()
        outgoing.close()
        await asyncio.wait_for(task, 3)
        service.admission.shutdown()
    asyncio.run(asyncio.wait_for(check(), 6))
    assert node.released == ack and node.disconnected != ack


class SimulatedNode:
    def __init__(self):
        self.released = self.disconnected = False

    def acquire(self, user, session, run, cancelled):
        assert user == "alice" and session == "chat"
        return SimpleNamespace(cid=15, expires_at=time.time()+40)

    def heartbeat(self, lease):
        return True

    def release(self, lease):
        self.released = True
        return True

    def disconnect(self, lease):
        self.disconnected = True


class OfflineProvider:
    def __init__(self, *steps):
        self.calls = 0
        self.steps = steps or [("write_file", {"path": "report.txt", "content": "result"})]

    def chat_completion(self, stream, **kwargs):
        self.calls += 1
        if self.calls <= len(self.steps):
            name, arguments = self.steps[self.calls - 1]
            delta = {"tool_calls":[{"id":f"call-{self.calls}","type":"function","index":0,"function":{
                "name": name, "arguments": json.dumps(arguments)}}]}
            reason = "tool_calls"
        else:
            delta, reason = {"content":"Report ready"}, "stop"
        response = ProviderResponse.from_payload({"choices":[{"delta":delta, "message":delta, "finish_reason":reason}]})
        return iter([response]) if stream else response


@pytest.mark.parametrize("acceptance_node", ["local"], indirect=True)
def test_vm_kb_403_preserves_agent_final_answer(acceptance_node, runtime, tmp_path, monkeypatch):
    from src.agent.providers import llm
    from src.api.sys_api import kb_api
    from src.common import g_config
    from src.common.data_base import SQLiteClient

    # The account has a KB, but its implicit default is not registered.
    db = SQLiteClient(str(tmp_path / "kb.db"))
    db.sadd("kbs_vm-check-a", "another")
    db.sadd("kbs_vm-check-b", "kb_vm-check-a")
    monkeypatch.setattr(kb_api, "database_client", db)
    monkeypatch.setenv("TASI_INTERNAL_API_PORT", "10706")
    monkeypatch.setitem(sys.modules, "src.cli.local_backend", SimpleNamespace())
    monkeypatch.setitem(g_config, "knowledge_base", {"server_url": "http://localhost:10706/kb"})
    monkeypatch.setitem(g_config, "llms", {"test": {}})
    model = OfflineProvider(("kb_search", {"query": "search"}), ("list_dir", {"path": "."}))
    monkeypatch.setattr(llm, "get_llm_provider", lambda *a: model)
    app = RemoteApp(request(user="vm-check-a"), {
        "agent_class": "LoopAgent", "name": "analyst", "tools": ["kb_search", "list_dir"],
        "args": {"kb_search": {"enabled": True, "kb_ids": []}}})
    assert app.kb_ids == ["kb_vm-check-a"]
    rows = [json.loads(raw)["chunk_message"] for raw in app.run()]
    failed, succeeded = [row["content"] for row in rows if row["data_type"] == "tool_result"]
    assert "Error: kb_search 工具执行失败" in failed and "默认知识库" in failed
    assert "Knowledge base access denied" not in str(rows)
    assert "Error:" not in succeeded
    assert any(row["content"] == "Report ready" and row["chunk_type"] == "final_chunk" for row in rows)
    assert model.calls >= 3 and not app.run_error


@pytest.mark.parametrize("kind",["LoopAgent","LiveAgent","WorkflowAgent"])
def test_remote_turn_to_worker_and_back(runtime, tmp_path, monkeypatch, kind):
    # Execute only the known write_file fixture in a fresh folder. Replace the
    # TLS and vsock transports with socket pairs; the wire, relay and agent are real.
    from src.agent.providers import llm
    from src.common import g_config
    monkeypatch.setitem(g_config, "llms", {"test": {}})
    monkeypatch.setitem(g_config, "live_models", {"test": {}})
    monkeypatch.setenv("TASI_REQUIRE_VM","true")
    monkeypatch.setenv("TASI_VM_USERS","alice")
    model = OfflineProvider()
    monkeypatch.setattr(llm, "get_llm_provider", lambda *a: model)
    config = {"agent_class":kind, "name":"analyst", "tools":["write_file"]}
    if kind == "WorkflowAgent":
        config["workflow"] = {"start": "save", "nodes": {
            "save": {"type": "tool", "tool": "write_file",
                     "args": {"path": "report.txt", "content": "result"}, "next": "answer"},
            "answer": {"type": "answer", "content": "Report ready"},
        }}
    app = RemoteApp(request(), config)
    client, upstream = socket.socketpair()
    client.settimeout(35)
    monkeypatch.setattr(wire, "connect", lambda: client)
    node = SimulatedNode()
    cwd = tmp_path / "guest"
    cwd.mkdir()
    with worker_socket(cwd) as (relay, proc):
        async def connect_guest(lease):
            return await asyncio.open_connection(sock=relay, limit=wire.MAX_LINE)

        async def serve():
            service = NodeServer(node, 2, {}, connect_guest)
            try:
                await service.handle(*await asyncio.open_connection(sock=upstream, limit=wire.MAX_LINE))
            finally:
                service.admission.shutdown()

        thread = threading.Thread(target=lambda: asyncio.run(serve()), daemon=True)
        thread.start()
        try:
            rows = [json.loads(raw)["chunk_message"] for raw in app.run()]
            assert any(c["content"] == "Report ready" for c in rows)
            assert proc.wait(8) == 0
            if kind == "WorkflowAgent":
                assert model.calls == 0
            else:
                # Loop and Live also consult the model for termination and summaries.
                assert model.calls >= 2
            assert node.released and not node.disconnected
            assert (cwd / "report.txt").read_text() == "result"
            artifact = next(a for a in sandbox_service.artifacts("alice","chat") if a["relative_path"] == "report.txt")
            assert artifact["download_url"] in rows[-1]["content"]
        finally:
            app.close()
            thread.join(2)


@contextmanager
def worker_socket(cwd):
    env = {k:v for k,v in os.environ.items() if k in ("PATH","SystemRoot","SYSTEMROOT","WINDIR","TMP","TEMP","LANG")}
    env["PYTHONPATH"] = str(Path(__file__).resolve().parents[1])
    env["TASI_VM_DEBUG_TEST"] = "1"
    proc = subprocess.Popen([sys.executable,"-P","-s","-u","-m","src.agent.vm.worker"],
                            cwd=cwd,env=env,stdin=subprocess.PIPE,stdout=subprocess.PIPE)
    relay, guest = socket.socketpair()
    def input_stream():
        try:
            while buf := guest.recv(65536):
                proc.stdin.write(buf)
                proc.stdin.flush()
        except (OSError,ValueError):
            pass

    def output_stream():
        with guest:
            try:
                for line in proc.stdout:
                    guest.sendall(line)
                guest.sendall(wire.encode({"type":"released"}))
            except OSError:
                pass

    threads = [threading.Thread(target=target,daemon=True) for target in
               (input_stream, output_stream)]
    for thread in threads:
        thread.start()
    try:
        yield relay, proc
    finally:
        relay.close()
        if proc.poll() is None:
            proc.kill()
        proc.wait(5)
        proc.stdin.close()
        proc.stdout.close()
        for thread in threads:
            thread.join(2)


@pytest.fixture
def acceptance_node(request, tmp_path, monkeypatch):
    """Default to local processes. A real node must be explicitly dedicated to this test."""
    from src.agent.vm import settings
    from src.common.data_base import SQLiteClient

    db = SQLiteClient(str(tmp_path / "acceptance.db"))
    monkeypatch.setattr(settings, "_store", lambda: db)
    users = "vm-check-a,vm-check-b"
    if request.param == "kvm":
        if os.getenv("TASI_VM_ACCEPTANCE") != "dedicated-test-node":
            pytest.skip("Requires a dedicated, explicitly enabled KVM acceptance node")
        assert os.getenv("TASI_REQUIRE_VM") == "true" and os.getenv("TASI_VM_USERS") == users
        initial = wire.admin("instances")
        assert initial["limits"]["max_sessions"] == 2 and initial["limits"]["max_vms"] >= 2
        assert all(x["user_id"] in users.split(",") and x["status"] == "stopped" and not x["sessions"]
                   for x in initial["instances"])
        backend = os.getenv("TASI_VM_ACCEPTANCE_RUNTIME", "docker")
        assert backend in initial.get("runtimes", ["docker"])
        settings.update_execution(settings.execution().model_copy(update={"runtime": backend}), "test")
        yield None
        return

    from src.agent.vm.node import VMNode
    from test.test_vm_node import FakeKVM
    from src.agent import vm
    monkeypatch.setattr(vm, "configured", lambda: True)
    monkeypatch.setenv("TASI_REQUIRE_VM", "true")
    monkeypatch.setenv("TASI_VM_USERS", users)
    node = VMNode(tmp_path / "ledger", FakeKVM())
    size = {"vcpus": 2, "memory_mib": 3072, "data_gib": 8}
    settings.update_execution(settings.execution().model_copy(update={"resources": size}), "test")
    threads = []

    def connect():
        client, host = socket.socketpair()
        client.settimeout(45)

        async def serve():
            with ExitStack() as stack:
                async def guest(lease):
                    root = tmp_path / lease.vm_id / lease.session_id
                    root.mkdir(exist_ok=True, parents=True)
                    sock, _ = stack.enter_context(worker_socket(root))
                    return await asyncio.open_connection(sock=sock, limit=wire.MAX_LINE)

                service = NodeServer(node, 6, {}, guest)
                try:
                    await service.handle(*await asyncio.open_connection(sock=host, limit=wire.MAX_LINE))
                finally:
                    service.admission.shutdown()

        thread = threading.Thread(target=lambda: asyncio.run(serve()), daemon=True)
        threads.append(thread)
        thread.start()
        return client

    monkeypatch.setattr(wire, "connect", connect)
    try:
        yield size
    finally:
        for thread in threads:
            thread.join(5)
        node.close()


@pytest.mark.parametrize("acceptance_node", ["local", "kvm"], indirect=True)
def test_vm_session_acceptance(acceptance_node, runtime, monkeypatch, tmp_path):
    """Hold three simultaneous approvals, verify outputs, then read from a cold boot."""
    from src.agent.agents_manager import AgentsManager
    from src.agent.runtime.models import RuntimeSettings
    from src.agent.runtime.policy import pending_approvals, decide
    from src.common import g_config

    def flow(tool):
        args = {"path": "check.txt"}
        if tool == "write_file":
            args["content"] = "{{query}}"
        return {"agent_class": "WorkflowAgent", "name": "analyst", "tools": [tool],
                "workflow": {"start": "check", "nodes": {
                    "check": {"type": "tool", "tool": tool, "args": args, "return_content": True,
                              "next": "finish"},
                    "finish": {"type": "answer", "content": "ok"},
                }}}

    monkeypatch.setattr(AgentsManager, "load_agent_config", lambda self, name: flow("write_file"))
    runtime.store().save_settings(RuntimeSettings(approval_mode="writes"))
    a, b = "vm-check-a", "vm-check-b"
    prefix = uuid.uuid4().hex[:12]
    sessions = [(a, prefix + "-one"), (a, prefix + "-two"), (b, prefix + "-one")]
    items = [(user, session, uuid.uuid4().hex) for user, session in sessions]
    jobs = [runtime.start(request(session, text, user)) for user, session, text in items]

    def waiting(user, session, job):
        record = runtime.get(user, job["id"])
        assert not record["worker_done"], record
        return pending_approvals(user, session)

    try:
        reviews = [until(lambda: waiting(user, session, job), timeout=180)[0]
                   for (user, session), job in zip(sessions, jobs)]
        rows = wire.admin("instances")["instances"]
        inventory = {row["user_id"]: row for row in rows}
        assert len(rows) == 2 and inventory[a]["vm_id"] != inventory[b]["vm_id"]
        assert inventory[a]["active_sessions"] == 2 and inventory[b]["active_sessions"] == 1
        if acceptance_node:
            assert all(row["resources"] == acceptance_node for row in rows)
        for (user, _), review in zip(sessions, reviews):
            decide(user, review["id"], "approve")
        for (user, session, text), job in zip(items, jobs):
            until(lambda: runtime.get(user, job["id"])["worker_done"], timeout=60)
            assert runtime.get(user, job["id"])["status"] == "completed"
            artifact, = sandbox_service.artifacts(user, session)
            assert artifact["sha256"] == hashlib.sha256(text.encode()).hexdigest()
        assert wire.admin("stop", user_id=a)
        # No copy of the result is available to restore from the Web workspace.
        with monkeypatch.context() as mp:
            mp.setitem(g_config, "workspace", {"base_path": str(tmp_path / "fresh")})
            app = RemoteApp(request(sessions[0][1], "check", a), flow("read_file"))
            reply = "".join(app.run())
            assert items[0][2] in reply and all(item[2] not in reply for item in items[1:])
        restarted = next(row for row in wire.admin("instances")["instances"] if row["user_id"] == a)
        assert restarted["vm_id"] == inventory[a]["vm_id"]
        assert restarted["generation"] > inventory[a]["generation"]
    finally:
        for (user, _), job in zip(sessions, jobs):
            if not runtime.get(user, job["id"])["worker_done"]:
                runtime.cancel(user, job["id"])
        for row in wire.admin("instances")["instances"]:
            if row["user_id"] in {a, b} and row["status"] == "running" and not row["sessions"]:
                wire.admin("stop", user_id=row["user_id"])
