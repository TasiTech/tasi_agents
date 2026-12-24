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

MODULE_PATH = "src.common.log"
SOURCE_FILE = "src/common/log.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['WinSafeTimedRotatingFileHandler', 'SafeConsoleStreamHandler', 'config_logger', 'apply_runtime_log_config']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'WinSafeTimedRotatingFileHandler.doRollover', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'SafeConsoleStreamHandler.emit', 'is_async': False, 'signature': '(self, record)', 'occurrence': 1}, {'qualname': 'config_logger', 'is_async': False, 'signature': '(log_dir, log_level, name)', 'occurrence': 1}, {'qualname': 'apply_runtime_log_config', 'is_async': False, 'signature': '(config = None)', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_winsafetimedrotatingfilehandler_dorollover() -> None:
    assert_function_snapshot(SOURCE_FILE, 'WinSafeTimedRotatingFileHandler.doRollover', {'qualname': 'WinSafeTimedRotatingFileHandler.doRollover', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0001_winsafetimedrotatingfilehandler_dorollover() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'WinSafeTimedRotatingFileHandler.doRollover', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_winsafetimedrotatingfilehandler_dorollover() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'WinSafeTimedRotatingFileHandler.doRollover', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_winsafetimedrotatingfilehandler_dorollover() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'WinSafeTimedRotatingFileHandler.doRollover', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_winsafetimedrotatingfilehandler_dorollover() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'WinSafeTimedRotatingFileHandler.doRollover', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_safeconsolestreamhandler_emit() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SafeConsoleStreamHandler.emit', {'qualname': 'SafeConsoleStreamHandler.emit', 'is_async': False, 'signature': '(self, record)', 'occurrence': 1})


def test_behavior_positive_1__0002_safeconsolestreamhandler_emit() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SafeConsoleStreamHandler.emit', 'is_async': False, 'signature': '(self, record)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_safeconsolestreamhandler_emit() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SafeConsoleStreamHandler.emit', 'is_async': False, 'signature': '(self, record)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_safeconsolestreamhandler_emit() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SafeConsoleStreamHandler.emit', 'is_async': False, 'signature': '(self, record)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_safeconsolestreamhandler_emit() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SafeConsoleStreamHandler.emit', 'is_async': False, 'signature': '(self, record)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_config_logger() -> None:
    assert_function_snapshot(SOURCE_FILE, 'config_logger', {'qualname': 'config_logger', 'is_async': False, 'signature': '(log_dir, log_level, name)', 'occurrence': 1})


def test_behavior_positive_1__0003_config_logger() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'config_logger', 'is_async': False, 'signature': '(log_dir, log_level, name)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_config_logger() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'config_logger', 'is_async': False, 'signature': '(log_dir, log_level, name)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_config_logger() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'config_logger', 'is_async': False, 'signature': '(log_dir, log_level, name)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_config_logger() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'config_logger', 'is_async': False, 'signature': '(log_dir, log_level, name)', 'occurrence': 1}, variant=2)
