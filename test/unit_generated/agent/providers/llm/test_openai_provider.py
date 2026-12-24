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

MODULE_PATH = "src.agent.providers.llm.openai_provider"
SOURCE_FILE = "src/agent/providers/llm/openai_provider.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['OpenAIProvider']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'OpenAIProvider.chat_completion', 'is_async': False, 'signature': '(self, *, messages: list[dict[str, Any]], stream: bool, tools: Optional[list[dict[str, Any]]] = None, tool_choice: Optional[str] = None, response_format: Optional[dict[str, Any]] = None, timeout: Optional[float] = None, **kwargs: Any) -> Any', 'occurrence': 1}, {'qualname': 'OpenAIProvider._build_url', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, {'qualname': 'OpenAIProvider._build_headers', 'is_async': False, 'signature': '(self) -> dict[str, str]', 'occurrence': 1}, {'qualname': 'OpenAIProvider._post_with_retries', 'is_async': False, 'signature': '(self, *, payload: dict[str, Any], stream: bool, timeout: Optional[float]) -> requests.Response', 'occurrence': 1}, {'qualname': 'OpenAIProvider._sleep_before_retry', 'is_async': False, 'signature': '(self, attempt: int) -> None', 'occurrence': 1}, {'qualname': 'OpenAIProvider._is_retryable_runtime_error', 'is_async': False, 'signature': '(self, exc: RuntimeError) -> bool', 'occurrence': 1}, {'qualname': 'OpenAIProvider._stream_response', 'is_async': False, 'signature': '(self, response: requests.Response) -> Generator[ProviderResponse, None, None]', 'occurrence': 1}, {'qualname': 'OpenAIProvider._response_error_detail', 'is_async': False, 'signature': '(response: requests.Response) -> str', 'occurrence': 1}, {'qualname': 'OpenAIProvider._raise_for_status', 'is_async': False, 'signature': '(cls, response: requests.Response) -> None', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_openaiprovider_chat_completion() -> None:
    assert_function_snapshot(SOURCE_FILE, 'OpenAIProvider.chat_completion', {'qualname': 'OpenAIProvider.chat_completion', 'is_async': False, 'signature': '(self, *, messages: list[dict[str, Any]], stream: bool, tools: Optional[list[dict[str, Any]]] = None, tool_choice: Optional[str] = None, response_format: Optional[dict[str, Any]] = None, timeout: Optional[float] = None, **kwargs: Any) -> Any', 'occurrence': 1})


def test_behavior_positive_1__0001_openaiprovider_chat_completion() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'OpenAIProvider.chat_completion', 'is_async': False, 'signature': '(self, *, messages: list[dict[str, Any]], stream: bool, tools: Optional[list[dict[str, Any]]] = None, tool_choice: Optional[str] = None, response_format: Optional[dict[str, Any]] = None, timeout: Optional[float] = None, **kwargs: Any) -> Any', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_openaiprovider_chat_completion() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'OpenAIProvider.chat_completion', 'is_async': False, 'signature': '(self, *, messages: list[dict[str, Any]], stream: bool, tools: Optional[list[dict[str, Any]]] = None, tool_choice: Optional[str] = None, response_format: Optional[dict[str, Any]] = None, timeout: Optional[float] = None, **kwargs: Any) -> Any', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_openaiprovider_chat_completion() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'OpenAIProvider.chat_completion', 'is_async': False, 'signature': '(self, *, messages: list[dict[str, Any]], stream: bool, tools: Optional[list[dict[str, Any]]] = None, tool_choice: Optional[str] = None, response_format: Optional[dict[str, Any]] = None, timeout: Optional[float] = None, **kwargs: Any) -> Any', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_openaiprovider_chat_completion() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'OpenAIProvider.chat_completion', 'is_async': False, 'signature': '(self, *, messages: list[dict[str, Any]], stream: bool, tools: Optional[list[dict[str, Any]]] = None, tool_choice: Optional[str] = None, response_format: Optional[dict[str, Any]] = None, timeout: Optional[float] = None, **kwargs: Any) -> Any', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_openaiprovider__build_url() -> None:
    assert_function_snapshot(SOURCE_FILE, 'OpenAIProvider._build_url', {'qualname': 'OpenAIProvider._build_url', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1})


def test_behavior_positive_1__0002_openaiprovider__build_url() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'OpenAIProvider._build_url', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_openaiprovider__build_url() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'OpenAIProvider._build_url', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_openaiprovider__build_url() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'OpenAIProvider._build_url', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_openaiprovider__build_url() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'OpenAIProvider._build_url', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_openaiprovider__build_headers() -> None:
    assert_function_snapshot(SOURCE_FILE, 'OpenAIProvider._build_headers', {'qualname': 'OpenAIProvider._build_headers', 'is_async': False, 'signature': '(self) -> dict[str, str]', 'occurrence': 1})


def test_behavior_positive_1__0003_openaiprovider__build_headers() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'OpenAIProvider._build_headers', 'is_async': False, 'signature': '(self) -> dict[str, str]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_openaiprovider__build_headers() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'OpenAIProvider._build_headers', 'is_async': False, 'signature': '(self) -> dict[str, str]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_openaiprovider__build_headers() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'OpenAIProvider._build_headers', 'is_async': False, 'signature': '(self) -> dict[str, str]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_openaiprovider__build_headers() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'OpenAIProvider._build_headers', 'is_async': False, 'signature': '(self) -> dict[str, str]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_openaiprovider__post_with_retries() -> None:
    assert_function_snapshot(SOURCE_FILE, 'OpenAIProvider._post_with_retries', {'qualname': 'OpenAIProvider._post_with_retries', 'is_async': False, 'signature': '(self, *, payload: dict[str, Any], stream: bool, timeout: Optional[float]) -> requests.Response', 'occurrence': 1})


def test_behavior_positive_1__0004_openaiprovider__post_with_retries() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'OpenAIProvider._post_with_retries', 'is_async': False, 'signature': '(self, *, payload: dict[str, Any], stream: bool, timeout: Optional[float]) -> requests.Response', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_openaiprovider__post_with_retries() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'OpenAIProvider._post_with_retries', 'is_async': False, 'signature': '(self, *, payload: dict[str, Any], stream: bool, timeout: Optional[float]) -> requests.Response', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_openaiprovider__post_with_retries() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'OpenAIProvider._post_with_retries', 'is_async': False, 'signature': '(self, *, payload: dict[str, Any], stream: bool, timeout: Optional[float]) -> requests.Response', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_openaiprovider__post_with_retries() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'OpenAIProvider._post_with_retries', 'is_async': False, 'signature': '(self, *, payload: dict[str, Any], stream: bool, timeout: Optional[float]) -> requests.Response', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_openaiprovider__sleep_before_retry() -> None:
    assert_function_snapshot(SOURCE_FILE, 'OpenAIProvider._sleep_before_retry', {'qualname': 'OpenAIProvider._sleep_before_retry', 'is_async': False, 'signature': '(self, attempt: int) -> None', 'occurrence': 1})


def test_behavior_positive_1__0005_openaiprovider__sleep_before_retry() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'OpenAIProvider._sleep_before_retry', 'is_async': False, 'signature': '(self, attempt: int) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_openaiprovider__sleep_before_retry() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'OpenAIProvider._sleep_before_retry', 'is_async': False, 'signature': '(self, attempt: int) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_openaiprovider__sleep_before_retry() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'OpenAIProvider._sleep_before_retry', 'is_async': False, 'signature': '(self, attempt: int) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_openaiprovider__sleep_before_retry() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'OpenAIProvider._sleep_before_retry', 'is_async': False, 'signature': '(self, attempt: int) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0006_openaiprovider__is_retryable_runtime_error() -> None:
    assert_function_snapshot(SOURCE_FILE, 'OpenAIProvider._is_retryable_runtime_error', {'qualname': 'OpenAIProvider._is_retryable_runtime_error', 'is_async': False, 'signature': '(self, exc: RuntimeError) -> bool', 'occurrence': 1})


def test_behavior_positive_1__0006_openaiprovider__is_retryable_runtime_error() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'OpenAIProvider._is_retryable_runtime_error', 'is_async': False, 'signature': '(self, exc: RuntimeError) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0006_openaiprovider__is_retryable_runtime_error() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'OpenAIProvider._is_retryable_runtime_error', 'is_async': False, 'signature': '(self, exc: RuntimeError) -> bool', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0006_openaiprovider__is_retryable_runtime_error() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'OpenAIProvider._is_retryable_runtime_error', 'is_async': False, 'signature': '(self, exc: RuntimeError) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0006_openaiprovider__is_retryable_runtime_error() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'OpenAIProvider._is_retryable_runtime_error', 'is_async': False, 'signature': '(self, exc: RuntimeError) -> bool', 'occurrence': 1}, variant=2)


def test_function_snapshot__0007_openaiprovider__stream_response() -> None:
    assert_function_snapshot(SOURCE_FILE, 'OpenAIProvider._stream_response', {'qualname': 'OpenAIProvider._stream_response', 'is_async': False, 'signature': '(self, response: requests.Response) -> Generator[ProviderResponse, None, None]', 'occurrence': 1})


def test_behavior_positive_1__0007_openaiprovider__stream_response() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'OpenAIProvider._stream_response', 'is_async': False, 'signature': '(self, response: requests.Response) -> Generator[ProviderResponse, None, None]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0007_openaiprovider__stream_response() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'OpenAIProvider._stream_response', 'is_async': False, 'signature': '(self, response: requests.Response) -> Generator[ProviderResponse, None, None]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0007_openaiprovider__stream_response() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'OpenAIProvider._stream_response', 'is_async': False, 'signature': '(self, response: requests.Response) -> Generator[ProviderResponse, None, None]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0007_openaiprovider__stream_response() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'OpenAIProvider._stream_response', 'is_async': False, 'signature': '(self, response: requests.Response) -> Generator[ProviderResponse, None, None]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0008_openaiprovider__response_error_detail() -> None:
    assert_function_snapshot(SOURCE_FILE, 'OpenAIProvider._response_error_detail', {'qualname': 'OpenAIProvider._response_error_detail', 'is_async': False, 'signature': '(response: requests.Response) -> str', 'occurrence': 1})


def test_behavior_positive_1__0008_openaiprovider__response_error_detail() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'OpenAIProvider._response_error_detail', 'is_async': False, 'signature': '(response: requests.Response) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0008_openaiprovider__response_error_detail() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'OpenAIProvider._response_error_detail', 'is_async': False, 'signature': '(response: requests.Response) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0008_openaiprovider__response_error_detail() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'OpenAIProvider._response_error_detail', 'is_async': False, 'signature': '(response: requests.Response) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0008_openaiprovider__response_error_detail() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'OpenAIProvider._response_error_detail', 'is_async': False, 'signature': '(response: requests.Response) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0009_openaiprovider__raise_for_status() -> None:
    assert_function_snapshot(SOURCE_FILE, 'OpenAIProvider._raise_for_status', {'qualname': 'OpenAIProvider._raise_for_status', 'is_async': False, 'signature': '(cls, response: requests.Response) -> None', 'occurrence': 1})


def test_behavior_positive_1__0009_openaiprovider__raise_for_status() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'OpenAIProvider._raise_for_status', 'is_async': False, 'signature': '(cls, response: requests.Response) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0009_openaiprovider__raise_for_status() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'OpenAIProvider._raise_for_status', 'is_async': False, 'signature': '(cls, response: requests.Response) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0009_openaiprovider__raise_for_status() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'OpenAIProvider._raise_for_status', 'is_async': False, 'signature': '(cls, response: requests.Response) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0009_openaiprovider__raise_for_status() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'OpenAIProvider._raise_for_status', 'is_async': False, 'signature': '(cls, response: requests.Response) -> None', 'occurrence': 1}, variant=2)
