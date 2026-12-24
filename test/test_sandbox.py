from __future__ import annotations

import asyncio
import json
import os
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from pydantic import ValidationError

from src.agent.sandbox import sandbox_service
from src.agent.sandbox import docker_backend, native, service
from src.agent.sandbox.file_tools import SCRIPT
from src.agent.sandbox.models import SandboxSettings
from src.agent.sandbox.service import ExecutionJob


@pytest.fixture
def sandbox(monkeypatch, tmp_path, development_tools):
    from src.common.config import g_config
    values = {}
    db = SimpleNamespace(get=lambda key, default=None: values.get(key, default), set=lambda key, value: values.__setitem__(key, value))
    monkeypatch.setattr(service, "_db", lambda: db)
    monkeypatch.setitem(g_config, "workspace", {"base_path": str(tmp_path)})
    monkeypatch.setitem(g_config, "sandbox", {"mode": "docker"})
    monkeypatch.setattr(sandbox_service, "jobs", {})
    monkeypatch.setattr(sandbox_service, "last_used", {})
    monkeypatch.setattr(sandbox_service, "start_monitor", lambda: None)
    return sandbox_service, values


def test_sandbox_paths_are_user_scoped_and_reject_traversal(sandbox):
    runtime, _ = sandbox
    alice = runtime.workspace("alice")
    bob = runtime.workspace("bob")
    assert alice != bob
    assert runtime.resolve_path("alice", "/workspace/a.txt") == alice / "a.txt"
    for path in ("../config.yaml", bob / "private.txt", alice.parent / "mcps" / "config.json"):
        with pytest.raises(PermissionError):
            runtime.resolve_path("alice", path)


def test_sandbox_rejects_symlink_escape(sandbox, tmp_path):
    runtime, _ = sandbox
    root = runtime.workspace("alice")
    outside = tmp_path / "outside"
    outside.mkdir()
    try:
        (root / "link").symlink_to(outside, target_is_directory=True)
    except OSError:
        pytest.skip("Host does not allow creating symlinks")
    with pytest.raises(PermissionError):
        runtime.resolve_path("alice", "link/secret")


def test_settings_reject_arbitrary_mounts_privilege_and_invalid_modes():
    for payload in ({"mounts": ["/:/host"]}, {"privileged": True}, {"mode": "auto"}, {"image": "hello\nworld"}, {"pids_limit": -1}):
        with pytest.raises(ValidationError):
            SandboxSettings.model_validate(payload)


@pytest.mark.parametrize("system,program", [("Linux", "bwrap"), ("Darwin", "sandbox-exec")])
def test_native_rules_enforce_filesystem_and_network(monkeypatch, tmp_path, system, program):
    monkeypatch.setattr(native.platform, "system", lambda: system)
    monkeypatch.setattr(native.shutil, "which", lambda _: program)
    monkeypatch.setattr(native, "available_library", lambda: "libseccomp.so.2")
    monkeypatch.setattr(native, "read_roots", lambda: [])
    argv, env = native.build_command(["python", "job.py"], tmp_path, tmp_path, False)
    assert argv[0] == program
    assert "PYTHONPATH" not in env and "OPENAI_API_KEY" not in env
    assert env["HOME"].startswith(str(tmp_path))
    if system == "Linux":
        assert "--unshare-net" in argv and "--unshare-pid" in argv
        assert "--disable-userns" in argv and "--clearenv" in argv
        assert "--bind" in argv and "/run" in argv
    else:
        profile = argv[2]
        assert "(deny default)" in profile
        assert "(allow file-write*" in profile
        assert "(allow network*)" not in profile


def test_native_windows_is_rejected_without_host_fallback(monkeypatch, tmp_path):
    monkeypatch.setattr(native.platform, "system", lambda: "Windows")
    with pytest.raises(RuntimeError, match="Native Windows"):
        native.build_command(["echo", "no"], tmp_path, tmp_path, False)


def test_native_environment_does_not_leak_host_secrets(monkeypatch, tmp_path):
    monkeypatch.setenv("OPENAI_API_KEY", "secret")
    monkeypatch.setenv("LD_PRELOAD", "/evil/library.so")
    monkeypatch.setenv("PYTHONSTARTUP", "/evil/startup.py")
    env = native.environment(tmp_path)
    assert not {"OPENAI_API_KEY", "LD_PRELOAD", "PYTHONSTARTUP", "PYTHONPATH"} & env.keys()


def test_docker_creation_has_only_owned_mount_and_resource_limits(monkeypatch, sandbox):
    runtime, _ = sandbox
    workspace = runtime.workspace("alice")
    container = Mock(id="managed")
    container.exec_run.return_value = SimpleNamespace(exit_code=0)
    image = SimpleNamespace(id="sha256:test", attrs={"Os": "linux", "Config": {"Env": ["PATH=/usr/local/bin:/bin"]}})
    api = Mock()
    api.containers.list.return_value = []
    api.images.get.return_value = image
    api.containers.run.return_value = container
    monkeypatch.delenv("TASI_SANDBOX_HOST_WORKSPACE_BASE", raising=False)
    docker_backend.ensure_container(api, "alice", workspace, SandboxSettings(mode="docker"))
    kwargs = api.containers.run.call_args.kwargs
    assert kwargs["read_only"] is True
    assert kwargs["cap_drop"] == ["ALL"]
    assert kwargs["security_opt"] == ["no-new-privileges:true"]
    assert kwargs["network_mode"] == "none"
    assert kwargs["mem_limit"] == "512m" and kwargs["pids_limit"] == 128
    assert len(kwargs["mounts"]) == 1
    assert Path(kwargs["mounts"][0]["Source"]).resolve() == workspace
    assert kwargs["mounts"][0]["Target"] == "/workspace"
    assert not {"OPENAI_API_KEY", "PYTHONPATH"} & kwargs["environment"].keys()
    assert kwargs["labels"][docker_backend.OWNER] == "alice"


def test_docker_management_rejects_foreign_containers():
    api = Mock()
    api.containers.get.return_value = SimpleNamespace(labels={})
    with pytest.raises(ValueError, match="Only TASI"):
        docker_backend.managed_container(api, "production-database")


def test_docker_upgrade_keeps_session_files_and_retires_only_stopped_instances(sandbox, monkeypatch):
    from src.agent.sandbox.context import SandboxContext

    runtime, _ = sandbox
    monkeypatch.delenv("TASI_SANDBOX_HOST_WORKSPACE_BASE", raising=False)
    api = Mock()
    api.images.get.return_value = SimpleNamespace(id="sha256:test", attrs={})
    api.containers.run.return_value.exec_run.return_value.exit_code = 0
    legacy = []
    notes = []
    for session in ("one", "two"):
        context = SandboxContext("alice", session_id=session)
        workspace = runtime.workspace("alice", context)
        note = workspace / "note.txt"
        note.write_text(session)
        notes.append(note)
        key = docker_backend.workspace_id(workspace)
        old = Mock(status="exited", labels={
            docker_backend.OWNER: "alice", docker_backend.DEPLOYMENT: docker_backend.deployment_id(),
            docker_backend.MANAGED: "1", "tasi.sandbox.workspace": key, "tasi.sandbox.scope": "conversation",
        }, attrs={"HostConfig": {"ReadonlyRootfs": True},
                  "Mounts": [{"Type": "bind", "Destination": "/workspace", "Source": str(workspace)}]})
        old.name = f"tasi-sandbox-{docker_backend.deployment_id()}-{key}"
        legacy.append(old)
    api.containers.list.return_value = legacy
    legacy[0].status = "running"
    with pytest.raises(ValueError, match="Stop"):
        docker_backend.ensure_container(api, "alice", workspace, runtime.settings(), context)
    api.containers.run.assert_not_called()
    legacy[0].status = "exited"
    api.containers.run.side_effect = RuntimeError("engine unavailable")
    with pytest.raises(RuntimeError, match="unavailable"):
        docker_backend.ensure_container(api, "alice", workspace, runtime.settings(), context)
    for old in legacy:
        old.remove.assert_not_called()
    api.containers.run.side_effect = None
    docker_backend.ensure_container(api, "alice", workspace, runtime.settings(), context)
    assert api.containers.run.call_args.kwargs["name"] == docker_backend.container_name("alice")
    for old in legacy:
        old.remove.assert_called_once_with()
    assert [note.read_text() for note in notes] == ["one", "two"]


def test_late_stop_does_not_terminate_next_command_in_shared_container(sandbox):
    runtime, _ = sandbox
    job = ExecutionJob("finished", "alice", "docker", 64)
    job.container = Mock()
    job.execution_done.set()
    runtime._terminate(job)
    job.container.stop.assert_not_called()


def test_background_jobs_are_not_visible_or_cancellable_by_other_users(sandbox):
    runtime, _ = sandbox
    job = ExecutionJob("sbx-owned", "alice", "docker", 64)
    runtime.jobs[job.id] = job
    for function in (runtime.get_job, runtime.cancel):
        with pytest.raises(ValueError, match="not found"):
            function("bob", job.id)


def test_output_is_bounded_and_requests_termination():
    job = ExecutionJob("sbx-limit", "alice", "docker", 8)
    job.append(b"123456", b"ABCDEFG")
    assert len(job.stdout) + len(job.stderr) == 8
    assert job.cancel_requested.is_set()
    assert "limit" in job.error


def test_background_output_is_incremental_and_owner_scoped(sandbox):
    runtime, _ = sandbox
    job = ExecutionJob("sbx-incremental", "alice", "docker", 1024)
    runtime.jobs[job.id] = job
    job.append("你好".encode())
    assert runtime.read_job("alice", job.id)["stdout"] == "你好"
    assert runtime.read_job("alice", job.id)["stdout"] == ""
    job.append(b"new line\n")
    assert runtime.read_job("alice", job.id)["stdout"] == "new line\n"
    with pytest.raises(ValueError):
        runtime.read_job("bob", job.id)


def test_linux_seccomp_missing_fails_closed(monkeypatch):
    from src.agent.sandbox import seccomp
    monkeypatch.setattr(seccomp.platform, "system", lambda: "Linux")
    monkeypatch.setattr(seccomp, "available_library", lambda: None)
    with pytest.raises(RuntimeError, match="libseccomp"):
        with seccomp.process_filter():
            pytest.fail("Missing syscall filter must not be ignored")


def test_same_user_different_deployments_do_not_share_docker_namespace(monkeypatch, tmp_path):
    from src.common.config import g_config
    monkeypatch.delenv("TASI_SANDBOX_HOST_WORKSPACE_BASE", raising=False)
    monkeypatch.setitem(g_config, "workspace", {"base_path": str(tmp_path / "first")})
    first = docker_backend.container_filter("alice")
    monkeypatch.setitem(g_config, "workspace", {"base_path": str(tmp_path / "second")})
    assert first != docker_backend.container_filter("alice")


@pytest.mark.parametrize("tool_kind", ["python", "shell"])
def test_tools_fail_closed_when_backend_is_unavailable(sandbox, monkeypatch, tool_kind):
    from src.agent.tools.code_tool import CodeTool
    from src.agent.tools.shell_tool import ShellTool
    runtime, _ = sandbox
    def unavailable(*args, **kwargs):
        raise RuntimeError("Docker daemon unavailable")
    monkeypatch.setattr(runtime, "run", unavailable)
    # A fallback into the old host runner would fail the test.
    monkeypatch.setattr(subprocess, "run", lambda *a, **k: pytest.fail("host execution attempted"))
    tool = CodeTool(user_id="alice") if tool_kind == "python" else ShellTool(user_id="alice")
    result = asyncio.run(tool.execute("print('hello')" if tool_kind == "python" else "echo hello"))
    assert not result.success
    assert "Docker daemon unavailable" in result.error


def test_file_tools_dispatch_inside_sandbox_instead_of_writing_on_host(sandbox, monkeypatch):
    from src.agent.tools.file_tools import WriteFileTool
    runtime, _ = sandbox
    captured = []
    def run(user_id, command, cwd, *args):
        captured.append((user_id, command, cwd))
        return {"returncode": 0, "stdout": json.dumps({"content": "Wrote new.txt"}), "stderr": "", "error": ""}
    monkeypatch.setattr(runtime, "run", run)
    result = asyncio.run(WriteFileTool(user_id="alice").execute("new.txt", "payload"))
    assert result.success and captured[0][0] == "alice"
    assert "'operation'" in captured[0][1][2]
    assert not (runtime.workspace("alice") / "new.txt").exists()


def test_file_worker_write_read_edit_and_traversal(tmp_path):
    def run(operation, path, **payload):
        return subprocess.run([sys.executable, "-c", SCRIPT, json.dumps({"operation": operation, "path": path, **payload})],
                              cwd=tmp_path, capture_output=True, text=True)
    assert run("write", "nested/a.txt", content="before").returncode == 0
    assert json.loads(run("read", "nested/a.txt").stdout)["content"] == "before"
    assert run("edit", "nested/a.txt", old_text="before", new_text="after").returncode == 0
    assert (tmp_path / "nested" / "a.txt").read_text() == "after"
    assert run("write", "../outside.txt", content="blocked").returncode != 0
    assert not (tmp_path.parent / "outside.txt").exists()


def test_docker_exec_uses_container_paths_and_bounded_streams(sandbox, monkeypatch):
    runtime, _ = sandbox
    api = Mock()
    api.api.exec_create.return_value = {"Id": "exec-id"}
    api.api.exec_start.return_value = iter([(b"hello", None), (None, b"note")])
    api.api.exec_inspect.return_value = {"ExitCode": 0}
    container = Mock(id="sandbox-container")
    monkeypatch.setattr(docker_backend, "client", lambda: api)
    monkeypatch.setattr(docker_backend, "ensure_container", lambda *args: container)
    root = runtime.workspace("alice")
    job = ExecutionJob("sbx-run", "alice", "docker", 1024)
    runtime._execute(job, ["python", str(root / "test.py")], root, root, 10, runtime.settings())
    assert job.returncode == 0 and job.done.is_set()
    assert job.snapshot()["stdout"] == "hello"
    assert api.api.exec_create.call_args.args[1] == ["python", "/workspace/test.py"]
    assert api.api.exec_create.call_args.kwargs["workdir"] == "/workspace"


def test_cancel_stops_container_and_all_its_children(sandbox):
    runtime, _ = sandbox
    container = Mock()
    job = ExecutionJob("sbx-cancel", "alice", "docker", 1024, container=container)
    runtime.jobs[job.id] = job
    runtime.cancel("alice", job.id)
    container.stop.assert_called_once_with(timeout=1)
    assert job.cancel_requested.is_set()


def test_local_mcp_cannot_run_outside_sandbox(sandbox):
    from src.agent.tools.mcp_tool import McpClient
    client = McpClient()
    with pytest.raises(PermissionError, match="Local stdio"):
        asyncio.run(client.connect("local", {"command": "python", "args": ["server.py"]}))


@pytest.mark.skipif(sys.platform not in {"linux", "darwin"}, reason="Native isolation requires Linux/macOS")
def test_native_kernel_boundary_blocks_host_write_and_socket(monkeypatch, tmp_path):
    from src.agent.sandbox.seccomp import process_filter
    if not native.availability()["available"]:
        pytest.skip("Native sandbox launcher not installed")
    workspace = tmp_path / "execution"
    workspace.mkdir()
    outside = tmp_path / "host-only.txt"
    def execute(code, *args):
        with process_filter() as filter_fd:
            argv, env = native.build_command([sys.executable, "-c", code, *args], workspace, workspace, False, filter_fd)
            return subprocess.run(argv, env=env, capture_output=True, timeout=10,
                                  pass_fds=(filter_fd,) if filter_fd is not None else ())
    result = execute("import pathlib,sys; pathlib.Path(sys.argv[1]).write_text('escape')", str(outside))
    assert result.returncode != 0
    assert not outside.exists()
    # First prove the launcher can actually run Python (a broken launcher is not
    # evidence of isolation), then prove direct network access is rejected.
    ready = execute("print('native-ok')")
    assert ready.returncode == 0, ready.stderr.decode(errors="replace")
    assert execute("import socket; socket.create_connection(('1.1.1.1',443),timeout=1)").returncode != 0
    if sys.platform == "linux":
        assert execute("import socket; socket.socket(socket.AF_UNIX)").returncode != 0


@pytest.mark.skipif(os.getenv("TASI_RUN_DOCKER_SANDBOX_TESTS") != "1", reason="Enable only with a local Docker engine and prebuilt sandbox image")
def test_real_docker_workspace_and_readonly_root(sandbox):
    runtime, values = sandbox
    settings = SandboxSettings(mode="docker", image=os.getenv("TASI_TEST_SANDBOX_IMAGE", "tasi-sandbox:latest"))
    values[service.SETTINGS_KEY] = settings.model_dump()
    try:
        ready = runtime.run("integration", ["python", "-c", "from pathlib import Path; Path('proof.txt').write_text('inside'); print('ready')"])
        assert ready["returncode"] == 0 and not ready["error"], ready
        assert (runtime.workspace("integration") / "proof.txt").read_text() == "inside"
        denied = runtime.run("integration", ["python", "-c", "from pathlib import Path; Path('/etc/tasi-escape').write_text('blocked')"])
        assert denied["returncode"] != 0
    finally:
        for container in runtime.instances():
            runtime.instance_action(container["id"], "remove")
