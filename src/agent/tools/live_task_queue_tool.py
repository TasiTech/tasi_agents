from __future__ import annotations

import json
from typing import Any

from src.agent.live_agent_queue import live_agent_queue
from src.agent.tools.base_tool import BaseTool, ToolResult
from src.agent.tools.workspace_paths import normalize_user_id


class LiveTaskQueueTool(BaseTool):
    def __init__(self, user_id: str | None = None) -> None:
        self._user_id = normalize_user_id(user_id)

    @property
    def name(self) -> str:
        return "live_task_queue"

    @property
    def description(self) -> str:
        return (
            "Create a background loop_agent task for user requests that need complex multi-step work. "
            "Use only when the current system prompt / agent instruction says the request should be queued or delegated. "
            "Do not use for greetings, casual conversation, or simple questions."
        )

    @property
    def parameters(self) -> dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "task": {
                    "type": "string",
                    "description": "The full user request to run as a background task.",
                },
                "name": {
                    "type": "string",
                    "description": "A short label for the work queue item.",
                },
            },
            "required": ["task"],
        }

    async def execute(
        self,
        task: str,
        name: str = "",
        user_id: str | None = None,
        session_id: str | None = None,
        agent_name: str | None = None,
        agent_args: dict[str, Any] | None = None,
        history: list[dict[str, Any]] | None = None,
        **kwargs: Any,
    ) -> ToolResult:
        if not task.strip():
            return ToolResult(success=False, error="task is required")

        context_args = dict(agent_args or {})
        if int(context_args.get("live_queue_depth", 0) or 0) >= 1:
            return ToolResult(success=False, error="nested live queue tasks are not allowed")

        payload = live_agent_queue.enqueue(
            user_id=normalize_user_id(user_id or self._user_id),
            session_id=str(session_id or ""),
            task=task,
            name=name,
            agent_name=agent_name or "loop_agent",
            agent_args=context_args,
            history=history or [],
        )
        return ToolResult(success=True, content=json.dumps(payload, ensure_ascii=False))
