"""Python code execution tool."""

import asyncio
import locale
import os
import subprocess
import sys
import tempfile
import traceback
from pathlib import Path
from typing import Any

try:
    from src.agent.tools.base_tool import BaseTool, ToolResult
    from src.agent.tools.workspace_paths import get_user_workspace_root
except ModuleNotFoundError:
    from agent.tools.base_tool import BaseTool, ToolResult
    from agent.tools.workspace_paths import get_user_workspace_root


def _normalize_code(code: str) -> str:
    """Strip surrounding markdown fences when the model sends them."""
    stripped = code.strip()
    if stripped.startswith("```") and stripped.endswith("```"):
        lines = stripped.splitlines()
        if len(lines) >= 2 and lines[-1].strip() == "```":
            return "\n".join(lines[1:-1]).strip("\n")
    return code


def _format_output(stdout_text: str, stderr_text: str) -> str:
    """Format subprocess output for tool responses."""
    sections: list[str] = []
    if stdout_text.strip():
        sections.append(f"stdout:\n{stdout_text.strip()}")
    if stderr_text.strip():
        sections.append(f"stderr:\n{stderr_text.strip()}")
    if not sections:
        return "Python code executed successfully with no output."
    return "\n\n".join(sections)


def _decode_output_bytes(data: bytes) -> str:
    """Best-effort decoding for subprocess output, preferring UTF-8 first."""
    candidates = [
        "utf-8",
        "utf-8-sig",
        locale.getpreferredencoding(False) or "utf-8",
        "gbk",
        "cp936",
    ]
    tried: set[str] = set()
    for encoding in candidates:
        if not encoding or encoding in tried:
            continue
        tried.add(encoding)
        try:
            return data.decode(encoding)
        except UnicodeDecodeError:
            continue
        except Exception:
            continue
    return data.decode("utf-8", errors="replace")


class CodeTool(BaseTool):
    """Execute Python code with the current interpreter in an isolated subprocess."""

    def __init__(self, user_id: str | None = None, working_directory: str | Path | None = None) -> None:
        self._sandbox_user_id = user_id or "default_user"
        if working_directory is not None:
            self._default_working_directory = Path(working_directory).expanduser().resolve()
        else:
            self._default_working_directory = get_user_workspace_root(user_id, create=True) or Path.cwd()

    @property
    def name(self) -> str:
        return "python"

    @property
    def description(self) -> str:
        return """Execute Python code in an isolated subprocess using the current Python interpreter.

Use this tool for quick calculations, data transformation, debugging small snippets, or running short Python scripts.

Parameters:
  - code (required): The Python code to execute
  - args (optional): Command-line arguments passed as sys.argv[1:]
  - working_directory (optional): Working directory used for execution and imports
  - timeout (optional): Timeout in seconds (default: 120, max: 600)

Notes:
  - Prefer this tool over shell when the task is specifically Python code execution
  - The tool returns stdout and stderr
  - Relative imports and file access are resolved from working_directory"""

    @property
    def parameters(self) -> dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "code": {
                    "type": "string",
                    "description": "The Python code to execute. Multi-line code is supported, including markdown code fences.",
                },
                "args": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Optional command-line arguments exposed to the script as sys.argv[1:].",
                    "default": [],
                },
                "working_directory": {
                    "type": "string",
                    "description": "Optional working directory for the script. Relative paths are resolved from the current process working directory.",
                },
                "timeout": {
                    "type": "integer",
                    "description": "Optional timeout in seconds (default: 120, max: 600).",
                    "default": 120,
                },
            },
            "required": ["code"],
        }

    async def execute(
        self,
        code: str,
        args: list[str] | None = None,
        working_directory: str | None = None,
        timeout: int = 120,
    ) -> ToolResult:
        """Execute Python code and return stdout/stderr."""
        script_path: Path | None = None

        try:
            from src.agent.vm.routing import block_host_tools
            block_host_tools(self._sandbox_user_id)
            normalized_code = _normalize_code(code)
            if not normalized_code.strip():
                return ToolResult(success=False, error="Python code cannot be empty.")
            timeout = min(int(timeout), 600) if int(timeout) > 0 else 120

            from src.agent.sandbox import sandbox_service
            if sandbox_service.enabled():
                cwd = sandbox_service.resolve_path(self._sandbox_user_id, working_directory)
                root = sandbox_service.workspace(self._sandbox_user_id)
                venv_python = root / ".venv" / "bin" / "python"
                python = "python" if sandbox_service.execution_settings().mode == "docker" else str(venv_python) if venv_python.exists() else sys.executable
                result = await asyncio.to_thread(sandbox_service.run, self._sandbox_user_id,
                                               [python, "-c", normalized_code, *(args or [])], cwd, timeout)
                output = _format_output(result["stdout"], result["stderr"])
                from src.agent.sandbox.files import artifact_text
                output += artifact_text(result)
                return ToolResult.from_process(result["returncode"], result["stdout"], result["stderr"], content=output,
                    error=result["error"] or (f"Python exited with code {result['returncode']}" if result["returncode"] else None),
                    timed_out="timed out" in (result["error"] or "").casefold())

            if timeout > 600:
                timeout = 600
            elif timeout < 1:
                timeout = 120

            cwd = self._resolve_working_directory(working_directory)
            env = self._build_environment(cwd)
            script_path = self._create_script_file(cwd, normalized_code)

            try:
                completed = await asyncio.to_thread(
                    subprocess.run,
                    [sys.executable, str(script_path), *(args or [])],
                    cwd=str(cwd),
                    env=env,
                    capture_output=True,
                    text=False,
                    timeout=timeout,
                )
            except subprocess.TimeoutExpired as e:
                stdout_text, stderr_text = self._decode_output(e.output or b"", e.stderr or b"")
                timeout_error = f"Python code execution timed out after {timeout} seconds."
                formatted_output = _format_output(stdout_text, stderr_text)
                return ToolResult.from_process(None, stdout_text, stderr_text, content=formatted_output,
                                               error=timeout_error, timed_out=True)

            stdout_text, stderr_text = self._decode_output(completed.stdout, completed.stderr)
            if completed.returncode == 0:
                return ToolResult.from_process(0, stdout_text, stderr_text, content=_format_output(stdout_text, stderr_text))

            error_message = f"Python code failed with exit code {completed.returncode}."
            if stdout_text.strip() or stderr_text.strip():
                error_message = f"{error_message}\n{_format_output(stdout_text, stderr_text)}"
            return ToolResult.from_process(completed.returncode, stdout_text, stderr_text,
                                           content=_format_output(stdout_text, stderr_text), error=error_message)

        except Exception as e:
            traceback_str = traceback.format_exc()
            return ToolResult(success=False, error=f"{e}\n{traceback_str}")
        finally:
            if script_path and script_path.exists():
                try:
                    script_path.unlink()
                except OSError:
                    pass

    def _resolve_working_directory(self, working_directory: str | None) -> Path:
        """Resolve the working directory for script execution."""
        if not working_directory:
            return self._default_working_directory.resolve()

        resolved = Path(working_directory).expanduser()
        if not resolved.is_absolute():
            resolved = self._default_working_directory / resolved
        resolved = resolved.resolve()

        if not resolved.exists():
            raise FileNotFoundError(f"Working directory not found: {working_directory}")
        if not resolved.is_dir():
            raise NotADirectoryError(f"Working directory is not a directory: {working_directory}")
        return resolved

    @staticmethod
    def _create_script_file(cwd: Path, code: str) -> Path:
        """Create a temporary Python script, preferring cwd for import friendliness."""
        candidate_dirs = [cwd]
        system_temp_dir = Path(tempfile.gettempdir()).resolve()
        if system_temp_dir not in candidate_dirs:
            candidate_dirs.append(system_temp_dir)

        last_error: Exception | None = None
        for candidate_dir in candidate_dirs:
            try:
                with tempfile.NamedTemporaryFile(
                    mode="w",
                    encoding="utf-8",
                    suffix=".py",
                    prefix="tasi_python_",
                    dir=str(candidate_dir),
                    delete=False,
                ) as temp_file:
                    temp_file.write(code)
                    return Path(temp_file.name)
            except OSError as e:
                last_error = e

        if last_error is not None:
            raise last_error
        raise OSError("Failed to create a temporary Python script.")

    @staticmethod
    def _build_environment(cwd: Path) -> dict[str, str]:
        """Build subprocess environment with cwd on PYTHONPATH for imports."""
        env = os.environ.copy()
        env["PYTHONIOENCODING"] = "utf-8"

        python_path_parts = [str(cwd)]
        existing_python_path = env.get("PYTHONPATH", "")
        if existing_python_path:
            python_path_parts.append(existing_python_path)
        env["PYTHONPATH"] = os.pathsep.join(python_path_parts)
        return env

    @staticmethod
    def _decode_output(stdout: bytes, stderr: bytes) -> tuple[str, str]:
        """Decode subprocess output, preferring UTF-8 before locale-specific fallbacks."""
        return _decode_output_bytes(stdout), _decode_output_bytes(stderr)
