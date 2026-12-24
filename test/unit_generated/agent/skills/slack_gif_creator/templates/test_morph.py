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

MODULE_PATH = "src.agent.skills.slack-gif-creator.templates.morph"
SOURCE_FILE = "src/agent/skills/slack-gif-creator/templates/morph.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['create_morph_animation', 'create_reaction_morph', 'create_shape_morph']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'create_morph_animation', 'is_async': False, 'signature': "(object1_data: dict, object2_data: dict, num_frames: int = 30, morph_type: str = 'crossfade', easing: str = 'ease_in_out', object_type: str = 'emoji', center_pos: tuple[int, int] = (240, 240), frame_width: int = 480, frame_height: int = 480, bg_color: tuple[int, int, int] = (255, 255, 255)) -> list[Image.Image]", 'occurrence': 1}, {'qualname': 'create_reaction_morph', 'is_async': False, 'signature': '(emoji_start: str, emoji_end: str, num_frames: int = 20, frame_size: int = 128) -> list[Image.Image]', 'occurrence': 1}, {'qualname': 'create_shape_morph', 'is_async': False, 'signature': '(shapes: list[dict], num_frames: int = 60, frames_per_shape: int = 20, frame_width: int = 480, frame_height: int = 480, bg_color: tuple[int, int, int] = (255, 255, 255)) -> list[Image.Image]', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_create_morph_animation() -> None:
    assert_function_snapshot(SOURCE_FILE, 'create_morph_animation', {'qualname': 'create_morph_animation', 'is_async': False, 'signature': "(object1_data: dict, object2_data: dict, num_frames: int = 30, morph_type: str = 'crossfade', easing: str = 'ease_in_out', object_type: str = 'emoji', center_pos: tuple[int, int] = (240, 240), frame_width: int = 480, frame_height: int = 480, bg_color: tuple[int, int, int] = (255, 255, 255)) -> list[Image.Image]", 'occurrence': 1})


def test_behavior_positive_1__0001_create_morph_animation() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_morph_animation', 'is_async': False, 'signature': "(object1_data: dict, object2_data: dict, num_frames: int = 30, morph_type: str = 'crossfade', easing: str = 'ease_in_out', object_type: str = 'emoji', center_pos: tuple[int, int] = (240, 240), frame_width: int = 480, frame_height: int = 480, bg_color: tuple[int, int, int] = (255, 255, 255)) -> list[Image.Image]", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_create_morph_animation() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_morph_animation', 'is_async': False, 'signature': "(object1_data: dict, object2_data: dict, num_frames: int = 30, morph_type: str = 'crossfade', easing: str = 'ease_in_out', object_type: str = 'emoji', center_pos: tuple[int, int] = (240, 240), frame_width: int = 480, frame_height: int = 480, bg_color: tuple[int, int, int] = (255, 255, 255)) -> list[Image.Image]", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_create_morph_animation() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_morph_animation', 'is_async': False, 'signature': "(object1_data: dict, object2_data: dict, num_frames: int = 30, morph_type: str = 'crossfade', easing: str = 'ease_in_out', object_type: str = 'emoji', center_pos: tuple[int, int] = (240, 240), frame_width: int = 480, frame_height: int = 480, bg_color: tuple[int, int, int] = (255, 255, 255)) -> list[Image.Image]", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_create_morph_animation() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_morph_animation', 'is_async': False, 'signature': "(object1_data: dict, object2_data: dict, num_frames: int = 30, morph_type: str = 'crossfade', easing: str = 'ease_in_out', object_type: str = 'emoji', center_pos: tuple[int, int] = (240, 240), frame_width: int = 480, frame_height: int = 480, bg_color: tuple[int, int, int] = (255, 255, 255)) -> list[Image.Image]", 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_create_reaction_morph() -> None:
    assert_function_snapshot(SOURCE_FILE, 'create_reaction_morph', {'qualname': 'create_reaction_morph', 'is_async': False, 'signature': '(emoji_start: str, emoji_end: str, num_frames: int = 20, frame_size: int = 128) -> list[Image.Image]', 'occurrence': 1})


def test_behavior_positive_1__0002_create_reaction_morph() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_reaction_morph', 'is_async': False, 'signature': '(emoji_start: str, emoji_end: str, num_frames: int = 20, frame_size: int = 128) -> list[Image.Image]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_create_reaction_morph() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_reaction_morph', 'is_async': False, 'signature': '(emoji_start: str, emoji_end: str, num_frames: int = 20, frame_size: int = 128) -> list[Image.Image]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_create_reaction_morph() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_reaction_morph', 'is_async': False, 'signature': '(emoji_start: str, emoji_end: str, num_frames: int = 20, frame_size: int = 128) -> list[Image.Image]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_create_reaction_morph() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_reaction_morph', 'is_async': False, 'signature': '(emoji_start: str, emoji_end: str, num_frames: int = 20, frame_size: int = 128) -> list[Image.Image]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_create_shape_morph() -> None:
    assert_function_snapshot(SOURCE_FILE, 'create_shape_morph', {'qualname': 'create_shape_morph', 'is_async': False, 'signature': '(shapes: list[dict], num_frames: int = 60, frames_per_shape: int = 20, frame_width: int = 480, frame_height: int = 480, bg_color: tuple[int, int, int] = (255, 255, 255)) -> list[Image.Image]', 'occurrence': 1})


def test_behavior_positive_1__0003_create_shape_morph() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_shape_morph', 'is_async': False, 'signature': '(shapes: list[dict], num_frames: int = 60, frames_per_shape: int = 20, frame_width: int = 480, frame_height: int = 480, bg_color: tuple[int, int, int] = (255, 255, 255)) -> list[Image.Image]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_create_shape_morph() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_shape_morph', 'is_async': False, 'signature': '(shapes: list[dict], num_frames: int = 60, frames_per_shape: int = 20, frame_width: int = 480, frame_height: int = 480, bg_color: tuple[int, int, int] = (255, 255, 255)) -> list[Image.Image]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_create_shape_morph() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_shape_morph', 'is_async': False, 'signature': '(shapes: list[dict], num_frames: int = 60, frames_per_shape: int = 20, frame_width: int = 480, frame_height: int = 480, bg_color: tuple[int, int, int] = (255, 255, 255)) -> list[Image.Image]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_create_shape_morph() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_shape_morph', 'is_async': False, 'signature': '(shapes: list[dict], num_frames: int = 60, frames_per_shape: int = 20, frame_width: int = 480, frame_height: int = 480, bg_color: tuple[int, int, int] = (255, 255, 255)) -> list[Image.Image]', 'occurrence': 1}, variant=2)
