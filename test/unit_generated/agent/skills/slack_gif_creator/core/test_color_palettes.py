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

MODULE_PATH = "src.agent.skills.slack-gif-creator.core.color_palettes"
SOURCE_FILE = "src/agent/skills/slack-gif-creator/core/color_palettes.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['get_palette', 'get_text_color_for_background', 'get_complementary_color', 'lighten_color', 'darken_color', 'blend_colors', 'create_gradient_colors', 'get_impact_color', 'get_emoji_palette']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'get_palette', 'is_async': False, 'signature': "(name: str = 'vibrant') -> dict", 'occurrence': 1}, {'qualname': 'get_text_color_for_background', 'is_async': False, 'signature': '(bg_color: tuple[int, int, int]) -> tuple[int, int, int]', 'occurrence': 1}, {'qualname': 'get_complementary_color', 'is_async': False, 'signature': '(color: tuple[int, int, int]) -> tuple[int, int, int]', 'occurrence': 1}, {'qualname': 'lighten_color', 'is_async': False, 'signature': '(color: tuple[int, int, int], amount: float = 0.3) -> tuple[int, int, int]', 'occurrence': 1}, {'qualname': 'darken_color', 'is_async': False, 'signature': '(color: tuple[int, int, int], amount: float = 0.3) -> tuple[int, int, int]', 'occurrence': 1}, {'qualname': 'blend_colors', 'is_async': False, 'signature': '(color1: tuple[int, int, int], color2: tuple[int, int, int], ratio: float = 0.5) -> tuple[int, int, int]', 'occurrence': 1}, {'qualname': 'create_gradient_colors', 'is_async': False, 'signature': '(start_color: tuple[int, int, int], end_color: tuple[int, int, int], steps: int) -> list[tuple[int, int, int]]', 'occurrence': 1}, {'qualname': 'get_impact_color', 'is_async': False, 'signature': "(effect_type: str = 'flash') -> tuple[int, int, int]", 'occurrence': 1}, {'qualname': 'get_emoji_palette', 'is_async': False, 'signature': "(name: str = 'simple') -> list[tuple[int, int, int]]", 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_get_palette() -> None:
    assert_function_snapshot(SOURCE_FILE, 'get_palette', {'qualname': 'get_palette', 'is_async': False, 'signature': "(name: str = 'vibrant') -> dict", 'occurrence': 1})


def test_behavior_positive_1__0001_get_palette() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_palette', 'is_async': False, 'signature': "(name: str = 'vibrant') -> dict", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_get_palette() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_palette', 'is_async': False, 'signature': "(name: str = 'vibrant') -> dict", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_get_palette() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_palette', 'is_async': False, 'signature': "(name: str = 'vibrant') -> dict", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_get_palette() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_palette', 'is_async': False, 'signature': "(name: str = 'vibrant') -> dict", 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_get_text_color_for_background() -> None:
    assert_function_snapshot(SOURCE_FILE, 'get_text_color_for_background', {'qualname': 'get_text_color_for_background', 'is_async': False, 'signature': '(bg_color: tuple[int, int, int]) -> tuple[int, int, int]', 'occurrence': 1})


def test_behavior_positive_1__0002_get_text_color_for_background() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_text_color_for_background', 'is_async': False, 'signature': '(bg_color: tuple[int, int, int]) -> tuple[int, int, int]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_get_text_color_for_background() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_text_color_for_background', 'is_async': False, 'signature': '(bg_color: tuple[int, int, int]) -> tuple[int, int, int]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_get_text_color_for_background() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_text_color_for_background', 'is_async': False, 'signature': '(bg_color: tuple[int, int, int]) -> tuple[int, int, int]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_get_text_color_for_background() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_text_color_for_background', 'is_async': False, 'signature': '(bg_color: tuple[int, int, int]) -> tuple[int, int, int]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_get_complementary_color() -> None:
    assert_function_snapshot(SOURCE_FILE, 'get_complementary_color', {'qualname': 'get_complementary_color', 'is_async': False, 'signature': '(color: tuple[int, int, int]) -> tuple[int, int, int]', 'occurrence': 1})


def test_behavior_positive_1__0003_get_complementary_color() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_complementary_color', 'is_async': False, 'signature': '(color: tuple[int, int, int]) -> tuple[int, int, int]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_get_complementary_color() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_complementary_color', 'is_async': False, 'signature': '(color: tuple[int, int, int]) -> tuple[int, int, int]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_get_complementary_color() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_complementary_color', 'is_async': False, 'signature': '(color: tuple[int, int, int]) -> tuple[int, int, int]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_get_complementary_color() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_complementary_color', 'is_async': False, 'signature': '(color: tuple[int, int, int]) -> tuple[int, int, int]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_lighten_color() -> None:
    assert_function_snapshot(SOURCE_FILE, 'lighten_color', {'qualname': 'lighten_color', 'is_async': False, 'signature': '(color: tuple[int, int, int], amount: float = 0.3) -> tuple[int, int, int]', 'occurrence': 1})


def test_behavior_positive_1__0004_lighten_color() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'lighten_color', 'is_async': False, 'signature': '(color: tuple[int, int, int], amount: float = 0.3) -> tuple[int, int, int]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_lighten_color() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'lighten_color', 'is_async': False, 'signature': '(color: tuple[int, int, int], amount: float = 0.3) -> tuple[int, int, int]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_lighten_color() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'lighten_color', 'is_async': False, 'signature': '(color: tuple[int, int, int], amount: float = 0.3) -> tuple[int, int, int]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_lighten_color() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'lighten_color', 'is_async': False, 'signature': '(color: tuple[int, int, int], amount: float = 0.3) -> tuple[int, int, int]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_darken_color() -> None:
    assert_function_snapshot(SOURCE_FILE, 'darken_color', {'qualname': 'darken_color', 'is_async': False, 'signature': '(color: tuple[int, int, int], amount: float = 0.3) -> tuple[int, int, int]', 'occurrence': 1})


def test_behavior_positive_1__0005_darken_color() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'darken_color', 'is_async': False, 'signature': '(color: tuple[int, int, int], amount: float = 0.3) -> tuple[int, int, int]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_darken_color() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'darken_color', 'is_async': False, 'signature': '(color: tuple[int, int, int], amount: float = 0.3) -> tuple[int, int, int]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_darken_color() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'darken_color', 'is_async': False, 'signature': '(color: tuple[int, int, int], amount: float = 0.3) -> tuple[int, int, int]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_darken_color() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'darken_color', 'is_async': False, 'signature': '(color: tuple[int, int, int], amount: float = 0.3) -> tuple[int, int, int]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0006_blend_colors() -> None:
    assert_function_snapshot(SOURCE_FILE, 'blend_colors', {'qualname': 'blend_colors', 'is_async': False, 'signature': '(color1: tuple[int, int, int], color2: tuple[int, int, int], ratio: float = 0.5) -> tuple[int, int, int]', 'occurrence': 1})


def test_behavior_positive_1__0006_blend_colors() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'blend_colors', 'is_async': False, 'signature': '(color1: tuple[int, int, int], color2: tuple[int, int, int], ratio: float = 0.5) -> tuple[int, int, int]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0006_blend_colors() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'blend_colors', 'is_async': False, 'signature': '(color1: tuple[int, int, int], color2: tuple[int, int, int], ratio: float = 0.5) -> tuple[int, int, int]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0006_blend_colors() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'blend_colors', 'is_async': False, 'signature': '(color1: tuple[int, int, int], color2: tuple[int, int, int], ratio: float = 0.5) -> tuple[int, int, int]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0006_blend_colors() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'blend_colors', 'is_async': False, 'signature': '(color1: tuple[int, int, int], color2: tuple[int, int, int], ratio: float = 0.5) -> tuple[int, int, int]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0007_create_gradient_colors() -> None:
    assert_function_snapshot(SOURCE_FILE, 'create_gradient_colors', {'qualname': 'create_gradient_colors', 'is_async': False, 'signature': '(start_color: tuple[int, int, int], end_color: tuple[int, int, int], steps: int) -> list[tuple[int, int, int]]', 'occurrence': 1})


def test_behavior_positive_1__0007_create_gradient_colors() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_gradient_colors', 'is_async': False, 'signature': '(start_color: tuple[int, int, int], end_color: tuple[int, int, int], steps: int) -> list[tuple[int, int, int]]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0007_create_gradient_colors() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_gradient_colors', 'is_async': False, 'signature': '(start_color: tuple[int, int, int], end_color: tuple[int, int, int], steps: int) -> list[tuple[int, int, int]]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0007_create_gradient_colors() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_gradient_colors', 'is_async': False, 'signature': '(start_color: tuple[int, int, int], end_color: tuple[int, int, int], steps: int) -> list[tuple[int, int, int]]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0007_create_gradient_colors() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_gradient_colors', 'is_async': False, 'signature': '(start_color: tuple[int, int, int], end_color: tuple[int, int, int], steps: int) -> list[tuple[int, int, int]]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0008_get_impact_color() -> None:
    assert_function_snapshot(SOURCE_FILE, 'get_impact_color', {'qualname': 'get_impact_color', 'is_async': False, 'signature': "(effect_type: str = 'flash') -> tuple[int, int, int]", 'occurrence': 1})


def test_behavior_positive_1__0008_get_impact_color() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_impact_color', 'is_async': False, 'signature': "(effect_type: str = 'flash') -> tuple[int, int, int]", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0008_get_impact_color() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_impact_color', 'is_async': False, 'signature': "(effect_type: str = 'flash') -> tuple[int, int, int]", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0008_get_impact_color() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_impact_color', 'is_async': False, 'signature': "(effect_type: str = 'flash') -> tuple[int, int, int]", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0008_get_impact_color() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_impact_color', 'is_async': False, 'signature': "(effect_type: str = 'flash') -> tuple[int, int, int]", 'occurrence': 1}, variant=2)


def test_function_snapshot__0009_get_emoji_palette() -> None:
    assert_function_snapshot(SOURCE_FILE, 'get_emoji_palette', {'qualname': 'get_emoji_palette', 'is_async': False, 'signature': "(name: str = 'simple') -> list[tuple[int, int, int]]", 'occurrence': 1})


def test_behavior_positive_1__0009_get_emoji_palette() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_emoji_palette', 'is_async': False, 'signature': "(name: str = 'simple') -> list[tuple[int, int, int]]", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0009_get_emoji_palette() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_emoji_palette', 'is_async': False, 'signature': "(name: str = 'simple') -> list[tuple[int, int, int]]", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0009_get_emoji_palette() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_emoji_palette', 'is_async': False, 'signature': "(name: str = 'simple') -> list[tuple[int, int, int]]", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0009_get_emoji_palette() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_emoji_palette', 'is_async': False, 'signature': "(name: str = 'simple') -> list[tuple[int, int, int]]", 'occurrence': 1}, variant=2)
