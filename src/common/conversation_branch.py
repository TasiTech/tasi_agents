"""Fork a conversation from a stable, owner-visible message."""
from datetime import datetime
import hashlib
import json

from src.common.history import load_history_records
from src.common.session_store import (
    _default_record, create_message_id, create_session_id, normalize_session_id, write_session_record,
)


def messages(user, session):
    if not session.strip() or session.startswith("live_"):
        raise KeyError("Conversation not found")
    session = normalize_session_id(session)
    records = load_history_records(user_id=user, session_id=session, limit=None)
    visible = []
    legacy_counts = {}
    for record in records:
        if record.get("session_id") != session or record.get("user_id") != user:
            continue
        kind = record.get("type")
        if kind not in {"user_text", "asr_text", "final_result"} or record.get("tool_calls"):
            continue
        identifier = record.get("message_id")
        if not identifier:
            # Legacy JSONL has no message ID. Derive one from its immutable fields.
            raw = json.dumps([record.get(key) for key in ("time", "type", "text")], ensure_ascii=False)
            digest = hashlib.sha256(raw.encode()).hexdigest()
            legacy_counts[digest] = legacy_counts.get(digest, 0) + 1
            identifier = f"legacy_{digest}_{legacy_counts[digest]}"
        visible.append({**record, "message_id": identifier})
    if not visible:
        raise KeyError("Conversation not found")
    return visible


def branch_points(user, session, before=""):
    records = messages(user, session)
    if before:
        end = next((index for index, item in enumerate(records) if item["message_id"] == before), None)
        if end is None:
            raise KeyError("Branch cursor not found")
        records = records[:end]
    page = records[-100:]
    points = [{"id": item["message_id"], "text": str(item.get("text") or "")[:180],
               "type": item["type"], "time": item.get("time", "")} for item in page]
    return {"points": points, "before": page[0]["message_id"] if len(records) > len(page) else None}


def fork(user, source, message_id, include_artifacts):
    records = messages(user, source)
    matches = [idx for idx, row in enumerate(records) if row["message_id"] == message_id]
    if len(matches) != 1:
        raise KeyError("A unique branch message could not be found")
    selected = records[:matches[0] + 1]
    session_id = create_session_id()
    title = str(selected[0].get("text") or "New session").strip()[:90]
    branch = _default_record(user, session_id, title)
    branch["metadata"] = {"branchFrom": {"sessionId": normalize_session_id(source), "messageId": message_id}}
    for item in selected:
        extra = item.get("extra") if isinstance(item.get("extra"), dict) else {}
        role = "assistant" if item["type"] == "final_result" else "user"
        kept_extra = {key: extra[key] for key in ("attachments", "doc_ids") if role == "user" and key in extra}
        branch["messages"].append({
            "id": create_message_id(), "role": role, "content": str(item.get("text") or ""),
            "record_type": item["type"], "createdAt": item.get("time"),
            "agent_name": item.get("agent_name", ""), "extra": kept_extra,
        })
    if not include_artifacts:
        write_session_record(branch, user_id=user)
        return session_id

    from src.agent.sandbox import sandbox_service
    from src.agent.sandbox.files import WorkspaceFiles

    cutoff = datetime.fromisoformat(selected[-1]["time"]).timestamp()
    files = WorkspaceFiles(sandbox_service.execution_queue())
    with files.queue.connect() as db:
        rows = db.execute("""SELECT relative_path,metadata,created FROM artifacts
            WHERE user_id=? AND session_id=? AND created<=? ORDER BY created,id""",
            (user, normalize_session_id(source), cutoff)).fetchall()
        latest = {row[0]: row for row in rows}
        db.executemany("INSERT INTO artifacts VALUES(?,?,?,?,?,?)", [
            (create_message_id("fork_artifact"), user, session_id, relative, metadata, created)
            for relative, metadata, created in latest.values()
        ])
        write_session_record(branch, user_id=user)
    return session_id
