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

MODULE_PATH = "src.agent.tools.base_tool"
SOURCE_FILE = "src/agent/tools/base_tool.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['ToolResult', 'BaseTool']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'BaseTool.type', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, {'qualname': 'BaseTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, {'qualname': 'BaseTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, {'qualname': 'BaseTool.parameters', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1}, {'qualname': 'BaseTool.execute', 'is_async': True, 'signature': '(self, *args, **kwargs) -> ToolResult', 'occurrence': 1}, {'qualname': 'BaseTool.to_anthropic_schema', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1}, {'qualname': 'BaseTool.to_openai_schema', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_basetool_type() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseTool.type', {'qualname': 'BaseTool.type', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1})


def test_behavior_positive_1__0001_basetool_type() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTool.type', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_basetool_type() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTool.type', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_basetool_type() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTool.type', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_basetool_type() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTool.type', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_basetool_name() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseTool.name', {'qualname': 'BaseTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1})


def test_behavior_positive_1__0002_basetool_name() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_basetool_name() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_basetool_name() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_basetool_name() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_basetool_description() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseTool.description', {'qualname': 'BaseTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1})


def test_behavior_positive_1__0003_basetool_description() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_basetool_description() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_basetool_description() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_basetool_description() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_basetool_parameters() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseTool.parameters', {'qualname': 'BaseTool.parameters', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0004_basetool_parameters() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTool.parameters', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_basetool_parameters() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTool.parameters', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_basetool_parameters() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTool.parameters', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_basetool_parameters() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTool.parameters', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_basetool_execute() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseTool.execute', {'qualname': 'BaseTool.execute', 'is_async': True, 'signature': '(self, *args, **kwargs) -> ToolResult', 'occurrence': 1})


def test_behavior_positive_1__0005_basetool_execute() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTool.execute', 'is_async': True, 'signature': '(self, *args, **kwargs) -> ToolResult', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_basetool_execute() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTool.execute', 'is_async': True, 'signature': '(self, *args, **kwargs) -> ToolResult', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_basetool_execute() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTool.execute', 'is_async': True, 'signature': '(self, *args, **kwargs) -> ToolResult', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_basetool_execute() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTool.execute', 'is_async': True, 'signature': '(self, *args, **kwargs) -> ToolResult', 'occurrence': 1}, variant=2)


def test_function_snapshot__0006_basetool_to_anthropic_schema() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseTool.to_anthropic_schema', {'qualname': 'BaseTool.to_anthropic_schema', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0006_basetool_to_anthropic_schema() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTool.to_anthropic_schema', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0006_basetool_to_anthropic_schema() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTool.to_anthropic_schema', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0006_basetool_to_anthropic_schema() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTool.to_anthropic_schema', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0006_basetool_to_anthropic_schema() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTool.to_anthropic_schema', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0007_basetool_to_openai_schema() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseTool.to_openai_schema', {'qualname': 'BaseTool.to_openai_schema', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0007_basetool_to_openai_schema() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTool.to_openai_schema', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0007_basetool_to_openai_schema() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTool.to_openai_schema', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0007_basetool_to_openai_schema() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTool.to_openai_schema', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0007_basetool_to_openai_schema() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTool.to_openai_schema', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1}, variant=2)
