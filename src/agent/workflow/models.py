from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict


@dataclass
class WorkflowDefinition:
    raw: Dict[str, Any]
    start_node: str
    max_steps: int
    nodes: Dict[str, Dict[str, Any]]
    output_template: Any = ""


@dataclass
class NodeResult:
    output: Any
    next_node: str = ""
    should_stop: bool = False
    streamed_final_output: str = ""
