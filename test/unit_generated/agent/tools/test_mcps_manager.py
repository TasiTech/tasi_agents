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

MODULE_PATH = "src.agent.tools.mcps_manager"
SOURCE_FILE = "src/agent/tools/mcps_manager.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['McpManager']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'McpManager.get_instance', 'is_async': False, 'signature': '(cls, user_id: Optional[str] = None, refresh: bool = False)', 'occurrence': 1}, {'qualname': 'McpManager.__init__', 'is_async': False, 'signature': '(self, config_path: Optional[str] = None, user_id: Optional[str] = None)', 'occurrence': 1}, {'qualname': 'McpManager._load_effective_configs', 'is_async': False, 'signature': '(self) -> Dict[str, Any]', 'occurrence': 1}, {'qualname': 'McpManager._initialize', 'is_async': True, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'McpManager.start_loop', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'McpManager.load_mcp_configs', 'is_async': False, 'signature': '(self, refresh: bool = False) -> Dict[str, Any]', 'occurrence': 1}, {'qualname': 'McpManager.update_mcp_configs', 'is_async': False, 'signature': '(self, mcp_configs: Dict[str, Any])', 'occurrence': 1}, {'qualname': 'McpManager.get_tools', 'is_async': False, 'signature': '(self) -> List[McpTool]', 'occurrence': 1}, {'qualname': 'McpManager.get_client', 'is_async': False, 'signature': '(self, server_name: str) -> Optional[McpClient]', 'occurrence': 1}, {'qualname': 'McpManager.close', 'is_async': True, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'McpManager._reload_async', 'is_async': True, 'signature': '(self)', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_mcpmanager_get_instance() -> None:
    assert_function_snapshot(SOURCE_FILE, 'McpManager.get_instance', {'qualname': 'McpManager.get_instance', 'is_async': False, 'signature': '(cls, user_id: Optional[str] = None, refresh: bool = False)', 'occurrence': 1})


def test_behavior_positive_1__0001_mcpmanager_get_instance() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpManager.get_instance', 'is_async': False, 'signature': '(cls, user_id: Optional[str] = None, refresh: bool = False)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_mcpmanager_get_instance() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpManager.get_instance', 'is_async': False, 'signature': '(cls, user_id: Optional[str] = None, refresh: bool = False)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_mcpmanager_get_instance() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpManager.get_instance', 'is_async': False, 'signature': '(cls, user_id: Optional[str] = None, refresh: bool = False)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_mcpmanager_get_instance() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpManager.get_instance', 'is_async': False, 'signature': '(cls, user_id: Optional[str] = None, refresh: bool = False)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_mcpmanager___init() -> None:
    assert_function_snapshot(SOURCE_FILE, 'McpManager.__init__', {'qualname': 'McpManager.__init__', 'is_async': False, 'signature': '(self, config_path: Optional[str] = None, user_id: Optional[str] = None)', 'occurrence': 1})


def test_behavior_positive_1__0002_mcpmanager___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpManager.__init__', 'is_async': False, 'signature': '(self, config_path: Optional[str] = None, user_id: Optional[str] = None)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_mcpmanager___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpManager.__init__', 'is_async': False, 'signature': '(self, config_path: Optional[str] = None, user_id: Optional[str] = None)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_mcpmanager___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpManager.__init__', 'is_async': False, 'signature': '(self, config_path: Optional[str] = None, user_id: Optional[str] = None)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_mcpmanager___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpManager.__init__', 'is_async': False, 'signature': '(self, config_path: Optional[str] = None, user_id: Optional[str] = None)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_mcpmanager__load_effective_configs() -> None:
    assert_function_snapshot(SOURCE_FILE, 'McpManager._load_effective_configs', {'qualname': 'McpManager._load_effective_configs', 'is_async': False, 'signature': '(self) -> Dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0003_mcpmanager__load_effective_configs() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpManager._load_effective_configs', 'is_async': False, 'signature': '(self) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_mcpmanager__load_effective_configs() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpManager._load_effective_configs', 'is_async': False, 'signature': '(self) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_mcpmanager__load_effective_configs() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpManager._load_effective_configs', 'is_async': False, 'signature': '(self) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_mcpmanager__load_effective_configs() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpManager._load_effective_configs', 'is_async': False, 'signature': '(self) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_mcpmanager__initialize() -> None:
    assert_function_snapshot(SOURCE_FILE, 'McpManager._initialize', {'qualname': 'McpManager._initialize', 'is_async': True, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0004_mcpmanager__initialize() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpManager._initialize', 'is_async': True, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_mcpmanager__initialize() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpManager._initialize', 'is_async': True, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_mcpmanager__initialize() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpManager._initialize', 'is_async': True, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_mcpmanager__initialize() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpManager._initialize', 'is_async': True, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_mcpmanager_start_loop() -> None:
    assert_function_snapshot(SOURCE_FILE, 'McpManager.start_loop', {'qualname': 'McpManager.start_loop', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0005_mcpmanager_start_loop() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpManager.start_loop', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_mcpmanager_start_loop() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpManager.start_loop', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_mcpmanager_start_loop() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpManager.start_loop', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_mcpmanager_start_loop() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpManager.start_loop', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0006_mcpmanager_load_mcp_configs() -> None:
    assert_function_snapshot(SOURCE_FILE, 'McpManager.load_mcp_configs', {'qualname': 'McpManager.load_mcp_configs', 'is_async': False, 'signature': '(self, refresh: bool = False) -> Dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0006_mcpmanager_load_mcp_configs() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpManager.load_mcp_configs', 'is_async': False, 'signature': '(self, refresh: bool = False) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0006_mcpmanager_load_mcp_configs() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpManager.load_mcp_configs', 'is_async': False, 'signature': '(self, refresh: bool = False) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0006_mcpmanager_load_mcp_configs() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpManager.load_mcp_configs', 'is_async': False, 'signature': '(self, refresh: bool = False) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0006_mcpmanager_load_mcp_configs() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpManager.load_mcp_configs', 'is_async': False, 'signature': '(self, refresh: bool = False) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0007_mcpmanager_update_mcp_configs() -> None:
    assert_function_snapshot(SOURCE_FILE, 'McpManager.update_mcp_configs', {'qualname': 'McpManager.update_mcp_configs', 'is_async': False, 'signature': '(self, mcp_configs: Dict[str, Any])', 'occurrence': 1})


def test_behavior_positive_1__0007_mcpmanager_update_mcp_configs() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpManager.update_mcp_configs', 'is_async': False, 'signature': '(self, mcp_configs: Dict[str, Any])', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0007_mcpmanager_update_mcp_configs() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpManager.update_mcp_configs', 'is_async': False, 'signature': '(self, mcp_configs: Dict[str, Any])', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0007_mcpmanager_update_mcp_configs() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpManager.update_mcp_configs', 'is_async': False, 'signature': '(self, mcp_configs: Dict[str, Any])', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0007_mcpmanager_update_mcp_configs() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpManager.update_mcp_configs', 'is_async': False, 'signature': '(self, mcp_configs: Dict[str, Any])', 'occurrence': 1}, variant=2)


def test_function_snapshot__0008_mcpmanager_get_tools() -> None:
    assert_function_snapshot(SOURCE_FILE, 'McpManager.get_tools', {'qualname': 'McpManager.get_tools', 'is_async': False, 'signature': '(self) -> List[McpTool]', 'occurrence': 1})


def test_behavior_positive_1__0008_mcpmanager_get_tools() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpManager.get_tools', 'is_async': False, 'signature': '(self) -> List[McpTool]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0008_mcpmanager_get_tools() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpManager.get_tools', 'is_async': False, 'signature': '(self) -> List[McpTool]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0008_mcpmanager_get_tools() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpManager.get_tools', 'is_async': False, 'signature': '(self) -> List[McpTool]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0008_mcpmanager_get_tools() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpManager.get_tools', 'is_async': False, 'signature': '(self) -> List[McpTool]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0009_mcpmanager_get_client() -> None:
    assert_function_snapshot(SOURCE_FILE, 'McpManager.get_client', {'qualname': 'McpManager.get_client', 'is_async': False, 'signature': '(self, server_name: str) -> Optional[McpClient]', 'occurrence': 1})


def test_behavior_positive_1__0009_mcpmanager_get_client() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpManager.get_client', 'is_async': False, 'signature': '(self, server_name: str) -> Optional[McpClient]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0009_mcpmanager_get_client() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpManager.get_client', 'is_async': False, 'signature': '(self, server_name: str) -> Optional[McpClient]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0009_mcpmanager_get_client() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpManager.get_client', 'is_async': False, 'signature': '(self, server_name: str) -> Optional[McpClient]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0009_mcpmanager_get_client() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpManager.get_client', 'is_async': False, 'signature': '(self, server_name: str) -> Optional[McpClient]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0010_mcpmanager_close() -> None:
    assert_function_snapshot(SOURCE_FILE, 'McpManager.close', {'qualname': 'McpManager.close', 'is_async': True, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0010_mcpmanager_close() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpManager.close', 'is_async': True, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0010_mcpmanager_close() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpManager.close', 'is_async': True, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0010_mcpmanager_close() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpManager.close', 'is_async': True, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0010_mcpmanager_close() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpManager.close', 'is_async': True, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0011_mcpmanager__reload_async() -> None:
    assert_function_snapshot(SOURCE_FILE, 'McpManager._reload_async', {'qualname': 'McpManager._reload_async', 'is_async': True, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0011_mcpmanager__reload_async() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpManager._reload_async', 'is_async': True, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0011_mcpmanager__reload_async() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpManager._reload_async', 'is_async': True, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0011_mcpmanager__reload_async() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpManager._reload_async', 'is_async': True, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0011_mcpmanager__reload_async() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpManager._reload_async', 'is_async': True, 'signature': '(self)', 'occurrence': 1}, variant=2)
