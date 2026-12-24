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

MODULE_PATH = "src.agent.skills.mcp-builder.scripts.connections"
SOURCE_FILE = "src/agent/skills/mcp-builder/scripts/connections.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['MCPConnection', 'MCPConnectionStdio', 'MCPConnectionSSE', 'MCPConnectionHTTP', 'create_connection']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'MCPConnection.__init__', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'MCPConnection._create_context', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'MCPConnection.__aenter__', 'is_async': True, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'MCPConnection.__aexit__', 'is_async': True, 'signature': '(self, exc_type, exc_val, exc_tb)', 'occurrence': 1}, {'qualname': 'MCPConnection.list_tools', 'is_async': True, 'signature': '(self) -> list[dict[str, Any]]', 'occurrence': 1}, {'qualname': 'MCPConnection.call_tool', 'is_async': True, 'signature': '(self, tool_name: str, arguments: dict[str, Any]) -> Any', 'occurrence': 1}, {'qualname': 'MCPConnectionStdio.__init__', 'is_async': False, 'signature': '(self, command: str, args: list[str] = None, env: dict[str, str] = None)', 'occurrence': 1}, {'qualname': 'MCPConnectionStdio._create_context', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'MCPConnectionSSE.__init__', 'is_async': False, 'signature': '(self, url: str, headers: dict[str, str] = None)', 'occurrence': 1}, {'qualname': 'MCPConnectionSSE._create_context', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'MCPConnectionHTTP.__init__', 'is_async': False, 'signature': '(self, url: str, headers: dict[str, str] = None)', 'occurrence': 1}, {'qualname': 'MCPConnectionHTTP._create_context', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'create_connection', 'is_async': False, 'signature': '(transport: str, command: str = None, args: list[str] = None, env: dict[str, str] = None, url: str = None, headers: dict[str, str] = None) -> MCPConnection', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_mcpconnection___init() -> None:
    assert_function_snapshot(SOURCE_FILE, 'MCPConnection.__init__', {'qualname': 'MCPConnection.__init__', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0001_mcpconnection___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'MCPConnection.__init__', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_mcpconnection___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'MCPConnection.__init__', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_mcpconnection___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'MCPConnection.__init__', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_mcpconnection___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'MCPConnection.__init__', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_mcpconnection__create_context() -> None:
    assert_function_snapshot(SOURCE_FILE, 'MCPConnection._create_context', {'qualname': 'MCPConnection._create_context', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0002_mcpconnection__create_context() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'MCPConnection._create_context', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_mcpconnection__create_context() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'MCPConnection._create_context', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_mcpconnection__create_context() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'MCPConnection._create_context', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_mcpconnection__create_context() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'MCPConnection._create_context', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_mcpconnection___aenter() -> None:
    assert_function_snapshot(SOURCE_FILE, 'MCPConnection.__aenter__', {'qualname': 'MCPConnection.__aenter__', 'is_async': True, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0003_mcpconnection___aenter() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'MCPConnection.__aenter__', 'is_async': True, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_mcpconnection___aenter() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'MCPConnection.__aenter__', 'is_async': True, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_mcpconnection___aenter() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'MCPConnection.__aenter__', 'is_async': True, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_mcpconnection___aenter() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'MCPConnection.__aenter__', 'is_async': True, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_mcpconnection___aexit() -> None:
    assert_function_snapshot(SOURCE_FILE, 'MCPConnection.__aexit__', {'qualname': 'MCPConnection.__aexit__', 'is_async': True, 'signature': '(self, exc_type, exc_val, exc_tb)', 'occurrence': 1})


def test_behavior_positive_1__0004_mcpconnection___aexit() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'MCPConnection.__aexit__', 'is_async': True, 'signature': '(self, exc_type, exc_val, exc_tb)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_mcpconnection___aexit() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'MCPConnection.__aexit__', 'is_async': True, 'signature': '(self, exc_type, exc_val, exc_tb)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_mcpconnection___aexit() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'MCPConnection.__aexit__', 'is_async': True, 'signature': '(self, exc_type, exc_val, exc_tb)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_mcpconnection___aexit() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'MCPConnection.__aexit__', 'is_async': True, 'signature': '(self, exc_type, exc_val, exc_tb)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_mcpconnection_list_tools() -> None:
    assert_function_snapshot(SOURCE_FILE, 'MCPConnection.list_tools', {'qualname': 'MCPConnection.list_tools', 'is_async': True, 'signature': '(self) -> list[dict[str, Any]]', 'occurrence': 1})


def test_behavior_positive_1__0005_mcpconnection_list_tools() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'MCPConnection.list_tools', 'is_async': True, 'signature': '(self) -> list[dict[str, Any]]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_mcpconnection_list_tools() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'MCPConnection.list_tools', 'is_async': True, 'signature': '(self) -> list[dict[str, Any]]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_mcpconnection_list_tools() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'MCPConnection.list_tools', 'is_async': True, 'signature': '(self) -> list[dict[str, Any]]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_mcpconnection_list_tools() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'MCPConnection.list_tools', 'is_async': True, 'signature': '(self) -> list[dict[str, Any]]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0006_mcpconnection_call_tool() -> None:
    assert_function_snapshot(SOURCE_FILE, 'MCPConnection.call_tool', {'qualname': 'MCPConnection.call_tool', 'is_async': True, 'signature': '(self, tool_name: str, arguments: dict[str, Any]) -> Any', 'occurrence': 1})


def test_behavior_positive_1__0006_mcpconnection_call_tool() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'MCPConnection.call_tool', 'is_async': True, 'signature': '(self, tool_name: str, arguments: dict[str, Any]) -> Any', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0006_mcpconnection_call_tool() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'MCPConnection.call_tool', 'is_async': True, 'signature': '(self, tool_name: str, arguments: dict[str, Any]) -> Any', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0006_mcpconnection_call_tool() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'MCPConnection.call_tool', 'is_async': True, 'signature': '(self, tool_name: str, arguments: dict[str, Any]) -> Any', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0006_mcpconnection_call_tool() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'MCPConnection.call_tool', 'is_async': True, 'signature': '(self, tool_name: str, arguments: dict[str, Any]) -> Any', 'occurrence': 1}, variant=2)


def test_function_snapshot__0007_mcpconnectionstdio___init() -> None:
    assert_function_snapshot(SOURCE_FILE, 'MCPConnectionStdio.__init__', {'qualname': 'MCPConnectionStdio.__init__', 'is_async': False, 'signature': '(self, command: str, args: list[str] = None, env: dict[str, str] = None)', 'occurrence': 1})


def test_behavior_positive_1__0007_mcpconnectionstdio___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'MCPConnectionStdio.__init__', 'is_async': False, 'signature': '(self, command: str, args: list[str] = None, env: dict[str, str] = None)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0007_mcpconnectionstdio___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'MCPConnectionStdio.__init__', 'is_async': False, 'signature': '(self, command: str, args: list[str] = None, env: dict[str, str] = None)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0007_mcpconnectionstdio___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'MCPConnectionStdio.__init__', 'is_async': False, 'signature': '(self, command: str, args: list[str] = None, env: dict[str, str] = None)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0007_mcpconnectionstdio___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'MCPConnectionStdio.__init__', 'is_async': False, 'signature': '(self, command: str, args: list[str] = None, env: dict[str, str] = None)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0008_mcpconnectionstdio__create_context() -> None:
    assert_function_snapshot(SOURCE_FILE, 'MCPConnectionStdio._create_context', {'qualname': 'MCPConnectionStdio._create_context', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0008_mcpconnectionstdio__create_context() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'MCPConnectionStdio._create_context', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0008_mcpconnectionstdio__create_context() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'MCPConnectionStdio._create_context', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0008_mcpconnectionstdio__create_context() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'MCPConnectionStdio._create_context', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0008_mcpconnectionstdio__create_context() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'MCPConnectionStdio._create_context', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0009_mcpconnectionsse___init() -> None:
    assert_function_snapshot(SOURCE_FILE, 'MCPConnectionSSE.__init__', {'qualname': 'MCPConnectionSSE.__init__', 'is_async': False, 'signature': '(self, url: str, headers: dict[str, str] = None)', 'occurrence': 1})


def test_behavior_positive_1__0009_mcpconnectionsse___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'MCPConnectionSSE.__init__', 'is_async': False, 'signature': '(self, url: str, headers: dict[str, str] = None)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0009_mcpconnectionsse___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'MCPConnectionSSE.__init__', 'is_async': False, 'signature': '(self, url: str, headers: dict[str, str] = None)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0009_mcpconnectionsse___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'MCPConnectionSSE.__init__', 'is_async': False, 'signature': '(self, url: str, headers: dict[str, str] = None)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0009_mcpconnectionsse___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'MCPConnectionSSE.__init__', 'is_async': False, 'signature': '(self, url: str, headers: dict[str, str] = None)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0010_mcpconnectionsse__create_context() -> None:
    assert_function_snapshot(SOURCE_FILE, 'MCPConnectionSSE._create_context', {'qualname': 'MCPConnectionSSE._create_context', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0010_mcpconnectionsse__create_context() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'MCPConnectionSSE._create_context', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0010_mcpconnectionsse__create_context() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'MCPConnectionSSE._create_context', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0010_mcpconnectionsse__create_context() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'MCPConnectionSSE._create_context', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0010_mcpconnectionsse__create_context() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'MCPConnectionSSE._create_context', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0011_mcpconnectionhttp___init() -> None:
    assert_function_snapshot(SOURCE_FILE, 'MCPConnectionHTTP.__init__', {'qualname': 'MCPConnectionHTTP.__init__', 'is_async': False, 'signature': '(self, url: str, headers: dict[str, str] = None)', 'occurrence': 1})


def test_behavior_positive_1__0011_mcpconnectionhttp___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'MCPConnectionHTTP.__init__', 'is_async': False, 'signature': '(self, url: str, headers: dict[str, str] = None)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0011_mcpconnectionhttp___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'MCPConnectionHTTP.__init__', 'is_async': False, 'signature': '(self, url: str, headers: dict[str, str] = None)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0011_mcpconnectionhttp___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'MCPConnectionHTTP.__init__', 'is_async': False, 'signature': '(self, url: str, headers: dict[str, str] = None)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0011_mcpconnectionhttp___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'MCPConnectionHTTP.__init__', 'is_async': False, 'signature': '(self, url: str, headers: dict[str, str] = None)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0012_mcpconnectionhttp__create_context() -> None:
    assert_function_snapshot(SOURCE_FILE, 'MCPConnectionHTTP._create_context', {'qualname': 'MCPConnectionHTTP._create_context', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0012_mcpconnectionhttp__create_context() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'MCPConnectionHTTP._create_context', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0012_mcpconnectionhttp__create_context() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'MCPConnectionHTTP._create_context', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0012_mcpconnectionhttp__create_context() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'MCPConnectionHTTP._create_context', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0012_mcpconnectionhttp__create_context() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'MCPConnectionHTTP._create_context', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0013_create_connection() -> None:
    assert_function_snapshot(SOURCE_FILE, 'create_connection', {'qualname': 'create_connection', 'is_async': False, 'signature': '(transport: str, command: str = None, args: list[str] = None, env: dict[str, str] = None, url: str = None, headers: dict[str, str] = None) -> MCPConnection', 'occurrence': 1})


def test_behavior_positive_1__0013_create_connection() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_connection', 'is_async': False, 'signature': '(transport: str, command: str = None, args: list[str] = None, env: dict[str, str] = None, url: str = None, headers: dict[str, str] = None) -> MCPConnection', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0013_create_connection() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_connection', 'is_async': False, 'signature': '(transport: str, command: str = None, args: list[str] = None, env: dict[str, str] = None, url: str = None, headers: dict[str, str] = None) -> MCPConnection', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0013_create_connection() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_connection', 'is_async': False, 'signature': '(transport: str, command: str = None, args: list[str] = None, env: dict[str, str] = None, url: str = None, headers: dict[str, str] = None) -> MCPConnection', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0013_create_connection() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_connection', 'is_async': False, 'signature': '(transport: str, command: str = None, args: list[str] = None, env: dict[str, str] = None, url: str = None, headers: dict[str, str] = None) -> MCPConnection', 'occurrence': 1}, variant=2)
