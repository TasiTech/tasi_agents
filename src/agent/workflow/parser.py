from __future__ import annotations

from typing import Any, Dict

from src.agent.workflow.models import WorkflowDefinition


class WorkflowParser:
    """Normalize workflow configuration into the runtime shape."""

    @staticmethod
    def coerce_positive_int(value: Any, *, fallback: int, minimum: int, maximum: int) -> int:
        try:
            parsed = int(value)
        except (TypeError, ValueError):
            return fallback
        return max(minimum, min(maximum, parsed))

    @staticmethod
    def node_id(node: Dict[str, Any], fallback: str) -> str:
        return str(node.get("id") or node.get("name") or fallback).strip() or fallback

    @classmethod
    def normalize_nodes(cls, workflow: Dict[str, Any]) -> Dict[str, Dict[str, Any]]:
        raw_nodes = workflow.get("nodes") or {}
        if isinstance(raw_nodes, dict):
            return {
                str(node_id): {**(node if isinstance(node, dict) else {}), "id": str(node_id)}
                for node_id, node in raw_nodes.items()
            }
        if isinstance(raw_nodes, list):
            result: Dict[str, Dict[str, Any]] = {}
            for index, raw_node in enumerate(raw_nodes):
                if not isinstance(raw_node, dict):
                    continue
                node_id = cls.node_id(raw_node, f"node_{index + 1}")
                result[node_id] = {**raw_node, "id": node_id}
            return result
        return {}

    @classmethod
    def parse(cls, workflow: Dict[str, Any], args: Dict[str, Any] | None = None) -> WorkflowDefinition:
        args = args or {}
        raw = dict(workflow or {})
        nodes = cls.normalize_nodes(raw)
        start_node = str(raw.get("start") or next(iter(nodes.keys()), ""))
        max_steps = cls.coerce_positive_int(
            raw.get("max_steps", args.get("max_steps", 20)),
            fallback=20,
            minimum=1,
            maximum=100,
        )
        return WorkflowDefinition(
            raw=raw,
            start_node=start_node,
            max_steps=max_steps,
            nodes=nodes,
            output_template=raw.get("output") or raw.get("answer") or "",
        )
