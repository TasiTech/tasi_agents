from types import SimpleNamespace

from src.agent.tools.tools_manager import ToolsManager


def test_tools_manager_all_marker_returns_root_tools_without_mcp() -> None:
    manager = object.__new__(ToolsManager)
    manager.tools = [SimpleNamespace(name="python")]
    manager.function_tools = [SimpleNamespace(name="function_tool")]
    manager.mcp_tools = [SimpleNamespace(name="mcp_tool")]
    manager.skill_tools = [SimpleNamespace(name="skill_tool")]

    tools = manager.get_tools(["ALL"])

    assert [tool.name for tool in tools] == ["python", "function_tool", "skill_tool"]


def test_tools_manager_explicit_mcp_prefix_loads_mcp_tools() -> None:
    manager = object.__new__(ToolsManager)
    manager.tools = []
    manager.function_tools = []
    manager.mcp_tools = [
        SimpleNamespace(name="search", mcp_server_name="browser"),
        SimpleNamespace(name="query", mcp_server_name="database"),
    ]
    manager.skill_tools = []

    tools = manager.get_tools(["mcps.browser"])

    assert [tool.name for tool in tools] == ["search"]
