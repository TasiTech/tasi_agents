from __future__ import annotations

import asyncio
import json
import os
import queue
import shutil
import sqlite3
import threading
import traceback
import uuid
from contextlib import closing
from datetime import datetime
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Any, Optional

from src.agent.agents_manager import AgentsManager
from src.agent.runtime.context import without_sandbox_overrides
from src.agent.runtime.usage import record_agent_invocation
from src.agent.tools.workspace_paths import get_user_workspace_root, normalize_user_id
from src.common import logger
from src.common.session_store import (
    delete_session_record,
    list_session_ids,
    normalize_session_id,
    read_session_record,
    update_session_metadata,
)


def _now_iso() -> str:
    return datetime.now().isoformat()


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    temporary = None
    try:
        with NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, prefix=".state-", delete=False) as stream:
            temporary = Path(stream.name)
            json.dump(payload, stream, ensure_ascii=False, indent=2)
        os.replace(temporary, path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def _read_json(path: Path) -> dict[str, Any] | None:
    if not path.exists():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        logger.warning("Failed to read live task state %s: %s", path, exc)
        return None


def _looks_like_tool_arguments(text: str) -> bool:
    cleaned = (text or "").strip()
    if not cleaned:
        return False
    if cleaned.startswith("```"):
        cleaned = cleaned.strip("`").strip()
        if cleaned.lower().startswith("json"):
            cleaned = cleaned[4:].strip()
    try:
        payload = json.loads(cleaned)
    except Exception:
        return False
    if not isinstance(payload, dict):
        return False
    tool_arg_keys = {"command", "timeout", "run_in_background", "working_directory", "cwd"}
    return "command" in payload and bool(set(payload.keys()) & tool_arg_keys)


def _tasks_root(user_id: str) -> Path:
    user_root = get_user_workspace_root(user_id, create=True)
    if user_root is not None:
        return user_root / "live_tasks"
    return Path("data").resolve() / normalize_user_id(user_id) / "live_tasks"


def _session_key(session_id: Any) -> str:
    return normalize_session_id(session_id) if str(session_id or "").strip() else ""


def delete_live_tasks_for_session(*, user_id: str, session_id: str = "") -> int:
    normalized_user_id = normalize_user_id(user_id)
    normalized_session_id = _session_key(session_id)
    root = _tasks_root(normalized_user_id)
    deleted_count = 0
    task_session_ids: set[str] = set()

    if root.exists():
        root_resolved = root.resolve()
        for task_dir in list(root.iterdir()):
            if not task_dir.is_dir():
                continue
            state = _read_json(task_dir / "state.json") or {}
            state_session_id = _session_key(state.get("session_id"))
            parent_session_id = _session_key(state.get("parent_session_id"))
            if normalized_session_id and normalized_session_id not in {state_session_id, parent_session_id}:
                continue
            if state_session_id:
                task_session_ids.add(state_session_id)
            try:
                task_dir.resolve().relative_to(root_resolved)
            except ValueError:
                logger.warning("Refusing to delete live task path outside root: %s", task_dir)
                continue
            shutil.rmtree(task_dir, ignore_errors=True)
            deleted_count += 1

    for candidate_session_id in list_session_ids(user_id=normalized_user_id):
        session_record = read_session_record(user_id=normalized_user_id, session_id=candidate_session_id)
        metadata = session_record.get("metadata") if isinstance(session_record, dict) else {}
        metadata = metadata if isinstance(metadata, dict) else {}
        is_live_task_session = (
            str(metadata.get("session_type") or "") == "live_task"
            or str(candidate_session_id or "").startswith("live_")
            or candidate_session_id in task_session_ids
        )
        if not is_live_task_session:
            continue
        parent_session_id = _session_key(metadata.get("parent_session_id"))
        if (
            normalized_session_id
            and normalized_session_id not in {candidate_session_id, parent_session_id}
            and candidate_session_id not in task_session_ids
        ):
            continue
        task_session_ids.add(candidate_session_id)

    for task_session_id in task_session_ids:
        if delete_session_record(user_id=normalized_user_id, session_id=task_session_id):
            deleted_count += 1

    return deleted_count


class LiveAgentQueue:
    def __init__(self, worker_count: int = 2) -> None:
        self.worker_count = max(1, int(worker_count or 1))
        self._queue: queue.Queue[tuple[str, str]] = queue.Queue()
        self._queued_ids: set[tuple[str, str]] = set()
        self._lock = threading.Lock()
        self._workers_started = False

    def start(self) -> None:
        from src.agent import vm
        if vm.required():
            return  # Old tasks remain visible but must not start a platform worker.
        with self._lock:
            if self._workers_started:
                return
            self._workers_started = True
            for index in range(self.worker_count):
                worker = threading.Thread(target=self._worker_loop, name=f"live-agent-worker-{index + 1}", daemon=True)
                worker.start()
            logger.info("Started LiveAgent worker pool with %d workers", self.worker_count)

    def enqueue(
        self,
        *,
        user_id: str,
        session_id: str,
        task: str,
        name: str = "",
        agent_name: str = "loop_agent",
        agent_args: Optional[dict[str, Any]] = None,
        history: Optional[list[dict[str, Any]]] = None,
    ) -> dict[str, Any]:
        from src.agent.vm.routing import block_host_tools
        block_host_tools(user_id)
        self.start()
        normalized_user_id = normalize_user_id(user_id)
        task_id = uuid.uuid4().hex[:12]
        parent_session_id = _session_key(session_id)
        task_session_id = f"session_{uuid.uuid4()}"
        state = {
            "task_id": task_id,
            "name": (name or task[:48]).strip() or "live-task",
            "task": task,
            "user_id": normalized_user_id,
            "session_id": task_session_id,
            "parent_session_id": parent_session_id,
            "agent_name": agent_name or "loop_agent",
            "status": "queued",
            "created_at": _now_iso(),
            "updated_at": _now_iso(),
            "trace": [],
            "agent_args": {
                **without_sandbox_overrides(agent_args),
                "live_queue_depth": int((agent_args or {}).get("live_queue_depth", 0) or 0) + 1,
                "live_task_id": task_id,
            },
            "history": history or [],
        }
        update_session_metadata(
            user_id=normalized_user_id,
            session_id=task_session_id,
            metadata={
                "session_type": "live_task",
                "live_task_id": task_id,
                "parent_session_id": parent_session_id,
                "agent_name": agent_name or "loop_agent",
            },
        )
        state_path = self._state_path(normalized_user_id, task_id)
        state_path.parent.mkdir(parents=True, exist_ok=True)
        _write_json(state_path, state)
        self._put(normalized_user_id, task_id)
        return self._public_task(state)

    def list_tasks(self, user_id: str, limit: int = 50, session_id: str = "") -> list[dict[str, Any]]:
        self.start()
        normalized_user_id = normalize_user_id(user_id)
        normalized_session_id = _session_key(session_id)
        root = _tasks_root(normalized_user_id)
        tasks: list[dict[str, Any]] = []
        if root.exists():
            for task_dir in root.iterdir():
                if not task_dir.is_dir():
                    continue
                state = _read_json(task_dir / "state.json")
                if state:
                    if state.get("status") == "queued":
                        self._put(normalized_user_id, str(state.get("task_id") or task_dir.name))
                    if normalized_session_id and _session_key(state.get("parent_session_id")) != normalized_session_id:
                        continue
                    tasks.append(self._public_task(state))
        tasks.sort(key=lambda item: str(item.get("created_at") or ""), reverse=True)
        return tasks[: max(1, int(limit or 50))]

    def get_task(self, user_id: str, task_id: str) -> dict[str, Any] | None:
        self.start()
        state = _read_json(self._state_path(normalize_user_id(user_id), task_id))
        return self._public_task(state) if state else None

    def _put(self, user_id: str, task_id: str) -> None:
        from src.agent import vm
        if vm.required():
            return
        key = (user_id, task_id)
        with self._lock:
            if key in self._queued_ids:
                return
            self._queued_ids.add(key)
        self._queue.put(key)

    def _worker_loop(self) -> None:
        while True:
            user_id, task_id = self._queue.get()
            try:
                self._run_task(user_id, task_id)
            except Exception:
                logger.error("LiveAgent worker failed for task %s: %s", task_id, traceback.format_exc())
            finally:
                with self._lock:
                    self._queued_ids.discard((user_id, task_id))
                self._queue.task_done()

    def _claim(self, state_path: Path) -> dict[str, Any] | None:
        # Serialize the queued-to-running transition across API processes serving the same workspace.
        claims_path = state_path.parent.parent / ".claims.sqlite3"
        with closing(sqlite3.connect(claims_path, timeout=15)) as db, db:
            db.execute("BEGIN IMMEDIATE")
            state = _read_json(state_path)
            if not state or state.get("status") != "queued":
                return None
            now = _now_iso()
            running_state = {
                **without_sandbox_overrides(state),
                "agent_args": without_sandbox_overrides(state.get("agent_args")),
                "status": "running",
                "started_at": state.get("started_at") or now,
                "updated_at": now,
                "worker": threading.current_thread().name,
            }
            _write_json(state_path, running_state)
            return running_state

    def _run_task(self, user_id: str, task_id: str) -> None:
        from src.agent.vm.routing import block_host_tools
        block_host_tools(user_id)
        state_path = self._state_path(user_id, task_id)
        running_state = self._claim(state_path)
        if running_state is None:
            return

        agent = None
        trace_entries: list[dict[str, Any]] = list(running_state.get("trace") or [])
        try:
            if running_state.get("user_id") != user_id:
                raise PermissionError("Live task owner mismatch")
            agent = AgentsManager(user_id=user_id).load_agent(
                agent_name=str(running_state.get("agent_name") or "loop_agent"),
                user_id=user_id,
                session_id=str(running_state.get("session_id") or f"session_{uuid.uuid4()}"),
                args=dict(running_state["agent_args"]),
            )
            if agent is None:
                raise RuntimeError(f"Agent '{running_state.get('agent_name') or 'loop_agent'}' failed to load")

            final_parts: list[str] = []
            final_segment_parts: list[str] = []
            all_parts: list[str] = []
            record_agent_invocation(agent)
            for chunk in agent.generate(query=str(running_state.get("task") or ""), history=running_state.get("history") or []):
                content = getattr(chunk, "content", None)
                if not content:
                    continue
                text = str(content)
                all_parts.append(text)
                chunk_type = getattr(chunk, "chunk_type", "")
                data_type = getattr(chunk, "data_type", "")
                if chunk_type == "intermediate_chunk" and data_type in {"text", "reasoning_content", "tool_call", "tool_result", "workflow_status", "workflow_output", "realtime_function_call"}:
                    final_segment_parts = []
                    trace_entries.append(
                        {
                            "id": f"{task_id}_{len(trace_entries) + 1}",
                            "task_id": task_id,
                            "title": getattr(chunk, "agent_name", None) or str(running_state.get("agent_name") or "loop_agent"),
                            "label": "Reasoning" if data_type == "reasoning_content" else "Trace",
                            "data_type": data_type,
                            "content": text,
                            "time": getattr(chunk, "time", None) or _now_iso(),
                        }
                    )
                    _write_json(
                        state_path,
                        {
                            **running_state,
                            "trace": trace_entries,
                            "updated_at": _now_iso(),
                        },
                    )
                if chunk_type == "final_chunk" and data_type == "text":
                    final_parts.append(text)
                    final_segment_parts.append(text)

            result = "".join(final_segment_parts).strip() or "".join(final_parts).strip() or "\n".join(all_parts).strip()
            if _looks_like_tool_arguments(result):
                logger.warning("LiveAgent task %s produced tool arguments instead of a final answer; suppressing raw tool JSON.", task_id)
                result = ""
            if not result and trace_entries:
                result = "任务已执行，但没有生成最终回复。请查看右侧轨迹中的工具执行结果。"
            completed_state = {
                **running_state,
                "status": "completed",
                "result": result,
                "trace": trace_entries,
                "finished_at": _now_iso(),
                "updated_at": _now_iso(),
            }
            _write_json(state_path, completed_state)
        except Exception as exc:
            failed_state = {
                **running_state,
                "status": "failed",
                "error": str(exc),
                "traceback": traceback.format_exc(),
                "trace": [
                    *trace_entries,
                    {
                        "id": f"{task_id}_error",
                        "task_id": task_id,
                        "title": str(running_state.get("agent_name") or "loop_agent"),
                        "label": "Tool Error",
                        "content": traceback.format_exc(),
                        "time": _now_iso(),
                    },
                ],
                "finished_at": _now_iso(),
                "updated_at": _now_iso(),
            }
            _write_json(state_path, failed_state)
        finally:
            if agent is not None:
                try:
                    asyncio.run(agent.close())
                except Exception:
                    pass

    def _state_path(self, user_id: str, task_id: str) -> Path:
        return _tasks_root(user_id) / task_id / "state.json"

    @staticmethod
    def _public_task(state: dict[str, Any]) -> dict[str, Any]:
        task_id = str(state.get("task_id", ""))
        trace = []
        for index, entry in enumerate(list(state.get("trace") or [])):
            if not isinstance(entry, dict):
                continue
            entry_task_id = str(entry.get("task_id") or task_id)
            if entry_task_id != task_id:
                continue
            trace.append({**entry, "task_id": entry_task_id, "id": entry.get("id") or f"{task_id}_{index + 1}"})
        return {
            "task_id": task_id,
            "name": state.get("name", ""),
            "task": state.get("task", ""),
            "status": state.get("status", ""),
            "agent_name": state.get("agent_name", "loop_agent"),
            "session_id": state.get("session_id", ""),
            "parent_session_id": state.get("parent_session_id", ""),
            "created_at": state.get("created_at", ""),
            "started_at": state.get("started_at", ""),
            "finished_at": state.get("finished_at", ""),
            "updated_at": state.get("updated_at", ""),
            "result": state.get("result", ""),
            "error": state.get("error", ""),
            "trace": trace,
        }


live_agent_queue = LiveAgentQueue()
