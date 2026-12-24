from typing import Annotated

from fastapi import HTTPException, Query

from src.api.security import bind_user_id, current_user
from src.api.sys_api.history_api import _require_user_id
from src.common.conversation_projects import project_sessions
from src.common.history_summary import page_history_summaries


def get_history_summaries_api(
    user_id: str,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 12,
    category: str = "all",
    query: str = "",
    custom_categories: Annotated[list[str] | None, Query()] = None,
    project_id: Annotated[str | None, Query(max_length=64)] = None,
):
    user = _require_user_id(user_id)
    assignments = {}
    actor = current_user()
    if project_id or (actor and actor["user_id"] == user):
        bind_user_id(user, self_only=True)
        try:
            assignments = project_sessions(user, project_id or None)
        except KeyError as exc:
            raise HTTPException(404, "Project not found") from exc
    result = page_history_summaries(
        user_id=user, page=page, page_size=page_size,
        category=category, query=query, custom_categories=custom_categories,
        project_assignments=assignments, project_only=bool(project_id),
    )
    return {**result, "result_code": 0, "result_message": "Success"}
