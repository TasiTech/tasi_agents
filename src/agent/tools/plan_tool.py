"""Record the agent's current plan through the existing tool event stream."""

from src.agent.tools.base_tool import BaseTool, ToolResult


class UpdatePlanTool(BaseTool):
    name = "update_plan"
    description = "Record or refresh the current task plan. Provide the full list of steps and their statuses."
    parameters = {
        "type": "object",
        "properties": {
            "explanation": {"type": "string", "maxLength": 1000},
            "plan": {
                "type": "array", "minItems": 1, "maxItems": 20,
                "items": {
                    "type": "object",
                    "properties": {
                        "step": {"type": "string", "maxLength": 240},
                        "status": {"type": "string", "enum": ["pending", "in_progress", "completed"]},
                    },
                    "required": ["step", "status"],
                    "additionalProperties": False,
                },
            },
        },
        "required": ["plan"],
        "additionalProperties": False,
    }

    async def execute(self, plan, explanation=""):
        if not isinstance(plan, list) or not 1 <= len(plan) <= 20 or not isinstance(explanation, str) or len(explanation) > 1000:
            return ToolResult(success=False, error="Provide a plan with 1 to 20 steps and an optional explanation")
        labels = {"pending": "[ ]", "in_progress": "[~]", "completed": "[x]"}
        rows = []
        active = 0
        for item in plan:
            if not isinstance(item, dict) or item.keys() != {"step", "status"}:
                return ToolResult(success=False, error="Every plan item requires a step and a status")
            step, status = item["step"], item["status"]
            if (not isinstance(step, str) or not step.strip() or len(step) > 240
                    or not isinstance(status, str) or status not in labels):
                return ToolResult(success=False, error="Invalid plan step or status")
            rows.append(f"- {labels[status]} {' '.join(step.split())}")
            active += status == "in_progress"
        if active > 1:
            return ToolResult(success=False, error="A plan can have at most one step in progress")
        if explanation.strip():
            rows.insert(0, explanation.strip())
        return ToolResult(success=True, content="\n".join(rows))
