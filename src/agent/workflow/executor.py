from __future__ import annotations

from typing import Dict, Generator, Type

from src.common.messages import ChunkMessage
from src.agent.workflow.context import WorkflowRuntimeContext
from src.agent.workflow.models import NodeResult
from src.agent.workflow.nodes import WorkflowNode, build_node_registry


class WorkflowNodeExecutor:
    """Create and execute workflow node classes."""

    def __init__(self, registry: Dict[str, Type[WorkflowNode]] | None = None):
        self.registry = registry or build_node_registry()

    def create_node(self, node_id: str, config: dict) -> WorkflowNode:
        node_type = str(config.get("type") or "llm").strip().lower()
        node_class = self.registry.get(node_type)
        if node_class is None:
            raise ValueError(f"Unsupported workflow node type: {node_type}")
        return node_class(node_id=node_id, config=config)

    def execute(self, node_id: str, config: dict, context: WorkflowRuntimeContext) -> Generator[ChunkMessage, None, NodeResult]:
        node = self.create_node(node_id, config)
        result = yield from node.run(context)
        context.store_output(node_id, config, result.output)
        return result
