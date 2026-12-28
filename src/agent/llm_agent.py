import datetime
import json
import yaml
from typing import Any, Dict, List, Optional, Union

from src.agent.agent_interface import Agent
from src.agent.base_agent import BaseAgent, agent_runtime_args_from_config
from src.agent.providers.llm.response import ThinkStreamFilter, strip_think_content
from src.agent.runtime.steering import SteeringUpdate
from src.agent.tools.base_tool import BaseTool
from src.common import logger
from src.common.citations import (
    annotate_used_citations, citation_prompt_instructions, citation_source_links,
    citations_from_session_context, format_kb_context,
)
from src.common.messages import ChunkMessage


class LLMAgent(BaseAgent):
    """A lightweight agent that streams direct LLM responses without tools."""

    @staticmethod
    def _without_knowledge_base_args(args: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        next_args = dict(args or {})
        next_args["use_knowledge_base"] = False
        next_args.pop("kb_id", None)
        next_args.pop("doc_ids", None)
        return next_args

    def __init__(
        self,
        user_id: str = "default_user",
        session_id: str = "default_session",
        name: str = "LLMAgent",
        description: str = "",
        instruction: str = "",
        memory: bool = False,
        tools: Optional[List[BaseTool]] = None,
        sub_agents: Optional[List[Agent]] = None,
        args: Optional[Dict[str, Any]] = None,
    ):
        agent_args = self._without_knowledge_base_args(args)
        super().__init__(
            user_id=user_id,
            session_id=session_id,
            name=name,
            description=description,
            instruction=instruction,
            memory=memory,
            args=agent_args,
        )
        logger.info("Initialized LLMAgent %s with tools and knowledge base disabled.", self.name)

    def generate(self, query: str, history: Optional[List[Dict[str, Any]]] = None):
        """Stream a direct LLM response without any tool-calling loop."""
        system_instruction = self._get_context(query, use_emotion=self.use_emotion, language=self.language)
        if self.args.get("_route_direct"):
            system_instruction += (
                "\n\nThis turn has no external retrieval or execution. Use information supplied in the conversation. "
                "When a task requires verifying current, private, or local facts or performing an action, "
                "state what you cannot verify or do. Ask for a source or missing detail when it would let you answer."
            )
        sources = citation_source_links(citations_from_session_context(history), user_id=self.user_id)
        if sources:
            system_instruction += "\n\n" + citation_prompt_instructions()
            if any(source.get("content") for source in sources):
                system_instruction += "\n\n## Session Attachment Sources\n" + format_kb_context([], sources)
        messages = self._build_messages(query, system_instruction, history=history)

        logger.info("LLMAgent generate called with %s messages.", len(messages))

        full_response_content = ""
        full_reasoning_content = ""
        emotion_value = None
        pending_emotion_text = ""
        think_filter = ThinkStreamFilter()

        try:
            response = self._call_llm(messages, steering=True, **self._reasoning_llm_kwargs(default=False))
            for chunk in response:
                if isinstance(chunk, SteeringUpdate):
                    if full_response_content:
                        citations = annotate_used_citations(full_response_content, sources)
                        if citations:
                            yield ChunkMessage(chunk_type="final_chunk", data_type="citations",
                                               content=json.dumps(citations, ensure_ascii=False),
                                               time=str(datetime.datetime.now()), agent_name=self.name)
                        self._persist_session_assistant_message(
                            full_response_content, reasoning_content=full_reasoning_content,
                            extra={"citations": citations} if citations else None,
                        )
                    full_response_content = full_reasoning_content = pending_emotion_text = ""
                    emotion_value = None
                    think_filter = ThinkStreamFilter()
                    query = chunk.messages[-1]["text"]
                    yield from chunk.chunks(self.name)
                    continue
                if not chunk.choices:
                    continue
                choice = chunk.choices[0]
                if not hasattr(choice, "delta"):
                    continue

                reasoning_delta = choice.delta.get("reasoning_content", "")
                if reasoning_delta:
                    full_reasoning_content += str(reasoning_delta)
                    if self._should_emit_reasoning_content():
                        yield ChunkMessage(
                            chunk_type="intermediate_chunk", data_type="reasoning_content",
                            content=str(reasoning_delta), time=str(datetime.datetime.now()), agent_name=self.name,
                        )
                if not choice.delta.content:
                    continue

                content = choice.delta.get("content", "")
                content = content.replace("\\n", "\n")
                content = think_filter.feed(content)
                if not content:
                    continue

                result = self._extract_emotion_from_stream(content, emotion_value, pending_emotion_text)
                emotion_value = result["emotion"]
                pending_emotion_text = result["pending_text"]
                if not result["emit"]:
                    continue

                full_response_content += result["content"]
                yield ChunkMessage(
                    chunk_type="final_chunk",
                    data_type="text",
                    content=result["content"],
                    time=str(datetime.datetime.now()),
                    agent_name=self.name,
                    emotion=emotion_value,
                )
        except Exception as e:
            logger.error("Error processing LLMAgent response: %s", e)
            yield ChunkMessage(
                chunk_type="final_chunk",
                data_type="text",
                content=f"Error processing response: {str(e)}",
                time=str(datetime.datetime.now()),
                agent_name=self.name,
            )
            return

        try:
            if full_response_content:
                full_response_content = strip_think_content(full_response_content) or ""
                citations = annotate_used_citations(full_response_content, sources)
                extra = {"citations": citations} if citations else {}
                if citations:
                    yield ChunkMessage(chunk_type="final_chunk", data_type="citations",
                                       content=json.dumps(citations, ensure_ascii=False),
                                       time=str(datetime.datetime.now()), agent_name=self.name)
                followup_questions = self._generate_followup_questions(query, full_response_content, history=history)
                if followup_questions:
                    extra["followup_questions"] = followup_questions
                    yield ChunkMessage(
                        chunk_type="final_chunk",
                        data_type="followup_questions",
                        content=json.dumps(followup_questions, ensure_ascii=False),
                        time=str(datetime.datetime.now()),
                        agent_name=self.name,
                    )
                self._persist_session_assistant_message(
                    full_response_content,
                    reasoning_content=full_reasoning_content,
                    extra=extra or None,
                )
                self._save_to_memory(
                    [
                        {"role": "system", "content": self.instruction},
                        {"role": "user", "content": query},
                        {"role": "assistant", "content": full_response_content},
                    ]
                )
                logger.info("Stored LLMAgent interaction to memory")
        except Exception as e:
            logger.warning("Failed to store LLMAgent memory: %s", e)

    @classmethod
    def from_config(
        cls,
        config: Union[Dict[str, Any], str] = None,
        user_id: str = "default_user",
        session_id: str = "default_session",
        args: Optional[Dict[str, Any]] = None,
    ) -> "LLMAgent":
        if config is None:
            raise ValueError("Config must be provided to create an agent.")

        if isinstance(config, str):
            with open(config, "r", encoding="utf-8") as f:
                config = yaml.safe_load(f)

        if not isinstance(config, dict):
            raise ValueError("Config must be a dictionary.")

        merged_args = agent_runtime_args_from_config(config, args)

        return cls(
            user_id=user_id,
            session_id=session_id,
            name=config.get("name", "llm_agent"),
            description=config.get("description", ""),
            instruction=config.get("instruction", ""),
            memory=config.get("memory", False),
            args=cls._without_knowledge_base_args(merged_args),
        )
