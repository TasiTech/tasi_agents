from __future__ import annotations

import json
from typing import Any, Dict, Iterable, List, Optional, Set

from src.agent.tools.base_tool import BaseTool, ToolResult
from src.agent.workflow.nodes import build_node_registry
from src.common import database_client, logger


INTERNAL_WORKFLOW_DESIGN_TOOLS = {"workflow_resource_catalog", "workflow_submit_design"}


def _as_record(value: Any) -> Dict[str, Any]:
    return value if isinstance(value, dict) else {}


def _as_string_list(value: Any) -> List[str]:
    if isinstance(value, list):
        return [str(item).strip() for item in value if str(item).strip()]
    if isinstance(value, str):
        return [item.strip() for item in value.split(",") if item.strip()]
    return []


def _coerce_int(value: Any, *, fallback: int, minimum: int, maximum: int) -> int:
    try:
        parsed = int(value)
    except (TypeError, ValueError):
        return fallback
    return max(minimum, min(maximum, parsed))


def _decode_set_members(values: Iterable[Any]) -> List[str]:
    decoded: List[str] = []
    for value in values:
        if isinstance(value, bytes):
            text = value.decode("utf-8", errors="replace")
        else:
            text = str(value)
        text = text.strip()
        if text:
            decoded.append(text)
    return sorted(set(decoded))


def list_kb_ids(user_id: str) -> List[str]:
    try:
        return _decode_set_members(database_client.smembers(f"kbs_{user_id}"))
    except Exception as exc:
        logger.debug("Failed to list knowledge bases for workflow designer: %s", exc)
        return []


def workflow_resource_catalog(user_id: str) -> Dict[str, Any]:
    from src.agent.tools.tools_manager import ToolsManager
    from src.agent.vm import bridge
    from src.agent import vm

    manager = ToolsManager.get_instance(user_id=user_id)
    tools: List[Dict[str, Any]] = []
    skills: List[Dict[str, Any]] = []
    if manager is not None:
        configured = list(getattr(manager, "tools", []) or []) + list(getattr(manager, "function_tools", []) or [])
        if bridge.channel is None:
            from src.agent.vm.mcp_catalog import saved_tools
            configured.extend(saved_tools(user_id) if vm.required(user_id) else getattr(manager, "mcp_tools", []))
        for tool in configured:
            name = str(getattr(tool, "name", "") or "").strip()
            if not name or name in INTERNAL_WORKFLOW_DESIGN_TOOLS:
                continue
            try:
                parameters = tool.parameters
            except Exception:
                parameters = {"type": "object", "properties": {}}
            tools.append(
                {
                    "name": name,
                    "display_name": str(getattr(tool, "display_name", "") or name),
                    "description": str(getattr(tool, "description", "") or ""),
                    "parameters": parameters if isinstance(parameters, dict) else {"type": "object", "properties": {}},
                }
            )
        try:
            details = manager.get_skills_details()
        except Exception:
            details = {}
        for display_name, detail in sorted(_as_record(details).items()):
            record = _as_record(detail)
            skills.append(
                {
                    "name": str(display_name),
                    "tool_name": str(record.get("tool_name") or record.get("name") or display_name),
                    "description": str(record.get("description") or ""),
                    "source": str(record.get("source") or ""),
                }
            )

    node_types = sorted(build_node_registry().keys())
    return {
        "tools": sorted(tools, key=lambda item: str(item.get("display_name") or item.get("name") or "")),
        "skills": skills,
        "knowledge_bases": list_kb_ids(user_id),
        "node_types": node_types,
    }


def normalize_workflow_design_payload(
    *,
    agent_config: Optional[Dict[str, Any]] = None,
    name: str = "",
    description: str = "",
    instruction: str = "",
    max_steps: Any = None,
    workflow: Optional[Dict[str, Any]] = None,
    summary: str = "",
) -> Dict[str, Any]:
    config = dict(agent_config or {})
    raw_workflow = dict(_as_record(config.get("workflow")) or _as_record(workflow))
    normalized_max_steps = _coerce_int(
        raw_workflow.get("max_steps", config.get("max_steps", max_steps)),
        fallback=20,
        minimum=1,
        maximum=100,
    )
    raw_workflow["max_steps"] = normalized_max_steps
    normalized_name = str(config.get("name") or name or "workflow_agent").strip() or "workflow_agent"
    return {
        "agent_config": {
            **config,
            "agent_class": "WorkflowAgent",
            "name": normalized_name,
            "description": str(config.get("description") or description or "A structured workflow agent.").strip(),
            "instruction": str(config.get("instruction") or instruction or "Execute the configured workflow reliably.").strip(),
            "memory": bool(config.get("memory", True)),
            "workflow": raw_workflow,
        },
        "summary": str(summary or "").strip(),
    }


def _available_sets(user_id: str) -> tuple[Set[str], Set[str], Set[str]]:
    catalog = workflow_resource_catalog(user_id)
    tool_names = {
        str(item.get("name") or "").strip()
        for item in catalog.get("tools", [])
        if isinstance(item, dict) and str(item.get("name") or "").strip()
    }
    skill_names: Set[str] = set()
    for item in catalog.get("skills", []):
        if not isinstance(item, dict):
            continue
        for key in ("name", "tool_name"):
            value = str(item.get(key) or "").strip()
            if value:
                skill_names.add(value)
    return tool_names, skill_names, set(_as_string_list(catalog.get("knowledge_bases")))


def validate_workflow_agent_config(agent_config: Dict[str, Any], *, user_id: str = "") -> Dict[str, Any]:
    errors: List[str] = []
    warnings: List[str] = []
    registry = build_node_registry()
    workflow = _as_record(agent_config.get("workflow"))
    nodes = _as_record(workflow.get("nodes"))
    start = str(workflow.get("start") or next(iter(nodes.keys()), "")).strip()
    tool_names, skill_names, kb_ids = _available_sets(user_id)

    if str(agent_config.get("agent_class") or "") != "WorkflowAgent":
        errors.append("agent_config.agent_class must be WorkflowAgent.")
    if not nodes:
        errors.append("workflow.nodes must contain at least one node.")
    if start and start not in nodes:
        errors.append(f"workflow.start points to missing node: {start}.")

    output_keys: Set[str] = set()
    referenced_nodes: Set[str] = set()
    for node_id, raw_node in nodes.items():
        node = _as_record(raw_node)
        node_type = str(node.get("type") or "llm").strip().lower()
        if node_type not in registry:
            errors.append(f"Node {node_id} has unsupported type: {node_type}.")
        if ("conditions" in node or "default_next" in node) and node_type not in {"if_else", "router", "condition"}:
            errors.append(f"Node {node_id} uses unsupported conditions/default_next routing; use an if_else node instead.")
        output_key = str(node.get("output_key") or "").strip()
        if output_key:
            if output_key in output_keys:
                warnings.append(f"Output key {output_key} is used more than once.")
            output_keys.add(output_key)

        for field in ("next",):
            target = str(node.get(field) or "").strip()
            if target:
                referenced_nodes.add(target)
                if target not in nodes:
                    errors.append(f"Node {node_id}.{field} points to missing node: {target}.")
        if node_type in {"if_else", "router", "condition"}:
            condition = _as_record(node.get("condition"))
            for field in ("then", "else"):
                target = str(condition.get(field) or "").strip()
                if target:
                    referenced_nodes.add(target)
                    if target not in nodes:
                        errors.append(f"Node {node_id}.condition.{field} points to missing node: {target}.")
        if node_type in {"tool", "function"}:
            tool_name = str(node.get("tool") or node.get("tool_name") or "").strip()
            if not tool_name:
                warnings.append(f"Tool node {node_id} does not select a tool.")
            elif tool_names and tool_name not in tool_names:
                warnings.append(f"Tool node {node_id} selects unavailable tool: {tool_name}.")
        if node_type in {"kb_search", "knowledge", "retrieval"}:
            kb_id = str(node.get("kb_id") or "").strip()
            if kb_id and kb_ids and kb_id not in kb_ids:
                warnings.append(f"Knowledge node {node_id} selects unavailable knowledge base: {kb_id}.")
        if node_type in {"agent", "app", "sub_workflow"}:
            for tool_name in _as_string_list(node.get("tools") or node.get("tool_names")):
                if tool_names and tool_name not in tool_names:
                    warnings.append(f"Agent node {node_id} selects unavailable tool: {tool_name}.")
            for skill_name in _as_string_list(node.get("skills") or node.get("skill_names")):
                if skill_names and skill_name not in skill_names:
                    warnings.append(f"Agent node {node_id} selects unavailable skill: {skill_name}.")
            kb_id = str(node.get("kb_id") or "").strip()
            if kb_id and kb_ids and kb_id not in kb_ids:
                warnings.append(f"Agent node {node_id} selects unavailable knowledge base: {kb_id}.")

    if start and start in nodes:
        reachable: Set[str] = set()
        stack = [start]
        while stack:
            current = stack.pop()
            if current in reachable or current not in nodes:
                continue
            reachable.add(current)
            node = _as_record(nodes[current])
            for target in [node.get("next")]:
                target_id = str(target or "").strip()
                if target_id and target_id not in reachable:
                    stack.append(target_id)
            condition = _as_record(node.get("condition"))
            for target in (condition.get("then"), condition.get("else")):
                target_id = str(target or "").strip()
                if target_id and target_id not in reachable:
                    stack.append(target_id)
        unreachable = sorted(set(nodes.keys()) - reachable)
        if unreachable:
            warnings.append(f"Unreachable node(s): {', '.join(unreachable)}.")

    return {
        "valid": not errors,
        "errors": errors,
        "warnings": warnings,
        "node_count": len(nodes),
        "max_steps": _coerce_int(workflow.get("max_steps"), fallback=20, minimum=1, maximum=100),
    }


class WorkflowResourceCatalogTool(BaseTool):
    def __init__(self, user_id: str | None = None):
        self.user_id = user_id or "default_user"

    @property
    def name(self) -> str:
        return "workflow_resource_catalog"

    @property
    def description(self) -> str:
        return "List available workflow node types, tools, skills, and knowledge bases for designing a WorkflowAgent."

    @property
    def parameters(self) -> dict[str, Any]:
        return {"type": "object", "properties": {}}

    async def execute(self, **kwargs: Any) -> ToolResult:
        return ToolResult(success=True, content=json.dumps(workflow_resource_catalog(self.user_id), ensure_ascii=False))


class WorkflowSubmitDesignTool(BaseTool):
    def __init__(self, user_id: str | None = None):
        self.user_id = user_id or "default_user"

    @property
    def name(self) -> str:
        return "workflow_submit_design"

    @property
    def description(self) -> str:
        return "Submit the final WorkflowAgent design. The tool validates nodes, edges, selected tools, skills, and knowledge bases."

    @property
    def parameters(self) -> dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "agent_config": {"type": "object", "description": "Complete WorkflowAgent config."},
                "name": {"type": "string"},
                "description": {"type": "string"},
                "instruction": {"type": "string"},
                "max_steps": {"type": "integer", "minimum": 1, "maximum": 100},
                "workflow": {"type": "object", "description": "Workflow definition with start, max_steps, and nodes."},
                "summary": {"type": "string", "description": "Short description of what changed."},
            },
        }

    async def execute(self, **kwargs: Any) -> ToolResult:
        payload = normalize_workflow_design_payload(
            agent_config=_as_record(kwargs.get("agent_config")),
            name=str(kwargs.get("name") or ""),
            description=str(kwargs.get("description") or ""),
            instruction=str(kwargs.get("instruction") or ""),
            max_steps=kwargs.get("max_steps"),
            workflow=_as_record(kwargs.get("workflow")),
            summary=str(kwargs.get("summary") or ""),
        )
        validation = validate_workflow_agent_config(payload["agent_config"], user_id=self.user_id)
        content = json.dumps({**payload, "validation": validation}, ensure_ascii=False)
        if validation["valid"]:
            return ToolResult(success=True, content=content)
        return ToolResult(success=False, content=content, error="Workflow design validation failed.")
