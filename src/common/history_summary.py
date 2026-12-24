"""Paged history metadata; conversation bodies are only sent when opened."""

import re
from collections import defaultdict
from typing import Any
from urllib.parse import unquote

from src.common.history import load_history_records
from src.common.session_store import history_records_from_session, list_session_ids, normalize_session_id, read_session_record


DOMAIN_PATTERNS = {
    "finance": r"stock|fund|market|finance|invoice|reimburse|财经|金融|股票|基金|行情|报销|发票",
    "travel": r"travel|trip|flight|hotel|ticket|map|route|旅行|出行|机票|酒店|路线|地图",
    "reading": r"book|paper|article|summary|reading|阅读|读书|论文|文章|摘要",
    "education": r"course|class|homework|exam|study|school|education|课程|作业|考试|学习|学校|教育",
    "health": r"health|doctor|hospital|medicine|sleep|exercise|健康|医生|医院|药|睡眠|运动",
    "work": r"work|task|project|meeting|document|code|git|python|typescript|工作|任务|项目|会议|文档|代码",
    "daily_life": r"life|home|family|food|shopping|日常|生活|家庭|吃饭|购物",
}


def page_history_summaries(
    *, user_id: str, page: int = 1, page_size: int = 12,
    category: str = "all", query: str = "", custom_categories: list[str] | None = None,
    project_assignments: dict[str, dict] | None = None, project_only: bool = False,
) -> dict[str, Any]:
    assignments = project_assignments or {}
    # Read the legacy log once, then prefer the canonical session store.
    legacy: dict[str, list[dict]] = defaultdict(list)
    for record in load_history_records(user_id=user_id, limit=None):
        session_id = record.get("session_id")
        if session_id:
            legacy[str(session_id)].append(record)
    ids = dict.fromkeys(["session", *list_session_ids(user_id=user_id), *legacy]) if not project_only else {}
    for session_id in assignments:
        legacy_id = session_id.replace("session_", "sess_", 1) if session_id.startswith("session_") else session_id
        if legacy_id not in ids:
            ids[session_id] = None
    custom = list(dict.fromkeys(custom_categories or []))
    if category.startswith("custom:") and category not in custom:
        custom.append(category)
    counts = dict.fromkeys(["all", "wechat-clawbot", *DOMAIN_PATTERNS, "other", *custom], 0)
    summaries = []
    for session_id in ids:
        if session_id.startswith("live_"):
            continue
        project = assignments.get(normalize_session_id(session_id))
        legacy_id = session_id.replace("session_", "sess_", 1) if project and session_id.startswith("session_") else session_id
        session = read_session_record(user_id=user_id, session_id=session_id)
        open_id = session_id
        if session is None and legacy_id != session_id:
            session = read_session_record(user_id=user_id, session_id=legacy_id)
            if session or legacy_id in legacy:
                open_id = legacy_id
        metadata = session.get("metadata") if session else None
        if isinstance(metadata, dict) and metadata.get("session_type") == "live_task":
            continue
        records = (history_records_from_session(session) if session else []) or legacy.get(session_id) or legacy.get(legacy_id, [])
        if not records and not project:
            continue
        first_user = next((r for r in records if r.get("type") in ("user_text", "asr_text")), {})
        first_assistant = next((r for r in records if r.get("type") == "final_result"), {})
        title = re.sub(r"\s+", " ", str(first_user.get("text") or first_assistant.get("text") or "")).strip()
        title = title[:38] + "..." if len(title) > 38 else title
        text = "\n".join(" ".join(str(r.get(key) or "") for key in ("agent_name", "source", "text")) for r in records).lower()
        combined = "\n".join(f"{r.get('type', '')} {r.get('agent_name', '')} {r.get('source', '')} {r.get('text', '')}" for r in records).lower()
        domain = next((name for name, pattern in DOMAIN_PATTERNS.items() if re.search(pattern, combined)), "other")
        wechat = bool(re.search(r"wechat|weixin|微信|clawbot|\[wechat:", text))
        categories = {"all", "wechat-clawbot" if wechat else domain}
        for key in custom:
            label = unquote(key.removeprefix("custom:")).lower()
            if label and label in text:
                categories.add(key)
        for key in categories:
            counts[key] += 1
        if category not in categories or query.strip().lower() not in title.lower():
            continue
        summaries.append({
            "id": open_id, "title": title, "category": domain, "isWechat": wechat,
            "updatedAt": max((str(r.get("time") or "") for r in records), default=project["added_at"] if project else ""),
            "recordCount": len(records), "project_id": project["project_id"] if project else None,
        })
    summaries.sort(key=lambda item: (item["updatedAt"], item["id"]), reverse=True)
    total = len(summaries)
    page_size = max(1, min(100, page_size))
    page = max(1, min(page, max(1, (total + page_size - 1) // page_size)))
    start = (page - 1) * page_size
    return {"sessions": summaries[start:start + page_size], "total": total, "page": page, "page_size": page_size, "category_counts": counts}
