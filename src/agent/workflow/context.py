from __future__ import annotations

import datetime
import json
import re
from pathlib import Path
from typing import Any, Dict, List, Optional

from src.agent.base_agent import BaseAgent
from src.agent.tools.workspace_paths import get_user_workspace_subdir
from src.common import logger
from src.common.messages import ChunkMessage


class WorkflowRuntimeContext:
    """Shared run state for one workflow execution."""

    def __init__(
        self,
        *,
        agent: BaseAgent,
        workflow: Dict[str, Any],
        query: str,
        history: Optional[List[Dict[str, Any]]],
        run_id: str,
    ):
        self.agent = agent
        self.workflow = workflow
        self.query = query
        self.history = list(history or [])
        self.run_id = run_id
        self.variables: Dict[str, Any] = {
            "query": query,
            "input": query,
            "history": self.history,
            "run_id": run_id,
        }

    @property
    def user_id(self) -> str:
        return self.agent.user_id

    @property
    def session_id(self) -> str:
        return self.agent.session_id

    @property
    def args(self) -> Dict[str, Any]:
        return dict(getattr(self.agent, "args", {}) or {})

    def json_text(self, value: Any) -> str:
        if isinstance(value, str):
            return value
        return json.dumps(value, ensure_ascii=False, indent=2, default=str)

    def chunk(self, chunk_type: str, content: Any, *, data_type: str = "text") -> ChunkMessage:
        return ChunkMessage(
            chunk_type=chunk_type,
            data_type=data_type,
            content=content,
            time=str(datetime.datetime.now()),
            agent_name=self.agent.name,
        )

    def emit_step(self, node_id: str, status: str, detail: str = "") -> ChunkMessage:
        suffix = f": {detail}" if detail else ""
        return self.chunk("intermediate_chunk", f"[workflow] {node_id} {status}{suffix}", data_type="workflow_status")

    def apply_live_input(self, update):
        if not update.messages:
            return
        texts = [item["text"] for item in update.messages]
        self.query = "\n\n".join([self.query, *texts])
        self.history.extend({"role": "user", "content": text} for text in texts)
        self.variables.update(query=self.query, input=self.query, latest_user_input=texts[-1])

    def workflow_state_path(self) -> Optional[Path]:
        run_dir = get_user_workspace_subdir(self.user_id, "workflow_runs", create=True)
        if run_dir is None:
            return None
        return run_dir / f"{self.run_id}.json"

    def persist_workflow_state(self, state: Dict[str, Any]) -> None:
        state_path = self.workflow_state_path()
        if state_path is None:
            return
        try:
            state_path.write_text(json.dumps(state, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
        except Exception as e:
            logger.warning("Failed to persist workflow state %s: %s", self.run_id, e)

    def lookup_value(self, expression: str) -> Any:
        key = expression.strip()
        if key == "query":
            return self.query
        if key.startswith("variables."):
            key = key[len("variables."):]

        current: Any = self.variables
        for part in key.split("."):
            if isinstance(current, dict):
                current = current.get(part)
            elif isinstance(current, list):
                try:
                    current = current[int(part)]
                except (ValueError, IndexError):
                    return ""
            else:
                return ""
        return current

    def render_template(self, value: Any) -> Any:
        if isinstance(value, dict):
            return {key: self.render_template(item) for key, item in value.items()}
        if isinstance(value, list):
            return [self.render_template(item) for item in value]
        if not isinstance(value, str):
            return value

        pattern = re.compile(r"{{\s*([^{}]+?)\s*}}")

        def replace(match: re.Match[str]) -> str:
            resolved = self.lookup_value(match.group(1))
            if isinstance(resolved, (dict, list)):
                return json.dumps(resolved, ensure_ascii=False)
            if resolved is None:
                return ""
            return str(resolved)

        return pattern.sub(replace, value)

    def store_output(self, node_id: str, node: Dict[str, Any], output: Any) -> None:
        self.variables[node_id] = output
        output_key = str(node.get("output_key") or "").strip()
        if output_key:
            self.variables[output_key] = output
