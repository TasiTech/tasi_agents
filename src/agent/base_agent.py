import datetime
import json
import os
import re
import sys
import threading
import yaml
from abc import ABC
from typing import Any, List, Optional, Dict, Union

sys.path.append(os.path.dirname(__file__))
sys.path.append(os.path.join(os.path.dirname(os.path.realpath(__file__)), ".."))


from src.agent.providers.llm import get_llm_provider
from src.agent.providers.llm.response import ThinkStreamFilter, strip_think_content
from src.common.messages import ChunkMessage
from src.common import logger, g_config
from src.common.constants import EmotionType
from src.agent.tools.workspace_paths import get_user_workspace_subdir, normalize_user_id
from src.common.citations import citations_from_session_context
from src.common.session_documents import (
    collect_session_image_content_parts,
    normalize_image_content_part,
    render_session_context_from_history,
    SESSION_CONTEXT_RECORD_TYPE,
)
from src.common.session_store import (
    append_session_event,
    append_session_message,
    append_system_prompt_history,
    update_session_usage,
)
from src.agent.memory import Memory
from src.agent.agent_interface import Agent
from src.agent.prompt_builder import build_agent_prompt
from src.agent.runtime.context import without_sandbox_overrides

g_memory_instances: Dict[str, Any] = {}
_REASONING_ARG_KEYS = ("reasoning_enabled", "enable_reasoning", "thinking_enabled", "enable_thinking")

def get_memory_instance(user_id: str = "default_user"):
    normalized_user_id = normalize_user_id(user_id)
    if normalized_user_id not in g_memory_instances:
        try:
            memory_dir = get_user_workspace_subdir(normalized_user_id, "mem", create=True)
            memory_path = str(memory_dir) if memory_dir is not None else "./data/faiss_memories"
            config = {
                "vector_store": {
                    "provider": "faiss",
                    "config": {
                        "collection_name": "my_memories",
                        "path": memory_path,
                        "distance_strategy": "euclidean",
                    }
                }
            }
            logger.info(f"Initializing Memory with config: {config}")
            if config:
                try:
                    g_memory_instances[normalized_user_id] = Memory.from_config(config)
                except AttributeError:
                    logger.error("Memory.from_config not available, trying direct initialization with config dict")
                    g_memory_instances[normalized_user_id] = Memory(config=config)
            else:
                g_memory_instances[normalized_user_id] = Memory()
            
            logger.info("Initialized shared Memory instance for user %s at %s.", normalized_user_id, memory_path)
        except Exception as e:
            logger.error(f"Failed to initialize Memory: {e}")
            # If memory init fails, we leave cache empty and return None
            return None
    return g_memory_instances.get(normalized_user_id)


def _log_safe_preview(value: Any, limit: int = 200) -> str:
    text = "" if value is None else str(value)
    preview = text[:limit].encode("ascii", errors="backslashreplace").decode("ascii")
    if len(text) > limit:
        preview = f"{preview}..."
    return preview


def _coerce_optional_bool(value: Any) -> Optional[bool]:
    if value is None:
        return None
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)):
        return bool(value)
    if isinstance(value, str):
        normalized = value.strip().lower()
        if normalized in {"1", "true", "yes", "y", "on", "enable", "enabled"}:
            return True
        if normalized in {"0", "false", "no", "n", "off", "disable", "disabled", "none"}:
            return False
    return None


def _coerce_int_range(value: Any, default: int, *, min_value: int, max_value: int) -> int:
    try:
        parsed = int(value)
    except (TypeError, ValueError):
        return default
    return max(min_value, min(max_value, parsed))


def _coerce_optional_float_range(
    value: Any,
    default: Optional[float] = None,
    *,
    min_value: float,
    max_value: float,
) -> Optional[float]:
    if value in (None, ""):
        return default
    try:
        parsed = float(value)
    except (TypeError, ValueError):
        return default
    return max(min_value, min(max_value, parsed))


def agent_runtime_args_from_config(config: Dict[str, Any], args: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    defaults = config.get("args") if isinstance(config.get("args"), dict) else {}
    merged_args = {**{key: value for key, value in defaults.items() if not key.startswith("_")}, **dict(args or {})}
    for key in ("prompt_ref", "deferred_tools", "programmatic_tools"):
        if key in config and key not in (args or {}):
            merged_args[key] = config[key]
    merged_args.pop("render_prompt_template", None)
    if config.get("render_prompt_template") is True:
        merged_args["render_prompt_template"] = True
    if "max_iterations" in config and "max_iterations" not in merged_args:
        merged_args["max_iterations"] = config["max_iterations"]
    elif "max_iteration" in config and "max_iterations" not in merged_args and "max_iteration" not in merged_args:
        merged_args["max_iterations"] = config["max_iteration"]
    for key in ("temperature", "max_conversation_docs", *_REASONING_ARG_KEYS):
        if key in config and key not in merged_args:
            merged_args[key] = config[key]
    configured_live_model_name = str(config.get("live_model_name") or "").strip()
    if configured_live_model_name and "live_model_name" not in merged_args:
        merged_args["live_model_name"] = configured_live_model_name
    configured_llm_model_name = str(config.get("llm_model_name") or "").strip()
    if configured_llm_model_name and "llm_model_name" not in merged_args:
        merged_args["llm_model_name"] = configured_llm_model_name
    elif (
        configured_live_model_name
        and "llm_model_name" not in merged_args
        and str(config.get("agent_class") or "").strip() != "LiveModel"
    ):
        merged_args["llm_model_name"] = configured_live_model_name
    return without_sandbox_overrides(merged_args)


def resolve_model_configs_for_agent(
    agent_name: Optional[str] = None,
    agent_class: Optional[str] = None,
) -> Dict[str, Any]:
    llms = {
        model_name: config
        for model_name, config in (g_config.get("llms", {}) or {}).items()
        if isinstance(config, dict)
    }
    if str(agent_class or "").strip() in {"LiveAgent", "LiveModel"}:
        live_models = {
            model_name: config
            for model_name, config in (g_config.get("live_models", {}) or {}).items()
            if isinstance(config, dict)
        }
        if live_models:
            return live_models
    return llms


def resolve_default_model_name(
    agent_name: Optional[str] = None,
    model_configs: Optional[Dict[str, Any]] = None,
    agent_class: Optional[str] = None,
) -> str:
    llms = model_configs or resolve_model_configs_for_agent(agent_name, agent_class=agent_class)
    if str(agent_class or "").strip() in {"LiveAgent", "LiveModel"}:
        configured_live_model = g_config.get("default_live_model") or g_config.get("live_model")
        if configured_live_model and str(configured_live_model) in llms:
            return str(configured_live_model)
        if configured_live_model:
            logger.warning(
                "Configured default_live_model %s is not available in live_models; falling back to first live model.",
                configured_live_model,
            )
        if llms:
            return str(next(iter(llms)))
    configured_default = g_config.get("default_llm") or g_config.get("default_model")
    if configured_default and configured_default in llms:
        return str(configured_default)
    if llms:
        return str(next(iter(llms)))
    raise ValueError("No LLM configurations found in config.yaml.")


def normalize_response_language(language: Optional[str]) -> Optional[str]:
    value = "" if language is None else str(language).strip()
    if not value or value.lower() == "auto":
        return None
    return value


def response_language_instruction(language: Optional[str]) -> str:
    normalized = normalize_response_language(language)
    if not normalized:
        return ""
    lower = normalized.lower()
    if lower == "english":
        return (
            "\n\nResponse language requirement: respond only in English. "
            "The user's input language is not a response-language instruction; even if the user writes in Chinese, answer in English. "
            "Do not answer in Chinese unless the user explicitly asks you to produce Chinese text, translate something into Chinese, or provide a direct quotation."
        )
    if lower == "chinese":
        return "\n\nResponse language requirement: respond in Chinese."
    if lower == "cantonese":
        return "\n\nResponse language requirement: respond in Cantonese Chinese."
    return f"\n\nResponse language requirement: respond only in {normalized}."


def delegated_agent_args(args: Optional[Dict[str, Any]], *extra_excluded_keys: str) -> Dict[str, Any]:
    excluded = {"use_emotion", "prompt_ref", "prompt_variables", "render_prompt_template", *extra_excluded_keys}
    return {k: v for k, v in without_sandbox_overrides(args).items() if k not in excluded}


class BaseAgent(ABC):
    def __init__(self, 
                 user_id: str = "default_user",
                 session_id: str = "default_session",
                 name: str = "BaseAgent",
                 description: str = "",
                 instruction: str = "",
                 memory: bool = False,
                 args: Optional[Dict[str, Any]] = None):
        
        self.user_id = user_id
        self.session_id = session_id
        self.name = name
        self._description = description
        self.instruction = instruction
        self.user_id = user_id
        self.agent_class = self.__class__.__name__
        self.args = without_sandbox_overrides(args)
        if self.args.get("prompt_ref"):
            from src.agent.catalog import resolve_prompt
            self.instruction = resolve_prompt(self.user_id, self.args["prompt_ref"], self.args.get("prompt_variables"))
        elif self.args.get("render_prompt_template"):
            from src.agent.catalog import render_prompt

            self.instruction = render_prompt(self.user_id, self.instruction, self.args.get("prompt_variables"))
        self.llm_configs = resolve_model_configs_for_agent(self.name, agent_class=self.agent_class)
        if self.agent_class in {"LiveAgent", "LiveModel"}:
            configured_model_name = str(self.args.get("live_model_name") or self.args.get("llm_model_name") or "").strip()
        else:
            configured_model_name = str(self.args.get("llm_model_name") or self.args.get("live_model_name") or "").strip()
        if configured_model_name and configured_model_name in self.llm_configs:
            self.model_name = configured_model_name
        else:
            if configured_model_name:
                logger.warning(
                    "Configured llm_model_name %s is not available for agent %s; falling back to default.",
                    configured_model_name,
                    self.name,
                )
            self.model_name = resolve_default_model_name(self.name, self.llm_configs, agent_class=self.agent_class)
        self.llm_config = self.llm_configs[self.model_name]
        from src.agent.vm import bridge
        self.llm_provider = bridge.channel or get_llm_provider(self.model_name, self.llm_configs)
        self.use_emotion = self.args.get("use_emotion", False)
        self.language = normalize_response_language(self.args.get("language", None))
        if self.language:
            self.args["language"] = self.language
        else:
            self.args.pop("language", None)
        self.emotionTypeList = [e.value for e in EmotionType]
        
        # Initialize Memory
        self.memory = None
        if memory:
            self.memory = get_memory_instance(self.user_id)

        self.temperature = _coerce_optional_float_range(
            self.args.get("temperature"),
            None,
            min_value=0.0,
            max_value=2.0,
        )
        self.max_conversation_docs = _coerce_int_range(
            self.args.get("max_conversation_docs", 10),
            10,
            min_value=0,
            max_value=50,
        )
        self.max_conversation_images = _coerce_int_range(
            self.args.get("max_conversation_images", 6),
            6,
            min_value=0,
            max_value=20,
        )
        self.max_conversation_image_bytes = _coerce_int_range(
            self.args.get("max_conversation_image_bytes", 8 * 1024 * 1024),
            8 * 1024 * 1024,
            min_value=0,
            max_value=32 * 1024 * 1024,
        )
        logger.info(f"Initialized BaseAgent: {self.name} with model {self.model_name}")
        
    @property
    def description(self) -> str:
        return self._description

    @description.setter
    def description(self, value: str):
        self._description = value


    def _call_llm(
        self,
        messages: List[Dict[str, Any]],
        stream: bool = True,
        response_format: Optional[Dict[str, Any]] = None,
        steering: bool = False,
        **kwargs: Any,
    ) -> Any:
        logger.debug(f"Calling LLM provider for model: {self.model_name}, stream: {stream}")
        temperature = getattr(self, "temperature", None)
        if "temperature" not in kwargs and temperature is not None:
            kwargs["temperature"] = temperature

        from src.agent.runtime.steering import completion
        response = completion(
            self,
            messages=messages,
            stream=stream,
            steering=steering,
            response_format=response_format,
            timeout=self._llm_timeout_arg(),
            **kwargs,
        )
        logger.debug(f"Agent generate response: {response}")
        return response

    def _llm_timeout_arg(self) -> Optional[float]:
        if "llm_timeout" not in self.args:
            return None
        return self.args.get("llm_timeout")

    def _resolve_reasoning_enabled(self, default: Optional[bool] = None) -> Optional[bool]:
        args = getattr(self, "args", {}) or {}
        for key in _REASONING_ARG_KEYS:
            if key not in args:
                continue
            parsed = _coerce_optional_bool(args.get(key))
            if parsed is not None:
                return parsed
        return default

    def _reasoning_llm_kwargs(self, default: Optional[bool] = None) -> Dict[str, bool]:
        enabled = self._resolve_reasoning_enabled(default=default)
        if enabled is None:
            return {}
        return {"reasoning_enabled": enabled}

    def _should_emit_reasoning_content(self) -> bool:
        return self._resolve_reasoning_enabled(
            default=bool(getattr(self, "reasoning_enabled", False))
        ) is True

    def _history_record_to_message(self, record: Dict[str, Any]) -> Optional[Dict[str, str]]:
        if not isinstance(record, dict):
            return None

        role = record.get("role")
        content = record.get("content")
        if role in {"system", "user", "assistant", "tool"} and content:
            return {"role": role, "content": str(content)}

        record_type = record.get("type", "")
        if record_type == SESSION_CONTEXT_RECORD_TYPE:
            return None

        text = record.get("text")
        if not text:
            return None

        if record_type in {"user_text", "asr_text"}:
            return {"role": "user", "content": str(text)}
        if record_type == "final_result":
            return {"role": "assistant", "content": str(text)}
        return None

    def _build_messages(
        self,
        query: str,
        system_instruction: str,
        history: Optional[List[Dict[str, Any]]] = None,
    ) -> List[Dict[str, str]]:
        session_context = render_session_context_from_history(history, max_docs=self.max_conversation_docs)
        if session_context:
            system_instruction = (
                f"{system_instruction}\n\n"
                "## Session document snapshot\n"
                "When this section contains uploaded document content, treat it as user-provided source material for the current session. "
                "Use it when relevant and cite the filename or section heading when possible.\n\n"
                f"{session_context}"
            )
        messages: List[Dict[str, Any]] = [{"role": "system", "content": system_instruction}]
        query_content = str(query)

        normalized_history: List[Dict[str, str]] = []
        for record in history or []:
            history_message = self._history_record_to_message(record)
            if history_message:
                normalized_history.append(history_message)

        if normalized_history and normalized_history[-1]["role"] == "user" and normalized_history[-1]["content"] == query_content:
            normalized_history = normalized_history[:-1]

        messages.extend(normalized_history)
        user_text = f"CurrentTime: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')} timezoneinfo:{datetime.datetime.now().astimezone().tzinfo}\n{query_content}"
        image_parts: List[Dict[str, Any]] = []
        for image in getattr(self, "_current_images", []) or []:
            part = normalize_image_content_part(image)
            if part:
                image_parts.append(part)

        session_parts = collect_session_image_content_parts(
            user_id=self.user_id,
            history=history,
            max_images=max(0, self.max_conversation_images - len(image_parts)),
            max_image_bytes=self.max_conversation_image_bytes,
            citation_ids={source["metadata"]["doc_id"]: source["id"]
                          for source in citations_from_session_context(history) if source["type"] == "image_attachment"},
        )
        if session_parts:
            image_parts.append(
                {
                    "type": "text",
                    "text": "Uploaded session images are included below as visual context.",
                }
            )
            image_parts.extend(session_parts)

        if image_parts:
            messages.append({"role": "user", "content": [{"type": "text", "text": user_text}, *image_parts]})
        else:
            messages.append({"role": "user", "content": user_text})
        return messages

    def _persist_session_system_prompt(self, prompt: str) -> None:
        try:
            append_system_prompt_history(
                user_id=self.user_id,
                session_id=self.session_id,
                prompt=prompt,
                agent_name=self.name,
                model_name=self.model_name,
                source=self.__class__.__name__,
            )
        except Exception as e:
            logger.warning("Failed to persist session system prompt: %s", e)

    def _persist_session_usage(self, usage: Optional[Dict[str, Any]]) -> None:
        try:
            update_session_usage(
                user_id=self.user_id,
                session_id=self.session_id,
                usage=usage,
            )
        except Exception as e:
            logger.warning("Failed to persist session token usage: %s", e)

    def _persist_session_event(
        self,
        event_type: str,
        content: Any = "",
        *,
        chunk_type: str = "",
        data_type: str = "",
        extra: Optional[Dict[str, Any]] = None,
    ) -> None:
        try:
            append_session_event(
                user_id=self.user_id,
                session_id=self.session_id,
                event_type=event_type,
                content=content,
                agent_name=self.name,
                chunk_type=chunk_type,
                data_type=data_type,
                extra=extra,
            )
        except Exception as e:
            logger.warning("Failed to persist session event: %s", e)

    def _persist_session_assistant_message(
        self,
        content: str,
        *,
        reasoning_content: str = "",
        extra: Optional[Dict[str, Any]] = None,
        started_at: Any = None,
        completed_at: Any = None,
    ) -> None:
        try:
            message_extra = {"modelName": self.model_name}
            if extra:
                message_extra.update(extra)
            append_session_message(
                user_id=self.user_id,
                session_id=self.session_id,
                role="assistant",
                content=content,
                agent_name=self.name,
                source=self.__class__.__name__,
                record_type="final_result",
                reasoning_content=reasoning_content,
                extra=message_extra,
                started_at=started_at,
                completed_at=completed_at,
            )
        except Exception as e:
            logger.warning("Failed to persist session assistant message: %s", e)

    def _extract_followup_questions(self, raw_content: Any) -> List[str]:
        text = str(raw_content or "").strip()
        if not text:
            return []

        payload: Any = None
        try:
            payload = json.loads(text)
        except Exception:
            match = re.search(r"\[[\s\S]*\]", text)
            if match:
                try:
                    payload = json.loads(match.group(0))
                except Exception:
                    payload = None

        questions: List[str] = []
        if isinstance(payload, dict):
            payload = payload.get("questions") or payload.get("followup_questions") or payload.get("items")
        if isinstance(payload, list):
            for item in payload:
                if isinstance(item, dict):
                    value = item.get("question") or item.get("text") or item.get("content")
                else:
                    value = item
                question = str(value or "").strip()
                if question:
                    questions.append(question)
        else:
            for line in text.splitlines():
                question = re.sub(r"^\s*(?:[-*]|\d+[.)、])\s*", "", line).strip()
                if question:
                    questions.append(question)

        deduped: List[str] = []
        for question in questions:
            normalized = re.sub(r"\s+", " ", question).strip()
            if not normalized or normalized in deduped:
                continue
            deduped.append(normalized[:120])
            if len(deduped) >= 3:
                break
        return deduped

    def _generate_followup_questions(self, query: str, answer: str, history: Optional[List[Dict[str, Any]]] = None) -> List[str]:
        if self.args.get("followup_questions") is False or self.args.get("generate_followup_questions") is False:
            return []
        answer_text = str(answer or "").strip()
        if not answer_text:
            return []

        language_hint = self.language or "Chinese"
        prompt = (
            "Generate exactly 3 concise follow-up questions the user may naturally ask next.\n"
            "Rules:\n"
            "- Use the same language as the assistant answer unless a different language is explicitly required.\n"
            "- Each question must be specific to the answer and useful for continuing the conversation.\n"
            "- Do not repeat the user's original question.\n"
            "- Return only a JSON array of 3 strings, with no markdown.\n\n"
            f"Language hint: {language_hint}\n"
            f"User question:\n{str(query or '').strip()[:1200]}\n\n"
            f"Assistant answer:\n{answer_text[:5000]}"
        )
        messages = [
            {"role": "system", "content": "You create short, relevant follow-up questions for a chat UI."},
            {"role": "user", "content": prompt},
        ]
        try:
            response = self._call_llm(messages, stream=False, reasoning_enabled=False, auxiliary=True)
            content = ""
            if hasattr(response, "choices") and response.choices:
                message = getattr(response.choices[0], "message", None)
                if message is not None:
                    content = str(getattr(message, "content", "") or "")
                elif isinstance(response.choices[0], dict):
                    content = str(response.choices[0].get("message", {}).get("content", ""))
            elif isinstance(response, dict) and response.get("choices"):
                content = str(response["choices"][0].get("message", {}).get("content", ""))
            return self._extract_followup_questions(content)
        except Exception as e:
            logger.warning("Failed to generate follow-up questions: %s", e)
            return []

    def _get_context(self, query, use_emotion=False, language=None) -> str:
        # Memory Retrieval
        memory_context = ""
        if self.memory:
            try:
                logger.debug(f"Retrieving memory for query '{query}' with user_id '{self.user_id}'")
                memories = self.memory.search(query, user_id=self.user_id)
                logger.debug(f"Memory search results for query '{query}': {memories}")
                relevant_context = ""
                # Local memory search returns {"results": [{"memory": "...", ...}, ...]}
                if memories and "results" in memories and isinstance(memories["results"], list):
                     texts = [m.get('memory') for m in memories["results"]]
                     texts = [t for t in texts if t]
                     relevant_context = "\n".join(texts)

                if relevant_context:
                    memory_context = f"\n\nContext from previous interactions:\n{relevant_context}"
            except Exception as e:
                logger.warning(f"Failed to retrieve memory: {e}")

        emotion_instruction = ""
        if use_emotion:
            emotion_instruction = "Additionally, consider the user's emotional state when formulating your response. If the user seems upset, anxious, or emotional, respond with empathy and understanding. Response your emotion selection first with prefix <EMOTION> and suffix </EMOTION>, then provide the answer. Possible emotion states include: " + ", ".join(self.emotionTypeList) + ", etc."

        return build_agent_prompt(
            agent_name=self.name,
            agent_kind="base",
            instruction=self.instruction,
            tools=[],
            memory_context=memory_context,
            emotion_instruction=emotion_instruction,
            language_instruction=response_language_instruction(language),
        )
    
    def _save_to_memory(self, messages: List[Dict[str, Any]]):
        if getattr(self, "memory", None):
            try:
                logger.debug(
                    "Saving interaction to memory for user_id %s: %s",
                    self.user_id,
                    _log_safe_preview(messages),
                )
                self.memory.add(messages, user_id=self.user_id, session_id=self.session_id)
                logger.debug("Stored interaction to memory")
            except Exception as e:
                logger.warning(f"Failed to store memory: {e}")

    def _save_to_memory_async(self, messages: List[Dict[str, Any]]):
        if not getattr(self, "memory", None):
            return
        memory_messages = [dict(message) for message in messages]

        def store_memory() -> None:
            self._save_to_memory(memory_messages)

        try:
            threading.Thread(
                target=store_memory,
                name=f"{self.name}-memory-save",
                daemon=True,
            ).start()
        except Exception as e:
            logger.warning("Failed to start background memory save: %s", e)

    def _extract_emotion_from_stream(self, content: str, emotion_value: Optional[str], pending_text: str) -> Dict[str, Any]:
        if not self.use_emotion:
            return {"emit": True, "content": content, "emotion": emotion_value, "pending_text": pending_text}

        pending_text += content

        if emotion_value is None:
            start_tag = "<EMOTION>"
            end_tag = "</EMOTION>"

            if pending_text.startswith(start_tag):
                end_index = pending_text.find(end_tag)
                if end_index == -1:
                    return {"emit": False, "content": "", "emotion": emotion_value, "pending_text": pending_text}
                emotion_value = pending_text[len(start_tag):end_index].strip()
                if emotion_value not in self.emotionTypeList:
                    logger.warning(f"Extracted emotion '{emotion_value}' is not in the predefined emotion list.")
                    emotion_value = EmotionType.EMOTION_TYPE_NEUTRAL.value  # Default to neutral if extracted emotion is invalid
                content = pending_text[end_index + len(end_tag):]
                pending_text = ""
                return {"emit": True, "content": content, "emotion": emotion_value, "pending_text": pending_text}

            if start_tag.startswith(pending_text) or pending_text.startswith(start_tag[:len(pending_text)]):
                return {"emit": False, "content": "", "emotion": emotion_value, "pending_text": pending_text}

            if "<EMOTION" in pending_text:
                possible_start = pending_text.find("<EMOTION")
                if possible_start >= 0:
                    return {"emit": True, "content": pending_text[:possible_start], "emotion": emotion_value, "pending_text": pending_text[possible_start:]}

            return {"emit": True, "content": content, "emotion": emotion_value, "pending_text": ""}

        return {"emit": True, "content": content, "emotion": emotion_value, "pending_text": pending_text}

    def generate(self, query: str, history: Optional[List[Dict[str, Any]]] = None):
        from src.agent.runtime.steering import SteeringUpdate

        system_instruction = self._get_context(query, use_emotion=self.use_emotion, language=self.language)
        self._persist_session_system_prompt(system_instruction)
        messages = self._build_messages(query, system_instruction, history=history)

        logger.info(
            "BaseAgent direct generate called with %s messages, last=%s",
            len(messages),
            _log_safe_preview(messages[-1] if messages else ""),
        )

        full_response_content = ""
        full_reasoning_content = ""
        emotion_value = None
        pending_emotion_text = ""
        think_filter = ThinkStreamFilter()
        emit_reasoning_content = self._should_emit_reasoning_content()

        try:
            response = self._call_llm(
                messages,
                steering=True,
                **self._reasoning_llm_kwargs(default=False),
            )
            for chunk in response:
                if isinstance(chunk, SteeringUpdate):
                    if full_response_content:
                        self._persist_session_assistant_message(full_response_content, reasoning_content=full_reasoning_content)
                    full_response_content = full_reasoning_content = pending_emotion_text = ""
                    emotion_value = None
                    think_filter = ThinkStreamFilter()
                    query = chunk.messages[-1]["text"]
                    yield from chunk.chunks(self.name)
                    continue
                chunk_usage = getattr(chunk, "usage", None)
                if chunk_usage:
                    self._persist_session_usage(chunk_usage)
                if not getattr(chunk, "choices", None):
                    continue

                choice = chunk.choices[0]
                if not hasattr(choice, "delta"):
                    continue

                reasoning_delta = choice.delta.get("reasoning_content", "")
                if reasoning_delta:
                    reasoning_content = str(reasoning_delta)
                    full_reasoning_content += reasoning_content
                    if emit_reasoning_content:
                        yield ChunkMessage(
                            chunk_type="intermediate_chunk",
                            data_type="reasoning_content",
                            content=reasoning_content,
                            time=str(datetime.datetime.now()),
                            agent_name=self.name,
                        )

                if not choice.delta.content:
                    continue

                content = choice.delta.get("content", "").replace('\\n', '\n')
                content = think_filter.feed(content)
                if not content:
                    continue
                result = self._extract_emotion_from_stream(content, emotion_value, pending_emotion_text)
                emotion_value = result["emotion"]
                pending_emotion_text = result["pending_text"]
                if not result["emit"]:
                    continue

                clean_content = strip_think_content(result["content"]) or ""
                if not clean_content:
                    continue
                full_response_content += clean_content
                yield ChunkMessage(
                    chunk_type="final_chunk",
                    data_type="text",
                    content=clean_content,
                    time=str(datetime.datetime.now()),
                    agent_name=self.name,
                    emotion=emotion_value,
                )
        except Exception as e:
            logger.error("Error processing BaseAgent response: %s", e)
            yield ChunkMessage(
                chunk_type="final_chunk",
                data_type="text",
                content=f"Error processing response: {str(e)}",
                time=str(datetime.datetime.now()),
                agent_name=self.name,
            )
            return

        if full_response_content:
            full_response_content = strip_think_content(full_response_content) or ""
            followup_questions = self._generate_followup_questions(query, full_response_content, history=history)
            if followup_questions:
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
                extra={"followup_questions": followup_questions} if followup_questions else None,
            )
            self._save_to_memory_async(
                [
                    {"role": "user", "content": query},
                    {"role": "assistant", "content": full_response_content},
                ]
            )
        logger.info("BaseAgent direct generate completed.")

    async def close(self):
        """Close the agent and release resources."""
        try:
            await self.llm_provider.aclose()
        except Exception as e:
            logger.error(f"Error during closing BaseAgent: {e}")

    @classmethod
    def from_config(cls, config: Union[Dict[str, Any], str] = None, 
                    user_id: str = "default_user", 
                    session_id: str = "default_session", 
                    args: Optional[Dict[str, Any]] = None) -> "BaseAgent" :
        if config is None:
            raise ValueError("Config must be provided to create an agent.")
        
        if isinstance(config, str):
            with open(config, 'r', encoding='utf-8') as f:
                config = yaml.safe_load(f)

        if not isinstance(config, dict):
            raise ValueError("Config must be a dictionary.")

        name = config.get("name", "BaseAgent")
        description = config.get("description", "")
        instruction = config.get("instruction", "")
        memory = config.get("memory", False)

        merged_args = agent_runtime_args_from_config(config, args)

        instance = cls(
            user_id=user_id,
            session_id=session_id,
            name=name,
            description=description,
            instruction=instruction,
            memory=memory,
            args=merged_args
        )

        return instance


if __name__ == "__main__":
    base_agent = BaseAgent.from_config({
        "description": "这是一个基础的Agent示例。",
        "instruction": "你是一个有帮助的助手。",
        "memory": True,
    }, user_id="111111", session_id="test_session", args={"kb_id": f"kb_111111"})

    print(f"BaseAgent created: {base_agent}")
    #response = base_agent.generate("执行命令获取当前目录名称，并列举当前目录下的文件!")
    #print("Agent response:")
    #for chunk in response:
    #    print(f"{chunk}", end='')
