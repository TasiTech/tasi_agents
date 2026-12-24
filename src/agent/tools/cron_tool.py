from __future__ import annotations

from datetime import datetime
from typing import Any
from zoneinfo import ZoneInfo

from src.agent.cron import CronSchedule, CronServiceRegistry, is_cron_execution_active
from src.agent.tools.base_tool import BaseTool, ToolResult
from src.agent.tools.workspace_paths import normalize_user_id


class CronTool(BaseTool):
    _CURRENT_AGENT_ALIASES = {"", "current", "current_agent", "self", "this"}

    def __init__(self, user_id: str | None = None) -> None:
        self._user_id = normalize_user_id(user_id)

    @property
    def name(self) -> str:
        return "cron"

    @property
    def description(self) -> str:
        return (
            "Schedule agent tasks with add, list, or remove actions. "
            "Supports every_seconds, cron_expr, or at."
        )

    @property
    def parameters(self) -> dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "action": {
                    "type": "string",
                    "description": "Action to perform",
                    "enum": ["add", "list", "remove"],
                },
                "name": {
                    "type": "string",
                    "description": "Optional short label for the scheduled job",
                },
                "message": {
                    "type": "string",
                    "description": "Instruction for the agent to execute when the job triggers",
                },
                "every_seconds": {
                    "type": "integer",
                    "description": "Recurring interval in seconds",
                    "minimum": 1,
                },
                "cron_expr": {
                    "type": "string",
                    "description": "Cron expression like '0 9 * * *'",
                },
                "tz": {
                    "type": "string",
                    "description": "IANA timezone for cron_expr or naive at values",
                },
                "at": {
                    "type": "string",
                    "description": "One-time ISO datetime like '2026-04-09T09:30:00'",
                },
                "job_id": {
                    "type": "string",
                    "description": "Job ID used by remove",
                },
                "deliver": {
                    "type": "boolean",
                    "description": "Whether to append execution result into history",
                    "default": True,
                },
                "agent_name": {
                    "type": "string",
                    "description": "Optional target agent name. Defaults to current agent.",
                },
                "session_id": {
                    "type": "string",
                    "description": "Optional target session id. Defaults to current session.",
                },
            },
            "required": ["action"],
        }

    async def execute(
        self,
        action: str,
        name: str | None = None,
        message: str = "",
        every_seconds: int | None = None,
        cron_expr: str | None = None,
        tz: str | None = None,
        at: str | None = None,
        job_id: str | None = None,
        deliver: bool = True,
        agent_name: str | None = None,
        session_id: str | None = None,
        user_id: str | None = None,
        agent_args: dict[str, Any] | None = None,
        **kwargs: Any,
    ) -> ToolResult:
        resolved_user_id = normalize_user_id(user_id or self._user_id)
        service = CronServiceRegistry.get_service(resolved_user_id)
        caller_agent_name = str(kwargs.get("caller_agent_name") or "").strip()
        caller_session_id = str(kwargs.get("caller_session_id") or "").strip()
        resolved_agent_name = self._resolve_target_agent_name(agent_name, caller_agent_name)
        resolved_session_id = str(session_id or caller_session_id or "").strip()

        if action == "add":
            if is_cron_execution_active():
                return ToolResult(success=False, error="Error: cannot schedule new jobs from within a cron job execution")
            try:
                job = self._add_job(
                    service=service,
                    name=name,
                    message=message,
                    every_seconds=every_seconds,
                    cron_expr=cron_expr,
                    tz=tz,
                    at=at,
                    deliver=deliver,
                    agent_name=resolved_agent_name,
                    session_id=resolved_session_id,
                    agent_args={
                        **dict(agent_args or {}),
                        "caller_agent_name": caller_agent_name or resolved_agent_name,
                        "caller_session_id": caller_session_id or resolved_session_id,
                    },
                )
            except Exception as exc:
                return ToolResult(success=False, error=str(exc))
            return ToolResult(success=True, content=f"Created job '{job.name}' (id: {job.id})")

        if action == "list":
            return ToolResult(success=True, content=self._list_jobs(service))

        if action == "remove":
            if not job_id:
                return ToolResult(success=False, error="Error: job_id is required for remove")
            result = service.remove_job(job_id)
            if result == "removed":
                return ToolResult(success=True, content=f"Removed job {job_id}")
            return ToolResult(success=False, error=f"Job {job_id} not found")

        return ToolResult(success=False, error=f"Unknown action: {action}")

    def _resolve_target_agent_name(self, agent_name: str | None, caller_agent_name: str) -> str:
        normalized = str(agent_name or "").strip()
        if normalized.lower() in self._CURRENT_AGENT_ALIASES:
            return caller_agent_name or "loop_agent"
        return normalized or caller_agent_name or "loop_agent"

    @staticmethod
    def _validate_timezone(tz_name: str | None) -> None:
        if not tz_name:
            return
        ZoneInfo(tz_name)

    def _add_job(
        self,
        *,
        service,
        name: str | None,
        message: str,
        every_seconds: int | None,
        cron_expr: str | None,
        tz: str | None,
        at: str | None,
        deliver: bool,
        agent_name: str,
        session_id: str,
        agent_args: dict[str, Any],
    ):
        if not message.strip():
            raise ValueError("Error: message is required for add")
        if tz and not (cron_expr or at):
            raise ValueError("Error: tz can only be used with cron_expr or at")
        self._validate_timezone(tz or service.default_timezone)

        delete_after_run = False
        if every_seconds:
            schedule = CronSchedule(kind="every", every_seconds=every_seconds)
        elif cron_expr:
            schedule = CronSchedule(kind="cron", expr=cron_expr, tz=tz or service.default_timezone)
        elif at:
            raw_dt = datetime.fromisoformat(at)
            if raw_dt.tzinfo is None:
                raw_dt = raw_dt.replace(tzinfo=ZoneInfo(tz or service.default_timezone))
            schedule = CronSchedule(kind="at", at_ms=int(raw_dt.timestamp() * 1000), tz=tz or service.default_timezone)
            delete_after_run = True
        else:
            raise ValueError("Error: either every_seconds, cron_expr, or at is required")

        return service.add_job(
            name=(name or message[:30]).strip() or "cron-job",
            message=message,
            schedule=schedule,
            deliver=deliver,
            agent_name=agent_name or "loop_agent",
            session_id=session_id,
            agent_args=agent_args,
            delete_after_run=delete_after_run,
        )

    @staticmethod
    def _format_timestamp(ms: int | None, tz_name: str) -> str:
        if ms is None:
            return "n/a"
        return datetime.fromtimestamp(ms / 1000, tz=ZoneInfo(tz_name)).isoformat()

    def _format_timing(self, schedule: CronSchedule, default_timezone: str) -> str:
        if schedule.kind == "every" and schedule.every_seconds:
            return f"every {schedule.every_seconds}s"
        if schedule.kind == "cron":
            return f"cron: {schedule.expr} ({schedule.tz or default_timezone})"
        if schedule.kind == "at":
            return f"at {self._format_timestamp(schedule.at_ms, schedule.tz or default_timezone)}"
        return schedule.kind

    def _list_jobs(self, service) -> str:
        jobs = service.list_jobs()
        if not jobs:
            return "No scheduled jobs."

        lines: list[str] = ["Scheduled jobs:"]
        for job in jobs:
            display_tz = job.schedule.tz or service.default_timezone
            lines.append(
                f"- {job.name} (id: {job.id}, {self._format_timing(job.schedule, service.default_timezone)})"
            )
            lines.append(f"  Agent: {job.agent_name}")
            if job.session_id:
                lines.append(f"  Session: {job.session_id}")
            if job.state.last_run_at_ms:
                last_line = f"  Last run: {self._format_timestamp(job.state.last_run_at_ms, display_tz)} - {job.state.last_status or 'unknown'}"
                if job.state.last_error:
                    last_line += f" ({job.state.last_error})"
                lines.append(last_line)
            if job.state.next_run_at_ms:
                lines.append(f"  Next run: {self._format_timestamp(job.state.next_run_at_ms, display_tz)}")
        return "\n".join(lines)
