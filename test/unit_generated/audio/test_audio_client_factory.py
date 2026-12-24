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

MODULE_PATH = "src.audio.audio_client_factory"
SOURCE_FILE = "src/audio/audio_client_factory.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['_get_asr_client_class', '_init_asr_pool', '_get_tts_client_class', '_init_tts_pool', 'signal_handler', 'AudioClientFactory']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': '_get_asr_client_class', 'is_async': False, 'signature': '()', 'occurrence': 1}, {'qualname': '_init_asr_pool', 'is_async': False, 'signature': '()', 'occurrence': 1}, {'qualname': '_get_tts_client_class', 'is_async': False, 'signature': '()', 'occurrence': 1}, {'qualname': '_init_tts_pool', 'is_async': False, 'signature': '()', 'occurrence': 1}, {'qualname': 'signal_handler', 'is_async': False, 'signature': '(sig, frame)', 'occurrence': 1}, {'qualname': 'AudioClientFactory.load_asr_client', 'is_async': False, 'signature': '(cls, asr_callback = None)', 'occurrence': 1}, {'qualname': 'AudioClientFactory.release_asr_client', 'is_async': False, 'signature': '(cls, client)', 'occurrence': 1}, {'qualname': 'AudioClientFactory.load_tts_client', 'is_async': False, 'signature': '(cls, tts_callback = None)', 'occurrence': 1}, {'qualname': 'AudioClientFactory.release_tts_client', 'is_async': False, 'signature': '(cls, client)', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_get_asr_client_class() -> None:
    assert_function_snapshot(SOURCE_FILE, '_get_asr_client_class', {'qualname': '_get_asr_client_class', 'is_async': False, 'signature': '()', 'occurrence': 1})


def test_behavior_positive_1__0001_get_asr_client_class() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_get_asr_client_class', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_get_asr_client_class() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_get_asr_client_class', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_get_asr_client_class() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_get_asr_client_class', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_get_asr_client_class() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_get_asr_client_class', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_init_asr_pool() -> None:
    assert_function_snapshot(SOURCE_FILE, '_init_asr_pool', {'qualname': '_init_asr_pool', 'is_async': False, 'signature': '()', 'occurrence': 1})


def test_behavior_positive_1__0002_init_asr_pool() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_init_asr_pool', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_init_asr_pool() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_init_asr_pool', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_init_asr_pool() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_init_asr_pool', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_init_asr_pool() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_init_asr_pool', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_get_tts_client_class() -> None:
    assert_function_snapshot(SOURCE_FILE, '_get_tts_client_class', {'qualname': '_get_tts_client_class', 'is_async': False, 'signature': '()', 'occurrence': 1})


def test_behavior_positive_1__0003_get_tts_client_class() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_get_tts_client_class', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_get_tts_client_class() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_get_tts_client_class', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_get_tts_client_class() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_get_tts_client_class', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_get_tts_client_class() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_get_tts_client_class', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_init_tts_pool() -> None:
    assert_function_snapshot(SOURCE_FILE, '_init_tts_pool', {'qualname': '_init_tts_pool', 'is_async': False, 'signature': '()', 'occurrence': 1})


def test_behavior_positive_1__0004_init_tts_pool() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_init_tts_pool', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_init_tts_pool() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_init_tts_pool', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_init_tts_pool() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_init_tts_pool', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_init_tts_pool() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_init_tts_pool', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_signal_handler() -> None:
    assert_function_snapshot(SOURCE_FILE, 'signal_handler', {'qualname': 'signal_handler', 'is_async': False, 'signature': '(sig, frame)', 'occurrence': 1})


def test_behavior_positive_1__0005_signal_handler() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'signal_handler', 'is_async': False, 'signature': '(sig, frame)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_signal_handler() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'signal_handler', 'is_async': False, 'signature': '(sig, frame)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_signal_handler() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'signal_handler', 'is_async': False, 'signature': '(sig, frame)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_signal_handler() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'signal_handler', 'is_async': False, 'signature': '(sig, frame)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0006_audioclientfactory_load_asr_client() -> None:
    assert_function_snapshot(SOURCE_FILE, 'AudioClientFactory.load_asr_client', {'qualname': 'AudioClientFactory.load_asr_client', 'is_async': False, 'signature': '(cls, asr_callback = None)', 'occurrence': 1})


def test_behavior_positive_1__0006_audioclientfactory_load_asr_client() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AudioClientFactory.load_asr_client', 'is_async': False, 'signature': '(cls, asr_callback = None)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0006_audioclientfactory_load_asr_client() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AudioClientFactory.load_asr_client', 'is_async': False, 'signature': '(cls, asr_callback = None)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0006_audioclientfactory_load_asr_client() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AudioClientFactory.load_asr_client', 'is_async': False, 'signature': '(cls, asr_callback = None)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0006_audioclientfactory_load_asr_client() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AudioClientFactory.load_asr_client', 'is_async': False, 'signature': '(cls, asr_callback = None)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0007_audioclientfactory_release_asr_client() -> None:
    assert_function_snapshot(SOURCE_FILE, 'AudioClientFactory.release_asr_client', {'qualname': 'AudioClientFactory.release_asr_client', 'is_async': False, 'signature': '(cls, client)', 'occurrence': 1})


def test_behavior_positive_1__0007_audioclientfactory_release_asr_client() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AudioClientFactory.release_asr_client', 'is_async': False, 'signature': '(cls, client)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0007_audioclientfactory_release_asr_client() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AudioClientFactory.release_asr_client', 'is_async': False, 'signature': '(cls, client)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0007_audioclientfactory_release_asr_client() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AudioClientFactory.release_asr_client', 'is_async': False, 'signature': '(cls, client)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0007_audioclientfactory_release_asr_client() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AudioClientFactory.release_asr_client', 'is_async': False, 'signature': '(cls, client)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0008_audioclientfactory_load_tts_client() -> None:
    assert_function_snapshot(SOURCE_FILE, 'AudioClientFactory.load_tts_client', {'qualname': 'AudioClientFactory.load_tts_client', 'is_async': False, 'signature': '(cls, tts_callback = None)', 'occurrence': 1})


def test_behavior_positive_1__0008_audioclientfactory_load_tts_client() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AudioClientFactory.load_tts_client', 'is_async': False, 'signature': '(cls, tts_callback = None)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0008_audioclientfactory_load_tts_client() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AudioClientFactory.load_tts_client', 'is_async': False, 'signature': '(cls, tts_callback = None)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0008_audioclientfactory_load_tts_client() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AudioClientFactory.load_tts_client', 'is_async': False, 'signature': '(cls, tts_callback = None)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0008_audioclientfactory_load_tts_client() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AudioClientFactory.load_tts_client', 'is_async': False, 'signature': '(cls, tts_callback = None)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0009_audioclientfactory_release_tts_client() -> None:
    assert_function_snapshot(SOURCE_FILE, 'AudioClientFactory.release_tts_client', {'qualname': 'AudioClientFactory.release_tts_client', 'is_async': False, 'signature': '(cls, client)', 'occurrence': 1})


def test_behavior_positive_1__0009_audioclientfactory_release_tts_client() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AudioClientFactory.release_tts_client', 'is_async': False, 'signature': '(cls, client)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0009_audioclientfactory_release_tts_client() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AudioClientFactory.release_tts_client', 'is_async': False, 'signature': '(cls, client)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0009_audioclientfactory_release_tts_client() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AudioClientFactory.release_tts_client', 'is_async': False, 'signature': '(cls, client)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0009_audioclientfactory_release_tts_client() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AudioClientFactory.release_tts_client', 'is_async': False, 'signature': '(cls, client)', 'occurrence': 1}, variant=2)
