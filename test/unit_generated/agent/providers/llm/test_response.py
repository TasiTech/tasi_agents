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

MODULE_PATH = "src.agent.providers.llm.response"
SOURCE_FILE = "src/agent/providers/llm/response.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['ProviderFunction', 'ProviderToolCall', 'ProviderDelta', 'ProviderMessage', 'ProviderChoice', 'ProviderResponse', 'strip_think_content', 'ThinkStreamFilter', '_parse_message', '_parse_delta', '_parse_tool_calls']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'ProviderDelta.get', 'is_async': False, 'signature': '(self, key: str, default: Any = None) -> Any', 'occurrence': 1}, {'qualname': 'ProviderResponse.from_payload', 'is_async': False, 'signature': "(cls, payload: dict[str, Any]) -> 'ProviderResponse'", 'occurrence': 1}, {'qualname': 'strip_think_content', 'is_async': False, 'signature': '(text: Optional[str]) -> Optional[str]', 'occurrence': 1}, {'qualname': 'ThinkStreamFilter.__init__', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1}, {'qualname': 'ThinkStreamFilter.feed', 'is_async': False, 'signature': '(self, text: Optional[str]) -> Optional[str]', 'occurrence': 1}, {'qualname': 'ThinkStreamFilter._partial_open_tag_suffix_length', 'is_async': False, 'signature': '(self, lowered_buffer: str) -> int', 'occurrence': 1}, {'qualname': '_parse_message', 'is_async': False, 'signature': '(message: dict[str, Any]) -> ProviderMessage', 'occurrence': 1}, {'qualname': '_parse_delta', 'is_async': False, 'signature': '(delta: dict[str, Any]) -> ProviderDelta', 'occurrence': 1}, {'qualname': '_parse_tool_calls', 'is_async': False, 'signature': '(tool_calls: list[dict[str, Any]]) -> list[ProviderToolCall]', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_providerdelta_get() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ProviderDelta.get', {'qualname': 'ProviderDelta.get', 'is_async': False, 'signature': '(self, key: str, default: Any = None) -> Any', 'occurrence': 1})


def test_behavior_positive_1__0001_providerdelta_get() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ProviderDelta.get', 'is_async': False, 'signature': '(self, key: str, default: Any = None) -> Any', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_providerdelta_get() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ProviderDelta.get', 'is_async': False, 'signature': '(self, key: str, default: Any = None) -> Any', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_providerdelta_get() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ProviderDelta.get', 'is_async': False, 'signature': '(self, key: str, default: Any = None) -> Any', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_providerdelta_get() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ProviderDelta.get', 'is_async': False, 'signature': '(self, key: str, default: Any = None) -> Any', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_providerresponse_from_payload() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ProviderResponse.from_payload', {'qualname': 'ProviderResponse.from_payload', 'is_async': False, 'signature': "(cls, payload: dict[str, Any]) -> 'ProviderResponse'", 'occurrence': 1})


def test_behavior_positive_1__0002_providerresponse_from_payload() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ProviderResponse.from_payload', 'is_async': False, 'signature': "(cls, payload: dict[str, Any]) -> 'ProviderResponse'", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_providerresponse_from_payload() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ProviderResponse.from_payload', 'is_async': False, 'signature': "(cls, payload: dict[str, Any]) -> 'ProviderResponse'", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_providerresponse_from_payload() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ProviderResponse.from_payload', 'is_async': False, 'signature': "(cls, payload: dict[str, Any]) -> 'ProviderResponse'", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_providerresponse_from_payload() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ProviderResponse.from_payload', 'is_async': False, 'signature': "(cls, payload: dict[str, Any]) -> 'ProviderResponse'", 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_strip_think_content() -> None:
    assert_function_snapshot(SOURCE_FILE, 'strip_think_content', {'qualname': 'strip_think_content', 'is_async': False, 'signature': '(text: Optional[str]) -> Optional[str]', 'occurrence': 1})


def test_behavior_positive_1__0003_strip_think_content() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'strip_think_content', 'is_async': False, 'signature': '(text: Optional[str]) -> Optional[str]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_strip_think_content() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'strip_think_content', 'is_async': False, 'signature': '(text: Optional[str]) -> Optional[str]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_strip_think_content() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'strip_think_content', 'is_async': False, 'signature': '(text: Optional[str]) -> Optional[str]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_strip_think_content() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'strip_think_content', 'is_async': False, 'signature': '(text: Optional[str]) -> Optional[str]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_thinkstreamfilter___init() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ThinkStreamFilter.__init__', {'qualname': 'ThinkStreamFilter.__init__', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1})


def test_behavior_positive_1__0004_thinkstreamfilter___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ThinkStreamFilter.__init__', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_thinkstreamfilter___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ThinkStreamFilter.__init__', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_thinkstreamfilter___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ThinkStreamFilter.__init__', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_thinkstreamfilter___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ThinkStreamFilter.__init__', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_thinkstreamfilter_feed() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ThinkStreamFilter.feed', {'qualname': 'ThinkStreamFilter.feed', 'is_async': False, 'signature': '(self, text: Optional[str]) -> Optional[str]', 'occurrence': 1})


def test_behavior_positive_1__0005_thinkstreamfilter_feed() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ThinkStreamFilter.feed', 'is_async': False, 'signature': '(self, text: Optional[str]) -> Optional[str]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_thinkstreamfilter_feed() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ThinkStreamFilter.feed', 'is_async': False, 'signature': '(self, text: Optional[str]) -> Optional[str]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_thinkstreamfilter_feed() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ThinkStreamFilter.feed', 'is_async': False, 'signature': '(self, text: Optional[str]) -> Optional[str]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_thinkstreamfilter_feed() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ThinkStreamFilter.feed', 'is_async': False, 'signature': '(self, text: Optional[str]) -> Optional[str]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0006_thinkstreamfilter__partial_open_tag_suffix_length() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ThinkStreamFilter._partial_open_tag_suffix_length', {'qualname': 'ThinkStreamFilter._partial_open_tag_suffix_length', 'is_async': False, 'signature': '(self, lowered_buffer: str) -> int', 'occurrence': 1})


def test_behavior_positive_1__0006_thinkstreamfilter__partial_open_tag_suffix_length() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ThinkStreamFilter._partial_open_tag_suffix_length', 'is_async': False, 'signature': '(self, lowered_buffer: str) -> int', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0006_thinkstreamfilter__partial_open_tag_suffix_length() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ThinkStreamFilter._partial_open_tag_suffix_length', 'is_async': False, 'signature': '(self, lowered_buffer: str) -> int', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0006_thinkstreamfilter__partial_open_tag_suffix_length() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ThinkStreamFilter._partial_open_tag_suffix_length', 'is_async': False, 'signature': '(self, lowered_buffer: str) -> int', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0006_thinkstreamfilter__partial_open_tag_suffix_length() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ThinkStreamFilter._partial_open_tag_suffix_length', 'is_async': False, 'signature': '(self, lowered_buffer: str) -> int', 'occurrence': 1}, variant=2)


def test_function_snapshot__0007_parse_message() -> None:
    assert_function_snapshot(SOURCE_FILE, '_parse_message', {'qualname': '_parse_message', 'is_async': False, 'signature': '(message: dict[str, Any]) -> ProviderMessage', 'occurrence': 1})


def test_behavior_positive_1__0007_parse_message() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_parse_message', 'is_async': False, 'signature': '(message: dict[str, Any]) -> ProviderMessage', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0007_parse_message() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_parse_message', 'is_async': False, 'signature': '(message: dict[str, Any]) -> ProviderMessage', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0007_parse_message() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_parse_message', 'is_async': False, 'signature': '(message: dict[str, Any]) -> ProviderMessage', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0007_parse_message() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_parse_message', 'is_async': False, 'signature': '(message: dict[str, Any]) -> ProviderMessage', 'occurrence': 1}, variant=2)


def test_function_snapshot__0008_parse_delta() -> None:
    assert_function_snapshot(SOURCE_FILE, '_parse_delta', {'qualname': '_parse_delta', 'is_async': False, 'signature': '(delta: dict[str, Any]) -> ProviderDelta', 'occurrence': 1})


def test_behavior_positive_1__0008_parse_delta() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_parse_delta', 'is_async': False, 'signature': '(delta: dict[str, Any]) -> ProviderDelta', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0008_parse_delta() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_parse_delta', 'is_async': False, 'signature': '(delta: dict[str, Any]) -> ProviderDelta', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0008_parse_delta() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_parse_delta', 'is_async': False, 'signature': '(delta: dict[str, Any]) -> ProviderDelta', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0008_parse_delta() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_parse_delta', 'is_async': False, 'signature': '(delta: dict[str, Any]) -> ProviderDelta', 'occurrence': 1}, variant=2)


def test_function_snapshot__0009_parse_tool_calls() -> None:
    assert_function_snapshot(SOURCE_FILE, '_parse_tool_calls', {'qualname': '_parse_tool_calls', 'is_async': False, 'signature': '(tool_calls: list[dict[str, Any]]) -> list[ProviderToolCall]', 'occurrence': 1})


def test_behavior_positive_1__0009_parse_tool_calls() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_parse_tool_calls', 'is_async': False, 'signature': '(tool_calls: list[dict[str, Any]]) -> list[ProviderToolCall]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0009_parse_tool_calls() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_parse_tool_calls', 'is_async': False, 'signature': '(tool_calls: list[dict[str, Any]]) -> list[ProviderToolCall]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0009_parse_tool_calls() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_parse_tool_calls', 'is_async': False, 'signature': '(tool_calls: list[dict[str, Any]]) -> list[ProviderToolCall]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0009_parse_tool_calls() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_parse_tool_calls', 'is_async': False, 'signature': '(tool_calls: list[dict[str, Any]]) -> list[ProviderToolCall]', 'occurrence': 1}, variant=2)
