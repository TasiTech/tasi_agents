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

MODULE_PATH = "src.agent.skills.solution-doc-generator.scripts.solution_utils"
SOURCE_FILE = "src/agent/skills/solution-doc-generator/scripts/solution_utils.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['load_payload', 'save_payload', 'iter_image_slots', 'resolve_image_path', 'build_image_credit']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'load_payload', 'is_async': False, 'signature': '(path: Path) -> dict', 'occurrence': 1}, {'qualname': 'save_payload', 'is_async': False, 'signature': '(path: Path, payload: dict) -> None', 'occurrence': 1}, {'qualname': 'iter_image_slots', 'is_async': False, 'signature': '(payload: dict)', 'occurrence': 1}, {'qualname': 'resolve_image_path', 'is_async': False, 'signature': '(base_dir: Path, image: dict) -> Path | None', 'occurrence': 1}, {'qualname': 'build_image_credit', 'is_async': False, 'signature': '(image: dict) -> str', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_load_payload() -> None:
    assert_function_snapshot(SOURCE_FILE, 'load_payload', {'qualname': 'load_payload', 'is_async': False, 'signature': '(path: Path) -> dict', 'occurrence': 1})


def test_behavior_positive_1__0001_load_payload() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'load_payload', 'is_async': False, 'signature': '(path: Path) -> dict', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_load_payload() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'load_payload', 'is_async': False, 'signature': '(path: Path) -> dict', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_load_payload() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'load_payload', 'is_async': False, 'signature': '(path: Path) -> dict', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_load_payload() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'load_payload', 'is_async': False, 'signature': '(path: Path) -> dict', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_save_payload() -> None:
    assert_function_snapshot(SOURCE_FILE, 'save_payload', {'qualname': 'save_payload', 'is_async': False, 'signature': '(path: Path, payload: dict) -> None', 'occurrence': 1})


def test_behavior_positive_1__0002_save_payload() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'save_payload', 'is_async': False, 'signature': '(path: Path, payload: dict) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_save_payload() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'save_payload', 'is_async': False, 'signature': '(path: Path, payload: dict) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_save_payload() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'save_payload', 'is_async': False, 'signature': '(path: Path, payload: dict) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_save_payload() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'save_payload', 'is_async': False, 'signature': '(path: Path, payload: dict) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_iter_image_slots() -> None:
    assert_function_snapshot(SOURCE_FILE, 'iter_image_slots', {'qualname': 'iter_image_slots', 'is_async': False, 'signature': '(payload: dict)', 'occurrence': 1})


def test_behavior_positive_1__0003_iter_image_slots() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'iter_image_slots', 'is_async': False, 'signature': '(payload: dict)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_iter_image_slots() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'iter_image_slots', 'is_async': False, 'signature': '(payload: dict)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_iter_image_slots() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'iter_image_slots', 'is_async': False, 'signature': '(payload: dict)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_iter_image_slots() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'iter_image_slots', 'is_async': False, 'signature': '(payload: dict)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_resolve_image_path() -> None:
    assert_function_snapshot(SOURCE_FILE, 'resolve_image_path', {'qualname': 'resolve_image_path', 'is_async': False, 'signature': '(base_dir: Path, image: dict) -> Path | None', 'occurrence': 1})


def test_behavior_positive_1__0004_resolve_image_path() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'resolve_image_path', 'is_async': False, 'signature': '(base_dir: Path, image: dict) -> Path | None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_resolve_image_path() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'resolve_image_path', 'is_async': False, 'signature': '(base_dir: Path, image: dict) -> Path | None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_resolve_image_path() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'resolve_image_path', 'is_async': False, 'signature': '(base_dir: Path, image: dict) -> Path | None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_resolve_image_path() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'resolve_image_path', 'is_async': False, 'signature': '(base_dir: Path, image: dict) -> Path | None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_build_image_credit() -> None:
    assert_function_snapshot(SOURCE_FILE, 'build_image_credit', {'qualname': 'build_image_credit', 'is_async': False, 'signature': '(image: dict) -> str', 'occurrence': 1})


def test_behavior_positive_1__0005_build_image_credit() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'build_image_credit', 'is_async': False, 'signature': '(image: dict) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_build_image_credit() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'build_image_credit', 'is_async': False, 'signature': '(image: dict) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_build_image_credit() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'build_image_credit', 'is_async': False, 'signature': '(image: dict) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_build_image_credit() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'build_image_credit', 'is_async': False, 'signature': '(image: dict) -> str', 'occurrence': 1}, variant=2)
