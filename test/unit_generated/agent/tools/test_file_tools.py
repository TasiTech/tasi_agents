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

MODULE_PATH = "src.agent.tools.file_tools"
SOURCE_FILE = "src/agent/tools/file_tools.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['_resolve_path', 'ReadFileTool', 'WriteFileTool', 'EditFileTool', 'ListDirTool']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': '_resolve_path', 'is_async': False, 'signature': '(path: str, workspace: Path | None = None, allowed_dir: Path | None = None) -> Path', 'occurrence': 1}, {'qualname': 'ReadFileTool.__init__', 'is_async': False, 'signature': '(self, workspace: Path | None = None, allowed_dir: Path | None = None, user_id: str | None = None)', 'occurrence': 1}, {'qualname': 'ReadFileTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, {'qualname': 'ReadFileTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, {'qualname': 'ReadFileTool.parameters', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1}, {'qualname': 'ReadFileTool.execute', 'is_async': True, 'signature': '(self, path: str, **kwargs: Any) -> ToolResult', 'occurrence': 1}, {'qualname': 'WriteFileTool.__init__', 'is_async': False, 'signature': '(self, workspace: Path | None = None, allowed_dir: Path | None = None, user_id: str | None = None)', 'occurrence': 1}, {'qualname': 'WriteFileTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, {'qualname': 'WriteFileTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, {'qualname': 'WriteFileTool.parameters', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1}, {'qualname': 'WriteFileTool.execute', 'is_async': True, 'signature': '(self, path: str, content: str, **kwargs: Any) -> ToolResult', 'occurrence': 1}, {'qualname': 'EditFileTool.__init__', 'is_async': False, 'signature': '(self, workspace: Path | None = None, allowed_dir: Path | None = None, user_id: str | None = None)', 'occurrence': 1}, {'qualname': 'EditFileTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, {'qualname': 'EditFileTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, {'qualname': 'EditFileTool.parameters', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1}, {'qualname': 'EditFileTool.execute', 'is_async': True, 'signature': '(self, path: str, old_text: str, new_text: str, **kwargs: Any) -> ToolResult', 'occurrence': 1}, {'qualname': 'EditFileTool._not_found_message', 'is_async': False, 'signature': '(old_text: str, content: str, path: str) -> str', 'occurrence': 1}, {'qualname': 'ListDirTool.__init__', 'is_async': False, 'signature': '(self, workspace: Path | None = None, allowed_dir: Path | None = None, user_id: str | None = None)', 'occurrence': 1}, {'qualname': 'ListDirTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, {'qualname': 'ListDirTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, {'qualname': 'ListDirTool.parameters', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1}, {'qualname': 'ListDirTool.execute', 'is_async': True, 'signature': '(self, path: str, **kwargs: Any) -> ToolResult', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_resolve_path() -> None:
    assert_function_snapshot(SOURCE_FILE, '_resolve_path', {'qualname': '_resolve_path', 'is_async': False, 'signature': '(path: str, workspace: Path | None = None, allowed_dir: Path | None = None) -> Path', 'occurrence': 1})


def test_behavior_positive_1__0001_resolve_path() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_resolve_path', 'is_async': False, 'signature': '(path: str, workspace: Path | None = None, allowed_dir: Path | None = None) -> Path', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_resolve_path() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_resolve_path', 'is_async': False, 'signature': '(path: str, workspace: Path | None = None, allowed_dir: Path | None = None) -> Path', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_resolve_path() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_resolve_path', 'is_async': False, 'signature': '(path: str, workspace: Path | None = None, allowed_dir: Path | None = None) -> Path', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_resolve_path() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_resolve_path', 'is_async': False, 'signature': '(path: str, workspace: Path | None = None, allowed_dir: Path | None = None) -> Path', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_readfiletool___init() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ReadFileTool.__init__', {'qualname': 'ReadFileTool.__init__', 'is_async': False, 'signature': '(self, workspace: Path | None = None, allowed_dir: Path | None = None, user_id: str | None = None)', 'occurrence': 1})


def test_behavior_positive_1__0002_readfiletool___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ReadFileTool.__init__', 'is_async': False, 'signature': '(self, workspace: Path | None = None, allowed_dir: Path | None = None, user_id: str | None = None)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_readfiletool___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ReadFileTool.__init__', 'is_async': False, 'signature': '(self, workspace: Path | None = None, allowed_dir: Path | None = None, user_id: str | None = None)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_readfiletool___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ReadFileTool.__init__', 'is_async': False, 'signature': '(self, workspace: Path | None = None, allowed_dir: Path | None = None, user_id: str | None = None)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_readfiletool___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ReadFileTool.__init__', 'is_async': False, 'signature': '(self, workspace: Path | None = None, allowed_dir: Path | None = None, user_id: str | None = None)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_readfiletool_name() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ReadFileTool.name', {'qualname': 'ReadFileTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1})


def test_behavior_positive_1__0003_readfiletool_name() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ReadFileTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_readfiletool_name() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ReadFileTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_readfiletool_name() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ReadFileTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_readfiletool_name() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ReadFileTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_readfiletool_description() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ReadFileTool.description', {'qualname': 'ReadFileTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1})


def test_behavior_positive_1__0004_readfiletool_description() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ReadFileTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_readfiletool_description() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ReadFileTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_readfiletool_description() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ReadFileTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_readfiletool_description() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ReadFileTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_readfiletool_parameters() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ReadFileTool.parameters', {'qualname': 'ReadFileTool.parameters', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0005_readfiletool_parameters() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ReadFileTool.parameters', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_readfiletool_parameters() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ReadFileTool.parameters', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_readfiletool_parameters() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ReadFileTool.parameters', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_readfiletool_parameters() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ReadFileTool.parameters', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0006_readfiletool_execute() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ReadFileTool.execute', {'qualname': 'ReadFileTool.execute', 'is_async': True, 'signature': '(self, path: str, **kwargs: Any) -> ToolResult', 'occurrence': 1})


def test_behavior_positive_1__0006_readfiletool_execute() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ReadFileTool.execute', 'is_async': True, 'signature': '(self, path: str, **kwargs: Any) -> ToolResult', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0006_readfiletool_execute() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ReadFileTool.execute', 'is_async': True, 'signature': '(self, path: str, **kwargs: Any) -> ToolResult', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0006_readfiletool_execute() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ReadFileTool.execute', 'is_async': True, 'signature': '(self, path: str, **kwargs: Any) -> ToolResult', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0006_readfiletool_execute() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ReadFileTool.execute', 'is_async': True, 'signature': '(self, path: str, **kwargs: Any) -> ToolResult', 'occurrence': 1}, variant=2)


def test_function_snapshot__0007_writefiletool___init() -> None:
    assert_function_snapshot(SOURCE_FILE, 'WriteFileTool.__init__', {'qualname': 'WriteFileTool.__init__', 'is_async': False, 'signature': '(self, workspace: Path | None = None, allowed_dir: Path | None = None, user_id: str | None = None)', 'occurrence': 1})


def test_behavior_positive_1__0007_writefiletool___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'WriteFileTool.__init__', 'is_async': False, 'signature': '(self, workspace: Path | None = None, allowed_dir: Path | None = None, user_id: str | None = None)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0007_writefiletool___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'WriteFileTool.__init__', 'is_async': False, 'signature': '(self, workspace: Path | None = None, allowed_dir: Path | None = None, user_id: str | None = None)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0007_writefiletool___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'WriteFileTool.__init__', 'is_async': False, 'signature': '(self, workspace: Path | None = None, allowed_dir: Path | None = None, user_id: str | None = None)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0007_writefiletool___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'WriteFileTool.__init__', 'is_async': False, 'signature': '(self, workspace: Path | None = None, allowed_dir: Path | None = None, user_id: str | None = None)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0008_writefiletool_name() -> None:
    assert_function_snapshot(SOURCE_FILE, 'WriteFileTool.name', {'qualname': 'WriteFileTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1})


def test_behavior_positive_1__0008_writefiletool_name() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'WriteFileTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0008_writefiletool_name() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'WriteFileTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0008_writefiletool_name() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'WriteFileTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0008_writefiletool_name() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'WriteFileTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0009_writefiletool_description() -> None:
    assert_function_snapshot(SOURCE_FILE, 'WriteFileTool.description', {'qualname': 'WriteFileTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1})


def test_behavior_positive_1__0009_writefiletool_description() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'WriteFileTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0009_writefiletool_description() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'WriteFileTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0009_writefiletool_description() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'WriteFileTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0009_writefiletool_description() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'WriteFileTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0010_writefiletool_parameters() -> None:
    assert_function_snapshot(SOURCE_FILE, 'WriteFileTool.parameters', {'qualname': 'WriteFileTool.parameters', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0010_writefiletool_parameters() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'WriteFileTool.parameters', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0010_writefiletool_parameters() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'WriteFileTool.parameters', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0010_writefiletool_parameters() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'WriteFileTool.parameters', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0010_writefiletool_parameters() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'WriteFileTool.parameters', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0011_writefiletool_execute() -> None:
    assert_function_snapshot(SOURCE_FILE, 'WriteFileTool.execute', {'qualname': 'WriteFileTool.execute', 'is_async': True, 'signature': '(self, path: str, content: str, **kwargs: Any) -> ToolResult', 'occurrence': 1})


def test_behavior_positive_1__0011_writefiletool_execute() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'WriteFileTool.execute', 'is_async': True, 'signature': '(self, path: str, content: str, **kwargs: Any) -> ToolResult', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0011_writefiletool_execute() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'WriteFileTool.execute', 'is_async': True, 'signature': '(self, path: str, content: str, **kwargs: Any) -> ToolResult', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0011_writefiletool_execute() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'WriteFileTool.execute', 'is_async': True, 'signature': '(self, path: str, content: str, **kwargs: Any) -> ToolResult', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0011_writefiletool_execute() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'WriteFileTool.execute', 'is_async': True, 'signature': '(self, path: str, content: str, **kwargs: Any) -> ToolResult', 'occurrence': 1}, variant=2)


def test_function_snapshot__0012_editfiletool___init() -> None:
    assert_function_snapshot(SOURCE_FILE, 'EditFileTool.__init__', {'qualname': 'EditFileTool.__init__', 'is_async': False, 'signature': '(self, workspace: Path | None = None, allowed_dir: Path | None = None, user_id: str | None = None)', 'occurrence': 1})


def test_behavior_positive_1__0012_editfiletool___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'EditFileTool.__init__', 'is_async': False, 'signature': '(self, workspace: Path | None = None, allowed_dir: Path | None = None, user_id: str | None = None)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0012_editfiletool___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'EditFileTool.__init__', 'is_async': False, 'signature': '(self, workspace: Path | None = None, allowed_dir: Path | None = None, user_id: str | None = None)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0012_editfiletool___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'EditFileTool.__init__', 'is_async': False, 'signature': '(self, workspace: Path | None = None, allowed_dir: Path | None = None, user_id: str | None = None)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0012_editfiletool___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'EditFileTool.__init__', 'is_async': False, 'signature': '(self, workspace: Path | None = None, allowed_dir: Path | None = None, user_id: str | None = None)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0013_editfiletool_name() -> None:
    assert_function_snapshot(SOURCE_FILE, 'EditFileTool.name', {'qualname': 'EditFileTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1})


def test_behavior_positive_1__0013_editfiletool_name() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'EditFileTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0013_editfiletool_name() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'EditFileTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0013_editfiletool_name() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'EditFileTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0013_editfiletool_name() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'EditFileTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0014_editfiletool_description() -> None:
    assert_function_snapshot(SOURCE_FILE, 'EditFileTool.description', {'qualname': 'EditFileTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1})


def test_behavior_positive_1__0014_editfiletool_description() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'EditFileTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0014_editfiletool_description() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'EditFileTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0014_editfiletool_description() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'EditFileTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0014_editfiletool_description() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'EditFileTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0015_editfiletool_parameters() -> None:
    assert_function_snapshot(SOURCE_FILE, 'EditFileTool.parameters', {'qualname': 'EditFileTool.parameters', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0015_editfiletool_parameters() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'EditFileTool.parameters', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0015_editfiletool_parameters() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'EditFileTool.parameters', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0015_editfiletool_parameters() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'EditFileTool.parameters', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0015_editfiletool_parameters() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'EditFileTool.parameters', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0016_editfiletool_execute() -> None:
    assert_function_snapshot(SOURCE_FILE, 'EditFileTool.execute', {'qualname': 'EditFileTool.execute', 'is_async': True, 'signature': '(self, path: str, old_text: str, new_text: str, **kwargs: Any) -> ToolResult', 'occurrence': 1})


def test_behavior_positive_1__0016_editfiletool_execute() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'EditFileTool.execute', 'is_async': True, 'signature': '(self, path: str, old_text: str, new_text: str, **kwargs: Any) -> ToolResult', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0016_editfiletool_execute() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'EditFileTool.execute', 'is_async': True, 'signature': '(self, path: str, old_text: str, new_text: str, **kwargs: Any) -> ToolResult', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0016_editfiletool_execute() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'EditFileTool.execute', 'is_async': True, 'signature': '(self, path: str, old_text: str, new_text: str, **kwargs: Any) -> ToolResult', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0016_editfiletool_execute() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'EditFileTool.execute', 'is_async': True, 'signature': '(self, path: str, old_text: str, new_text: str, **kwargs: Any) -> ToolResult', 'occurrence': 1}, variant=2)


def test_function_snapshot__0017_editfiletool__not_found_message() -> None:
    assert_function_snapshot(SOURCE_FILE, 'EditFileTool._not_found_message', {'qualname': 'EditFileTool._not_found_message', 'is_async': False, 'signature': '(old_text: str, content: str, path: str) -> str', 'occurrence': 1})


def test_behavior_positive_1__0017_editfiletool__not_found_message() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'EditFileTool._not_found_message', 'is_async': False, 'signature': '(old_text: str, content: str, path: str) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0017_editfiletool__not_found_message() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'EditFileTool._not_found_message', 'is_async': False, 'signature': '(old_text: str, content: str, path: str) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0017_editfiletool__not_found_message() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'EditFileTool._not_found_message', 'is_async': False, 'signature': '(old_text: str, content: str, path: str) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0017_editfiletool__not_found_message() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'EditFileTool._not_found_message', 'is_async': False, 'signature': '(old_text: str, content: str, path: str) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0018_listdirtool___init() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ListDirTool.__init__', {'qualname': 'ListDirTool.__init__', 'is_async': False, 'signature': '(self, workspace: Path | None = None, allowed_dir: Path | None = None, user_id: str | None = None)', 'occurrence': 1})


def test_behavior_positive_1__0018_listdirtool___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ListDirTool.__init__', 'is_async': False, 'signature': '(self, workspace: Path | None = None, allowed_dir: Path | None = None, user_id: str | None = None)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0018_listdirtool___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ListDirTool.__init__', 'is_async': False, 'signature': '(self, workspace: Path | None = None, allowed_dir: Path | None = None, user_id: str | None = None)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0018_listdirtool___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ListDirTool.__init__', 'is_async': False, 'signature': '(self, workspace: Path | None = None, allowed_dir: Path | None = None, user_id: str | None = None)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0018_listdirtool___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ListDirTool.__init__', 'is_async': False, 'signature': '(self, workspace: Path | None = None, allowed_dir: Path | None = None, user_id: str | None = None)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0019_listdirtool_name() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ListDirTool.name', {'qualname': 'ListDirTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1})


def test_behavior_positive_1__0019_listdirtool_name() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ListDirTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0019_listdirtool_name() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ListDirTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0019_listdirtool_name() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ListDirTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0019_listdirtool_name() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ListDirTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0020_listdirtool_description() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ListDirTool.description', {'qualname': 'ListDirTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1})


def test_behavior_positive_1__0020_listdirtool_description() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ListDirTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0020_listdirtool_description() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ListDirTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0020_listdirtool_description() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ListDirTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0020_listdirtool_description() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ListDirTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0021_listdirtool_parameters() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ListDirTool.parameters', {'qualname': 'ListDirTool.parameters', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0021_listdirtool_parameters() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ListDirTool.parameters', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0021_listdirtool_parameters() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ListDirTool.parameters', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0021_listdirtool_parameters() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ListDirTool.parameters', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0021_listdirtool_parameters() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ListDirTool.parameters', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0022_listdirtool_execute() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ListDirTool.execute', {'qualname': 'ListDirTool.execute', 'is_async': True, 'signature': '(self, path: str, **kwargs: Any) -> ToolResult', 'occurrence': 1})


def test_behavior_positive_1__0022_listdirtool_execute() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ListDirTool.execute', 'is_async': True, 'signature': '(self, path: str, **kwargs: Any) -> ToolResult', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0022_listdirtool_execute() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ListDirTool.execute', 'is_async': True, 'signature': '(self, path: str, **kwargs: Any) -> ToolResult', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0022_listdirtool_execute() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ListDirTool.execute', 'is_async': True, 'signature': '(self, path: str, **kwargs: Any) -> ToolResult', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0022_listdirtool_execute() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ListDirTool.execute', 'is_async': True, 'signature': '(self, path: str, **kwargs: Any) -> ToolResult', 'occurrence': 1}, variant=2)
