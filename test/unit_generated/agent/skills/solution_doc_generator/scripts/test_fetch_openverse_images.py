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

MODULE_PATH = "src.agent.skills.solution-doc-generator.scripts.fetch_openverse_images"
SOURCE_FILE = "src/agent/skills/solution-doc-generator/scripts/fetch_openverse_images.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['slugify', 'choose_result', 'infer_extension', 'search_openverse', 'populate_image_metadata', 'display_path', 'fetch_images_for_payload', 'parse_args', 'main']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'slugify', 'is_async': False, 'signature': '(text: str) -> str', 'occurrence': 1}, {'qualname': 'choose_result', 'is_async': False, 'signature': '(results: list[dict]) -> dict | None', 'occurrence': 1}, {'qualname': 'infer_extension', 'is_async': False, 'signature': '(url: str, content_type: str | None) -> str', 'occurrence': 1}, {'qualname': 'search_openverse', 'is_async': False, 'signature': '(query: str, page_size: int, license_filter: str, timeout: int) -> dict | None', 'occurrence': 1}, {'qualname': 'populate_image_metadata', 'is_async': False, 'signature': '(image: dict, result: dict, relative_path: str) -> None', 'occurrence': 1}, {'qualname': 'display_path', 'is_async': False, 'signature': '(path: Path, base_dir: Path) -> str', 'occurrence': 1}, {'qualname': 'fetch_images_for_payload', 'is_async': False, 'signature': '(payload: dict, payload_path: Path, output_dir: Path, page_size: int, license_filter: str, timeout: int, only_missing: bool, dry_run: bool) -> dict', 'occurrence': 1}, {'qualname': 'parse_args', 'is_async': False, 'signature': '(argv: list[str]) -> argparse.Namespace', 'occurrence': 1}, {'qualname': 'main', 'is_async': False, 'signature': '(argv: list[str]) -> int', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_slugify() -> None:
    assert_function_snapshot(SOURCE_FILE, 'slugify', {'qualname': 'slugify', 'is_async': False, 'signature': '(text: str) -> str', 'occurrence': 1})


def test_behavior_positive_1__0001_slugify() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'slugify', 'is_async': False, 'signature': '(text: str) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_slugify() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'slugify', 'is_async': False, 'signature': '(text: str) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_slugify() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'slugify', 'is_async': False, 'signature': '(text: str) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_slugify() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'slugify', 'is_async': False, 'signature': '(text: str) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_choose_result() -> None:
    assert_function_snapshot(SOURCE_FILE, 'choose_result', {'qualname': 'choose_result', 'is_async': False, 'signature': '(results: list[dict]) -> dict | None', 'occurrence': 1})


def test_behavior_positive_1__0002_choose_result() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'choose_result', 'is_async': False, 'signature': '(results: list[dict]) -> dict | None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_choose_result() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'choose_result', 'is_async': False, 'signature': '(results: list[dict]) -> dict | None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_choose_result() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'choose_result', 'is_async': False, 'signature': '(results: list[dict]) -> dict | None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_choose_result() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'choose_result', 'is_async': False, 'signature': '(results: list[dict]) -> dict | None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_infer_extension() -> None:
    assert_function_snapshot(SOURCE_FILE, 'infer_extension', {'qualname': 'infer_extension', 'is_async': False, 'signature': '(url: str, content_type: str | None) -> str', 'occurrence': 1})


def test_behavior_positive_1__0003_infer_extension() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'infer_extension', 'is_async': False, 'signature': '(url: str, content_type: str | None) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_infer_extension() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'infer_extension', 'is_async': False, 'signature': '(url: str, content_type: str | None) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_infer_extension() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'infer_extension', 'is_async': False, 'signature': '(url: str, content_type: str | None) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_infer_extension() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'infer_extension', 'is_async': False, 'signature': '(url: str, content_type: str | None) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_search_openverse() -> None:
    assert_function_snapshot(SOURCE_FILE, 'search_openverse', {'qualname': 'search_openverse', 'is_async': False, 'signature': '(query: str, page_size: int, license_filter: str, timeout: int) -> dict | None', 'occurrence': 1})


def test_behavior_positive_1__0004_search_openverse() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'search_openverse', 'is_async': False, 'signature': '(query: str, page_size: int, license_filter: str, timeout: int) -> dict | None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_search_openverse() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'search_openverse', 'is_async': False, 'signature': '(query: str, page_size: int, license_filter: str, timeout: int) -> dict | None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_search_openverse() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'search_openverse', 'is_async': False, 'signature': '(query: str, page_size: int, license_filter: str, timeout: int) -> dict | None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_search_openverse() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'search_openverse', 'is_async': False, 'signature': '(query: str, page_size: int, license_filter: str, timeout: int) -> dict | None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_populate_image_metadata() -> None:
    assert_function_snapshot(SOURCE_FILE, 'populate_image_metadata', {'qualname': 'populate_image_metadata', 'is_async': False, 'signature': '(image: dict, result: dict, relative_path: str) -> None', 'occurrence': 1})


def test_behavior_positive_1__0005_populate_image_metadata() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'populate_image_metadata', 'is_async': False, 'signature': '(image: dict, result: dict, relative_path: str) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_populate_image_metadata() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'populate_image_metadata', 'is_async': False, 'signature': '(image: dict, result: dict, relative_path: str) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_populate_image_metadata() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'populate_image_metadata', 'is_async': False, 'signature': '(image: dict, result: dict, relative_path: str) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_populate_image_metadata() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'populate_image_metadata', 'is_async': False, 'signature': '(image: dict, result: dict, relative_path: str) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0006_display_path() -> None:
    assert_function_snapshot(SOURCE_FILE, 'display_path', {'qualname': 'display_path', 'is_async': False, 'signature': '(path: Path, base_dir: Path) -> str', 'occurrence': 1})


def test_behavior_positive_1__0006_display_path() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'display_path', 'is_async': False, 'signature': '(path: Path, base_dir: Path) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0006_display_path() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'display_path', 'is_async': False, 'signature': '(path: Path, base_dir: Path) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0006_display_path() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'display_path', 'is_async': False, 'signature': '(path: Path, base_dir: Path) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0006_display_path() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'display_path', 'is_async': False, 'signature': '(path: Path, base_dir: Path) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0007_fetch_images_for_payload() -> None:
    assert_function_snapshot(SOURCE_FILE, 'fetch_images_for_payload', {'qualname': 'fetch_images_for_payload', 'is_async': False, 'signature': '(payload: dict, payload_path: Path, output_dir: Path, page_size: int, license_filter: str, timeout: int, only_missing: bool, dry_run: bool) -> dict', 'occurrence': 1})


def test_behavior_positive_1__0007_fetch_images_for_payload() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'fetch_images_for_payload', 'is_async': False, 'signature': '(payload: dict, payload_path: Path, output_dir: Path, page_size: int, license_filter: str, timeout: int, only_missing: bool, dry_run: bool) -> dict', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0007_fetch_images_for_payload() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'fetch_images_for_payload', 'is_async': False, 'signature': '(payload: dict, payload_path: Path, output_dir: Path, page_size: int, license_filter: str, timeout: int, only_missing: bool, dry_run: bool) -> dict', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0007_fetch_images_for_payload() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'fetch_images_for_payload', 'is_async': False, 'signature': '(payload: dict, payload_path: Path, output_dir: Path, page_size: int, license_filter: str, timeout: int, only_missing: bool, dry_run: bool) -> dict', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0007_fetch_images_for_payload() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'fetch_images_for_payload', 'is_async': False, 'signature': '(payload: dict, payload_path: Path, output_dir: Path, page_size: int, license_filter: str, timeout: int, only_missing: bool, dry_run: bool) -> dict', 'occurrence': 1}, variant=2)


def test_function_snapshot__0008_parse_args() -> None:
    assert_function_snapshot(SOURCE_FILE, 'parse_args', {'qualname': 'parse_args', 'is_async': False, 'signature': '(argv: list[str]) -> argparse.Namespace', 'occurrence': 1})


def test_behavior_positive_1__0008_parse_args() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'parse_args', 'is_async': False, 'signature': '(argv: list[str]) -> argparse.Namespace', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0008_parse_args() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'parse_args', 'is_async': False, 'signature': '(argv: list[str]) -> argparse.Namespace', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0008_parse_args() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'parse_args', 'is_async': False, 'signature': '(argv: list[str]) -> argparse.Namespace', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0008_parse_args() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'parse_args', 'is_async': False, 'signature': '(argv: list[str]) -> argparse.Namespace', 'occurrence': 1}, variant=2)


def test_function_snapshot__0009_main() -> None:
    assert_function_snapshot(SOURCE_FILE, 'main', {'qualname': 'main', 'is_async': False, 'signature': '(argv: list[str]) -> int', 'occurrence': 1})


def test_behavior_positive_1__0009_main() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'main', 'is_async': False, 'signature': '(argv: list[str]) -> int', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0009_main() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'main', 'is_async': False, 'signature': '(argv: list[str]) -> int', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0009_main() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'main', 'is_async': False, 'signature': '(argv: list[str]) -> int', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0009_main() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'main', 'is_async': False, 'signature': '(argv: list[str]) -> int', 'occurrence': 1}, variant=2)
