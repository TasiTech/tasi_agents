import json
import threading
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from src.agent.tools.workspace_paths import get_user_workspace_subdir, normalize_user_id
from src.common.session_store import (
    append_history_record_to_session,
    delete_session_record,
    history_records_from_session,
    list_session_ids,
    read_session_record,
)

_HISTORY_LOCK = threading.Lock()
_DEFAULT_HISTORY_PATH = Path(__file__).resolve().parents[2] / "history.jsonl"
_DEFAULT_HISTORY_FILENAME = "history.jsonl"


def _is_internal_live_session(session_id: str, *, user_id: str = "") -> bool:
    clean_session_id = str(session_id or "")
    if clean_session_id.startswith("live_"):
        return True
    session_record = read_session_record(user_id=user_id, session_id=clean_session_id)
    metadata = session_record.get("metadata") if isinstance(session_record, dict) else {}
    if not isinstance(metadata, dict):
        return False
    return str(metadata.get("session_type") or "") == "live_task"


def _resolve_history_path(*, user_id: str = "", file_path: Optional[Path] = None) -> Path:
    if file_path is not None:
        return Path(file_path)

    workspace_history_dir = get_user_workspace_subdir(
        normalize_user_id(user_id),
        "history",
        create=True,
    )
    if workspace_history_dir is not None:
        return workspace_history_dir / _DEFAULT_HISTORY_FILENAME

    return _DEFAULT_HISTORY_PATH


def append_history_record(
    record_type: str,
    text: Any,
    *,
    user_id: str = "",
    session_id: str = "",
    agent_name: str = "",
    source: str = "",
    extra: Optional[Dict[str, Any]] = None,
    file_path: Optional[Path] = None,
) -> Optional[Path]:
    text_value = "" if text is None else str(text)
    if not text_value.strip():
        return None

    record = {
        "time": datetime.now().isoformat(),
        "type": record_type,
        "text": text_value,
    }
    if user_id:
        record["user_id"] = user_id
    if session_id:
        record["session_id"] = session_id
    if agent_name:
        record["agent_name"] = agent_name
    if source:
        record["source"] = source
    if extra:
        record["extra"] = extra

    if file_path is None:
        append_history_record_to_session(
            record_type,
            text_value,
            user_id=user_id,
            session_id=session_id,
            agent_name=agent_name,
            source=source,
            extra=extra,
        )

    history_path = _resolve_history_path(user_id=user_id, file_path=file_path)
    history_path.parent.mkdir(parents=True, exist_ok=True)
    line = json.dumps(record, ensure_ascii=False)

    with _HISTORY_LOCK:
        with history_path.open("a", encoding="utf-8") as file_obj:
            file_obj.write(line + "\n")

    return history_path


def load_history_records(
    *,
    user_id: str = "",
    session_id: str = "",
    limit: Optional[int] = 100,
    file_path: Optional[Path] = None,
) -> List[Dict[str, Any]]:
    if session_id and file_path is None:
        session_record = read_session_record(user_id=user_id, session_id=session_id)
        if session_record is not None:
            records = history_records_from_session(session_record)
            if records:
                if limit is not None and limit > 0:
                    records = records[-limit:]
                return records

    history_path = _resolve_history_path(user_id=user_id, file_path=file_path)
    if not history_path.exists():
        return []

    records: List[Dict[str, Any]] = []
    with _HISTORY_LOCK:
        with history_path.open("r", encoding="utf-8") as file_obj:
            for line in file_obj:
                line = line.strip()
                if not line:
                    continue
                try:
                    record = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if user_id and record.get("user_id") != user_id:
                    continue
                if session_id and record.get("session_id") != session_id:
                    continue
                records.append(record)

    if limit is not None and limit > 0:
        records = records[-limit:]
    return records


def list_history_sessions(
    *,
    user_id: str = "",
    file_path: Optional[Path] = None,
) -> List[str]:
    session_store_ids = [
        session_id
        for session_id in (list_session_ids(user_id=user_id) if file_path is None else [])
        if not _is_internal_live_session(session_id, user_id=user_id)
    ]
    history_path = _resolve_history_path(user_id=user_id, file_path=file_path)
    if not history_path.exists():
        return session_store_ids

    latest_by_session: Dict[str, str] = {}
    with _HISTORY_LOCK:
        with history_path.open("r", encoding="utf-8") as file_obj:
            for line in file_obj:
                line = line.strip()
                if not line:
                    continue
                try:
                    record = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if user_id and record.get("user_id") != user_id:
                    continue
                session_id = record.get("session_id")
                if not session_id:
                    continue
                if _is_internal_live_session(str(session_id), user_id=user_id):
                    continue
                record_time = str(record.get("time", ""))
                if session_id not in latest_by_session or record_time > latest_by_session[session_id]:
                    latest_by_session[session_id] = record_time

    history_ids = [
        session_id
        for session_id, _ in sorted(
            latest_by_session.items(),
            key=lambda item: item[1],
            reverse=True,
        )
    ]
    return list(dict.fromkeys([*session_store_ids, *history_ids]))


def delete_history_records(
    *,
    user_id: str = "",
    session_id: str = "",
    file_path: Optional[Path] = None,
) -> int:
    if not user_id and not session_id:
        raise ValueError("delete_history_records requires at least one filter")

    history_path = _resolve_history_path(user_id=user_id, file_path=file_path)
    session_deleted = 0
    live_task_deleted = 0
    if session_id and file_path is None:
        session_deleted = 1 if delete_session_record(user_id=user_id, session_id=session_id) else 0
    if file_path is None:
        from src.agent.live_agent_queue import delete_live_tasks_for_session

        live_task_deleted = delete_live_tasks_for_session(user_id=user_id, session_id=session_id)

    if not history_path.exists():
        return session_deleted + live_task_deleted

    kept_lines: List[str] = []
    deleted_count = 0

    with _HISTORY_LOCK:
        with history_path.open("r", encoding="utf-8") as file_obj:
            for raw_line in file_obj:
                line = raw_line.rstrip("\n")
                stripped_line = line.strip()
                if not stripped_line:
                    continue
                try:
                    record = json.loads(stripped_line)
                except json.JSONDecodeError:
                    kept_lines.append(stripped_line)
                    continue

                if user_id and record.get("user_id") != user_id:
                    kept_lines.append(stripped_line)
                    continue
                if session_id and record.get("session_id") != session_id:
                    kept_lines.append(stripped_line)
                    continue

                deleted_count += 1

        with history_path.open("w", encoding="utf-8") as file_obj:
            for line in kept_lines:
                file_obj.write(line + "\n")

    return deleted_count + session_deleted + live_task_deleted
