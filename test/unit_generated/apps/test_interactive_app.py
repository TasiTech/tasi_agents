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

MODULE_PATH = "src.apps.interactive_app"
SOURCE_FILE = "src/apps/interactive_app.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['InteractiveApp']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'InteractiveApp.__init__', 'is_async': False, 'signature': '(self, req: AppRequestMessage = None)', 'occurrence': 1}, {'qualname': 'InteractiveApp._chunk_log_summary', 'is_async': False, 'signature': '(chunk_message)', 'occurrence': 1}, {'qualname': 'InteractiveApp.run', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'InteractiveApp.close', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'InteractiveApp.on_asr_message', 'is_async': False, 'signature': '(self, message)', 'occurrence': 1}, {'qualname': 'InteractiveApp.on_tts_message', 'is_async': False, 'signature': '(self, message)', 'occurrence': 1}, {'qualname': 'InteractiveApp._enqueue_error_response', 'is_async': False, 'signature': '(self, error: Exception)', 'occurrence': 1}, {'qualname': 'InteractiveApp.generate', 'is_async': False, 'signature': '(self, query)', 'occurrence': 1}, {'qualname': 'InteractiveApp.listen', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'InteractiveApp.response', 'is_async': False, 'signature': '(self)', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_interactiveapp___init() -> None:
    assert_function_snapshot(SOURCE_FILE, 'InteractiveApp.__init__', {'qualname': 'InteractiveApp.__init__', 'is_async': False, 'signature': '(self, req: AppRequestMessage = None)', 'occurrence': 1})


def test_behavior_positive_1__0001_interactiveapp___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'InteractiveApp.__init__', 'is_async': False, 'signature': '(self, req: AppRequestMessage = None)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_interactiveapp___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'InteractiveApp.__init__', 'is_async': False, 'signature': '(self, req: AppRequestMessage = None)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_interactiveapp___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'InteractiveApp.__init__', 'is_async': False, 'signature': '(self, req: AppRequestMessage = None)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_interactiveapp___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'InteractiveApp.__init__', 'is_async': False, 'signature': '(self, req: AppRequestMessage = None)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_interactiveapp__chunk_log_summary() -> None:
    assert_function_snapshot(SOURCE_FILE, 'InteractiveApp._chunk_log_summary', {'qualname': 'InteractiveApp._chunk_log_summary', 'is_async': False, 'signature': '(chunk_message)', 'occurrence': 1})


def test_behavior_positive_1__0002_interactiveapp__chunk_log_summary() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'InteractiveApp._chunk_log_summary', 'is_async': False, 'signature': '(chunk_message)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_interactiveapp__chunk_log_summary() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'InteractiveApp._chunk_log_summary', 'is_async': False, 'signature': '(chunk_message)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_interactiveapp__chunk_log_summary() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'InteractiveApp._chunk_log_summary', 'is_async': False, 'signature': '(chunk_message)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_interactiveapp__chunk_log_summary() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'InteractiveApp._chunk_log_summary', 'is_async': False, 'signature': '(chunk_message)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_interactiveapp_run() -> None:
    assert_function_snapshot(SOURCE_FILE, 'InteractiveApp.run', {'qualname': 'InteractiveApp.run', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0003_interactiveapp_run() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'InteractiveApp.run', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_interactiveapp_run() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'InteractiveApp.run', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_interactiveapp_run() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'InteractiveApp.run', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_interactiveapp_run() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'InteractiveApp.run', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_interactiveapp_close() -> None:
    assert_function_snapshot(SOURCE_FILE, 'InteractiveApp.close', {'qualname': 'InteractiveApp.close', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0004_interactiveapp_close() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'InteractiveApp.close', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_interactiveapp_close() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'InteractiveApp.close', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_interactiveapp_close() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'InteractiveApp.close', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_interactiveapp_close() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'InteractiveApp.close', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_interactiveapp_on_asr_message() -> None:
    assert_function_snapshot(SOURCE_FILE, 'InteractiveApp.on_asr_message', {'qualname': 'InteractiveApp.on_asr_message', 'is_async': False, 'signature': '(self, message)', 'occurrence': 1})


def test_behavior_positive_1__0005_interactiveapp_on_asr_message() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'InteractiveApp.on_asr_message', 'is_async': False, 'signature': '(self, message)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_interactiveapp_on_asr_message() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'InteractiveApp.on_asr_message', 'is_async': False, 'signature': '(self, message)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_interactiveapp_on_asr_message() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'InteractiveApp.on_asr_message', 'is_async': False, 'signature': '(self, message)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_interactiveapp_on_asr_message() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'InteractiveApp.on_asr_message', 'is_async': False, 'signature': '(self, message)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0006_interactiveapp_on_tts_message() -> None:
    assert_function_snapshot(SOURCE_FILE, 'InteractiveApp.on_tts_message', {'qualname': 'InteractiveApp.on_tts_message', 'is_async': False, 'signature': '(self, message)', 'occurrence': 1})


def test_behavior_positive_1__0006_interactiveapp_on_tts_message() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'InteractiveApp.on_tts_message', 'is_async': False, 'signature': '(self, message)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0006_interactiveapp_on_tts_message() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'InteractiveApp.on_tts_message', 'is_async': False, 'signature': '(self, message)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0006_interactiveapp_on_tts_message() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'InteractiveApp.on_tts_message', 'is_async': False, 'signature': '(self, message)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0006_interactiveapp_on_tts_message() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'InteractiveApp.on_tts_message', 'is_async': False, 'signature': '(self, message)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0007_interactiveapp__enqueue_error_response() -> None:
    assert_function_snapshot(SOURCE_FILE, 'InteractiveApp._enqueue_error_response', {'qualname': 'InteractiveApp._enqueue_error_response', 'is_async': False, 'signature': '(self, error: Exception)', 'occurrence': 1})


def test_behavior_positive_1__0007_interactiveapp__enqueue_error_response() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'InteractiveApp._enqueue_error_response', 'is_async': False, 'signature': '(self, error: Exception)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0007_interactiveapp__enqueue_error_response() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'InteractiveApp._enqueue_error_response', 'is_async': False, 'signature': '(self, error: Exception)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0007_interactiveapp__enqueue_error_response() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'InteractiveApp._enqueue_error_response', 'is_async': False, 'signature': '(self, error: Exception)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0007_interactiveapp__enqueue_error_response() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'InteractiveApp._enqueue_error_response', 'is_async': False, 'signature': '(self, error: Exception)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0008_interactiveapp_generate() -> None:
    assert_function_snapshot(SOURCE_FILE, 'InteractiveApp.generate', {'qualname': 'InteractiveApp.generate', 'is_async': False, 'signature': '(self, query)', 'occurrence': 1})


def test_behavior_positive_1__0008_interactiveapp_generate() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'InteractiveApp.generate', 'is_async': False, 'signature': '(self, query)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0008_interactiveapp_generate() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'InteractiveApp.generate', 'is_async': False, 'signature': '(self, query)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0008_interactiveapp_generate() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'InteractiveApp.generate', 'is_async': False, 'signature': '(self, query)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0008_interactiveapp_generate() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'InteractiveApp.generate', 'is_async': False, 'signature': '(self, query)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0009_interactiveapp_listen() -> None:
    assert_function_snapshot(SOURCE_FILE, 'InteractiveApp.listen', {'qualname': 'InteractiveApp.listen', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0009_interactiveapp_listen() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'InteractiveApp.listen', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0009_interactiveapp_listen() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'InteractiveApp.listen', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0009_interactiveapp_listen() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'InteractiveApp.listen', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0009_interactiveapp_listen() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'InteractiveApp.listen', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0010_interactiveapp_response() -> None:
    assert_function_snapshot(SOURCE_FILE, 'InteractiveApp.response', {'qualname': 'InteractiveApp.response', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0010_interactiveapp_response() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'InteractiveApp.response', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0010_interactiveapp_response() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'InteractiveApp.response', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0010_interactiveapp_response() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'InteractiveApp.response', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0010_interactiveapp_response() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'InteractiveApp.response', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)
