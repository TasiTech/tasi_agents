from __future__ import annotations

import datetime
import uuid
from typing import Any, Dict, Generator, List, Optional

from src.agent.base_agent import BaseAgent
from src.agent.runtime.steering import checkpoint
from src.common import logger
from src.common.messages import ChunkMessage
from src.agent.workflow.context import WorkflowRuntimeContext
from src.agent.workflow.executor import WorkflowNodeExecutor
from src.agent.workflow.models import WorkflowDefinition
from src.agent.workflow.parser import WorkflowParser


class WorkflowRunner:
    """Run a parsed workflow definition step by step."""

    def __init__(
        self,
        *,
        agent: BaseAgent,
        workflow: Dict[str, Any],
        parser: WorkflowParser | None = None,
        executor: WorkflowNodeExecutor | None = None,
    ):
        self.agent = agent
        self.workflow = dict(workflow or {})
        self.parser = parser or WorkflowParser()
        self.definition = self.parser.parse(self.workflow, args=getattr(agent, "args", {}) or {})
        self.executor = executor or WorkflowNodeExecutor()

    @property
    def max_steps(self) -> int:
        return self.definition.max_steps

    def _initial_state(self, context: WorkflowRuntimeContext, definition: WorkflowDefinition) -> Dict[str, Any]:
        return {
            "run_id": context.run_id,
            "user_id": self.agent.user_id,
            "session_id": self.agent.session_id,
            "agent_name": self.agent.name,
            "status": "running",
            "current_node": definition.start_node,
            "steps": [],
            "variables": context.variables,
            "created_at": datetime.datetime.now().isoformat(),
        }

    @staticmethod
    def _node_type(node: Dict[str, Any]) -> str:
        return str(node.get("type") or "llm").strip().lower()

    def run(self, query: str, history: Optional[List[Dict[str, Any]]] = None) -> Generator[ChunkMessage, None, None]:
        from src.agent.vm.routing import block_host_tools
        block_host_tools(self.agent.user_id)
        definition = self.definition
        if not definition.nodes:
            context = WorkflowRuntimeContext(agent=self.agent, workflow=self.workflow, query=query, history=history, run_id=uuid.uuid4().hex)
            yield context.chunk("final_chunk", "Workflow is not configured.")
            return

        context = WorkflowRuntimeContext(agent=self.agent, workflow=self.workflow, query=query, history=history, run_id=uuid.uuid4().hex)
        state = self._initial_state(context, definition)
        self.agent._persist_session_system_prompt(self.agent.instruction)
        context.persist_workflow_state(state)

        current = definition.start_node
        final_output = ""
        last_output: Any = None
        last_node_id = ""
        streamed_final_output = ""
        try:
            for _ in range(definition.max_steps):
                if not current:
                    state["status"] = "completed"
                    break
                if current not in definition.nodes:
                    raise ValueError(f"Workflow node {current} not found")

                update = checkpoint(self.agent)
                context.apply_live_input(update)
                yield from update.chunks(self.agent.name)

                node = definition.nodes[current]
                state["current_node"] = current
                step = {
                    "node": current,
                    "type": self._node_type(node),
                    "status": "running",
                    "started_at": datetime.datetime.now().isoformat(),
                }
                state["steps"].append(step)
                context.persist_workflow_state(state)
                yield context.emit_step(current, "started")

                context.variables["_previous_node"] = last_node_id
                context.variables["_previous_output"] = last_output
                result = yield from self.executor.execute(current, node, context)
                last_output = result.output
                last_node_id = current
                streamed_final_output += result.streamed_final_output
                step["status"] = "completed"
                step["finished_at"] = datetime.datetime.now().isoformat()
                step["output_preview"] = context.json_text(result.output)[:1000]
                context.persist_workflow_state(state)
                yield context.emit_step(current, "completed")

                if node.get("return_content") is True and result.output:
                    yield context.chunk("intermediate_chunk", context.json_text(result.output), data_type="workflow_output")

                if result.should_stop:
                    final_output = context.json_text(result.output)
                    state["status"] = "paused" if self._node_type(node) in {"human", "human_input", "form"} else "completed"
                    break
                current = result.next_node
            else:
                state["status"] = "failed"
                final_output = f"Workflow stopped after reaching max_steps={definition.max_steps}."

            if not final_output:
                if definition.output_template:
                    final_output = str(context.render_template(definition.output_template))
                elif last_output is not None:
                    final_output = context.json_text(last_output)
                else:
                    final_output = context.json_text(context.variables)

            state["finished_at"] = datetime.datetime.now().isoformat()
            state["variables"] = context.variables
            context.persist_workflow_state(state)
            if final_output.strip() != streamed_final_output.strip():
                yield context.chunk("final_chunk", final_output)
            if final_output:
                self.agent._save_to_memory(
                    [
                        {"role": "user", "content": query},
                        {"role": "assistant", "content": final_output},
                    ]
                )
        except Exception as e:
            logger.error("WorkflowAgent %s failed: %s", self.agent.name, e)
            state["status"] = "failed"
            state["error"] = str(e)
            state["finished_at"] = datetime.datetime.now().isoformat()
            context.persist_workflow_state(state)
            yield context.chunk("final_chunk", f"Workflow failed: {e}")
