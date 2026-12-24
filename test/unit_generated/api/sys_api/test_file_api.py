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

MODULE_PATH = "src.api.sys_api.file_api"
SOURCE_FILE = "src/api/sys_api/file_api.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['ResolvedFile', 'WorkspaceFilesResponse', '_require_user_id', '_guess_media_type', '_describe_missing_workspace_file', '_resolve_workspace_file', '_resolve_document_file', '_resolve_file', '_build_content_disposition', '_build_file_response', '_is_renderable', '_list_workspace_renderable_files', 'download_file_api', 'render_file_api', 'list_workspace_files_api']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': '_require_user_id', 'is_async': False, 'signature': '(user_id: Optional[str]) -> str', 'occurrence': 1}, {'qualname': '_guess_media_type', 'is_async': False, 'signature': "(path_like: str, fallback: str = 'application/octet-stream') -> str", 'occurrence': 1}, {'qualname': '_describe_missing_workspace_file', 'is_async': False, 'signature': '(workspace_root: Path, requested_path: str) -> str', 'occurrence': 1}, {'qualname': '_resolve_workspace_file', 'is_async': False, 'signature': '(user_id: str, path: str) -> ResolvedFile', 'occurrence': 1}, {'qualname': '_resolve_document_file', 'is_async': False, 'signature': '(user_id: str, doc_id: str) -> ResolvedFile', 'occurrence': 1}, {'qualname': '_resolve_file', 'is_async': False, 'signature': "(user_id: str, *, path: str = '', doc_id: str = '') -> ResolvedFile", 'occurrence': 1}, {'qualname': '_build_content_disposition', 'is_async': False, 'signature': '(filename: str, disposition_type: str) -> str', 'occurrence': 1}, {'qualname': '_build_file_response', 'is_async': False, 'signature': '(resolved: ResolvedFile, *, inline: bool) -> Response', 'occurrence': 1}, {'qualname': '_is_renderable', 'is_async': False, 'signature': '(resolved: ResolvedFile) -> bool', 'occurrence': 1}, {'qualname': '_list_workspace_renderable_files', 'is_async': False, 'signature': '(user_id: str, limit: int) -> list[dict[str, Any]]', 'occurrence': 1}, {'qualname': 'download_file_api', 'is_async': True, 'signature': "(user_id: str, path: str = '', doc_id: str = '')", 'occurrence': 1}, {'qualname': 'render_file_api', 'is_async': True, 'signature': "(user_id: str, path: str = '', doc_id: str = '')", 'occurrence': 1}, {'qualname': 'list_workspace_files_api', 'is_async': True, 'signature': '(user_id: str, limit: int = 120)', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_require_user_id() -> None:
    assert_function_snapshot(SOURCE_FILE, '_require_user_id', {'qualname': '_require_user_id', 'is_async': False, 'signature': '(user_id: Optional[str]) -> str', 'occurrence': 1})


def test_behavior_positive_1__0001_require_user_id() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_require_user_id', 'is_async': False, 'signature': '(user_id: Optional[str]) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_require_user_id() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_require_user_id', 'is_async': False, 'signature': '(user_id: Optional[str]) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_require_user_id() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_require_user_id', 'is_async': False, 'signature': '(user_id: Optional[str]) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_require_user_id() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_require_user_id', 'is_async': False, 'signature': '(user_id: Optional[str]) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_guess_media_type() -> None:
    assert_function_snapshot(SOURCE_FILE, '_guess_media_type', {'qualname': '_guess_media_type', 'is_async': False, 'signature': "(path_like: str, fallback: str = 'application/octet-stream') -> str", 'occurrence': 1})


def test_behavior_positive_1__0002_guess_media_type() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_guess_media_type', 'is_async': False, 'signature': "(path_like: str, fallback: str = 'application/octet-stream') -> str", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_guess_media_type() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_guess_media_type', 'is_async': False, 'signature': "(path_like: str, fallback: str = 'application/octet-stream') -> str", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_guess_media_type() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_guess_media_type', 'is_async': False, 'signature': "(path_like: str, fallback: str = 'application/octet-stream') -> str", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_guess_media_type() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_guess_media_type', 'is_async': False, 'signature': "(path_like: str, fallback: str = 'application/octet-stream') -> str", 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_describe_missing_workspace_file() -> None:
    assert_function_snapshot(SOURCE_FILE, '_describe_missing_workspace_file', {'qualname': '_describe_missing_workspace_file', 'is_async': False, 'signature': '(workspace_root: Path, requested_path: str) -> str', 'occurrence': 1})


def test_behavior_positive_1__0003_describe_missing_workspace_file() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_describe_missing_workspace_file', 'is_async': False, 'signature': '(workspace_root: Path, requested_path: str) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_describe_missing_workspace_file() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_describe_missing_workspace_file', 'is_async': False, 'signature': '(workspace_root: Path, requested_path: str) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_describe_missing_workspace_file() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_describe_missing_workspace_file', 'is_async': False, 'signature': '(workspace_root: Path, requested_path: str) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_describe_missing_workspace_file() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_describe_missing_workspace_file', 'is_async': False, 'signature': '(workspace_root: Path, requested_path: str) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_resolve_workspace_file() -> None:
    assert_function_snapshot(SOURCE_FILE, '_resolve_workspace_file', {'qualname': '_resolve_workspace_file', 'is_async': False, 'signature': '(user_id: str, path: str) -> ResolvedFile', 'occurrence': 1})


def test_behavior_positive_1__0004_resolve_workspace_file() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_resolve_workspace_file', 'is_async': False, 'signature': '(user_id: str, path: str) -> ResolvedFile', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_resolve_workspace_file() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_resolve_workspace_file', 'is_async': False, 'signature': '(user_id: str, path: str) -> ResolvedFile', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_resolve_workspace_file() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_resolve_workspace_file', 'is_async': False, 'signature': '(user_id: str, path: str) -> ResolvedFile', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_resolve_workspace_file() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_resolve_workspace_file', 'is_async': False, 'signature': '(user_id: str, path: str) -> ResolvedFile', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_resolve_document_file() -> None:
    assert_function_snapshot(SOURCE_FILE, '_resolve_document_file', {'qualname': '_resolve_document_file', 'is_async': False, 'signature': '(user_id: str, doc_id: str) -> ResolvedFile', 'occurrence': 1})


def test_behavior_positive_1__0005_resolve_document_file() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_resolve_document_file', 'is_async': False, 'signature': '(user_id: str, doc_id: str) -> ResolvedFile', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_resolve_document_file() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_resolve_document_file', 'is_async': False, 'signature': '(user_id: str, doc_id: str) -> ResolvedFile', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_resolve_document_file() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_resolve_document_file', 'is_async': False, 'signature': '(user_id: str, doc_id: str) -> ResolvedFile', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_resolve_document_file() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_resolve_document_file', 'is_async': False, 'signature': '(user_id: str, doc_id: str) -> ResolvedFile', 'occurrence': 1}, variant=2)


def test_function_snapshot__0006_resolve_file() -> None:
    assert_function_snapshot(SOURCE_FILE, '_resolve_file', {'qualname': '_resolve_file', 'is_async': False, 'signature': "(user_id: str, *, path: str = '', doc_id: str = '') -> ResolvedFile", 'occurrence': 1})


def test_behavior_positive_1__0006_resolve_file() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_resolve_file', 'is_async': False, 'signature': "(user_id: str, *, path: str = '', doc_id: str = '') -> ResolvedFile", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0006_resolve_file() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_resolve_file', 'is_async': False, 'signature': "(user_id: str, *, path: str = '', doc_id: str = '') -> ResolvedFile", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0006_resolve_file() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_resolve_file', 'is_async': False, 'signature': "(user_id: str, *, path: str = '', doc_id: str = '') -> ResolvedFile", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0006_resolve_file() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_resolve_file', 'is_async': False, 'signature': "(user_id: str, *, path: str = '', doc_id: str = '') -> ResolvedFile", 'occurrence': 1}, variant=2)


def test_function_snapshot__0007_build_content_disposition() -> None:
    assert_function_snapshot(SOURCE_FILE, '_build_content_disposition', {'qualname': '_build_content_disposition', 'is_async': False, 'signature': '(filename: str, disposition_type: str) -> str', 'occurrence': 1})


def test_behavior_positive_1__0007_build_content_disposition() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_build_content_disposition', 'is_async': False, 'signature': '(filename: str, disposition_type: str) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0007_build_content_disposition() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_build_content_disposition', 'is_async': False, 'signature': '(filename: str, disposition_type: str) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0007_build_content_disposition() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_build_content_disposition', 'is_async': False, 'signature': '(filename: str, disposition_type: str) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0007_build_content_disposition() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_build_content_disposition', 'is_async': False, 'signature': '(filename: str, disposition_type: str) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0008_build_file_response() -> None:
    assert_function_snapshot(SOURCE_FILE, '_build_file_response', {'qualname': '_build_file_response', 'is_async': False, 'signature': '(resolved: ResolvedFile, *, inline: bool) -> Response', 'occurrence': 1})


def test_behavior_positive_1__0008_build_file_response() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_build_file_response', 'is_async': False, 'signature': '(resolved: ResolvedFile, *, inline: bool) -> Response', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0008_build_file_response() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_build_file_response', 'is_async': False, 'signature': '(resolved: ResolvedFile, *, inline: bool) -> Response', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0008_build_file_response() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_build_file_response', 'is_async': False, 'signature': '(resolved: ResolvedFile, *, inline: bool) -> Response', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0008_build_file_response() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_build_file_response', 'is_async': False, 'signature': '(resolved: ResolvedFile, *, inline: bool) -> Response', 'occurrence': 1}, variant=2)


def test_function_snapshot__0009_is_renderable() -> None:
    assert_function_snapshot(SOURCE_FILE, '_is_renderable', {'qualname': '_is_renderable', 'is_async': False, 'signature': '(resolved: ResolvedFile) -> bool', 'occurrence': 1})


def test_behavior_positive_1__0009_is_renderable() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_is_renderable', 'is_async': False, 'signature': '(resolved: ResolvedFile) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0009_is_renderable() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_is_renderable', 'is_async': False, 'signature': '(resolved: ResolvedFile) -> bool', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0009_is_renderable() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_is_renderable', 'is_async': False, 'signature': '(resolved: ResolvedFile) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0009_is_renderable() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_is_renderable', 'is_async': False, 'signature': '(resolved: ResolvedFile) -> bool', 'occurrence': 1}, variant=2)


def test_function_snapshot__0010_list_workspace_renderable_files() -> None:
    assert_function_snapshot(SOURCE_FILE, '_list_workspace_renderable_files', {'qualname': '_list_workspace_renderable_files', 'is_async': False, 'signature': '(user_id: str, limit: int) -> list[dict[str, Any]]', 'occurrence': 1})


def test_behavior_positive_1__0010_list_workspace_renderable_files() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_list_workspace_renderable_files', 'is_async': False, 'signature': '(user_id: str, limit: int) -> list[dict[str, Any]]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0010_list_workspace_renderable_files() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_list_workspace_renderable_files', 'is_async': False, 'signature': '(user_id: str, limit: int) -> list[dict[str, Any]]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0010_list_workspace_renderable_files() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_list_workspace_renderable_files', 'is_async': False, 'signature': '(user_id: str, limit: int) -> list[dict[str, Any]]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0010_list_workspace_renderable_files() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_list_workspace_renderable_files', 'is_async': False, 'signature': '(user_id: str, limit: int) -> list[dict[str, Any]]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0011_download_file_api() -> None:
    assert_function_snapshot(SOURCE_FILE, 'download_file_api', {'qualname': 'download_file_api', 'is_async': True, 'signature': "(user_id: str, path: str = '', doc_id: str = '')", 'occurrence': 1})


def test_behavior_positive_1__0011_download_file_api() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'download_file_api', 'is_async': True, 'signature': "(user_id: str, path: str = '', doc_id: str = '')", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0011_download_file_api() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'download_file_api', 'is_async': True, 'signature': "(user_id: str, path: str = '', doc_id: str = '')", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0011_download_file_api() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'download_file_api', 'is_async': True, 'signature': "(user_id: str, path: str = '', doc_id: str = '')", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0011_download_file_api() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'download_file_api', 'is_async': True, 'signature': "(user_id: str, path: str = '', doc_id: str = '')", 'occurrence': 1}, variant=2)


def test_function_snapshot__0012_render_file_api() -> None:
    assert_function_snapshot(SOURCE_FILE, 'render_file_api', {'qualname': 'render_file_api', 'is_async': True, 'signature': "(user_id: str, path: str = '', doc_id: str = '')", 'occurrence': 1})


def test_behavior_positive_1__0012_render_file_api() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'render_file_api', 'is_async': True, 'signature': "(user_id: str, path: str = '', doc_id: str = '')", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0012_render_file_api() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'render_file_api', 'is_async': True, 'signature': "(user_id: str, path: str = '', doc_id: str = '')", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0012_render_file_api() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'render_file_api', 'is_async': True, 'signature': "(user_id: str, path: str = '', doc_id: str = '')", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0012_render_file_api() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'render_file_api', 'is_async': True, 'signature': "(user_id: str, path: str = '', doc_id: str = '')", 'occurrence': 1}, variant=2)


def test_function_snapshot__0013_list_workspace_files_api() -> None:
    assert_function_snapshot(SOURCE_FILE, 'list_workspace_files_api', {'qualname': 'list_workspace_files_api', 'is_async': True, 'signature': '(user_id: str, limit: int = 120)', 'occurrence': 1})


def test_behavior_positive_1__0013_list_workspace_files_api() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'list_workspace_files_api', 'is_async': True, 'signature': '(user_id: str, limit: int = 120)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0013_list_workspace_files_api() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'list_workspace_files_api', 'is_async': True, 'signature': '(user_id: str, limit: int = 120)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0013_list_workspace_files_api() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'list_workspace_files_api', 'is_async': True, 'signature': '(user_id: str, limit: int = 120)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0013_list_workspace_files_api() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'list_workspace_files_api', 'is_async': True, 'signature': '(user_id: str, limit: int = 120)', 'occurrence': 1}, variant=2)
