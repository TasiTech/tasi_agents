from __future__ import annotations

from test.unit_generated._helpers import (
    assert_behavior_negative,
    assert_behavior_positive,
    assert_function_count_snapshot,
    assert_function_snapshot,
    assert_module_importable,
    assert_source_compilable,
    assert_symbol_snapshot,
)

MODULE_PATH = "src.agent.tools.shell_tool"
SOURCE_FILE = "src/agent/tools/shell_tool.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['_decode_output_bytes', '_is_virtual_env_python', '_is_conda_python', '_python_name_for_platform', '_python_path_in_env', '_iter_workspace_python_candidates', '_iter_env_python_candidates', '_preferred_python_executable', '_normalize_python_command', 'BackgroundShell', 'BackgroundShellManager', 'ShellTool', 'ShellOutputTool', 'ShellKillTool']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': '_decode_output_bytes', 'is_async': False, 'signature': '(data: bytes) -> str', 'occurrence': 1}, {'qualname': '_is_virtual_env_python', 'is_async': False, 'signature': '(executable: Path) -> bool', 'occurrence': 1}, {'qualname': '_is_conda_python', 'is_async': False, 'signature': '(executable: Path) -> bool', 'occurrence': 1}, {'qualname': '_python_name_for_platform', 'is_async': False, 'signature': '(is_windows: bool) -> str', 'occurrence': 1}, {'qualname': '_python_path_in_env', 'is_async': False, 'signature': '(env_dir: Path, is_windows: bool) -> Path', 'occurrence': 1}, {'qualname': '_iter_workspace_python_candidates', 'is_async': False, 'signature': '(working_directory: Path, is_windows: bool) -> list[Path]', 'occurrence': 1}, {'qualname': '_iter_env_python_candidates', 'is_async': False, 'signature': '(is_windows: bool) -> list[Path]', 'occurrence': 1}, {'qualname': '_preferred_python_executable', 'is_async': False, 'signature': '(working_directory: Path, is_windows: bool) -> Path | None', 'occurrence': 1}, {'qualname': '_normalize_python_command', 'is_async': False, 'signature': '(command: str, working_directory: Path, is_windows: bool) -> str', 'occurrence': 1}, {'qualname': 'BackgroundShell.__init__', 'is_async': False, 'signature': "(self, shell_id: str, command: str, process: 'asyncio.subprocess.Process', start_time: float)", 'occurrence': 1}, {'qualname': 'BackgroundShell.add_output', 'is_async': False, 'signature': '(self, line: str)', 'occurrence': 1}, {'qualname': 'BackgroundShell.get_new_output', 'is_async': False, 'signature': '(self, filter_pattern: str | None = None) -> list[str]', 'occurrence': 1}, {'qualname': 'BackgroundShell.update_status', 'is_async': False, 'signature': '(self, is_alive: bool, exit_code: int | None = None)', 'occurrence': 1}, {'qualname': 'BackgroundShell.terminate', 'is_async': True, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'BackgroundShellManager.add', 'is_async': False, 'signature': '(cls, shell: BackgroundShell) -> None', 'occurrence': 1}, {'qualname': 'BackgroundShellManager.get', 'is_async': False, 'signature': '(cls, shell_id: str) -> BackgroundShell | None', 'occurrence': 1}, {'qualname': 'BackgroundShellManager.get_available_ids', 'is_async': False, 'signature': '(cls) -> list[str]', 'occurrence': 1}, {'qualname': 'BackgroundShellManager._remove', 'is_async': False, 'signature': '(cls, shell_id: str) -> None', 'occurrence': 1}, {'qualname': 'BackgroundShellManager.start_monitor', 'is_async': True, 'signature': '(cls, shell_id: str) -> None', 'occurrence': 1}, {'qualname': 'BackgroundShellManager._cancel_monitor', 'is_async': False, 'signature': '(cls, shell_id: str) -> None', 'occurrence': 1}, {'qualname': 'BackgroundShellManager.terminate', 'is_async': True, 'signature': '(cls, shell_id: str) -> BackgroundShell', 'occurrence': 1}, {'qualname': 'ShellTool.__init__', 'is_async': False, 'signature': '(self, user_id: str | None = None, working_directory: str | Path | None = None)', 'occurrence': 1}, {'qualname': 'ShellTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, {'qualname': 'ShellTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, {'qualname': 'ShellTool.parameters', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1}, {'qualname': 'ShellTool.execute', 'is_async': True, 'signature': '(self, command: str, timeout: int = 120, run_in_background: bool = False) -> ToolResult', 'occurrence': 1}, {'qualname': 'ShellOutputTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, {'qualname': 'ShellOutputTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, {'qualname': 'ShellOutputTool.parameters', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1}, {'qualname': 'ShellOutputTool.execute', 'is_async': True, 'signature': '(self, shell_id: str, filter_str: str | None = None) -> ToolResult', 'occurrence': 1}, {'qualname': 'ShellKillTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, {'qualname': 'ShellKillTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, {'qualname': 'ShellKillTool.parameters', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1}, {'qualname': 'ShellKillTool.execute', 'is_async': True, 'signature': '(self, shell_id: str) -> ToolResult', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_decode_output_bytes() -> None:
    assert_function_snapshot(SOURCE_FILE, '_decode_output_bytes', {'qualname': '_decode_output_bytes', 'is_async': False, 'signature': '(data: bytes) -> str', 'occurrence': 1})


def test_behavior_positive_1__0001_decode_output_bytes() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_decode_output_bytes', 'is_async': False, 'signature': '(data: bytes) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_decode_output_bytes() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_decode_output_bytes', 'is_async': False, 'signature': '(data: bytes) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_decode_output_bytes() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_decode_output_bytes', 'is_async': False, 'signature': '(data: bytes) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_decode_output_bytes() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_decode_output_bytes', 'is_async': False, 'signature': '(data: bytes) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_is_virtual_env_python() -> None:
    assert_function_snapshot(SOURCE_FILE, '_is_virtual_env_python', {'qualname': '_is_virtual_env_python', 'is_async': False, 'signature': '(executable: Path) -> bool', 'occurrence': 1})


def test_behavior_positive_1__0002_is_virtual_env_python() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_is_virtual_env_python', 'is_async': False, 'signature': '(executable: Path) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_is_virtual_env_python() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_is_virtual_env_python', 'is_async': False, 'signature': '(executable: Path) -> bool', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_is_virtual_env_python() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_is_virtual_env_python', 'is_async': False, 'signature': '(executable: Path) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_is_virtual_env_python() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_is_virtual_env_python', 'is_async': False, 'signature': '(executable: Path) -> bool', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_is_conda_python() -> None:
    assert_function_snapshot(SOURCE_FILE, '_is_conda_python', {'qualname': '_is_conda_python', 'is_async': False, 'signature': '(executable: Path) -> bool', 'occurrence': 1})


def test_behavior_positive_1__0003_is_conda_python() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_is_conda_python', 'is_async': False, 'signature': '(executable: Path) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_is_conda_python() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_is_conda_python', 'is_async': False, 'signature': '(executable: Path) -> bool', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_is_conda_python() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_is_conda_python', 'is_async': False, 'signature': '(executable: Path) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_is_conda_python() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_is_conda_python', 'is_async': False, 'signature': '(executable: Path) -> bool', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_python_name_for_platform() -> None:
    assert_function_snapshot(SOURCE_FILE, '_python_name_for_platform', {'qualname': '_python_name_for_platform', 'is_async': False, 'signature': '(is_windows: bool) -> str', 'occurrence': 1})


def test_behavior_positive_1__0004_python_name_for_platform() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_python_name_for_platform', 'is_async': False, 'signature': '(is_windows: bool) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_python_name_for_platform() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_python_name_for_platform', 'is_async': False, 'signature': '(is_windows: bool) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_python_name_for_platform() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_python_name_for_platform', 'is_async': False, 'signature': '(is_windows: bool) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_python_name_for_platform() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_python_name_for_platform', 'is_async': False, 'signature': '(is_windows: bool) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_python_path_in_env() -> None:
    assert_function_snapshot(SOURCE_FILE, '_python_path_in_env', {'qualname': '_python_path_in_env', 'is_async': False, 'signature': '(env_dir: Path, is_windows: bool) -> Path', 'occurrence': 1})


def test_behavior_positive_1__0005_python_path_in_env() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_python_path_in_env', 'is_async': False, 'signature': '(env_dir: Path, is_windows: bool) -> Path', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_python_path_in_env() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_python_path_in_env', 'is_async': False, 'signature': '(env_dir: Path, is_windows: bool) -> Path', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_python_path_in_env() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_python_path_in_env', 'is_async': False, 'signature': '(env_dir: Path, is_windows: bool) -> Path', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_python_path_in_env() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_python_path_in_env', 'is_async': False, 'signature': '(env_dir: Path, is_windows: bool) -> Path', 'occurrence': 1}, variant=2)


def test_function_snapshot__0006_iter_workspace_python_candidates() -> None:
    assert_function_snapshot(SOURCE_FILE, '_iter_workspace_python_candidates', {'qualname': '_iter_workspace_python_candidates', 'is_async': False, 'signature': '(working_directory: Path, is_windows: bool) -> list[Path]', 'occurrence': 1})


def test_behavior_positive_1__0006_iter_workspace_python_candidates() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_iter_workspace_python_candidates', 'is_async': False, 'signature': '(working_directory: Path, is_windows: bool) -> list[Path]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0006_iter_workspace_python_candidates() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_iter_workspace_python_candidates', 'is_async': False, 'signature': '(working_directory: Path, is_windows: bool) -> list[Path]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0006_iter_workspace_python_candidates() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_iter_workspace_python_candidates', 'is_async': False, 'signature': '(working_directory: Path, is_windows: bool) -> list[Path]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0006_iter_workspace_python_candidates() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_iter_workspace_python_candidates', 'is_async': False, 'signature': '(working_directory: Path, is_windows: bool) -> list[Path]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0007_iter_env_python_candidates() -> None:
    assert_function_snapshot(SOURCE_FILE, '_iter_env_python_candidates', {'qualname': '_iter_env_python_candidates', 'is_async': False, 'signature': '(is_windows: bool) -> list[Path]', 'occurrence': 1})


def test_behavior_positive_1__0007_iter_env_python_candidates() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_iter_env_python_candidates', 'is_async': False, 'signature': '(is_windows: bool) -> list[Path]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0007_iter_env_python_candidates() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_iter_env_python_candidates', 'is_async': False, 'signature': '(is_windows: bool) -> list[Path]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0007_iter_env_python_candidates() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_iter_env_python_candidates', 'is_async': False, 'signature': '(is_windows: bool) -> list[Path]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0007_iter_env_python_candidates() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_iter_env_python_candidates', 'is_async': False, 'signature': '(is_windows: bool) -> list[Path]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0008_preferred_python_executable() -> None:
    assert_function_snapshot(SOURCE_FILE, '_preferred_python_executable', {'qualname': '_preferred_python_executable', 'is_async': False, 'signature': '(working_directory: Path, is_windows: bool) -> Path | None', 'occurrence': 1})


def test_behavior_positive_1__0008_preferred_python_executable() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_preferred_python_executable', 'is_async': False, 'signature': '(working_directory: Path, is_windows: bool) -> Path | None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0008_preferred_python_executable() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_preferred_python_executable', 'is_async': False, 'signature': '(working_directory: Path, is_windows: bool) -> Path | None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0008_preferred_python_executable() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_preferred_python_executable', 'is_async': False, 'signature': '(working_directory: Path, is_windows: bool) -> Path | None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0008_preferred_python_executable() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_preferred_python_executable', 'is_async': False, 'signature': '(working_directory: Path, is_windows: bool) -> Path | None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0009_normalize_python_command() -> None:
    assert_function_snapshot(SOURCE_FILE, '_normalize_python_command', {'qualname': '_normalize_python_command', 'is_async': False, 'signature': '(command: str, working_directory: Path, is_windows: bool) -> str', 'occurrence': 1})


def test_behavior_positive_1__0009_normalize_python_command() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_normalize_python_command', 'is_async': False, 'signature': '(command: str, working_directory: Path, is_windows: bool) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0009_normalize_python_command() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_normalize_python_command', 'is_async': False, 'signature': '(command: str, working_directory: Path, is_windows: bool) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0009_normalize_python_command() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_normalize_python_command', 'is_async': False, 'signature': '(command: str, working_directory: Path, is_windows: bool) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0009_normalize_python_command() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_normalize_python_command', 'is_async': False, 'signature': '(command: str, working_directory: Path, is_windows: bool) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0010_backgroundshell___init() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BackgroundShell.__init__', {'qualname': 'BackgroundShell.__init__', 'is_async': False, 'signature': "(self, shell_id: str, command: str, process: 'asyncio.subprocess.Process', start_time: float)", 'occurrence': 1})


def test_behavior_positive_1__0010_backgroundshell___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BackgroundShell.__init__', 'is_async': False, 'signature': "(self, shell_id: str, command: str, process: 'asyncio.subprocess.Process', start_time: float)", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0010_backgroundshell___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BackgroundShell.__init__', 'is_async': False, 'signature': "(self, shell_id: str, command: str, process: 'asyncio.subprocess.Process', start_time: float)", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0010_backgroundshell___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BackgroundShell.__init__', 'is_async': False, 'signature': "(self, shell_id: str, command: str, process: 'asyncio.subprocess.Process', start_time: float)", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0010_backgroundshell___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BackgroundShell.__init__', 'is_async': False, 'signature': "(self, shell_id: str, command: str, process: 'asyncio.subprocess.Process', start_time: float)", 'occurrence': 1}, variant=2)


def test_function_snapshot__0011_backgroundshell_add_output() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BackgroundShell.add_output', {'qualname': 'BackgroundShell.add_output', 'is_async': False, 'signature': '(self, line: str)', 'occurrence': 1})


def test_behavior_positive_1__0011_backgroundshell_add_output() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BackgroundShell.add_output', 'is_async': False, 'signature': '(self, line: str)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0011_backgroundshell_add_output() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BackgroundShell.add_output', 'is_async': False, 'signature': '(self, line: str)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0011_backgroundshell_add_output() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BackgroundShell.add_output', 'is_async': False, 'signature': '(self, line: str)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0011_backgroundshell_add_output() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BackgroundShell.add_output', 'is_async': False, 'signature': '(self, line: str)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0012_backgroundshell_get_new_output() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BackgroundShell.get_new_output', {'qualname': 'BackgroundShell.get_new_output', 'is_async': False, 'signature': '(self, filter_pattern: str | None = None) -> list[str]', 'occurrence': 1})


def test_behavior_positive_1__0012_backgroundshell_get_new_output() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BackgroundShell.get_new_output', 'is_async': False, 'signature': '(self, filter_pattern: str | None = None) -> list[str]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0012_backgroundshell_get_new_output() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BackgroundShell.get_new_output', 'is_async': False, 'signature': '(self, filter_pattern: str | None = None) -> list[str]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0012_backgroundshell_get_new_output() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BackgroundShell.get_new_output', 'is_async': False, 'signature': '(self, filter_pattern: str | None = None) -> list[str]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0012_backgroundshell_get_new_output() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BackgroundShell.get_new_output', 'is_async': False, 'signature': '(self, filter_pattern: str | None = None) -> list[str]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0013_backgroundshell_update_status() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BackgroundShell.update_status', {'qualname': 'BackgroundShell.update_status', 'is_async': False, 'signature': '(self, is_alive: bool, exit_code: int | None = None)', 'occurrence': 1})


def test_behavior_positive_1__0013_backgroundshell_update_status() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BackgroundShell.update_status', 'is_async': False, 'signature': '(self, is_alive: bool, exit_code: int | None = None)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0013_backgroundshell_update_status() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BackgroundShell.update_status', 'is_async': False, 'signature': '(self, is_alive: bool, exit_code: int | None = None)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0013_backgroundshell_update_status() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BackgroundShell.update_status', 'is_async': False, 'signature': '(self, is_alive: bool, exit_code: int | None = None)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0013_backgroundshell_update_status() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BackgroundShell.update_status', 'is_async': False, 'signature': '(self, is_alive: bool, exit_code: int | None = None)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0014_backgroundshell_terminate() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BackgroundShell.terminate', {'qualname': 'BackgroundShell.terminate', 'is_async': True, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0014_backgroundshell_terminate() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BackgroundShell.terminate', 'is_async': True, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0014_backgroundshell_terminate() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BackgroundShell.terminate', 'is_async': True, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0014_backgroundshell_terminate() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BackgroundShell.terminate', 'is_async': True, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0014_backgroundshell_terminate() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BackgroundShell.terminate', 'is_async': True, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0015_backgroundshellmanager_add() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BackgroundShellManager.add', {'qualname': 'BackgroundShellManager.add', 'is_async': False, 'signature': '(cls, shell: BackgroundShell) -> None', 'occurrence': 1})


def test_behavior_positive_1__0015_backgroundshellmanager_add() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BackgroundShellManager.add', 'is_async': False, 'signature': '(cls, shell: BackgroundShell) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0015_backgroundshellmanager_add() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BackgroundShellManager.add', 'is_async': False, 'signature': '(cls, shell: BackgroundShell) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0015_backgroundshellmanager_add() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BackgroundShellManager.add', 'is_async': False, 'signature': '(cls, shell: BackgroundShell) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0015_backgroundshellmanager_add() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BackgroundShellManager.add', 'is_async': False, 'signature': '(cls, shell: BackgroundShell) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0016_backgroundshellmanager_get() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BackgroundShellManager.get', {'qualname': 'BackgroundShellManager.get', 'is_async': False, 'signature': '(cls, shell_id: str) -> BackgroundShell | None', 'occurrence': 1})


def test_behavior_positive_1__0016_backgroundshellmanager_get() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BackgroundShellManager.get', 'is_async': False, 'signature': '(cls, shell_id: str) -> BackgroundShell | None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0016_backgroundshellmanager_get() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BackgroundShellManager.get', 'is_async': False, 'signature': '(cls, shell_id: str) -> BackgroundShell | None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0016_backgroundshellmanager_get() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BackgroundShellManager.get', 'is_async': False, 'signature': '(cls, shell_id: str) -> BackgroundShell | None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0016_backgroundshellmanager_get() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BackgroundShellManager.get', 'is_async': False, 'signature': '(cls, shell_id: str) -> BackgroundShell | None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0017_backgroundshellmanager_get_available_ids() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BackgroundShellManager.get_available_ids', {'qualname': 'BackgroundShellManager.get_available_ids', 'is_async': False, 'signature': '(cls) -> list[str]', 'occurrence': 1})


def test_behavior_positive_1__0017_backgroundshellmanager_get_available_ids() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BackgroundShellManager.get_available_ids', 'is_async': False, 'signature': '(cls) -> list[str]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0017_backgroundshellmanager_get_available_ids() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BackgroundShellManager.get_available_ids', 'is_async': False, 'signature': '(cls) -> list[str]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0017_backgroundshellmanager_get_available_ids() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BackgroundShellManager.get_available_ids', 'is_async': False, 'signature': '(cls) -> list[str]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0017_backgroundshellmanager_get_available_ids() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BackgroundShellManager.get_available_ids', 'is_async': False, 'signature': '(cls) -> list[str]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0018_backgroundshellmanager__remove() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BackgroundShellManager._remove', {'qualname': 'BackgroundShellManager._remove', 'is_async': False, 'signature': '(cls, shell_id: str) -> None', 'occurrence': 1})


def test_behavior_positive_1__0018_backgroundshellmanager__remove() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BackgroundShellManager._remove', 'is_async': False, 'signature': '(cls, shell_id: str) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0018_backgroundshellmanager__remove() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BackgroundShellManager._remove', 'is_async': False, 'signature': '(cls, shell_id: str) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0018_backgroundshellmanager__remove() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BackgroundShellManager._remove', 'is_async': False, 'signature': '(cls, shell_id: str) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0018_backgroundshellmanager__remove() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BackgroundShellManager._remove', 'is_async': False, 'signature': '(cls, shell_id: str) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0019_backgroundshellmanager_start_monitor() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BackgroundShellManager.start_monitor', {'qualname': 'BackgroundShellManager.start_monitor', 'is_async': True, 'signature': '(cls, shell_id: str) -> None', 'occurrence': 1})


def test_behavior_positive_1__0019_backgroundshellmanager_start_monitor() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BackgroundShellManager.start_monitor', 'is_async': True, 'signature': '(cls, shell_id: str) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0019_backgroundshellmanager_start_monitor() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BackgroundShellManager.start_monitor', 'is_async': True, 'signature': '(cls, shell_id: str) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0019_backgroundshellmanager_start_monitor() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BackgroundShellManager.start_monitor', 'is_async': True, 'signature': '(cls, shell_id: str) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0019_backgroundshellmanager_start_monitor() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BackgroundShellManager.start_monitor', 'is_async': True, 'signature': '(cls, shell_id: str) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0020_backgroundshellmanager__cancel_monitor() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BackgroundShellManager._cancel_monitor', {'qualname': 'BackgroundShellManager._cancel_monitor', 'is_async': False, 'signature': '(cls, shell_id: str) -> None', 'occurrence': 1})


def test_behavior_positive_1__0020_backgroundshellmanager__cancel_monitor() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BackgroundShellManager._cancel_monitor', 'is_async': False, 'signature': '(cls, shell_id: str) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0020_backgroundshellmanager__cancel_monitor() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BackgroundShellManager._cancel_monitor', 'is_async': False, 'signature': '(cls, shell_id: str) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0020_backgroundshellmanager__cancel_monitor() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BackgroundShellManager._cancel_monitor', 'is_async': False, 'signature': '(cls, shell_id: str) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0020_backgroundshellmanager__cancel_monitor() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BackgroundShellManager._cancel_monitor', 'is_async': False, 'signature': '(cls, shell_id: str) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0021_backgroundshellmanager_terminate() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BackgroundShellManager.terminate', {'qualname': 'BackgroundShellManager.terminate', 'is_async': True, 'signature': '(cls, shell_id: str) -> BackgroundShell', 'occurrence': 1})


def test_behavior_positive_1__0021_backgroundshellmanager_terminate() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BackgroundShellManager.terminate', 'is_async': True, 'signature': '(cls, shell_id: str) -> BackgroundShell', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0021_backgroundshellmanager_terminate() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BackgroundShellManager.terminate', 'is_async': True, 'signature': '(cls, shell_id: str) -> BackgroundShell', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0021_backgroundshellmanager_terminate() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BackgroundShellManager.terminate', 'is_async': True, 'signature': '(cls, shell_id: str) -> BackgroundShell', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0021_backgroundshellmanager_terminate() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BackgroundShellManager.terminate', 'is_async': True, 'signature': '(cls, shell_id: str) -> BackgroundShell', 'occurrence': 1}, variant=2)


def test_function_snapshot__0022_shelltool___init() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ShellTool.__init__', {'qualname': 'ShellTool.__init__', 'is_async': False, 'signature': '(self, user_id: str | None = None, working_directory: str | Path | None = None)', 'occurrence': 1})


def test_behavior_positive_1__0022_shelltool___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShellTool.__init__', 'is_async': False, 'signature': '(self, user_id: str | None = None, working_directory: str | Path | None = None)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0022_shelltool___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShellTool.__init__', 'is_async': False, 'signature': '(self, user_id: str | None = None, working_directory: str | Path | None = None)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0022_shelltool___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShellTool.__init__', 'is_async': False, 'signature': '(self, user_id: str | None = None, working_directory: str | Path | None = None)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0022_shelltool___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShellTool.__init__', 'is_async': False, 'signature': '(self, user_id: str | None = None, working_directory: str | Path | None = None)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0023_shelltool_name() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ShellTool.name', {'qualname': 'ShellTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1})


def test_behavior_positive_1__0023_shelltool_name() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShellTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0023_shelltool_name() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShellTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0023_shelltool_name() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShellTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0023_shelltool_name() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShellTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0024_shelltool_description() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ShellTool.description', {'qualname': 'ShellTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1})


def test_behavior_positive_1__0024_shelltool_description() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShellTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0024_shelltool_description() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShellTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0024_shelltool_description() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShellTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0024_shelltool_description() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShellTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0025_shelltool_parameters() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ShellTool.parameters', {'qualname': 'ShellTool.parameters', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0025_shelltool_parameters() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShellTool.parameters', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0025_shelltool_parameters() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShellTool.parameters', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0025_shelltool_parameters() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShellTool.parameters', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0025_shelltool_parameters() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShellTool.parameters', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0026_shelltool_execute() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ShellTool.execute', {'qualname': 'ShellTool.execute', 'is_async': True, 'signature': '(self, command: str, timeout: int = 120, run_in_background: bool = False) -> ToolResult', 'occurrence': 1})


def test_behavior_positive_1__0026_shelltool_execute() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShellTool.execute', 'is_async': True, 'signature': '(self, command: str, timeout: int = 120, run_in_background: bool = False) -> ToolResult', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0026_shelltool_execute() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShellTool.execute', 'is_async': True, 'signature': '(self, command: str, timeout: int = 120, run_in_background: bool = False) -> ToolResult', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0026_shelltool_execute() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShellTool.execute', 'is_async': True, 'signature': '(self, command: str, timeout: int = 120, run_in_background: bool = False) -> ToolResult', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0026_shelltool_execute() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShellTool.execute', 'is_async': True, 'signature': '(self, command: str, timeout: int = 120, run_in_background: bool = False) -> ToolResult', 'occurrence': 1}, variant=2)


def test_function_snapshot__0027_shelloutputtool_name() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ShellOutputTool.name', {'qualname': 'ShellOutputTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1})


def test_behavior_positive_1__0027_shelloutputtool_name() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShellOutputTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0027_shelloutputtool_name() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShellOutputTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0027_shelloutputtool_name() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShellOutputTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0027_shelloutputtool_name() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShellOutputTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0028_shelloutputtool_description() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ShellOutputTool.description', {'qualname': 'ShellOutputTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1})


def test_behavior_positive_1__0028_shelloutputtool_description() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShellOutputTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0028_shelloutputtool_description() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShellOutputTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0028_shelloutputtool_description() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShellOutputTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0028_shelloutputtool_description() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShellOutputTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0029_shelloutputtool_parameters() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ShellOutputTool.parameters', {'qualname': 'ShellOutputTool.parameters', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0029_shelloutputtool_parameters() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShellOutputTool.parameters', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0029_shelloutputtool_parameters() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShellOutputTool.parameters', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0029_shelloutputtool_parameters() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShellOutputTool.parameters', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0029_shelloutputtool_parameters() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShellOutputTool.parameters', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0030_shelloutputtool_execute() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ShellOutputTool.execute', {'qualname': 'ShellOutputTool.execute', 'is_async': True, 'signature': '(self, shell_id: str, filter_str: str | None = None) -> ToolResult', 'occurrence': 1})


def test_behavior_positive_1__0030_shelloutputtool_execute() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShellOutputTool.execute', 'is_async': True, 'signature': '(self, shell_id: str, filter_str: str | None = None) -> ToolResult', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0030_shelloutputtool_execute() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShellOutputTool.execute', 'is_async': True, 'signature': '(self, shell_id: str, filter_str: str | None = None) -> ToolResult', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0030_shelloutputtool_execute() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShellOutputTool.execute', 'is_async': True, 'signature': '(self, shell_id: str, filter_str: str | None = None) -> ToolResult', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0030_shelloutputtool_execute() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShellOutputTool.execute', 'is_async': True, 'signature': '(self, shell_id: str, filter_str: str | None = None) -> ToolResult', 'occurrence': 1}, variant=2)


def test_function_snapshot__0031_shellkilltool_name() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ShellKillTool.name', {'qualname': 'ShellKillTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1})


def test_behavior_positive_1__0031_shellkilltool_name() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShellKillTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0031_shellkilltool_name() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShellKillTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0031_shellkilltool_name() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShellKillTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0031_shellkilltool_name() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShellKillTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0032_shellkilltool_description() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ShellKillTool.description', {'qualname': 'ShellKillTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1})


def test_behavior_positive_1__0032_shellkilltool_description() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShellKillTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0032_shellkilltool_description() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShellKillTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0032_shellkilltool_description() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShellKillTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0032_shellkilltool_description() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShellKillTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0033_shellkilltool_parameters() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ShellKillTool.parameters', {'qualname': 'ShellKillTool.parameters', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0033_shellkilltool_parameters() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShellKillTool.parameters', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0033_shellkilltool_parameters() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShellKillTool.parameters', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0033_shellkilltool_parameters() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShellKillTool.parameters', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0033_shellkilltool_parameters() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShellKillTool.parameters', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0034_shellkilltool_execute() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ShellKillTool.execute', {'qualname': 'ShellKillTool.execute', 'is_async': True, 'signature': '(self, shell_id: str) -> ToolResult', 'occurrence': 1})


def test_behavior_positive_1__0034_shellkilltool_execute() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShellKillTool.execute', 'is_async': True, 'signature': '(self, shell_id: str) -> ToolResult', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0034_shellkilltool_execute() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShellKillTool.execute', 'is_async': True, 'signature': '(self, shell_id: str) -> ToolResult', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0034_shellkilltool_execute() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShellKillTool.execute', 'is_async': True, 'signature': '(self, shell_id: str) -> ToolResult', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0034_shellkilltool_execute() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShellKillTool.execute', 'is_async': True, 'signature': '(self, shell_id: str) -> ToolResult', 'occurrence': 1}, variant=2)
