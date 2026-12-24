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

MODULE_PATH = "src.apps.base_app"
SOURCE_FILE = "src/apps/base_app.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['BaseApp']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'BaseApp.__init__', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'BaseApp.__del__', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'BaseApp._get_asr_client', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'BaseApp._get_tts_client', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'BaseApp._release_asr_client', 'is_async': False, 'signature': '(self, client)', 'occurrence': 1}, {'qualname': 'BaseApp._release_tts_client', 'is_async': False, 'signature': '(self, client)', 'occurrence': 1}, {'qualname': 'BaseApp.on_asr_message', 'is_async': False, 'signature': '(self, message)', 'occurrence': 1}, {'qualname': 'BaseApp.on_tts_message', 'is_async': False, 'signature': '(self, message)', 'occurrence': 1}, {'qualname': 'BaseApp.run', 'is_async': True, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'BaseApp.stop', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'BaseApp.close', 'is_async': False, 'signature': '(self)', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_baseapp___init() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseApp.__init__', {'qualname': 'BaseApp.__init__', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0001_baseapp___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseApp.__init__', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_baseapp___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseApp.__init__', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_baseapp___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseApp.__init__', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_baseapp___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseApp.__init__', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_baseapp___del() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseApp.__del__', {'qualname': 'BaseApp.__del__', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0002_baseapp___del() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseApp.__del__', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_baseapp___del() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseApp.__del__', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_baseapp___del() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseApp.__del__', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_baseapp___del() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseApp.__del__', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_baseapp__get_asr_client() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseApp._get_asr_client', {'qualname': 'BaseApp._get_asr_client', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0003_baseapp__get_asr_client() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseApp._get_asr_client', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_baseapp__get_asr_client() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseApp._get_asr_client', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_baseapp__get_asr_client() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseApp._get_asr_client', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_baseapp__get_asr_client() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseApp._get_asr_client', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_baseapp__get_tts_client() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseApp._get_tts_client', {'qualname': 'BaseApp._get_tts_client', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0004_baseapp__get_tts_client() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseApp._get_tts_client', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_baseapp__get_tts_client() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseApp._get_tts_client', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_baseapp__get_tts_client() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseApp._get_tts_client', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_baseapp__get_tts_client() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseApp._get_tts_client', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_baseapp__release_asr_client() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseApp._release_asr_client', {'qualname': 'BaseApp._release_asr_client', 'is_async': False, 'signature': '(self, client)', 'occurrence': 1})


def test_behavior_positive_1__0005_baseapp__release_asr_client() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseApp._release_asr_client', 'is_async': False, 'signature': '(self, client)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_baseapp__release_asr_client() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseApp._release_asr_client', 'is_async': False, 'signature': '(self, client)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_baseapp__release_asr_client() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseApp._release_asr_client', 'is_async': False, 'signature': '(self, client)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_baseapp__release_asr_client() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseApp._release_asr_client', 'is_async': False, 'signature': '(self, client)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0006_baseapp__release_tts_client() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseApp._release_tts_client', {'qualname': 'BaseApp._release_tts_client', 'is_async': False, 'signature': '(self, client)', 'occurrence': 1})


def test_behavior_positive_1__0006_baseapp__release_tts_client() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseApp._release_tts_client', 'is_async': False, 'signature': '(self, client)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0006_baseapp__release_tts_client() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseApp._release_tts_client', 'is_async': False, 'signature': '(self, client)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0006_baseapp__release_tts_client() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseApp._release_tts_client', 'is_async': False, 'signature': '(self, client)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0006_baseapp__release_tts_client() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseApp._release_tts_client', 'is_async': False, 'signature': '(self, client)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0007_baseapp_on_asr_message() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseApp.on_asr_message', {'qualname': 'BaseApp.on_asr_message', 'is_async': False, 'signature': '(self, message)', 'occurrence': 1})


def test_behavior_positive_1__0007_baseapp_on_asr_message() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseApp.on_asr_message', 'is_async': False, 'signature': '(self, message)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0007_baseapp_on_asr_message() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseApp.on_asr_message', 'is_async': False, 'signature': '(self, message)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0007_baseapp_on_asr_message() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseApp.on_asr_message', 'is_async': False, 'signature': '(self, message)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0007_baseapp_on_asr_message() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseApp.on_asr_message', 'is_async': False, 'signature': '(self, message)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0008_baseapp_on_tts_message() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseApp.on_tts_message', {'qualname': 'BaseApp.on_tts_message', 'is_async': False, 'signature': '(self, message)', 'occurrence': 1})


def test_behavior_positive_1__0008_baseapp_on_tts_message() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseApp.on_tts_message', 'is_async': False, 'signature': '(self, message)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0008_baseapp_on_tts_message() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseApp.on_tts_message', 'is_async': False, 'signature': '(self, message)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0008_baseapp_on_tts_message() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseApp.on_tts_message', 'is_async': False, 'signature': '(self, message)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0008_baseapp_on_tts_message() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseApp.on_tts_message', 'is_async': False, 'signature': '(self, message)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0009_baseapp_run() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseApp.run', {'qualname': 'BaseApp.run', 'is_async': True, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0009_baseapp_run() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseApp.run', 'is_async': True, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0009_baseapp_run() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseApp.run', 'is_async': True, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0009_baseapp_run() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseApp.run', 'is_async': True, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0009_baseapp_run() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseApp.run', 'is_async': True, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0010_baseapp_stop() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseApp.stop', {'qualname': 'BaseApp.stop', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0010_baseapp_stop() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseApp.stop', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0010_baseapp_stop() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseApp.stop', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0010_baseapp_stop() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseApp.stop', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0010_baseapp_stop() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseApp.stop', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0011_baseapp_close() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseApp.close', {'qualname': 'BaseApp.close', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0011_baseapp_close() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseApp.close', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0011_baseapp_close() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseApp.close', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0011_baseapp_close() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseApp.close', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0011_baseapp_close() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseApp.close', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)
