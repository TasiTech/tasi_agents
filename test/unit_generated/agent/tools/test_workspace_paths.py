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

MODULE_PATH = "src.agent.tools.workspace_paths"
SOURCE_FILE = "src/agent/tools/workspace_paths.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['get_builtin_resource_path', 'get_workspace_base_path', 'normalize_user_id', 'get_user_workspace_root', 'get_user_workspace_subdir', '_copy_missing_tree', 'sync_user_resource_dir', 'sync_user_resources', 'is_within_directory']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'get_builtin_resource_path', 'is_async': False, 'signature': '(*parts: str) -> Path', 'occurrence': 1}, {'qualname': 'get_workspace_base_path', 'is_async': False, 'signature': '() -> Optional[Path]', 'occurrence': 1}, {'qualname': 'normalize_user_id', 'is_async': False, 'signature': '(user_id: Optional[str]) -> str', 'occurrence': 1}, {'qualname': 'get_user_workspace_root', 'is_async': False, 'signature': '(user_id: Optional[str], create: bool = False) -> Optional[Path]', 'occurrence': 1}, {'qualname': 'get_user_workspace_subdir', 'is_async': False, 'signature': '(user_id: Optional[str], *parts: str, create: bool = False) -> Optional[Path]', 'occurrence': 1}, {'qualname': '_copy_missing_tree', 'is_async': False, 'signature': '(source: Path, destination: Path) -> None', 'occurrence': 1}, {'qualname': 'sync_user_resource_dir', 'is_async': False, 'signature': '(user_id: Optional[str], resource_name: str, *, create: bool = True) -> Optional[Path]', 'occurrence': 1}, {'qualname': 'sync_user_resources', 'is_async': False, 'signature': "(user_id: Optional[str], resource_names: Iterable[str] = ('agents', 'skills', 'mcps')) -> Dict[str, str]", 'occurrence': 1}, {'qualname': 'is_within_directory', 'is_async': False, 'signature': '(target: Path, parent: Optional[Path]) -> bool', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_get_builtin_resource_path() -> None:
    assert_function_snapshot(SOURCE_FILE, 'get_builtin_resource_path', {'qualname': 'get_builtin_resource_path', 'is_async': False, 'signature': '(*parts: str) -> Path', 'occurrence': 1})


def test_behavior_positive_1__0001_get_builtin_resource_path() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_builtin_resource_path', 'is_async': False, 'signature': '(*parts: str) -> Path', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_get_builtin_resource_path() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_builtin_resource_path', 'is_async': False, 'signature': '(*parts: str) -> Path', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_get_builtin_resource_path() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_builtin_resource_path', 'is_async': False, 'signature': '(*parts: str) -> Path', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_get_builtin_resource_path() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_builtin_resource_path', 'is_async': False, 'signature': '(*parts: str) -> Path', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_get_workspace_base_path() -> None:
    assert_function_snapshot(SOURCE_FILE, 'get_workspace_base_path', {'qualname': 'get_workspace_base_path', 'is_async': False, 'signature': '() -> Optional[Path]', 'occurrence': 1})


def test_behavior_positive_1__0002_get_workspace_base_path() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_workspace_base_path', 'is_async': False, 'signature': '() -> Optional[Path]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_get_workspace_base_path() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_workspace_base_path', 'is_async': False, 'signature': '() -> Optional[Path]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_get_workspace_base_path() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_workspace_base_path', 'is_async': False, 'signature': '() -> Optional[Path]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_get_workspace_base_path() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_workspace_base_path', 'is_async': False, 'signature': '() -> Optional[Path]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_normalize_user_id() -> None:
    assert_function_snapshot(SOURCE_FILE, 'normalize_user_id', {'qualname': 'normalize_user_id', 'is_async': False, 'signature': '(user_id: Optional[str]) -> str', 'occurrence': 1})


def test_behavior_positive_1__0003_normalize_user_id() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'normalize_user_id', 'is_async': False, 'signature': '(user_id: Optional[str]) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_normalize_user_id() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'normalize_user_id', 'is_async': False, 'signature': '(user_id: Optional[str]) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_normalize_user_id() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'normalize_user_id', 'is_async': False, 'signature': '(user_id: Optional[str]) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_normalize_user_id() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'normalize_user_id', 'is_async': False, 'signature': '(user_id: Optional[str]) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_get_user_workspace_root() -> None:
    assert_function_snapshot(SOURCE_FILE, 'get_user_workspace_root', {'qualname': 'get_user_workspace_root', 'is_async': False, 'signature': '(user_id: Optional[str], create: bool = False) -> Optional[Path]', 'occurrence': 1})


def test_behavior_positive_1__0004_get_user_workspace_root() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_user_workspace_root', 'is_async': False, 'signature': '(user_id: Optional[str], create: bool = False) -> Optional[Path]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_get_user_workspace_root() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_user_workspace_root', 'is_async': False, 'signature': '(user_id: Optional[str], create: bool = False) -> Optional[Path]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_get_user_workspace_root() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_user_workspace_root', 'is_async': False, 'signature': '(user_id: Optional[str], create: bool = False) -> Optional[Path]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_get_user_workspace_root() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_user_workspace_root', 'is_async': False, 'signature': '(user_id: Optional[str], create: bool = False) -> Optional[Path]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_get_user_workspace_subdir() -> None:
    assert_function_snapshot(SOURCE_FILE, 'get_user_workspace_subdir', {'qualname': 'get_user_workspace_subdir', 'is_async': False, 'signature': '(user_id: Optional[str], *parts: str, create: bool = False) -> Optional[Path]', 'occurrence': 1})


def test_behavior_positive_1__0005_get_user_workspace_subdir() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_user_workspace_subdir', 'is_async': False, 'signature': '(user_id: Optional[str], *parts: str, create: bool = False) -> Optional[Path]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_get_user_workspace_subdir() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_user_workspace_subdir', 'is_async': False, 'signature': '(user_id: Optional[str], *parts: str, create: bool = False) -> Optional[Path]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_get_user_workspace_subdir() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_user_workspace_subdir', 'is_async': False, 'signature': '(user_id: Optional[str], *parts: str, create: bool = False) -> Optional[Path]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_get_user_workspace_subdir() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_user_workspace_subdir', 'is_async': False, 'signature': '(user_id: Optional[str], *parts: str, create: bool = False) -> Optional[Path]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0006_copy_missing_tree() -> None:
    assert_function_snapshot(SOURCE_FILE, '_copy_missing_tree', {'qualname': '_copy_missing_tree', 'is_async': False, 'signature': '(source: Path, destination: Path) -> None', 'occurrence': 1})


def test_behavior_positive_1__0006_copy_missing_tree() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_copy_missing_tree', 'is_async': False, 'signature': '(source: Path, destination: Path) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0006_copy_missing_tree() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_copy_missing_tree', 'is_async': False, 'signature': '(source: Path, destination: Path) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0006_copy_missing_tree() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_copy_missing_tree', 'is_async': False, 'signature': '(source: Path, destination: Path) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0006_copy_missing_tree() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_copy_missing_tree', 'is_async': False, 'signature': '(source: Path, destination: Path) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0007_sync_user_resource_dir() -> None:
    assert_function_snapshot(SOURCE_FILE, 'sync_user_resource_dir', {'qualname': 'sync_user_resource_dir', 'is_async': False, 'signature': '(user_id: Optional[str], resource_name: str, *, create: bool = True) -> Optional[Path]', 'occurrence': 1})


def test_behavior_positive_1__0007_sync_user_resource_dir() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'sync_user_resource_dir', 'is_async': False, 'signature': '(user_id: Optional[str], resource_name: str, *, create: bool = True) -> Optional[Path]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0007_sync_user_resource_dir() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'sync_user_resource_dir', 'is_async': False, 'signature': '(user_id: Optional[str], resource_name: str, *, create: bool = True) -> Optional[Path]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0007_sync_user_resource_dir() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'sync_user_resource_dir', 'is_async': False, 'signature': '(user_id: Optional[str], resource_name: str, *, create: bool = True) -> Optional[Path]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0007_sync_user_resource_dir() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'sync_user_resource_dir', 'is_async': False, 'signature': '(user_id: Optional[str], resource_name: str, *, create: bool = True) -> Optional[Path]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0008_sync_user_resources() -> None:
    assert_function_snapshot(SOURCE_FILE, 'sync_user_resources', {'qualname': 'sync_user_resources', 'is_async': False, 'signature': "(user_id: Optional[str], resource_names: Iterable[str] = ('agents', 'skills', 'mcps')) -> Dict[str, str]", 'occurrence': 1})


def test_behavior_positive_1__0008_sync_user_resources() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'sync_user_resources', 'is_async': False, 'signature': "(user_id: Optional[str], resource_names: Iterable[str] = ('agents', 'skills', 'mcps')) -> Dict[str, str]", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0008_sync_user_resources() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'sync_user_resources', 'is_async': False, 'signature': "(user_id: Optional[str], resource_names: Iterable[str] = ('agents', 'skills', 'mcps')) -> Dict[str, str]", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0008_sync_user_resources() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'sync_user_resources', 'is_async': False, 'signature': "(user_id: Optional[str], resource_names: Iterable[str] = ('agents', 'skills', 'mcps')) -> Dict[str, str]", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0008_sync_user_resources() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'sync_user_resources', 'is_async': False, 'signature': "(user_id: Optional[str], resource_names: Iterable[str] = ('agents', 'skills', 'mcps')) -> Dict[str, str]", 'occurrence': 1}, variant=2)


def test_function_snapshot__0009_is_within_directory() -> None:
    assert_function_snapshot(SOURCE_FILE, 'is_within_directory', {'qualname': 'is_within_directory', 'is_async': False, 'signature': '(target: Path, parent: Optional[Path]) -> bool', 'occurrence': 1})


def test_behavior_positive_1__0009_is_within_directory() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'is_within_directory', 'is_async': False, 'signature': '(target: Path, parent: Optional[Path]) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0009_is_within_directory() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'is_within_directory', 'is_async': False, 'signature': '(target: Path, parent: Optional[Path]) -> bool', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0009_is_within_directory() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'is_within_directory', 'is_async': False, 'signature': '(target: Path, parent: Optional[Path]) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0009_is_within_directory() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'is_within_directory', 'is_async': False, 'signature': '(target: Path, parent: Optional[Path]) -> bool', 'occurrence': 1}, variant=2)
