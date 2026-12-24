from __future__ import annotations

import time
import uuid
from pathlib import Path

from src.agent.cron.service import CronServiceRegistry
from src.api.sys_api.tasks_api import (
    CreateScheduledTaskRequest,
    DeleteScheduledTaskRequest,
    RunScheduledTaskRequest,
    UpdateScheduledTaskRequest,
    create_task_api,
    delete_task_api,
    list_tasks_api,
    run_task_now_api,
    update_task_api,
)
from src.common import g_config


def test_tasks_api_create_list_update_run_and_delete():
    workspace_dir = _make_local_tmp_dir("tasks_api")
    original_workspace = dict(g_config.get("workspace", {}) or {})
    original_cron = dict(g_config.get("cron", {}) or {})
    g_config["workspace"] = {"base_path": str(workspace_dir)}
    g_config["cron"] = {"timezone": "Asia/Shanghai", "poll_interval_seconds": 0.2}
    CronServiceRegistry.stop_all()

    try:
        create_resp = _run_async(
            create_task_api(
                CreateScheduledTaskRequest(
                    user_id="tester",
                    name="weekly report",
                    prompt="prepare report",
                    scheduleType="weekly",
                    scheduleHour=10,
                    scheduleMinute=15,
                    scheduleWeekdays=[1, 3],
                    agentName="loop_agent",
                    executionMode="workspace",
                )
            )
        )
        assert create_resp.result_code == 0
        assert create_resp.task is not None
        task_id = create_resp.task["id"]
        assert create_resp.task["scheduleType"] == "weekly"

        list_resp = _run_async(list_tasks_api(user_id="tester"))
        assert list_resp.result_code == 0
        assert [task["id"] for task in list_resp.tasks] == [task_id]

        update_resp = _run_async(update_task_api(UpdateScheduledTaskRequest(user_id="tester", id=task_id, enabled=False)))
        assert update_resp.result_code == 0
        assert update_resp.task is not None
        assert update_resp.task["enabled"] is False

        service = CronServiceRegistry.get_service("tester")
        service._run_agent_job = lambda job: "task-ok"
        run_resp = _run_async(run_task_now_api(RunScheduledTaskRequest(user_id="tester", id=task_id)))
        assert run_resp.result_code == 0
        assert run_resp.status in {"started", "running"}

        for _ in range(20):
            snapshot = service.get_job(task_id)
            if snapshot and snapshot.state.run_count == 1:
                break
            time.sleep(0.05)
        snapshot = service.get_job(task_id)
        assert snapshot is not None
        assert snapshot.state.last_result == "task-ok"

        delete_resp = _run_async(delete_task_api(DeleteScheduledTaskRequest(user_id="tester", id=task_id)))
        assert delete_resp.result_code == 0
        assert _run_async(list_tasks_api(user_id="tester")).tasks == []
    finally:
        CronServiceRegistry.stop_all()
        g_config["workspace"] = original_workspace
        g_config["cron"] = original_cron


def _run_async(coro):
    import asyncio

    return asyncio.run(coro)


def _make_local_tmp_dir(prefix: str) -> Path:
    target = (Path.cwd() / ".tmp" / f"{prefix}_{uuid.uuid4().hex[:8]}").resolve()
    target.mkdir(parents=True, exist_ok=True)
    return target
