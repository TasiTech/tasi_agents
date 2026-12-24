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

MODULE_PATH = "src.api.chat_api.interact_api.interact_chat_api"
SOURCE_FILE = "src/api/chat_api/interact_api/interact_chat_api.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['_get_app_instance', '_chat_with_app', 'interact_chat_api']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': '_get_app_instance', 'is_async': False, 'signature': '(req: AppRequestMessage)', 'occurrence': 1}, {'qualname': '_chat_with_app', 'is_async': False, 'signature': '(req: AppRequestMessage)', 'occurrence': 1}, {'qualname': 'interact_chat_api', 'is_async': True, 'signature': '(req: AppRequestMessage)', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_get_app_instance() -> None:
    assert_function_snapshot(SOURCE_FILE, '_get_app_instance', {'qualname': '_get_app_instance', 'is_async': False, 'signature': '(req: AppRequestMessage)', 'occurrence': 1})


def test_behavior_positive_1__0001_get_app_instance() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_get_app_instance', 'is_async': False, 'signature': '(req: AppRequestMessage)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_get_app_instance() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_get_app_instance', 'is_async': False, 'signature': '(req: AppRequestMessage)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_get_app_instance() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_get_app_instance', 'is_async': False, 'signature': '(req: AppRequestMessage)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_get_app_instance() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_get_app_instance', 'is_async': False, 'signature': '(req: AppRequestMessage)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_chat_with_app() -> None:
    assert_function_snapshot(SOURCE_FILE, '_chat_with_app', {'qualname': '_chat_with_app', 'is_async': False, 'signature': '(req: AppRequestMessage)', 'occurrence': 1})


def test_behavior_positive_1__0002_chat_with_app() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_chat_with_app', 'is_async': False, 'signature': '(req: AppRequestMessage)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_chat_with_app() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_chat_with_app', 'is_async': False, 'signature': '(req: AppRequestMessage)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_chat_with_app() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_chat_with_app', 'is_async': False, 'signature': '(req: AppRequestMessage)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_chat_with_app() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_chat_with_app', 'is_async': False, 'signature': '(req: AppRequestMessage)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_interact_chat_api() -> None:
    assert_function_snapshot(SOURCE_FILE, 'interact_chat_api', {'qualname': 'interact_chat_api', 'is_async': True, 'signature': '(req: AppRequestMessage)', 'occurrence': 1})


def test_behavior_positive_1__0003_interact_chat_api() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'interact_chat_api', 'is_async': True, 'signature': '(req: AppRequestMessage)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_interact_chat_api() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'interact_chat_api', 'is_async': True, 'signature': '(req: AppRequestMessage)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_interact_chat_api() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'interact_chat_api', 'is_async': True, 'signature': '(req: AppRequestMessage)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_interact_chat_api() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'interact_chat_api', 'is_async': True, 'signature': '(req: AppRequestMessage)', 'occurrence': 1}, variant=2)
