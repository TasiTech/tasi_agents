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

MODULE_PATH = "src.agent.skills.slack-gif-creator.templates.fade"
SOURCE_FILE = "src/agent/skills/slack-gif-creator/templates/fade.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['create_fade_animation', 'apply_opacity', 'create_crossfade', 'create_fade_to_color']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'create_fade_animation', 'is_async': False, 'signature': "(object_type: str = 'emoji', object_data: dict | None = None, num_frames: int = 30, fade_type: str = 'in', easing: str = 'ease_in_out', center_pos: tuple[int, int] = (240, 240), frame_width: int = 480, frame_height: int = 480, bg_color: tuple[int, int, int] = (255, 255, 255)) -> list[Image.Image]", 'occurrence': 1}, {'qualname': 'apply_opacity', 'is_async': False, 'signature': '(image: Image.Image, opacity: float) -> Image.Image', 'occurrence': 1}, {'qualname': 'create_crossfade', 'is_async': False, 'signature': "(object1_data: dict, object2_data: dict, num_frames: int = 30, easing: str = 'ease_in_out', object_type: str = 'emoji', center_pos: tuple[int, int] = (240, 240), frame_width: int = 480, frame_height: int = 480, bg_color: tuple[int, int, int] = (255, 255, 255)) -> list[Image.Image]", 'occurrence': 1}, {'qualname': 'create_fade_to_color', 'is_async': False, 'signature': "(start_color: tuple[int, int, int], end_color: tuple[int, int, int], num_frames: int = 20, easing: str = 'linear', frame_width: int = 480, frame_height: int = 480) -> list[Image.Image]", 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_create_fade_animation() -> None:
    assert_function_snapshot(SOURCE_FILE, 'create_fade_animation', {'qualname': 'create_fade_animation', 'is_async': False, 'signature': "(object_type: str = 'emoji', object_data: dict | None = None, num_frames: int = 30, fade_type: str = 'in', easing: str = 'ease_in_out', center_pos: tuple[int, int] = (240, 240), frame_width: int = 480, frame_height: int = 480, bg_color: tuple[int, int, int] = (255, 255, 255)) -> list[Image.Image]", 'occurrence': 1})


def test_behavior_positive_1__0001_create_fade_animation() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_fade_animation', 'is_async': False, 'signature': "(object_type: str = 'emoji', object_data: dict | None = None, num_frames: int = 30, fade_type: str = 'in', easing: str = 'ease_in_out', center_pos: tuple[int, int] = (240, 240), frame_width: int = 480, frame_height: int = 480, bg_color: tuple[int, int, int] = (255, 255, 255)) -> list[Image.Image]", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_create_fade_animation() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_fade_animation', 'is_async': False, 'signature': "(object_type: str = 'emoji', object_data: dict | None = None, num_frames: int = 30, fade_type: str = 'in', easing: str = 'ease_in_out', center_pos: tuple[int, int] = (240, 240), frame_width: int = 480, frame_height: int = 480, bg_color: tuple[int, int, int] = (255, 255, 255)) -> list[Image.Image]", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_create_fade_animation() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_fade_animation', 'is_async': False, 'signature': "(object_type: str = 'emoji', object_data: dict | None = None, num_frames: int = 30, fade_type: str = 'in', easing: str = 'ease_in_out', center_pos: tuple[int, int] = (240, 240), frame_width: int = 480, frame_height: int = 480, bg_color: tuple[int, int, int] = (255, 255, 255)) -> list[Image.Image]", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_create_fade_animation() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_fade_animation', 'is_async': False, 'signature': "(object_type: str = 'emoji', object_data: dict | None = None, num_frames: int = 30, fade_type: str = 'in', easing: str = 'ease_in_out', center_pos: tuple[int, int] = (240, 240), frame_width: int = 480, frame_height: int = 480, bg_color: tuple[int, int, int] = (255, 255, 255)) -> list[Image.Image]", 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_apply_opacity() -> None:
    assert_function_snapshot(SOURCE_FILE, 'apply_opacity', {'qualname': 'apply_opacity', 'is_async': False, 'signature': '(image: Image.Image, opacity: float) -> Image.Image', 'occurrence': 1})


def test_behavior_positive_1__0002_apply_opacity() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'apply_opacity', 'is_async': False, 'signature': '(image: Image.Image, opacity: float) -> Image.Image', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_apply_opacity() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'apply_opacity', 'is_async': False, 'signature': '(image: Image.Image, opacity: float) -> Image.Image', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_apply_opacity() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'apply_opacity', 'is_async': False, 'signature': '(image: Image.Image, opacity: float) -> Image.Image', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_apply_opacity() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'apply_opacity', 'is_async': False, 'signature': '(image: Image.Image, opacity: float) -> Image.Image', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_create_crossfade() -> None:
    assert_function_snapshot(SOURCE_FILE, 'create_crossfade', {'qualname': 'create_crossfade', 'is_async': False, 'signature': "(object1_data: dict, object2_data: dict, num_frames: int = 30, easing: str = 'ease_in_out', object_type: str = 'emoji', center_pos: tuple[int, int] = (240, 240), frame_width: int = 480, frame_height: int = 480, bg_color: tuple[int, int, int] = (255, 255, 255)) -> list[Image.Image]", 'occurrence': 1})


def test_behavior_positive_1__0003_create_crossfade() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_crossfade', 'is_async': False, 'signature': "(object1_data: dict, object2_data: dict, num_frames: int = 30, easing: str = 'ease_in_out', object_type: str = 'emoji', center_pos: tuple[int, int] = (240, 240), frame_width: int = 480, frame_height: int = 480, bg_color: tuple[int, int, int] = (255, 255, 255)) -> list[Image.Image]", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_create_crossfade() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_crossfade', 'is_async': False, 'signature': "(object1_data: dict, object2_data: dict, num_frames: int = 30, easing: str = 'ease_in_out', object_type: str = 'emoji', center_pos: tuple[int, int] = (240, 240), frame_width: int = 480, frame_height: int = 480, bg_color: tuple[int, int, int] = (255, 255, 255)) -> list[Image.Image]", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_create_crossfade() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_crossfade', 'is_async': False, 'signature': "(object1_data: dict, object2_data: dict, num_frames: int = 30, easing: str = 'ease_in_out', object_type: str = 'emoji', center_pos: tuple[int, int] = (240, 240), frame_width: int = 480, frame_height: int = 480, bg_color: tuple[int, int, int] = (255, 255, 255)) -> list[Image.Image]", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_create_crossfade() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_crossfade', 'is_async': False, 'signature': "(object1_data: dict, object2_data: dict, num_frames: int = 30, easing: str = 'ease_in_out', object_type: str = 'emoji', center_pos: tuple[int, int] = (240, 240), frame_width: int = 480, frame_height: int = 480, bg_color: tuple[int, int, int] = (255, 255, 255)) -> list[Image.Image]", 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_create_fade_to_color() -> None:
    assert_function_snapshot(SOURCE_FILE, 'create_fade_to_color', {'qualname': 'create_fade_to_color', 'is_async': False, 'signature': "(start_color: tuple[int, int, int], end_color: tuple[int, int, int], num_frames: int = 20, easing: str = 'linear', frame_width: int = 480, frame_height: int = 480) -> list[Image.Image]", 'occurrence': 1})


def test_behavior_positive_1__0004_create_fade_to_color() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_fade_to_color', 'is_async': False, 'signature': "(start_color: tuple[int, int, int], end_color: tuple[int, int, int], num_frames: int = 20, easing: str = 'linear', frame_width: int = 480, frame_height: int = 480) -> list[Image.Image]", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_create_fade_to_color() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_fade_to_color', 'is_async': False, 'signature': "(start_color: tuple[int, int, int], end_color: tuple[int, int, int], num_frames: int = 20, easing: str = 'linear', frame_width: int = 480, frame_height: int = 480) -> list[Image.Image]", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_create_fade_to_color() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_fade_to_color', 'is_async': False, 'signature': "(start_color: tuple[int, int, int], end_color: tuple[int, int, int], num_frames: int = 20, easing: str = 'linear', frame_width: int = 480, frame_height: int = 480) -> list[Image.Image]", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_create_fade_to_color() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_fade_to_color', 'is_async': False, 'signature': "(start_color: tuple[int, int, int], end_color: tuple[int, int, int], num_frames: int = 20, easing: str = 'linear', frame_width: int = 480, frame_height: int = 480) -> list[Image.Image]", 'occurrence': 1}, variant=2)
