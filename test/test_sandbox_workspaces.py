"""Execution admission and file lifecycle tests; fake execution is not an isolation test."""
import json
import os
from pathlib import Path
import subprocess
import sys
import threading
import time
from types import SimpleNamespace

import pytest

from src.agent.sandbox.context import agent_execution, current_context, SandboxContext
from src.agent.sandbox.files import WorkspaceFiles, attachment_path, open_file, put_missing
from src.agent.sandbox.models import SandboxSettings
from src.agent.sandbox.queue import ExecutionQueue
from src.agent.sandbox.service import ExecutionJob, SandboxService


@pytest.fixture
def runtime(monkeypatch, tmp_path, development_tools):
    from src.common.config import g_config
    from src.agent.sandbox import service
    values = {}
    monkeypatch.setattr(service, "_db", lambda: SimpleNamespace(get=lambda k, default=None: values.get(k, default), set=lambda k, v: values.__setitem__(k, v)))
    monkeypatch.setitem(g_config, "workspace", {"base_path": str(tmp_path / "workspace")})
    monkeypatch.setitem(g_config, "sandbox", {"mode": "docker", "max_concurrent_jobs": 2})
    result = SandboxService()
    monkeypatch.setattr(result, "start_monitor", lambda: None)
    yield result
    result.shutdown()
    for job in list(result.jobs.values()):
        job.done.wait(4)
    if result.dispatcher:
        result.dispatcher.join(3)


def agent(session="chat-1", name="analyst", scope=None, user="alice"):
    return SimpleNamespace(user_id=user, session_id=session, name=name,
                           args={"sandbox_workspace_scope": scope} if scope else {})


def test_admin_policy_overrides_old_agent_modes_and_workspace_scopes(runtime, monkeypatch):
    from src.agent.sandbox import native

    policy = SandboxSettings.model_validate({"mode": "docker", "agent_backends": ["native"]})
    assert "agent_backends" not in policy.model_dump()
    monkeypatch.setattr(runtime, "settings", lambda: policy)
    monkeypatch.setattr(native, "availability", lambda: {"available": True})
    backends = []

    def execute(job, command, workspace, cwd, timeout, settings):
        backends.append(settings.mode)
        job.returncode = 0

    monkeypatch.setattr(runtime, "_execute", execute)
    actor = agent(scope="user")
    for legacy, global_mode in [("native", "docker"), ("disabled", "docker"), ("docker", "native")]:
        actor._sandbox_mode = legacy
        policy.mode = global_mode
        with agent_execution(actor):
            assert "conversation" in runtime.workspace("alice").parts
            job = runtime.start("alice", ["command"])
        assert job.done.wait(3) and job.snapshot()["status"] == "completed"
    assert backends == ["docker", "docker", "native"]
    policy.mode = "disabled"
    with agent_execution(actor), pytest.raises(RuntimeError, match="disabled"):
        runtime.start("alice", ["command"])


@pytest.mark.parametrize("scope,shared", [("user", True), ("agent-user", True), ("conversation", False), ("temporary", False)])
def test_workspace_scope_and_identity(runtime, scope, shared, monkeypatch):
    monkeypatch.setattr(runtime, "settings", lambda: SandboxSettings(mode="docker", workspace_scope=scope))
    with agent_execution(agent("one")):
        first = runtime.workspace("alice")
    with agent_execution(agent("two")):
        second = runtime.workspace("alice")
    assert (first == second) == shared
    with agent_execution(agent("one", name="another")):
        other_agent = runtime.workspace("alice")
    assert (first == other_agent) == (scope in {"user", "conversation"})
    with agent_execution(agent("one", user="bob")):
        assert runtime.workspace("bob") != first


def test_default_is_conversation_and_context_cannot_change_owner(runtime):
    with agent_execution(agent("one")):
        one = runtime.workspace("alice")
        assert "conversation" in one.parts
        with pytest.raises(PermissionError):
            runtime.workspace("bob")
        with pytest.raises(PermissionError):
            runtime.resolve_path("alice", "../../other")
    with agent_execution(agent("two")):
        assert runtime.workspace("alice") != one
    assert current_context.get() is None


def test_agent_tool_dispatch_binds_the_trusted_conversation(runtime, monkeypatch):
    from src.agent import sandbox as package
    from src.agent.sandbox import service
    from src.agent.loop_agent import LoopAgent
    from src.agent.tools.base_tool import ToolResult
    monkeypatch.setattr(package, "sandbox_service", runtime)
    monkeypatch.setattr(service, "sandbox_service", runtime)
    async def execute(**kwargs):
        return ToolResult(success=True, content=str(runtime.workspace("alice")))
    tool = SimpleNamespace(name="capture", execute=execute)
    instance = object.__new__(LoopAgent)
    instance.user_id, instance.session_id, instance.name, instance.args = "alice", "trusted-chat", "analyst", {}
    instance.tools = [tool]
    result = instance._execute_tool({"function": {"name": "capture", "arguments": "{}"}})
    assert result.success, result
    with agent_execution(agent("trusted-chat")):
        assert result.content == str(runtime.workspace("alice"))
    assert current_context.get() is None


def test_admission_serializes_workspace_without_blocking_other_users(runtime, monkeypatch):
    first_started, release, other_started = threading.Event(), threading.Event(), threading.Event()
    order = []
    def execute(job, command, *args):
        order.append(command[0])
        if command[0] == "first":
            first_started.set()
            release.wait(4)
        elif command[0] == "other":
            other_started.set()
        job.returncode = 0
    monkeypatch.setattr(runtime, "_execute", execute)
    first = runtime.start("alice", ["first"])
    assert first_started.wait(3)
    second = runtime.start("alice", ["second"])
    other = runtime.start("bob", ["other"])
    try:
        assert other_started.wait(3)
        assert "second" not in order
        assert other.done.wait(3)
    finally:
        release.set()
    assert first.done.wait(3) and second.done.wait(3)
    assert order.index("second") > order.index("first")
    assert all(job.snapshot()["status"] == "completed" for job in (first, second, other))


def test_queue_capacity_cancel_and_cross_service_read(runtime, monkeypatch):
    monkeypatch.setattr(runtime, "settings", lambda: SandboxSettings(mode="docker", max_concurrent_jobs=1, max_pending_jobs=2))
    entered, release = threading.Event(), threading.Event()
    def execute(job, *args):
        entered.set()
        release.wait(4)
        job.returncode = 0
    monkeypatch.setattr(runtime, "_execute", execute)
    running = runtime.start("alice", ["first"])
    assert entered.wait(3)
    queued = runtime.start("alice", ["second"])
    with pytest.raises(RuntimeError, match="queue is full"):
        runtime.start("bob", ["third"])
    reader = SandboxService()
    with pytest.raises(ValueError):
        reader.read_job("bob", queued.id)
    reader.cancel("alice", queued.id)
    assert queued.done.wait(3)
    assert reader.read_job("alice", queued.id)["status"] == "cancelled"
    release.set()
    assert running.done.wait(3)


def test_queue_limit_applies_across_processes(runtime):
    queue = runtime.execution_queue()
    settings = SandboxSettings(mode="docker", max_concurrent_jobs=1)
    root = runtime.workspace("alice")
    one = ExecutionJob("one", "alice", "docker", 1024)
    two = ExecutionJob("two", "bob", "docker", 1024)
    queue.enqueue(one, root, "owner-one", settings)
    queue.enqueue(two, runtime.workspace("bob"), "owner-two", settings)
    assert queue.claim_next("owner-one", settings) == "one"
    program = "from pathlib import Path; from src.agent.sandbox.queue import ExecutionQueue; from src.agent.sandbox.models import SandboxSettings; import sys; print(ExecutionQueue(Path(sys.argv[1])).claim_next('owner-two',SandboxSettings(mode='docker',max_concurrent_jobs=1)))"
    result = subprocess.run([sys.executable, "-c", program, str(queue.path)], capture_output=True, text=True, timeout=15)
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == "None"
    one.status = "completed"
    one.returncode = 0
    queue.update(one, finished=True)
    result = subprocess.run([sys.executable, "-c", program, str(queue.path)], capture_output=True, text=True, timeout=15)
    assert result.returncode == 0 and result.stdout.strip() == "two"
    two.status = "completed"
    queue.update(two, finished=True)


def test_per_user_concurrency_allows_other_users_to_run(runtime):
    queue = runtime.execution_queue()
    settings = SandboxSettings(mode="docker", max_concurrent_jobs=2, max_concurrent_per_user=1)
    jobs = [ExecutionJob(name, user, "docker", 1024) for name, user in (("alice-1", "alice"), ("alice-2", "alice"), ("bob-1", "bob"))]
    for job in jobs:
        queue.enqueue(job, runtime.workspace(job.user_id) / job.id, "worker", settings)
    assert queue.claim_next("worker", settings) == "alice-1"
    assert queue.claim_next("worker", settings) == "bob-1"
    assert queue.claim_next("worker", settings) is None
    jobs[0].status = "completed"
    queue.update(jobs[0], finished=True)
    assert queue.claim_next("worker", settings) == "alice-2"
    for job in jobs[1:]:
        job.status = "completed"
        queue.update(job, finished=True)


def test_running_cancellation_can_be_requested_by_another_process_service(runtime, monkeypatch):
    entered = threading.Event()
    def execute(job, *args):
        entered.set()
        assert job.cancel_requested.wait(3)
        job.returncode = 1
    monkeypatch.setattr(runtime, "_execute", execute)
    job = runtime.start("alice", ["wait"])
    assert entered.wait(3)
    SandboxService().cancel("alice", job.id)
    assert job.done.wait(3)
    assert job.snapshot()["status"] == "cancelled"


def test_expired_queue_wait_never_executes_command(runtime, monkeypatch):
    monkeypatch.setattr(runtime, "settings", lambda: SandboxSettings(mode="docker", max_concurrent_jobs=1, queue_timeout_seconds=1))
    entered, release = threading.Event(), threading.Event()
    def execute(job, command, *args):
        assert command == ["first"]
        entered.set()
        release.wait(4)
        job.returncode = 0
    monkeypatch.setattr(runtime, "_execute", execute)
    first = runtime.start("alice", ["first"])
    assert entered.wait(3)
    second = runtime.start("alice", ["second"])
    try:
        assert second.done.wait(3)
        assert second.snapshot()["status"] == "failed"
        assert "queue wait timed out" in second.error
    finally:
        release.set()
    assert first.done.wait(3)


def test_attachment_output_and_next_run_restore(runtime, monkeypatch, tmp_path):
    monkeypatch.setattr(runtime, "settings", lambda: SandboxSettings(mode="docker", workspace_scope="temporary"))
    from src.common import data_base
    from src.common.session_store import append_session_message
    original = tmp_path / "uploaded.csv"
    original.write_text("sales\n10\n20\n", encoding="utf-8")
    info = {"doc_name": "sales.csv", "doc_store_mode": "local", "doc_location": str(original), "size": original.stat().st_size}
    monkeypatch.setattr(data_base, "database_client", SimpleNamespace(hget=lambda collection, key: info if collection == "documents_alice" and key == "doc-1" else None))
    append_session_message(user_id="alice", session_id="chat-1", role="user", content="make report",
                           extra={"attachments": [{"doc_id": "doc-1", "filename": "sales.csv"}]})
    def execute(job, command, workspace, cwd, *args):
        output = workspace / "report.txt"
        if command[0] == "create":
            source = workspace / attachment_path("doc-1", "sales.csv")
            output.write_text(source.read_text() + "total=30")
        else:
            assert output.read_text().endswith("total=30")
            output.write_text("updated")
        job.returncode = 0
    monkeypatch.setattr(runtime, "_execute", execute)
    with agent_execution(agent()):
        first_root = runtime.workspace("alice")
        result = runtime.run("alice", ["create"])
    assert result["status"] == "completed", result
    assert len(result["artifacts"]) == 1
    artifact = result["artifacts"][0]
    assert artifact["filename"] == "report.txt" and artifact["size_bytes"] > 0
    saved = first_root.parents[2] / artifact["path"]
    assert saved.read_text().endswith("total=30")
    with agent_execution(agent()):
        assert runtime.workspace("alice") != first_root
        result = runtime.run("alice", ["update"])
    assert result["status"] == "completed", result
    assert result["artifacts"][0]["sha256"] != artifact["sha256"]
    assert saved.read_text().endswith("total=30")  # Prior download is immutable.
    assert len(runtime.artifacts("alice", "chat-1")) == 2
    assert runtime.artifacts("alice", "another-chat") == []
    assert runtime.artifacts("bob", "chat-1") == []


def test_missing_attachment_fails_before_execution(runtime, monkeypatch):
    from src.agent.sandbox import files
    from src.common import data_base
    monkeypatch.setattr(files, "session_documents", lambda *a: [("missing", "data.csv")])
    monkeypatch.setattr(data_base, "database_client", SimpleNamespace(hget=lambda *a: None))
    monkeypatch.setattr(runtime, "_execute", lambda *a: pytest.fail("must not execute with missing files"))
    with agent_execution(agent()):
        result = runtime.run("alice", ["unused"])
    assert result["status"] == "failed" and "upload it again" in result["error"]


def test_s3_import_is_bounded_and_does_not_replace_working_edits(runtime, monkeypatch):
    from src.agent.sandbox import files
    from src.common import data_base, s3
    from io import BytesIO
    body = BytesIO(b"original")
    reads = []
    def read_object(**kwargs):
        reads.append(kwargs)
        return {"Body": body}
    monkeypatch.setattr(files, "session_documents", lambda *a: [("doc", "data.txt")])
    monkeypatch.setattr(data_base, "database_client", SimpleNamespace(hget=lambda *a: {"doc_name": "data.txt", "doc_store_mode": "s3", "doc_location": "bucket/data.txt"}))
    monkeypatch.setattr(s3, "S3Conn", lambda: SimpleNamespace(conn=SimpleNamespace(get_object=read_object)))
    registry = WorkspaceFiles(runtime.execution_queue())
    context = SandboxContext("alice", "chat-1")
    root = runtime.workspace("alice")
    registry.prepare(context, root, 32)
    target = root / attachment_path("doc", "data.txt")
    assert target.read_bytes() == b"original" and body.closed
    target.write_text("user-edited")
    registry.prepare(context, root, 32)
    assert target.read_text() == "user-edited" and len(reads) == 1
    with pytest.raises(ValueError, match="limit"):
        registry.prepare(context, root, 4)


def test_dead_owner_is_interrupted_without_replaying_command(runtime, monkeypatch):
    from src.agent.sandbox import service
    queue = runtime.execution_queue()
    job = ExecutionJob("abandoned", "alice", "native", 1024)
    queue.enqueue(job, runtime.workspace("alice"), "dead-owner", SandboxSettings(mode="native"))
    monkeypatch.setattr(service, "process_alive", lambda pid: False)
    runtime.recover_queue(queue)
    assert runtime.read_job("alice", job.id)["status"] == "interrupted"


def test_transfer_rejects_traversal_and_runtime_files(runtime):
    root = runtime.workspace("alice")
    with pytest.raises(ValueError):
        put_missing(root, "../outside.txt", b"escape")
    put_missing(root, "nested/normal.txt", b"content")
    assert WorkspaceFiles.scan(root, 1024) == {"nested/normal.txt": __import__("hashlib").sha256(b"content").hexdigest()}
    (root / ".venv").mkdir()
    (root / ".venv" / "secret").write_text("ignored")
    assert ".venv/secret" not in WorkspaceFiles.scan(root, 1024)
    put_missing(root, "deps/demo.py", b"package")
    assert "deps/demo.py" not in WorkspaceFiles.scan(root, 1024)


def test_snapshot_pauses_only_the_workspace_being_saved(runtime):
    queue = runtime.execution_queue()
    settings = SandboxSettings(mode="docker")
    workspace = runtime.workspace("alice")
    job = ExecutionJob("after-snapshot", "alice", "docker", 1024)
    with queue.reserve_snapshot(workspace):
        with pytest.raises(ValueError, match="in use"), queue.reserve_snapshot(workspace):
            pytest.fail("Only one snapshot can own a workspace")
        queue.enqueue(job, workspace, "test", settings)
        other = ExecutionJob("other-workspace", "bob", "docker", 1024)
        queue.enqueue(other, runtime.workspace("bob"), "test", settings)
        assert queue.claim_next("test", settings) == other.id
        assert queue.claim_next("test", settings) is None
    assert queue.claim_next("test", settings) == job.id
    with pytest.raises(ValueError, match="in use"), queue.reserve_snapshot(workspace):
        pytest.fail("A running workspace cannot be saved")


def test_transfer_rejects_hardlinks(runtime, tmp_path):
    root = runtime.workspace("alice")
    target = tmp_path / "outside.txt"
    target.write_text("private")
    try:
        os.link(target, root / "linked.txt")
    except PermissionError:
        pytest.skip("Host security policy does not permit creating hard links")
    with pytest.raises(ValueError, match="hard links"):
        open_file(root, "linked.txt")
    assert "linked.txt" not in WorkspaceFiles.scan(root, 1024)


def test_temporary_cleanup_keeps_persistent_and_busy_workspaces(runtime, monkeypatch):
    monkeypatch.setattr(runtime, "settings", lambda: SandboxSettings(mode="native", workspace_scope="temporary"))
    with agent_execution(agent()) as context:
        temporary = runtime.workspace("alice")
        job = ExecutionJob("cleanup", "alice", "native", 1024, context=context)
    persistent = runtime.workspace("alice")
    queue = runtime.execution_queue()
    settings = SandboxSettings(mode="native", workspace_scope="temporary", idle_minutes=1)
    queue.enqueue(job, temporary, "owner", settings)
    with queue.connect() as db:
        db.execute("UPDATE workspaces SET last_used=0")
    runtime.cleanup_temporary(settings)
    assert temporary.exists()
    job.status = "completed"
    queue.update(job, finished=True)
    with queue.connect() as db:
        db.execute("UPDATE workspaces SET last_used=0")
    runtime.cleanup_temporary(settings)
    assert not temporary.exists() and persistent.exists()


@pytest.mark.skipif(os.getenv("TASI_RUN_DOCKER_SANDBOX_TESTS") != "1", reason="Requires an opted-in local Docker engine and sandbox image")
def test_docker_attachment_and_artifact_restore_end_to_end(runtime, monkeypatch, tmp_path):
    from src.common import data_base
    from src.common.config import g_config
    from src.agent.sandbox import files
    g_config["sandbox"]["workspace_scope"] = "temporary"
    g_config["sandbox"]["image"] = os.getenv("TASI_TEST_SANDBOX_IMAGE", "tasi-sandbox:latest")
    original = tmp_path / "input.csv"
    original.write_text("value\n10\n20\n")
    monkeypatch.setattr(files, "session_documents", lambda *a: [("input", "input.csv")])
    monkeypatch.setattr(data_base, "database_client", SimpleNamespace(hget=lambda *a: {
        "doc_name": "input.csv", "doc_store_mode": "local", "doc_location": str(original)}))
    try:
        with agent_execution(agent()):
            source = attachment_path("input", "input.csv")
            result = runtime.run("alice", ["python", "-c", f"from pathlib import Path; Path('result.csv').write_text(Path({source!r}).read_text()+'30\\n')"])
        assert result["status"] == "completed", result
        assert [item["filename"] for item in result["artifacts"]] == ["result.csv"]
        with agent_execution(agent()):
            result = runtime.run("alice", ["python", "-c", "from pathlib import Path; assert Path('result.csv').read_text().endswith('30\\n'); Path('result.csv').write_text('updated\\n')"])
        assert result["status"] == "completed", result
        assert result["artifacts"][0]["filename"] == "result.csv"
    finally:
        for item in runtime.instances():
            runtime.instance_action(item["id"], "remove")
