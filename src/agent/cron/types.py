from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Literal

from src.agent.runtime.context import without_sandbox_overrides


CronScheduleKind = Literal["every", "cron", "at"]
CronJobStatus = Literal["idle", "running", "success", "failed"]


@dataclass
class CronSchedule:
    kind: CronScheduleKind
    every_seconds: int | None = None
    expr: str | None = None
    tz: str | None = None
    at_ms: int | None = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "CronSchedule":
        return cls(
            kind=data["kind"],
            every_seconds=data.get("every_seconds"),
            expr=data.get("expr"),
            tz=data.get("tz"),
            at_ms=data.get("at_ms"),
        )


@dataclass
class CronJobState:
    status: CronJobStatus = "idle"
    last_run_at_ms: int | None = None
    next_run_at_ms: int | None = None
    last_status: str | None = None
    last_error: str | None = None
    last_result: str | None = None
    run_count: int = 0

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any] | None) -> "CronJobState":
        payload = data or {}
        return cls(
            status=payload.get("status", "idle"),
            last_run_at_ms=payload.get("last_run_at_ms"),
            next_run_at_ms=payload.get("next_run_at_ms"),
            last_status=payload.get("last_status"),
            last_error=payload.get("last_error"),
            last_result=payload.get("last_result"),
            run_count=int(payload.get("run_count", 0) or 0),
        )


@dataclass
class CronJob:
    id: str
    name: str
    message: str
    schedule: CronSchedule
    user_id: str
    agent_name: str = "loop_agent"
    session_id: str = ""
    deliver: bool = True
    enabled: bool = True
    delete_after_run: bool = False
    created_at_ms: int = 0
    agent_args: dict[str, Any] = field(default_factory=dict)
    state: CronJobState = field(default_factory=CronJobState)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        payload["schedule"] = self.schedule.to_dict()
        payload["state"] = self.state.to_dict()
        return payload

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "CronJob":
        return cls(
            id=data["id"],
            name=data["name"],
            message=data["message"],
            schedule=CronSchedule.from_dict(data["schedule"]),
            user_id=data["user_id"],
            agent_name=data.get("agent_name", "loop_agent"),
            session_id=data.get("session_id", ""),
            deliver=bool(data.get("deliver", True)),
            enabled=bool(data.get("enabled", True)),
            delete_after_run=bool(data.get("delete_after_run", False)),
            created_at_ms=int(data.get("created_at_ms", 0) or 0),
            agent_args=without_sandbox_overrides(data.get("agent_args")),
            state=CronJobState.from_dict(data.get("state")),
        )
