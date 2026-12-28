"""Local protocol tests. No container engine, host UID changes or privileged mounts."""
from contextlib import contextmanager
import json
import os
from io import BytesIO
import queue
import socket
import struct
import sys
import threading
from unittest.mock import Mock

import pytest

from src.agent.vm import session_manager as sm


def request(session="a", user="alice", kind="run"):
    return {"type": kind, "user_id": user, "session_id": session, "run_id": "job"}


def frame(**kwargs):
    return json.dumps(kwargs).encode() + b"\n"


@pytest.fixture
def manager(tmp_path, monkeypatch):
    data = tmp_path / "data"
    (data / ".manager").mkdir(parents=True)
    monkeypatch.setattr(sm, "DATA", data)
    monkeypatch.setattr(sm, "TEMP", tmp_path / "tmp")
    monkeypatch.setattr(sm, "_storage", Mock())
    monkeypatch.setattr(sm, "_directory",
                        lambda path, *args, **kwargs: path.mkdir(parents=True, exist_ok=True))
    monkeypatch.setattr(sm, "_discard", lambda path: None)
    tasks = queue.Queue()

    def start(task):
        task.backend, transport = socket.socketpair()
        task.backend.settimeout(3)
        tasks.put(task)
        return transport

    monkeypatch.setattr(sm.Task, "start", start)
    service = sm.Manager()
    service.next_task = lambda: tasks.get(timeout=3)
    yield service
    while not tasks.empty():
        tasks.get().backend.close()


@contextmanager
def connect(manager, req=None, rest=b"", gib=10):
    peer, client = socket.socketpair()
    thread = threading.Thread(target=manager.handle, args=(peer,), daemon=True)
    thread.start()
    client.settimeout(4)
    with client, client.makefile("rb") as reader:
        prefix = struct.pack("!I", gib)
        client.sendall(prefix[:1])
        client.sendall(prefix[1:] + frame(**(req or request())) + rest)
        yield client, reader
    thread.join(5)
    assert not thread.is_alive()


def rejected(reader, code):
    assert json.loads(reader.readline()) == {"type": "error", "code": code}
    assert reader.read() == sm.RELEASED


def test_protocol_chunking_workspace_reuse_and_distinct_uids(manager):
    req = request("../../same")
    with connect(manager, req, frame(type="end")) as (client, stream):
        task = manager.next_task()
        with task.backend, task.backend.makefile("rb") as worker:
            assert json.loads(worker.readline()) == req
            assert worker.readline() == frame(type="end")
            assert task.work.parent.parent == sm.DATA
            assert task.uid >= 10000
            (task.work / "context").write_text("remember")
            task.backend.sendall(b'{"typ')
            task.backend.sendall(b'e":"model"}\n')
            assert json.loads(stream.readline()) == {"type": "model"}
            client.sendall(frame(type="reply", value=1))
            assert worker.readline() == frame(type="reply", value=1)
            task.backend.sendall(frame(type="done"))
            assert json.loads(stream.readline()) == {"type": "done"}
            assert stream.read() == sm.RELEASED
    sm._storage.assert_called_with(sm.DATA, 10 << 30)
    key, resumed = sm.Manager().reserve(req)
    assert resumed.uid == task.uid and (resumed.work / "context").read_text() == "remember"
    assert key == sm._hash(req["session_id"])
    with connect(manager, request(user="other")) as (_, reader):
        rejected(reader, "conflict")


def test_concurrent_cancel_conflict_and_capacity(manager):
    with connect(manager) as (a, first), connect(manager, request("b")) as (b, second):
        tasks = [manager.next_task(), manager.next_task()]
        with tasks[0].backend, tasks[1].backend:
            assert tasks[0].uid != tasks[1].uid and tasks[0].work != tasks[1].work
            with connect(manager) as (_, reader):
                rejected(reader, "conflict")
            with connect(manager, request("c")) as (_, reader):
                rejected(reader, "capacity")
            a.sendall(frame(type="cancel"))
            assert first.read() == sm.RELEASED
            assert manager.active == {sm._hash("b")}
            b.shutdown(socket.SHUT_WR)
            assert second.read() == sm.RELEASED
    assert not manager.active


def test_no_unconfirmed_release_or_worker_spoof(manager, monkeypatch):
    with connect(manager) as (_, reader):
        task = manager.next_task()
        with task.backend:
            task.backend.sendall(sm.RELEASED)
            rejected(reader, "worker_failed")
    monkeypatch.setattr(sm.Task, "remove", Mock(side_effect=RuntimeError("not confirmed")))
    with connect(manager) as (client, reader):
        task = manager.next_task()
        with task.backend:
            client.sendall(frame(type="cancel"))
            assert reader.read() == b""
    assert len(manager.active) == 1


@pytest.mark.parametrize("req", [request(kind="run_image"), request(session=" "), request(user="")])
def test_reject_malformed_or_other_backend(manager, req):
    with connect(manager, req) as (_, reader):
        rejected(reader, "worker_failed")
    assert not manager.active and not list(sm.DATA.glob("*/work"))


def test_soft_limit_before_and_after_turn_retains_existing_data(manager):
    sm._storage.side_effect = sm.Rejected("storage")
    with connect(manager, gib=4) as (_, reader):
        rejected(reader, "storage")
    sm._storage.assert_called_with(sm.DATA, 4 << 30)
    sm._storage.side_effect = [None, sm.Rejected("storage")]
    with connect(manager) as (_, reader):
        task = manager.next_task()
        with task.backend:
            (task.work / "retain").write_text("data")
            task.backend.sendall(frame(type="done"))
            rejected(reader, "storage")
    assert (task.work / "retain").read_text() == "data"


def test_running_soft_limit_cancels_turn(manager):
    sm._storage.side_effect = [None, sm.Rejected("storage")]
    with connect(manager) as (_, reader):
        task = manager.next_task()
        with task.backend:
            rejected(reader, "storage")
    assert not manager.active


def test_privilege_drop_and_clean_environment(tmp_path, monkeypatch):
    popen = Mock()
    monkeypatch.setattr(sm.subprocess, "Popen", popen)
    monkeypatch.setenv("TASI_TEST_PRIVATE", "do not pass to workers")
    monkeypatch.setenv("TASI_VCPUS", "2")
    monkeypatch.setenv("TASI_MEMORY_MIB", "4096")
    monkeypatch.setenv("TASI_WORKSPACE_GIB", "10")
    task = sm.Task(tmp_path / "work", tmp_path / "temp", 10002)
    with task.start():
        argv, kwargs = popen.call_args
        assert argv == (sm.WORKER,)
        assert sm.WORKER == ["/usr/local/bin/python3.12", "-I", "-B", "-u", "/opt/tasi/session_manager.py", "worker"]
        assert {k: v for k, v in kwargs["env"].items() if k.startswith("TASI_")} == {
            "TASI_VCPUS": "2", "TASI_MEMORY_MIB": "4096", "TASI_WORKSPACE_GIB": "10"}
        assert kwargs["user"] == kwargs["group"] == 10002
        assert kwargs["extra_groups"] == [sm.ACCESS_GROUP]
        assert kwargs["cwd"] == task.work and kwargs["umask"] == 0o077 and kwargs["close_fds"]
        assert kwargs["env"]["PYTHONPATH"] == "/opt/tasi"
        assert kwargs["env"]["TMPDIR"] == str(task.temp)
        assert "TASI_TEST_PRIVATE" not in kwargs["env"]


def test_native_mounts_only_current_workspace(tmp_path):
    work = tmp_path / "sessions" / "current" / "work"
    source = work.parent / "skill-source"
    command = sm._native_command(work, tmp_path / "temp", sm.WORKER, source)
    idx = command.index(str(source))
    assert command[idx - 1:idx + 2] == ["--ro-bind", str(source), "/home/agent/workspace/.skills"]
    assert command[0] == "/usr/bin/bwrap" and "--unshare-user" in command and "--unshare-net" in command
    assert [command[index + 1:index + 3] for index, arg in enumerate(command) if arg == "--bind"] == [[str(work), "/home/agent/workspace"]]
    assert command[command.index("--chdir") + 1] == "/home/agent/workspace"
    assert command[command.index("HOME") + 1] == "/home/agent"
    assert command[command.index("--symlink") + 1:command.index("--symlink") + 3] == ["/home/agent/workspace", "/workspace"]
    assert command[-len(sm.WORKER):] == sm.WORKER


def test_runc_root_reservation_starts_uid_zero_worker(tmp_path, monkeypatch):
    (tmp_path / ".manager").mkdir()
    monkeypatch.setattr(sm, "DATA", tmp_path)
    monkeypatch.setenv("TASI_CONTAINER_RUNTIME", "runc")
    for name, value in (("VCPUS", "2"), ("MEMORY_MIB", "4096"), ("WORKSPACE_GIB", "10")):
        monkeypatch.setenv("TASI_" + name, value)
    service = sm.Manager(root_enabled=True)
    _, task = service.reserve({**request(), "config": {"agent_class": "LoopAgent"}})
    with pytest.raises(sm.Rejected, match="capacity"):
        service.reserve(request("second"))
    popen = Mock()
    monkeypatch.setattr(sm.subprocess, "Popen", popen)
    # The worker inherits its own session group, plus traversals on /sessions.
    with task.start():
        kwargs = popen.call_args.kwargs
        assert kwargs["user"] == kwargs["group"] == 0
        assert kwargs["extra_groups"] == [sm.ACCESS_GROUP, task.uid]
        assert kwargs["env"]["TASI_RUNC_ROOT"] == "1"


def test_isolated_runc_root_reservations_use_distinct_uids_and_package_layers(tmp_path, monkeypatch):
    (tmp_path / ".manager").mkdir()
    monkeypatch.setattr(sm, "DATA", tmp_path)
    monkeypatch.setenv("TASI_CONTAINER_RUNTIME", "runc")
    monkeypatch.setenv("TASI_ROOT_LAYER", "a" * 64)
    for name, value in (("VCPUS", "2"), ("MEMORY_MIB", "4096"), ("WORKSPACE_GIB", "10")):
        monkeypatch.setenv("TASI_" + name, value)
    service = sm.Manager(isolated_root=True)
    config = {"agent_class": "LoopAgent"}
    _, first = service.reserve({**request("a"), "config": config})
    _, second = service.reserve({**request("b"), "config": config})
    assert first.uid != second.uid and first.work != second.work and first.layer != second.layer
    popen = Mock()
    monkeypatch.setattr(sm.subprocess, "Popen", popen)
    with first.start():
        kwargs = popen.call_args.kwargs
        assert kwargs["user"] == kwargs["group"] == first.uid
        assert kwargs["env"]["TASI_RUNC_ROOT"] == "2"
        assert kwargs["env"]["TASI_PACKAGE_DIR"] == str(first.layer)


@pytest.mark.parametrize("kind", ["run", "run_native"])
def test_selected_skills_are_removed_between_turns(manager, kind):
    req = {**request(), "type": kind, "config": {"agent_class": "LoopAgent"}}
    for body in ("first", "updated", None):
        req["skills"] = {"ops": {"SKILL.md": body}} if body else {}
        with connect(manager, req) as (_, reader):
            task = manager.next_task()
            source = task.skills
            with task.backend, task.backend.makefile("rb") as worker:
                assert json.loads(worker.readline()) == req
                if body:
                    assert (source / "ops/SKILL.md").read_text() == body
                    assert not (source / "ops/SKILL.md").stat().st_mode & 0o222
                else:
                    assert source is None
                task.backend.sendall(frame(type="done"))
                assert json.loads(reader.readline()) == {"type": "done"}
                assert reader.read() == sm.RELEASED
        assert source is None or not source.exists()
        assert not (task.work / ".skills").exists()


def test_cleanup_waits_for_detached_descendants_but_keeps_other_uid(monkeypatch):
    # The second session and the root controller must never receive a signal.
    # A detached child appears after its parent was already terminated.
    rows = [["1", "8", "9"], ["1", "9", "10"], ["1", "9"], ["1", "9"]]
    users = {"1": 0, "8": 10001, "9": 10002, "10": 10001}
    signals = []

    def status(path, mode):
        uid = users[path.split("/")[2]]
        return BytesIO(f"Name:\tmock\nUid:\t{uid} {uid} {uid} {uid}\n".encode())

    monkeypatch.setattr(sm, "open", status, raising=False)
    monkeypatch.setattr(sm, "os", Mock(listdir=lambda _: rows.pop(0), pidfd_open=lambda pid: pid + 100))
    monkeypatch.setattr(sm, "signal", Mock(pidfd_send_signal=lambda fd, sig: signals.append(fd)))
    sm._kill_workers(10001)
    assert signals == [108, 110] and not rows
    with pytest.raises(RuntimeError, match="identity"):
        sm._kill_workers(0)


def test_manager_removes_only_turn_scratch_after_uid_cleanup(tmp_path, monkeypatch):
    task = sm.Task(tmp_path / "work", tmp_path / "scratch", 12345)
    steps = []
    task.prepared = True
    task.process = Mock()
    task.process.wait.side_effect = lambda **kw: steps.append("wait")
    monkeypatch.setattr(sm, "_kill_workers", steps.append)
    monkeypatch.setattr(sm, "_discard", steps.append)
    task.remove()
    assert steps == [12345, "wait", task.work / "attachments", task.temp]


@pytest.mark.skipif(sys.platform != "linux", reason="Linux directory descriptors")
def test_storage_bound_and_attachment_cleanup_do_not_follow_links(tmp_path):
    root = tmp_path / "work"
    root.mkdir()
    other = tmp_path / "other"
    other.mkdir()
    secret = other / "preserve"
    secret.write_bytes(b"X" * 1024 ** 2)
    attachments = root / "attachments"
    attachments.symlink_to(other, target_is_directory=True)
    sm._storage(root, 65536)
    sm._discard(attachments)
    assert secret.exists() and not attachments.is_symlink()
    attachments.mkdir()
    (attachments / "link").symlink_to(other, target_is_directory=True)
    (attachments / "doc").write_bytes(b"Y" * 131072)
    with pytest.raises(sm.Rejected, match="storage"):
        sm._storage(root, 65536)
    sm._discard(attachments)
    assert secret.exists() and not attachments.exists()
    nested = root.joinpath(*(["deep"] * 49))
    nested.mkdir(parents=True)
    with pytest.raises(sm.Rejected, match="storage"):
        sm._storage(root, 1024 ** 3)


@pytest.mark.skipif(sys.platform != "linux", reason="Linux docker exec pipe semantics")
def test_exec_shim_forwards_streams_and_eof():
    api, client = socket.socketpair()
    bridge, supervisor = socket.socketpair()
    thread = threading.Thread(target=sm._bridge, args=(bridge, api.fileno(), api.fileno()), daemon=True)
    with api, client, bridge, supervisor:
        client.settimeout(3)
        supervisor.settimeout(3)
        thread.start()
        client.sendall(b"input")
        assert supervisor.recv(20) == b"input"
        client.shutdown(socket.SHUT_WR)
        assert supervisor.recv(20) == b""
        supervisor.sendall(sm.RELEASED)
        assert client.recv(100) == sm.RELEASED
        supervisor.shutdown(socket.SHUT_WR)
        thread.join(3)
        assert not thread.is_alive()
