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

MODULE_PATH = "src.agent.skills.tasi-travel.assets.map.app"
SOURCE_FILE = "src/agent/skills/tasi-travel/assets/map/app.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['_load_env_file_values', '_resolve_tencent_key', '_load_routes', '_safe_float', '_extract_point_lat_lng', '_normalize_legacy_mode', '_normalize_legacy_route_data', '_normalize_waypoint_itinerary_data', 'render_map_html', 'build_map_html', 'build_map_links', '_normalize_tencent_route_mode', '_haversine_meters', 'build_tencent_route_url', 'build_map_attachment_payload', 'main']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': '_load_env_file_values', 'is_async': False, 'signature': '(env_path: Path) -> Dict[str, str]', 'occurrence': 1}, {'qualname': '_resolve_tencent_key', 'is_async': False, 'signature': '(explicit_key: str | None = None, *, base_dir: Path | None = None) -> str', 'occurrence': 1}, {'qualname': '_load_routes', 'is_async': False, 'signature': '(routes_path: Path) -> Dict[str, Any]', 'occurrence': 1}, {'qualname': '_safe_float', 'is_async': False, 'signature': '(value: Any) -> float | None', 'occurrence': 1}, {'qualname': '_extract_point_lat_lng', 'is_async': False, 'signature': '(point: Dict[str, Any]) -> tuple[float | None, float | None]', 'occurrence': 1}, {'qualname': '_normalize_legacy_mode', 'is_async': False, 'signature': '(day: Dict[str, Any], start_point: Dict[str, Any], end_point: Dict[str, Any]) -> str', 'occurrence': 1}, {'qualname': '_normalize_legacy_route_data', 'is_async': False, 'signature': '(data: Dict[str, Any]) -> Dict[str, Any]', 'occurrence': 1}, {'qualname': '_normalize_waypoint_itinerary_data', 'is_async': False, 'signature': '(data: Dict[str, Any]) -> Dict[str, Any]', 'occurrence': 1}, {'qualname': 'render_map_html', 'is_async': False, 'signature': '(route_data: Dict[str, Any], *, title: str, template_path: Path | None = None, tencent_key: str | None = None) -> str', 'occurrence': 1}, {'qualname': 'build_map_html', 'is_async': False, 'signature': '(*, routes_path: Path, output_path: Path, title: str | None = None, tencent_key: str | None = None, overwrite: bool = False) -> Path', 'occurrence': 1}, {'qualname': 'build_map_links', 'is_async': False, 'signature': "(*, user_id: str, html_relative_path: str, api_base_url: str = 'http://127.0.0.1:10706') -> Dict[str, str]", 'occurrence': 1}, {'qualname': '_normalize_tencent_route_mode', 'is_async': False, 'signature': '(mode: str) -> str', 'occurrence': 1}, {'qualname': '_haversine_meters', 'is_async': False, 'signature': '(lat1: float, lng1: float, lat2: float, lng2: float) -> float', 'occurrence': 1}, {'qualname': 'build_tencent_route_url', 'is_async': False, 'signature': '(*, route_data: Dict[str, Any], referer: str | None = None) -> str', 'occurrence': 1}, {'qualname': 'build_map_attachment_payload', 'is_async': False, 'signature': "(*, user_id: str, html_relative_path: str, title: str, api_base_url: str = 'http://127.0.0.1:10706', route_data: Dict[str, Any] | None = None, tencent_referer: str | None = None) -> Dict[str, Any]", 'occurrence': 1}, {'qualname': 'main', 'is_async': False, 'signature': '() -> int', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_load_env_file_values() -> None:
    assert_function_snapshot(SOURCE_FILE, '_load_env_file_values', {'qualname': '_load_env_file_values', 'is_async': False, 'signature': '(env_path: Path) -> Dict[str, str]', 'occurrence': 1})


def test_behavior_positive_1__0001_load_env_file_values() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_load_env_file_values', 'is_async': False, 'signature': '(env_path: Path) -> Dict[str, str]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_load_env_file_values() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_load_env_file_values', 'is_async': False, 'signature': '(env_path: Path) -> Dict[str, str]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_load_env_file_values() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_load_env_file_values', 'is_async': False, 'signature': '(env_path: Path) -> Dict[str, str]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_load_env_file_values() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_load_env_file_values', 'is_async': False, 'signature': '(env_path: Path) -> Dict[str, str]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_resolve_tencent_key() -> None:
    assert_function_snapshot(SOURCE_FILE, '_resolve_tencent_key', {'qualname': '_resolve_tencent_key', 'is_async': False, 'signature': '(explicit_key: str | None = None, *, base_dir: Path | None = None) -> str', 'occurrence': 1})


def test_behavior_positive_1__0002_resolve_tencent_key() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_resolve_tencent_key', 'is_async': False, 'signature': '(explicit_key: str | None = None, *, base_dir: Path | None = None) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_resolve_tencent_key() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_resolve_tencent_key', 'is_async': False, 'signature': '(explicit_key: str | None = None, *, base_dir: Path | None = None) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_resolve_tencent_key() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_resolve_tencent_key', 'is_async': False, 'signature': '(explicit_key: str | None = None, *, base_dir: Path | None = None) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_resolve_tencent_key() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_resolve_tencent_key', 'is_async': False, 'signature': '(explicit_key: str | None = None, *, base_dir: Path | None = None) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_load_routes() -> None:
    assert_function_snapshot(SOURCE_FILE, '_load_routes', {'qualname': '_load_routes', 'is_async': False, 'signature': '(routes_path: Path) -> Dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0003_load_routes() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_load_routes', 'is_async': False, 'signature': '(routes_path: Path) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_load_routes() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_load_routes', 'is_async': False, 'signature': '(routes_path: Path) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_load_routes() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_load_routes', 'is_async': False, 'signature': '(routes_path: Path) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_load_routes() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_load_routes', 'is_async': False, 'signature': '(routes_path: Path) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_safe_float() -> None:
    assert_function_snapshot(SOURCE_FILE, '_safe_float', {'qualname': '_safe_float', 'is_async': False, 'signature': '(value: Any) -> float | None', 'occurrence': 1})


def test_behavior_positive_1__0004_safe_float() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_safe_float', 'is_async': False, 'signature': '(value: Any) -> float | None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_safe_float() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_safe_float', 'is_async': False, 'signature': '(value: Any) -> float | None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_safe_float() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_safe_float', 'is_async': False, 'signature': '(value: Any) -> float | None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_safe_float() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_safe_float', 'is_async': False, 'signature': '(value: Any) -> float | None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_extract_point_lat_lng() -> None:
    assert_function_snapshot(SOURCE_FILE, '_extract_point_lat_lng', {'qualname': '_extract_point_lat_lng', 'is_async': False, 'signature': '(point: Dict[str, Any]) -> tuple[float | None, float | None]', 'occurrence': 1})


def test_behavior_positive_1__0005_extract_point_lat_lng() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_extract_point_lat_lng', 'is_async': False, 'signature': '(point: Dict[str, Any]) -> tuple[float | None, float | None]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_extract_point_lat_lng() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_extract_point_lat_lng', 'is_async': False, 'signature': '(point: Dict[str, Any]) -> tuple[float | None, float | None]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_extract_point_lat_lng() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_extract_point_lat_lng', 'is_async': False, 'signature': '(point: Dict[str, Any]) -> tuple[float | None, float | None]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_extract_point_lat_lng() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_extract_point_lat_lng', 'is_async': False, 'signature': '(point: Dict[str, Any]) -> tuple[float | None, float | None]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0006_normalize_legacy_mode() -> None:
    assert_function_snapshot(SOURCE_FILE, '_normalize_legacy_mode', {'qualname': '_normalize_legacy_mode', 'is_async': False, 'signature': '(day: Dict[str, Any], start_point: Dict[str, Any], end_point: Dict[str, Any]) -> str', 'occurrence': 1})


def test_behavior_positive_1__0006_normalize_legacy_mode() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_normalize_legacy_mode', 'is_async': False, 'signature': '(day: Dict[str, Any], start_point: Dict[str, Any], end_point: Dict[str, Any]) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0006_normalize_legacy_mode() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_normalize_legacy_mode', 'is_async': False, 'signature': '(day: Dict[str, Any], start_point: Dict[str, Any], end_point: Dict[str, Any]) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0006_normalize_legacy_mode() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_normalize_legacy_mode', 'is_async': False, 'signature': '(day: Dict[str, Any], start_point: Dict[str, Any], end_point: Dict[str, Any]) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0006_normalize_legacy_mode() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_normalize_legacy_mode', 'is_async': False, 'signature': '(day: Dict[str, Any], start_point: Dict[str, Any], end_point: Dict[str, Any]) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0007_normalize_legacy_route_data() -> None:
    assert_function_snapshot(SOURCE_FILE, '_normalize_legacy_route_data', {'qualname': '_normalize_legacy_route_data', 'is_async': False, 'signature': '(data: Dict[str, Any]) -> Dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0007_normalize_legacy_route_data() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_normalize_legacy_route_data', 'is_async': False, 'signature': '(data: Dict[str, Any]) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0007_normalize_legacy_route_data() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_normalize_legacy_route_data', 'is_async': False, 'signature': '(data: Dict[str, Any]) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0007_normalize_legacy_route_data() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_normalize_legacy_route_data', 'is_async': False, 'signature': '(data: Dict[str, Any]) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0007_normalize_legacy_route_data() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_normalize_legacy_route_data', 'is_async': False, 'signature': '(data: Dict[str, Any]) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0008_normalize_waypoint_itinerary_data() -> None:
    assert_function_snapshot(SOURCE_FILE, '_normalize_waypoint_itinerary_data', {'qualname': '_normalize_waypoint_itinerary_data', 'is_async': False, 'signature': '(data: Dict[str, Any]) -> Dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0008_normalize_waypoint_itinerary_data() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_normalize_waypoint_itinerary_data', 'is_async': False, 'signature': '(data: Dict[str, Any]) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0008_normalize_waypoint_itinerary_data() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_normalize_waypoint_itinerary_data', 'is_async': False, 'signature': '(data: Dict[str, Any]) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0008_normalize_waypoint_itinerary_data() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_normalize_waypoint_itinerary_data', 'is_async': False, 'signature': '(data: Dict[str, Any]) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0008_normalize_waypoint_itinerary_data() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_normalize_waypoint_itinerary_data', 'is_async': False, 'signature': '(data: Dict[str, Any]) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0009_render_map_html() -> None:
    assert_function_snapshot(SOURCE_FILE, 'render_map_html', {'qualname': 'render_map_html', 'is_async': False, 'signature': '(route_data: Dict[str, Any], *, title: str, template_path: Path | None = None, tencent_key: str | None = None) -> str', 'occurrence': 1})


def test_behavior_positive_1__0009_render_map_html() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'render_map_html', 'is_async': False, 'signature': '(route_data: Dict[str, Any], *, title: str, template_path: Path | None = None, tencent_key: str | None = None) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0009_render_map_html() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'render_map_html', 'is_async': False, 'signature': '(route_data: Dict[str, Any], *, title: str, template_path: Path | None = None, tencent_key: str | None = None) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0009_render_map_html() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'render_map_html', 'is_async': False, 'signature': '(route_data: Dict[str, Any], *, title: str, template_path: Path | None = None, tencent_key: str | None = None) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0009_render_map_html() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'render_map_html', 'is_async': False, 'signature': '(route_data: Dict[str, Any], *, title: str, template_path: Path | None = None, tencent_key: str | None = None) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0010_build_map_html() -> None:
    assert_function_snapshot(SOURCE_FILE, 'build_map_html', {'qualname': 'build_map_html', 'is_async': False, 'signature': '(*, routes_path: Path, output_path: Path, title: str | None = None, tencent_key: str | None = None, overwrite: bool = False) -> Path', 'occurrence': 1})


def test_behavior_positive_1__0010_build_map_html() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'build_map_html', 'is_async': False, 'signature': '(*, routes_path: Path, output_path: Path, title: str | None = None, tencent_key: str | None = None, overwrite: bool = False) -> Path', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0010_build_map_html() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'build_map_html', 'is_async': False, 'signature': '(*, routes_path: Path, output_path: Path, title: str | None = None, tencent_key: str | None = None, overwrite: bool = False) -> Path', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0010_build_map_html() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'build_map_html', 'is_async': False, 'signature': '(*, routes_path: Path, output_path: Path, title: str | None = None, tencent_key: str | None = None, overwrite: bool = False) -> Path', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0010_build_map_html() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'build_map_html', 'is_async': False, 'signature': '(*, routes_path: Path, output_path: Path, title: str | None = None, tencent_key: str | None = None, overwrite: bool = False) -> Path', 'occurrence': 1}, variant=2)


def test_function_snapshot__0011_build_map_links() -> None:
    assert_function_snapshot(SOURCE_FILE, 'build_map_links', {'qualname': 'build_map_links', 'is_async': False, 'signature': "(*, user_id: str, html_relative_path: str, api_base_url: str = 'http://127.0.0.1:10706') -> Dict[str, str]", 'occurrence': 1})


def test_behavior_positive_1__0011_build_map_links() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'build_map_links', 'is_async': False, 'signature': "(*, user_id: str, html_relative_path: str, api_base_url: str = 'http://127.0.0.1:10706') -> Dict[str, str]", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0011_build_map_links() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'build_map_links', 'is_async': False, 'signature': "(*, user_id: str, html_relative_path: str, api_base_url: str = 'http://127.0.0.1:10706') -> Dict[str, str]", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0011_build_map_links() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'build_map_links', 'is_async': False, 'signature': "(*, user_id: str, html_relative_path: str, api_base_url: str = 'http://127.0.0.1:10706') -> Dict[str, str]", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0011_build_map_links() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'build_map_links', 'is_async': False, 'signature': "(*, user_id: str, html_relative_path: str, api_base_url: str = 'http://127.0.0.1:10706') -> Dict[str, str]", 'occurrence': 1}, variant=2)


def test_function_snapshot__0012_normalize_tencent_route_mode() -> None:
    assert_function_snapshot(SOURCE_FILE, '_normalize_tencent_route_mode', {'qualname': '_normalize_tencent_route_mode', 'is_async': False, 'signature': '(mode: str) -> str', 'occurrence': 1})


def test_behavior_positive_1__0012_normalize_tencent_route_mode() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_normalize_tencent_route_mode', 'is_async': False, 'signature': '(mode: str) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0012_normalize_tencent_route_mode() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_normalize_tencent_route_mode', 'is_async': False, 'signature': '(mode: str) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0012_normalize_tencent_route_mode() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_normalize_tencent_route_mode', 'is_async': False, 'signature': '(mode: str) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0012_normalize_tencent_route_mode() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_normalize_tencent_route_mode', 'is_async': False, 'signature': '(mode: str) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0013_haversine_meters() -> None:
    assert_function_snapshot(SOURCE_FILE, '_haversine_meters', {'qualname': '_haversine_meters', 'is_async': False, 'signature': '(lat1: float, lng1: float, lat2: float, lng2: float) -> float', 'occurrence': 1})


def test_behavior_positive_1__0013_haversine_meters() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_haversine_meters', 'is_async': False, 'signature': '(lat1: float, lng1: float, lat2: float, lng2: float) -> float', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0013_haversine_meters() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_haversine_meters', 'is_async': False, 'signature': '(lat1: float, lng1: float, lat2: float, lng2: float) -> float', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0013_haversine_meters() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_haversine_meters', 'is_async': False, 'signature': '(lat1: float, lng1: float, lat2: float, lng2: float) -> float', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0013_haversine_meters() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_haversine_meters', 'is_async': False, 'signature': '(lat1: float, lng1: float, lat2: float, lng2: float) -> float', 'occurrence': 1}, variant=2)


def test_function_snapshot__0014_build_tencent_route_url() -> None:
    assert_function_snapshot(SOURCE_FILE, 'build_tencent_route_url', {'qualname': 'build_tencent_route_url', 'is_async': False, 'signature': '(*, route_data: Dict[str, Any], referer: str | None = None) -> str', 'occurrence': 1})


def test_behavior_positive_1__0014_build_tencent_route_url() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'build_tencent_route_url', 'is_async': False, 'signature': '(*, route_data: Dict[str, Any], referer: str | None = None) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0014_build_tencent_route_url() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'build_tencent_route_url', 'is_async': False, 'signature': '(*, route_data: Dict[str, Any], referer: str | None = None) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0014_build_tencent_route_url() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'build_tencent_route_url', 'is_async': False, 'signature': '(*, route_data: Dict[str, Any], referer: str | None = None) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0014_build_tencent_route_url() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'build_tencent_route_url', 'is_async': False, 'signature': '(*, route_data: Dict[str, Any], referer: str | None = None) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0015_build_map_attachment_payload() -> None:
    assert_function_snapshot(SOURCE_FILE, 'build_map_attachment_payload', {'qualname': 'build_map_attachment_payload', 'is_async': False, 'signature': "(*, user_id: str, html_relative_path: str, title: str, api_base_url: str = 'http://127.0.0.1:10706', route_data: Dict[str, Any] | None = None, tencent_referer: str | None = None) -> Dict[str, Any]", 'occurrence': 1})


def test_behavior_positive_1__0015_build_map_attachment_payload() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'build_map_attachment_payload', 'is_async': False, 'signature': "(*, user_id: str, html_relative_path: str, title: str, api_base_url: str = 'http://127.0.0.1:10706', route_data: Dict[str, Any] | None = None, tencent_referer: str | None = None) -> Dict[str, Any]", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0015_build_map_attachment_payload() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'build_map_attachment_payload', 'is_async': False, 'signature': "(*, user_id: str, html_relative_path: str, title: str, api_base_url: str = 'http://127.0.0.1:10706', route_data: Dict[str, Any] | None = None, tencent_referer: str | None = None) -> Dict[str, Any]", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0015_build_map_attachment_payload() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'build_map_attachment_payload', 'is_async': False, 'signature': "(*, user_id: str, html_relative_path: str, title: str, api_base_url: str = 'http://127.0.0.1:10706', route_data: Dict[str, Any] | None = None, tencent_referer: str | None = None) -> Dict[str, Any]", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0015_build_map_attachment_payload() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'build_map_attachment_payload', 'is_async': False, 'signature': "(*, user_id: str, html_relative_path: str, title: str, api_base_url: str = 'http://127.0.0.1:10706', route_data: Dict[str, Any] | None = None, tencent_referer: str | None = None) -> Dict[str, Any]", 'occurrence': 1}, variant=2)


def test_function_snapshot__0016_main() -> None:
    assert_function_snapshot(SOURCE_FILE, 'main', {'qualname': 'main', 'is_async': False, 'signature': '() -> int', 'occurrence': 1})


def test_behavior_positive_1__0016_main() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'main', 'is_async': False, 'signature': '() -> int', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0016_main() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'main', 'is_async': False, 'signature': '() -> int', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0016_main() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'main', 'is_async': False, 'signature': '() -> int', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0016_main() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'main', 'is_async': False, 'signature': '() -> int', 'occurrence': 1}, variant=2)
