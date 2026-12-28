from typing import Any, Iterable, Optional

from src.agent.tools.base_tool import BaseTool


def _tool_type(tool: BaseTool) -> str:
    try:
        return str(getattr(tool, "type", "tool") or "tool")
    except Exception:
        return "tool"


def render_skill_index(tools: Optional[Iterable[BaseTool]]) -> str:
    skill_tools = [tool for tool in (tools or []) if _tool_type(tool) == "skill"]
    if not skill_tools:
        return "No skills are enabled for this agent."

    lines: list[str] = []
    for tool in skill_tools:
        description = " ".join(str(tool.description).split())
        summary = description if len(description) <= 240 else description[:239] + "…"
        lines.append(f"- {tool.name}: {summary}")
    return "\n".join(lines)


def build_agent_prompt(
    *,
    agent_name: str,
    agent_kind: str,
    instruction: str,
    tools: Optional[Iterable[BaseTool]] = None,
    memory_context: str = "",
    emotion_instruction: str = "",
    language_instruction: str = "",
    deferred_tools: bool = False,
    deferred_services: Iterable[str] = (),
) -> str:
    tools = list(tools or [])
    skill_tools = [tool for tool in tools if _tool_type(tool) == "skill"]
    non_skill_tools = [tool for tool in tools if _tool_type(tool) != "skill"]

    if agent_kind == "root":
        role_lines = [
            "You are the Loop Agent, the main coordinator for the user's task.",
            "Plan the work, choose the right tools or skills, iterate on observations, and synthesize the final answer.",
            "Batch independent reads or lookups in one model turn. Use installed packages when they can produce the requested deliverable.",
        ]
    else:
        role_lines = [
            f"You are {agent_name}, a focused task agent.",
            "Answer directly when no tool is needed, and use tools when they materially improve correctness.",
        ]

    from src.agent.sandbox import sandbox_service
    sandbox_note = ""
    if sandbox_service.enabled():
        sandbox_note = (
            "Execution sandbox is enabled. Shell commands use POSIX syntax, including when the API host is Windows. "
            "Use relative paths inside the current isolated workspace; Docker maps it to /workspace. "
            "Python and file tools share that directory. Install dependencies into .venv, not system paths. "
            "Conversation attachments are automatically staged at the sandbox relative file paths shown in their context. "
            "Generated or modified files are automatically registered; use the download URLs returned by tools instead of inventing host paths. "
            "Each execution starts a new code process; Python variables do not persist. "
            "Do not request host paths or attempt to disable the sandbox. Local stdio MCP and host custom tools are unavailable."
        )
    sections: list[str] = [
        instruction.strip(),
        sandbox_note,
        "",
        "## Agent Role",
        *[f"- {line}" for line in role_lines],
        "",
        "## Operating Model",
        "- Work in a local workspace context. Prefer workspace-relative paths unless a tool or skill gives an absolute path.",
        "- Use available tools for filesystem, shell, knowledge-base, MCP, browser, or automation work when they improve correctness.",
        "- Keep tool calls precise and bounded. After each tool result, decide the next useful action instead of repeating the same call.",
        "- If a required tool, file, dependency, credential, or user decision is unavailable, state the blocker clearly.",
        "- Final answers should be grounded in completed steps, tool evidence, or an explicit blocked/degraded reason.",
        "",
        "## Tool Inventory",
    ]

    if non_skill_tools:
        sections.extend(
            f"- {tool.name}: {tool.description}"
            for tool in non_skill_tools
        )
        if any(tool.name == "update_plan" for tool in non_skill_tools):
            sections.append("Use update_plan for multi-step work when a shared plan helps. Update the active step as work progresses.")
        if any(tool.name == "present_files" for tool in non_skill_tools):
            sections.append("After verifying the deliverables, use present_files with their workspace paths. The application attaches the selected copies at completion.")
    else:
        sections.append("No non-skill tools are enabled for this agent.")
    services = ", ".join(deferred_services)
    if services:
        sections.append(f"MCP services searchable on demand: {services}")

    sections.extend(["", "## Skill Execution Model"])
    if deferred_tools:
        sections.append("Some equipped tools are deferred. Use tool_search with a task, tool name, or MCP service name to discover them. Discovery does not grant permissions.")
    if skill_tools:
        sections.extend(
            [
                "- Relevant equipped skills can be loaded before the first response. Leading $skill-name mentions explicitly select equipped skills.",
                "- Use the loaded skill guidance supplied with the current request. For other matching workflows, call load_skill with the skill name to read SKILL.md.",
                "- Use load_skill with ref_path to read only the relevant supporting files. Resolve relative paths from the skill directory returned by the tool.",
                "- Follow skill guidance within the current permissions. Use the available tools to perform and verify the work.",
                "- After reading a relevant skill, the next substantive action should be required tool calls, a concise question for missing critical input, or an explicit blocked/degraded explanation.",
            ]
        )
    else:
        sections.append("- Skill execution is not enabled for this agent. Do not invent or assume skill instructions.")

    sections.extend(
        [
            "",
            "## Installed Skills Index",
            render_skill_index(skill_tools),
        ]
    )

    if memory_context:
        sections.extend(
            [
                "",
                "## Persistent Memory Snapshot",
                "Use these previous interaction facts only when relevant to the current task.",
                memory_context,
            ]
        )

    if emotion_instruction:
        sections.extend(["", emotion_instruction.strip()])

    if language_instruction:
        sections.extend(["", language_instruction.strip()])

    return "\n".join(section for section in sections if section is not None)
