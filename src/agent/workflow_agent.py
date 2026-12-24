from __future__ import annotations

from typing import Any, Dict, Iterable, List, Optional, Union

import yaml

from src.agent.agent_interface import Agent
from src.agent.base_agent import BaseAgent, agent_runtime_args_from_config
from src.agent.tools.base_tool import BaseTool
from src.agent.workflow import WorkflowParser, WorkflowRunner
from src.common import logger
from src.common.messages import ChunkMessage


class WorkflowAgent(BaseAgent):
    """Agent shell for running configured low-code workflows."""

    def __init__(
        self,
        user_id: str = "default_user",
        session_id: str = "default_session",
        name: str = "WorkflowAgent",
        description: str = "",
        instruction: str = "",
        memory: bool = False,
        tools: Optional[List[BaseTool]] = None,
        sub_agents: Optional[List[Agent]] = None,
        args: Optional[Dict[str, Any]] = None,
        workflow: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            user_id=user_id,
            session_id=session_id,
            name=name,
            description=description,
            instruction=instruction,
            memory=memory,
            args=args,
        )
        self.workflow = dict(workflow or self.args.get("workflow") or {})
        self.tools = tools or []
        self.sub_agents = sub_agents or []
        self._runner = WorkflowRunner(agent=self, workflow=self.workflow)
        self._max_steps = self._runner.max_steps
        logger.info("Initialized WorkflowAgent %s with max_steps=%s", self.name, self._max_steps)

    def generate(self, query: str, history: Optional[List[Dict[str, Any]]] = None) -> Iterable[ChunkMessage]:
        self._runner = WorkflowRunner(agent=self, workflow=self.workflow)
        self._max_steps = self._runner.max_steps
        yield from self._runner.run(query=query, history=history)

    @classmethod
    def from_config(
        cls,
        config: Union[Dict[str, Any], str] = None,
        user_id: str = "default_user",
        session_id: str = "default_session",
        args: Optional[Dict[str, Any]] = None,
    ) -> "WorkflowAgent":
        if config is None:
            raise ValueError("Config must be provided to create an agent.")

        if isinstance(config, str):
            with open(config, "r", encoding="utf-8") as f:
                config = yaml.safe_load(f)

        if not isinstance(config, dict):
            raise ValueError("Config must be a dictionary.")

        merged_args = agent_runtime_args_from_config(config, args)
        for key in ("workflow", "max_steps"):
            if key in config and key not in merged_args:
                merged_args[key] = config[key]

        name = config.get("name", "WorkflowAgent")
        description = config.get("description", "")
        instruction = config.get("instruction", "")
        memory = config.get("memory", False)
        return cls(
            user_id=user_id,
            session_id=session_id,
            name=name,
            description=description,
            instruction=instruction,
            memory=memory,
            args=merged_args,
            workflow=config.get("workflow") if isinstance(config.get("workflow"), dict) else None,
        )


__all__ = ["WorkflowAgent", "WorkflowParser", "WorkflowRunner"]
