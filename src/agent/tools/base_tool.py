"""Base tool classes."""

from typing import Any

from pydantic import BaseModel


class ToolResult(BaseModel):
    """Tool execution result."""

    success: bool
    content: str | None = None
    error: str | None = None
    timed_out: bool = False
    exit_code: int | None = None
    stdout: str | None = None
    stderr: str | None = None
    truncated: bool = False

    @classmethod
    def from_process(cls, exit_code, stdout, stderr, *, content=None, error=None, timed_out=False, truncated=False):
        limit = 24000
        truncated = truncated or any(len(value or "") > limit for value in (stdout, stderr, content, error))
        return cls(success=exit_code == 0 and not error and not timed_out, exit_code=exit_code,
                   stdout=(stdout or "")[:limit], stderr=(stderr or "")[:limit],
                   content=content[:limit] if content else content, error=error[:limit] if error else error,
                   timed_out=timed_out, truncated=truncated)

    def model_text(self):
        content = self.content or ""
        if not self.success:
            error = self.error or "Tool execution failed"
            content = f"Error: {error}" + (f"\n\n{content}" if content and content not in error else "")
        if self.truncated:
            content += "\n[Tool output truncated]"
        return content


class BaseTool:
    """Base class for all tools."""

    @property
    def type(self) -> str:
        """Tool type."""
        return "tool"

    @property
    def name(self) -> str:
        """Tool name."""
        raise NotImplementedError

    @property
    def description(self) -> str:
        """Tool description."""
        raise NotImplementedError

    @property
    def parameters(self) -> dict[str, Any]:
        """Tool parameters schema (JSON Schema format)."""
        raise NotImplementedError

    async def execute(self, *args, **kwargs) -> ToolResult:  # type: ignore
        """Execute the tool with arbitrary arguments."""
        raise NotImplementedError

    def to_anthropic_schema(self) -> dict[str, Any]:
        """Convert tool to Anthropic tool schema."""
        return {
            "name": self.name,
            "description": self.description,
            "input_schema": self.parameters,
        }

    def to_openai_schema(self) -> dict[str, Any]:
        """Convert tool to OpenAI tool schema."""
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": self.parameters,
            },
        }
