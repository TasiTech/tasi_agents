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

MODULE_PATH = "src.agent.providers.llm.deepseek_provider"
SOURCE_FILE = "src/agent/providers/llm/deepseek_provider.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['DeepSeekProvider']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'DeepSeekProvider.chat_completion', 'is_async': False, 'signature': '(self, *, messages: list[dict[str, Any]], stream: bool, tools: Optional[list[dict[str, Any]]] = None, tool_choice: Optional[str] = None, response_format: Optional[dict[str, Any]] = None, timeout: Optional[float] = None, **kwargs: Any) -> Any', 'occurrence': 1}, {'qualname': 'DeepSeekProvider._normalize_messages_for_deepseek', 'is_async': False, 'signature': '(self, messages: list[dict[str, Any]]) -> list[dict[str, Any]]', 'occurrence': 1}, {'qualname': 'DeepSeekProvider._normalize_tools_for_deepseek', 'is_async': False, 'signature': '(self, tools: Optional[list[dict[str, Any]]]) -> Optional[list[dict[str, Any]]]', 'occurrence': 1}, {'qualname': 'DeepSeekProvider._normalize_parameters_schema', 'is_async': False, 'signature': '(parameters: Any) -> dict[str, Any]', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_deepseekprovider_chat_completion() -> None:
    assert_function_snapshot(SOURCE_FILE, 'DeepSeekProvider.chat_completion', {'qualname': 'DeepSeekProvider.chat_completion', 'is_async': False, 'signature': '(self, *, messages: list[dict[str, Any]], stream: bool, tools: Optional[list[dict[str, Any]]] = None, tool_choice: Optional[str] = None, response_format: Optional[dict[str, Any]] = None, timeout: Optional[float] = None, **kwargs: Any) -> Any', 'occurrence': 1})


def test_behavior_positive_1__0001_deepseekprovider_chat_completion() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DeepSeekProvider.chat_completion', 'is_async': False, 'signature': '(self, *, messages: list[dict[str, Any]], stream: bool, tools: Optional[list[dict[str, Any]]] = None, tool_choice: Optional[str] = None, response_format: Optional[dict[str, Any]] = None, timeout: Optional[float] = None, **kwargs: Any) -> Any', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_deepseekprovider_chat_completion() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DeepSeekProvider.chat_completion', 'is_async': False, 'signature': '(self, *, messages: list[dict[str, Any]], stream: bool, tools: Optional[list[dict[str, Any]]] = None, tool_choice: Optional[str] = None, response_format: Optional[dict[str, Any]] = None, timeout: Optional[float] = None, **kwargs: Any) -> Any', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_deepseekprovider_chat_completion() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DeepSeekProvider.chat_completion', 'is_async': False, 'signature': '(self, *, messages: list[dict[str, Any]], stream: bool, tools: Optional[list[dict[str, Any]]] = None, tool_choice: Optional[str] = None, response_format: Optional[dict[str, Any]] = None, timeout: Optional[float] = None, **kwargs: Any) -> Any', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_deepseekprovider_chat_completion() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DeepSeekProvider.chat_completion', 'is_async': False, 'signature': '(self, *, messages: list[dict[str, Any]], stream: bool, tools: Optional[list[dict[str, Any]]] = None, tool_choice: Optional[str] = None, response_format: Optional[dict[str, Any]] = None, timeout: Optional[float] = None, **kwargs: Any) -> Any', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_deepseekprovider__normalize_messages_for_deepseek() -> None:
    assert_function_snapshot(SOURCE_FILE, 'DeepSeekProvider._normalize_messages_for_deepseek', {'qualname': 'DeepSeekProvider._normalize_messages_for_deepseek', 'is_async': False, 'signature': '(self, messages: list[dict[str, Any]]) -> list[dict[str, Any]]', 'occurrence': 1})


def test_behavior_positive_1__0002_deepseekprovider__normalize_messages_for_deepseek() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DeepSeekProvider._normalize_messages_for_deepseek', 'is_async': False, 'signature': '(self, messages: list[dict[str, Any]]) -> list[dict[str, Any]]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_deepseekprovider__normalize_messages_for_deepseek() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DeepSeekProvider._normalize_messages_for_deepseek', 'is_async': False, 'signature': '(self, messages: list[dict[str, Any]]) -> list[dict[str, Any]]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_deepseekprovider__normalize_messages_for_deepseek() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DeepSeekProvider._normalize_messages_for_deepseek', 'is_async': False, 'signature': '(self, messages: list[dict[str, Any]]) -> list[dict[str, Any]]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_deepseekprovider__normalize_messages_for_deepseek() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DeepSeekProvider._normalize_messages_for_deepseek', 'is_async': False, 'signature': '(self, messages: list[dict[str, Any]]) -> list[dict[str, Any]]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_deepseekprovider__normalize_tools_for_deepseek() -> None:
    assert_function_snapshot(SOURCE_FILE, 'DeepSeekProvider._normalize_tools_for_deepseek', {'qualname': 'DeepSeekProvider._normalize_tools_for_deepseek', 'is_async': False, 'signature': '(self, tools: Optional[list[dict[str, Any]]]) -> Optional[list[dict[str, Any]]]', 'occurrence': 1})


def test_behavior_positive_1__0003_deepseekprovider__normalize_tools_for_deepseek() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DeepSeekProvider._normalize_tools_for_deepseek', 'is_async': False, 'signature': '(self, tools: Optional[list[dict[str, Any]]]) -> Optional[list[dict[str, Any]]]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_deepseekprovider__normalize_tools_for_deepseek() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DeepSeekProvider._normalize_tools_for_deepseek', 'is_async': False, 'signature': '(self, tools: Optional[list[dict[str, Any]]]) -> Optional[list[dict[str, Any]]]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_deepseekprovider__normalize_tools_for_deepseek() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DeepSeekProvider._normalize_tools_for_deepseek', 'is_async': False, 'signature': '(self, tools: Optional[list[dict[str, Any]]]) -> Optional[list[dict[str, Any]]]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_deepseekprovider__normalize_tools_for_deepseek() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DeepSeekProvider._normalize_tools_for_deepseek', 'is_async': False, 'signature': '(self, tools: Optional[list[dict[str, Any]]]) -> Optional[list[dict[str, Any]]]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_deepseekprovider__normalize_parameters_schema() -> None:
    assert_function_snapshot(SOURCE_FILE, 'DeepSeekProvider._normalize_parameters_schema', {'qualname': 'DeepSeekProvider._normalize_parameters_schema', 'is_async': False, 'signature': '(parameters: Any) -> dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0004_deepseekprovider__normalize_parameters_schema() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DeepSeekProvider._normalize_parameters_schema', 'is_async': False, 'signature': '(parameters: Any) -> dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_deepseekprovider__normalize_parameters_schema() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DeepSeekProvider._normalize_parameters_schema', 'is_async': False, 'signature': '(parameters: Any) -> dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_deepseekprovider__normalize_parameters_schema() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DeepSeekProvider._normalize_parameters_schema', 'is_async': False, 'signature': '(parameters: Any) -> dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_deepseekprovider__normalize_parameters_schema() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DeepSeekProvider._normalize_parameters_schema', 'is_async': False, 'signature': '(parameters: Any) -> dict[str, Any]', 'occurrence': 1}, variant=2)
