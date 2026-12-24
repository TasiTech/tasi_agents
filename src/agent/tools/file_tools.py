import os
import sys
import difflib
from pathlib import Path
from typing import Any

sys.path.append(os.path.dirname(__file__))
sys.path.append(os.path.join(os.path.dirname(os.path.realpath(__file__)), ".."))
sys.path.append(os.path.join(os.path.dirname(os.path.realpath(__file__)), "../.."))

from src.agent.tools.base_tool import BaseTool, ToolResult
from src.agent.tools.workspace_paths import get_user_workspace_root, guest_workspace_path
from src.agent.sandbox import sandbox_service
from src.agent.sandbox.file_tools import execute_file_tool
from src.agent.sandbox.file_pages import list_page, read_page
from src.agent.sandbox.patches import apply_update, parse_update_patch
from src.agent.vm.routing import block_host_tools


def _resolve_path(path: str, workspace: Path | None = None, allowed_dir: Path | None = None, *, write=False) -> Path:
    """Resolve path against workspace (if relative) and enforce directory restriction."""
    p = guest_workspace_path(Path(path).expanduser(), workspace)
    if not p.is_absolute() and workspace:
        p = workspace / p
    resolved = p.resolve()
    if allowed_dir:
        try:
            resolved.relative_to(allowed_dir.resolve())
        except ValueError:
            raise PermissionError(f"Path {path} is outside allowed directory {allowed_dir}")
        if write and os.getenv("TASI_VM_WORKER") == "1" and resolved.is_relative_to(allowed_dir.resolve() / ".skills"):
            raise PermissionError("The .skills directory is read-only. Save changes elsewhere in the workspace.")
    return resolved


class ReadFileTool(BaseTool):
    """Tool to read file contents."""

    def __init__(self, workspace: Path | None = None, allowed_dir: Path | None = None, user_id: str | None = None):
        self._workspace = workspace or get_user_workspace_root(user_id, create=True)
        self._sandbox_user_id = user_id or "default_user"
        self._allowed_dir = allowed_dir

    @property
    def name(self) -> str:
        return "read_file"
    
    @property
    def description(self) -> str:
        return "Read a bounded page of UTF-8 text, with a 1-based start line and a line limit. Use document parsing for binary documents."
    
    @property
    def parameters(self) -> dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "path": {
                    "type": "string",
                    "description": "The file path to read"
                },
                "start_line": {"type": "integer", "minimum": 1, "maximum": 100000, "default": 1},
                "limit": {"type": "integer", "minimum": 1, "maximum": 500, "default": 200},
            },
            "required": ["path"]
        }
    
    async def execute(self, path: str, start_line=1, limit=200, **kwargs: Any) -> ToolResult:
        try:
            block_host_tools(self._sandbox_user_id)
            if sandbox_service.enabled():
                return await execute_file_tool(self._sandbox_user_id, "read", path, allowed_dir=self._allowed_dir,
                                               start_line=start_line, limit=limit)
            file_path = _resolve_path(path, self._workspace, self._allowed_dir)
            if not file_path.exists():
                return ToolResult(success=False, error=f"File not found: {path}")
            if not file_path.is_file():
                return ToolResult(success=False, error=f"Not a file: {path}")

            try:
                content, truncated = read_page(file_path, start_line, limit)
            except UnicodeDecodeError:
                return ToolResult(
                    success=False,
                    error=(
                        f"File is not UTF-8 text: {path}. "
                        "Use the document_parse workflow node for PDF, DOCX, images, or other binary documents."
                    ),
                )
            return ToolResult(success=True, content=content, truncated=truncated)
        except PermissionError as e:
            return ToolResult(success=False, error=str(e))
        except Exception as e:
            return ToolResult(success=False, error=f"Error reading file: {str(e)}")


class WriteFileTool(BaseTool):
    """Tool to write content to a file."""

    def __init__(self, workspace: Path | None = None, allowed_dir: Path | None = None, user_id: str | None = None):
        self._workspace = workspace or get_user_workspace_root(user_id, create=True)
        self._sandbox_user_id = user_id or "default_user"
        self._allowed_dir = allowed_dir

    @property
    def name(self) -> str:
        return "write_file"
    
    @property
    def description(self) -> str:
        return "Write content to a file at the given path. Creates parent directories if needed."
    
    @property
    def parameters(self) -> dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "path": {
                    "type": "string",
                    "description": "The file path to write to"
                },
                "content": {
                    "type": "string",
                    "description": "The content to write"
                }
            },
            "required": ["path", "content"]
        }
    
    async def execute(self, path: str, content: str, **kwargs: Any) -> ToolResult:
        try:
            block_host_tools(self._sandbox_user_id)
            if sandbox_service.enabled():
                return await execute_file_tool(self._sandbox_user_id, "write", path, allowed_dir=self._allowed_dir, content=content)
            file_path = _resolve_path(path, self._workspace, self._allowed_dir, write=True)
            file_path.parent.mkdir(parents=True, exist_ok=True)
            file_path.write_text(content, encoding="utf-8")
            return ToolResult(success=True, content=f"Successfully wrote {len(content)} bytes to {file_path}")
        except PermissionError as e:
            return ToolResult(success=False, error=str(e))
        except Exception as e:
            return ToolResult(success=False, error=f"Error writing file: {str(e)}")


class EditFileTool(BaseTool):
    """Tool to edit a file by replacing text."""

    def __init__(self, workspace: Path | None = None, allowed_dir: Path | None = None, user_id: str | None = None):
        self._workspace = workspace or get_user_workspace_root(user_id, create=True)
        self._sandbox_user_id = user_id or "default_user"
        self._allowed_dir = allowed_dir

    @property
    def name(self) -> str:
        return "edit_file"
    
    @property
    def description(self) -> str:
        return "Edit a file by replacing old_text with new_text. The old_text must exist exactly in the file."
    
    @property
    def parameters(self) -> dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "path": {
                    "type": "string",
                    "description": "The file path to edit"
                },
                "old_text": {
                    "type": "string",
                    "description": "The exact text to find and replace"
                },
                "new_text": {
                    "type": "string",
                    "description": "The text to replace with"
                }
            },
            "required": ["path", "old_text", "new_text"]
        }
    
    async def execute(self, path: str, old_text: str, new_text: str, **kwargs: Any) -> ToolResult:
        try:
            block_host_tools(self._sandbox_user_id)
            if sandbox_service.enabled():
                return await execute_file_tool(self._sandbox_user_id, "edit", path, allowed_dir=self._allowed_dir, old_text=old_text, new_text=new_text)
            file_path = _resolve_path(path, self._workspace, self._allowed_dir, write=True)
            if not file_path.exists():
                return ToolResult(success=False, error=f"File not found: {path}")

            content = file_path.read_text(encoding="utf-8")

            if old_text not in content:
                return ToolResult(success=False, error=self._not_found_message(old_text, content, path))

            # Count occurrences
            count = content.count(old_text)
            if count > 1:
                return ToolResult(success=False, error=f"old_text appears {count} times. Please provide more context to make it unique.")

            new_content = content.replace(old_text, new_text, 1)
            file_path.write_text(new_content, encoding="utf-8")

            return ToolResult(success=True, content=f"Successfully edited {file_path}")
        except PermissionError as e:
            return ToolResult(success=False, error=str(e))
        except Exception as e:
            return ToolResult(success=False, error=f"Error editing file: {str(e)}")

    @staticmethod
    def _not_found_message(old_text: str, content: str, path: str) -> str:
        """Build a helpful error when old_text is not found."""
        lines = content.splitlines(keepends=True)
        old_lines = old_text.splitlines(keepends=True)
        window = len(old_lines)

        best_ratio, best_start = 0.0, 0
        for i in range(max(1, len(lines) - window + 1)):
            ratio = difflib.SequenceMatcher(None, old_lines, lines[i : i + window]).ratio()
            if ratio > best_ratio:
                best_ratio, best_start = ratio, i

        if best_ratio > 0.5:
            diff = "\n".join(difflib.unified_diff(
                old_lines, lines[best_start : best_start + window],
                fromfile="old_text (provided)", tofile=f"{path} (actual, line {best_start + 1})",
                lineterm="",
            ))
            return f"Error: old_text not found in {path}.\nBest match ({best_ratio:.0%} similar) at line {best_start + 1}:\n{diff}"
        return f"Error: old_text not found in {path}. No similar text found. Verify the file content."


class ApplyPatchTool(BaseTool):
    name = "apply_patch"
    description = (
        "Apply exact context edits to one existing UTF-8 workspace file. Use *** Begin Patch, "
        "*** Update File: <path>, @@ hunks with space, - and + line prefixes, and *** End Patch."
    )
    parameters = {"type": "object", "properties": {"patch": {"type": "string"}},
                  "required": ["patch"], "additionalProperties": False}

    def __init__(self, workspace: Path | None = None, allowed_dir: Path | None = None, user_id: str | None = None):
        self._workspace = workspace or get_user_workspace_root(user_id, create=True)
        self._allowed_dir = allowed_dir or self._workspace
        self._sandbox_user_id = user_id or "default_user"

    async def execute(self, patch: str, **kwargs: Any) -> ToolResult:
        try:
            block_host_tools(self._sandbox_user_id)
            path, hunks = parse_update_patch(patch)
            if self._allowed_dir is None:
                raise PermissionError("Workspace is unavailable")
            if sandbox_service.enabled():
                return await execute_file_tool(self._sandbox_user_id, "patch", path,
                                               allowed_dir=self._allowed_dir, hunks=hunks)
            file_path = _resolve_path(path, self._workspace, self._allowed_dir, write=True)
            apply_update(file_path, hunks)
            return ToolResult(success=True, content=f"Updated {file_path.relative_to(self._allowed_dir.resolve()).as_posix()}")
        except (ValueError, OSError) as exc:
            return ToolResult(success=False, error=str(exc))


class ListDirTool(BaseTool):
    """Tool to list directory contents."""

    def __init__(self, workspace: Path | None = None, allowed_dir: Path | None = None, user_id: str | None = None):
        self._workspace = workspace or get_user_workspace_root(user_id, create=True)
        self._sandbox_user_id = user_id or "default_user"
        self._allowed_dir = allowed_dir

    @property
    def name(self) -> str:
        return "list_dir"
    
    @property
    def description(self) -> str:
        return "List directory entries in name order. Use offset and limit to page, and an optional glob to filter names."
    
    @property
    def parameters(self) -> dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "path": {
                    "type": "string",
                    "description": "The directory path to list"
                },
                "offset": {"type": "integer", "minimum": 0, "maximum": 10000, "default": 0},
                "limit": {"type": "integer", "minimum": 1, "maximum": 200, "default": 100},
                "pattern": {"type": "string", "maxLength": 256, "default": "*"},
            },
            "required": ["path"]
        }
    
    async def execute(self, path: str, offset=0, limit=100, pattern="*", **kwargs: Any) -> ToolResult:
        try:
            block_host_tools(self._sandbox_user_id)
            if sandbox_service.enabled():
                return await execute_file_tool(self._sandbox_user_id, "list", path, allowed_dir=self._allowed_dir,
                                               offset=offset, limit=limit, pattern=pattern)
            dir_path = _resolve_path(path, self._workspace, self._allowed_dir)
            if not dir_path.exists():
                return ToolResult(success=False, error=f"Directory not found: {path}")
            if not dir_path.is_dir():
                return ToolResult(success=False, error=f"Not a directory: {path}")

            content, truncated = list_page(dir_path, offset, limit, pattern)
            return ToolResult(success=True, content=content or (
                f"Directory {path} is empty" if not offset and pattern == "*" else "No entries in this page"),
                truncated=truncated)
        except PermissionError as e:
            return ToolResult(success=False, error=str(e))
        except Exception as e:
            return ToolResult(success=False, error=f"Error listing directory: {str(e)}")
