from __future__ import annotations
from src.agent.runtime.steering import SteeringUpdate

import asyncio
import inspect
from pathlib import Path
from typing import Any, Dict, Generator, Iterable, List, Type

from src.common.messages import ChunkMessage
from src.agent.workflow.context import WorkflowRuntimeContext
from src.agent.workflow.models import NodeResult
from src.agent.base_agent import response_language_instruction, delegated_agent_args
from src.agent.runtime.usage import record_agent_invocation
from src.agent.tools.base_tool import BaseTool, ToolResult
from src.agent.tools.tools_manager import ToolsManager
from src.common import RETRIEVAL_TYPE_HYBRID, g_config
from src.knowledge_base.knowledge_base_client import KnowledgeBaseClient


def coerce_bool(value: Any, *, default: bool) -> bool:
    if value is None:
        return default
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)):
        return bool(value)
    normalized = str(value).strip().lower()
    if normalized in {"1", "true", "yes", "y", "on"}:
        return True
    if normalized in {"0", "false", "no", "n", "off"}:
        return False
    return default


def coerce_positive_int(value: Any, *, fallback: int, minimum: int, maximum: int) -> int:
    try:
        parsed = int(value)
    except (TypeError, ValueError):
        return fallback
    return max(minimum, min(maximum, parsed))


def normalize_string_list(value: Any) -> List[str]:
    if value is None:
        return []
    if isinstance(value, str):
        raw_items = value.replace("\n", ",").split(",")
    elif isinstance(value, (list, tuple, set)):
        raw_items = list(value)
    else:
        return []
    return [item for item in (str(raw).strip() for raw in raw_items) if item]


def agent_node_tool_names(config: Dict[str, Any]) -> List[str]:
    tools = normalize_string_list(config.get("tools") or config.get("tool_names"))
    for skill in normalize_string_list(config.get("skills") or config.get("skill_names")):
        tools.append(f"skills.{skill.removeprefix('skills.')}")
    if config.get("kb_id") and "kb_search" not in tools:
        tools.append("kb_search")
    return list(dict.fromkeys(tools))


class WorkflowNode:
    node_types: set[str] = set()

    def __init__(self, node_id: str, config: Dict[str, Any]):
        self.node_id = node_id
        self.config = config

    def run(self, context: WorkflowRuntimeContext) -> Generator[ChunkMessage, None, NodeResult]:
        output = self.execute(context)
        return NodeResult(output=output, next_node=self.default_next())
        yield  # pragma: no cover

    def execute(self, context: WorkflowRuntimeContext) -> Any:
        raise NotImplementedError

    def default_next(self) -> str:
        return str(self.config.get("next") or "")


class StartNode(WorkflowNode):
    node_types = {"start", "input"}

    def execute(self, context: WorkflowRuntimeContext) -> Any:
        return {"query": context.query, "question": context.query}


class LlmNode(WorkflowNode):
    node_types = {"llm", "ai_chat", "question_optimization"}

    def run(self, context: WorkflowRuntimeContext) -> Generator[ChunkMessage, None, NodeResult]:
        output_parts: list[str] = []
        streaming = self.stream_enabled()
        for chunk in self.iter_chunks(context, self.build_messages(context), steering=True):
            if chunk.data_type == "followup_turn":
                if streaming and output_parts:
                    context.agent._persist_session_assistant_message("".join(output_parts))
                output_parts.clear()
                yield chunk
            elif chunk.data_type == "reasoning_content":
                yield chunk
            else:
                output_parts.append(str(chunk.content))
                if streaming:
                    yield chunk
        output = "".join(output_parts)
        return NodeResult(output=output.strip(), next_node=self.default_next(), streamed_final_output=output if streaming else "")

    def stream_enabled(self) -> bool:
        value = self.config.get("stream", self.config.get("streaming", self.config.get("stream_output")))
        return coerce_bool(value, default=True)

    def build_messages(self, context: WorkflowRuntimeContext) -> List[Dict[str, Any]]:
        system_prompt = str(
            context.render_template(self.config.get("instruction") or self.config.get("system_prompt") or context.agent.instruction)
        )
        language_instruction = response_language_instruction(context.agent.language)
        if language_instruction:
            system_prompt += language_instruction
        user_prompt = str(
            context.render_template(
                self.config.get("prompt") or self.config.get("input") or self.config.get("query") or "{{query}}",
            )
        )
        return context.agent._build_messages(user_prompt, system_prompt, history=context.history)

    def iter_chunks(self, context: WorkflowRuntimeContext, messages: List[Dict[str, Any]], *, steering=False) -> Iterable[ChunkMessage]:
        response = context.agent._call_llm(messages, steering=steering, **context.agent._reasoning_llm_kwargs(default=False))
        for chunk in response:
            if isinstance(chunk, SteeringUpdate):
                context.apply_live_input(chunk)
                yield from chunk.chunks(context.agent.name)
                continue
            if not getattr(chunk, "choices", None):
                continue
            choice = chunk.choices[0]
            if not hasattr(choice, "delta"):
                continue
            reasoning = choice.delta.get("reasoning_content", "")
            if reasoning and context.agent._should_emit_reasoning_content():
                yield context.chunk("intermediate_chunk", str(reasoning), data_type="reasoning_content")
            if choice.delta.content:
                yield context.chunk("final_chunk", str(choice.delta.get("content", "")).replace("\\n", "\n"))

    def iter_text_chunks(self, context: WorkflowRuntimeContext, messages: List[Dict[str, Any]]) -> Iterable[str]:
        for chunk in self.iter_chunks(context, messages):
            if chunk.data_type == "text":
                yield str(chunk.content)

    def collect_text(self, context: WorkflowRuntimeContext) -> str:
        parts: List[str] = []
        for content in self.iter_text_chunks(context, self.build_messages(context)):
            parts.append(content)
        return "".join(parts).strip()


class TemplateNode(WorkflowNode):
    node_types = {"template", "template_transform"}

    def execute(self, context: WorkflowRuntimeContext) -> Any:
        return context.render_template(self.config.get("template") or self.config.get("content") or "")


class VariableAssignerNode(WorkflowNode):
    node_types = {"variable_assigner", "assign", "set"}

    def execute(self, context: WorkflowRuntimeContext) -> Any:
        if "value" in self.config:
            return context.render_template(self.config.get("value"))
        assignments = context.render_template(self.config.get("assignments") or self.config.get("variables") or {})
        if not isinstance(assignments, dict):
            raise ValueError("variable_assigner requires assignments object")
        if len(assignments) == 1:
            key, value = next(iter(assignments.items()))
            if value == "":
                return str(key)
        context.variables.update(assignments)
        return assignments


class ToolNode(WorkflowNode):
    node_types = {"tool", "mcp_call"}

    def execute(self, context: WorkflowRuntimeContext) -> Any:
        from src.agent.sandbox.context import agent_execution
        from src.agent.runtime.context import agent_run_scope
        with agent_run_scope(context.agent), agent_execution(context.agent, context.run_id):
            return self.execute_in_context(context)

    def execute_in_context(self, context: WorkflowRuntimeContext) -> Any:
        tool_name = str(self.config.get("tool") or self.config.get("tool_name") or "").strip()
        if not tool_name:
            raise ValueError("tool node requires tool/tool_name")

        tools = ToolsManager.get_instance(user_id=context.user_id).get_tools([tool_name])
        resolved_name = tool_name.removeprefix("tools.").removeprefix("skills.")
        tool = next((item for item in tools if item.name == resolved_name or getattr(item, "display_name", "") == resolved_name
                     or getattr(item, "legacy_name", None) == tool_name), None)
        if tool is None:
            raise ValueError(f"Tool {tool_name} not found")

        from src.agent.sandbox import sandbox_service
        if sandbox_service.enabled() and getattr(tool, "_tasi_workspace_tool", False):
            raise PermissionError("Host-loaded custom tools are unavailable while sandbox execution is enabled")

        args = context.render_template(self.config.get("args") or self.config.get("inputs") or {})
        if not isinstance(args, dict):
            raise ValueError("tool node args must be an object")
        if getattr(tool, "type", "") != "mcp":
            args["user_id"] = context.user_id
            args.setdefault("session_id", context.session_id)
        args = self.filter_execute_args(tool, args)

        from src.agent.runtime.policy import before_tool, canonical_name
        from src.agent.runtime.audit import observe_tool

        receipt = before_tool(context.agent, tool, args)
        with observe_tool(context.user_id, canonical_name(tool), receipt) as completion:
            result = asyncio.run(tool.execute(**args)) if asyncio.iscoroutinefunction(tool.execute) else tool.execute(**args)
            completion(result)

        if not isinstance(result, ToolResult):
            return {"success": True, "content": result}
        return {
            "success": result.success,
            "content": result.content,
            "error": result.error,
            **result.model_dump(include={"timed_out", "exit_code", "truncated"}, exclude_defaults=True),
        }

    @staticmethod
    def filter_execute_args(tool: BaseTool, args: Dict[str, Any]) -> Dict[str, Any]:
        try:
            signature = inspect.signature(tool.execute)
        except (TypeError, ValueError):
            return args

        parameters = signature.parameters.values()
        if any(parameter.kind == inspect.Parameter.VAR_KEYWORD for parameter in parameters):
            return args

        allowed = {
            parameter.name
            for parameter in signature.parameters.values()
            if parameter.kind in {inspect.Parameter.POSITIONAL_OR_KEYWORD, inspect.Parameter.KEYWORD_ONLY}
        }
        return {key: value for key, value in args.items() if key in allowed}


class AgentNode(WorkflowNode):
    node_types = {"agent", "app", "sub_workflow"}

    def run(self, context: WorkflowRuntimeContext) -> Generator[ChunkMessage, None, NodeResult]:
        from src.agent.agents_manager import AgentsManager
        from src.agent.sandbox.context import agent_execution

        agent_name = str(self.config.get("agent") or self.config.get("agent_name") or "").strip()
        if not agent_name:
            raise ValueError("agent node requires agent/agent_name")
        agent_query = str(context.render_template(self.config.get("input") or self.config.get("query") or "{{query}}"))
        agent_args = self.config.get("agent_args") if isinstance(self.config.get("agent_args"), dict) else {}
        node_instruction = str(context.render_template(self.config.get("instruction") or self.config.get("system_prompt") or "")).strip()

        kb_id = str(context.render_template(self.config.get("kb_id") or "")).strip()
        configured_tools = agent_node_tool_names({**self.config, "kb_id": kb_id})
        from src.agent.vm import bridge
        if bridge.channel is not None and any(name.upper() == "ALL" for name in configured_tools):
            from src.agent.vm.tool_catalog import tool_names
            configured_tools = [*tool_names(), *(name for name in configured_tools if name.upper() != "ALL")]

        agent_config: Dict[str, Any] = {
            "agent_class": "LoopAgent",
            "name": agent_name,
            "description": str(self.config.get("description") or ""),
            "instruction": node_instruction,
            "memory": False,
            "tools": configured_tools,
        }
        if kb_id:
            agent_config["kb_id"] = kb_id

        child_args = {**delegated_agent_args(context.args), **agent_args}
        max_iterations = self.config.get("max_iterations", self.config.get("max_iteration"))
        if max_iterations not in (None, ""):
            child_args["max_iterations"] = coerce_positive_int(max_iterations, fallback=5, minimum=1, maximum=100)

        with agent_execution(context.agent, context.run_id):
            child_agent = AgentsManager.create_agent(
                agent_config,
                user_id=context.user_id,
                session_id=f"{context.session_id}_{agent_name}",
                args=child_args,
            )
        if child_agent is None:
            raise ValueError(f"Agent {agent_name} failed to load")

        final_parts: List[str] = []
        all_parts: List[str] = []
        record_agent_invocation(child_agent)
        for chunk in child_agent.generate(query=agent_query, history=context.history):
            content = getattr(chunk, "content", None)
            if not content:
                continue
            if getattr(chunk, "data_type", "") == "reasoning_content":
                if context.agent._should_emit_reasoning_content():
                    yield chunk
                continue
            text = str(content)
            all_parts.append(text)
            if getattr(chunk, "chunk_type", "") == "final_chunk" and getattr(chunk, "data_type", "") == "text":
                final_parts.append(text)
        return NodeResult(output="".join(final_parts).strip() or "\n".join(all_parts).strip(), next_node=self.default_next())


class KnowledgeSearchNode(WorkflowNode):
    node_types = {"kb_search", "knowledge_retrieval"}

    def execute(self, context: WorkflowRuntimeContext) -> Any:
        kb_cfg = g_config.get("knowledge_base", {})
        retrieval_cfg = kb_cfg.get("retrieval", {})
        kb_server = kb_cfg.get("server_url", "http://localhost:10706")
        rendered = context.render_template(self.config)
        kb_id = str(rendered.get("kb_id") or context.args.get("kb_id") or f"kb_{context.user_id}")
        search_query = str(rendered.get("query") or rendered.get("input") or context.query)
        doc_ids = rendered.get("doc_ids") or context.args.get("doc_ids") or []
        top_k = coerce_positive_int(rendered.get("top_k", retrieval_cfg.get("top_k", 3)), fallback=3, minimum=1, maximum=50)
        retrieval_type = str(rendered.get("retrieval_type") or retrieval_cfg.get("type") or RETRIEVAL_TYPE_HYBRID)
        try:
            threshold = float(rendered.get("retrieval_threshold", retrieval_cfg.get("threshold", 0.1)))
        except (TypeError, ValueError):
            threshold = 0.1

        response = KnowledgeBaseClient(kb_server).retrieve(
            context.user_id,
            kb_id,
            search_query,
            doc_ids,
            top_k,
            retrieval_type,
            threshold,
        )
        reference_list = list(response.get("reference_list") or []) if isinstance(response, dict) else []
        return {
            "kb_id": kb_id,
            "query": search_query,
            "reference_list": reference_list,
            "result": self.format_references(reference_list),
        }

    @staticmethod
    def format_references(reference_list: List[Dict[str, Any]]) -> str:
        sections: List[str] = []
        for index, item in enumerate(reference_list, start=1):
            metadata = item.get("metadata") or {}
            title = metadata.get("doc_name") or metadata.get("filename") or metadata.get("title") or f"Doc {index}"
            content = str(item.get("content") or "").strip()
            if content:
                sections.append(f"[{index}] {title}\n{content}")
        return "\n\n".join(sections)


class DocumentParseNode(WorkflowNode):
    node_types = {"document_parse", "document_extractor", "doc_extractor", "doc_parse"}

    def execute(self, context: WorkflowRuntimeContext) -> Any:
        from src.doc_processor.doc_processor import process_doc

        rendered = context.render_template(self.config)
        doc_location = str(rendered.get("doc_location") or rendered.get("path") or rendered.get("file_path") or "").strip()
        if not doc_location:
            raise ValueError("document_parse node requires doc_location/path/file_path")
        doc_name = str(rendered.get("doc_name") or rendered.get("filename") or Path(doc_location).name).strip()
        doc_id = str(rendered.get("doc_id") or Path(doc_location).stem).strip()
        doc_store_mode = str(rendered.get("doc_store_mode") or rendered.get("store_mode") or "local")
        start_page = coerce_positive_int(rendered.get("start_page", 0), fallback=0, minimum=0, maximum=100000)
        end_page = coerce_positive_int(rendered.get("end_page", 100000), fallback=100000, minimum=0, maximum=100000)
        progress: List[Dict[str, Any]] = []

        def callback(prog: Any = None, msg: str = "") -> None:
            progress.append({"progress": prog, "message": msg})

        chunks = process_doc(doc_id, doc_name, doc_store_mode, doc_location, callback, start_page, end_page)
        chunk_payloads = [
            {
                "content": getattr(chunk, "content", ""),
                "metadata": getattr(chunk, "metadata", {}),
            }
            for chunk in (chunks or [])
        ]
        return {
            "doc_id": doc_id,
            "doc_name": doc_name,
            "doc_location": doc_location,
            "chunks": chunk_payloads,
            "content": "\n\n".join(str(item.get("content") or "") for item in chunk_payloads if item.get("content")),
            "progress": progress,
        }


class RouterNode(WorkflowNode):
    node_types = {"if_else", "router", "condition", "conditional_branch"}

    def run(self, context: WorkflowRuntimeContext) -> Generator[ChunkMessage, None, NodeResult]:
        branch = self.next_from_router(context)
        return NodeResult(output={"branch": branch}, next_node=branch)
        yield  # pragma: no cover

    @staticmethod
    def previous_output_value(context: WorkflowRuntimeContext) -> Any:
        output = context.lookup_value("_previous_output")
        if isinstance(output, dict):
            for key in ("result", "content", "text", "output"):
                value = output.get(key)
                if value is not None:
                    return value
        return output

    @classmethod
    def condition_left_value(cls, context: WorkflowRuntimeContext, condition: Dict[str, Any]) -> Any:
        left_config = condition.get("left", "")
        normalized_left = "".join(str(left_config or "").split())
        if not normalized_left or normalized_left in {"{{query}}", "{{input}}"}:
            return cls.previous_output_value(context)
        return context.render_template(left_config)

    def compare_condition(self, context: WorkflowRuntimeContext, condition: Dict[str, Any]) -> bool:
        left = self.condition_left_value(context, condition)
        op = str(condition.get("op") or condition.get("operator") or "truthy").strip().lower()
        right = context.render_template(condition.get("right", condition.get("expected", "")))

        if op in {"truthy", "exists"}:
            return bool(left)
        if op in {"falsy", "empty"}:
            return not bool(left)
        if op in {"not_empty", "present"}:
            return bool(left)
        if op in {"eq", "equals", "=="}:
            return str(left) == str(right)
        if op in {"ne", "!=", "not_equals"}:
            return str(left) != str(right)
        if op == "contains":
            if not str(right):
                return False
            return str(right) in str(left)
        if op == "not_contains":
            if not str(right):
                return False
            return str(right) not in str(left)
        if op in {"gt", "gte", "lt", "lte", ">", ">=", "<", "<="}:
            try:
                left_num = float(left)
                right_num = float(right)
            except (TypeError, ValueError):
                return False
            return {
                "gt": left_num > right_num,
                ">": left_num > right_num,
                "gte": left_num >= right_num,
                ">=": left_num >= right_num,
                "lt": left_num < right_num,
                "<": left_num < right_num,
                "lte": left_num <= right_num,
                "<=": left_num <= right_num,
            }[op]
        return bool(left)

    def next_from_router(self, context: WorkflowRuntimeContext) -> str:
        branches = self.config.get("branches")
        if isinstance(branches, list):
            for branch in branches:
                if not isinstance(branch, dict):
                    continue
                condition = branch.get("condition")
                if isinstance(condition, dict) and self.compare_condition(context, condition):
                    return str(branch.get("next") or branch.get("target") or "")
            return str(self.config.get("else") or self.config.get("default") or "")

        condition = self.config.get("condition")
        if isinstance(condition, dict) and self.compare_condition(context, condition):
            return str(condition.get("then") or self.config.get("then") or self.config.get("next") or "")
        return str((condition or {}).get("else") if isinstance(condition, dict) else self.config.get("else") or self.config.get("default") or "")


class AnswerNode(WorkflowNode):
    node_types = {"answer", "end", "specified_reply"}

    def run(self, context: WorkflowRuntimeContext) -> Generator[ChunkMessage, None, NodeResult]:
        output = context.render_template(self.config.get("content") or self.config.get("answer") or self.config.get("input") or "")
        return NodeResult(output=output, should_stop=True)
        yield  # pragma: no cover


class HumanInputNode(WorkflowNode):
    node_types = {"human", "human_input", "form"}

    def run(self, context: WorkflowRuntimeContext) -> Generator[ChunkMessage, None, NodeResult]:
        output = context.render_template(self.config.get("prompt") or self.config.get("content") or "Workflow paused for user input.")
        return NodeResult(output=output, should_stop=True)
        yield  # pragma: no cover


DEFAULT_NODE_CLASSES: Iterable[Type[WorkflowNode]] = (
    StartNode,
    LlmNode,
    TemplateNode,
    VariableAssignerNode,
    ToolNode,
    AgentNode,
    KnowledgeSearchNode,
    DocumentParseNode,
    RouterNode,
    AnswerNode,
    HumanInputNode,
)


def build_node_registry(node_classes: Iterable[Type[WorkflowNode]] = DEFAULT_NODE_CLASSES) -> Dict[str, Type[WorkflowNode]]:
    registry: Dict[str, Type[WorkflowNode]] = {}
    for node_class in node_classes:
        for node_type in node_class.node_types:
            registry[node_type] = node_class
    return registry
