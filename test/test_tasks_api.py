from __future__ import annotations

import time
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from fastapi import HTTPException

from src.agent.cron.service import CronService, CronServiceRegistry
from src.api.sys_api import tasks_api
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
from test.test_api_security import login, server


def test_tasks_api_create_list_update_run_and_delete(tmp_path):
    workspace_dir = tmp_path
    original_workspace = dict(g_config.get("workspace", {}) or {})
    original_cron = dict(g_config.get("cron", {}) or {})
    g_config["workspace"] = {"base_path": str(workspace_dir)}
    g_config["cron"] = {"timezone": "America/Los_Angeles", "poll_interval_seconds": 0.2}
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
        assert create_resp.task["timezone"] == "America/Los_Angeles"

        list_resp = _run_async(list_tasks_api(user_id="tester"))
        assert list_resp.result_code == 0
        assert list_resp.default_timezone == "America/Los_Angeles"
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


def test_task_schedule_variants_round_trip_and_invalid_updates_do_not_replace_the_schedule(
    server, monkeypatch, tmp_path,
):
    client, _, _, _ = server
    alice, bob = login(client), login(client, "bob")
    monkeypatch.setitem(g_config, "workspace", {"base_path": str(tmp_path)})
    monkeypatch.setattr(CronServiceRegistry, "_services", {})
    monkeypatch.setattr(CronService, "start", lambda _: None)
    body = {"user_id": "alice", "name": "Status check", "prompt": "Check the report", "enabled": False, "timezone": "UTC"}
    created = {}
    for schedule, expected in (
        ({"scheduleType": "once", "runAt": "2099-04-05T12:30:00"}, {"runAt": "2099-04-05T12:30:00+00:00"}),
        ({"scheduleType": "interval", "intervalMinutes": 15}, {"intervalMinutes": 15}),
        ({"scheduleType": "daily", "scheduleHour": 13, "scheduleMinute": 5}, {"scheduleHour": 13, "scheduleMinute": 5}),
        ({"scheduleType": "monthly", "scheduleMonthDays": [20, 2, 2]}, {"scheduleMonthDays": [2, 20]}),
    ):
        response = client.post("/tasks/create", headers=alice, json={**body, **schedule})
        assert response.status_code == 200, response.text
        task = response.json()["task"]
        assert task["scheduleType"] == schedule["scheduleType"] and task["timezone"] == "UTC" and not task["enabled"]
        assert {key: task[key] for key in expected} == expected
        created[task["scheduleType"]] = task["id"]

    task_id = created["monthly"]
    selector = {"user_id": "alice", "id": task_id}
    write = "/tasks/update"
    updated = client.put(write, headers=alice, json={**selector, "scheduleMonthDays": [4, 25], "executionMode": "workspace"})
    assert updated.status_code == 200, updated.text
    assert updated.json()["task"]["scheduleType"] == "monthly"
    assert updated.json()["task"]["scheduleMonthDays"] == [4, 25]
    for patch, message in (
        ({"scheduleType": "once"}, "runAt is required"),
        ({"scheduleHour": 24}, "scheduleHour"),
        ({"scheduleMinute": 60}, "scheduleMinute"),
        ({"scheduleMonthDays": [32]}, "scheduleMonthDays"),
        ({"scheduleType": "weekly", "scheduleWeekdays": [8]}, "scheduleWeekdays"),
    ):
        failed = client.put(write, headers=alice, json={**selector, **patch})
        assert failed.status_code == 400, (patch, failed.text)
        assert message in failed.json()["detail"]["result_message"]
    assert client.put(write, headers=bob, json={**selector, "enabled": True}).status_code == 403
    assert client.put(write, headers=bob, json={**selector, "user_id": "bob", "enabled": True}).status_code == 404
    assert client.post("/tasks/run_now", headers=bob, json={**selector, "user_id": "bob"}).status_code == 404
    assert client.request("DELETE", "/tasks/delete", headers=bob,
                          json={**selector, "user_id": "bob"}).status_code == 404
    listed = client.get("/tasks/list", headers=alice, params={"user_id": "alice"})
    assert listed.status_code == 200
    tasks = {task["id"]: task for task in listed.json()["tasks"]}
    assert set(tasks) == set(created.values())
    assert tasks[task_id]["scheduleMonthDays"] == [4, 25] and not tasks[task_id]["enabled"]


def test_task_storage_failure_returns_a_controlled_error_for_each_entry_point(server, monkeypatch):
    client, _, _, _ = server
    headers = login(client)
    storage = Mock(side_effect=OSError("fixture storage unavailable"))
    monkeypatch.setattr(CronServiceRegistry, "get_service", storage)
    monkeypatch.setattr(tasks_api.live_agent_queue, "list_tasks", storage)
    for method, route, options in (
        ("GET", "list", {}),
        ("POST", "create", {"json": {"name": "Status", "prompt": "Summarize"}}),
        ("PUT", "update", {"json": {"id": "task"}}),
        ("DELETE", "delete", {"json": {"id": "task"}}),
        ("POST", "run_now", {"json": {"id": "task"}}),
        ("GET", "live_queue", {}),
    ):
        response = client.request(method, f"/tasks/{route}", headers=headers, **options)
        assert response.status_code == 500, (route, response.text)
        assert "fixture storage unavailable" not in response.text
    assert storage.call_count == 6


def test_task_schedule_helpers_handle_legacy_cron_and_reject_invalid_account_and_type():
    for expression in (None, "0 12 *", "*/5 6 * * *", "0 12 * * MON-FRI", "0 12 L * *"):
        result = tasks_api._derive_schedule(SimpleNamespace(schedule=SimpleNamespace(kind="cron", expr=expression, tz="UTC")))
        assert result["scheduleType"] == "daily"
        assert result.get("customCron") == expression
    schedule = tasks_api._build_schedule(schedule_type="monthly", timezone="UTC")
    assert schedule.expr == "0 9 1 * *"
    assert tasks_api._normalized_weekdays([]) == [1]
    once = tasks_api._build_schedule(schedule_type="once", run_at="2099-01-01T00:00:00Z", timezone="UTC")
    assert once.at_ms > 0
    with pytest.raises(ValueError, match="Unsupported schedule type"):
        tasks_api._build_schedule(schedule_type="unsupported")
    with pytest.raises(HTTPException, match="user_id is required") as failed:
        _run_async(tasks_api.list_live_queue_tasks_api(""))
    assert failed.value.status_code == 400


def test_task_update_handles_task_removed_between_lookup_and_write(server, monkeypatch):
    client, _, _, _ = server
    headers = login(client)
    service = Mock()
    service.update_job.return_value = None
    monkeypatch.setattr(CronServiceRegistry, "get_service", lambda *_: service)
    result = client.put("/tasks/update", headers=headers, json={"id": "task", "name": "New name"})
    assert result.status_code == 404
    service.update_job.assert_called_once()
