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

MODULE_PATH = "src.agent.tools.spawn_tool"
SOURCE_FILE = "src/agent/tools/spawn_tool.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['_now_iso', '_write_json', '_load_json', '_build_task_query', '_collect_result', 'run_spawned_task', 'SpawnTool', 'main']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': '_now_iso', 'is_async': False, 'signature': '() -> str', 'occurrence': 1}, {'qualname': '_write_json', 'is_async': False, 'signature': '(path: Path, payload: dict[str, Any]) -> None', 'occurrence': 1}, {'qualname': '_load_json', 'is_async': False, 'signature': '(path: Path) -> dict[str, Any]', 'occurrence': 1}, {'qualname': '_build_task_query', 'is_async': False, 'signature': '(task: str) -> str', 'occurrence': 1}, {'qualname': '_collect_result', 'is_async': False, 'signature': '(agent: TaskAgent, task: str, history: list[dict[str, Any]] | None = None) -> str', 'occurrence': 1}, {'qualname': 'run_spawned_task', 'is_async': False, 'signature': '(request_path: Path) -> int', 'occurrence': 1}, {'qualname': 'SpawnTool.__init__', 'is_async': False, 'signature': '(self, user_id: str | None = None) -> None', 'occurrence': 1}, {'qualname': 'SpawnTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, {'qualname': 'SpawnTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, {'qualname': 'SpawnTool.parameters', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1}, {'qualname': 'SpawnTool.execute', 'is_async': True, 'signature': "(self, action: str, task: str = '', name: str | None = None, task_id: str | None = None, timeout_seconds: int = 60, user_id: str | None = None, session_id: str | None = None, agent_name: str | None = None, agent_args: dict[str, Any] | None = None, history: list[dict[str, Any]] | None = None, **kwargs: Any) -> ToolResult", 'occurrence': 1}, {'qualname': 'SpawnTool._spawn_task', 'is_async': False, 'signature': '(self, user_id: str, session_id: str, task: str, name: str | None, agent_name: str, agent_args: dict[str, Any], history: list[dict[str, Any]]) -> dict[str, Any]', 'occurrence': 1}, {'qualname': 'SpawnTool._launch_process', 'is_async': False, 'signature': '(self, request_path: Path, log_path: Path, task_id: str) -> subprocess.Popen', 'occurrence': 1}, {'qualname': 'SpawnTool._build_command', 'is_async': False, 'signature': '(self, request_path: Path) -> list[str]', 'occurrence': 1}, {'qualname': 'SpawnTool._select_python_executable', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, {'qualname': 'SpawnTool._build_env', 'is_async': False, 'signature': '(self) -> dict[str, str]', 'occurrence': 1}, {'qualname': 'SpawnTool._wait_for_task', 'is_async': True, 'signature': '(self, user_id: str, task_id: str, timeout_seconds: int) -> dict[str, Any] | None', 'occurrence': 1}, {'qualname': 'SpawnTool._list_tasks', 'is_async': False, 'signature': '(self, user_id: str) -> dict[str, Any]', 'occurrence': 1}, {'qualname': 'SpawnTool._get_task', 'is_async': False, 'signature': '(self, user_id: str, task_id: str) -> dict[str, Any] | None', 'occurrence': 1}, {'qualname': 'SpawnTool._sync_process_state', 'is_async': False, 'signature': '(self, user_id: str, task_id: str) -> None', 'occurrence': 1}, {'qualname': 'SpawnTool._load_state', 'is_async': False, 'signature': '(self, user_id: str, task_id: str) -> dict[str, Any] | None', 'occurrence': 1}, {'qualname': 'SpawnTool._tasks_root', 'is_async': False, 'signature': '(self, user_id: str) -> Path', 'occurrence': 1}, {'qualname': 'SpawnTool._task_dir', 'is_async': False, 'signature': '(self, user_id: str, task_id: str) -> Path', 'occurrence': 1}, {'qualname': 'SpawnTool._write_json', 'is_async': False, 'signature': '(path: Path, payload: dict[str, Any]) -> None', 'occurrence': 1}, {'qualname': 'main', 'is_async': False, 'signature': '() -> int', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_now_iso() -> None:
    assert_function_snapshot(SOURCE_FILE, '_now_iso', {'qualname': '_now_iso', 'is_async': False, 'signature': '() -> str', 'occurrence': 1})


def test_behavior_positive_1__0001_now_iso() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_now_iso', 'is_async': False, 'signature': '() -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_now_iso() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_now_iso', 'is_async': False, 'signature': '() -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_now_iso() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_now_iso', 'is_async': False, 'signature': '() -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_now_iso() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_now_iso', 'is_async': False, 'signature': '() -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_write_json() -> None:
    assert_function_snapshot(SOURCE_FILE, '_write_json', {'qualname': '_write_json', 'is_async': False, 'signature': '(path: Path, payload: dict[str, Any]) -> None', 'occurrence': 1})


def test_behavior_positive_1__0002_write_json() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_write_json', 'is_async': False, 'signature': '(path: Path, payload: dict[str, Any]) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_write_json() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_write_json', 'is_async': False, 'signature': '(path: Path, payload: dict[str, Any]) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_write_json() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_write_json', 'is_async': False, 'signature': '(path: Path, payload: dict[str, Any]) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_write_json() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_write_json', 'is_async': False, 'signature': '(path: Path, payload: dict[str, Any]) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_load_json() -> None:
    assert_function_snapshot(SOURCE_FILE, '_load_json', {'qualname': '_load_json', 'is_async': False, 'signature': '(path: Path) -> dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0003_load_json() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_load_json', 'is_async': False, 'signature': '(path: Path) -> dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_load_json() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_load_json', 'is_async': False, 'signature': '(path: Path) -> dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_load_json() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_load_json', 'is_async': False, 'signature': '(path: Path) -> dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_load_json() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_load_json', 'is_async': False, 'signature': '(path: Path) -> dict[str, Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_build_task_query() -> None:
    assert_function_snapshot(SOURCE_FILE, '_build_task_query', {'qualname': '_build_task_query', 'is_async': False, 'signature': '(task: str) -> str', 'occurrence': 1})


def test_behavior_positive_1__0004_build_task_query() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_build_task_query', 'is_async': False, 'signature': '(task: str) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_build_task_query() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_build_task_query', 'is_async': False, 'signature': '(task: str) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_build_task_query() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_build_task_query', 'is_async': False, 'signature': '(task: str) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_build_task_query() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_build_task_query', 'is_async': False, 'signature': '(task: str) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_collect_result() -> None:
    assert_function_snapshot(SOURCE_FILE, '_collect_result', {'qualname': '_collect_result', 'is_async': False, 'signature': '(agent: TaskAgent, task: str, history: list[dict[str, Any]] | None = None) -> str', 'occurrence': 1})


def test_behavior_positive_1__0005_collect_result() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_collect_result', 'is_async': False, 'signature': '(agent: TaskAgent, task: str, history: list[dict[str, Any]] | None = None) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_collect_result() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_collect_result', 'is_async': False, 'signature': '(agent: TaskAgent, task: str, history: list[dict[str, Any]] | None = None) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_collect_result() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_collect_result', 'is_async': False, 'signature': '(agent: TaskAgent, task: str, history: list[dict[str, Any]] | None = None) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_collect_result() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_collect_result', 'is_async': False, 'signature': '(agent: TaskAgent, task: str, history: list[dict[str, Any]] | None = None) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0006_run_spawned_task() -> None:
    assert_function_snapshot(SOURCE_FILE, 'run_spawned_task', {'qualname': 'run_spawned_task', 'is_async': False, 'signature': '(request_path: Path) -> int', 'occurrence': 1})


def test_behavior_positive_1__0006_run_spawned_task() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'run_spawned_task', 'is_async': False, 'signature': '(request_path: Path) -> int', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0006_run_spawned_task() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'run_spawned_task', 'is_async': False, 'signature': '(request_path: Path) -> int', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0006_run_spawned_task() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'run_spawned_task', 'is_async': False, 'signature': '(request_path: Path) -> int', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0006_run_spawned_task() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'run_spawned_task', 'is_async': False, 'signature': '(request_path: Path) -> int', 'occurrence': 1}, variant=2)


def test_function_snapshot__0007_spawntool___init() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SpawnTool.__init__', {'qualname': 'SpawnTool.__init__', 'is_async': False, 'signature': '(self, user_id: str | None = None) -> None', 'occurrence': 1})


def test_behavior_positive_1__0007_spawntool___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SpawnTool.__init__', 'is_async': False, 'signature': '(self, user_id: str | None = None) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0007_spawntool___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SpawnTool.__init__', 'is_async': False, 'signature': '(self, user_id: str | None = None) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0007_spawntool___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SpawnTool.__init__', 'is_async': False, 'signature': '(self, user_id: str | None = None) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0007_spawntool___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SpawnTool.__init__', 'is_async': False, 'signature': '(self, user_id: str | None = None) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0008_spawntool_name() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SpawnTool.name', {'qualname': 'SpawnTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1})


def test_behavior_positive_1__0008_spawntool_name() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SpawnTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0008_spawntool_name() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SpawnTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0008_spawntool_name() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SpawnTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0008_spawntool_name() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SpawnTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0009_spawntool_description() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SpawnTool.description', {'qualname': 'SpawnTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1})


def test_behavior_positive_1__0009_spawntool_description() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SpawnTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0009_spawntool_description() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SpawnTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0009_spawntool_description() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SpawnTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0009_spawntool_description() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SpawnTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0010_spawntool_parameters() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SpawnTool.parameters', {'qualname': 'SpawnTool.parameters', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0010_spawntool_parameters() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SpawnTool.parameters', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0010_spawntool_parameters() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SpawnTool.parameters', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0010_spawntool_parameters() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SpawnTool.parameters', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0010_spawntool_parameters() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SpawnTool.parameters', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0011_spawntool_execute() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SpawnTool.execute', {'qualname': 'SpawnTool.execute', 'is_async': True, 'signature': "(self, action: str, task: str = '', name: str | None = None, task_id: str | None = None, timeout_seconds: int = 60, user_id: str | None = None, session_id: str | None = None, agent_name: str | None = None, agent_args: dict[str, Any] | None = None, history: list[dict[str, Any]] | None = None, **kwargs: Any) -> ToolResult", 'occurrence': 1})


def test_behavior_positive_1__0011_spawntool_execute() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SpawnTool.execute', 'is_async': True, 'signature': "(self, action: str, task: str = '', name: str | None = None, task_id: str | None = None, timeout_seconds: int = 60, user_id: str | None = None, session_id: str | None = None, agent_name: str | None = None, agent_args: dict[str, Any] | None = None, history: list[dict[str, Any]] | None = None, **kwargs: Any) -> ToolResult", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0011_spawntool_execute() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SpawnTool.execute', 'is_async': True, 'signature': "(self, action: str, task: str = '', name: str | None = None, task_id: str | None = None, timeout_seconds: int = 60, user_id: str | None = None, session_id: str | None = None, agent_name: str | None = None, agent_args: dict[str, Any] | None = None, history: list[dict[str, Any]] | None = None, **kwargs: Any) -> ToolResult", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0011_spawntool_execute() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SpawnTool.execute', 'is_async': True, 'signature': "(self, action: str, task: str = '', name: str | None = None, task_id: str | None = None, timeout_seconds: int = 60, user_id: str | None = None, session_id: str | None = None, agent_name: str | None = None, agent_args: dict[str, Any] | None = None, history: list[dict[str, Any]] | None = None, **kwargs: Any) -> ToolResult", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0011_spawntool_execute() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SpawnTool.execute', 'is_async': True, 'signature': "(self, action: str, task: str = '', name: str | None = None, task_id: str | None = None, timeout_seconds: int = 60, user_id: str | None = None, session_id: str | None = None, agent_name: str | None = None, agent_args: dict[str, Any] | None = None, history: list[dict[str, Any]] | None = None, **kwargs: Any) -> ToolResult", 'occurrence': 1}, variant=2)


def test_function_snapshot__0012_spawntool__spawn_task() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SpawnTool._spawn_task', {'qualname': 'SpawnTool._spawn_task', 'is_async': False, 'signature': '(self, user_id: str, session_id: str, task: str, name: str | None, agent_name: str, agent_args: dict[str, Any], history: list[dict[str, Any]]) -> dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0012_spawntool__spawn_task() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SpawnTool._spawn_task', 'is_async': False, 'signature': '(self, user_id: str, session_id: str, task: str, name: str | None, agent_name: str, agent_args: dict[str, Any], history: list[dict[str, Any]]) -> dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0012_spawntool__spawn_task() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SpawnTool._spawn_task', 'is_async': False, 'signature': '(self, user_id: str, session_id: str, task: str, name: str | None, agent_name: str, agent_args: dict[str, Any], history: list[dict[str, Any]]) -> dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0012_spawntool__spawn_task() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SpawnTool._spawn_task', 'is_async': False, 'signature': '(self, user_id: str, session_id: str, task: str, name: str | None, agent_name: str, agent_args: dict[str, Any], history: list[dict[str, Any]]) -> dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0012_spawntool__spawn_task() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SpawnTool._spawn_task', 'is_async': False, 'signature': '(self, user_id: str, session_id: str, task: str, name: str | None, agent_name: str, agent_args: dict[str, Any], history: list[dict[str, Any]]) -> dict[str, Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0013_spawntool__launch_process() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SpawnTool._launch_process', {'qualname': 'SpawnTool._launch_process', 'is_async': False, 'signature': '(self, request_path: Path, log_path: Path, task_id: str) -> subprocess.Popen', 'occurrence': 1})


def test_behavior_positive_1__0013_spawntool__launch_process() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SpawnTool._launch_process', 'is_async': False, 'signature': '(self, request_path: Path, log_path: Path, task_id: str) -> subprocess.Popen', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0013_spawntool__launch_process() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SpawnTool._launch_process', 'is_async': False, 'signature': '(self, request_path: Path, log_path: Path, task_id: str) -> subprocess.Popen', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0013_spawntool__launch_process() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SpawnTool._launch_process', 'is_async': False, 'signature': '(self, request_path: Path, log_path: Path, task_id: str) -> subprocess.Popen', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0013_spawntool__launch_process() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SpawnTool._launch_process', 'is_async': False, 'signature': '(self, request_path: Path, log_path: Path, task_id: str) -> subprocess.Popen', 'occurrence': 1}, variant=2)


def test_function_snapshot__0014_spawntool__build_command() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SpawnTool._build_command', {'qualname': 'SpawnTool._build_command', 'is_async': False, 'signature': '(self, request_path: Path) -> list[str]', 'occurrence': 1})


def test_behavior_positive_1__0014_spawntool__build_command() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SpawnTool._build_command', 'is_async': False, 'signature': '(self, request_path: Path) -> list[str]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0014_spawntool__build_command() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SpawnTool._build_command', 'is_async': False, 'signature': '(self, request_path: Path) -> list[str]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0014_spawntool__build_command() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SpawnTool._build_command', 'is_async': False, 'signature': '(self, request_path: Path) -> list[str]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0014_spawntool__build_command() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SpawnTool._build_command', 'is_async': False, 'signature': '(self, request_path: Path) -> list[str]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0015_spawntool__select_python_executable() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SpawnTool._select_python_executable', {'qualname': 'SpawnTool._select_python_executable', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1})


def test_behavior_positive_1__0015_spawntool__select_python_executable() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SpawnTool._select_python_executable', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0015_spawntool__select_python_executable() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SpawnTool._select_python_executable', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0015_spawntool__select_python_executable() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SpawnTool._select_python_executable', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0015_spawntool__select_python_executable() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SpawnTool._select_python_executable', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0016_spawntool__build_env() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SpawnTool._build_env', {'qualname': 'SpawnTool._build_env', 'is_async': False, 'signature': '(self) -> dict[str, str]', 'occurrence': 1})


def test_behavior_positive_1__0016_spawntool__build_env() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SpawnTool._build_env', 'is_async': False, 'signature': '(self) -> dict[str, str]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0016_spawntool__build_env() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SpawnTool._build_env', 'is_async': False, 'signature': '(self) -> dict[str, str]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0016_spawntool__build_env() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SpawnTool._build_env', 'is_async': False, 'signature': '(self) -> dict[str, str]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0016_spawntool__build_env() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SpawnTool._build_env', 'is_async': False, 'signature': '(self) -> dict[str, str]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0017_spawntool__wait_for_task() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SpawnTool._wait_for_task', {'qualname': 'SpawnTool._wait_for_task', 'is_async': True, 'signature': '(self, user_id: str, task_id: str, timeout_seconds: int) -> dict[str, Any] | None', 'occurrence': 1})


def test_behavior_positive_1__0017_spawntool__wait_for_task() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SpawnTool._wait_for_task', 'is_async': True, 'signature': '(self, user_id: str, task_id: str, timeout_seconds: int) -> dict[str, Any] | None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0017_spawntool__wait_for_task() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SpawnTool._wait_for_task', 'is_async': True, 'signature': '(self, user_id: str, task_id: str, timeout_seconds: int) -> dict[str, Any] | None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0017_spawntool__wait_for_task() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SpawnTool._wait_for_task', 'is_async': True, 'signature': '(self, user_id: str, task_id: str, timeout_seconds: int) -> dict[str, Any] | None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0017_spawntool__wait_for_task() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SpawnTool._wait_for_task', 'is_async': True, 'signature': '(self, user_id: str, task_id: str, timeout_seconds: int) -> dict[str, Any] | None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0018_spawntool__list_tasks() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SpawnTool._list_tasks', {'qualname': 'SpawnTool._list_tasks', 'is_async': False, 'signature': '(self, user_id: str) -> dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0018_spawntool__list_tasks() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SpawnTool._list_tasks', 'is_async': False, 'signature': '(self, user_id: str) -> dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0018_spawntool__list_tasks() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SpawnTool._list_tasks', 'is_async': False, 'signature': '(self, user_id: str) -> dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0018_spawntool__list_tasks() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SpawnTool._list_tasks', 'is_async': False, 'signature': '(self, user_id: str) -> dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0018_spawntool__list_tasks() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SpawnTool._list_tasks', 'is_async': False, 'signature': '(self, user_id: str) -> dict[str, Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0019_spawntool__get_task() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SpawnTool._get_task', {'qualname': 'SpawnTool._get_task', 'is_async': False, 'signature': '(self, user_id: str, task_id: str) -> dict[str, Any] | None', 'occurrence': 1})


def test_behavior_positive_1__0019_spawntool__get_task() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SpawnTool._get_task', 'is_async': False, 'signature': '(self, user_id: str, task_id: str) -> dict[str, Any] | None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0019_spawntool__get_task() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SpawnTool._get_task', 'is_async': False, 'signature': '(self, user_id: str, task_id: str) -> dict[str, Any] | None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0019_spawntool__get_task() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SpawnTool._get_task', 'is_async': False, 'signature': '(self, user_id: str, task_id: str) -> dict[str, Any] | None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0019_spawntool__get_task() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SpawnTool._get_task', 'is_async': False, 'signature': '(self, user_id: str, task_id: str) -> dict[str, Any] | None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0020_spawntool__sync_process_state() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SpawnTool._sync_process_state', {'qualname': 'SpawnTool._sync_process_state', 'is_async': False, 'signature': '(self, user_id: str, task_id: str) -> None', 'occurrence': 1})


def test_behavior_positive_1__0020_spawntool__sync_process_state() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SpawnTool._sync_process_state', 'is_async': False, 'signature': '(self, user_id: str, task_id: str) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0020_spawntool__sync_process_state() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SpawnTool._sync_process_state', 'is_async': False, 'signature': '(self, user_id: str, task_id: str) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0020_spawntool__sync_process_state() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SpawnTool._sync_process_state', 'is_async': False, 'signature': '(self, user_id: str, task_id: str) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0020_spawntool__sync_process_state() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SpawnTool._sync_process_state', 'is_async': False, 'signature': '(self, user_id: str, task_id: str) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0021_spawntool__load_state() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SpawnTool._load_state', {'qualname': 'SpawnTool._load_state', 'is_async': False, 'signature': '(self, user_id: str, task_id: str) -> dict[str, Any] | None', 'occurrence': 1})


def test_behavior_positive_1__0021_spawntool__load_state() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SpawnTool._load_state', 'is_async': False, 'signature': '(self, user_id: str, task_id: str) -> dict[str, Any] | None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0021_spawntool__load_state() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SpawnTool._load_state', 'is_async': False, 'signature': '(self, user_id: str, task_id: str) -> dict[str, Any] | None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0021_spawntool__load_state() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SpawnTool._load_state', 'is_async': False, 'signature': '(self, user_id: str, task_id: str) -> dict[str, Any] | None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0021_spawntool__load_state() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SpawnTool._load_state', 'is_async': False, 'signature': '(self, user_id: str, task_id: str) -> dict[str, Any] | None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0022_spawntool__tasks_root() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SpawnTool._tasks_root', {'qualname': 'SpawnTool._tasks_root', 'is_async': False, 'signature': '(self, user_id: str) -> Path', 'occurrence': 1})


def test_behavior_positive_1__0022_spawntool__tasks_root() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SpawnTool._tasks_root', 'is_async': False, 'signature': '(self, user_id: str) -> Path', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0022_spawntool__tasks_root() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SpawnTool._tasks_root', 'is_async': False, 'signature': '(self, user_id: str) -> Path', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0022_spawntool__tasks_root() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SpawnTool._tasks_root', 'is_async': False, 'signature': '(self, user_id: str) -> Path', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0022_spawntool__tasks_root() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SpawnTool._tasks_root', 'is_async': False, 'signature': '(self, user_id: str) -> Path', 'occurrence': 1}, variant=2)


def test_function_snapshot__0023_spawntool__task_dir() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SpawnTool._task_dir', {'qualname': 'SpawnTool._task_dir', 'is_async': False, 'signature': '(self, user_id: str, task_id: str) -> Path', 'occurrence': 1})


def test_behavior_positive_1__0023_spawntool__task_dir() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SpawnTool._task_dir', 'is_async': False, 'signature': '(self, user_id: str, task_id: str) -> Path', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0023_spawntool__task_dir() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SpawnTool._task_dir', 'is_async': False, 'signature': '(self, user_id: str, task_id: str) -> Path', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0023_spawntool__task_dir() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SpawnTool._task_dir', 'is_async': False, 'signature': '(self, user_id: str, task_id: str) -> Path', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0023_spawntool__task_dir() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SpawnTool._task_dir', 'is_async': False, 'signature': '(self, user_id: str, task_id: str) -> Path', 'occurrence': 1}, variant=2)


def test_function_snapshot__0024_spawntool__write_json() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SpawnTool._write_json', {'qualname': 'SpawnTool._write_json', 'is_async': False, 'signature': '(path: Path, payload: dict[str, Any]) -> None', 'occurrence': 1})


def test_behavior_positive_1__0024_spawntool__write_json() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SpawnTool._write_json', 'is_async': False, 'signature': '(path: Path, payload: dict[str, Any]) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0024_spawntool__write_json() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SpawnTool._write_json', 'is_async': False, 'signature': '(path: Path, payload: dict[str, Any]) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0024_spawntool__write_json() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SpawnTool._write_json', 'is_async': False, 'signature': '(path: Path, payload: dict[str, Any]) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0024_spawntool__write_json() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SpawnTool._write_json', 'is_async': False, 'signature': '(path: Path, payload: dict[str, Any]) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0025_main() -> None:
    assert_function_snapshot(SOURCE_FILE, 'main', {'qualname': 'main', 'is_async': False, 'signature': '() -> int', 'occurrence': 1})


def test_behavior_positive_1__0025_main() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'main', 'is_async': False, 'signature': '() -> int', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0025_main() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'main', 'is_async': False, 'signature': '() -> int', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0025_main() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'main', 'is_async': False, 'signature': '() -> int', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0025_main() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'main', 'is_async': False, 'signature': '() -> int', 'occurrence': 1}, variant=2)
