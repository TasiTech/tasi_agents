from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, field_validator


class UsageQuota(BaseModel):
    model_config = ConfigDict(extra="forbid")

    daily_runs: int | None = Field(default=None, strict=True, ge=0, le=1_000_000_000)
    daily_model_calls: int | None = Field(default=None, strict=True, ge=0, le=1_000_000_000)
    daily_sandbox_jobs: int | None = Field(default=None, strict=True, ge=0, le=1_000_000_000)
    daily_mcp_calls: int | None = Field(default=None, strict=True, ge=0, le=1_000_000_000)
    daily_tokens: int | None = Field(default=None, strict=True, ge=0, le=1_000_000_000)
    monthly_tokens: int | None = Field(default=None, strict=True, ge=0, le=1_000_000_000)


class RunConcurrency(BaseModel):
    model_config = ConfigDict(extra="forbid")
    max_live_runs: int = Field(default=32, ge=1, le=128)
    max_live_runs_per_user: int = Field(default=4, ge=1, le=16)


class RuntimeSettings(RunConcurrency):
    approval_mode: Literal["off", "writes", "all"] = "off"
    allow: list[str] = Field(default_factory=list, max_length=64)
    ask: list[str] = Field(default_factory=list, max_length=64)
    deny: list[str] = Field(default_factory=list, max_length=64)
    approval_timeout_seconds: int = Field(default=900, ge=10, le=3600)
    max_run_seconds: int = Field(default=3600, ge=30, le=14400)
    max_events: int = Field(default=20000, ge=100, le=100000)
    max_event_mb: int = Field(default=32, ge=1, le=256)
    deferred_tools_enabled: bool = True
    deferred_tools_threshold: int = Field(default=8, ge=1, le=100)
    programmatic_tools_enabled: bool = False
    programmatic_max_calls: int = Field(default=64, ge=1, le=256)

    @field_validator("allow", "ask", "deny")
    @classmethod
    def patterns(cls, values):
        if any(not value.strip() or len(value) > 160 for value in values):
            raise ValueError("Tool patterns must contain between 1 and 160 characters")
        return list(dict.fromkeys(value.strip() for value in values))
