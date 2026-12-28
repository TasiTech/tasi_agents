"""Shell command execution tool with background process management.

Supports both shell (Unix/Linux/macOS) and PowerShell (Windows).
"""

import asyncio
from collections import deque
import os
import platform
import re
import shlex
import subprocess
import sys
from threading import Lock, Thread
import time
import traceback
import uuid
from pathlib import Path
from typing import Any
import locale

from pydantic import Field, model_validator
from src.common.log import logger
from src.agent.tools.base_tool import BaseTool, ToolResult
from src.agent.tools.workspace_paths import get_user_workspace_root

SHELL_CONTROL_TOOLS = frozenset({"shell_output", "shell_kill"})
_MISSING_TURN_SHELL = (
    "No matching background shell in this turn. Stop polling this ID. "
    "Use the exact shell_id returned by a successful shell call with run_in_background=true "
    "in the current turn. If no command was started, run the required command in the foreground "
    "with an appropriate timeout when it is safe to do so."
)


def _in_sandbox_turn():
    from src.agent.vm import bridge

    return bridge.channel is not None


def shell_controls_available():
    return not _in_sandbox_turn() or bool(BackgroundShellManager.get_available_ids())


def _shell_id_schema(description):
    schema = {"type": "string", "description": description}
    if _in_sandbox_turn() and (ids := BackgroundShellManager.get_available_ids()):
        schema["enum"] = ids
    return schema


def _decode_output_bytes(data: bytes) -> str:
    """Best-effort decoding for subprocess output, preferring UTF-8 on Windows."""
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


def _is_virtual_env_python(executable: Path) -> bool:
    """Return whether an interpreter path belongs to a virtual environment."""
    parent_names = {part.lower() for part in executable.parts}
    return bool({"scripts", "bin"} & parent_names) and bool({"venv", ".venv", "env"} & parent_names)


def _is_conda_python(executable: Path) -> bool:
    """Return whether an interpreter path belongs to a Conda environment."""
    return any(part.lower() in {"conda", "miniconda", "anaconda", "micromamba", "mambaforge"} for part in executable.parts)


def _python_name_for_platform(is_windows: bool) -> str:
    return "python.exe" if is_windows else "python"


def _python_path_in_env(env_dir: Path, is_windows: bool) -> Path:
    subdir = "Scripts" if is_windows else "bin"
    return env_dir / subdir / _python_name_for_platform(is_windows)


def _iter_workspace_python_candidates(working_directory: Path, is_windows: bool) -> list[Path]:
    """Search the working directory and its parents for common virtual env locations."""
    candidates: list[Path] = []
    seen: set[Path] = set()
    env_names = [".venv", "venv", "env"]

    for base_dir in [working_directory, *working_directory.parents]:
        for env_name in env_names:
            candidate = _python_path_in_env(base_dir / env_name, is_windows)
            if candidate in seen:
                continue
            seen.add(candidate)
            candidates.append(candidate)

    return candidates


def _iter_env_python_candidates(is_windows: bool) -> list[Path]:
    """Collect interpreters from active virtualenv/conda environment variables."""
    candidates: list[Path] = []
    seen: set[Path] = set()
    for env_var in ("VIRTUAL_ENV", "CONDA_PREFIX"):
        raw = os.environ.get(env_var)
        if not raw:
            continue
        candidate = _python_path_in_env(Path(raw).expanduser(), is_windows)
        if candidate in seen:
            continue
        seen.add(candidate)
        candidates.append(candidate)
    return candidates


def _preferred_python_executable(working_directory: Path, is_windows: bool) -> Path | None:
    """Prefer workspace venv, then active venv/conda, then current env python."""
    for candidate in _iter_workspace_python_candidates(working_directory, is_windows):
        if candidate.exists():
            return candidate.resolve()

    for candidate in _iter_env_python_candidates(is_windows):
        if candidate.exists():
            return candidate.resolve()

    current = Path(sys.executable).resolve()
    if current.exists() and (_is_virtual_env_python(current) or _is_conda_python(current)):
        return current

    return None


def _normalize_python_command(command: str, working_directory: Path, is_windows: bool) -> str:
    """Rewrite bare python commands to prefer workspace/active env interpreters."""

    stripped = command.lstrip()
    if not stripped:
        return command

    match = re.match(r"^(python(?:3)?|py)(?=\s|$)", stripped, flags=re.IGNORECASE)
    if not match:
        return command

    executable = _preferred_python_executable(working_directory, is_windows)
    if executable is None:
        return command

    leading_ws_len = len(command) - len(stripped)
    leading_ws = command[:leading_ws_len]
    suffix = stripped[match.end() :]
    quoted_executable = shlex.quote(str(executable))
    if is_windows:
        quoted_executable = f'& "{executable}"'
    return f"{leading_ws}{quoted_executable}{suffix}"


class BackgroundShell:
    """Background shell data container.

    Pure data class that only stores state and output.
    IO operations are managed externally by BackgroundShellManager.
    """

    def __init__(self, shell_id: str, command: str, process: Any, start_time: float):
        self.shell_id = shell_id
        self.command = command
        self.process = process
        self.start_time = start_time
        self.output_lines: deque[str] = deque(maxlen=128)
        self.output_lock = Lock()
        self.output_truncated = False
        self.status = "running"
        self.exit_code: int | None = None

    def add_output(self, line: str):
        """Add new output line."""
        with self.output_lock:
            self.output_truncated |= len(self.output_lines) == self.output_lines.maxlen
            self.output_lines.append(line)

    def get_new_output(self, filter_pattern: str | None = None) -> list[str]:
        """Get new output since last check, optionally filtered by regex."""
        with self.output_lock:
            new_lines = list(self.output_lines)
            self.output_lines.clear()
            truncated = self.output_truncated
            self.output_truncated = False

        if filter_pattern:
            try:
                pattern = re.compile(filter_pattern)
                new_lines = [line for line in new_lines if pattern.search(line)]
            except re.error:
                # Invalid regex, return all lines
                pass

        return (["[Earlier output truncated]"] if truncated else []) + new_lines

    def update_status(self, is_alive: bool, exit_code: int | None = None):
        """Update process status."""
        if not is_alive:
            self.status = "completed" if exit_code == 0 else "failed"
            self.exit_code = exit_code
        else:
            self.status = "running"

    async def terminate(self):
        """Terminate the background process."""
        if self.process.returncode is None:
            self.process.terminate()
            try:
                if isinstance(self.process, subprocess.Popen):
                    await asyncio.to_thread(self.process.wait, timeout=5)
                else:
                    await asyncio.wait_for(self.process.wait(), timeout=5)
            except (asyncio.TimeoutError, subprocess.TimeoutExpired):
                self.process.kill()
                if isinstance(self.process, subprocess.Popen):
                    await asyncio.to_thread(self.process.wait)
        self.status = "terminated"
        self.exit_code = self.process.returncode


class BackgroundShellManager:
    """Manager for all background shell processes."""

    _shells: dict[str, BackgroundShell] = {}

    @classmethod
    def add(cls, shell: BackgroundShell) -> None:
        """Add a background shell to management."""
        cls._shells[shell.shell_id] = shell

    @classmethod
    def get(cls, shell_id: str) -> BackgroundShell | None:
        """Get a background shell by ID."""
        return cls._shells.get(shell_id)

    @classmethod
    def get_available_ids(cls) -> list[str]:
        """Get all available shell IDs."""
        return list(cls._shells.keys())

    @classmethod
    def _remove(cls, shell_id: str) -> None:
        """Remove a background shell from management (internal use only)."""
        if shell_id in cls._shells:
            del cls._shells[shell_id]

    @classmethod
    def start_monitor(cls, shell_id: str) -> None:
        """Start monitoring a background shell's output."""
        shell = cls.get(shell_id)
        if not shell:
            return

        def monitor():
            try:
                process = shell.process
                if process.stdout:
                    with process.stdout as stream:
                        while line := stream.readline(4096):
                            shell.add_output(_decode_output_bytes(line).rstrip("\r\n"))
                shell.update_status(is_alive=False, exit_code=process.wait())
            except OSError as exc:
                shell.status = "error"
                shell.add_output(f"Monitor error: {exc}")

        # Each tool invocation has its own event loop. Keep draining after it closes.
        Thread(target=monitor, daemon=True).start()

    @classmethod
    async def terminate(cls, shell_id: str) -> BackgroundShell:
        """Terminate a background shell and clean up all resources.

        Args:
            shell_id: The unique identifier of the background shell

        Returns:
            The terminated BackgroundShell object

        Raises:
            ValueError: If shell not found
        """
        shell = cls.get(shell_id)
        if not shell:
            raise ValueError(f"Shell not found: {shell_id}")

        # Terminate the process
        await shell.terminate()

        # Clean up monitoring and remove from manager
        cls._remove(shell_id)

        return shell


class ShellTool(BaseTool):
    """Execute shell commands in foreground or background.
    
    Automatically detects OS and uses appropriate shell:
    - Windows: PowerShell
    - Unix/Linux/macOS: shell
    """

    def __init__(self, user_id: str | None = None, working_directory: str | Path | None = None):
        """Initialize ShellTool with OS-specific shell detection."""
        self._sandbox_user_id = user_id or "default_user"
        self.is_windows = os.name == "nt"
        self.shell_name = "PowerShell" if self.is_windows else "shell"
        if working_directory is not None:
            self._default_working_directory = Path(working_directory).expanduser().resolve()
        else:
            self._default_working_directory = get_user_workspace_root(user_id, create=True) or Path.cwd()

    @property
    def name(self) -> str:
        return "shell"

    @property
    def description(self) -> str:
        if _in_sandbox_turn():
            return (
                "Execute a POSIX shell command in the session workspace. Prefer foreground execution "
                "with an appropriate timeout when the output is needed. For background execution, set "
                "run_in_background=true and use the exact shell_id returned by that call with shell_output "
                "or shell_kill. The ID and background process are valid only during this agent turn."
            )
        from src.agent.sandbox import sandbox_service
        if sandbox_service.enabled():
            return "Execute POSIX shell commands inside the configured sandbox. Use workspace-relative paths. Dependencies can be installed into .venv or the project directory; network must be allowed to download packages. Background commands return shell_id for shell_output/shell_kill."
        shell_examples = {
            "Windows": """Execute PowerShell commands in foreground or background.

For terminal operations like git, npm, docker, etc. DO NOT use for file operations - use specialized tools.

Parameters:
  - command (required): PowerShell command to execute
  - timeout (optional): Timeout in seconds (default: 120, max: 600) for foreground commands
  - run_in_background (optional): Set true for long-running commands (servers, etc.)

Tips:
  - Quote file paths with spaces: cd "My Documents"
  - Chain dependent commands with semicolon: git add . ; git commit -m "msg"
  - Use absolute paths instead of cd when possible
  - For background commands, monitor with shell_output and terminate with shell_kill

Examples:
  - git status
  - npm test
  - python -m http.server 8080 (with run_in_background=true)""",
            "Unix": """Execute shell commands in foreground or background.

For terminal operations like git, npm, docker, etc. DO NOT use for file operations - use specialized tools.

Parameters:
  - command (required): Shell command to execute
  - timeout (optional): Timeout in seconds (default: 120, max: 600) for foreground commands
  - run_in_background (optional): Set true for long-running commands (servers, etc.)

Tips:
  - Quote file paths with spaces: cd "My Documents"
  - Chain dependent commands with &&: git add . && git commit -m "msg"
  - Use absolute paths instead of cd when possible
  - For background commands, monitor with shell_output and terminate with shell_kill

Examples:
  - git status
  - npm test
  - python3 -m http.server 8080 (with run_in_background=true)"""
        }
        return shell_examples["Windows"] if self.is_windows else shell_examples["Unix"]

    @property
    def parameters(self) -> dict[str, Any]:
        cmd_desc = f"The {self.shell_name} command to execute. Quote file paths with spaces using double quotes."
        return {
            "type": "object",
            "properties": {
                "command": {
                    "type": "string",
                    "description": cmd_desc,
                },
                "timeout": {
                    "type": "integer",
                    "description": "Optional: Timeout in seconds (default: 120, max: 600). Only applies to foreground commands.",
                    "default": 120,
                },
                "run_in_background": {
                    "type": "boolean",
                    "description": "Optional: Set to true to run the command in the background. Use this for long-running commands like servers. You can monitor output using shell_output tool.",
                    "default": False,
                },
            },
            "required": ["command"],
        }

    @staticmethod
    def _windows_powershell_args(command: str) -> list[str]:
        utf8_prefix = (
            '[Console]::InputEncoding=[System.Text.UTF8Encoding]::new($false); '
            '[Console]::OutputEncoding=[System.Text.UTF8Encoding]::new($false); '
            '$OutputEncoding=[System.Text.UTF8Encoding]::new($false); '
        )
        return ["powershell", "-NoProfile", "-NonInteractive", "-Command", f"{utf8_prefix}{command}"]

    @staticmethod
    def _format_process_output(stdout: bytes | None, stderr: bytes | None) -> tuple[str, str, str]:
        stdout_text = _decode_output_bytes(stdout or b"")
        stderr_text = _decode_output_bytes(stderr or b"")
        output_sections = []
        if stdout_text.strip():
            output_sections.append(stdout_text.rstrip())
        if stderr_text.strip():
            output_sections.append(f"stderr:\n{stderr_text.strip()}")
        formatted_output = "\n\n".join(output_sections) or "Command completed successfully with no output."
        return stdout_text, stderr_text, formatted_output

    async def _run_foreground(self, shell_cmd: str | list[str], timeout: int) -> tuple[int, bytes, bytes]:
        use_shell = isinstance(shell_cmd, str)
        completed = await asyncio.to_thread(
            subprocess.run,
            shell_cmd,
            cwd=str(self._default_working_directory),
            capture_output=True,
            text=False,
            timeout=timeout,
            shell=use_shell,
        )
        return completed.returncode, completed.stdout or b"", completed.stderr or b""

    def _start_background_process(self, shell_cmd: str | list[str]) -> subprocess.Popen:
        use_shell = isinstance(shell_cmd, str)
        return subprocess.Popen(
            shell_cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            cwd=str(self._default_working_directory),
            shell=use_shell,
        )

    async def execute(
        self,
        command: str,
        timeout: int = 120,
        run_in_background: bool = False,
    ) -> ToolResult:
        """Execute shell command with optional background execution.

        Args:
            command: The shell command to execute
            timeout: Timeout in seconds (default: 120, max: 600)
            run_in_background: Set true to run command in background

        Returns:
            ShellExecutionResult with command output and status
        """

        try:
            from src.agent.vm.routing import block_host_tools
            block_host_tools(self._sandbox_user_id)
            # Validate timeout
            if timeout > 600:
                timeout = 600
            elif timeout < 1:
                timeout = 120

            from src.agent.sandbox import sandbox_service
            if sandbox_service.enabled():
                if run_in_background:
                    job = sandbox_service.start(self._sandbox_user_id, ["/bin/sh", "-c", command], timeout=timeout)
                    return ToolResult(success=True, content=f"Command started in sandbox. shell_id='{job.id}'")
                result = await asyncio.to_thread(sandbox_service.run, self._sandbox_user_id,
                                               ["/bin/sh", "-c", command], None, timeout)
                output = result["stdout"] + (f"\nstderr:\n{result['stderr']}" if result["stderr"] else "")
                from src.agent.sandbox.files import artifact_text
                output += artifact_text(result)
                return ToolResult.from_process(result["returncode"], result["stdout"], result["stderr"],
                    content=output or "Command completed with no output.",
                    error=result["error"] or (f"Command exited with code {result['returncode']}" if result["returncode"] else None),
                    timed_out="timed out" in (result["error"] or "").casefold())

            normalized_command = _normalize_python_command(
                command,
                working_directory=self._default_working_directory,
                is_windows=self.is_windows,
            )
            if normalized_command != command:
                logger.info("Normalized python command: %s -> %s", command, normalized_command)
                command = normalized_command

            if self.is_windows:
                shell_cmd = self._windows_powershell_args(command)
                shell_display_cmd = subprocess.list2cmdline(shell_cmd)
            else:
                shell_cmd = command
                shell_display_cmd = shell_cmd

            if run_in_background:
                # Background execution: Create isolated process
                shell_id = str(uuid.uuid4())[:8]

                # Start background process with combined stdout/stderr
                logger.info(f"Starting background shell command with shell_id={shell_id}: {command}")
                process = self._start_background_process(shell_cmd)

                # Create background shell and add to manager
                bg_shell = BackgroundShell(shell_id=shell_id, command=command, process=process, start_time=time.time())
                BackgroundShellManager.add(bg_shell)

                # Start monitoring task
                BackgroundShellManager.start_monitor(shell_id)

                # Return immediately with shell_id
                message = f"Command started in background. Use shell_output to monitor (shell_id='{shell_id}')."
                if _in_sandbox_turn():
                    message += " This shell ID expires at the end of this agent turn."
                formatted_content = f"{message}\n\nCommand: {command}\nShell ID: {shell_id}"

                return ToolResult(
                    success=True,
                    content=formatted_content,
                    error=None
                )

            else:
                # Foreground execution: Create isolated process
                logger.info(f"Executing foreground shell command: {shell_display_cmd}")
                try:
                    returncode, stdout, stderr = await self._run_foreground(shell_cmd, timeout)
                except subprocess.TimeoutExpired as e:
                    stdout_text, stderr_text, formatted_output = self._format_process_output(e.stdout or e.output, e.stderr)
                    error_msg = f"Command timed out after {timeout} seconds"
                    return ToolResult.from_process(
                        None, stdout_text, stderr_text, timed_out=True,
                        content=formatted_output if stdout_text.strip() or stderr_text.strip() else None,
                        error=error_msg
                    )

                stdout_text, stderr_text, formatted_output = self._format_process_output(stdout, stderr)

                # Create result (content auto-formatted by model_validator)
                is_success = returncode == 0
                error_msg = None
                if not is_success:
                    error_msg = f"Command failed with exit code {returncode}"
                    if stderr_text:
                        error_msg += f"\n{stderr_text.strip()}"
                logger.info(f"Command execution completed with exit code {returncode}. Success: {is_success}")
                return ToolResult.from_process(
                    returncode, stdout_text, stderr_text,
                    content=formatted_output if is_success else stdout_text,
                    error=error_msg
                )

        except Exception as e:
            traceback_str = traceback.format_exc()
            logger.error(f"Error executing shell command: {str(e)}\n{traceback_str}")
            return ToolResult(
                success=False,
                content=None,
                error=str(e)
            )


class ShellOutputTool(BaseTool):
    """Retrieve output from background shell."""

    def __init__(self, user_id: str | None = None):
        self._sandbox_user_id = user_id or "default_user"

    @property
    def name(self) -> str:
        return "shell_output"

    @property
    def description(self) -> str:
        return """Retrieves output from a running or completed background shell.
        - Takes a shell_id parameter identifying the shell
        - Always returns only new output since the last check
        - Returns stdout and stderr output along with shell status
        - Supports optional regex filtering to show only lines matching a pattern
        - Use this tool when you need to monitor or check the output of a long-running shell
        - Shell IDs can be found using the shell tool with run_in_background=true
        - Stop polling when the shell reaches a terminal status

        Process status values:
          - "running": Still executing
          - "completed": Finished successfully
          - "failed": Finished with error
          - "terminated": Was terminated
        - "error": Error occurred"""

    @property
    def parameters(self) -> dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "shell_id": _shell_id_schema(
                    "The exact shell_id returned by shell with run_in_background=true."
                ),
                "filter_str": {
                    "type": "string",
                    "description": "Optional regular expression to filter the output lines. Only lines matching this regex will be included in the result. Any lines that do not match will no longer be available to read.",
                },
            },
            "required": ["shell_id"],
        }

    async def execute(
        self,
        shell_id: str,
        filter_str: str | None = None,
    ) -> ToolResult:
        """Retrieve output from background shell.

        Args:
            shell_id: The unique identifier of the background shell
            filter_str: Optional regex pattern to filter output lines

        Returns:
            ShellOutputResult with shell output including stdout, stderr, status, and success flag
        """

        try:
            from src.agent.vm.routing import block_host_tools
            block_host_tools(self._sandbox_user_id)
            # Get background shell from manager
            sandbox_turn = _in_sandbox_turn()
            if not sandbox_turn and shell_id.startswith("sbx-"):
                from src.agent.sandbox import sandbox_service
                result = sandbox_service.read_job(self._sandbox_user_id, shell_id, filter_str)
                text = result["stdout"] + (f"\nstderr:\n{result['stderr']}" if result["stderr"] else "")
                from src.agent.sandbox.files import artifact_text
                text += artifact_text(result)
                return ToolResult(success=True, content=f"status={result['status']} exit={result['returncode']}\n{text[:24000]}",
                                  error=result["error"] or None, exit_code=result["returncode"], truncated=len(text) > 24000)
            bg_shell = BackgroundShellManager.get(shell_id)
            if not bg_shell:
                if sandbox_turn:
                    return ToolResult(success=False, error=_MISSING_TURN_SHELL)
                available_ids = BackgroundShellManager.get_available_ids()
                return ToolResult(
                    success=False,
                    content=None,
                    error=f"Shell not found: {shell_id}. Available: {available_ids or 'none'}"
                )

            # Get new output
            new_lines = bg_shell.get_new_output(filter_pattern=filter_str)
            stdout = "\n".join(new_lines) if new_lines else ""

            return ToolResult(
                success=True,
                content=f"status={bg_shell.status} exit={bg_shell.exit_code}\n{stdout[:24000]}",
                exit_code=bg_shell.exit_code,
                truncated=len(stdout) > 24000,
            )

        except Exception as e:
            return ToolResult(
                success=False,
                content=None,
                error=f"Failed to get shell output: {str(e)}"
            )


class ShellKillTool(BaseTool):
    """Terminate a running background shell shell."""

    def __init__(self, user_id: str | None = None):
        self._sandbox_user_id = user_id or "default_user"

    @property
    def name(self) -> str:
        return "shell_kill"

    @property
    def description(self) -> str:
        return """Kills a running background shell shell by its ID.

        - Takes a shell_id parameter identifying the shell to kill
        - Attempts graceful termination (SIGTERM) first, then forces (SIGKILL) if needed
        - Returns the final status and any remaining output before termination
        - Cleans up all resources associated with the shell
        - Use this tool when you need to terminate a long-running shell
        - Shell IDs are returned by the shell tool with run_in_background=true"""

    @property
    def parameters(self) -> dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "shell_id": _shell_id_schema(
                    "The exact shell_id returned by shell with run_in_background=true."
                ),
            },
            "required": ["shell_id"],
        }

    async def execute(self, shell_id: str) -> ToolResult:
        """Terminate a background shell process.

        Args:
            shell_id: The unique identifier of the background shell to terminate

        Returns:
            ShellOutputResult with termination status and remaining output
        """

        try:
            from src.agent.vm.routing import block_host_tools
            block_host_tools(self._sandbox_user_id)
            # Get remaining output before termination
            sandbox_turn = _in_sandbox_turn()
            if not sandbox_turn and shell_id.startswith("sbx-"):
                from src.agent.sandbox import sandbox_service
                result = await asyncio.to_thread(sandbox_service.cancel, self._sandbox_user_id, shell_id)
                return ToolResult(success=True, content=f"Sandbox command cancelled.\n{result['stdout']}")
            bg_shell = BackgroundShellManager.get(shell_id)
            if sandbox_turn and not bg_shell:
                return ToolResult(success=False, error=_MISSING_TURN_SHELL)
            if bg_shell:
                remaining_lines = bg_shell.get_new_output()
            else:
                remaining_lines = []

            # Terminate through manager (handles all cleanup)
            bg_shell = await BackgroundShellManager.terminate(shell_id)

            # Get remaining output
            stdout = "\n".join(remaining_lines) if remaining_lines else ""

            return ToolResult(
                success=True,
                content=stdout,
                error=None
            )

        except ValueError as e:
            # Shell not found
            available_ids = BackgroundShellManager.get_available_ids()
            return ToolResult(
                success=False,
                content=None,
                error=f"{str(e)}. Available: {available_ids or 'none'}"
            )
        except Exception as e:
            return ToolResult(
                success=False,
                content=None,
                error=f"Failed to terminate shell shell: {str(e)}"
            )
