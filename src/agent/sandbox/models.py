from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class SandboxSettings(BaseModel):
    model_config = ConfigDict(extra="forbid")

    mode: Literal["disabled", "docker", "native"] = "disabled"
    image: str = "tasi-sandbox:latest"
    network_enabled: bool = False
    memory_mb: int = Field(default=512, ge=128, le=32768)
    cpu_limit: float = Field(default=1, ge=0.1, le=16)
    pids_limit: int = Field(default=128, ge=16, le=4096)
    timeout_seconds: int = Field(default=120, ge=1, le=3600)
    max_output_kb: int = Field(default=1024, ge=16, le=4096)
    idle_minutes: int = Field(default=30, ge=1, le=1440)
    workspace_scope: Literal["temporary", "user", "agent-user", "conversation"] = "conversation"
    max_concurrent_jobs: int = Field(default=4, ge=1, le=64)
    max_concurrent_per_user: int = Field(default=2, ge=1, le=64)
    max_pending_jobs: int = Field(default=128, ge=1, le=1024)
    max_pending_per_user: int = Field(default=16, ge=1, le=128)
    queue_timeout_seconds: int = Field(default=300, ge=1, le=3600)
    max_file_mb: int = Field(default=32, ge=1, le=256)

    @model_validator(mode="before")
    @classmethod
    def discard_legacy_agent_backends(cls, value):
        # Stored settings and previously opened admin pages may have this field.
        if isinstance(value, dict) and "agent_backends" in value:
            return {key: item for key, item in value.items() if key != "agent_backends"}
        return value

    @field_validator("image")
    @classmethod
    def image_reference(cls, value: str) -> str:
        value = value.strip()
        if not value or len(value) > 256 or any(c.isspace() or ord(c) < 32 for c in value):
            raise ValueError("Invalid Docker image reference")
        return value


class DeploymentVMSettings(SandboxSettings):
    """Status-only shape. SettingsRequest intentionally accepts only SandboxSettings."""
    mode: Literal["vm"] = "vm"
