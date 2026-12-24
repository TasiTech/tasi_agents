"""Built-in tools shared by the platform catalog and the isolated worker."""
from pathlib import Path


def _factories():
    from src.agent.tools.code_tool import CodeTool
    from src.agent.tools.file_tools import ApplyPatchTool, EditFileTool, ListDirTool, ReadFileTool, WriteFileTool
    from src.agent.tools.kb_search_tool import KBSearchTool
    from src.agent.tools.plan_tool import UpdatePlanTool
    from src.agent.tools.shell_tool import ShellKillTool, ShellOutputTool, ShellTool
    from .packages import InstallPackageTool
    from .web_tools import WebFetchTool, WebSearchTool
    from .workspace_tools import InspectArtifactTool, PresentFilesTool, SearchFilesTool

    return {
        "python": lambda root, user: CodeTool(user, root),
        "shell": lambda root, user: ShellTool(user, root),
        "shell_output": lambda root, user: ShellOutputTool(user),
        "shell_kill": lambda root, user: ShellKillTool(user),
        "read_file": lambda root, user: ReadFileTool(root, root, user),
        "write_file": lambda root, user: WriteFileTool(root, root, user),
        "edit_file": lambda root, user: EditFileTool(root, root, user),
        "apply_patch": lambda root, user: ApplyPatchTool(root, root, user),
        "list_dir": lambda root, user: ListDirTool(root, root, user),
        "kb_search": lambda root, user: KBSearchTool(platform_managed=True),
        "install_package": lambda root, user: InstallPackageTool(root),
        "search_files": lambda root, user: SearchFilesTool(root),
        "inspect_artifact": lambda root, user: InspectArtifactTool(root),
        "present_files": lambda root, user: PresentFilesTool(),
        "web_search": lambda root, user: WebSearchTool(),
        "web_fetch": lambda root, user: WebFetchTool(),
        "update_plan": lambda root, user: UpdatePlanTool(),
    }


def tool_names():
    return tuple(_factories())


def tools(root: Path, user: str | None = None, names=None):
    return [make(root, user) for name, make in _factories().items() if names is None or name in names]
