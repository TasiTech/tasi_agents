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

MODULE_PATH = "src.agent.tools.mcp_tool"
SOURCE_FILE = "src/agent/tools/mcp_tool.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['McpClient', 'McpTool']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'McpClient.__init__', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'McpClient.connect', 'is_async': True, 'signature': '(self, server_name, server_config)', 'occurrence': 1}, {'qualname': 'McpClient.reconnect', 'is_async': True, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'McpClient.list_tools', 'is_async': True, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'McpClient.call_tool', 'is_async': True, 'signature': '(self, name: str, arguments: Dict[str, Any])', 'occurrence': 1}, {'qualname': 'McpClient._call_tool_impl', 'is_async': True, 'signature': '(self, name: str, arguments: Dict[str, Any])', 'occurrence': 1}, {'qualname': 'McpClient.close', 'is_async': True, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'McpTool.__init__', 'is_async': False, 'signature': '(self, client: McpClient, name: str, description: str, parameters: Dict[str, Any])', 'occurrence': 1}, {'qualname': 'McpTool.type', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, {'qualname': 'McpTool.mcp_server_name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, {'qualname': 'McpTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, {'qualname': 'McpTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, {'qualname': 'McpTool.parameters', 'is_async': False, 'signature': '(self) -> Dict[str, Any]', 'occurrence': 1}, {'qualname': 'McpTool.execute', 'is_async': True, 'signature': '(self, **kwargs) -> ToolResult', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_mcpclient___init() -> None:
    assert_function_snapshot(SOURCE_FILE, 'McpClient.__init__', {'qualname': 'McpClient.__init__', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0001_mcpclient___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpClient.__init__', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_mcpclient___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpClient.__init__', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_mcpclient___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpClient.__init__', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_mcpclient___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpClient.__init__', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_mcpclient_connect() -> None:
    assert_function_snapshot(SOURCE_FILE, 'McpClient.connect', {'qualname': 'McpClient.connect', 'is_async': True, 'signature': '(self, server_name, server_config)', 'occurrence': 1})


def test_behavior_positive_1__0002_mcpclient_connect() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpClient.connect', 'is_async': True, 'signature': '(self, server_name, server_config)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_mcpclient_connect() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpClient.connect', 'is_async': True, 'signature': '(self, server_name, server_config)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_mcpclient_connect() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpClient.connect', 'is_async': True, 'signature': '(self, server_name, server_config)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_mcpclient_connect() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpClient.connect', 'is_async': True, 'signature': '(self, server_name, server_config)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_mcpclient_reconnect() -> None:
    assert_function_snapshot(SOURCE_FILE, 'McpClient.reconnect', {'qualname': 'McpClient.reconnect', 'is_async': True, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0003_mcpclient_reconnect() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpClient.reconnect', 'is_async': True, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_mcpclient_reconnect() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpClient.reconnect', 'is_async': True, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_mcpclient_reconnect() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpClient.reconnect', 'is_async': True, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_mcpclient_reconnect() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpClient.reconnect', 'is_async': True, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_mcpclient_list_tools() -> None:
    assert_function_snapshot(SOURCE_FILE, 'McpClient.list_tools', {'qualname': 'McpClient.list_tools', 'is_async': True, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0004_mcpclient_list_tools() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpClient.list_tools', 'is_async': True, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_mcpclient_list_tools() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpClient.list_tools', 'is_async': True, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_mcpclient_list_tools() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpClient.list_tools', 'is_async': True, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_mcpclient_list_tools() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpClient.list_tools', 'is_async': True, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_mcpclient_call_tool() -> None:
    assert_function_snapshot(SOURCE_FILE, 'McpClient.call_tool', {'qualname': 'McpClient.call_tool', 'is_async': True, 'signature': '(self, name: str, arguments: Dict[str, Any])', 'occurrence': 1})


def test_behavior_positive_1__0005_mcpclient_call_tool() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpClient.call_tool', 'is_async': True, 'signature': '(self, name: str, arguments: Dict[str, Any])', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_mcpclient_call_tool() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpClient.call_tool', 'is_async': True, 'signature': '(self, name: str, arguments: Dict[str, Any])', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_mcpclient_call_tool() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpClient.call_tool', 'is_async': True, 'signature': '(self, name: str, arguments: Dict[str, Any])', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_mcpclient_call_tool() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpClient.call_tool', 'is_async': True, 'signature': '(self, name: str, arguments: Dict[str, Any])', 'occurrence': 1}, variant=2)


def test_function_snapshot__0006_mcpclient__call_tool_impl() -> None:
    assert_function_snapshot(SOURCE_FILE, 'McpClient._call_tool_impl', {'qualname': 'McpClient._call_tool_impl', 'is_async': True, 'signature': '(self, name: str, arguments: Dict[str, Any])', 'occurrence': 1})


def test_behavior_positive_1__0006_mcpclient__call_tool_impl() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpClient._call_tool_impl', 'is_async': True, 'signature': '(self, name: str, arguments: Dict[str, Any])', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0006_mcpclient__call_tool_impl() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpClient._call_tool_impl', 'is_async': True, 'signature': '(self, name: str, arguments: Dict[str, Any])', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0006_mcpclient__call_tool_impl() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpClient._call_tool_impl', 'is_async': True, 'signature': '(self, name: str, arguments: Dict[str, Any])', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0006_mcpclient__call_tool_impl() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpClient._call_tool_impl', 'is_async': True, 'signature': '(self, name: str, arguments: Dict[str, Any])', 'occurrence': 1}, variant=2)


def test_function_snapshot__0007_mcpclient_close() -> None:
    assert_function_snapshot(SOURCE_FILE, 'McpClient.close', {'qualname': 'McpClient.close', 'is_async': True, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0007_mcpclient_close() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpClient.close', 'is_async': True, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0007_mcpclient_close() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpClient.close', 'is_async': True, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0007_mcpclient_close() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpClient.close', 'is_async': True, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0007_mcpclient_close() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpClient.close', 'is_async': True, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0008_mcptool___init() -> None:
    assert_function_snapshot(SOURCE_FILE, 'McpTool.__init__', {'qualname': 'McpTool.__init__', 'is_async': False, 'signature': '(self, client: McpClient, name: str, description: str, parameters: Dict[str, Any])', 'occurrence': 1})


def test_behavior_positive_1__0008_mcptool___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpTool.__init__', 'is_async': False, 'signature': '(self, client: McpClient, name: str, description: str, parameters: Dict[str, Any])', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0008_mcptool___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpTool.__init__', 'is_async': False, 'signature': '(self, client: McpClient, name: str, description: str, parameters: Dict[str, Any])', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0008_mcptool___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpTool.__init__', 'is_async': False, 'signature': '(self, client: McpClient, name: str, description: str, parameters: Dict[str, Any])', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0008_mcptool___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpTool.__init__', 'is_async': False, 'signature': '(self, client: McpClient, name: str, description: str, parameters: Dict[str, Any])', 'occurrence': 1}, variant=2)


def test_function_snapshot__0009_mcptool_type() -> None:
    assert_function_snapshot(SOURCE_FILE, 'McpTool.type', {'qualname': 'McpTool.type', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1})


def test_behavior_positive_1__0009_mcptool_type() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpTool.type', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0009_mcptool_type() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpTool.type', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0009_mcptool_type() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpTool.type', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0009_mcptool_type() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpTool.type', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0010_mcptool_mcp_server_name() -> None:
    assert_function_snapshot(SOURCE_FILE, 'McpTool.mcp_server_name', {'qualname': 'McpTool.mcp_server_name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1})


def test_behavior_positive_1__0010_mcptool_mcp_server_name() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpTool.mcp_server_name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0010_mcptool_mcp_server_name() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpTool.mcp_server_name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0010_mcptool_mcp_server_name() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpTool.mcp_server_name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0010_mcptool_mcp_server_name() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpTool.mcp_server_name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0011_mcptool_name() -> None:
    assert_function_snapshot(SOURCE_FILE, 'McpTool.name', {'qualname': 'McpTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1})


def test_behavior_positive_1__0011_mcptool_name() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0011_mcptool_name() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0011_mcptool_name() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0011_mcptool_name() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0012_mcptool_description() -> None:
    assert_function_snapshot(SOURCE_FILE, 'McpTool.description', {'qualname': 'McpTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1})


def test_behavior_positive_1__0012_mcptool_description() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0012_mcptool_description() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0012_mcptool_description() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0012_mcptool_description() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0013_mcptool_parameters() -> None:
    assert_function_snapshot(SOURCE_FILE, 'McpTool.parameters', {'qualname': 'McpTool.parameters', 'is_async': False, 'signature': '(self) -> Dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0013_mcptool_parameters() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpTool.parameters', 'is_async': False, 'signature': '(self) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0013_mcptool_parameters() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpTool.parameters', 'is_async': False, 'signature': '(self) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0013_mcptool_parameters() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpTool.parameters', 'is_async': False, 'signature': '(self) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0013_mcptool_parameters() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpTool.parameters', 'is_async': False, 'signature': '(self) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0014_mcptool_execute() -> None:
    assert_function_snapshot(SOURCE_FILE, 'McpTool.execute', {'qualname': 'McpTool.execute', 'is_async': True, 'signature': '(self, **kwargs) -> ToolResult', 'occurrence': 1})


def test_behavior_positive_1__0014_mcptool_execute() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpTool.execute', 'is_async': True, 'signature': '(self, **kwargs) -> ToolResult', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0014_mcptool_execute() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpTool.execute', 'is_async': True, 'signature': '(self, **kwargs) -> ToolResult', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0014_mcptool_execute() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpTool.execute', 'is_async': True, 'signature': '(self, **kwargs) -> ToolResult', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0014_mcptool_execute() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'McpTool.execute', 'is_async': True, 'signature': '(self, **kwargs) -> ToolResult', 'occurrence': 1}, variant=2)
