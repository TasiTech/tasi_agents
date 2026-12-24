from __future__ import annotations

import time
import uuid
from pathlib import Path

from src.agent.cron.service import CronExecutionContext, CronService, CronServiceRegistry, _next_cron_run_ms, is_cron_execution_active
from src.agent.cron.types import CronJob, CronSchedule
from src.agent.tools.cron_tool import CronTool
from src.common import g_config


def test_next_cron_run_ms_handles_basic_expression():
    after_ms = int(time.mktime((2026, 4, 8, 8, 15, 0, 0, 0, 0))) * 1000
    next_run_ms = _next_cron_run_ms("30 8 * * *", "Asia/Shanghai", after_ms)
    assert next_run_ms is not None
    assert next_run_ms > after_ms


def test_cron_tool_add_list_remove():
    workspace_dir = _make_local_tmp_dir("cron_tool")
    original_workspace = dict(g_config.get("workspace", {}) or {})
    original_cron = dict(g_config.get("cron", {}) or {})
    g_config["workspace"] = {"base_path": str(workspace_dir)}
    g_config["cron"] = {"timezone": "Asia/Shanghai", "poll_interval_seconds": 0.2}

    try:
        tool = CronTool(user_id="tester")

        add_result = _run_async(
            tool.execute(
                action="add",
                name="daily-brief",
                message="生成今天的日报",
                cron_expr="0 9 * * *",
                user_id="tester",
                agent_name="loop_agent",
                session_id="session_1",
            )
        )
        assert add_result.success

        list_result = _run_async(tool.execute(action="list", user_id="tester"))
        assert list_result.success
        assert "daily-brief" in (list_result.content or "")

        job_id = _extract_job_id(add_result.content or "")
        remove_result = _run_async(tool.execute(action="remove", user_id="tester", job_id=job_id))
        assert remove_result.success

        empty_result = _run_async(tool.execute(action="list", user_id="tester"))
        assert empty_result.success
        assert empty_result.content == "No scheduled jobs."
    finally:
        CronServiceRegistry.stop_all()
        g_config["workspace"] = original_workspace
        g_config["cron"] = original_cron


def test_cron_context_blocks_nested_schedule():
    workspace_dir = _make_local_tmp_dir("cron_context")
    original_workspace = dict(g_config.get("workspace", {}) or {})
    g_config["workspace"] = {"base_path": str(workspace_dir)}

    try:
        tool = CronTool(user_id="tester")
        with CronExecutionContext():
            assert is_cron_execution_active() is True
            result = _run_async(
                tool.execute(
                    action="add",
                    message="不应该被创建",
                    every_seconds=30,
                    user_id="tester",
                )
            )
        assert result.success is False
        assert "cannot schedule new jobs" in (result.error or "")
    finally:
        CronServiceRegistry.stop_all()
        g_config["workspace"] = original_workspace


def test_cron_service_update_toggle_and_run_now():
    storage_dir = _make_local_tmp_dir("cron_service") / "cron"
    service = CronService(user_id="tester", storage_dir=storage_dir, poll_interval_seconds=0.2)
    service._run_agent_job = lambda job: "manual-ok"

    try:
        job = service.add_job(
            name="old",
            message="old message",
            schedule=CronSchedule(kind="every", every_seconds=3600),
            agent_name="loop_agent",
            agent_args={"sandbox_mode": "disabled", "execution_mode": "auto"},
        )
        assert job.agent_args == {"execution_mode": "auto"}

        updated = service.update_job(
            job.id,
            name="new",
            message="new message",
            schedule=CronSchedule(kind="cron", expr="15 10 * * *", tz="Asia/Shanghai"),
            enabled=False,
            agent_args={"sandbox_workspace_scope": "user", "execution_mode": "manual"},
        )
        assert updated is not None
        assert updated.agent_args == {"execution_mode": "manual"}
        assert updated.name == "new"
        assert updated.message == "new message"
        assert updated.enabled is False
        assert updated.schedule.expr == "15 10 * * *"

        enabled = service.set_enabled(job.id, True)
        assert enabled is not None
        assert enabled.enabled is True

        assert service.run_job_now(job.id) == "started"
        for _ in range(20):
            snapshot = service.get_job(job.id)
            if snapshot and snapshot.state.run_count == 1:
                break
            time.sleep(0.05)

        snapshot = service.get_job(job.id)
        assert snapshot is not None
        assert snapshot.state.last_status == "success"
        assert snapshot.state.last_result == "manual-ok"
        assert snapshot.state.run_count == 1
    finally:
        service.stop()


def test_saved_cron_job_drops_legacy_execution_overrides():
    job = CronJob.from_dict({
        "id": "old", "name": "report", "user_id": "alice", "message": "Review",
        "schedule": {"kind": "every", "every_seconds": 3600},
        "sandbox_mode": "disabled",
        "agent_args": {"sandbox_workspace_scope": "user", "_sandbox_mode": "native", "temperature": 0.5},
    })
    assert "sandbox_mode" not in job.to_dict()
    assert job.agent_args == {"temperature": 0.5}


def _extract_job_id(text: str) -> str:
    marker = "(id: "
    start = text.index(marker) + len(marker)
    end = text.index(")", start)
    return text[start:end]


def _run_async(coro):
    import asyncio

    return asyncio.run(coro)


def _make_local_tmp_dir(prefix: str) -> Path:
    target = (Path.cwd() / ".tmp" / f"{prefix}_{uuid.uuid4().hex[:8]}").resolve()
    target.mkdir(parents=True, exist_ok=True)
    return target
