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

MODULE_PATH = "src.agent.skills.slack-gif-creator.core.typography"
SOURCE_FILE = "src/agent/skills/slack-gif-creator/core/typography.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['get_font', 'draw_text_with_outline', 'draw_text_with_shadow', 'draw_text_with_glow', 'draw_text_in_box', 'get_text_size', 'get_optimal_font_size', 'scale_font_for_frame']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'get_font', 'is_async': False, 'signature': '(size: int, bold: bool = False) -> ImageFont.FreeTypeFont', 'occurrence': 1}, {'qualname': 'draw_text_with_outline', 'is_async': False, 'signature': '(frame: Image.Image, text: str, position: tuple[int, int], font_size: int = 40, text_color: tuple[int, int, int] = (255, 255, 255), outline_color: tuple[int, int, int] = (0, 0, 0), outline_width: int = 3, centered: bool = False, bold: bool = True) -> Image.Image', 'occurrence': 1}, {'qualname': 'draw_text_with_shadow', 'is_async': False, 'signature': '(frame: Image.Image, text: str, position: tuple[int, int], font_size: int = 40, text_color: tuple[int, int, int] = (255, 255, 255), shadow_color: tuple[int, int, int] = (0, 0, 0), shadow_offset: tuple[int, int] = (3, 3), centered: bool = False, bold: bool = True) -> Image.Image', 'occurrence': 1}, {'qualname': 'draw_text_with_glow', 'is_async': False, 'signature': '(frame: Image.Image, text: str, position: tuple[int, int], font_size: int = 40, text_color: tuple[int, int, int] = (255, 255, 255), glow_color: tuple[int, int, int] = (255, 200, 0), glow_radius: int = 5, centered: bool = False, bold: bool = True) -> Image.Image', 'occurrence': 1}, {'qualname': 'draw_text_in_box', 'is_async': False, 'signature': '(frame: Image.Image, text: str, position: tuple[int, int], font_size: int = 40, text_color: tuple[int, int, int] = (255, 255, 255), box_color: tuple[int, int, int] = (0, 0, 0), box_alpha: float = 0.7, padding: int = 10, centered: bool = True, bold: bool = True) -> Image.Image', 'occurrence': 1}, {'qualname': 'get_text_size', 'is_async': False, 'signature': '(text: str, font_size: int, bold: bool = True) -> tuple[int, int]', 'occurrence': 1}, {'qualname': 'get_optimal_font_size', 'is_async': False, 'signature': '(text: str, max_width: int, max_height: int, start_size: int = 60) -> int', 'occurrence': 1}, {'qualname': 'scale_font_for_frame', 'is_async': False, 'signature': '(base_size: int, frame_width: int, frame_height: int) -> int', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_get_font() -> None:
    assert_function_snapshot(SOURCE_FILE, 'get_font', {'qualname': 'get_font', 'is_async': False, 'signature': '(size: int, bold: bool = False) -> ImageFont.FreeTypeFont', 'occurrence': 1})


def test_behavior_positive_1__0001_get_font() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_font', 'is_async': False, 'signature': '(size: int, bold: bool = False) -> ImageFont.FreeTypeFont', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_get_font() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_font', 'is_async': False, 'signature': '(size: int, bold: bool = False) -> ImageFont.FreeTypeFont', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_get_font() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_font', 'is_async': False, 'signature': '(size: int, bold: bool = False) -> ImageFont.FreeTypeFont', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_get_font() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_font', 'is_async': False, 'signature': '(size: int, bold: bool = False) -> ImageFont.FreeTypeFont', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_draw_text_with_outline() -> None:
    assert_function_snapshot(SOURCE_FILE, 'draw_text_with_outline', {'qualname': 'draw_text_with_outline', 'is_async': False, 'signature': '(frame: Image.Image, text: str, position: tuple[int, int], font_size: int = 40, text_color: tuple[int, int, int] = (255, 255, 255), outline_color: tuple[int, int, int] = (0, 0, 0), outline_width: int = 3, centered: bool = False, bold: bool = True) -> Image.Image', 'occurrence': 1})


def test_behavior_positive_1__0002_draw_text_with_outline() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'draw_text_with_outline', 'is_async': False, 'signature': '(frame: Image.Image, text: str, position: tuple[int, int], font_size: int = 40, text_color: tuple[int, int, int] = (255, 255, 255), outline_color: tuple[int, int, int] = (0, 0, 0), outline_width: int = 3, centered: bool = False, bold: bool = True) -> Image.Image', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_draw_text_with_outline() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'draw_text_with_outline', 'is_async': False, 'signature': '(frame: Image.Image, text: str, position: tuple[int, int], font_size: int = 40, text_color: tuple[int, int, int] = (255, 255, 255), outline_color: tuple[int, int, int] = (0, 0, 0), outline_width: int = 3, centered: bool = False, bold: bool = True) -> Image.Image', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_draw_text_with_outline() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'draw_text_with_outline', 'is_async': False, 'signature': '(frame: Image.Image, text: str, position: tuple[int, int], font_size: int = 40, text_color: tuple[int, int, int] = (255, 255, 255), outline_color: tuple[int, int, int] = (0, 0, 0), outline_width: int = 3, centered: bool = False, bold: bool = True) -> Image.Image', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_draw_text_with_outline() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'draw_text_with_outline', 'is_async': False, 'signature': '(frame: Image.Image, text: str, position: tuple[int, int], font_size: int = 40, text_color: tuple[int, int, int] = (255, 255, 255), outline_color: tuple[int, int, int] = (0, 0, 0), outline_width: int = 3, centered: bool = False, bold: bool = True) -> Image.Image', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_draw_text_with_shadow() -> None:
    assert_function_snapshot(SOURCE_FILE, 'draw_text_with_shadow', {'qualname': 'draw_text_with_shadow', 'is_async': False, 'signature': '(frame: Image.Image, text: str, position: tuple[int, int], font_size: int = 40, text_color: tuple[int, int, int] = (255, 255, 255), shadow_color: tuple[int, int, int] = (0, 0, 0), shadow_offset: tuple[int, int] = (3, 3), centered: bool = False, bold: bool = True) -> Image.Image', 'occurrence': 1})


def test_behavior_positive_1__0003_draw_text_with_shadow() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'draw_text_with_shadow', 'is_async': False, 'signature': '(frame: Image.Image, text: str, position: tuple[int, int], font_size: int = 40, text_color: tuple[int, int, int] = (255, 255, 255), shadow_color: tuple[int, int, int] = (0, 0, 0), shadow_offset: tuple[int, int] = (3, 3), centered: bool = False, bold: bool = True) -> Image.Image', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_draw_text_with_shadow() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'draw_text_with_shadow', 'is_async': False, 'signature': '(frame: Image.Image, text: str, position: tuple[int, int], font_size: int = 40, text_color: tuple[int, int, int] = (255, 255, 255), shadow_color: tuple[int, int, int] = (0, 0, 0), shadow_offset: tuple[int, int] = (3, 3), centered: bool = False, bold: bool = True) -> Image.Image', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_draw_text_with_shadow() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'draw_text_with_shadow', 'is_async': False, 'signature': '(frame: Image.Image, text: str, position: tuple[int, int], font_size: int = 40, text_color: tuple[int, int, int] = (255, 255, 255), shadow_color: tuple[int, int, int] = (0, 0, 0), shadow_offset: tuple[int, int] = (3, 3), centered: bool = False, bold: bool = True) -> Image.Image', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_draw_text_with_shadow() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'draw_text_with_shadow', 'is_async': False, 'signature': '(frame: Image.Image, text: str, position: tuple[int, int], font_size: int = 40, text_color: tuple[int, int, int] = (255, 255, 255), shadow_color: tuple[int, int, int] = (0, 0, 0), shadow_offset: tuple[int, int] = (3, 3), centered: bool = False, bold: bool = True) -> Image.Image', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_draw_text_with_glow() -> None:
    assert_function_snapshot(SOURCE_FILE, 'draw_text_with_glow', {'qualname': 'draw_text_with_glow', 'is_async': False, 'signature': '(frame: Image.Image, text: str, position: tuple[int, int], font_size: int = 40, text_color: tuple[int, int, int] = (255, 255, 255), glow_color: tuple[int, int, int] = (255, 200, 0), glow_radius: int = 5, centered: bool = False, bold: bool = True) -> Image.Image', 'occurrence': 1})


def test_behavior_positive_1__0004_draw_text_with_glow() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'draw_text_with_glow', 'is_async': False, 'signature': '(frame: Image.Image, text: str, position: tuple[int, int], font_size: int = 40, text_color: tuple[int, int, int] = (255, 255, 255), glow_color: tuple[int, int, int] = (255, 200, 0), glow_radius: int = 5, centered: bool = False, bold: bool = True) -> Image.Image', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_draw_text_with_glow() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'draw_text_with_glow', 'is_async': False, 'signature': '(frame: Image.Image, text: str, position: tuple[int, int], font_size: int = 40, text_color: tuple[int, int, int] = (255, 255, 255), glow_color: tuple[int, int, int] = (255, 200, 0), glow_radius: int = 5, centered: bool = False, bold: bool = True) -> Image.Image', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_draw_text_with_glow() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'draw_text_with_glow', 'is_async': False, 'signature': '(frame: Image.Image, text: str, position: tuple[int, int], font_size: int = 40, text_color: tuple[int, int, int] = (255, 255, 255), glow_color: tuple[int, int, int] = (255, 200, 0), glow_radius: int = 5, centered: bool = False, bold: bool = True) -> Image.Image', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_draw_text_with_glow() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'draw_text_with_glow', 'is_async': False, 'signature': '(frame: Image.Image, text: str, position: tuple[int, int], font_size: int = 40, text_color: tuple[int, int, int] = (255, 255, 255), glow_color: tuple[int, int, int] = (255, 200, 0), glow_radius: int = 5, centered: bool = False, bold: bool = True) -> Image.Image', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_draw_text_in_box() -> None:
    assert_function_snapshot(SOURCE_FILE, 'draw_text_in_box', {'qualname': 'draw_text_in_box', 'is_async': False, 'signature': '(frame: Image.Image, text: str, position: tuple[int, int], font_size: int = 40, text_color: tuple[int, int, int] = (255, 255, 255), box_color: tuple[int, int, int] = (0, 0, 0), box_alpha: float = 0.7, padding: int = 10, centered: bool = True, bold: bool = True) -> Image.Image', 'occurrence': 1})


def test_behavior_positive_1__0005_draw_text_in_box() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'draw_text_in_box', 'is_async': False, 'signature': '(frame: Image.Image, text: str, position: tuple[int, int], font_size: int = 40, text_color: tuple[int, int, int] = (255, 255, 255), box_color: tuple[int, int, int] = (0, 0, 0), box_alpha: float = 0.7, padding: int = 10, centered: bool = True, bold: bool = True) -> Image.Image', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_draw_text_in_box() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'draw_text_in_box', 'is_async': False, 'signature': '(frame: Image.Image, text: str, position: tuple[int, int], font_size: int = 40, text_color: tuple[int, int, int] = (255, 255, 255), box_color: tuple[int, int, int] = (0, 0, 0), box_alpha: float = 0.7, padding: int = 10, centered: bool = True, bold: bool = True) -> Image.Image', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_draw_text_in_box() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'draw_text_in_box', 'is_async': False, 'signature': '(frame: Image.Image, text: str, position: tuple[int, int], font_size: int = 40, text_color: tuple[int, int, int] = (255, 255, 255), box_color: tuple[int, int, int] = (0, 0, 0), box_alpha: float = 0.7, padding: int = 10, centered: bool = True, bold: bool = True) -> Image.Image', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_draw_text_in_box() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'draw_text_in_box', 'is_async': False, 'signature': '(frame: Image.Image, text: str, position: tuple[int, int], font_size: int = 40, text_color: tuple[int, int, int] = (255, 255, 255), box_color: tuple[int, int, int] = (0, 0, 0), box_alpha: float = 0.7, padding: int = 10, centered: bool = True, bold: bool = True) -> Image.Image', 'occurrence': 1}, variant=2)


def test_function_snapshot__0006_get_text_size() -> None:
    assert_function_snapshot(SOURCE_FILE, 'get_text_size', {'qualname': 'get_text_size', 'is_async': False, 'signature': '(text: str, font_size: int, bold: bool = True) -> tuple[int, int]', 'occurrence': 1})


def test_behavior_positive_1__0006_get_text_size() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_text_size', 'is_async': False, 'signature': '(text: str, font_size: int, bold: bool = True) -> tuple[int, int]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0006_get_text_size() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_text_size', 'is_async': False, 'signature': '(text: str, font_size: int, bold: bool = True) -> tuple[int, int]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0006_get_text_size() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_text_size', 'is_async': False, 'signature': '(text: str, font_size: int, bold: bool = True) -> tuple[int, int]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0006_get_text_size() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_text_size', 'is_async': False, 'signature': '(text: str, font_size: int, bold: bool = True) -> tuple[int, int]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0007_get_optimal_font_size() -> None:
    assert_function_snapshot(SOURCE_FILE, 'get_optimal_font_size', {'qualname': 'get_optimal_font_size', 'is_async': False, 'signature': '(text: str, max_width: int, max_height: int, start_size: int = 60) -> int', 'occurrence': 1})


def test_behavior_positive_1__0007_get_optimal_font_size() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_optimal_font_size', 'is_async': False, 'signature': '(text: str, max_width: int, max_height: int, start_size: int = 60) -> int', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0007_get_optimal_font_size() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_optimal_font_size', 'is_async': False, 'signature': '(text: str, max_width: int, max_height: int, start_size: int = 60) -> int', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0007_get_optimal_font_size() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_optimal_font_size', 'is_async': False, 'signature': '(text: str, max_width: int, max_height: int, start_size: int = 60) -> int', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0007_get_optimal_font_size() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_optimal_font_size', 'is_async': False, 'signature': '(text: str, max_width: int, max_height: int, start_size: int = 60) -> int', 'occurrence': 1}, variant=2)


def test_function_snapshot__0008_scale_font_for_frame() -> None:
    assert_function_snapshot(SOURCE_FILE, 'scale_font_for_frame', {'qualname': 'scale_font_for_frame', 'is_async': False, 'signature': '(base_size: int, frame_width: int, frame_height: int) -> int', 'occurrence': 1})


def test_behavior_positive_1__0008_scale_font_for_frame() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'scale_font_for_frame', 'is_async': False, 'signature': '(base_size: int, frame_width: int, frame_height: int) -> int', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0008_scale_font_for_frame() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'scale_font_for_frame', 'is_async': False, 'signature': '(base_size: int, frame_width: int, frame_height: int) -> int', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0008_scale_font_for_frame() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'scale_font_for_frame', 'is_async': False, 'signature': '(base_size: int, frame_width: int, frame_height: int) -> int', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0008_scale_font_for_frame() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'scale_font_for_frame', 'is_async': False, 'signature': '(base_size: int, frame_width: int, frame_height: int) -> int', 'occurrence': 1}, variant=2)
