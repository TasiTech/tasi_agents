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

MODULE_PATH = "src.common.config"
SOURCE_FILE = "src/common/config.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['_running_in_wsl', 'expand_runtime_path', 'get_runtime_root', '_source_root', '_strip_dotenv_comment', '_unquote_dotenv_value', '_load_dotenv_file', '_resolve_default_config_path', '_as_dict', 'normalize_llms_config', '_read_yaml_config_file', '_deep_merge_config', '_parse_env_value', '_set_config_path_value', '_apply_named_env_overrides', '_apply_database_env_overrides', '_apply_llm_env_overrides', '_apply_live_model_env_overrides', '_resolve_path', '_resolve_workspace_base_path', '_resolve_workspace_config_path', 'build_effective_config', '_set_nested_env_override', '_set_nested_param_env_override', '_merge_nested_params_json_env', '_apply_runtime_env_overrides', '_get_runtime_config_client', 'read_runtime_config', 'write_runtime_config', 'compact_config', 'get_visible_config', 'load_file_env_config', 'load_local_config', 'get_base_config_path', 'get_workspace_config_path', 'get_local_config_path', 'read_local_config', 'write_local_config', 'reload_global_config']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': '_running_in_wsl', 'is_async': False, 'signature': '() -> bool', 'occurrence': 1}, {'qualname': 'expand_runtime_path', 'is_async': False, 'signature': '(value: str) -> Path', 'occurrence': 1}, {'qualname': 'get_runtime_root', 'is_async': False, 'signature': '() -> Path', 'occurrence': 1}, {'qualname': '_source_root', 'is_async': False, 'signature': '() -> Path', 'occurrence': 1}, {'qualname': '_strip_dotenv_comment', 'is_async': False, 'signature': '(value: str) -> str', 'occurrence': 1}, {'qualname': '_unquote_dotenv_value', 'is_async': False, 'signature': '(value: str) -> str', 'occurrence': 1}, {'qualname': '_load_dotenv_file', 'is_async': False, 'signature': '() -> None', 'occurrence': 1}, {'qualname': '_resolve_default_config_path', 'is_async': False, 'signature': '() -> Path', 'occurrence': 1}, {'qualname': '_as_dict', 'is_async': False, 'signature': '(value: Any) -> Dict[str, Any]', 'occurrence': 1}, {'qualname': 'normalize_llms_config', 'is_async': False, 'signature': '(llms: Any) -> Dict[str, Any]', 'occurrence': 1}, {'qualname': '_read_yaml_config_file', 'is_async': False, 'signature': '(config_path: Path) -> Dict[str, Any]', 'occurrence': 1}, {'qualname': '_deep_merge_config', 'is_async': False, 'signature': '(base: Dict[str, Any] | None, override: Dict[str, Any] | None) -> Dict[str, Any]', 'occurrence': 1}, {'qualname': '_parse_env_value', 'is_async': False, 'signature': '(value: str) -> Any', 'occurrence': 1}, {'qualname': '_set_config_path_value', 'is_async': False, 'signature': '(config: Dict[str, Any], path: tuple[str, ...], value: Any) -> None', 'occurrence': 1}, {'qualname': '_apply_named_env_overrides', 'is_async': False, 'signature': '(config: Dict[str, Any]) -> None', 'occurrence': 1}, {'qualname': '_apply_database_env_overrides', 'is_async': False, 'signature': '(config: Dict[str, Any]) -> None', 'occurrence': 1}, {'qualname': '_apply_llm_env_overrides', 'is_async': False, 'signature': '(config: Dict[str, Any]) -> None', 'occurrence': 1}, {'qualname': '_apply_live_model_env_overrides', 'is_async': False, 'signature': '(config: Dict[str, Any]) -> None', 'occurrence': 1}, {'qualname': '_resolve_path', 'is_async': False, 'signature': '(value: Any, *, default: Path, base_root: Path) -> Path', 'occurrence': 1}, {'qualname': '_resolve_workspace_base_path', 'is_async': False, 'signature': '(config: Dict[str, Any]) -> Path', 'occurrence': 1}, {'qualname': '_resolve_workspace_config_path', 'is_async': False, 'signature': '(config: Dict[str, Any]) -> Path', 'occurrence': 1}, {'qualname': 'build_effective_config', 'is_async': False, 'signature': '(config: Dict[str, Any] | None) -> Dict[str, Any]', 'occurrence': 1}, {'qualname': '_set_nested_env_override', 'is_async': False, 'signature': '(config: Dict[str, Any], env_name: str, section: str, key: str) -> None', 'occurrence': 1}, {'qualname': '_set_nested_param_env_override', 'is_async': False, 'signature': '(config: Dict[str, Any], env_name: str, section: str, key: str) -> None', 'occurrence': 1}, {'qualname': '_merge_nested_params_json_env', 'is_async': False, 'signature': '(config: Dict[str, Any], env_name: str, section: str) -> None', 'occurrence': 1}, {'qualname': '_apply_runtime_env_overrides', 'is_async': False, 'signature': '(config: Dict[str, Any]) -> None', 'occurrence': 1}, {'qualname': '_get_runtime_config_client', 'is_async': False, 'signature': '()', 'occurrence': 1}, {'qualname': 'read_runtime_config', 'is_async': False, 'signature': '() -> Dict[str, Any]', 'occurrence': 1}, {'qualname': 'write_runtime_config', 'is_async': False, 'signature': '(config: Dict[str, Any]) -> Dict[str, Any]', 'occurrence': 1}, {'qualname': 'compact_config', 'is_async': False, 'signature': '(config: Dict[str, Any] | None) -> Dict[str, Any]', 'occurrence': 1}, {'qualname': 'get_visible_config', 'is_async': False, 'signature': '(config: Dict[str, Any] | None) -> Dict[str, Any]', 'occurrence': 1}, {'qualname': 'load_file_env_config', 'is_async': False, 'signature': '() -> Dict[str, Any]', 'occurrence': 1}, {'qualname': 'load_local_config', 'is_async': False, 'signature': '(*, include_database: bool = True)', 'occurrence': 1}, {'qualname': 'get_base_config_path', 'is_async': False, 'signature': '() -> Path', 'occurrence': 1}, {'qualname': 'get_workspace_config_path', 'is_async': False, 'signature': '() -> Path', 'occurrence': 1}, {'qualname': 'get_local_config_path', 'is_async': False, 'signature': '() -> Path', 'occurrence': 1}, {'qualname': 'read_local_config', 'is_async': False, 'signature': '() -> Dict[str, Any]', 'occurrence': 1}, {'qualname': 'write_local_config', 'is_async': False, 'signature': '(config: Dict[str, Any]) -> Dict[str, Any]', 'occurrence': 1}, {'qualname': 'reload_global_config', 'is_async': False, 'signature': '(*, include_database: bool = True) -> Dict[str, Any]', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_get_runtime_root() -> None:
    assert_function_snapshot(SOURCE_FILE, 'get_runtime_root', {'qualname': 'get_runtime_root', 'is_async': False, 'signature': '() -> Path', 'occurrence': 1})


def test_behavior_positive_1__0001_get_runtime_root() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_runtime_root', 'is_async': False, 'signature': '() -> Path', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_get_runtime_root() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_runtime_root', 'is_async': False, 'signature': '() -> Path', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_get_runtime_root() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_runtime_root', 'is_async': False, 'signature': '() -> Path', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_get_runtime_root() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_runtime_root', 'is_async': False, 'signature': '() -> Path', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_resolve_default_config_path() -> None:
    assert_function_snapshot(SOURCE_FILE, '_resolve_default_config_path', {'qualname': '_resolve_default_config_path', 'is_async': False, 'signature': '() -> Path', 'occurrence': 1})


def test_behavior_positive_1__0002_resolve_default_config_path() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_resolve_default_config_path', 'is_async': False, 'signature': '() -> Path', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_resolve_default_config_path() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_resolve_default_config_path', 'is_async': False, 'signature': '() -> Path', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_resolve_default_config_path() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_resolve_default_config_path', 'is_async': False, 'signature': '() -> Path', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_resolve_default_config_path() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_resolve_default_config_path', 'is_async': False, 'signature': '() -> Path', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_as_dict() -> None:
    assert_function_snapshot(SOURCE_FILE, '_as_dict', {'qualname': '_as_dict', 'is_async': False, 'signature': '(value: Any) -> Dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0003_as_dict() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_as_dict', 'is_async': False, 'signature': '(value: Any) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_as_dict() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_as_dict', 'is_async': False, 'signature': '(value: Any) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_as_dict() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_as_dict', 'is_async': False, 'signature': '(value: Any) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_as_dict() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_as_dict', 'is_async': False, 'signature': '(value: Any) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_normalize_llms_config() -> None:
    assert_function_snapshot(SOURCE_FILE, 'normalize_llms_config', {'qualname': 'normalize_llms_config', 'is_async': False, 'signature': '(llms: Any) -> Dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0004_normalize_llms_config() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'normalize_llms_config', 'is_async': False, 'signature': '(llms: Any) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_normalize_llms_config() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'normalize_llms_config', 'is_async': False, 'signature': '(llms: Any) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_normalize_llms_config() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'normalize_llms_config', 'is_async': False, 'signature': '(llms: Any) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_normalize_llms_config() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'normalize_llms_config', 'is_async': False, 'signature': '(llms: Any) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_read_yaml_config_file() -> None:
    assert_function_snapshot(SOURCE_FILE, '_read_yaml_config_file', {'qualname': '_read_yaml_config_file', 'is_async': False, 'signature': '(config_path: Path) -> Dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0005_read_yaml_config_file() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_read_yaml_config_file', 'is_async': False, 'signature': '(config_path: Path) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_read_yaml_config_file() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_read_yaml_config_file', 'is_async': False, 'signature': '(config_path: Path) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_read_yaml_config_file() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_read_yaml_config_file', 'is_async': False, 'signature': '(config_path: Path) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_read_yaml_config_file() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_read_yaml_config_file', 'is_async': False, 'signature': '(config_path: Path) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0006_deep_merge_config() -> None:
    assert_function_snapshot(SOURCE_FILE, '_deep_merge_config', {'qualname': '_deep_merge_config', 'is_async': False, 'signature': '(base: Dict[str, Any] | None, override: Dict[str, Any] | None) -> Dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0006_deep_merge_config() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_deep_merge_config', 'is_async': False, 'signature': '(base: Dict[str, Any] | None, override: Dict[str, Any] | None) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0006_deep_merge_config() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_deep_merge_config', 'is_async': False, 'signature': '(base: Dict[str, Any] | None, override: Dict[str, Any] | None) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0006_deep_merge_config() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_deep_merge_config', 'is_async': False, 'signature': '(base: Dict[str, Any] | None, override: Dict[str, Any] | None) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0006_deep_merge_config() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_deep_merge_config', 'is_async': False, 'signature': '(base: Dict[str, Any] | None, override: Dict[str, Any] | None) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0007_resolve_path() -> None:
    assert_function_snapshot(SOURCE_FILE, '_resolve_path', {'qualname': '_resolve_path', 'is_async': False, 'signature': '(value: Any, *, default: Path, base_root: Path) -> Path', 'occurrence': 1})


def test_behavior_positive_1__0007_resolve_path() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_resolve_path', 'is_async': False, 'signature': '(value: Any, *, default: Path, base_root: Path) -> Path', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0007_resolve_path() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_resolve_path', 'is_async': False, 'signature': '(value: Any, *, default: Path, base_root: Path) -> Path', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0007_resolve_path() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_resolve_path', 'is_async': False, 'signature': '(value: Any, *, default: Path, base_root: Path) -> Path', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0007_resolve_path() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_resolve_path', 'is_async': False, 'signature': '(value: Any, *, default: Path, base_root: Path) -> Path', 'occurrence': 1}, variant=2)


def test_function_snapshot__0008_resolve_workspace_base_path() -> None:
    assert_function_snapshot(SOURCE_FILE, '_resolve_workspace_base_path', {'qualname': '_resolve_workspace_base_path', 'is_async': False, 'signature': '(config: Dict[str, Any]) -> Path', 'occurrence': 1})


def test_behavior_positive_1__0008_resolve_workspace_base_path() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_resolve_workspace_base_path', 'is_async': False, 'signature': '(config: Dict[str, Any]) -> Path', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0008_resolve_workspace_base_path() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_resolve_workspace_base_path', 'is_async': False, 'signature': '(config: Dict[str, Any]) -> Path', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0008_resolve_workspace_base_path() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_resolve_workspace_base_path', 'is_async': False, 'signature': '(config: Dict[str, Any]) -> Path', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0008_resolve_workspace_base_path() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_resolve_workspace_base_path', 'is_async': False, 'signature': '(config: Dict[str, Any]) -> Path', 'occurrence': 1}, variant=2)


def test_function_snapshot__0009_resolve_workspace_config_path() -> None:
    assert_function_snapshot(SOURCE_FILE, '_resolve_workspace_config_path', {'qualname': '_resolve_workspace_config_path', 'is_async': False, 'signature': '(config: Dict[str, Any]) -> Path', 'occurrence': 1})


def test_behavior_positive_1__0009_resolve_workspace_config_path() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_resolve_workspace_config_path', 'is_async': False, 'signature': '(config: Dict[str, Any]) -> Path', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0009_resolve_workspace_config_path() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_resolve_workspace_config_path', 'is_async': False, 'signature': '(config: Dict[str, Any]) -> Path', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0009_resolve_workspace_config_path() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_resolve_workspace_config_path', 'is_async': False, 'signature': '(config: Dict[str, Any]) -> Path', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0009_resolve_workspace_config_path() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_resolve_workspace_config_path', 'is_async': False, 'signature': '(config: Dict[str, Any]) -> Path', 'occurrence': 1}, variant=2)


def test_function_snapshot__0010_build_effective_config() -> None:
    assert_function_snapshot(SOURCE_FILE, 'build_effective_config', {'qualname': 'build_effective_config', 'is_async': False, 'signature': '(config: Dict[str, Any] | None) -> Dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0010_build_effective_config() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'build_effective_config', 'is_async': False, 'signature': '(config: Dict[str, Any] | None) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0010_build_effective_config() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'build_effective_config', 'is_async': False, 'signature': '(config: Dict[str, Any] | None) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0010_build_effective_config() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'build_effective_config', 'is_async': False, 'signature': '(config: Dict[str, Any] | None) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0010_build_effective_config() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'build_effective_config', 'is_async': False, 'signature': '(config: Dict[str, Any] | None) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0011_compact_config() -> None:
    assert_function_snapshot(SOURCE_FILE, 'compact_config', {'qualname': 'compact_config', 'is_async': False, 'signature': '(config: Dict[str, Any] | None) -> Dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0011_compact_config() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'compact_config', 'is_async': False, 'signature': '(config: Dict[str, Any] | None) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0011_compact_config() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'compact_config', 'is_async': False, 'signature': '(config: Dict[str, Any] | None) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0011_compact_config() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'compact_config', 'is_async': False, 'signature': '(config: Dict[str, Any] | None) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0011_compact_config() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'compact_config', 'is_async': False, 'signature': '(config: Dict[str, Any] | None) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0012_get_visible_config() -> None:
    assert_function_snapshot(SOURCE_FILE, 'get_visible_config', {'qualname': 'get_visible_config', 'is_async': False, 'signature': '(config: Dict[str, Any] | None) -> Dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0012_get_visible_config() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_visible_config', 'is_async': False, 'signature': '(config: Dict[str, Any] | None) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0012_get_visible_config() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_visible_config', 'is_async': False, 'signature': '(config: Dict[str, Any] | None) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0012_get_visible_config() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_visible_config', 'is_async': False, 'signature': '(config: Dict[str, Any] | None) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0012_get_visible_config() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_visible_config', 'is_async': False, 'signature': '(config: Dict[str, Any] | None) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0013_load_local_config() -> None:
    assert_function_snapshot(SOURCE_FILE, 'load_local_config', {'qualname': 'load_local_config', 'is_async': False, 'signature': '(*, include_database: bool = True)', 'occurrence': 1})


def test_behavior_positive_1__0013_load_local_config() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'load_local_config', 'is_async': False, 'signature': '(*, include_database: bool = True)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0013_load_local_config() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'load_local_config', 'is_async': False, 'signature': '(*, include_database: bool = True)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0013_load_local_config() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'load_local_config', 'is_async': False, 'signature': '(*, include_database: bool = True)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0013_load_local_config() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'load_local_config', 'is_async': False, 'signature': '(*, include_database: bool = True)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0014_get_base_config_path() -> None:
    assert_function_snapshot(SOURCE_FILE, 'get_base_config_path', {'qualname': 'get_base_config_path', 'is_async': False, 'signature': '() -> Path', 'occurrence': 1})


def test_behavior_positive_1__0014_get_base_config_path() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_base_config_path', 'is_async': False, 'signature': '() -> Path', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0014_get_base_config_path() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_base_config_path', 'is_async': False, 'signature': '() -> Path', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0014_get_base_config_path() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_base_config_path', 'is_async': False, 'signature': '() -> Path', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0014_get_base_config_path() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_base_config_path', 'is_async': False, 'signature': '() -> Path', 'occurrence': 1}, variant=2)


def test_function_snapshot__0015_get_workspace_config_path() -> None:
    assert_function_snapshot(SOURCE_FILE, 'get_workspace_config_path', {'qualname': 'get_workspace_config_path', 'is_async': False, 'signature': '() -> Path', 'occurrence': 1})


def test_behavior_positive_1__0015_get_workspace_config_path() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_workspace_config_path', 'is_async': False, 'signature': '() -> Path', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0015_get_workspace_config_path() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_workspace_config_path', 'is_async': False, 'signature': '() -> Path', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0015_get_workspace_config_path() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_workspace_config_path', 'is_async': False, 'signature': '() -> Path', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0015_get_workspace_config_path() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_workspace_config_path', 'is_async': False, 'signature': '() -> Path', 'occurrence': 1}, variant=2)


def test_function_snapshot__0016_get_local_config_path() -> None:
    assert_function_snapshot(SOURCE_FILE, 'get_local_config_path', {'qualname': 'get_local_config_path', 'is_async': False, 'signature': '() -> Path', 'occurrence': 1})


def test_behavior_positive_1__0016_get_local_config_path() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_local_config_path', 'is_async': False, 'signature': '() -> Path', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0016_get_local_config_path() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_local_config_path', 'is_async': False, 'signature': '() -> Path', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0016_get_local_config_path() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_local_config_path', 'is_async': False, 'signature': '() -> Path', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0016_get_local_config_path() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_local_config_path', 'is_async': False, 'signature': '() -> Path', 'occurrence': 1}, variant=2)


def test_function_snapshot__0017_read_local_config() -> None:
    assert_function_snapshot(SOURCE_FILE, 'read_local_config', {'qualname': 'read_local_config', 'is_async': False, 'signature': '() -> Dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0017_read_local_config() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'read_local_config', 'is_async': False, 'signature': '() -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0017_read_local_config() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'read_local_config', 'is_async': False, 'signature': '() -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0017_read_local_config() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'read_local_config', 'is_async': False, 'signature': '() -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0017_read_local_config() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'read_local_config', 'is_async': False, 'signature': '() -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0018_write_local_config() -> None:
    assert_function_snapshot(SOURCE_FILE, 'write_local_config', {'qualname': 'write_local_config', 'is_async': False, 'signature': '(config: Dict[str, Any]) -> Dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0018_write_local_config() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'write_local_config', 'is_async': False, 'signature': '(config: Dict[str, Any]) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0018_write_local_config() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'write_local_config', 'is_async': False, 'signature': '(config: Dict[str, Any]) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0018_write_local_config() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'write_local_config', 'is_async': False, 'signature': '(config: Dict[str, Any]) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0018_write_local_config() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'write_local_config', 'is_async': False, 'signature': '(config: Dict[str, Any]) -> Dict[str, Any]', 'occurrence': 1}, variant=2)
