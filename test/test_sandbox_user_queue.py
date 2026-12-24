"""Admission and management of one shared Docker instance per user."""
import os
import sqlite3
import subprocess
import sys
import time
from contextlib import closing
from itertools import count

import pytest

from src.agent.sandbox.context import SandboxContext
from src.agent.sandbox.models import SandboxSettings
from src.agent.sandbox.queue import ExecutionQueue
from src.agent.sandbox.service import ExecutionJob


_order = count()


@pytest.fixture
def queue(tmp_path):
    return ExecutionQueue(tmp_path / "executions.sqlite3")


def enqueue(queue, user, session, *, owner="api", mode="docker", workspace=None, scope="conversation"):
    context = SandboxContext(user, session_id=session, scope=scope)
    job = ExecutionJob(session, user, mode, 1024, created=next(_order), context=context)
    queue.enqueue(job, workspace or queue.path.parent / session, owner, SandboxSettings(mode=mode))
    return job


def finish(queue, job):
    job.status = "completed"
    job.returncode = 0
    queue.update(job, finished=True)


def test_docker_owner_is_serialized_across_processes_and_conversations(queue):
    policy = SandboxSettings(mode="docker", max_concurrent_per_user=4)
    first = enqueue(queue, "alice", "first")
    second = enqueue(queue, "alice", "second", owner="worker")
    other = enqueue(queue, "bob", "other", owner="worker")
    assert queue.claim_next("api", policy) == first.id
    program = """
import sys
from pathlib import Path
from src.agent.sandbox.models import SandboxSettings
from src.agent.sandbox.queue import ExecutionQueue

queue = ExecutionQueue(Path(sys.argv[1]))
policy = SandboxSettings(mode="docker", max_concurrent_per_user=4)
print(queue.claim_next("worker", policy))
print(queue.claim_next("worker", policy))
"""
    result = subprocess.run([sys.executable, "-c", program, str(queue.path)], capture_output=True,
                            text=True, timeout=20, check=True)
    assert result.stdout.strip().splitlines() == [other.id, "None"]
    assert queue.get("alice", second.id)["status"] == "queued"
    finish(queue, first)
    assert queue.claim_next("worker", policy) == second.id


def test_mixed_backends_keep_workspace_and_per_user_limits(queue):
    policy = SandboxSettings(mode="docker", max_concurrent_per_user=2)
    shared = queue.path.parent / "shared"
    first = enqueue(queue, "alice", "docker", workspace=shared)
    same_path = enqueue(queue, "alice", "native-shared", mode="native", workspace=shared)
    separate = enqueue(queue, "alice", "native-other", mode="native")
    third = enqueue(queue, "alice", "native-third", mode="native")
    assert queue.claim_next("api", policy) == first.id
    assert queue.claim_next("api", policy) == separate.id
    assert queue.claim_next("api", policy) is None
    finish(queue, first)
    assert queue.claim_next("api", policy) == same_path.id
    assert queue.claim_next("api", policy) is None
    finish(queue, separate)
    assert queue.claim_next("api", policy) == third.id


def test_user_snapshot_excludes_both_queued_and_running_docker_tasks(queue):
    policy = SandboxSettings(mode="docker")
    admin_workspace = queue.path.parent / "management"
    worker = ExecutionQueue(queue.path)
    job = enqueue(worker, "alice", "chat")
    with pytest.raises(ValueError, match="in use"), queue.reserve_snapshot(admin_workspace, user_id="alice"):
        pytest.fail("Snapshot started while another conversation was waiting")
    assert worker.claim_next("api", policy) == job.id
    with pytest.raises(ValueError, match="in use"), queue.reserve_snapshot(admin_workspace, user_id="alice"):
        pytest.fail("Snapshot started while another conversation was running")
    finish(worker, job)
    native = enqueue(worker, "alice", "native", mode="native")
    assert worker.claim_next("api", policy) == native.id
    with queue.reserve_snapshot(admin_workspace, user_id="alice"):
        with pytest.raises(ValueError, match="in use"), worker.reserve_snapshot(admin_workspace):
            pytest.fail("The reserved workspace must remain exclusive")
        with pytest.raises(ValueError, match="in use"), worker.reserve_snapshot(queue.path.parent / "other", user_id="alice"):
            pytest.fail("Another process acquired the same Docker owner")


def test_user_snapshot_pauses_docker_across_paths_and_native_on_its_own_path(queue):
    policy = SandboxSettings(mode="native", max_concurrent_per_user=4)
    reserved = queue.path.parent / "reserved"
    worker = ExecutionQueue(queue.path)
    with queue.reserve_snapshot(reserved, user_id="alice"):
        blocked = enqueue(worker, "alice", "docker")
        shared = enqueue(worker, "alice", "native-shared", mode="native", workspace=reserved)
        native = enqueue(worker, "alice", "native", mode="native")
        other = enqueue(worker, "bob", "bob")
        assert worker.claim_next("api", policy) == native.id
        assert worker.claim_next("api", policy) == other.id
        assert worker.claim_next("api", policy) is None
    assert worker.claim_next("api", policy) == blocked.id
    assert worker.claim_next("api", policy) == shared.id


def test_legacy_snapshot_migration_keeps_its_original_path_lock(tmp_path):
    path = tmp_path / "old.sqlite3"
    workspace = tmp_path / "legacy"
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("CREATE TABLE snapshots (workspace TEXT PRIMARY KEY, pid INTEGER NOT NULL, created REAL NOT NULL)")
        db.execute("INSERT INTO snapshots VALUES(?,?,?)", (str(workspace), os.getpid(), time.time()))
    queue = ExecutionQueue(path)
    policy = SandboxSettings(mode="docker")
    blocked = enqueue(queue, "alice", "blocked", workspace=workspace)
    other = enqueue(queue, "alice", "other")
    assert queue.claim_next("api", policy) == other.id
    finish(queue, other)
    assert queue.claim_next("api", policy) is None
    with queue.connect() as db:
        db.execute("UPDATE snapshots SET created=0")
    assert ExecutionQueue(path).claim_next("api", policy) == blocked.id


def test_dead_owner_releases_both_snapshot_locks(queue, monkeypatch):
    policy = SandboxSettings(mode="docker")
    reserved = queue.path.parent / "reserved"
    with queue.reserve_snapshot(reserved, user_id="alice"):
        docker = enqueue(queue, "alice", "docker")
        native = enqueue(queue, "alice", "native", mode="native", workspace=reserved)
        assert queue.claim_next("api", policy) is None
        monkeypatch.setattr("src.agent.sandbox.queue.process_alive", lambda pid: False)
        assert queue.claim_next("api", policy) == docker.id
        assert queue.claim_next("api", policy) == native.id


def test_temporary_cleanup_waits_for_other_conversations_of_same_docker_user(queue):
    finish(queue, enqueue(queue, "alice", "expired", scope="temporary"))
    current = enqueue(queue, "alice", "current")
    removed = []

    def collect(path, mode, user):
        removed.append(path.name)

    cutoff = time.time() + 1
    queue.expire_temporary(cutoff, collect)
    assert not removed
    assert queue.claim_next("api", SandboxSettings(mode="docker")) == current.id
    queue.expire_temporary(cutoff, collect)
    assert not removed
    finish(queue, current)
    queue.expire_temporary(cutoff, collect)
    assert removed == ["expired"]


def test_temporary_cleanup_honors_both_snapshot_scopes_and_releases_stale_owners(queue):
    for session, user, mode in (
        ("alice-1", "alice", "docker"), ("alice-2", "alice", "docker"), ("native", "alice", "native"),
        ("bob-1", "bob", "docker"), ("bob-2", "bob", "docker"),
    ):
        finish(queue, enqueue(queue, user, session, mode=mode, scope="temporary"))
    removed = set()

    def collect(path, mode, user):
        removed.add(path.name)

    cutoff = time.time() + 1
    with queue.reserve_snapshot(queue.path.parent / "alice-1", user_id="alice"):
        with queue.reserve_snapshot(queue.path.parent / "bob-1"):
            queue.expire_temporary(cutoff, collect)
            assert removed == {"native", "bob-2"}
        with queue.connect() as db:
            db.execute("UPDATE snapshots SET created=0")
        queue.expire_temporary(cutoff, collect)
        assert removed == {"native", "alice-1", "alice-2", "bob-1", "bob-2"}
