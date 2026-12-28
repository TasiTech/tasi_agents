import datetime
import json
import yaml
from typing import Any, Dict, List, Optional, Union

from src.agent.agent_interface import Agent
from src.agent.base_agent import BaseAgent, agent_runtime_args_from_config
from src.agent.providers.llm.response import ThinkStreamFilter, strip_think_content
from src.agent.runtime.steering import SteeringUpdate, checkpoint
from src.agent.tools.base_tool import BaseTool
from src.common import g_config, logger
from src.common.citations import (
    annotate_used_citations,
    CitationTextStreamFilter,
    citation_title,
    citation_source_links,
    citation_prompt_instructions,
    citations_from_kb_references,
    citations_from_session_context,
    format_kb_context,
    merge_citations,
    normalize_answer_citation_markers,
)
from src.common.messages import ChunkMessage
from src.knowledge_base.knowledge_base_client import KnowledgeBaseClient


class RAGAgent(BaseAgent):
    """Retrieve once from KB, then answer in KB-only or KB-priority mode."""

    def __init__(
        self,
        user_id: str = "default_user",
        session_id: str = "default_session",
        name: str = "RAGAgent",
        description: str = "",
        instruction: str = "",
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
            args=args,
        )
        retrieval_cfg = g_config.get("knowledge_base", {}).get("retrieval", {})
        retrieval_args = self.args.get("retrieval") if isinstance(self.args.get("retrieval"), dict) else {}
        self.kb_server = g_config.get("knowledge_base", {}).get("server_url", "http://localhost:10706")
        self.use_knowledge_base = self.args.get("use_knowledge_base") is not False
        self.knowledge_base_only = self.args.get("knowledge_base_only") is not False
        self.default_kb_id = self.args.get("kb_id") or retrieval_args.get("kb_id") or f"kb_{self.user_id}"
        configured_kb_ids = self.args.get("kb_ids", retrieval_args.get("kb_ids"))
        self.default_kb_ids = (
            list(dict.fromkeys(value.strip() for value in configured_kb_ids if isinstance(value, str) and value.strip()))
            if isinstance(configured_kb_ids, list) else [self.default_kb_id]
        )
        self.use_knowledge_base = self.use_knowledge_base and bool(self.default_kb_ids)
        if self.default_kb_ids:
            self.default_kb_id = self.default_kb_ids[0]
        self.default_doc_ids = self.args.get("doc_ids") or retrieval_args.get("doc_ids") or []
        self.default_top_k = int(self.args.get("top_k", retrieval_args.get("top_k", retrieval_cfg.get("top_k", 3))))
        self.default_retrieval_type = self.args.get(
            "retrieval_type",
            retrieval_args.get("type", retrieval_args.get("retrieval_type", retrieval_cfg.get("type", "rt_vector"))),
        )
        self.default_retrieval_threshold = float(
            self.args.get(
                "retrieval_threshold",
                retrieval_args.get("threshold", retrieval_args.get("retrieval_threshold", retrieval_cfg.get("threshold", 0.1))),
            )
        )
        self.refusal_instruction = str(
            self.args.get("refusal_instruction") or self.args.get("response_instruction") or ""
        ).strip()
        logger.info(
            "Initialized RAGAgent %s with kb_id=%s top_k=%s retrieval_type=%s",
            self.name,
            self.default_kb_id,
            self.default_top_k,
            self.default_retrieval_type,
        )

    def _retrieve_references(self, query: str) -> List[Dict[str, Any]]:
        if not self.use_knowledge_base:
            logger.info("RAGAgent %s skipped retrieval because knowledge base is disabled for this chat", self.name)
            return []

        kb_client = KnowledgeBaseClient(self.kb_server)
        reference_list: List[Dict[str, Any]] = []
        for kb_id in self.default_kb_ids:
            response = kb_client.retrieve(
                self.user_id, kb_id, query, self.default_doc_ids, self.default_top_k,
                self.default_retrieval_type, self.default_retrieval_threshold,
            )
            for reference in response.get("reference_list", []) if isinstance(response, dict) else []:
                if not isinstance(reference, dict):
                    continue
                item = dict(reference)
                item["metadata"] = dict(item.get("metadata") or {})
                item["metadata"]["kb_id"] = kb_id
                reference_list.append(item)
        return reference_list

    @staticmethod
    def _format_references(reference_list: List[Dict[str, Any]], citations: Optional[List[Dict[str, Any]]] = None) -> str:
        if citations is None:
            citations = citations_from_kb_references(reference_list)
        return format_kb_context(reference_list, citations)

    @staticmethod
    def _format_session_sources(citations: List[Dict[str, Any]]) -> str:
        sections: List[str] = []
        for citation in citations:
            content = str(citation.get("content") or "").strip()
            if content:
                sections.append(f"Citation ID: {citation['id']} | {citation_title(citation)}\n{content}")
        return "\n\n".join(sections)

    def generate(self, query: str, history: Optional[List[Dict[str, Any]]] = None):
        """Retrieve from KB once, then answer directly with the LLM."""
        logger.info("RAGAgent received query: %s", query)

        retrieval_error = None
        try:
            reference_list = self._retrieve_references(query)
        except Exception as e:
            logger.error("RAGAgent retrieval failed: %s", e)
            reference_list = []
            retrieval_error = str(e)

        # Retrieval can be a slow first step. Apply new input before deciding
        # there are no matching sources and returning a refusal.
        update = checkpoint(self)
        if update.messages:
            history = [*(history or []), {"role": "user", "content": query}]
            query = "\n".join(item["text"] for item in update.messages)
            yield from update.chunks(self.name)
            try:
                reference_list = self._retrieve_references(query)
                retrieval_error = None
            except Exception as e:
                logger.error("RAGAgent updated retrieval failed: %s", type(e).__name__)
                reference_list = []
                retrieval_error = str(e)

        kb_citations = citations_from_kb_references(reference_list)
        session_citations = citations_from_session_context(history)
        citations = citation_source_links(merge_citations(kb_citations, session_citations), user_id=getattr(self, "user_id", ""))
        citation_status = None
        if not citations:
            if getattr(self, "use_knowledge_base", True) is False:
                citation_status = {"state": "disabled", "message": "知识库检索已关闭，本次回答没有可引用来源。"}
            elif retrieval_error:
                citation_status = {"state": "unavailable", "message": "知识库检索失败，未能获取引用来源。请检查检索服务和模型访问配置。"}
            else:
                citation_status = {"state": "empty", "message": "当前知识库未检索到相关文档，本次回答没有可引用来源。"}
        kb_context = self._format_references(reference_list)
        session_context = self._format_session_sources(session_citations)
        has_retrieved_context = bool(citations) and (
            kb_context != "No relevant knowledge base content was retrieved." or bool(session_context)
            or any(source["type"] == "image_attachment" for source in session_citations)
        )
        system_instruction = self._get_context(query, use_emotion=self.use_emotion, language=self.language)
        refusal_instruction = getattr(self, "refusal_instruction", "").strip()
        knowledge_base_only = getattr(self, "knowledge_base_only", True)
        if getattr(self, "use_knowledge_base", True):
            if has_retrieved_context:
                if knowledge_base_only and refusal_instruction:
                    system_instruction += f"\n\n## Refusal Policy\n{refusal_instruction}"
                answering_rule = (
                    "Answer only with the retrieved knowledge base context. "
                    "If the context is insufficient, follow the refusal policy instead of using general model knowledge."
                    if knowledge_base_only
                    else "Use the retrieved knowledge base context as the primary source. "
                    "If you add general model knowledge, make that clear in the answer."
                )
                system_instruction += (
                    "\n\n## Knowledge Base Answering Rules\n"
                    f"{answering_rule}\n"
                    f"{citation_prompt_instructions()}\n\n"
                    "## Retrieved Knowledge Base Context\n"
                    f"{kb_context}"
                )
                if session_context:
                    system_instruction += (
                        "\n\n## Session Attachment Sources\n"
                        f"{session_context}"
                    )
            else:
                if knowledge_base_only:
                    refusal_text = (
                        refusal_instruction
                        or "The knowledge base does not contain enough information to answer this question."
                    )
                    yield ChunkMessage(
                        chunk_type="final_chunk",
                        data_type="text",
                        content=refusal_text,
                        time=str(datetime.datetime.now()),
                        agent_name=self.name,
                    )
                    try:
                        yield ChunkMessage(chunk_type="final_chunk", data_type="citations", content=json.dumps({"citations": [], "citation_status": citation_status}, ensure_ascii=False), time=str(datetime.datetime.now()), agent_name=self.name)
                        self._persist_session_assistant_message(refusal_text, extra={"citation_status": citation_status})
                        self._save_to_memory(
                            [
                                {"role": "system", "content": self.instruction},
                                {"role": "user", "content": query},
                                {"role": "assistant", "content": refusal_text},
                            ]
                        )
                    except Exception as e:
                        logger.warning("Failed to store RAGAgent refusal to memory: %s", e)
                    return
                system_instruction += (
                    "\n\n## Knowledge Base Answering Rules\n"
                    "No relevant knowledge base content was retrieved. "
                    "Answer the user's question using your general model knowledge, and do not claim the answer came from the knowledge base."
                )
        if not getattr(self, "use_knowledge_base", True) and session_citations:
            system_instruction += "\n\n" + citation_prompt_instructions()
            if session_context:
                system_instruction += "\n\n## Session Attachment Sources\n" + session_context
        messages = self._build_messages(query, system_instruction, history=history)

        full_response_content = ""
        full_reasoning_content = ""
        emotion_value = None
        pending_emotion_text = ""
        citation_text_filter = CitationTextStreamFilter()
        think_filter = ThinkStreamFilter()

        try:
            response = self._call_llm(messages, steering=True, **self._reasoning_llm_kwargs(default=False))
            for chunk in response:
                if isinstance(chunk, SteeringUpdate):
                    if full_response_content:
                        self._persist_session_assistant_message(full_response_content, reasoning_content=full_reasoning_content)
                    full_response_content = full_reasoning_content = pending_emotion_text = ""
                    emotion_value = None
                    citation_text_filter = CitationTextStreamFilter()
                    think_filter = ThinkStreamFilter()
                    query = "\n".join(item["text"] for item in chunk.messages)
                    yield from chunk.chunks(self.name)
                    try:
                        references = self._retrieve_references(query)
                        if references:
                            citations = citation_source_links(merge_citations(citations, citations_from_kb_references(references)),
                                                              user_id=self.user_id)
                            messages[0]["content"] += "\n\n## Sources for the new user input\n" + self._format_references(references, citations)
                            citation_status = None
                    except Exception as e:
                        logger.error("RAGAgent updated retrieval failed: %s", type(e).__name__)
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

                content_to_emit = citation_text_filter.feed(strip_think_content(result["content"]) or "")
                if not content_to_emit:
                    continue

                full_response_content += content_to_emit
                yield ChunkMessage(
                    chunk_type="final_chunk",
                    data_type="text",
                    content=content_to_emit,
                    time=str(datetime.datetime.now()),
                    agent_name=self.name,
                    emotion=emotion_value,
                )
            remaining_text = citation_text_filter.finish()
            if remaining_text:
                full_response_content += remaining_text
                yield ChunkMessage(
                    chunk_type="final_chunk",
                    data_type="text",
                    content=remaining_text,
                    time=str(datetime.datetime.now()),
                    agent_name=self.name,
                    emotion=emotion_value,
                )
        except Exception as e:
            logger.error("Error processing RAGAgent response: %s", e)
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
                full_response_content = normalize_answer_citation_markers(full_response_content, citations)
                annotated_citations = annotate_used_citations(full_response_content, citations)
                if annotated_citations or citation_status:
                    yield ChunkMessage(
                        chunk_type="final_chunk",
                        data_type="citations",
                        content=json.dumps(annotated_citations if annotated_citations else {"citations": [], "citation_status": citation_status}, ensure_ascii=False),
                        time=str(datetime.datetime.now()),
                        agent_name=self.name,
                    )
                followup_questions = self._generate_followup_questions(query, full_response_content, history=history)
                if followup_questions:
                    yield ChunkMessage(
                        chunk_type="final_chunk",
                        data_type="followup_questions",
                        content=json.dumps(followup_questions, ensure_ascii=False),
                        time=str(datetime.datetime.now()),
                        agent_name=self.name,
                    )
                message_extra: Dict[str, Any] = {"citation_status": citation_status} if citation_status else {}
                if annotated_citations:
                    message_extra["citations"] = annotated_citations
                if followup_questions:
                    message_extra["followup_questions"] = followup_questions
                self._persist_session_assistant_message(
                    full_response_content,
                    reasoning_content=full_reasoning_content,
                    extra=message_extra or None,
                )
                memory_messages = [
                    {"role": "system", "content": self.instruction},
                    {"role": "user", "content": query},
                    {
                        "role": "assistant",
                        "content": full_response_content,
                    },
                ]
                self._save_to_memory(memory_messages)
                logger.info("Stored RAGAgent interaction to memory")
        except Exception as e:
            logger.warning("Failed to store RAGAgent memory: %s", e)

    @classmethod
    def from_config(
        cls,
        config: Union[Dict[str, Any], str] = None,
        user_id: str = "default_user",
        session_id: str = "default_session",
        args: Optional[Dict[str, Any]] = None,
    ) -> "RAGAgent":
        if config is None:
            raise ValueError("Config must be provided to create an agent.")

        if isinstance(config, str):
            with open(config, "r", encoding="utf-8") as f:
                config = yaml.safe_load(f)

        if not isinstance(config, dict):
            raise ValueError("Config must be a dictionary.")

        merged_args = agent_runtime_args_from_config(config, args)
        if args and args.get("kb_id") and "kb_ids" not in args:
            merged_args["kb_ids"] = [args["kb_id"]]
        for key in (
            "kb_id",
            "kb_ids",
            "doc_ids",
            "retrieval",
            "top_k",
            "retrieval_type",
            "retrieval_threshold",
            "knowledge_base_only",
            "refusal_instruction",
            "response_instruction",
        ):
            if key in config and key not in merged_args:
                merged_args[key] = config[key]

        return cls(
            user_id=user_id,
            session_id=session_id,
            name=config.get("name", "rag_agent"),
            description=config.get("description", ""),
            instruction=config.get("instruction", ""),
            memory=config.get("memory", False),
            args=merged_args,
        )
