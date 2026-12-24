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

MODULE_PATH = "src.agent.tools.code_tool"
SOURCE_FILE = "src/agent/tools/code_tool.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['_normalize_code', '_format_output', '_decode_output_bytes', 'CodeTool']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': '_normalize_code', 'is_async': False, 'signature': '(code: str) -> str', 'occurrence': 1}, {'qualname': '_format_output', 'is_async': False, 'signature': '(stdout_text: str, stderr_text: str) -> str', 'occurrence': 1}, {'qualname': '_decode_output_bytes', 'is_async': False, 'signature': '(data: bytes) -> str', 'occurrence': 1}, {'qualname': 'CodeTool.__init__', 'is_async': False, 'signature': '(self, user_id: str | None = None, working_directory: str | Path | None = None) -> None', 'occurrence': 1}, {'qualname': 'CodeTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, {'qualname': 'CodeTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, {'qualname': 'CodeTool.parameters', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1}, {'qualname': 'CodeTool.execute', 'is_async': True, 'signature': '(self, code: str, args: list[str] | None = None, working_directory: str | None = None, timeout: int = 120) -> ToolResult', 'occurrence': 1}, {'qualname': 'CodeTool._resolve_working_directory', 'is_async': False, 'signature': '(self, working_directory: str | None) -> Path', 'occurrence': 1}, {'qualname': 'CodeTool._create_script_file', 'is_async': False, 'signature': '(cwd: Path, code: str) -> Path', 'occurrence': 1}, {'qualname': 'CodeTool._build_environment', 'is_async': False, 'signature': '(cwd: Path) -> dict[str, str]', 'occurrence': 1}, {'qualname': 'CodeTool._decode_output', 'is_async': False, 'signature': '(stdout: bytes, stderr: bytes) -> tuple[str, str]', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_normalize_code() -> None:
    assert_function_snapshot(SOURCE_FILE, '_normalize_code', {'qualname': '_normalize_code', 'is_async': False, 'signature': '(code: str) -> str', 'occurrence': 1})


def test_behavior_positive_1__0001_normalize_code() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_normalize_code', 'is_async': False, 'signature': '(code: str) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_normalize_code() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_normalize_code', 'is_async': False, 'signature': '(code: str) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_normalize_code() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_normalize_code', 'is_async': False, 'signature': '(code: str) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_normalize_code() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_normalize_code', 'is_async': False, 'signature': '(code: str) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_format_output() -> None:
    assert_function_snapshot(SOURCE_FILE, '_format_output', {'qualname': '_format_output', 'is_async': False, 'signature': '(stdout_text: str, stderr_text: str) -> str', 'occurrence': 1})


def test_behavior_positive_1__0002_format_output() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_format_output', 'is_async': False, 'signature': '(stdout_text: str, stderr_text: str) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_format_output() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_format_output', 'is_async': False, 'signature': '(stdout_text: str, stderr_text: str) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_format_output() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_format_output', 'is_async': False, 'signature': '(stdout_text: str, stderr_text: str) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_format_output() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_format_output', 'is_async': False, 'signature': '(stdout_text: str, stderr_text: str) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_decode_output_bytes() -> None:
    assert_function_snapshot(SOURCE_FILE, '_decode_output_bytes', {'qualname': '_decode_output_bytes', 'is_async': False, 'signature': '(data: bytes) -> str', 'occurrence': 1})


def test_behavior_positive_1__0003_decode_output_bytes() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_decode_output_bytes', 'is_async': False, 'signature': '(data: bytes) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_decode_output_bytes() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_decode_output_bytes', 'is_async': False, 'signature': '(data: bytes) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_decode_output_bytes() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_decode_output_bytes', 'is_async': False, 'signature': '(data: bytes) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_decode_output_bytes() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_decode_output_bytes', 'is_async': False, 'signature': '(data: bytes) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_codetool___init() -> None:
    assert_function_snapshot(SOURCE_FILE, 'CodeTool.__init__', {'qualname': 'CodeTool.__init__', 'is_async': False, 'signature': '(self, user_id: str | None = None, working_directory: str | Path | None = None) -> None', 'occurrence': 1})


def test_behavior_positive_1__0004_codetool___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CodeTool.__init__', 'is_async': False, 'signature': '(self, user_id: str | None = None, working_directory: str | Path | None = None) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_codetool___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CodeTool.__init__', 'is_async': False, 'signature': '(self, user_id: str | None = None, working_directory: str | Path | None = None) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_codetool___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CodeTool.__init__', 'is_async': False, 'signature': '(self, user_id: str | None = None, working_directory: str | Path | None = None) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_codetool___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CodeTool.__init__', 'is_async': False, 'signature': '(self, user_id: str | None = None, working_directory: str | Path | None = None) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_codetool_name() -> None:
    assert_function_snapshot(SOURCE_FILE, 'CodeTool.name', {'qualname': 'CodeTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1})


def test_behavior_positive_1__0005_codetool_name() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CodeTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_codetool_name() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CodeTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_codetool_name() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CodeTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_codetool_name() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CodeTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0006_codetool_description() -> None:
    assert_function_snapshot(SOURCE_FILE, 'CodeTool.description', {'qualname': 'CodeTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1})


def test_behavior_positive_1__0006_codetool_description() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CodeTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0006_codetool_description() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CodeTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0006_codetool_description() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CodeTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0006_codetool_description() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CodeTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0007_codetool_parameters() -> None:
    assert_function_snapshot(SOURCE_FILE, 'CodeTool.parameters', {'qualname': 'CodeTool.parameters', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0007_codetool_parameters() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CodeTool.parameters', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0007_codetool_parameters() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CodeTool.parameters', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0007_codetool_parameters() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CodeTool.parameters', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0007_codetool_parameters() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CodeTool.parameters', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0008_codetool_execute() -> None:
    assert_function_snapshot(SOURCE_FILE, 'CodeTool.execute', {'qualname': 'CodeTool.execute', 'is_async': True, 'signature': '(self, code: str, args: list[str] | None = None, working_directory: str | None = None, timeout: int = 120) -> ToolResult', 'occurrence': 1})


def test_behavior_positive_1__0008_codetool_execute() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CodeTool.execute', 'is_async': True, 'signature': '(self, code: str, args: list[str] | None = None, working_directory: str | None = None, timeout: int = 120) -> ToolResult', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0008_codetool_execute() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CodeTool.execute', 'is_async': True, 'signature': '(self, code: str, args: list[str] | None = None, working_directory: str | None = None, timeout: int = 120) -> ToolResult', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0008_codetool_execute() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CodeTool.execute', 'is_async': True, 'signature': '(self, code: str, args: list[str] | None = None, working_directory: str | None = None, timeout: int = 120) -> ToolResult', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0008_codetool_execute() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CodeTool.execute', 'is_async': True, 'signature': '(self, code: str, args: list[str] | None = None, working_directory: str | None = None, timeout: int = 120) -> ToolResult', 'occurrence': 1}, variant=2)


def test_function_snapshot__0009_codetool__resolve_working_directory() -> None:
    assert_function_snapshot(SOURCE_FILE, 'CodeTool._resolve_working_directory', {'qualname': 'CodeTool._resolve_working_directory', 'is_async': False, 'signature': '(self, working_directory: str | None) -> Path', 'occurrence': 1})


def test_behavior_positive_1__0009_codetool__resolve_working_directory() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CodeTool._resolve_working_directory', 'is_async': False, 'signature': '(self, working_directory: str | None) -> Path', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0009_codetool__resolve_working_directory() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CodeTool._resolve_working_directory', 'is_async': False, 'signature': '(self, working_directory: str | None) -> Path', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0009_codetool__resolve_working_directory() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CodeTool._resolve_working_directory', 'is_async': False, 'signature': '(self, working_directory: str | None) -> Path', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0009_codetool__resolve_working_directory() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CodeTool._resolve_working_directory', 'is_async': False, 'signature': '(self, working_directory: str | None) -> Path', 'occurrence': 1}, variant=2)


def test_function_snapshot__0010_codetool__create_script_file() -> None:
    assert_function_snapshot(SOURCE_FILE, 'CodeTool._create_script_file', {'qualname': 'CodeTool._create_script_file', 'is_async': False, 'signature': '(cwd: Path, code: str) -> Path', 'occurrence': 1})


def test_behavior_positive_1__0010_codetool__create_script_file() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CodeTool._create_script_file', 'is_async': False, 'signature': '(cwd: Path, code: str) -> Path', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0010_codetool__create_script_file() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CodeTool._create_script_file', 'is_async': False, 'signature': '(cwd: Path, code: str) -> Path', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0010_codetool__create_script_file() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CodeTool._create_script_file', 'is_async': False, 'signature': '(cwd: Path, code: str) -> Path', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0010_codetool__create_script_file() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CodeTool._create_script_file', 'is_async': False, 'signature': '(cwd: Path, code: str) -> Path', 'occurrence': 1}, variant=2)


def test_function_snapshot__0011_codetool__build_environment() -> None:
    assert_function_snapshot(SOURCE_FILE, 'CodeTool._build_environment', {'qualname': 'CodeTool._build_environment', 'is_async': False, 'signature': '(cwd: Path) -> dict[str, str]', 'occurrence': 1})


def test_behavior_positive_1__0011_codetool__build_environment() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CodeTool._build_environment', 'is_async': False, 'signature': '(cwd: Path) -> dict[str, str]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0011_codetool__build_environment() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CodeTool._build_environment', 'is_async': False, 'signature': '(cwd: Path) -> dict[str, str]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0011_codetool__build_environment() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CodeTool._build_environment', 'is_async': False, 'signature': '(cwd: Path) -> dict[str, str]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0011_codetool__build_environment() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CodeTool._build_environment', 'is_async': False, 'signature': '(cwd: Path) -> dict[str, str]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0012_codetool__decode_output() -> None:
    assert_function_snapshot(SOURCE_FILE, 'CodeTool._decode_output', {'qualname': 'CodeTool._decode_output', 'is_async': False, 'signature': '(stdout: bytes, stderr: bytes) -> tuple[str, str]', 'occurrence': 1})


def test_behavior_positive_1__0012_codetool__decode_output() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CodeTool._decode_output', 'is_async': False, 'signature': '(stdout: bytes, stderr: bytes) -> tuple[str, str]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0012_codetool__decode_output() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CodeTool._decode_output', 'is_async': False, 'signature': '(stdout: bytes, stderr: bytes) -> tuple[str, str]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0012_codetool__decode_output() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CodeTool._decode_output', 'is_async': False, 'signature': '(stdout: bytes, stderr: bytes) -> tuple[str, str]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0012_codetool__decode_output() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CodeTool._decode_output', 'is_async': False, 'signature': '(stdout: bytes, stderr: bytes) -> tuple[str, str]', 'occurrence': 1}, variant=2)
