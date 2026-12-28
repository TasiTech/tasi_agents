from __future__ import annotations

from datetime import datetime
from typing import Annotated, Any, Literal, Optional
from zoneinfo import ZoneInfo

from fastapi import HTTPException, status
from pydantic import Field

from src.agent.cron import CronServiceRegistry
from src.agent.cron.types import CronJob, CronSchedule
from src.agent.live_agent_queue import live_agent_queue
from src.api.base_api import BaseRequest, BaseResponse, raise_http_exception
from src.common.constants import ConversationOperResultCode


TaskScheduleType = Literal["once", "interval", "daily", "weekly", "monthly"]


class CreateScheduledTaskRequest(BaseRequest):
    name: str
    prompt: str
    scheduleType: TaskScheduleType = "daily"
    runAt: str = ""
    intervalMinutes: int = 60
    scheduleHour: int = 9
    scheduleMinute: int = 0
    scheduleWeekdays: list[int] = Field(default_factory=list)
    scheduleMonthDays: list[int] = Field(default_factory=list)
    agentName: str = "loop_agent"
    sessionId: str = ""
    timezone: str = ""
    deliver: bool = True
    enabled: bool = True
    executionMode: str = "workspace"


class UpdateScheduledTaskRequest(BaseRequest):
    id: str
    name: Optional[str] = None
    prompt: Optional[str] = None
    scheduleType: Optional[TaskScheduleType] = None
    runAt: Optional[str] = None
    intervalMinutes: Optional[int] = None
    scheduleHour: Optional[int] = None
    scheduleMinute: Optional[int] = None
    scheduleWeekdays: Optional[list[int]] = None
    scheduleMonthDays: Optional[list[int]] = None
    agentName: Optional[str] = None
    sessionId: Optional[str] = None
    timezone: Optional[str] = None
    deliver: Optional[bool] = None
    enabled: Optional[bool] = None
    executionMode: Optional[str] = None


class DeleteScheduledTaskRequest(BaseRequest):
    id: str


class RunScheduledTaskRequest(BaseRequest):
    id: str


class ScheduledTasksResponse(BaseResponse):
    tasks: list[dict[str, Any]] = Field(default_factory=list)
    default_timezone: str = "Asia/Shanghai"


class ScheduledTaskResponse(BaseResponse):
    task: dict[str, Any] | None = None
    status: str = ""


class LiveQueueTasksResponse(BaseResponse):
    tasks: list[dict[str, Any]] = Field(default_factory=list)


def _require_user_id(user_id: Optional[str]) -> str:
    normalized_user_id = (user_id or "").strip()
    if not normalized_user_id:
        raise_http_exception(
            ConversationOperResultCode.CONVERSATION_RESULT_CODE_CREATE_FAILED,
            "user_id is required",
            status_code=status.HTTP_400_BAD_REQUEST,
        )
    return normalized_user_id


def _to_iso(ms: int | None, tz_name: str) -> str:
    if ms is None:
        return ""
    return datetime.fromtimestamp(ms / 1000, tz=ZoneInfo(tz_name)).isoformat()


def _parse_datetime_ms(value: str, tz_name: str) -> int:
    text = (value or "").strip()
    if not text:
        raise ValueError("runAt is required for one-time tasks")
    parsed = datetime.fromisoformat(text.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=ZoneInfo(tz_name))
    return int(parsed.timestamp() * 1000)


def _normalized_hour(value: int) -> int:
    if value < 0 or value > 23:
        raise ValueError("scheduleHour must be between 0 and 23")
    return value


def _normalized_minute(value: int) -> int:
    if value < 0 or value > 59:
        raise ValueError("scheduleMinute must be between 0 and 59")
    return value


def _normalized_weekdays(values: list[int]) -> list[int]:
    days = sorted({int(value) for value in values})
    if not days:
        days = [1]
    if any(value < 0 or value > 6 for value in days):
        raise ValueError("scheduleWeekdays values must be between 0 and 6")
    return days


def _normalized_month_days(values: list[int]) -> list[int]:
    days = sorted({int(value) for value in values})
    if not days:
        days = [1]
    if any(value < 1 or value > 31 for value in days):
        raise ValueError("scheduleMonthDays values must be between 1 and 31")
    return days


def _build_schedule(
    *,
    schedule_type: TaskScheduleType,
    run_at: str = "",
    interval_minutes: int = 60,
    schedule_hour: int = 9,
    schedule_minute: int = 0,
    schedule_weekdays: list[int] | None = None,
    schedule_month_days: list[int] | None = None,
    timezone: str = "Asia/Shanghai",
) -> CronSchedule:
    if schedule_type == "once":
        return CronSchedule(kind="at", at_ms=_parse_datetime_ms(run_at, timezone), tz=timezone)

    if schedule_type == "interval":
        minutes = max(1, int(interval_minutes or 1))
        return CronSchedule(kind="every", every_seconds=minutes * 60, tz=timezone)

    hour = _normalized_hour(int(schedule_hour))
    minute = _normalized_minute(int(schedule_minute))
    if schedule_type == "daily":
        return CronSchedule(kind="cron", expr=f"{minute} {hour} * * *", tz=timezone)
    if schedule_type == "weekly":
        weekdays = ",".join(str(day) for day in _normalized_weekdays(schedule_weekdays or []))
        return CronSchedule(kind="cron", expr=f"{minute} {hour} * * {weekdays}", tz=timezone)
    if schedule_type == "monthly":
        month_days = ",".join(str(day) for day in _normalized_month_days(schedule_month_days or []))
        return CronSchedule(kind="cron", expr=f"{minute} {hour} {month_days} * *", tz=timezone)

    raise ValueError(f"Unsupported schedule type: {schedule_type}")


def _derive_schedule(job: CronJob) -> dict[str, Any]:
    schedule = job.schedule
    tz_name = schedule.tz or "Asia/Shanghai"
    if schedule.kind == "at":
        return {
            "scheduleType": "once",
            "runAt": _to_iso(schedule.at_ms, tz_name),
            "timezone": tz_name,
        }
    if schedule.kind == "every":
        return {
            "scheduleType": "interval",
            "intervalMinutes": max(1, int((schedule.every_seconds or 60) / 60)),
            "timezone": tz_name,
        }
    if schedule.kind != "cron" or not schedule.expr:
        return {"scheduleType": "daily", "timezone": tz_name}

    fields = schedule.expr.split()
    if len(fields) != 5:
        return {"scheduleType": "daily", "timezone": tz_name, "customCron": schedule.expr}

    minute_text, hour_text, day_text, _month_text, weekday_text = fields
    try:
        schedule_hour = int(hour_text)
        schedule_minute = int(minute_text)
    except ValueError:
        return {"scheduleType": "daily", "timezone": tz_name, "customCron": schedule.expr}

    payload: dict[str, Any] = {
        "scheduleType": "daily",
        "scheduleHour": schedule_hour,
        "scheduleMinute": schedule_minute,
        "timezone": tz_name,
    }
    if weekday_text != "*":
        try:
            payload["scheduleType"] = "weekly"
            payload["scheduleWeekdays"] = [int(value) for value in weekday_text.split(",") if value]
        except ValueError:
            payload["scheduleType"] = "daily"
            payload["customCron"] = schedule.expr
    if day_text != "*":
        try:
            payload["scheduleType"] = "monthly"
            payload["scheduleMonthDays"] = [int(value) for value in day_text.split(",") if value]
        except ValueError:
            payload["scheduleType"] = "daily"
            payload["customCron"] = schedule.expr
    return payload


def _job_to_task(job: CronJob) -> dict[str, Any]:
    schedule_payload = _derive_schedule(job)
    tz_name = str(schedule_payload.get("timezone") or job.schedule.tz or "Asia/Shanghai")
    return {
        "id": job.id,
        "name": job.name,
        "prompt": job.message,
        "agentName": job.agent_name,
        "sessionId": job.session_id,
        "deliver": job.deliver,
        "enabled": job.enabled,
        "deleteAfterRun": job.delete_after_run,
        "executionMode": str((job.agent_args or {}).get("execution_mode") or "workspace"),
        "notifyByEmail": False,
        "notifyByWechat": False,
        "status": job.state.status,
        "isRunning": job.state.status == "running",
        "nextRunAt": _to_iso(job.state.next_run_at_ms, tz_name),
        "lastRunAt": _to_iso(job.state.last_run_at_ms, tz_name),
        "lastResult": job.state.last_result or "",
        "lastError": job.state.last_error or "",
        "lastStatus": job.state.last_status or "",
        "runCount": job.state.run_count,
        "createdAt": _to_iso(job.created_at_ms or None, tz_name),
        "updatedAt": _to_iso(job.state.last_run_at_ms or job.created_at_ms or None, tz_name),
        **schedule_payload,
    }


def _success(message: str) -> dict[str, Any]:
    return {
        "result_code": ConversationOperResultCode.CONVERSATION_RESULT_CODE_SUCCESS,
        "result_message": message,
    }


async def list_tasks_api(user_id: str):
    try:
        normalized_user_id = _require_user_id(user_id)
        service = CronServiceRegistry.get_service(normalized_user_id)
        tasks = [_job_to_task(job) for job in service.list_jobs()]
        tasks.sort(key=lambda task: str(task.get("nextRunAt") or task.get("createdAt") or ""), reverse=True)
        return ScheduledTasksResponse(tasks=tasks, default_timezone=service.default_timezone, **_success("Success"))
    except HTTPException as e:
        raise e
    except Exception as e:
        raise_http_exception(
            ConversationOperResultCode.CONVERSATION_RESULT_CODE_GET_INFO_FAILED,
            f"Failed to list scheduled tasks: {e}",
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )


async def create_task_api(req: Annotated[CreateScheduledTaskRequest, "CreateScheduledTaskRequest description"]):
    try:
        user_id = _require_user_id(req.user_id)
        service = CronServiceRegistry.get_service(user_id)
        schedule = _build_schedule(
            schedule_type=req.scheduleType,
            run_at=req.runAt,
            interval_minutes=req.intervalMinutes,
            schedule_hour=req.scheduleHour,
            schedule_minute=req.scheduleMinute,
            schedule_weekdays=req.scheduleWeekdays,
            schedule_month_days=req.scheduleMonthDays,
            timezone=req.timezone or service.default_timezone,
        )
        job = service.add_job(
            name=req.name.strip() or "Scheduled Task",
            message=req.prompt,
            schedule=schedule,
            deliver=req.deliver,
            agent_name=req.agentName,
            session_id=req.sessionId,
            agent_args={"execution_mode": req.executionMode},
            delete_after_run=False,
        )
        if not req.enabled:
            job = service.set_enabled(job.id, False) or job
        return ScheduledTaskResponse(task=_job_to_task(job), **_success("Task created successfully"))
    except HTTPException as e:
        raise e
    except ValueError as e:
        raise_http_exception(
            ConversationOperResultCode.CONVERSATION_RESULT_CODE_CREATE_FAILED,
            str(e),
            status_code=status.HTTP_400_BAD_REQUEST,
        )
    except Exception as e:
        raise_http_exception(
            ConversationOperResultCode.CONVERSATION_RESULT_CODE_CREATE_FAILED,
            f"Failed to create scheduled task: {e}",
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )


async def update_task_api(req: Annotated[UpdateScheduledTaskRequest, "UpdateScheduledTaskRequest description"]):
    try:
        user_id = _require_user_id(req.user_id)
        service = CronServiceRegistry.get_service(user_id)
        existing = service.get_job(req.id)
        if existing is None:
            raise_http_exception(
                ConversationOperResultCode.CONVERSATION_RESULT_CODE_NOT_EXIST,
                "Task not found",
                status_code=status.HTTP_404_NOT_FOUND,
            )

        schedule = None
        if any(
            value is not None
            for value in (
                req.scheduleType,
                req.runAt,
                req.intervalMinutes,
                req.scheduleHour,
                req.scheduleMinute,
                req.scheduleWeekdays,
                req.scheduleMonthDays,
                req.timezone,
            )
        ):
            current = _derive_schedule(existing)
            schedule_type = req.scheduleType or current.get("scheduleType") or "daily"
            schedule = _build_schedule(
                schedule_type=schedule_type,
                run_at=req.runAt if req.runAt is not None else str(current.get("runAt") or ""),
                interval_minutes=req.intervalMinutes if req.intervalMinutes is not None else int(current.get("intervalMinutes") or 60),
                schedule_hour=req.scheduleHour if req.scheduleHour is not None else int(current.get("scheduleHour") or 9),
                schedule_minute=req.scheduleMinute if req.scheduleMinute is not None else int(current.get("scheduleMinute") or 0),
                schedule_weekdays=req.scheduleWeekdays if req.scheduleWeekdays is not None else list(current.get("scheduleWeekdays") or []),
                schedule_month_days=req.scheduleMonthDays if req.scheduleMonthDays is not None else list(current.get("scheduleMonthDays") or []),
                timezone=req.timezone if req.timezone is not None else str(current.get("timezone") or "Asia/Shanghai"),
            )

        agent_args = None
        if req.executionMode is not None:
            agent_args = dict(existing.agent_args or {})
            agent_args["execution_mode"] = req.executionMode

        updated = service.update_job(
            req.id,
            name=req.name,
            message=req.prompt,
            schedule=schedule,
            deliver=req.deliver,
            agent_name=req.agentName,
            session_id=req.sessionId,
            enabled=req.enabled,
            agent_args=agent_args,
            delete_after_run=False if req.scheduleType is not None else None,
        )
        if updated is None:
            raise_http_exception(
                ConversationOperResultCode.CONVERSATION_RESULT_CODE_NOT_EXIST,
                "Task not found",
                status_code=status.HTTP_404_NOT_FOUND,
            )
        return ScheduledTaskResponse(task=_job_to_task(updated), **_success("Task updated successfully"))
    except HTTPException as e:
        raise e
    except ValueError as e:
        raise_http_exception(
            ConversationOperResultCode.CONVERSATION_RESULT_CODE_CREATE_FAILED,
            str(e),
            status_code=status.HTTP_400_BAD_REQUEST,
        )
    except Exception as e:
        raise_http_exception(
            ConversationOperResultCode.CONVERSATION_RESULT_CODE_CREATE_FAILED,
            f"Failed to update scheduled task: {e}",
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )


async def delete_task_api(req: Annotated[DeleteScheduledTaskRequest, "DeleteScheduledTaskRequest description"]):
    try:
        user_id = _require_user_id(req.user_id)
        result = CronServiceRegistry.get_service(user_id).remove_job(req.id)
        if result == "not_found":
            raise_http_exception(
                ConversationOperResultCode.CONVERSATION_RESULT_CODE_NOT_EXIST,
                "Task not found",
                status_code=status.HTTP_404_NOT_FOUND,
            )
        return BaseResponse(**_success("Task deleted successfully"))
    except HTTPException as e:
        raise e
    except Exception as e:
        raise_http_exception(
            ConversationOperResultCode.CONVERSATION_RESULT_CODE_CREATE_FAILED,
            f"Failed to delete scheduled task: {e}",
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )


async def run_task_now_api(req: Annotated[RunScheduledTaskRequest, "RunScheduledTaskRequest description"]):
    try:
        user_id = _require_user_id(req.user_id)
        service = CronServiceRegistry.get_service(user_id)
        run_status = service.run_job_now(req.id)
        if run_status == "not_found":
            raise_http_exception(
                ConversationOperResultCode.CONVERSATION_RESULT_CODE_NOT_EXIST,
                "Task not found",
                status_code=status.HTTP_404_NOT_FOUND,
            )
        task = service.get_job(req.id)
        return ScheduledTaskResponse(
            task=_job_to_task(task) if task else None,
            status=run_status,
            **_success("Task started" if run_status == "started" else "Task is already running"),
        )
    except HTTPException as e:
        raise e
    except Exception as e:
        raise_http_exception(
            ConversationOperResultCode.CONVERSATION_RESULT_CODE_CREATE_FAILED,
            f"Failed to run scheduled task: {e}",
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )


async def list_live_queue_tasks_api(user_id: str, limit: int = 50, session_id: str = ""):
    try:
        normalized_user_id = _require_user_id(user_id)
        tasks = live_agent_queue.list_tasks(normalized_user_id, limit=limit, session_id=session_id)
        return LiveQueueTasksResponse(tasks=tasks, **_success("Success"))
    except HTTPException as e:
        raise e
    except Exception as e:
        raise_http_exception(
            ConversationOperResultCode.CONVERSATION_RESULT_CODE_GET_INFO_FAILED,
            f"Failed to list live queue tasks: {e}",
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )
