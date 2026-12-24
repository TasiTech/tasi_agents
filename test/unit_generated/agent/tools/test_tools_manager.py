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

MODULE_PATH = "src.agent.tools.tools_manager"
SOURCE_FILE = "src/agent/tools/tools_manager.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['ToolsManager']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'ToolsManager.__init__', 'is_async': False, 'signature': '(self, tools_dir: Optional[str] = None, user_id: Optional[str] = None)', 'occurrence': 1}, {'qualname': 'ToolsManager.tools_dir', 'is_async': False, 'signature': '(self) -> pathlib.Path', 'occurrence': 1}, {'qualname': 'ToolsManager._iter_tool_dirs', 'is_async': False, 'signature': '(self) -> List[pathlib.Path]', 'occurrence': 1}, {'qualname': 'ToolsManager._import_module_from_path', 'is_async': False, 'signature': '(self, path: pathlib.Path)', 'occurrence': 1}, {'qualname': 'ToolsManager._instantiate_tool_class', 'is_async': False, 'signature': '(self, tool_cls)', 'occurrence': 1}, {'qualname': 'ToolsManager._load_tools', 'is_async': False, 'signature': '(self) -> List[BaseTool]', 'occurrence': 1}, {'qualname': 'ToolsManager.get_tools', 'is_async': False, 'signature': '(self, tool_names: Optional[List[str]] = None) -> List[BaseTool]', 'occurrence': 1}, {'qualname': 'ToolsManager.get_instance', 'is_async': False, 'signature': '(cls, user_id: Optional[str] = None, refresh: bool = False)', 'occurrence': 1}, {'qualname': 'ToolsManager.save_tool', 'is_async': False, 'signature': '(self, tool_name: str, tool_content: str)', 'occurrence': 1}, {'qualname': 'ToolsManager.delete_tool', 'is_async': False, 'signature': '(self, tool_name: str)', 'occurrence': 1}, {'qualname': 'ToolsManager.load_mcp_configs', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'ToolsManager.update_mcp_config', 'is_async': False, 'signature': '(self, mcp_config: dict)', 'occurrence': 1}, {'qualname': 'ToolsManager.load_functions_code', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'ToolsManager.save_function_code', 'is_async': False, 'signature': '(self, function_name: str, function_code: str)', 'occurrence': 1}, {'qualname': 'ToolsManager.delete_function_code', 'is_async': False, 'signature': '(self, function_name: str)', 'occurrence': 1}, {'qualname': 'ToolsManager.get_skills_names', 'is_async': False, 'signature': '(self) -> List[str]', 'occurrence': 1}, {'qualname': 'ToolsManager.get_skill_display_names', 'is_async': False, 'signature': '(self) -> List[str]', 'occurrence': 1}, {'qualname': 'ToolsManager.get_skills_details', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'ToolsManager.delete_skill', 'is_async': False, 'signature': '(self, skill_dir: str) -> bool', 'occurrence': 1}, {'qualname': 'ToolsManager.upload_skill_archive', 'is_async': False, 'signature': '(self, archive_name: str, archive_bytes: bytes)', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_toolsmanager___init() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ToolsManager.__init__', {'qualname': 'ToolsManager.__init__', 'is_async': False, 'signature': '(self, tools_dir: Optional[str] = None, user_id: Optional[str] = None)', 'occurrence': 1})


def test_behavior_positive_1__0001_toolsmanager___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ToolsManager.__init__', 'is_async': False, 'signature': '(self, tools_dir: Optional[str] = None, user_id: Optional[str] = None)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_toolsmanager___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ToolsManager.__init__', 'is_async': False, 'signature': '(self, tools_dir: Optional[str] = None, user_id: Optional[str] = None)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_toolsmanager___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ToolsManager.__init__', 'is_async': False, 'signature': '(self, tools_dir: Optional[str] = None, user_id: Optional[str] = None)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_toolsmanager___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ToolsManager.__init__', 'is_async': False, 'signature': '(self, tools_dir: Optional[str] = None, user_id: Optional[str] = None)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_toolsmanager_tools_dir() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ToolsManager.tools_dir', {'qualname': 'ToolsManager.tools_dir', 'is_async': False, 'signature': '(self) -> pathlib.Path', 'occurrence': 1})


def test_behavior_positive_1__0002_toolsmanager_tools_dir() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ToolsManager.tools_dir', 'is_async': False, 'signature': '(self) -> pathlib.Path', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_toolsmanager_tools_dir() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ToolsManager.tools_dir', 'is_async': False, 'signature': '(self) -> pathlib.Path', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_toolsmanager_tools_dir() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ToolsManager.tools_dir', 'is_async': False, 'signature': '(self) -> pathlib.Path', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_toolsmanager_tools_dir() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ToolsManager.tools_dir', 'is_async': False, 'signature': '(self) -> pathlib.Path', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_toolsmanager__iter_tool_dirs() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ToolsManager._iter_tool_dirs', {'qualname': 'ToolsManager._iter_tool_dirs', 'is_async': False, 'signature': '(self) -> List[pathlib.Path]', 'occurrence': 1})


def test_behavior_positive_1__0003_toolsmanager__iter_tool_dirs() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ToolsManager._iter_tool_dirs', 'is_async': False, 'signature': '(self) -> List[pathlib.Path]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_toolsmanager__iter_tool_dirs() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ToolsManager._iter_tool_dirs', 'is_async': False, 'signature': '(self) -> List[pathlib.Path]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_toolsmanager__iter_tool_dirs() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ToolsManager._iter_tool_dirs', 'is_async': False, 'signature': '(self) -> List[pathlib.Path]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_toolsmanager__iter_tool_dirs() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ToolsManager._iter_tool_dirs', 'is_async': False, 'signature': '(self) -> List[pathlib.Path]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_toolsmanager__import_module_from_path() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ToolsManager._import_module_from_path', {'qualname': 'ToolsManager._import_module_from_path', 'is_async': False, 'signature': '(self, path: pathlib.Path)', 'occurrence': 1})


def test_behavior_positive_1__0004_toolsmanager__import_module_from_path() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ToolsManager._import_module_from_path', 'is_async': False, 'signature': '(self, path: pathlib.Path)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_toolsmanager__import_module_from_path() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ToolsManager._import_module_from_path', 'is_async': False, 'signature': '(self, path: pathlib.Path)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_toolsmanager__import_module_from_path() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ToolsManager._import_module_from_path', 'is_async': False, 'signature': '(self, path: pathlib.Path)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_toolsmanager__import_module_from_path() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ToolsManager._import_module_from_path', 'is_async': False, 'signature': '(self, path: pathlib.Path)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_toolsmanager__instantiate_tool_class() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ToolsManager._instantiate_tool_class', {'qualname': 'ToolsManager._instantiate_tool_class', 'is_async': False, 'signature': '(self, tool_cls)', 'occurrence': 1})


def test_behavior_positive_1__0005_toolsmanager__instantiate_tool_class() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ToolsManager._instantiate_tool_class', 'is_async': False, 'signature': '(self, tool_cls)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_toolsmanager__instantiate_tool_class() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ToolsManager._instantiate_tool_class', 'is_async': False, 'signature': '(self, tool_cls)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_toolsmanager__instantiate_tool_class() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ToolsManager._instantiate_tool_class', 'is_async': False, 'signature': '(self, tool_cls)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_toolsmanager__instantiate_tool_class() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ToolsManager._instantiate_tool_class', 'is_async': False, 'signature': '(self, tool_cls)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0006_toolsmanager__load_tools() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ToolsManager._load_tools', {'qualname': 'ToolsManager._load_tools', 'is_async': False, 'signature': '(self) -> List[BaseTool]', 'occurrence': 1})


def test_behavior_positive_1__0006_toolsmanager__load_tools() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ToolsManager._load_tools', 'is_async': False, 'signature': '(self) -> List[BaseTool]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0006_toolsmanager__load_tools() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ToolsManager._load_tools', 'is_async': False, 'signature': '(self) -> List[BaseTool]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0006_toolsmanager__load_tools() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ToolsManager._load_tools', 'is_async': False, 'signature': '(self) -> List[BaseTool]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0006_toolsmanager__load_tools() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ToolsManager._load_tools', 'is_async': False, 'signature': '(self) -> List[BaseTool]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0007_toolsmanager_get_tools() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ToolsManager.get_tools', {'qualname': 'ToolsManager.get_tools', 'is_async': False, 'signature': '(self, tool_names: Optional[List[str]] = None) -> List[BaseTool]', 'occurrence': 1})


def test_behavior_positive_1__0007_toolsmanager_get_tools() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ToolsManager.get_tools', 'is_async': False, 'signature': '(self, tool_names: Optional[List[str]] = None) -> List[BaseTool]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0007_toolsmanager_get_tools() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ToolsManager.get_tools', 'is_async': False, 'signature': '(self, tool_names: Optional[List[str]] = None) -> List[BaseTool]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0007_toolsmanager_get_tools() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ToolsManager.get_tools', 'is_async': False, 'signature': '(self, tool_names: Optional[List[str]] = None) -> List[BaseTool]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0007_toolsmanager_get_tools() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ToolsManager.get_tools', 'is_async': False, 'signature': '(self, tool_names: Optional[List[str]] = None) -> List[BaseTool]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0008_toolsmanager_get_instance() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ToolsManager.get_instance', {'qualname': 'ToolsManager.get_instance', 'is_async': False, 'signature': '(cls, user_id: Optional[str] = None, refresh: bool = False)', 'occurrence': 1})


def test_behavior_positive_1__0008_toolsmanager_get_instance() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ToolsManager.get_instance', 'is_async': False, 'signature': '(cls, user_id: Optional[str] = None, refresh: bool = False)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0008_toolsmanager_get_instance() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ToolsManager.get_instance', 'is_async': False, 'signature': '(cls, user_id: Optional[str] = None, refresh: bool = False)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0008_toolsmanager_get_instance() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ToolsManager.get_instance', 'is_async': False, 'signature': '(cls, user_id: Optional[str] = None, refresh: bool = False)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0008_toolsmanager_get_instance() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ToolsManager.get_instance', 'is_async': False, 'signature': '(cls, user_id: Optional[str] = None, refresh: bool = False)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0009_toolsmanager_save_tool() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ToolsManager.save_tool', {'qualname': 'ToolsManager.save_tool', 'is_async': False, 'signature': '(self, tool_name: str, tool_content: str)', 'occurrence': 1})


def test_behavior_positive_1__0009_toolsmanager_save_tool() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ToolsManager.save_tool', 'is_async': False, 'signature': '(self, tool_name: str, tool_content: str)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0009_toolsmanager_save_tool() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ToolsManager.save_tool', 'is_async': False, 'signature': '(self, tool_name: str, tool_content: str)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0009_toolsmanager_save_tool() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ToolsManager.save_tool', 'is_async': False, 'signature': '(self, tool_name: str, tool_content: str)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0009_toolsmanager_save_tool() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ToolsManager.save_tool', 'is_async': False, 'signature': '(self, tool_name: str, tool_content: str)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0010_toolsmanager_delete_tool() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ToolsManager.delete_tool', {'qualname': 'ToolsManager.delete_tool', 'is_async': False, 'signature': '(self, tool_name: str)', 'occurrence': 1})


def test_behavior_positive_1__0010_toolsmanager_delete_tool() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ToolsManager.delete_tool', 'is_async': False, 'signature': '(self, tool_name: str)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0010_toolsmanager_delete_tool() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ToolsManager.delete_tool', 'is_async': False, 'signature': '(self, tool_name: str)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0010_toolsmanager_delete_tool() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ToolsManager.delete_tool', 'is_async': False, 'signature': '(self, tool_name: str)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0010_toolsmanager_delete_tool() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ToolsManager.delete_tool', 'is_async': False, 'signature': '(self, tool_name: str)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0011_toolsmanager_load_mcp_configs() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ToolsManager.load_mcp_configs', {'qualname': 'ToolsManager.load_mcp_configs', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0011_toolsmanager_load_mcp_configs() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ToolsManager.load_mcp_configs', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0011_toolsmanager_load_mcp_configs() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ToolsManager.load_mcp_configs', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0011_toolsmanager_load_mcp_configs() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ToolsManager.load_mcp_configs', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0011_toolsmanager_load_mcp_configs() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ToolsManager.load_mcp_configs', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0012_toolsmanager_update_mcp_config() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ToolsManager.update_mcp_config', {'qualname': 'ToolsManager.update_mcp_config', 'is_async': False, 'signature': '(self, mcp_config: dict)', 'occurrence': 1})


def test_behavior_positive_1__0012_toolsmanager_update_mcp_config() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ToolsManager.update_mcp_config', 'is_async': False, 'signature': '(self, mcp_config: dict)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0012_toolsmanager_update_mcp_config() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ToolsManager.update_mcp_config', 'is_async': False, 'signature': '(self, mcp_config: dict)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0012_toolsmanager_update_mcp_config() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ToolsManager.update_mcp_config', 'is_async': False, 'signature': '(self, mcp_config: dict)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0012_toolsmanager_update_mcp_config() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ToolsManager.update_mcp_config', 'is_async': False, 'signature': '(self, mcp_config: dict)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0013_toolsmanager_load_functions_code() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ToolsManager.load_functions_code', {'qualname': 'ToolsManager.load_functions_code', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0013_toolsmanager_load_functions_code() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ToolsManager.load_functions_code', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0013_toolsmanager_load_functions_code() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ToolsManager.load_functions_code', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0013_toolsmanager_load_functions_code() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ToolsManager.load_functions_code', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0013_toolsmanager_load_functions_code() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ToolsManager.load_functions_code', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0014_toolsmanager_save_function_code() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ToolsManager.save_function_code', {'qualname': 'ToolsManager.save_function_code', 'is_async': False, 'signature': '(self, function_name: str, function_code: str)', 'occurrence': 1})


def test_behavior_positive_1__0014_toolsmanager_save_function_code() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ToolsManager.save_function_code', 'is_async': False, 'signature': '(self, function_name: str, function_code: str)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0014_toolsmanager_save_function_code() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ToolsManager.save_function_code', 'is_async': False, 'signature': '(self, function_name: str, function_code: str)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0014_toolsmanager_save_function_code() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ToolsManager.save_function_code', 'is_async': False, 'signature': '(self, function_name: str, function_code: str)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0014_toolsmanager_save_function_code() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ToolsManager.save_function_code', 'is_async': False, 'signature': '(self, function_name: str, function_code: str)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0015_toolsmanager_delete_function_code() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ToolsManager.delete_function_code', {'qualname': 'ToolsManager.delete_function_code', 'is_async': False, 'signature': '(self, function_name: str)', 'occurrence': 1})


def test_behavior_positive_1__0015_toolsmanager_delete_function_code() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ToolsManager.delete_function_code', 'is_async': False, 'signature': '(self, function_name: str)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0015_toolsmanager_delete_function_code() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ToolsManager.delete_function_code', 'is_async': False, 'signature': '(self, function_name: str)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0015_toolsmanager_delete_function_code() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ToolsManager.delete_function_code', 'is_async': False, 'signature': '(self, function_name: str)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0015_toolsmanager_delete_function_code() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ToolsManager.delete_function_code', 'is_async': False, 'signature': '(self, function_name: str)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0016_toolsmanager_get_skills_names() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ToolsManager.get_skills_names', {'qualname': 'ToolsManager.get_skills_names', 'is_async': False, 'signature': '(self) -> List[str]', 'occurrence': 1})


def test_behavior_positive_1__0016_toolsmanager_get_skills_names() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ToolsManager.get_skills_names', 'is_async': False, 'signature': '(self) -> List[str]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0016_toolsmanager_get_skills_names() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ToolsManager.get_skills_names', 'is_async': False, 'signature': '(self) -> List[str]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0016_toolsmanager_get_skills_names() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ToolsManager.get_skills_names', 'is_async': False, 'signature': '(self) -> List[str]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0016_toolsmanager_get_skills_names() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ToolsManager.get_skills_names', 'is_async': False, 'signature': '(self) -> List[str]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0017_toolsmanager_get_skill_display_names() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ToolsManager.get_skill_display_names', {'qualname': 'ToolsManager.get_skill_display_names', 'is_async': False, 'signature': '(self) -> List[str]', 'occurrence': 1})


def test_behavior_positive_1__0017_toolsmanager_get_skill_display_names() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ToolsManager.get_skill_display_names', 'is_async': False, 'signature': '(self) -> List[str]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0017_toolsmanager_get_skill_display_names() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ToolsManager.get_skill_display_names', 'is_async': False, 'signature': '(self) -> List[str]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0017_toolsmanager_get_skill_display_names() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ToolsManager.get_skill_display_names', 'is_async': False, 'signature': '(self) -> List[str]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0017_toolsmanager_get_skill_display_names() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ToolsManager.get_skill_display_names', 'is_async': False, 'signature': '(self) -> List[str]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0018_toolsmanager_get_skills_details() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ToolsManager.get_skills_details', {'qualname': 'ToolsManager.get_skills_details', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0018_toolsmanager_get_skills_details() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ToolsManager.get_skills_details', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0018_toolsmanager_get_skills_details() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ToolsManager.get_skills_details', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0018_toolsmanager_get_skills_details() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ToolsManager.get_skills_details', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0018_toolsmanager_get_skills_details() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ToolsManager.get_skills_details', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0019_toolsmanager_delete_skill() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ToolsManager.delete_skill', {'qualname': 'ToolsManager.delete_skill', 'is_async': False, 'signature': '(self, skill_dir: str) -> bool', 'occurrence': 1})


def test_behavior_positive_1__0019_toolsmanager_delete_skill() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ToolsManager.delete_skill', 'is_async': False, 'signature': '(self, skill_dir: str) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0019_toolsmanager_delete_skill() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ToolsManager.delete_skill', 'is_async': False, 'signature': '(self, skill_dir: str) -> bool', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0019_toolsmanager_delete_skill() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ToolsManager.delete_skill', 'is_async': False, 'signature': '(self, skill_dir: str) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0019_toolsmanager_delete_skill() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ToolsManager.delete_skill', 'is_async': False, 'signature': '(self, skill_dir: str) -> bool', 'occurrence': 1}, variant=2)


def test_function_snapshot__0020_toolsmanager_upload_skill_archive() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ToolsManager.upload_skill_archive', {'qualname': 'ToolsManager.upload_skill_archive', 'is_async': False, 'signature': '(self, archive_name: str, archive_bytes: bytes)', 'occurrence': 1})


def test_behavior_positive_1__0020_toolsmanager_upload_skill_archive() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ToolsManager.upload_skill_archive', 'is_async': False, 'signature': '(self, archive_name: str, archive_bytes: bytes)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0020_toolsmanager_upload_skill_archive() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ToolsManager.upload_skill_archive', 'is_async': False, 'signature': '(self, archive_name: str, archive_bytes: bytes)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0020_toolsmanager_upload_skill_archive() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ToolsManager.upload_skill_archive', 'is_async': False, 'signature': '(self, archive_name: str, archive_bytes: bytes)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0020_toolsmanager_upload_skill_archive() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ToolsManager.upload_skill_archive', 'is_async': False, 'signature': '(self, archive_name: str, archive_bytes: bytes)', 'occurrence': 1}, variant=2)
