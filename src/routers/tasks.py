from src.api.security import AuthorizedRoute
from fastapi import APIRouter

from src.api import create_task_api, delete_task_api, list_live_queue_tasks_api, list_tasks_api, run_task_now_api, update_task_api


router = APIRouter(route_class=AuthorizedRoute)

router.get("/list")(list_tasks_api)
router.post("/create")(create_task_api)
router.put("/update")(update_task_api)
router.delete("/delete")(delete_task_api)
router.post("/run_now")(run_task_now_api)
router.get("/live_queue")(list_live_queue_tasks_api)
