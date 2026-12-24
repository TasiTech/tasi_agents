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

MODULE_PATH = "src.common.file_artifacts"
SOURCE_FILE = "src/common/file_artifacts.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['is_renderable_file_name', 'sanitize_workspace_relative_path', '_looks_like_example_path', 'normalize_workspace_relative_path', 'candidate_workspace_relative_paths', 'resolve_existing_workspace_relative_path', 'resolve_workspace_relative_path', 'normalize_file_url', 'parse_file_url', 'build_file_render_url', 'build_file_download_url', 'linkify_file_urls', 'derive_download_url', 'extract_tencent_route_urls', 'extract_download_urls', 'extract_render_urls']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'is_renderable_file_name', 'is_async': False, 'signature': '(file_name: str) -> bool', 'occurrence': 1}, {'qualname': 'sanitize_workspace_relative_path', 'is_async': False, 'signature': '(path: str) -> str', 'occurrence': 1}, {'qualname': '_looks_like_example_path', 'is_async': False, 'signature': '(text: str, match_start: int) -> bool', 'occurrence': 1}, {'qualname': 'normalize_workspace_relative_path', 'is_async': False, 'signature': '(path: str) -> str', 'occurrence': 1}, {'qualname': 'candidate_workspace_relative_paths', 'is_async': False, 'signature': '(path: str) -> List[str]', 'occurrence': 1}, {'qualname': 'resolve_existing_workspace_relative_path', 'is_async': False, 'signature': '(path: str, workspace_root: Path | None) -> str', 'occurrence': 1}, {'qualname': 'resolve_workspace_relative_path', 'is_async': False, 'signature': '(path: str, workspace_root: Path | None) -> str', 'occurrence': 1}, {'qualname': 'normalize_file_url', 'is_async': False, 'signature': "(url: str, api_root_url: str = '') -> str", 'occurrence': 1}, {'qualname': 'parse_file_url', 'is_async': False, 'signature': '(url: str) -> Dict[str, str]', 'occurrence': 1}, {'qualname': 'build_file_render_url', 'is_async': False, 'signature': "(*, api_root_url: str, user_id: str, path: str = '', doc_id: str = '') -> str", 'occurrence': 1}, {'qualname': 'build_file_download_url', 'is_async': False, 'signature': "(*, api_root_url: str, user_id: str, path: str = '', doc_id: str = '') -> str", 'occurrence': 1}, {'qualname': 'linkify_file_urls', 'is_async': False, 'signature': "(text: str, *, user_id: str = '', api_root_url: str = '') -> str", 'occurrence': 1}, {'qualname': 'derive_download_url', 'is_async': False, 'signature': "(render_url: str, api_root_url: str = '') -> str", 'occurrence': 1}, {'qualname': 'extract_tencent_route_urls', 'is_async': False, 'signature': '(text: str, *, extra: Optional[Dict[str, Any]] = None) -> List[str]', 'occurrence': 1}, {'qualname': 'extract_download_urls', 'is_async': False, 'signature': "(text: str, *, api_root_url: str = '', extra: Optional[Dict[str, Any]] = None) -> List[str]", 'occurrence': 1}, {'qualname': 'extract_render_urls', 'is_async': False, 'signature': "(text: str, *, user_id: str = '', api_root_url: str = '', extra: Optional[Dict[str, Any]] = None) -> List[str]", 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_is_renderable_file_name() -> None:
    assert_function_snapshot(SOURCE_FILE, 'is_renderable_file_name', {'qualname': 'is_renderable_file_name', 'is_async': False, 'signature': '(file_name: str) -> bool', 'occurrence': 1})


def test_behavior_positive_1__0001_is_renderable_file_name() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'is_renderable_file_name', 'is_async': False, 'signature': '(file_name: str) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_is_renderable_file_name() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'is_renderable_file_name', 'is_async': False, 'signature': '(file_name: str) -> bool', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_is_renderable_file_name() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'is_renderable_file_name', 'is_async': False, 'signature': '(file_name: str) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_is_renderable_file_name() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'is_renderable_file_name', 'is_async': False, 'signature': '(file_name: str) -> bool', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_sanitize_workspace_relative_path() -> None:
    assert_function_snapshot(SOURCE_FILE, 'sanitize_workspace_relative_path', {'qualname': 'sanitize_workspace_relative_path', 'is_async': False, 'signature': '(path: str) -> str', 'occurrence': 1})


def test_behavior_positive_1__0002_sanitize_workspace_relative_path() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'sanitize_workspace_relative_path', 'is_async': False, 'signature': '(path: str) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_sanitize_workspace_relative_path() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'sanitize_workspace_relative_path', 'is_async': False, 'signature': '(path: str) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_sanitize_workspace_relative_path() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'sanitize_workspace_relative_path', 'is_async': False, 'signature': '(path: str) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_sanitize_workspace_relative_path() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'sanitize_workspace_relative_path', 'is_async': False, 'signature': '(path: str) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_looks_like_example_path() -> None:
    assert_function_snapshot(SOURCE_FILE, '_looks_like_example_path', {'qualname': '_looks_like_example_path', 'is_async': False, 'signature': '(text: str, match_start: int) -> bool', 'occurrence': 1})


def test_behavior_positive_1__0003_looks_like_example_path() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_looks_like_example_path', 'is_async': False, 'signature': '(text: str, match_start: int) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_looks_like_example_path() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_looks_like_example_path', 'is_async': False, 'signature': '(text: str, match_start: int) -> bool', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_looks_like_example_path() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_looks_like_example_path', 'is_async': False, 'signature': '(text: str, match_start: int) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_looks_like_example_path() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_looks_like_example_path', 'is_async': False, 'signature': '(text: str, match_start: int) -> bool', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_normalize_workspace_relative_path() -> None:
    assert_function_snapshot(SOURCE_FILE, 'normalize_workspace_relative_path', {'qualname': 'normalize_workspace_relative_path', 'is_async': False, 'signature': '(path: str) -> str', 'occurrence': 1})


def test_behavior_positive_1__0004_normalize_workspace_relative_path() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'normalize_workspace_relative_path', 'is_async': False, 'signature': '(path: str) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_normalize_workspace_relative_path() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'normalize_workspace_relative_path', 'is_async': False, 'signature': '(path: str) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_normalize_workspace_relative_path() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'normalize_workspace_relative_path', 'is_async': False, 'signature': '(path: str) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_normalize_workspace_relative_path() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'normalize_workspace_relative_path', 'is_async': False, 'signature': '(path: str) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_candidate_workspace_relative_paths() -> None:
    assert_function_snapshot(SOURCE_FILE, 'candidate_workspace_relative_paths', {'qualname': 'candidate_workspace_relative_paths', 'is_async': False, 'signature': '(path: str) -> List[str]', 'occurrence': 1})


def test_behavior_positive_1__0005_candidate_workspace_relative_paths() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'candidate_workspace_relative_paths', 'is_async': False, 'signature': '(path: str) -> List[str]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_candidate_workspace_relative_paths() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'candidate_workspace_relative_paths', 'is_async': False, 'signature': '(path: str) -> List[str]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_candidate_workspace_relative_paths() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'candidate_workspace_relative_paths', 'is_async': False, 'signature': '(path: str) -> List[str]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_candidate_workspace_relative_paths() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'candidate_workspace_relative_paths', 'is_async': False, 'signature': '(path: str) -> List[str]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0006_resolve_existing_workspace_relative_path() -> None:
    assert_function_snapshot(SOURCE_FILE, 'resolve_existing_workspace_relative_path', {'qualname': 'resolve_existing_workspace_relative_path', 'is_async': False, 'signature': '(path: str, workspace_root: Path | None) -> str', 'occurrence': 1})


def test_behavior_positive_1__0006_resolve_existing_workspace_relative_path() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'resolve_existing_workspace_relative_path', 'is_async': False, 'signature': '(path: str, workspace_root: Path | None) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0006_resolve_existing_workspace_relative_path() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'resolve_existing_workspace_relative_path', 'is_async': False, 'signature': '(path: str, workspace_root: Path | None) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0006_resolve_existing_workspace_relative_path() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'resolve_existing_workspace_relative_path', 'is_async': False, 'signature': '(path: str, workspace_root: Path | None) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0006_resolve_existing_workspace_relative_path() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'resolve_existing_workspace_relative_path', 'is_async': False, 'signature': '(path: str, workspace_root: Path | None) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0007_resolve_workspace_relative_path() -> None:
    assert_function_snapshot(SOURCE_FILE, 'resolve_workspace_relative_path', {'qualname': 'resolve_workspace_relative_path', 'is_async': False, 'signature': '(path: str, workspace_root: Path | None) -> str', 'occurrence': 1})


def test_behavior_positive_1__0007_resolve_workspace_relative_path() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'resolve_workspace_relative_path', 'is_async': False, 'signature': '(path: str, workspace_root: Path | None) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0007_resolve_workspace_relative_path() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'resolve_workspace_relative_path', 'is_async': False, 'signature': '(path: str, workspace_root: Path | None) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0007_resolve_workspace_relative_path() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'resolve_workspace_relative_path', 'is_async': False, 'signature': '(path: str, workspace_root: Path | None) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0007_resolve_workspace_relative_path() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'resolve_workspace_relative_path', 'is_async': False, 'signature': '(path: str, workspace_root: Path | None) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0008_normalize_file_url() -> None:
    assert_function_snapshot(SOURCE_FILE, 'normalize_file_url', {'qualname': 'normalize_file_url', 'is_async': False, 'signature': "(url: str, api_root_url: str = '') -> str", 'occurrence': 1})


def test_behavior_positive_1__0008_normalize_file_url() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'normalize_file_url', 'is_async': False, 'signature': "(url: str, api_root_url: str = '') -> str", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0008_normalize_file_url() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'normalize_file_url', 'is_async': False, 'signature': "(url: str, api_root_url: str = '') -> str", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0008_normalize_file_url() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'normalize_file_url', 'is_async': False, 'signature': "(url: str, api_root_url: str = '') -> str", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0008_normalize_file_url() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'normalize_file_url', 'is_async': False, 'signature': "(url: str, api_root_url: str = '') -> str", 'occurrence': 1}, variant=2)


def test_function_snapshot__0009_parse_file_url() -> None:
    assert_function_snapshot(SOURCE_FILE, 'parse_file_url', {'qualname': 'parse_file_url', 'is_async': False, 'signature': '(url: str) -> Dict[str, str]', 'occurrence': 1})


def test_behavior_positive_1__0009_parse_file_url() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'parse_file_url', 'is_async': False, 'signature': '(url: str) -> Dict[str, str]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0009_parse_file_url() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'parse_file_url', 'is_async': False, 'signature': '(url: str) -> Dict[str, str]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0009_parse_file_url() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'parse_file_url', 'is_async': False, 'signature': '(url: str) -> Dict[str, str]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0009_parse_file_url() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'parse_file_url', 'is_async': False, 'signature': '(url: str) -> Dict[str, str]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0010_build_file_render_url() -> None:
    assert_function_snapshot(SOURCE_FILE, 'build_file_render_url', {'qualname': 'build_file_render_url', 'is_async': False, 'signature': "(*, api_root_url: str, user_id: str, path: str = '', doc_id: str = '') -> str", 'occurrence': 1})


def test_behavior_positive_1__0010_build_file_render_url() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'build_file_render_url', 'is_async': False, 'signature': "(*, api_root_url: str, user_id: str, path: str = '', doc_id: str = '') -> str", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0010_build_file_render_url() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'build_file_render_url', 'is_async': False, 'signature': "(*, api_root_url: str, user_id: str, path: str = '', doc_id: str = '') -> str", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0010_build_file_render_url() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'build_file_render_url', 'is_async': False, 'signature': "(*, api_root_url: str, user_id: str, path: str = '', doc_id: str = '') -> str", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0010_build_file_render_url() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'build_file_render_url', 'is_async': False, 'signature': "(*, api_root_url: str, user_id: str, path: str = '', doc_id: str = '') -> str", 'occurrence': 1}, variant=2)


def test_function_snapshot__0011_build_file_download_url() -> None:
    assert_function_snapshot(SOURCE_FILE, 'build_file_download_url', {'qualname': 'build_file_download_url', 'is_async': False, 'signature': "(*, api_root_url: str, user_id: str, path: str = '', doc_id: str = '') -> str", 'occurrence': 1})


def test_behavior_positive_1__0011_build_file_download_url() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'build_file_download_url', 'is_async': False, 'signature': "(*, api_root_url: str, user_id: str, path: str = '', doc_id: str = '') -> str", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0011_build_file_download_url() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'build_file_download_url', 'is_async': False, 'signature': "(*, api_root_url: str, user_id: str, path: str = '', doc_id: str = '') -> str", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0011_build_file_download_url() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'build_file_download_url', 'is_async': False, 'signature': "(*, api_root_url: str, user_id: str, path: str = '', doc_id: str = '') -> str", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0011_build_file_download_url() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'build_file_download_url', 'is_async': False, 'signature': "(*, api_root_url: str, user_id: str, path: str = '', doc_id: str = '') -> str", 'occurrence': 1}, variant=2)


def test_function_snapshot__0012_linkify_file_urls() -> None:
    assert_function_snapshot(SOURCE_FILE, 'linkify_file_urls', {'qualname': 'linkify_file_urls', 'is_async': False, 'signature': "(text: str, *, user_id: str = '', api_root_url: str = '') -> str", 'occurrence': 1})


def test_behavior_positive_1__0012_linkify_file_urls() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'linkify_file_urls', 'is_async': False, 'signature': "(text: str, *, user_id: str = '', api_root_url: str = '') -> str", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0012_linkify_file_urls() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'linkify_file_urls', 'is_async': False, 'signature': "(text: str, *, user_id: str = '', api_root_url: str = '') -> str", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0012_linkify_file_urls() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'linkify_file_urls', 'is_async': False, 'signature': "(text: str, *, user_id: str = '', api_root_url: str = '') -> str", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0012_linkify_file_urls() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'linkify_file_urls', 'is_async': False, 'signature': "(text: str, *, user_id: str = '', api_root_url: str = '') -> str", 'occurrence': 1}, variant=2)


def test_function_snapshot__0013_derive_download_url() -> None:
    assert_function_snapshot(SOURCE_FILE, 'derive_download_url', {'qualname': 'derive_download_url', 'is_async': False, 'signature': "(render_url: str, api_root_url: str = '') -> str", 'occurrence': 1})


def test_behavior_positive_1__0013_derive_download_url() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'derive_download_url', 'is_async': False, 'signature': "(render_url: str, api_root_url: str = '') -> str", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0013_derive_download_url() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'derive_download_url', 'is_async': False, 'signature': "(render_url: str, api_root_url: str = '') -> str", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0013_derive_download_url() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'derive_download_url', 'is_async': False, 'signature': "(render_url: str, api_root_url: str = '') -> str", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0013_derive_download_url() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'derive_download_url', 'is_async': False, 'signature': "(render_url: str, api_root_url: str = '') -> str", 'occurrence': 1}, variant=2)


def test_function_snapshot__0014_extract_tencent_route_urls() -> None:
    assert_function_snapshot(SOURCE_FILE, 'extract_tencent_route_urls', {'qualname': 'extract_tencent_route_urls', 'is_async': False, 'signature': '(text: str, *, extra: Optional[Dict[str, Any]] = None) -> List[str]', 'occurrence': 1})


def test_behavior_positive_1__0014_extract_tencent_route_urls() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'extract_tencent_route_urls', 'is_async': False, 'signature': '(text: str, *, extra: Optional[Dict[str, Any]] = None) -> List[str]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0014_extract_tencent_route_urls() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'extract_tencent_route_urls', 'is_async': False, 'signature': '(text: str, *, extra: Optional[Dict[str, Any]] = None) -> List[str]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0014_extract_tencent_route_urls() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'extract_tencent_route_urls', 'is_async': False, 'signature': '(text: str, *, extra: Optional[Dict[str, Any]] = None) -> List[str]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0014_extract_tencent_route_urls() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'extract_tencent_route_urls', 'is_async': False, 'signature': '(text: str, *, extra: Optional[Dict[str, Any]] = None) -> List[str]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0015_extract_download_urls() -> None:
    assert_function_snapshot(SOURCE_FILE, 'extract_download_urls', {'qualname': 'extract_download_urls', 'is_async': False, 'signature': "(text: str, *, api_root_url: str = '', extra: Optional[Dict[str, Any]] = None) -> List[str]", 'occurrence': 1})


def test_behavior_positive_1__0015_extract_download_urls() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'extract_download_urls', 'is_async': False, 'signature': "(text: str, *, api_root_url: str = '', extra: Optional[Dict[str, Any]] = None) -> List[str]", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0015_extract_download_urls() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'extract_download_urls', 'is_async': False, 'signature': "(text: str, *, api_root_url: str = '', extra: Optional[Dict[str, Any]] = None) -> List[str]", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0015_extract_download_urls() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'extract_download_urls', 'is_async': False, 'signature': "(text: str, *, api_root_url: str = '', extra: Optional[Dict[str, Any]] = None) -> List[str]", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0015_extract_download_urls() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'extract_download_urls', 'is_async': False, 'signature': "(text: str, *, api_root_url: str = '', extra: Optional[Dict[str, Any]] = None) -> List[str]", 'occurrence': 1}, variant=2)


def test_function_snapshot__0016_extract_render_urls() -> None:
    assert_function_snapshot(SOURCE_FILE, 'extract_render_urls', {'qualname': 'extract_render_urls', 'is_async': False, 'signature': "(text: str, *, user_id: str = '', api_root_url: str = '', extra: Optional[Dict[str, Any]] = None) -> List[str]", 'occurrence': 1})


def test_behavior_positive_1__0016_extract_render_urls() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'extract_render_urls', 'is_async': False, 'signature': "(text: str, *, user_id: str = '', api_root_url: str = '', extra: Optional[Dict[str, Any]] = None) -> List[str]", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0016_extract_render_urls() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'extract_render_urls', 'is_async': False, 'signature': "(text: str, *, user_id: str = '', api_root_url: str = '', extra: Optional[Dict[str, Any]] = None) -> List[str]", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0016_extract_render_urls() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'extract_render_urls', 'is_async': False, 'signature': "(text: str, *, user_id: str = '', api_root_url: str = '', extra: Optional[Dict[str, Any]] = None) -> List[str]", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0016_extract_render_urls() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'extract_render_urls', 'is_async': False, 'signature': "(text: str, *, user_id: str = '', api_root_url: str = '', extra: Optional[Dict[str, Any]] = None) -> List[str]", 'occurrence': 1}, variant=2)
