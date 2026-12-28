import asyncio
import subprocess
import sys
import time
from pathlib import Path

import pytest

from src.agent.tools.shell_tool import BackgroundShellManager, ShellKillTool, ShellOutputTool, ShellTool

pytestmark = pytest.mark.usefixtures("development_tools")


def test_shell_tool_foreground_uses_subprocess_without_asyncio_subprocess(monkeypatch, tmp_path: Path) -> None:
    async def fail_create_subprocess_shell(*args, **kwargs):  # noqa: ANN002, ANN003
        raise AssertionError("ShellTool should not use asyncio.create_subprocess_shell")

    def fake_run(*args, **kwargs):  # noqa: ANN002, ANN003
        return subprocess.CompletedProcess(args=args[0], returncode=0, stdout=b"hello\n", stderr=b"")

    monkeypatch.setattr(asyncio, "create_subprocess_shell", fail_create_subprocess_shell)
    monkeypatch.setattr(subprocess, "run", fake_run)

    tool = ShellTool(working_directory=tmp_path)
    result = asyncio.run(tool.execute("echo hello"))

    assert result.success is True
    assert result.content == "hello"


def test_shell_tool_formats_empty_success_output() -> None:
    _, _, formatted = ShellTool._format_process_output(b"", b"")

    assert formatted == "Command completed successfully with no output."


def test_shell_tool_windows_command_uses_powershell_args() -> None:
    args = ShellTool._windows_powershell_args('Write-Host "hi"')

    assert args[:3] == ["powershell", "-NoProfile", "-NonInteractive"]
    assert args[3] == "-Command"
    assert 'Write-Host "hi"' in args[4]


def test_shell_tool_background_output_reads_popen_lines(monkeypatch, tmp_path: Path) -> None:
    command = [sys.executable, "-c", "print('ready')"]
    tool = ShellTool(working_directory=tmp_path)
    monkeypatch.setattr(tool, "_start_background_process", lambda shell_cmd: subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT))

    result = asyncio.run(tool.execute("ignored", run_in_background=True))
    assert result.success is True
    shell_id = str(result.content).split("shell_id='", 1)[1].split("'", 1)[0]
    try:
        deadline = time.monotonic() + 3
        while BackgroundShellManager.get(shell_id).status == "running" and time.monotonic() < deadline:
            time.sleep(0.02)
        output = asyncio.run(ShellOutputTool().execute(shell_id))
        assert output.success is True and output.exit_code == 0
        assert "ready" in str(output.content)
    finally:
        asyncio.run(BackgroundShellManager.terminate(shell_id))


def test_sandbox_shell_tools_only_advertise_current_turn_ids(monkeypatch, tmp_path: Path) -> None:
    from src.agent.runtime.discovery import ToolCatalog
    from src.agent.runtime.models import RuntimeSettings
    from src.agent.vm import bridge

    monkeypatch.setattr(bridge, "channel", object())
    monkeypatch.setattr(BackgroundShellManager, "_shells", {})
    shell = ShellTool(working_directory=tmp_path)
    output = ShellOutputTool()
    kill = ShellKillTool()
    catalog = ToolCatalog([shell, output, kill], {}, RuntimeSettings())

    assert [tool.name for tool in catalog.visible()] == ["shell"]
    assert {tool["name"] for tool in catalog.discover("shell", 10)} == {"shell"}
    for monitor in (output, kill):
        missing = asyncio.run(monitor.execute("a1b2c3d4"))
        assert not missing.success and "Stop polling this ID" in missing.error

    command = [sys.executable, "-c", "print('session shell ready')"]
    monkeypatch.setattr(shell, "_start_background_process",
                        lambda argv: subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT))
    result = asyncio.run(shell.execute("test fixture", run_in_background=True))
    assert result.success and "expires at the end of this agent turn" in str(result.content)
    shell_id, = BackgroundShellManager.get_available_ids()
    try:
        assert {tool.name for tool in catalog.visible()} == {"shell", "shell_output", "shell_kill"}
        assert output.parameters["properties"]["shell_id"]["enum"] == [shell_id]
        assert kill.parameters["properties"]["shell_id"]["enum"] == [shell_id]
        deadline = time.monotonic() + 3
        while BackgroundShellManager.get(shell_id).status == "running" and time.monotonic() < deadline:
            time.sleep(0.02)
        observed = asyncio.run(output.execute(shell_id))
        assert observed.success and "session shell ready" in str(observed.content)
    finally:
        assert asyncio.run(kill.execute(shell_id)).success
    assert [tool.name for tool in catalog.visible()] == ["shell"]
    assert not asyncio.run(output.execute(shell_id)).success
