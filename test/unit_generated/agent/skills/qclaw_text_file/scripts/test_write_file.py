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

MODULE_PATH = "src.agent.skills.qclaw-text-file.scripts.write_file"
SOURCE_FILE = "src/agent/skills/qclaw-text-file/scripts/write_file.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['_has_non_ascii', '_detect_existing_encoding', '_infer_encoding', '_detect_platform', '_newline_for_platform', '_detect_existing_newline', '_detect_info', 'main', '_ok', '_error']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': '_has_non_ascii', 'is_async': False, 'signature': '(content: str) -> bool', 'occurrence': 1}, {'qualname': '_detect_existing_encoding', 'is_async': False, 'signature': '(file_path: Path) -> tuple', 'occurrence': 1}, {'qualname': '_infer_encoding', 'is_async': False, 'signature': "(path: Path, target_platform: str, content: str = '') -> str", 'occurrence': 1}, {'qualname': '_detect_platform', 'is_async': False, 'signature': '(arg: str) -> str', 'occurrence': 1}, {'qualname': '_newline_for_platform', 'is_async': False, 'signature': '(arg: str, target_platform: str) -> str', 'occurrence': 1}, {'qualname': '_detect_existing_newline', 'is_async': False, 'signature': '(text: str) -> str', 'occurrence': 1}, {'qualname': '_detect_info', 'is_async': False, 'signature': '() -> dict', 'occurrence': 1}, {'qualname': 'main', 'is_async': False, 'signature': '() -> int', 'occurrence': 1}, {'qualname': '_ok', 'is_async': False, 'signature': '(data: dict) -> None', 'occurrence': 1}, {'qualname': '_error', 'is_async': False, 'signature': '(message: str) -> None', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_has_non_ascii() -> None:
    assert_function_snapshot(SOURCE_FILE, '_has_non_ascii', {'qualname': '_has_non_ascii', 'is_async': False, 'signature': '(content: str) -> bool', 'occurrence': 1})


def test_behavior_positive_1__0001_has_non_ascii() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_has_non_ascii', 'is_async': False, 'signature': '(content: str) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_has_non_ascii() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_has_non_ascii', 'is_async': False, 'signature': '(content: str) -> bool', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_has_non_ascii() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_has_non_ascii', 'is_async': False, 'signature': '(content: str) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_has_non_ascii() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_has_non_ascii', 'is_async': False, 'signature': '(content: str) -> bool', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_detect_existing_encoding() -> None:
    assert_function_snapshot(SOURCE_FILE, '_detect_existing_encoding', {'qualname': '_detect_existing_encoding', 'is_async': False, 'signature': '(file_path: Path) -> tuple', 'occurrence': 1})


def test_behavior_positive_1__0002_detect_existing_encoding() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_detect_existing_encoding', 'is_async': False, 'signature': '(file_path: Path) -> tuple', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_detect_existing_encoding() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_detect_existing_encoding', 'is_async': False, 'signature': '(file_path: Path) -> tuple', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_detect_existing_encoding() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_detect_existing_encoding', 'is_async': False, 'signature': '(file_path: Path) -> tuple', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_detect_existing_encoding() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_detect_existing_encoding', 'is_async': False, 'signature': '(file_path: Path) -> tuple', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_infer_encoding() -> None:
    assert_function_snapshot(SOURCE_FILE, '_infer_encoding', {'qualname': '_infer_encoding', 'is_async': False, 'signature': "(path: Path, target_platform: str, content: str = '') -> str", 'occurrence': 1})


def test_behavior_positive_1__0003_infer_encoding() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_infer_encoding', 'is_async': False, 'signature': "(path: Path, target_platform: str, content: str = '') -> str", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_infer_encoding() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_infer_encoding', 'is_async': False, 'signature': "(path: Path, target_platform: str, content: str = '') -> str", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_infer_encoding() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_infer_encoding', 'is_async': False, 'signature': "(path: Path, target_platform: str, content: str = '') -> str", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_infer_encoding() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_infer_encoding', 'is_async': False, 'signature': "(path: Path, target_platform: str, content: str = '') -> str", 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_detect_platform() -> None:
    assert_function_snapshot(SOURCE_FILE, '_detect_platform', {'qualname': '_detect_platform', 'is_async': False, 'signature': '(arg: str) -> str', 'occurrence': 1})


def test_behavior_positive_1__0004_detect_platform() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_detect_platform', 'is_async': False, 'signature': '(arg: str) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_detect_platform() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_detect_platform', 'is_async': False, 'signature': '(arg: str) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_detect_platform() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_detect_platform', 'is_async': False, 'signature': '(arg: str) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_detect_platform() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_detect_platform', 'is_async': False, 'signature': '(arg: str) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_newline_for_platform() -> None:
    assert_function_snapshot(SOURCE_FILE, '_newline_for_platform', {'qualname': '_newline_for_platform', 'is_async': False, 'signature': '(arg: str, target_platform: str) -> str', 'occurrence': 1})


def test_behavior_positive_1__0005_newline_for_platform() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_newline_for_platform', 'is_async': False, 'signature': '(arg: str, target_platform: str) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_newline_for_platform() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_newline_for_platform', 'is_async': False, 'signature': '(arg: str, target_platform: str) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_newline_for_platform() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_newline_for_platform', 'is_async': False, 'signature': '(arg: str, target_platform: str) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_newline_for_platform() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_newline_for_platform', 'is_async': False, 'signature': '(arg: str, target_platform: str) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0006_detect_existing_newline() -> None:
    assert_function_snapshot(SOURCE_FILE, '_detect_existing_newline', {'qualname': '_detect_existing_newline', 'is_async': False, 'signature': '(text: str) -> str', 'occurrence': 1})


def test_behavior_positive_1__0006_detect_existing_newline() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_detect_existing_newline', 'is_async': False, 'signature': '(text: str) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0006_detect_existing_newline() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_detect_existing_newline', 'is_async': False, 'signature': '(text: str) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0006_detect_existing_newline() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_detect_existing_newline', 'is_async': False, 'signature': '(text: str) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0006_detect_existing_newline() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_detect_existing_newline', 'is_async': False, 'signature': '(text: str) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0007_detect_info() -> None:
    assert_function_snapshot(SOURCE_FILE, '_detect_info', {'qualname': '_detect_info', 'is_async': False, 'signature': '() -> dict', 'occurrence': 1})


def test_behavior_positive_1__0007_detect_info() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_detect_info', 'is_async': False, 'signature': '() -> dict', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0007_detect_info() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_detect_info', 'is_async': False, 'signature': '() -> dict', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0007_detect_info() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_detect_info', 'is_async': False, 'signature': '() -> dict', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0007_detect_info() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_detect_info', 'is_async': False, 'signature': '() -> dict', 'occurrence': 1}, variant=2)


def test_function_snapshot__0008_main() -> None:
    assert_function_snapshot(SOURCE_FILE, 'main', {'qualname': 'main', 'is_async': False, 'signature': '() -> int', 'occurrence': 1})


def test_behavior_positive_1__0008_main() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'main', 'is_async': False, 'signature': '() -> int', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0008_main() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'main', 'is_async': False, 'signature': '() -> int', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0008_main() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'main', 'is_async': False, 'signature': '() -> int', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0008_main() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'main', 'is_async': False, 'signature': '() -> int', 'occurrence': 1}, variant=2)


def test_function_snapshot__0009_ok() -> None:
    assert_function_snapshot(SOURCE_FILE, '_ok', {'qualname': '_ok', 'is_async': False, 'signature': '(data: dict) -> None', 'occurrence': 1})


def test_behavior_positive_1__0009_ok() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_ok', 'is_async': False, 'signature': '(data: dict) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0009_ok() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_ok', 'is_async': False, 'signature': '(data: dict) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0009_ok() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_ok', 'is_async': False, 'signature': '(data: dict) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0009_ok() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_ok', 'is_async': False, 'signature': '(data: dict) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0010_error() -> None:
    assert_function_snapshot(SOURCE_FILE, '_error', {'qualname': '_error', 'is_async': False, 'signature': '(message: str) -> None', 'occurrence': 1})


def test_behavior_positive_1__0010_error() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_error', 'is_async': False, 'signature': '(message: str) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0010_error() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_error', 'is_async': False, 'signature': '(message: str) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0010_error() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_error', 'is_async': False, 'signature': '(message: str) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0010_error() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_error', 'is_async': False, 'signature': '(message: str) -> None', 'occurrence': 1}, variant=2)
