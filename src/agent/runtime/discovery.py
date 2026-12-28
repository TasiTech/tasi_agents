"""Local discovery exposes only tools already equipped on this agent."""
import json
import re

from src.agent.tools.base_tool import BaseTool, ToolResult
from src.agent.tools.shell_tool import SHELL_CONTROL_TOOLS, shell_controls_available

CORE = {"read_file", "list_dir", "search_files", "inspect_artifact", "kb_search",
        "programmatic_mcp", "live_task_queue", "update_plan", "present_files"} | SHELL_CONTROL_TOOLS


def tokens(text):
    result = set(re.findall(r"[a-z0-9_]+", text.lower()))
    for sequence in re.findall(r"[\u4e00-\u9fff]+", text):
        result.update(sequence[i:i + 2] for i in range(max(1, len(sequence) - 1)))
    return result


class ToolCatalog:
    def __init__(self, tools, args, settings, agent=None):
        from .policy import action

        tools = list(tools or [])
        self.skills = {}
        self.tools = []
        for tool in tools:
            if action(tool, settings) == "deny":
                continue
            if getattr(tool, "type", "tool") == "skill":
                self.skills.setdefault(tool.name, tool)
            else:
                self.tools.append(tool)
        self.skill_loader = LoadSkill() if self.skills else None
        if self.skill_loader and any(tool.name == self.skill_loader.name for tool in tools):
            raise ValueError("load_skill is reserved for the skill catalog")
        if settings.programmatic_tools_enabled and agent is not None and (args or {}).get("programmatic_tools") is not False:
            from src.agent.sandbox.context import agent_sandbox_enabled
            if agent_sandbox_enabled(agent):
                from .programmatic import ProgrammaticTool
                program = ProgrammaticTool(agent, self.tools)
                if program.tools:
                    if any(tool.name == "programmatic_mcp" for tool in self.tools):
                        raise ValueError("programmatic_mcp is reserved")
                    self.tools.append(program)
        choice = (args or {}).get("deferred_tools")
        selected = set(choice) if isinstance(choice, list) else None
        defer_by_default = choice is True or len(self.tools) > settings.deferred_tools_threshold
        self.deferred = set()
        if settings.deferred_tools_enabled and choice is not False:
            self.deferred = {
                tool.name for tool in self.tools if tool.name not in CORE
                and (tool.name in selected if selected is not None else
                     defer_by_default or getattr(tool, "type", "tool") == "mcp")
            }
        if self.deferred and any(tool.name == "tool_search" for tool in tools):
            raise ValueError("tool_search is reserved for deferred discovery")
        self.loaded = set()
        search = ToolSearch(self)
        self.search = search if self.deferred and action(search, settings) != "deny" else None
        self.enabled = bool(self.search)

    def _available_tools(self):
        if shell_controls_available():
            return self.tools
        return [tool for tool in self.tools if tool.name not in SHELL_CONTROL_TOOLS]

    def visible(self):
        tools = [tool for tool in self._available_tools() if tool.name not in self.deferred or tool.name in self.loaded]
        return tools + [tool for tool in (self.skill_loader, self.search) if tool]

    def find(self, name):
        for tool in (self.skill_loader, self.search, *self.tools):
            if tool and tool.name == name:
                return tool
        # Old sessions can still refer to an equipped skill by its own tool name.
        return self.skills.get(name)

    def requested_skills(self, query):
        names = []
        for token in str(query or "").split():
            if not token.startswith("$"):
                break
            name = token[1:]
            if name in self.skills:
                names.append(name)
        return list(dict.fromkeys(names))

    def deferred_services(self):
        return sorted({
            tool.mcp_server_name for tool in self.tools
            if tool.name in self.deferred and getattr(tool, "mcp_server_name", "")
        })

    def discover(self, query, limit, available=None):
        if not isinstance(query, str) or not query.strip() or len(query) > 2000 or not 1 <= limit <= 10:
            raise ValueError("Use a nonempty query and a limit between 1 and 10")
        query = query.strip().lower()
        terms = tokens(query)
        scored = []
        for tool in self._available_tools():
            if available is not None and tool.name not in available:
                self.loaded.discard(tool.name)
                continue
            name = tool.name.lower()
            description = str(tool.description).lower()
            service = str(getattr(tool, "mcp_server_name", "")).lower()
            score = (100 if query in (name, service) else 0) + sum(
                10 if word in name or word in service else 2 if word in description else 0 for word in terms)
            if score:
                scored.append((score, tool.name, tool))
        found = [item[2] for item in sorted(scored, key=lambda item: (-item[0], item[1]))[:limit]]
        self.loaded.update(tool.name for tool in found)
        return [tool.to_openai_schema()["function"] for tool in found]


class LoadSkill(BaseTool):
    """The loop resolves this schema to the selected skill before approval."""
    name = "load_skill"
    description = "Read an equipped skill's instructions or a supporting file. Use the name from the skills index."
    parameters = {
        "type": "object",
        "properties": {
            "name": {"type": "string", "description": "Name of the equipped skill"},
            "ref_path": {"type": "string", "description": "Optional path inside the skill directory"},
        },
        "required": ["name"],
        "additionalProperties": False,
    }


class ToolSearch(BaseTool):
    def __init__(self, catalog):
        self.catalog = catalog
        self.available = None

    def bind_approval(self, reply):
        self.available = frozenset(reply["available"])
        return reply["receipt"]

    @property
    def name(self):
        return "tool_search"

    @property
    def description(self):
        return "Find equipped tools by tool name, MCP service, or task. Definitions become callable on following turns. Use the skills index to choose skills."

    @property
    def parameters(self):
        return {"type": "object", "properties": {"query": {"type": "string"}, "limit": {"type": "integer", "minimum": 1, "maximum": 10, "default": 5}}, "required": ["query"], "additionalProperties": False}

    async def execute(self, query, limit=5):
        available, self.available = self.available, None
        if available is None:
            from src.agent.runtime.policy import action
            from src.agent.runtime.service import run_service
            settings = run_service.settings()
            available = {tool.name for tool in self.catalog.tools if action(tool, settings) != "deny"}
        try:
            return ToolResult(success=True, content=json.dumps(
                {"tools": self.catalog.discover(query, int(limit), available)}, ensure_ascii=False))
        except (ValueError, TypeError) as exc:
            return ToolResult(success=False, error=str(exc))
