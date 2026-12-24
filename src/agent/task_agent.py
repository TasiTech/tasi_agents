from __future__ import annotations

from typing import Any, Dict, List, Optional

from src.agent.agent_interface import Agent
from src.agent.base_agent import response_language_instruction
from src.agent.prompt_builder import build_agent_prompt
from src.agent.loop_agent import LoopAgent
from src.agent.tools.base_tool import BaseTool


DEFAULT_NAME = "task_agent"
DEFAULT_DESCRIPTION = "A focused delegated task agent for spawned subtasks."
DEFAULT_INSTRUCTION = (
    "You are a delegated task agent. Complete the assigned subtask directly and "
    "return a concise result that the parent agent can use. Do not delegate again."
)


class TaskAgent(LoopAgent):
    def __init__(
        self,
        user_id: str = "default_user",
        session_id: str = "default_session",
        name: str = DEFAULT_NAME,
        description: str = DEFAULT_DESCRIPTION,
        instruction: str = DEFAULT_INSTRUCTION,
        memory: bool = False,
        tools: Optional[List[BaseTool]] = None,
        sub_agents: Optional[List[Agent]] = None,
        args: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            user_id=user_id,
            session_id=session_id,
            name=name,
            description=description,
            instruction=instruction,
            memory=memory,
            tools=tools or [],
            sub_agents=sub_agents or [],
            args=args,
        )

    def _get_context(self, query, use_emotion = False, language = None) -> str:
        emotion_instruction = ""
        if use_emotion:
            emotion_instruction = (
                "Additionally, consider the user's emotional state when formulating your response. "
                "If the user seems upset, anxious, or emotional, respond with empathy and understanding. "
                "Response your emotion selection first with prefix <EMOTION> and suffix </EMOTION>, "
                "then provide the answer. Possible emotion states include: "
                + ", ".join(self.emotionTypeList)
                + ", etc."
            )

        task_instruction = (
            f"{self.instruction.strip()}\n\n"
            "Subtask:\n"
            f"{query}\n\n"
            "Return only the useful result for the parent agent. If the task cannot be completed, "
            "state the blocker and the best available partial result."
        )
        return build_agent_prompt(
            agent_name=self.name,
            agent_kind="task",
            instruction=task_instruction,
            tools=self._visible_tools(),
            deferred_tools=self._tool_catalog().enabled,
            emotion_instruction=emotion_instruction,
            language_instruction=response_language_instruction(language),
        )

    @classmethod
    def default_config(cls) -> Dict[str, Any]:
        return {
            "name": DEFAULT_NAME,
            "description": DEFAULT_DESCRIPTION,
            "instruction": DEFAULT_INSTRUCTION,
            "memory": False,
            "tools": [],
            "sub_agents": [],
            "max_iterations": 3,
            "reasoning_enabled": False,
        }
