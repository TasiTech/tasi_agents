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

MODULE_PATH = "src.agent.skills.slack-gif-creator.core.easing"
SOURCE_FILE = "src/agent/skills/slack-gif-creator/core/easing.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['linear', 'ease_in_quad', 'ease_out_quad', 'ease_in_out_quad', 'ease_in_cubic', 'ease_out_cubic', 'ease_in_out_cubic', 'ease_in_bounce', 'ease_out_bounce', 'ease_in_out_bounce', 'ease_in_elastic', 'ease_out_elastic', 'ease_in_out_elastic', 'get_easing', 'interpolate', 'ease_back_in', 'ease_back_out', 'ease_back_in_out', 'apply_squash_stretch', 'calculate_arc_motion']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'linear', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1}, {'qualname': 'ease_in_quad', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1}, {'qualname': 'ease_out_quad', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1}, {'qualname': 'ease_in_out_quad', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1}, {'qualname': 'ease_in_cubic', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1}, {'qualname': 'ease_out_cubic', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1}, {'qualname': 'ease_in_out_cubic', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1}, {'qualname': 'ease_in_bounce', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1}, {'qualname': 'ease_out_bounce', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1}, {'qualname': 'ease_in_out_bounce', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1}, {'qualname': 'ease_in_elastic', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1}, {'qualname': 'ease_out_elastic', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1}, {'qualname': 'ease_in_out_elastic', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1}, {'qualname': 'get_easing', 'is_async': False, 'signature': "(name: str = 'linear')", 'occurrence': 1}, {'qualname': 'interpolate', 'is_async': False, 'signature': "(start: float, end: float, t: float, easing: str = 'linear') -> float", 'occurrence': 1}, {'qualname': 'ease_back_in', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1}, {'qualname': 'ease_back_out', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1}, {'qualname': 'ease_back_in_out', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1}, {'qualname': 'apply_squash_stretch', 'is_async': False, 'signature': "(base_scale: tuple[float, float], intensity: float, direction: str = 'vertical') -> tuple[float, float]", 'occurrence': 1}, {'qualname': 'calculate_arc_motion', 'is_async': False, 'signature': '(start: tuple[float, float], end: tuple[float, float], height: float, t: float) -> tuple[float, float]', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_linear() -> None:
    assert_function_snapshot(SOURCE_FILE, 'linear', {'qualname': 'linear', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1})


def test_behavior_positive_1__0001_linear() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'linear', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_linear() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'linear', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_linear() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'linear', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_linear() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'linear', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_ease_in_quad() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ease_in_quad', {'qualname': 'ease_in_quad', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1})


def test_behavior_positive_1__0002_ease_in_quad() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ease_in_quad', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_ease_in_quad() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ease_in_quad', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_ease_in_quad() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ease_in_quad', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_ease_in_quad() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ease_in_quad', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_ease_out_quad() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ease_out_quad', {'qualname': 'ease_out_quad', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1})


def test_behavior_positive_1__0003_ease_out_quad() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ease_out_quad', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_ease_out_quad() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ease_out_quad', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_ease_out_quad() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ease_out_quad', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_ease_out_quad() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ease_out_quad', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_ease_in_out_quad() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ease_in_out_quad', {'qualname': 'ease_in_out_quad', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1})


def test_behavior_positive_1__0004_ease_in_out_quad() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ease_in_out_quad', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_ease_in_out_quad() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ease_in_out_quad', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_ease_in_out_quad() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ease_in_out_quad', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_ease_in_out_quad() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ease_in_out_quad', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_ease_in_cubic() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ease_in_cubic', {'qualname': 'ease_in_cubic', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1})


def test_behavior_positive_1__0005_ease_in_cubic() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ease_in_cubic', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_ease_in_cubic() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ease_in_cubic', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_ease_in_cubic() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ease_in_cubic', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_ease_in_cubic() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ease_in_cubic', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1}, variant=2)


def test_function_snapshot__0006_ease_out_cubic() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ease_out_cubic', {'qualname': 'ease_out_cubic', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1})


def test_behavior_positive_1__0006_ease_out_cubic() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ease_out_cubic', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0006_ease_out_cubic() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ease_out_cubic', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0006_ease_out_cubic() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ease_out_cubic', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0006_ease_out_cubic() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ease_out_cubic', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1}, variant=2)


def test_function_snapshot__0007_ease_in_out_cubic() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ease_in_out_cubic', {'qualname': 'ease_in_out_cubic', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1})


def test_behavior_positive_1__0007_ease_in_out_cubic() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ease_in_out_cubic', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0007_ease_in_out_cubic() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ease_in_out_cubic', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0007_ease_in_out_cubic() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ease_in_out_cubic', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0007_ease_in_out_cubic() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ease_in_out_cubic', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1}, variant=2)


def test_function_snapshot__0008_ease_in_bounce() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ease_in_bounce', {'qualname': 'ease_in_bounce', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1})


def test_behavior_positive_1__0008_ease_in_bounce() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ease_in_bounce', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0008_ease_in_bounce() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ease_in_bounce', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0008_ease_in_bounce() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ease_in_bounce', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0008_ease_in_bounce() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ease_in_bounce', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1}, variant=2)


def test_function_snapshot__0009_ease_out_bounce() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ease_out_bounce', {'qualname': 'ease_out_bounce', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1})


def test_behavior_positive_1__0009_ease_out_bounce() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ease_out_bounce', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0009_ease_out_bounce() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ease_out_bounce', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0009_ease_out_bounce() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ease_out_bounce', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0009_ease_out_bounce() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ease_out_bounce', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1}, variant=2)


def test_function_snapshot__0010_ease_in_out_bounce() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ease_in_out_bounce', {'qualname': 'ease_in_out_bounce', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1})


def test_behavior_positive_1__0010_ease_in_out_bounce() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ease_in_out_bounce', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0010_ease_in_out_bounce() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ease_in_out_bounce', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0010_ease_in_out_bounce() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ease_in_out_bounce', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0010_ease_in_out_bounce() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ease_in_out_bounce', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1}, variant=2)


def test_function_snapshot__0011_ease_in_elastic() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ease_in_elastic', {'qualname': 'ease_in_elastic', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1})


def test_behavior_positive_1__0011_ease_in_elastic() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ease_in_elastic', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0011_ease_in_elastic() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ease_in_elastic', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0011_ease_in_elastic() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ease_in_elastic', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0011_ease_in_elastic() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ease_in_elastic', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1}, variant=2)


def test_function_snapshot__0012_ease_out_elastic() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ease_out_elastic', {'qualname': 'ease_out_elastic', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1})


def test_behavior_positive_1__0012_ease_out_elastic() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ease_out_elastic', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0012_ease_out_elastic() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ease_out_elastic', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0012_ease_out_elastic() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ease_out_elastic', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0012_ease_out_elastic() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ease_out_elastic', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1}, variant=2)


def test_function_snapshot__0013_ease_in_out_elastic() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ease_in_out_elastic', {'qualname': 'ease_in_out_elastic', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1})


def test_behavior_positive_1__0013_ease_in_out_elastic() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ease_in_out_elastic', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0013_ease_in_out_elastic() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ease_in_out_elastic', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0013_ease_in_out_elastic() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ease_in_out_elastic', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0013_ease_in_out_elastic() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ease_in_out_elastic', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1}, variant=2)


def test_function_snapshot__0014_get_easing() -> None:
    assert_function_snapshot(SOURCE_FILE, 'get_easing', {'qualname': 'get_easing', 'is_async': False, 'signature': "(name: str = 'linear')", 'occurrence': 1})


def test_behavior_positive_1__0014_get_easing() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_easing', 'is_async': False, 'signature': "(name: str = 'linear')", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0014_get_easing() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_easing', 'is_async': False, 'signature': "(name: str = 'linear')", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0014_get_easing() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_easing', 'is_async': False, 'signature': "(name: str = 'linear')", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0014_get_easing() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_easing', 'is_async': False, 'signature': "(name: str = 'linear')", 'occurrence': 1}, variant=2)


def test_function_snapshot__0015_interpolate() -> None:
    assert_function_snapshot(SOURCE_FILE, 'interpolate', {'qualname': 'interpolate', 'is_async': False, 'signature': "(start: float, end: float, t: float, easing: str = 'linear') -> float", 'occurrence': 1})


def test_behavior_positive_1__0015_interpolate() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'interpolate', 'is_async': False, 'signature': "(start: float, end: float, t: float, easing: str = 'linear') -> float", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0015_interpolate() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'interpolate', 'is_async': False, 'signature': "(start: float, end: float, t: float, easing: str = 'linear') -> float", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0015_interpolate() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'interpolate', 'is_async': False, 'signature': "(start: float, end: float, t: float, easing: str = 'linear') -> float", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0015_interpolate() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'interpolate', 'is_async': False, 'signature': "(start: float, end: float, t: float, easing: str = 'linear') -> float", 'occurrence': 1}, variant=2)


def test_function_snapshot__0016_ease_back_in() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ease_back_in', {'qualname': 'ease_back_in', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1})


def test_behavior_positive_1__0016_ease_back_in() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ease_back_in', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0016_ease_back_in() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ease_back_in', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0016_ease_back_in() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ease_back_in', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0016_ease_back_in() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ease_back_in', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1}, variant=2)


def test_function_snapshot__0017_ease_back_out() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ease_back_out', {'qualname': 'ease_back_out', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1})


def test_behavior_positive_1__0017_ease_back_out() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ease_back_out', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0017_ease_back_out() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ease_back_out', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0017_ease_back_out() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ease_back_out', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0017_ease_back_out() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ease_back_out', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1}, variant=2)


def test_function_snapshot__0018_ease_back_in_out() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ease_back_in_out', {'qualname': 'ease_back_in_out', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1})


def test_behavior_positive_1__0018_ease_back_in_out() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ease_back_in_out', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0018_ease_back_in_out() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ease_back_in_out', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0018_ease_back_in_out() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ease_back_in_out', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0018_ease_back_in_out() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ease_back_in_out', 'is_async': False, 'signature': '(t: float) -> float', 'occurrence': 1}, variant=2)


def test_function_snapshot__0019_apply_squash_stretch() -> None:
    assert_function_snapshot(SOURCE_FILE, 'apply_squash_stretch', {'qualname': 'apply_squash_stretch', 'is_async': False, 'signature': "(base_scale: tuple[float, float], intensity: float, direction: str = 'vertical') -> tuple[float, float]", 'occurrence': 1})


def test_behavior_positive_1__0019_apply_squash_stretch() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'apply_squash_stretch', 'is_async': False, 'signature': "(base_scale: tuple[float, float], intensity: float, direction: str = 'vertical') -> tuple[float, float]", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0019_apply_squash_stretch() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'apply_squash_stretch', 'is_async': False, 'signature': "(base_scale: tuple[float, float], intensity: float, direction: str = 'vertical') -> tuple[float, float]", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0019_apply_squash_stretch() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'apply_squash_stretch', 'is_async': False, 'signature': "(base_scale: tuple[float, float], intensity: float, direction: str = 'vertical') -> tuple[float, float]", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0019_apply_squash_stretch() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'apply_squash_stretch', 'is_async': False, 'signature': "(base_scale: tuple[float, float], intensity: float, direction: str = 'vertical') -> tuple[float, float]", 'occurrence': 1}, variant=2)


def test_function_snapshot__0020_calculate_arc_motion() -> None:
    assert_function_snapshot(SOURCE_FILE, 'calculate_arc_motion', {'qualname': 'calculate_arc_motion', 'is_async': False, 'signature': '(start: tuple[float, float], end: tuple[float, float], height: float, t: float) -> tuple[float, float]', 'occurrence': 1})


def test_behavior_positive_1__0020_calculate_arc_motion() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'calculate_arc_motion', 'is_async': False, 'signature': '(start: tuple[float, float], end: tuple[float, float], height: float, t: float) -> tuple[float, float]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0020_calculate_arc_motion() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'calculate_arc_motion', 'is_async': False, 'signature': '(start: tuple[float, float], end: tuple[float, float], height: float, t: float) -> tuple[float, float]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0020_calculate_arc_motion() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'calculate_arc_motion', 'is_async': False, 'signature': '(start: tuple[float, float], end: tuple[float, float], height: float, t: float) -> tuple[float, float]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0020_calculate_arc_motion() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'calculate_arc_motion', 'is_async': False, 'signature': '(start: tuple[float, float], end: tuple[float, float], height: float, t: float) -> tuple[float, float]', 'occurrence': 1}, variant=2)
