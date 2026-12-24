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

MODULE_PATH = "src.agent.providers.llm.base"
SOURCE_FILE = "src/agent/providers/llm/base.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['BaseLLMProvider']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'BaseLLMProvider.__init__', 'is_async': False, 'signature': '(self, *, model_name: str, config: dict[str, Any]) -> None', 'occurrence': 1}, {'qualname': 'BaseLLMProvider.chat_completion', 'is_async': False, 'signature': '(self, *, messages: list[dict[str, Any]], stream: bool, tools: Optional[list[dict[str, Any]]] = None, tool_choice: Optional[str] = None, response_format: Optional[dict[str, Any]] = None, timeout: Optional[float] = None, **kwargs: Any) -> Any', 'occurrence': 1}, {'qualname': 'BaseLLMProvider.close', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1}, {'qualname': 'BaseLLMProvider.aclose', 'is_async': True, 'signature': '(self) -> None', 'occurrence': 1}, {'qualname': 'BaseLLMProvider._resolve_timeout', 'is_async': False, 'signature': '(self, timeout: Optional[float]) -> Optional[float]', 'occurrence': 1}, {'qualname': 'BaseLLMProvider._retry_delay_for_attempt', 'is_async': False, 'signature': '(self, retry_index: int) -> float', 'occurrence': 1}, {'qualname': 'BaseLLMProvider._normalize_messages', 'is_async': False, 'signature': '(messages: Iterable[dict[str, Any]]) -> list[dict[str, Any]]', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_basellmprovider___init() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseLLMProvider.__init__', {'qualname': 'BaseLLMProvider.__init__', 'is_async': False, 'signature': '(self, *, model_name: str, config: dict[str, Any]) -> None', 'occurrence': 1})


def test_behavior_positive_1__0001_basellmprovider___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseLLMProvider.__init__', 'is_async': False, 'signature': '(self, *, model_name: str, config: dict[str, Any]) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_basellmprovider___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseLLMProvider.__init__', 'is_async': False, 'signature': '(self, *, model_name: str, config: dict[str, Any]) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_basellmprovider___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseLLMProvider.__init__', 'is_async': False, 'signature': '(self, *, model_name: str, config: dict[str, Any]) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_basellmprovider___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseLLMProvider.__init__', 'is_async': False, 'signature': '(self, *, model_name: str, config: dict[str, Any]) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_basellmprovider_chat_completion() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseLLMProvider.chat_completion', {'qualname': 'BaseLLMProvider.chat_completion', 'is_async': False, 'signature': '(self, *, messages: list[dict[str, Any]], stream: bool, tools: Optional[list[dict[str, Any]]] = None, tool_choice: Optional[str] = None, response_format: Optional[dict[str, Any]] = None, timeout: Optional[float] = None, **kwargs: Any) -> Any', 'occurrence': 1})


def test_behavior_positive_1__0002_basellmprovider_chat_completion() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseLLMProvider.chat_completion', 'is_async': False, 'signature': '(self, *, messages: list[dict[str, Any]], stream: bool, tools: Optional[list[dict[str, Any]]] = None, tool_choice: Optional[str] = None, response_format: Optional[dict[str, Any]] = None, timeout: Optional[float] = None, **kwargs: Any) -> Any', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_basellmprovider_chat_completion() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseLLMProvider.chat_completion', 'is_async': False, 'signature': '(self, *, messages: list[dict[str, Any]], stream: bool, tools: Optional[list[dict[str, Any]]] = None, tool_choice: Optional[str] = None, response_format: Optional[dict[str, Any]] = None, timeout: Optional[float] = None, **kwargs: Any) -> Any', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_basellmprovider_chat_completion() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseLLMProvider.chat_completion', 'is_async': False, 'signature': '(self, *, messages: list[dict[str, Any]], stream: bool, tools: Optional[list[dict[str, Any]]] = None, tool_choice: Optional[str] = None, response_format: Optional[dict[str, Any]] = None, timeout: Optional[float] = None, **kwargs: Any) -> Any', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_basellmprovider_chat_completion() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseLLMProvider.chat_completion', 'is_async': False, 'signature': '(self, *, messages: list[dict[str, Any]], stream: bool, tools: Optional[list[dict[str, Any]]] = None, tool_choice: Optional[str] = None, response_format: Optional[dict[str, Any]] = None, timeout: Optional[float] = None, **kwargs: Any) -> Any', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_basellmprovider_close() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseLLMProvider.close', {'qualname': 'BaseLLMProvider.close', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1})


def test_behavior_positive_1__0003_basellmprovider_close() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseLLMProvider.close', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_basellmprovider_close() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseLLMProvider.close', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_basellmprovider_close() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseLLMProvider.close', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_basellmprovider_close() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseLLMProvider.close', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_basellmprovider_aclose() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseLLMProvider.aclose', {'qualname': 'BaseLLMProvider.aclose', 'is_async': True, 'signature': '(self) -> None', 'occurrence': 1})


def test_behavior_positive_1__0004_basellmprovider_aclose() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseLLMProvider.aclose', 'is_async': True, 'signature': '(self) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_basellmprovider_aclose() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseLLMProvider.aclose', 'is_async': True, 'signature': '(self) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_basellmprovider_aclose() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseLLMProvider.aclose', 'is_async': True, 'signature': '(self) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_basellmprovider_aclose() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseLLMProvider.aclose', 'is_async': True, 'signature': '(self) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_basellmprovider__resolve_timeout() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseLLMProvider._resolve_timeout', {'qualname': 'BaseLLMProvider._resolve_timeout', 'is_async': False, 'signature': '(self, timeout: Optional[float]) -> Optional[float]', 'occurrence': 1})


def test_behavior_positive_1__0005_basellmprovider__resolve_timeout() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseLLMProvider._resolve_timeout', 'is_async': False, 'signature': '(self, timeout: Optional[float]) -> Optional[float]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_basellmprovider__resolve_timeout() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseLLMProvider._resolve_timeout', 'is_async': False, 'signature': '(self, timeout: Optional[float]) -> Optional[float]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_basellmprovider__resolve_timeout() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseLLMProvider._resolve_timeout', 'is_async': False, 'signature': '(self, timeout: Optional[float]) -> Optional[float]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_basellmprovider__resolve_timeout() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseLLMProvider._resolve_timeout', 'is_async': False, 'signature': '(self, timeout: Optional[float]) -> Optional[float]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0006_basellmprovider__retry_delay_for_attempt() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseLLMProvider._retry_delay_for_attempt', {'qualname': 'BaseLLMProvider._retry_delay_for_attempt', 'is_async': False, 'signature': '(self, retry_index: int) -> float', 'occurrence': 1})


def test_behavior_positive_1__0006_basellmprovider__retry_delay_for_attempt() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseLLMProvider._retry_delay_for_attempt', 'is_async': False, 'signature': '(self, retry_index: int) -> float', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0006_basellmprovider__retry_delay_for_attempt() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseLLMProvider._retry_delay_for_attempt', 'is_async': False, 'signature': '(self, retry_index: int) -> float', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0006_basellmprovider__retry_delay_for_attempt() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseLLMProvider._retry_delay_for_attempt', 'is_async': False, 'signature': '(self, retry_index: int) -> float', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0006_basellmprovider__retry_delay_for_attempt() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseLLMProvider._retry_delay_for_attempt', 'is_async': False, 'signature': '(self, retry_index: int) -> float', 'occurrence': 1}, variant=2)


def test_function_snapshot__0007_basellmprovider__normalize_messages() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseLLMProvider._normalize_messages', {'qualname': 'BaseLLMProvider._normalize_messages', 'is_async': False, 'signature': '(messages: Iterable[dict[str, Any]]) -> list[dict[str, Any]]', 'occurrence': 1})


def test_behavior_positive_1__0007_basellmprovider__normalize_messages() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseLLMProvider._normalize_messages', 'is_async': False, 'signature': '(messages: Iterable[dict[str, Any]]) -> list[dict[str, Any]]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0007_basellmprovider__normalize_messages() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseLLMProvider._normalize_messages', 'is_async': False, 'signature': '(messages: Iterable[dict[str, Any]]) -> list[dict[str, Any]]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0007_basellmprovider__normalize_messages() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseLLMProvider._normalize_messages', 'is_async': False, 'signature': '(messages: Iterable[dict[str, Any]]) -> list[dict[str, Any]]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0007_basellmprovider__normalize_messages() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseLLMProvider._normalize_messages', 'is_async': False, 'signature': '(messages: Iterable[dict[str, Any]]) -> list[dict[str, Any]]', 'occurrence': 1}, variant=2)
