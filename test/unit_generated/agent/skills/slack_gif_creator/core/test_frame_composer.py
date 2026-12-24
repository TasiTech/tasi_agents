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

MODULE_PATH = "src.agent.skills.slack-gif-creator.core.frame_composer"
SOURCE_FILE = "src/agent/skills/slack-gif-creator/core/frame_composer.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['create_blank_frame', 'draw_circle', 'draw_text', 'create_gradient_background', 'draw_star']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'create_blank_frame', 'is_async': False, 'signature': '(width: int, height: int, color: tuple[int, int, int] = (255, 255, 255)) -> Image.Image', 'occurrence': 1}, {'qualname': 'draw_circle', 'is_async': False, 'signature': '(frame: Image.Image, center: tuple[int, int], radius: int, fill_color: Optional[tuple[int, int, int]] = None, outline_color: Optional[tuple[int, int, int]] = None, outline_width: int = 1) -> Image.Image', 'occurrence': 1}, {'qualname': 'draw_text', 'is_async': False, 'signature': '(frame: Image.Image, text: str, position: tuple[int, int], color: tuple[int, int, int] = (0, 0, 0), centered: bool = False) -> Image.Image', 'occurrence': 1}, {'qualname': 'create_gradient_background', 'is_async': False, 'signature': '(width: int, height: int, top_color: tuple[int, int, int], bottom_color: tuple[int, int, int]) -> Image.Image', 'occurrence': 1}, {'qualname': 'draw_star', 'is_async': False, 'signature': '(frame: Image.Image, center: tuple[int, int], size: int, fill_color: tuple[int, int, int], outline_color: Optional[tuple[int, int, int]] = None, outline_width: int = 1) -> Image.Image', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_create_blank_frame() -> None:
    assert_function_snapshot(SOURCE_FILE, 'create_blank_frame', {'qualname': 'create_blank_frame', 'is_async': False, 'signature': '(width: int, height: int, color: tuple[int, int, int] = (255, 255, 255)) -> Image.Image', 'occurrence': 1})


def test_behavior_positive_1__0001_create_blank_frame() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_blank_frame', 'is_async': False, 'signature': '(width: int, height: int, color: tuple[int, int, int] = (255, 255, 255)) -> Image.Image', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_create_blank_frame() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_blank_frame', 'is_async': False, 'signature': '(width: int, height: int, color: tuple[int, int, int] = (255, 255, 255)) -> Image.Image', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_create_blank_frame() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_blank_frame', 'is_async': False, 'signature': '(width: int, height: int, color: tuple[int, int, int] = (255, 255, 255)) -> Image.Image', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_create_blank_frame() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_blank_frame', 'is_async': False, 'signature': '(width: int, height: int, color: tuple[int, int, int] = (255, 255, 255)) -> Image.Image', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_draw_circle() -> None:
    assert_function_snapshot(SOURCE_FILE, 'draw_circle', {'qualname': 'draw_circle', 'is_async': False, 'signature': '(frame: Image.Image, center: tuple[int, int], radius: int, fill_color: Optional[tuple[int, int, int]] = None, outline_color: Optional[tuple[int, int, int]] = None, outline_width: int = 1) -> Image.Image', 'occurrence': 1})


def test_behavior_positive_1__0002_draw_circle() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'draw_circle', 'is_async': False, 'signature': '(frame: Image.Image, center: tuple[int, int], radius: int, fill_color: Optional[tuple[int, int, int]] = None, outline_color: Optional[tuple[int, int, int]] = None, outline_width: int = 1) -> Image.Image', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_draw_circle() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'draw_circle', 'is_async': False, 'signature': '(frame: Image.Image, center: tuple[int, int], radius: int, fill_color: Optional[tuple[int, int, int]] = None, outline_color: Optional[tuple[int, int, int]] = None, outline_width: int = 1) -> Image.Image', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_draw_circle() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'draw_circle', 'is_async': False, 'signature': '(frame: Image.Image, center: tuple[int, int], radius: int, fill_color: Optional[tuple[int, int, int]] = None, outline_color: Optional[tuple[int, int, int]] = None, outline_width: int = 1) -> Image.Image', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_draw_circle() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'draw_circle', 'is_async': False, 'signature': '(frame: Image.Image, center: tuple[int, int], radius: int, fill_color: Optional[tuple[int, int, int]] = None, outline_color: Optional[tuple[int, int, int]] = None, outline_width: int = 1) -> Image.Image', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_draw_text() -> None:
    assert_function_snapshot(SOURCE_FILE, 'draw_text', {'qualname': 'draw_text', 'is_async': False, 'signature': '(frame: Image.Image, text: str, position: tuple[int, int], color: tuple[int, int, int] = (0, 0, 0), centered: bool = False) -> Image.Image', 'occurrence': 1})


def test_behavior_positive_1__0003_draw_text() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'draw_text', 'is_async': False, 'signature': '(frame: Image.Image, text: str, position: tuple[int, int], color: tuple[int, int, int] = (0, 0, 0), centered: bool = False) -> Image.Image', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_draw_text() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'draw_text', 'is_async': False, 'signature': '(frame: Image.Image, text: str, position: tuple[int, int], color: tuple[int, int, int] = (0, 0, 0), centered: bool = False) -> Image.Image', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_draw_text() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'draw_text', 'is_async': False, 'signature': '(frame: Image.Image, text: str, position: tuple[int, int], color: tuple[int, int, int] = (0, 0, 0), centered: bool = False) -> Image.Image', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_draw_text() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'draw_text', 'is_async': False, 'signature': '(frame: Image.Image, text: str, position: tuple[int, int], color: tuple[int, int, int] = (0, 0, 0), centered: bool = False) -> Image.Image', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_create_gradient_background() -> None:
    assert_function_snapshot(SOURCE_FILE, 'create_gradient_background', {'qualname': 'create_gradient_background', 'is_async': False, 'signature': '(width: int, height: int, top_color: tuple[int, int, int], bottom_color: tuple[int, int, int]) -> Image.Image', 'occurrence': 1})


def test_behavior_positive_1__0004_create_gradient_background() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_gradient_background', 'is_async': False, 'signature': '(width: int, height: int, top_color: tuple[int, int, int], bottom_color: tuple[int, int, int]) -> Image.Image', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_create_gradient_background() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_gradient_background', 'is_async': False, 'signature': '(width: int, height: int, top_color: tuple[int, int, int], bottom_color: tuple[int, int, int]) -> Image.Image', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_create_gradient_background() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_gradient_background', 'is_async': False, 'signature': '(width: int, height: int, top_color: tuple[int, int, int], bottom_color: tuple[int, int, int]) -> Image.Image', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_create_gradient_background() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_gradient_background', 'is_async': False, 'signature': '(width: int, height: int, top_color: tuple[int, int, int], bottom_color: tuple[int, int, int]) -> Image.Image', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_draw_star() -> None:
    assert_function_snapshot(SOURCE_FILE, 'draw_star', {'qualname': 'draw_star', 'is_async': False, 'signature': '(frame: Image.Image, center: tuple[int, int], size: int, fill_color: tuple[int, int, int], outline_color: Optional[tuple[int, int, int]] = None, outline_width: int = 1) -> Image.Image', 'occurrence': 1})


def test_behavior_positive_1__0005_draw_star() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'draw_star', 'is_async': False, 'signature': '(frame: Image.Image, center: tuple[int, int], size: int, fill_color: tuple[int, int, int], outline_color: Optional[tuple[int, int, int]] = None, outline_width: int = 1) -> Image.Image', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_draw_star() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'draw_star', 'is_async': False, 'signature': '(frame: Image.Image, center: tuple[int, int], size: int, fill_color: tuple[int, int, int], outline_color: Optional[tuple[int, int, int]] = None, outline_width: int = 1) -> Image.Image', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_draw_star() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'draw_star', 'is_async': False, 'signature': '(frame: Image.Image, center: tuple[int, int], size: int, fill_color: tuple[int, int, int], outline_color: Optional[tuple[int, int, int]] = None, outline_width: int = 1) -> Image.Image', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_draw_star() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'draw_star', 'is_async': False, 'signature': '(frame: Image.Image, center: tuple[int, int], size: int, fill_color: tuple[int, int, int], outline_color: Optional[tuple[int, int, int]] = None, outline_width: int = 1) -> Image.Image', 'occurrence': 1}, variant=2)
