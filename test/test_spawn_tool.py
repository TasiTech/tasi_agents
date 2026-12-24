from __future__ import annotations

import json
import threading
import time
import uuid
from pathlib import Path

import pytest

from src.agent.tools.spawn_tool import SpawnTool
from src.common import g_config

pytestmark = pytest.mark.usefixtures("development_tools")


def test_spawn_tool_spawn_list_get():
    workspace_dir = _make_local_tmp_dir("spawn_tool")
    original_workspace = dict(g_config.get("workspace", {}) or {})
    g_config["workspace"] = {"base_path": str(workspace_dir)}

    try:
        tool = SpawnTool(user_id="tester")

        def fake_launch(self, request_path: Path, log_path: Path, task_id: str):
            request = json.loads(request_path.read_text(encoding="utf-8"))
            assert "sandbox_mode" not in request
            assert "sandbox_workspace_scope" not in request["agent_args"]
            state_path = Path(request["state_path"])
            state = dict(request)
            state.update(
                {
                    "status": "completed",
                    "result": "subtask finished",
                    "finished_at": "2026-04-08T12:00:00",
                }
            )
            state_path.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")

            process = _DummyProcess(pid=1234, return_code=0)
            self._processes[task_id] = process
            return process

        tool._launch_process = fake_launch.__get__(tool, SpawnTool)

        spawn_result = _run_async(
            tool.execute(
                action="spawn",
                task="检查项目结构并总结关键模块",
                user_id="tester",
                session_id="session_1",
                agent_name="loop_agent",
                agent_args={"sandbox_workspace_scope": "user"},
            )
        )
        assert spawn_result.success
        spawned = json.loads(spawn_result.content or "{}")
        task_id = spawned["task_id"]

        get_result = _run_async(tool.execute(action="get", user_id="tester", task_id=task_id))
        assert get_result.success
        loaded = json.loads(get_result.content or "{}")
        assert loaded["status"] == "completed"
        assert loaded["result"] == "subtask finished"

        list_result = _run_async(tool.execute(action="list", user_id="tester"))
        assert list_result.success
        tasks = json.loads(list_result.content or "{}")["tasks"]
        assert any(item["task_id"] == task_id for item in tasks)
    finally:
        g_config["workspace"] = original_workspace


def test_spawn_tool_wait_for_completion():
    workspace_dir = _make_local_tmp_dir("spawn_wait")
    original_workspace = dict(g_config.get("workspace", {}) or {})
    g_config["workspace"] = {"base_path": str(workspace_dir)}

    try:
        tool = SpawnTool(user_id="tester")

        def fake_launch(self, request_path: Path, log_path: Path, task_id: str):
            request = json.loads(request_path.read_text(encoding="utf-8"))
            state_path = Path(request["state_path"])
            process = _DummyProcess(pid=5678, return_code=None)
            self._processes[task_id] = process

            def worker():
                time.sleep(0.2)
                state = dict(request)
                state.update(
                    {
                        "status": "completed",
                        "result": "waited result",
                        "finished_at": "2026-04-08T12:00:01",
                    }
                )
                state_path.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")
                process.return_code = 0

            threading.Thread(target=worker, daemon=True).start()
            return process

        tool._launch_process = fake_launch.__get__(tool, SpawnTool)

        spawn_result = _run_async(
            tool.execute(
                action="spawn",
                task="读取配置并总结 memory backend",
                user_id="tester",
                session_id="session_2",
                agent_name="loop_agent",
                agent_args={},
            )
        )
        task_id = json.loads(spawn_result.content or "{}")["task_id"]

        wait_result = _run_async(
            tool.execute(action="wait", user_id="tester", task_id=task_id, timeout_seconds=5)
        )
        assert wait_result.success
        waited = json.loads(wait_result.content or "{}")
        assert waited["status"] == "completed"
        assert waited["result"] == "waited result"
    finally:
        g_config["workspace"] = original_workspace


def test_spawn_tool_blocks_nested_spawn():
    tool = SpawnTool(user_id="tester")
    result = _run_async(
        tool.execute(
            action="spawn",
            task="不应该执行",
            user_id="tester",
            agent_args={"spawn_depth": 1},
        )
    )
    assert result.success is False
    assert "nested spawned subtasks" in (result.error or "")


def test_spawned_task_restores_identity_without_legacy_sandbox_overrides(tmp_path, monkeypatch):
    from src.agent.sandbox.context import current_context
    from src.agent.tools import spawn_tool

    request_path, state_path = tmp_path / "request.json", tmp_path / "state.json"
    request_path.write_text(json.dumps({
        "state_path": str(state_path), "task": "Summarize", "user_id": "alice", "session_id": "chat",
        "sandbox_mode": "disabled", "agent_args": {"sandbox_workspace_scope": "user", "temperature": 0.5},
    }), encoding="utf-8")

    class Task:
        @staticmethod
        def default_config():
            return {"name": "worker"}

        @classmethod
        def from_config(cls, config, user_id, session_id, args):
            context = current_context.get()
            assert (context.user_id, context.session_id, context.agent_name) == ("alice", "chat", "worker")
            assert args == {"temperature": 0.5}
            return cls()

        async def close(self):
            pass

    def collect(agent, task, history):
        assert not hasattr(agent, "_sandbox_mode")
        return "ok"

    monkeypatch.setattr(spawn_tool, "TaskAgent", Task)
    monkeypatch.setattr(spawn_tool, "_collect_result", collect)
    assert spawn_tool.run_spawned_task(request_path) == 0
    state = json.loads(state_path.read_text(encoding="utf-8"))
    assert "sandbox_mode" not in state
    assert state["agent_args"] == {"temperature": 0.5}


class _DummyProcess:
    def __init__(self, *, pid: int, return_code: int | None) -> None:
        self.pid = pid
        self.return_code = return_code

    def poll(self):
        return self.return_code


def _run_async(coro):
    import asyncio

    return asyncio.run(coro)


def _make_local_tmp_dir(prefix: str) -> Path:
    target = (Path.cwd() / ".tmp" / f"{prefix}_{uuid.uuid4().hex[:8]}").resolve()
    target.mkdir(parents=True, exist_ok=True)
    return target
