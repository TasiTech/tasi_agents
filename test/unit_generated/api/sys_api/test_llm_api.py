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

MODULE_PATH = "src.api.sys_api.llm_api"
SOURCE_FILE = "src/api/sys_api/llm_api.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['GetLlmsResponse', 'UpdateLlmsRequest', 'sanitize_llm_configs', 'get_llms_api', 'update_llm_configs_api']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'sanitize_llm_configs', 'is_async': False, 'signature': '(llms: Dict[str, Any]) -> Dict[str, Any]', 'occurrence': 1}, {'qualname': 'get_llms_api', 'is_async': True, 'signature': '(user_id: Optional[str] = None)', 'occurrence': 1}, {'qualname': 'update_llm_configs_api', 'is_async': True, 'signature': "(req: Annotated[UpdateLlmsRequest, 'UpdateLlmsRequest description'])", 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_sanitize_llm_configs() -> None:
    assert_function_snapshot(SOURCE_FILE, 'sanitize_llm_configs', {'qualname': 'sanitize_llm_configs', 'is_async': False, 'signature': '(llms: Dict[str, Any]) -> Dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0001_sanitize_llm_configs() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'sanitize_llm_configs', 'is_async': False, 'signature': '(llms: Dict[str, Any]) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_sanitize_llm_configs() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'sanitize_llm_configs', 'is_async': False, 'signature': '(llms: Dict[str, Any]) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_sanitize_llm_configs() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'sanitize_llm_configs', 'is_async': False, 'signature': '(llms: Dict[str, Any]) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_sanitize_llm_configs() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'sanitize_llm_configs', 'is_async': False, 'signature': '(llms: Dict[str, Any]) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_get_llms_api() -> None:
    assert_function_snapshot(SOURCE_FILE, 'get_llms_api', {'qualname': 'get_llms_api', 'is_async': True, 'signature': '(user_id: Optional[str] = None)', 'occurrence': 1})


def test_behavior_positive_1__0002_get_llms_api() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_llms_api', 'is_async': True, 'signature': '(user_id: Optional[str] = None)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_get_llms_api() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_llms_api', 'is_async': True, 'signature': '(user_id: Optional[str] = None)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_get_llms_api() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_llms_api', 'is_async': True, 'signature': '(user_id: Optional[str] = None)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_get_llms_api() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_llms_api', 'is_async': True, 'signature': '(user_id: Optional[str] = None)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_update_llm_configs_api() -> None:
    assert_function_snapshot(SOURCE_FILE, 'update_llm_configs_api', {'qualname': 'update_llm_configs_api', 'is_async': True, 'signature': "(req: Annotated[UpdateLlmsRequest, 'UpdateLlmsRequest description'])", 'occurrence': 1})


def test_behavior_positive_1__0003_update_llm_configs_api() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'update_llm_configs_api', 'is_async': True, 'signature': "(req: Annotated[UpdateLlmsRequest, 'UpdateLlmsRequest description'])", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_update_llm_configs_api() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'update_llm_configs_api', 'is_async': True, 'signature': "(req: Annotated[UpdateLlmsRequest, 'UpdateLlmsRequest description'])", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_update_llm_configs_api() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'update_llm_configs_api', 'is_async': True, 'signature': "(req: Annotated[UpdateLlmsRequest, 'UpdateLlmsRequest description'])", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_update_llm_configs_api() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'update_llm_configs_api', 'is_async': True, 'signature': "(req: Annotated[UpdateLlmsRequest, 'UpdateLlmsRequest description'])", 'occurrence': 1}, variant=2)
