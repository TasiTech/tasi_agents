import json
import os
import re
import threading
import uuid
from datetime import datetime
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Any, Dict, List, Optional

from src.agent.tools.workspace_paths import get_user_workspace_subdir, normalize_user_id

_SESSION_LOCK = threading.Lock()
_DEFAULT_SESSIONS_DIR = Path(__file__).resolve().parents[2] / "sessions"
_SESSION_ID_SAFE_PATTERN = re.compile(r"[^A-Za-z0-9._-]+")
SESSION_ID_PREFIX = "session"
_LEGACY_SESSION_ID_PREFIX = "sess"


def now_iso() -> str:
    return datetime.now().isoformat()


def _timestamp_or_now(value: Any = None) -> str:
    text = "" if value is None else str(value).strip()
    return text or now_iso()


def create_message_id(prefix: str = "msg") -> str:
    return f"{prefix}_{uuid.uuid4().hex}"


def create_session_id() -> str:
    return f"{SESSION_ID_PREFIX}_{uuid.uuid4().hex}"


def normalize_session_id(session_id: Any = None, *, create_if_missing: bool = False) -> str:
    text = str(session_id or "").strip()
    if not text:
        return create_session_id() if create_if_missing else "default_session"
    legacy_prefix = f"{_LEGACY_SESSION_ID_PREFIX}_"
    if text.startswith(legacy_prefix) and len(text) > len(legacy_prefix):
        return f"{SESSION_ID_PREFIX}_{text[len(legacy_prefix):]}"
    return text


def _session_dir(user_id: str = "", sessions_dir: Optional[Path] = None) -> Path:
    if sessions_dir is not None:
        return Path(sessions_dir)

    workspace_dir = get_user_workspace_subdir(
        normalize_user_id(user_id),
        "sessions",
        create=True,
    )
    return workspace_dir if workspace_dir is not None else _DEFAULT_SESSIONS_DIR


def _safe_session_filename(session_id: str) -> str:
    clean = normalize_session_id(session_id)
    safe = _SESSION_ID_SAFE_PATTERN.sub("_", clean).strip("._-")
    return safe or "default_session"


def _legacy_safe_session_filename(session_id: str) -> str:
    clean = str(session_id or "").strip() or "default_session"
    safe = _SESSION_ID_SAFE_PATTERN.sub("_", clean).strip("._-")
    return safe or "default_session"


def _session_file(user_id: str, session_id: str, sessions_dir: Optional[Path] = None) -> Path:
    return _session_dir(user_id=user_id, sessions_dir=sessions_dir) / f"{_safe_session_filename(session_id)}.json"


def _legacy_session_file(user_id: str, session_id: str, sessions_dir: Optional[Path] = None) -> Optional[Path]:
    raw_session_id = str(session_id or "").strip()
    if not raw_session_id.startswith(f"{_LEGACY_SESSION_ID_PREFIX}_"):
        return None
    return _session_dir(user_id=user_id, sessions_dir=sessions_dir) / f"{_legacy_safe_session_filename(raw_session_id)}.json"


def _default_record(user_id: str, session_id: str, title: str = "") -> Dict[str, Any]:
    normalized_session_id = normalize_session_id(session_id)
    ts = now_iso()
    return {
        "id": normalized_session_id,
        "user_id": user_id,
        "title": title or "New session",
        "createdAt": ts,
        "updatedAt": ts,
        "messageCount": 0,
        "domain": "other",
        "messages": [],
        "toolEvents": [],
        "events": [],
        "systemPromptHistory": [],
    }


def read_session_record(
    *,
    user_id: str = "",
    session_id: str,
    sessions_dir: Optional[Path] = None,
) -> Optional[Dict[str, Any]]:
    normalized_session_id = normalize_session_id(session_id)
    path = _session_file(user_id, session_id, sessions_dir)
    if not path.exists():
        legacy_path = _legacy_session_file(user_id, session_id, sessions_dir)
        if legacy_path is not None and legacy_path.exists():
            path = legacy_path
    if not path.exists():
        return None
    with _SESSION_LOCK:
        try:
            record = json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            return None

    if not isinstance(record, dict):
        return None
    record["id"] = normalize_session_id(record.get("id") or normalized_session_id)
    record.setdefault("user_id", user_id)
    record.setdefault("title", "New session")
    record.setdefault("createdAt", now_iso())
    record.setdefault("updatedAt", record.get("createdAt") or now_iso())
    record.setdefault("domain", "other")
    record["messages"] = record.get("messages") if isinstance(record.get("messages"), list) else []
    record["toolEvents"] = record.get("toolEvents") if isinstance(record.get("toolEvents"), list) else []
    record["events"] = record.get("events") if isinstance(record.get("events"), list) else []
    record["systemPromptHistory"] = (
        record.get("systemPromptHistory")
        if isinstance(record.get("systemPromptHistory"), list)
        else []
    )
    record["messageCount"] = len(record["messages"])
    return record


def write_session_record(
    record: Dict[str, Any],
    *,
    user_id: str = "",
    sessions_dir: Optional[Path] = None,
) -> Path:
    raw_session_id = str(record.get("id") or "").strip()
    if not raw_session_id:
        raise ValueError("session record id is required")
    session_id = normalize_session_id(raw_session_id)
    record["id"] = session_id

    path = _session_file(user_id or str(record.get("user_id") or ""), session_id, sessions_dir)
    path.parent.mkdir(parents=True, exist_ok=True)
    record["updatedAt"] = now_iso()
    record["messageCount"] = len(record.get("messages") or [])
    with _SESSION_LOCK:
        temporary = None
        try:
            with NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, prefix=".session-", delete=False) as stream:
                temporary = Path(stream.name)
                json.dump(record, stream, ensure_ascii=False, indent=2)
            os.replace(temporary, path)
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)
    return path


def _read_or_create_session_record(
    *,
    user_id: str = "",
    session_id: str,
    sessions_dir: Optional[Path] = None,
) -> Dict[str, Any]:
    session_id = normalize_session_id(session_id)
    record = read_session_record(user_id=user_id, session_id=session_id, sessions_dir=sessions_dir)
    if record is None:
        record = _default_record(user_id=user_id, session_id=session_id)
    return record


def _normalize_token_usage(usage: Dict[str, Any]) -> Dict[str, int]:
    def pick(*keys: str) -> int:
        for key in keys:
            value = usage.get(key)
            if value is None:
                continue
            try:
                return max(0, int(value))
            except (TypeError, ValueError):
                continue
        return 0

    normalized = {
        "promptTokens": pick("promptTokens", "prompt_tokens", "input_tokens"),
        "completionTokens": pick("completionTokens", "completion_tokens", "output_tokens"),
        "totalTokens": pick("totalTokens", "total_tokens"),
    }
    if not normalized["totalTokens"]:
        normalized["totalTokens"] = normalized["promptTokens"] + normalized["completionTokens"]
    return {key: value for key, value in normalized.items() if value}


def update_session_metadata(
    *,
    user_id: str = "",
    session_id: str,
    domain: str = "",
    last_execution: Optional[Dict[str, Any]] = None,
    metadata: Optional[Dict[str, Any]] = None,
    sessions_dir: Optional[Path] = None,
) -> Dict[str, Any]:
    if not str(session_id or "").strip():
        return {}

    record = _read_or_create_session_record(
        user_id=user_id,
        session_id=session_id,
        sessions_dir=sessions_dir,
    )
    normalized_domain = str(domain or "").strip()
    if normalized_domain:
        record["domain"] = normalized_domain
    if last_execution:
        record["lastExecution"] = dict(last_execution)
    if metadata:
        existing_metadata = record.get("metadata") if isinstance(record.get("metadata"), dict) else {}
        record["metadata"] = {**existing_metadata, **dict(metadata)}
    write_session_record(record, user_id=user_id, sessions_dir=sessions_dir)
    return record


def append_system_prompt_history(
    *,
    user_id: str = "",
    session_id: str,
    prompt: Any,
    agent_name: str = "",
    model_name: str = "",
    source: str = "",
    sessions_dir: Optional[Path] = None,
) -> Dict[str, Any]:
    if not str(session_id or "").strip():
        return {}
    prompt_text = "" if prompt is None else str(prompt)
    if not prompt_text.strip():
        return {}

    record = _read_or_create_session_record(
        user_id=user_id,
        session_id=session_id,
        sessions_dir=sessions_dir,
    )
    history = record.get("systemPromptHistory")
    if not isinstance(history, list):
        history = []

    last = history[-1] if history and isinstance(history[-1], dict) else {}
    if last.get("prompt") == prompt_text and last.get("agentName") == agent_name:
        return record

    entry: Dict[str, Any] = {
        "prompt": prompt_text,
        "createdAt": now_iso(),
    }
    if agent_name:
        entry["agentName"] = agent_name
    if model_name:
        entry["modelName"] = model_name
    if source:
        entry["source"] = source
    history.append(entry)
    record["systemPromptHistory"] = history[-20:]
    write_session_record(record, user_id=user_id, sessions_dir=sessions_dir)
    return record


def append_session_event(
    *,
    user_id: str = "",
    session_id: str,
    event_type: str,
    content: Any = "",
    agent_name: str = "",
    chunk_type: str = "",
    data_type: str = "",
    extra: Optional[Dict[str, Any]] = None,
    sessions_dir: Optional[Path] = None,
) -> Dict[str, Any]:
    if not str(session_id or "").strip():
        return {}

    record = _read_or_create_session_record(
        user_id=user_id,
        session_id=session_id,
        sessions_dir=sessions_dir,
    )
    events = record.get("events")
    if not isinstance(events, list):
        events = []

    event: Dict[str, Any] = {
        "id": create_message_id("event"),
        "type": event_type,
        "content": "" if content is None else str(content),
        "createdAt": now_iso(),
    }
    if agent_name:
        event["agentName"] = agent_name
    if chunk_type:
        event["chunkType"] = chunk_type
    if data_type:
        event["dataType"] = data_type
    if extra:
        event["extra"] = extra
    events.append(event)
    record["events"] = events
    write_session_record(record, user_id=user_id, sessions_dir=sessions_dir)
    return record


def update_session_usage(
    *,
    user_id: str = "",
    session_id: str,
    usage: Optional[Dict[str, Any]],
    sessions_dir: Optional[Path] = None,
) -> Dict[str, Any]:
    if not str(session_id or "").strip() or not usage:
        return {}

    normalized_usage = _normalize_token_usage(usage)
    if not normalized_usage:
        return {}

    record = _read_or_create_session_record(
        user_id=user_id,
        session_id=session_id,
        sessions_dir=sessions_dir,
    )
    current_total = record.get("totalUsage") if isinstance(record.get("totalUsage"), dict) else {}
    record["lastUsage"] = normalized_usage
    record["totalUsage"] = {
        key: int(current_total.get(key) or 0) + int(normalized_usage.get(key) or 0)
        for key in {"promptTokens", "completionTokens", "totalTokens"}
        if int(current_total.get(key) or 0) + int(normalized_usage.get(key) or 0)
    }
    write_session_record(record, user_id=user_id, sessions_dir=sessions_dir)
    return record


def _normalize_message(message: Dict[str, Any]) -> Dict[str, Any]:
    normalized = dict(message)
    created_at = _timestamp_or_now(normalized.get("createdAt"))
    normalized.setdefault("id", create_message_id())
    normalized["createdAt"] = created_at
    normalized["startedAt"] = _timestamp_or_now(normalized.get("startedAt") or created_at)
    normalized["completedAt"] = _timestamp_or_now(normalized.get("completedAt") or created_at)
    normalized["role"] = str(normalized.get("role") or "assistant")
    normalized["content"] = "" if normalized.get("content") is None else str(normalized.get("content"))
    return normalized


def _message_has_content(message: Dict[str, Any]) -> bool:
    if str(message.get("content") or "").strip():
        return True
    if message.get("role") == "tool":
        return True
    return bool(message.get("tool_calls"))


def _build_tool_events(messages: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    events: List[Dict[str, Any]] = []
    tool_call_args: Dict[str, Any] = {}
    for message in messages:
        if not isinstance(message, dict):
            continue
        if message.get("role") == "assistant":
            for tool_call in message.get("tool_calls") or []:
                if not isinstance(tool_call, dict):
                    continue
                tool_call_id = str(tool_call.get("id") or "")
                if tool_call_id:
                    function = tool_call.get("function") if isinstance(tool_call.get("function"), dict) else {}
                    tool_call_args[tool_call_id] = {
                        "toolName": str(function.get("name") or "tool"),
                        "args": function.get("arguments") or "",
                    }
        if message.get("role") != "tool":
            continue
        content = str(message.get("content") or "")
        tool_call_id = str(message.get("tool_call_id") or "")
        call_info = tool_call_args.get(tool_call_id, {})
        tool_name = str(message.get("name") or call_info.get("toolName") or "tool")
        events.append(
            {
                "id": str(message.get("id") or create_message_id("toolevent")),
                "toolName": tool_name,
                "tool_call_id": tool_call_id,
                "args": call_info.get("args", ""),
                "ok": not re.search(r"\b(error|failed?|exception)\b", content, flags=re.IGNORECASE),
                "content": content,
                "createdAt": message.get("createdAt") or now_iso(),
            }
        )
    return events


def upsert_session_messages(
    *,
    user_id: str = "",
    session_id: str,
    messages: List[Dict[str, Any]],
    title: str = "",
    sessions_dir: Optional[Path] = None,
) -> Dict[str, Any]:
    if not str(session_id or "").strip():
        raise ValueError("session_id is required")
    record = read_session_record(user_id=user_id, session_id=session_id, sessions_dir=sessions_dir)
    if record is None:
        record = _default_record(user_id=user_id, session_id=session_id, title=title)

    next_messages = list(record.get("messages") or [])
    for raw_message in messages:
        message = _normalize_message(raw_message)
        if not _message_has_content(message):
            continue

        existing_index = next(
            (index for index, item in enumerate(next_messages) if item.get("id") == message["id"]),
            -1,
        )
        if existing_index >= 0:
            existing_message = next_messages[existing_index]
            next_messages[existing_index] = {
                **existing_message,
                **message,
                "createdAt": existing_message.get("createdAt") or message.get("createdAt") or now_iso(),
                "startedAt": existing_message.get("startedAt") or message.get("startedAt") or existing_message.get("createdAt") or now_iso(),
                "completedAt": message.get("completedAt") or existing_message.get("completedAt") or now_iso(),
            }
            continue

        if next_messages:
            last = next_messages[-1]
            same_message = (
                last.get("role") == message.get("role")
                and str(last.get("content") or "").strip() == message["content"].strip()
            )
            if same_message:
                next_messages[-1] = {
                    **last,
                    **message,
                    "id": last.get("id") or message["id"],
                    "createdAt": last.get("createdAt") or message.get("createdAt") or now_iso(),
                    "startedAt": last.get("startedAt") or message.get("startedAt") or last.get("createdAt") or now_iso(),
                    "completedAt": message.get("completedAt") or last.get("completedAt") or now_iso(),
                }
                continue

        next_messages.append(message)

    record["messages"] = next_messages
    record["toolEvents"] = _build_tool_events(next_messages)
    if title and (not record.get("title") or record.get("title") == "New session"):
        record["title"] = title
    elif next_messages and (not record.get("title") or record.get("title") == "New session"):
        first_user = next((item for item in next_messages if item.get("role") == "user"), None)
        if first_user:
            record["title"] = str(first_user.get("content") or "New session")[:80]

    write_session_record(record, user_id=user_id, sessions_dir=sessions_dir)
    return record


def append_session_message(
    *,
    user_id: str = "",
    session_id: str,
    role: str,
    content: Any,
    message_id: str = "",
    agent_name: str = "",
    source: str = "",
    record_type: str = "",
    reasoning_content: Any = None,
    extra: Optional[Dict[str, Any]] = None,
    started_at: Any = None,
    completed_at: Any = None,
    sessions_dir: Optional[Path] = None,
) -> Dict[str, Any]:
    if not str(session_id or "").strip():
        return {}
    text = "" if content is None else str(content)
    created_at = now_iso()
    message = {
        "id": message_id or create_message_id(),
        "role": role,
        "content": text,
        "agent_name": agent_name,
        "source": source,
        "record_type": record_type,
        "createdAt": created_at,
        "startedAt": _timestamp_or_now(started_at or created_at),
        "completedAt": _timestamp_or_now(completed_at or created_at),
    }
    if reasoning_content is not None and str(reasoning_content).strip():
        message["reasoning_content"] = str(reasoning_content)
    if extra:
        message["extra"] = extra
    record = upsert_session_messages(
        user_id=user_id,
        session_id=session_id,
        messages=[message],
        sessions_dir=sessions_dir,
    )
    return record


def append_session_tool_calls(
    *,
    user_id: str = "",
    session_id: str,
    content: Any = "",
    tool_calls: List[Dict[str, Any]],
    message_id: str = "",
    agent_name: str = "",
    source: str = "",
    reasoning_content: Any = None,
    extra: Optional[Dict[str, Any]] = None,
    started_at: Any = None,
    completed_at: Any = None,
    sessions_dir: Optional[Path] = None,
) -> Dict[str, Any]:
    if not str(session_id or "").strip() or not tool_calls:
        return {}
    created_at = now_iso()
    message = {
        "id": message_id or create_message_id("assistant_tool"),
        "role": "assistant",
        "content": "" if content is None else str(content),
        "tool_calls": tool_calls,
        "agent_name": agent_name,
        "source": source,
        "record_type": "assistant_tool_calls",
        "createdAt": created_at,
        "startedAt": _timestamp_or_now(started_at or created_at),
        "completedAt": _timestamp_or_now(completed_at or created_at),
    }
    if reasoning_content is not None and str(reasoning_content).strip():
        message["reasoning_content"] = str(reasoning_content)
    if extra:
        message["extra"] = extra
    record = upsert_session_messages(
        user_id=user_id,
        session_id=session_id,
        messages=[message],
        sessions_dir=sessions_dir,
    )
    append_session_event(
        user_id=user_id,
        session_id=session_id,
        event_type="tool_calls",
        content=message["content"],
        agent_name=agent_name,
        data_type="tool_calls",
        extra={**(extra or {}), "toolCalls": tool_calls},
        sessions_dir=sessions_dir,
    )
    return record


def append_session_tool_result(
    *,
    user_id: str = "",
    session_id: str,
    tool_call_id: str,
    tool_name: str,
    content: Any,
    message_id: str = "",
    agent_name: str = "",
    source: str = "",
    success: bool = True,
    started_at: Any = None,
    completed_at: Any = None,
    sessions_dir: Optional[Path] = None,
) -> Dict[str, Any]:
    if not str(session_id or "").strip():
        return {}
    created_at = now_iso()
    message = {
        "id": message_id or create_message_id("tool"),
        "role": "tool",
        "content": "" if content is None else str(content),
        "tool_call_id": tool_call_id,
        "name": tool_name,
        "agent_name": agent_name,
        "source": source,
        "record_type": "tool_result",
        "success": success,
        "createdAt": created_at,
        "startedAt": _timestamp_or_now(started_at or created_at),
        "completedAt": _timestamp_or_now(completed_at or created_at),
    }
    record = upsert_session_messages(
        user_id=user_id,
        session_id=session_id,
        messages=[message],
        sessions_dir=sessions_dir,
    )
    append_session_event(
        user_id=user_id,
        session_id=session_id,
        event_type="tool_result",
        content=message["content"],
        agent_name=agent_name,
        data_type="text",
        extra={
            "toolName": tool_name,
            "tool_call_id": tool_call_id,
            "success": success,
        },
        sessions_dir=sessions_dir,
    )
    return record


def append_history_record_to_session(
    record_type: str,
    text: Any,
    *,
    user_id: str = "",
    session_id: str = "",
    agent_name: str = "",
    source: str = "",
    extra: Optional[Dict[str, Any]] = None,
    started_at: Any = None,
    completed_at: Any = None,
    sessions_dir: Optional[Path] = None,
) -> Optional[Dict[str, Any]]:
    if not session_id:
        return None

    if record_type in {"user_text", "asr_text"}:
        role = "user"
    elif record_type == "final_result":
        role = "assistant"
    elif record_type == "session_context":
        role = "system"
    else:
        role = "assistant"

    return append_session_message(
        user_id=user_id,
        session_id=session_id,
        role=role,
        content=text,
        agent_name=agent_name,
        source=source,
        record_type=record_type,
        extra=extra,
        started_at=started_at,
        completed_at=completed_at,
        sessions_dir=sessions_dir,
    )


def history_records_from_session(record: Dict[str, Any]) -> List[Dict[str, Any]]:
    user_id = str(record.get("user_id") or "")
    session_id = str(record.get("id") or "")
    records: List[Dict[str, Any]] = []
    captured_tool_call_ids: set[str] = set()
    captured_tool_result_ids: set[str] = set()
    for prompt_index, prompt_entry in enumerate(record.get("systemPromptHistory") or []):
        if not isinstance(prompt_entry, dict):
            continue
        prompt = str(prompt_entry.get("prompt") or "")
        if not prompt.strip():
            continue
        item: Dict[str, Any] = {
            "time": prompt_entry.get("createdAt") or record.get("updatedAt") or "",
            "type": "system_prompt",
            "text": prompt,
            "role": "system",
            "data_type": "system_prompt",
            "user_id": user_id,
            "session_id": session_id,
            "extra": {
                "historyIndex": prompt_index,
            },
        }
        if prompt_entry.get("agentName"):
            item["agent_name"] = prompt_entry["agentName"]
        if prompt_entry.get("source"):
            item["source"] = prompt_entry["source"]
        if prompt_entry.get("modelName"):
            item["extra"]["modelName"] = prompt_entry["modelName"]
        records.append(item)
    for message in record.get("messages") or []:
        if not isinstance(message, dict):
            continue
        content = str(message.get("content") or "")
        tool_calls = message.get("tool_calls") if isinstance(message.get("tool_calls"), list) else []
        if not content.strip() and not tool_calls and message.get("role") != "tool":
            continue
        role = message.get("role")
        record_type = str(message.get("record_type") or "")
        if not record_type:
            if role == "user":
                record_type = "user_text"
            elif role == "assistant":
                record_type = "final_result"
            else:
                record_type = "session_context"

        item: Dict[str, Any] = {
            "time": message.get("completedAt") or message.get("createdAt") or record.get("updatedAt") or "",
            "type": record_type,
            "text": content,
            "user_id": user_id,
            "session_id": session_id,
        }
        if message.get("createdAt"):
            item["createdAt"] = message["createdAt"]
        if message.get("id"):
            item["message_id"] = message["id"]
        if message.get("startedAt"):
            item["startedAt"] = message["startedAt"]
        if message.get("completedAt"):
            item["completedAt"] = message["completedAt"]
        if role:
            item["role"] = role
        if message.get("agent_name"):
            item["agent_name"] = message["agent_name"]
        if message.get("source"):
            item["source"] = message["source"]
        if message.get("name"):
            item["name"] = message["name"]
        if message.get("tool_call_id"):
            item["tool_call_id"] = message["tool_call_id"]
            if record_type == "tool_result":
                captured_tool_result_ids.add(str(message["tool_call_id"]))
        if message.get("reasoning_content"):
            item["reasoning_content"] = message["reasoning_content"]
        if tool_calls:
            item["tool_calls"] = tool_calls
            for tool_call in tool_calls:
                if isinstance(tool_call, dict) and tool_call.get("id"):
                    captured_tool_call_ids.add(str(tool_call["id"]))
        if "success" in message:
            item["success"] = message["success"]
        if isinstance(message.get("extra"), dict):
            item["extra"] = message["extra"]
        records.append(item)
    for event in record.get("events") or []:
        if not isinstance(event, dict):
            continue
        content = str(event.get("content") or "")
        extra = event.get("extra") if isinstance(event.get("extra"), dict) else {}
        tool_calls = extra.get("toolCalls") if isinstance(extra, dict) and isinstance(extra.get("toolCalls"), list) else []
        if not content.strip() and not tool_calls:
            continue
        event_type = str(event.get("type") or "event")
        if event_type == "tool_calls" and tool_calls:
            event_tool_call_ids = {str(tool_call.get("id")) for tool_call in tool_calls if isinstance(tool_call, dict) and tool_call.get("id")}
            if event_tool_call_ids and event_tool_call_ids.issubset(captured_tool_call_ids):
                continue
        if event_type == "tool_result":
            event_tool_call_id = str(extra.get("tool_call_id") or "")
            if event_tool_call_id and event_tool_call_id in captured_tool_result_ids:
                continue
        data_type = str(event.get("dataType") or "")
        chunk_type = str(event.get("chunkType") or "")
        item = {
            "time": event.get("createdAt") or record.get("updatedAt") or "",
            "type": event_type if event_type not in {"chunk"} else (chunk_type or event_type),
            "text": content,
            "role": "event",
            "user_id": user_id,
            "session_id": session_id,
        }
        if event.get("agentName"):
            item["agent_name"] = event["agentName"]
        if data_type:
            item["data_type"] = data_type
        if chunk_type:
            item["chunk_type"] = chunk_type
        if tool_calls:
            item["tool_calls"] = tool_calls
        if extra:
            item["extra"] = extra
        records.append(item)
    return sorted(records, key=lambda item: str(item.get("time") or ""))


def list_session_ids(*, user_id: str = "", sessions_dir: Optional[Path] = None) -> List[str]:
    directory = _session_dir(user_id=user_id, sessions_dir=sessions_dir)
    if not directory.exists():
        return []
    records: List[Dict[str, Any]] = []
    seen_ids: set[str] = set()
    for path in directory.glob("*.json"):
        try:
            record = json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            continue
        if user_id and record.get("user_id") not in {"", user_id}:
            continue
        normalized_id = normalize_session_id(record.get("id") or path.stem)
        if normalized_id and normalized_id not in seen_ids:
            record["id"] = normalized_id
            seen_ids.add(normalized_id)
            records.append(record)

    return [
        str(record["id"])
        for record in sorted(records, key=lambda item: str(item.get("updatedAt") or ""), reverse=True)
    ]


def delete_session_record(
    *,
    user_id: str = "",
    session_id: str,
    sessions_dir: Optional[Path] = None,
) -> bool:
    path = _session_file(user_id, session_id, sessions_dir)
    legacy_path = _legacy_session_file(user_id, session_id, sessions_dir)
    if not path.exists():
        if legacy_path is None or not legacy_path.exists():
            return False
        path = legacy_path
    with _SESSION_LOCK:
        path.unlink()
        if legacy_path is not None and legacy_path.exists() and legacy_path != path:
            legacy_path.unlink()
    return True
