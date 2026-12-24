"""Exercise the guest state machine using local socket pairs, no VM or Docker."""
from contextlib import contextmanager
import json
import os
import queue
import socket
import threading
from unittest.mock import MagicMock, Mock

import pytest

from src.agent.vm import guest


def header(session="chat", user="user", kind="run"):
    return json.dumps({"type": kind, "user_id": user, "session_id": session, "run_id": "run-1"}).encode() + b"\n"


class FakeTask:
    def __init__(self, path, uid, image):
        self.path = path
        self.uid = uid
        self.worker, self.transport = socket.socketpair()
        self.worker.settimeout(3)
        self.ready = threading.Event()
        self.removed = False
        self.fail = False

    def start(self):
        self.ready.set()
        return self.transport

    def remove(self):
        self.worker.close()
        if self.fail:
            raise RuntimeError("Simulated unconfirmed cleanup")
        self.removed = True


@pytest.fixture
def service(tmp_path):
    tasks = queue.Queue()

    def factory(*args):
        task = FakeTask(*args)
        tasks.put(task)
        return task

    server = guest.Guest(tmp_path, "image", factory=factory)
    server.next_task = lambda: tasks.get(timeout=3)
    return server


@contextmanager
def connect(service, request=None, cid=guest.HOST_CID):
    client, peer = socket.socketpair()
    client.settimeout(4)
    thread = threading.Thread(target=service.handle, args=(peer, cid), daemon=True)
    thread.start()
    with client, client.makefile("rb") as stream:
        if request is not None:
            client.sendall(request)
        yield client, stream
    thread.join(timeout=4)
    assert not thread.is_alive()


def test_duplex_relay_with_coalesced_and_split_frames(service):
    reply = b'{"type":"reply","result":5}\n'
    with connect(service, header() + reply) as (client, stream):
        task = service.next_task()
        with task.worker.makefile("rb") as worker:
            assert worker.readline() == header()
            assert worker.readline() == reply
            task.worker.sendall(b'noise\n{"typ')
            task.worker.sendall(b'e":"model"}\n')
            assert stream.readline() == b'{"type":"model"}\n'
            client.sendall(reply)
            assert worker.readline() == reply
            task.worker.sendall(b'{"type":"done"}\n')
            task.worker.shutdown(socket.SHUT_WR)
            assert stream.readline() == b'{"type":"done"}\n'
            assert stream.readline() == guest.RELEASED
            assert task.removed
            assert stream.read() == b""


def test_parallel_sessions_are_independent_and_reuse_only_their_own_data(service):
    with connect(service, header("A")) as (a, first), connect(service, header("B")) as (b, second):
        jobs = {task.worker.recv(1024): task for task in [service.next_task(), service.next_task()]}
        job_a, job_b = jobs[header("A")], jobs[header("B")]
        assert job_a.path != job_b.path and job_a.uid != job_b.uid
        (job_a.path / "report").write_text("A")
        (job_b.path / "report").write_text("B")
        with connect(service, header("C")) as (_, rejected):
            assert rejected.read() == guest.ERROR + guest.RELEASED
        a.sendall(b'{"type":"cancel"}\n')
        assert first.read() == guest.RELEASED
        assert job_a.removed and not job_b.removed
        with connect(service, header("B")) as (_, rejected):
            assert rejected.read() == guest.ERROR + guest.RELEASED
        with connect(service, header("A")) as (again, resumed):
            assert (service.next_task().path / "report").read_text() == "A"
            again.shutdown(socket.SHUT_WR)
            assert resumed.read() == guest.RELEASED
        assert (job_b.path / "report").read_text() == "B"
        b.shutdown(socket.SHUT_WR)
        assert second.read() == guest.RELEASED
        assert job_b.removed
    assert not service.active


def test_untrusted_peer_and_malformed_requests_do_not_start_sessions(service, monkeypatch):
    with connect(service, cid=5) as (_, stream):
        assert stream.read() == b""
    with connect(service, header().replace(b'"type": "run"', b'"type": "unknown"')) as (_, stream):
        assert stream.read() == guest.ERROR + guest.RELEASED
    monkeypatch.setattr(guest, "MAX_FRAME", 50)
    for request in [b"{}\n", b"invalid\n", b"[]\n", header()]:
        with connect(service, request) as (_, stream):
            assert stream.read() == guest.ERROR + guest.RELEASED
    assert not list(service.sessions.iterdir())


def test_container_cannot_acknowledge_cleanup_and_failed_cleanup_holds_slot(service):
    with connect(service, header()) as (_, stream):
        task = service.next_task()
        task.fail = True
        task.worker.sendall(b'{"type":"released"}\n')
        assert stream.read() == b""
        assert not task.removed
    assert len(service.active) == 1


def test_complete_disconnect_cleans_and_disk_cannot_be_reassigned(service):
    with connect(service, header("../../bad")):
        task = service.next_task()
        assert task.path.parent.parent == service.sessions
    assert task.removed
    with connect(service, header(user="other")) as (_, stream):
        assert stream.read() == guest.ERROR + guest.RELEASED


def test_cli_is_fixed_read_only_and_unprivileged(tmp_path, monkeypatch):
    monkeypatch.setattr(os, "chown", lambda *args: None, raising=False)
    task = guest.DockerTask(tmp_path, 123456, "image")
    args = task.command
    for arg in ("--read-only", "--cap-drop=ALL", "--network=none", "--pull=never",
                "--security-opt=no-new-privileges:true", "--memory=1536m", "--pids-limit=128", "--cpus=1"):
        assert arg in args
    assert args[args.index("--user") + 1] == "123456:123456"
    assert args.count("--mount") == 1
    assert "/workspace/attachments:rw,nosuid,nodev,noexec,size=40m,mode=0700,uid=123456,gid=123456" in args
    assert args[-2:] == ["-m", "src.agent.vm.worker"]
    assert all("docker.sock" not in arg for arg in args)
    task.mount_skills(tmp_path / "stage")
    assert f"type=bind,src={tmp_path / 'stage'},dst=/workspace/.skills,readonly" in task.command
    assert "TASI_SKILLS_MOUNTED=1" in task.command


def test_guest_requires_an_attachment_directory_before_mount(tmp_path):
    (tmp_path / "attachments").write_text("preserve")
    with pytest.raises(ValueError, match="attachment mount"):
        guest.DockerTask(tmp_path, 123456, "image")
    assert (tmp_path / "attachments").read_text() == "preserve"


def test_startup_requires_mount_removes_orphans_and_pins_image(tmp_path, monkeypatch):
    calls = []
    info = {"OSType": "linux", "CgroupVersion": "2", "CgroupDriver": "systemd", "CpuCfsQuota": True,
            "MemoryLimit": True, "SwapLimit": True, "PidsLimit": True}
    digest = "sha256:" + "f" * 64

    def command(*args):
        calls.append(args)
        if args[0] == "ps":
            return "old" if len(calls) == 1 else ""
        if args[0] == "image":
            return json.dumps({"Id": digest, "Config": {}})
        return json.dumps(info)

    monkeypatch.setattr(guest, "_docker", command)
    with pytest.raises(RuntimeError):
        guest.initialize(tmp_path, "image")
    assert not calls
    volume = Mock()
    volume.is_symlink.return_value = False
    volume.is_mount.return_value = True
    volume.stat.return_value.st_uid = 0
    assert guest.initialize(volume, "image") == digest
    assert calls[1] == ("rm", "--force", "old")
    info["PidsLimit"] = False
    with pytest.raises(RuntimeError):
        guest.initialize(volume, "image")


def test_native_requests_require_the_exact_backend_and_use_worker_protocol(service):
    request = header(kind="run_native")
    with connect(service, request) as (_, stream):
        assert stream.read() == guest.RUNTIME_ERROR + guest.RELEASED
    assert not list(service.sessions.iterdir())
    service.native_factory, service.factory = service.factory, None
    with connect(service, header()) as (_, stream):
        assert stream.read() == guest.RUNTIME_ERROR + guest.RELEASED
    with connect(service, request + b'{"type":"end"}\n') as (client, stream):
        task = service.next_task()
        with task.worker.makefile("rb") as worker:
            assert json.loads(worker.readline()) == json.loads(header())
            assert json.loads(worker.readline()) == {"type": "end"}
        client.sendall(b'{"type":"cancel"}\n')
        assert stream.read() == guest.RELEASED
        assert task.removed


def test_native_and_docker_share_user_and_per_session_reservation(service):
    service.native_factory = service.factory
    with connect(service, header("one", kind="run_native")) as (client, first):
        task = service.next_task()
        with connect(service, header("one")) as (_, stream):
            assert stream.read() == guest.ERROR + guest.RELEASED
        with connect(service, header("two")) as (other, second):
            other_task = service.next_task()
            assert task.path != other_task.path and task.uid != other_task.uid
            client.sendall(b'{"type":"cancel"}\n')
            assert first.read() == guest.RELEASED
            assert task.removed and not other_task.removed
            other.shutdown(socket.SHUT_WR)
            assert second.read() == guest.RELEASED
    with connect(service, header("one")) as (client, stream):
        assert service.next_task().path == task.path
        client.shutdown(socket.SHUT_WR)
        assert stream.read() == guest.RELEASED


@pytest.fixture
def native(tmp_path, monkeypatch):
    monkeypatch.setattr(os, "chown", lambda *args: None, raising=False)
    monkeypatch.setattr(guest, "CGROUP", tmp_path / "mock-cgroup")
    path = tmp_path / "session"
    path.mkdir()
    task = guest.NativeTask(path, 123456, 1800)
    task.group.mkdir(parents=True)
    for key, value in guest.NATIVE_LIMITS.items():
        (task.group / key).write_text(value)
    return task


def test_bwrap_command_is_networkless_and_only_binds_one_workspace(native, tmp_path):
    args = native.command
    assert args[0] == "/usr/bin/systemd-run"
    assert all("docker" not in item for item in args)
    for prop in ("User=123456", "Group=123456", "NoNewPrivileges=yes", "PrivateNetwork=yes",
                 "RestrictAddressFamilies=AF_UNIX AF_NETLINK", "KillMode=control-group",
                 "CPUQuota=100%", "MemoryMax=1536M", "MemorySwapMax=0", "TasksMax=128",
                 f"BindPaths={tmp_path / 'session'}:/run/workspace", "RuntimeMaxSec=1800s"):
        assert "--property=" + prop in args
    bwrap = args[args.index("/usr/bin/bwrap"):]
    for flag in ("--unshare-user", "--disable-userns", "--unshare-pid", "--unshare-net",
                 "--unshare-cgroup", "--unshare-uts", "--unshare-ipc", "--clearenv", "--new-session"):
        assert flag in bwrap
    assert bwrap[bwrap.index("--ro-bind") + 1:bwrap.index("--ro-bind") + 3] == [str(guest.NATIVE_ROOT), "/"]
    assert bwrap.count("--bind") == 1
    assert bwrap[bwrap.index("--bind") + 1:bwrap.index("--bind") + 3] == ["/run/workspace", "/workspace"]
    assert bwrap.count("--tmpfs") == 2 and "/workspace/attachments" in bwrap
    assert bwrap[bwrap.index("TASI_VM_NATIVE_ROOT") + 1] == "1"
    native.mount_skills(tmp_path / "stage")
    assert f"--property=BindReadOnlyPaths={tmp_path / 'stage'}:/run/skills" in native.command
    idx = native.command.index("/run/skills")
    assert native.command[idx - 1:idx + 2] == ["--ro-bind", "/run/skills", "/workspace/.skills"]


def test_native_requires_readiness_and_verified_cgroup_limits(native, monkeypatch):
    def launch(*args, **kwargs):
        kwargs["stdout"].sendall(b"R")
        return Mock()
    monkeypatch.setattr(guest.subprocess, "Popen", launch)
    with native.start():
        pass
    (native.group / "cpu.max").write_text("max 100000")
    with pytest.raises(RuntimeError, match="limits"):
        native.start()
    monkeypatch.setattr(guest.subprocess, "Popen", lambda *args, **kwargs: Mock())
    with pytest.raises(RuntimeError, match="failed to start"):
        native.start()


def test_native_cleanup_requires_unit_and_cgroup_confirmation(native, monkeypatch):
    native.process = Mock()
    native.process.poll.return_value = None
    control = Mock(side_effect=["active", "", "", "", "", "", "active"])
    monkeypatch.setattr(guest, "_control", control)
    events = native.group / "cgroup.events"
    events.write_text("populated 0\n")
    native.remove()
    assert control.call_args_list[1].args == ("stop", native.name)
    native.process.wait.assert_called_once()
    events.write_text("populated 1\n")
    with pytest.raises(RuntimeError, match="populated"):
        native.remove()
    with pytest.raises(RuntimeError, match="still exists"):
        native.remove()


def test_native_spawn_failure_never_retries_as_docker(service):
    task = Mock()
    task.start.side_effect = RuntimeError("unavailable")
    task.remove.side_effect = RuntimeError("not confirmed")
    service.native_factory = Mock(return_value=task)
    service.factory = Mock(side_effect=AssertionError("unexpected Docker"))
    with connect(service, header(kind="run_native")) as (_, stream):
        assert stream.read() == b""
    task.remove.assert_called_once()
    service.factory.assert_not_called()
    assert len(service.active) == 1


def test_native_startup_needs_read_only_root_controller_and_no_orphans(tmp_path, monkeypatch):
    root = tmp_path / "rootfs"
    worker = root / "opt/tasi/src/agent/vm/worker.py"
    worker.parent.mkdir(parents=True)
    worker.write_text("# fake worker")
    mount = MagicMock()
    mount.is_symlink.return_value = False
    mount.is_mount.return_value = True
    mount.stat.return_value.st_uid = 0
    mount.__truediv__.side_effect = root.__truediv__
    monkeypatch.setattr(guest, "NATIVE_ROOT", mount)
    monkeypatch.setattr(guest, "CGROUP", tmp_path)
    monkeypatch.setattr(guest, "_data_mount", lambda path: None)
    monkeypatch.setattr(guest, "_docker", lambda *_: pytest.fail("Unexpected Docker call"))
    monkeypatch.setattr(os, "ST_RDONLY", 1, raising=False)
    flags = Mock(f_flag=0)
    monkeypatch.setattr(os, "statvfs", lambda _: flags, raising=False)
    monkeypatch.setattr(os, "access", lambda *_: True)
    with pytest.raises(RuntimeError, match="read-only"):
        guest.initialize_native(tmp_path)
    flags.f_flag = 1
    controllers = tmp_path / "cgroup.controllers"
    controllers.write_text("cpu memory")
    with pytest.raises(RuntimeError, match="controllers"):
        guest.initialize_native(tmp_path)
    controllers.write_text("cpu memory pids")
    monkeypatch.setattr(guest, "_native_units", Mock(side_effect=["orphan", ""]))
    with pytest.raises(RuntimeError, match="not stopped"):
        guest.initialize_native(tmp_path)
    guest.initialize_native(tmp_path)
