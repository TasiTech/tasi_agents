from __future__ import annotations

import argparse
import asyncio
import json
import os
import subprocess
import sys
import time
import traceback
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any

from src.agent.task_agent import TaskAgent
from src.agent.runtime.context import without_sandbox_overrides
from src.agent.runtime.usage import record_agent_invocation
from src.agent.tools.base_tool import BaseTool, ToolResult
from src.agent.tools.workspace_paths import get_user_workspace_root, normalize_user_id
from src.common import logger


def _now_iso() -> str:
    return datetime.now().isoformat()


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def _load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _build_task_query(task: str) -> str:
    return f"{task}"


def _collect_result(agent: TaskAgent, task: str, history: list[dict[str, Any]] | None = None) -> str:
    final_parts: list[str] = []
    all_parts: list[str] = []

    record_agent_invocation(agent)
    for chunk in agent.generate(query=_build_task_query(task), history=history or []):
        content = getattr(chunk, "content", None)
        if not content:
            continue
        text = str(content)
        all_parts.append(text)
        if getattr(chunk, "chunk_type", "") == "final_chunk" and getattr(chunk, "data_type", "") == "text":
            final_parts.append(text)

    result = "".join(final_parts).strip()
    if result:
        return result
    return "\n".join(all_parts).strip()


def run_spawned_task(request_path: Path) -> int:
    from src.agent.vm.routing import block_host_tools
    block_host_tools()
    request = without_sandbox_overrides(_load_json(request_path))
    block_host_tools(str(request["user_id"]))
    request["agent_args"] = without_sandbox_overrides(request.get("agent_args"))
    state_path = Path(request["state_path"])
    task = str(request["task"])
    history = request.get("history") or []

    running_state = {
        **request,
        "status": "running",
        "runner_pid": os.getpid(),
        "started_at": _now_iso(),
    }
    _write_json(state_path, running_state)

    agent: TaskAgent | None = None
    try:
        from src.agent.sandbox.context import creation_context

        config = TaskAgent.default_config()
        user_id, session_id = str(request["user_id"]), str(request["session_id"])
        with creation_context(user_id, session_id, config["name"]):
            agent = TaskAgent.from_config(config, user_id=user_id, session_id=session_id, args=dict(request["agent_args"]))

        result = _collect_result(agent, task=task, history=history)
        completed_state = {
            **running_state,
            "status": "completed",
            "result": result,
            "finished_at": _now_iso(),
        }
        _write_json(state_path, completed_state)
        return 0
    except Exception as exc:
        failed_state = {
            **running_state,
            "status": "failed",
            "error": str(exc),
            "traceback": traceback.format_exc(),
            "finished_at": _now_iso(),
        }
        _write_json(state_path, failed_state)
        return 1
    finally:
        if agent is not None:
            try:
                asyncio.run(agent.close())
            except Exception:
                pass


class SpawnTool(BaseTool):
    _processes: dict[str, subprocess.Popen] = {}

    def __init__(self, user_id: str | None = None) -> None:
        self._user_id = normalize_user_id(user_id)
        self._repo_root = Path(__file__).resolve().parents[3]

    @property
    def name(self) -> str:
        return "spawn_tool"

    @property
    def description(self) -> str:
        return (
            "Spawn delegated subtasks to run in parallel in background subprocesses. "
            "Use action=spawn to start a task, then wait/get/list to collect results."
        )

    @property
    def parameters(self) -> dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "action": {
                    "type": "string",
                    "description": "Action to perform",
                    "enum": ["spawn", "list", "get", "wait"],
                },
                "task": {
                    "type": "string",
                    "description": "The delegated subtask instruction to execute with task_agent",
                },
                "name": {
                    "type": "string",
                    "description": "Optional short label for the subtask",
                },
                "task_id": {
                    "type": "string",
                    "description": "Task id for get/wait",
                },
                "timeout_seconds": {
                    "type": "integer",
                    "description": "Optional wait timeout in seconds for action=wait",
                    "default": 60,
                },
            },
            "required": ["action"],
        }

    async def execute(
        self,
        action: str,
        task: str = "",
        name: str | None = None,
        task_id: str | None = None,
        timeout_seconds: int = 60,
        user_id: str | None = None,
        session_id: str | None = None,
        agent_name: str | None = None,
        agent_args: dict[str, Any] | None = None,
        history: list[dict[str, Any]] | None = None,
        **kwargs: Any,
    ) -> ToolResult:
        resolved_user_id = normalize_user_id(user_id or self._user_id)
        resolved_session_id = str(session_id or "")
        context_args = dict(agent_args or {})

        if int(context_args.get("spawn_depth", 0) or 0) >= 1:
            return ToolResult(success=False, error="Error: nested spawned subtasks are not allowed")

        if action == "spawn":
            if not task.strip():
                return ToolResult(success=False, error="Error: task is required for spawn")
            payload = await asyncio.to_thread(
                self._spawn_task,
                resolved_user_id,
                resolved_session_id,
                task,
                name,
                agent_name or "",
                context_args,
                history or [],
            )
            return ToolResult(success=True, content=json.dumps(payload, ensure_ascii=False))

        if action == "list":
            payload = await asyncio.to_thread(self._list_tasks, resolved_user_id)
            return ToolResult(success=True, content=json.dumps(payload, ensure_ascii=False))

        if action == "get":
            if not task_id:
                return ToolResult(success=False, error="Error: task_id is required for get")
            payload = await asyncio.to_thread(self._get_task, resolved_user_id, task_id)
            if payload is None:
                return ToolResult(success=False, error=f"Task {task_id} not found")
            return ToolResult(success=True, content=json.dumps(payload, ensure_ascii=False))

        if action == "wait":
            if not task_id:
                return ToolResult(success=False, error="Error: task_id is required for wait")
            payload = await self._wait_for_task(resolved_user_id, task_id, timeout_seconds=max(1, timeout_seconds))
            if payload is None:
                return ToolResult(success=False, error=f"Task {task_id} not found")
            return ToolResult(success=True, content=json.dumps(payload, ensure_ascii=False))

        return ToolResult(success=False, error=f"Unknown action: {action}")

    def _spawn_task(
        self,
        user_id: str,
        session_id: str,
        task: str,
        name: str | None,
        agent_name: str,
        agent_args: dict[str, Any],
        history: list[dict[str, Any]],
    ) -> dict[str, Any]:
        from src.agent.vm.routing import block_host_tools
        block_host_tools(user_id)
        task_id = uuid.uuid4().hex[:12]
        task_dir = self._task_dir(user_id, task_id)
        task_dir.mkdir(parents=True, exist_ok=True)
        state_path = task_dir / "state.json"
        request_path = task_dir / "request.json"
        log_path = task_dir / "runner.log"
        child_session_id = session_id or f"spawn_{task_id}"

        request_payload = {
            "task_id": task_id,
            "name": (name or task[:40]).strip() or "spawned-task",
            "task": task,
            "user_id": user_id,
            "session_id": child_session_id,
            "parent_session_id": session_id,
            "parent_agent_name": agent_name,
            "status": "queued",
            "created_at": _now_iso(),
            "agent_args": {
                **without_sandbox_overrides(agent_args),
                "spawn_depth": int(agent_args.get("spawn_depth", 0) or 0) + 1,
                "spawn_parent_agent": agent_name,
                "spawn_parent_session": session_id,
                "spawn_task_id": task_id,
            },
            "history": history,
            "state_path": str(state_path),
            "request_path": str(request_path),
            "log_path": str(log_path),
        }
        self._write_json(request_path, request_payload)
        self._write_json(state_path, request_payload)

        process = self._launch_process(request_path, log_path, task_id)
        current_state = self._load_state(user_id, task_id) or dict(request_payload)
        if current_state.get("status") == "queued":
            current_state["status"] = "running"
            current_state["pid"] = process.pid if process else None
            self._write_json(state_path, current_state)

        return {
            "task_id": task_id,
            "status": "running",
            "name": request_payload["name"],
            "task": task,
            "session_id": child_session_id,
        }

    def _launch_process(self, request_path: Path, log_path: Path, task_id: str) -> subprocess.Popen:
        log_path.parent.mkdir(parents=True, exist_ok=True)
        log_handle = open(log_path, "a", encoding="utf-8")
        try:
            process = subprocess.Popen(
                self._build_command(request_path),
                cwd=str(self._repo_root),
                env=self._build_env(),
                stdout=log_handle,
                stderr=subprocess.STDOUT,
            )
        finally:
            log_handle.close()
        self._processes[task_id] = process
        return process

    def _build_command(self, request_path: Path) -> list[str]:
        python_executable = self._select_python_executable()
        return [python_executable, "-m", "src.agent.tools.spawn_tool", "--request", str(request_path)]

    def _select_python_executable(self) -> str:
        current = Path(sys.executable)
        if current.exists() and "WindowsApps" not in str(current):
            return str(current)

        local_venv = self._repo_root / ".venv" / "Scripts" / "python.exe"
        if local_venv.exists():
            return str(local_venv)
        return sys.executable

    def _build_env(self) -> dict[str, str]:
        env = os.environ.copy()
        env["PYTHONIOENCODING"] = "utf-8"
        env["CLI_SILENT_LOGS"] = "1"

        python_path_parts = [str(self._repo_root)]
        existing_python_path = env.get("PYTHONPATH", "")
        if existing_python_path:
            python_path_parts.append(existing_python_path)
        env["PYTHONPATH"] = os.pathsep.join(python_path_parts)
        return env

    async def _wait_for_task(self, user_id: str, task_id: str, timeout_seconds: int) -> dict[str, Any] | None:
        deadline = time.time() + timeout_seconds
        while True:
            payload = await asyncio.to_thread(self._get_task, user_id, task_id)
            if payload is None:
                return None
            if payload.get("status") in {"completed", "failed"}:
                return payload
            if time.time() >= deadline:
                return payload
            await asyncio.sleep(0.5)

    def _list_tasks(self, user_id: str) -> dict[str, Any]:
        tasks_root = self._tasks_root(user_id)
        tasks: list[dict[str, Any]] = []
        if tasks_root.exists():
            for task_dir in sorted(tasks_root.iterdir(), reverse=True):
                if not task_dir.is_dir():
                    continue
                payload = self._load_state(user_id, task_dir.name)
                if payload:
                    tasks.append(payload)
        tasks.sort(key=lambda item: item.get("created_at", ""), reverse=True)
        return {"tasks": tasks}

    def _get_task(self, user_id: str, task_id: str) -> dict[str, Any] | None:
        self._sync_process_state(user_id, task_id)
        return self._load_state(user_id, task_id)

    def _sync_process_state(self, user_id: str, task_id: str) -> None:
        process = self._processes.get(task_id)
        if process is None:
            return

        return_code = process.poll()
        if return_code is None:
            return

        state = self._load_state(user_id, task_id)
        if state is None:
            return
        if state.get("status") in {"completed", "failed"}:
            self._processes.pop(task_id, None)
            return

        if return_code == 0:
            return

        state["status"] = "failed"
        state["error"] = f"task subprocess exited with code {return_code}"
        state["finished_at"] = _now_iso()
        self._write_json(self._task_dir(user_id, task_id) / "state.json", state)
        self._processes.pop(task_id, None)

    def _load_state(self, user_id: str, task_id: str) -> dict[str, Any] | None:
        state_path = self._task_dir(user_id, task_id) / "state.json"
        if not state_path.exists():
            return None
        try:
            return json.loads(state_path.read_text(encoding="utf-8"))
        except Exception as exc:
            logger.warning("Failed to read spawned task state %s: %s", state_path, exc)
            return None

    def _tasks_root(self, user_id: str) -> Path:
        try:
            user_root = get_user_workspace_root(user_id, create=True)
            if user_root is not None:
                return user_root / "spawn_tasks"
        except OSError as exc:
            logger.warning("Falling back to local spawn task storage for user %s: %s", user_id, exc)
        return (self._repo_root / "data" / normalize_user_id(user_id) / "spawn_tasks").resolve()

    def _task_dir(self, user_id: str, task_id: str) -> Path:
        return self._tasks_root(user_id) / task_id

    @staticmethod
    def _write_json(path: Path, payload: dict[str, Any]) -> None:
        _write_json(path, payload)


def main() -> int:
    parser = argparse.ArgumentParser(description="Spawn tool subprocess runner.")
    parser.add_argument("--request", help="Path to the spawned task request JSON file")
    args = parser.parse_args()
    if args.request:
        return run_spawned_task(Path(args.request).resolve())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
