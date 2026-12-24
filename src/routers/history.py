from src.api.security import AuthorizedRoute
from fastapi import APIRouter

from src.api import append_history_api, delete_history_api, get_history_api, get_history_sessions_api
from src.api.sys_api.history_summary_api import get_history_summaries_api
from src.api.sys_api.history_api import get_branch_points, fork_conversation
from src.api.sys_api import projects_api

router = APIRouter(route_class=AuthorizedRoute)

router.post("/append")(append_history_api)
router.get("/records")(get_history_api)
router.get("/sessions")(get_history_sessions_api)
router.get("/session_summaries")(get_history_summaries_api)
router.delete("/delete")(delete_history_api)
router.get("/branch_points")(get_branch_points)
router.post("/branch")(fork_conversation)
router.get("/projects")(projects_api.list_projects)
router.post("/projects")(projects_api.create_project)
router.put("/projects/{project_id}")(projects_api.rename_project)
router.delete("/projects/{project_id}")(projects_api.delete_project)
router.post("/project_session")(projects_api.new_project_session)
router.get("/session_project")(projects_api.get_session_project)
router.put("/session_project")(projects_api.move_session)
