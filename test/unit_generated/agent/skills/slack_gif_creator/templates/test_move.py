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

MODULE_PATH = "src.agent.skills.slack-gif-creator.templates.move"
SOURCE_FILE = "src/agent/skills/slack-gif-creator/templates/move.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['create_move_animation', 'create_path_from_points', 'apply_trail_effect']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'create_move_animation', 'is_async': False, 'signature': "(object_type: str = 'emoji', object_data: dict | None = None, start_pos: tuple[int, int] = (50, 240), end_pos: tuple[int, int] = (430, 240), num_frames: int = 30, motion_type: str = 'linear', easing: str = 'ease_out', motion_params: dict | None = None, frame_width: int = 480, frame_height: int = 480, bg_color: tuple[int, int, int] = (255, 255, 255)) -> list", 'occurrence': 1}, {'qualname': 'create_path_from_points', 'is_async': False, 'signature': "(points: list[tuple[int, int]], num_frames: int = 60, easing: str = 'ease_in_out') -> list[tuple[int, int]]", 'occurrence': 1}, {'qualname': 'apply_trail_effect', 'is_async': False, 'signature': '(frames: list, trail_length: int = 5, fade_alpha: float = 0.3) -> list', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_create_move_animation() -> None:
    assert_function_snapshot(SOURCE_FILE, 'create_move_animation', {'qualname': 'create_move_animation', 'is_async': False, 'signature': "(object_type: str = 'emoji', object_data: dict | None = None, start_pos: tuple[int, int] = (50, 240), end_pos: tuple[int, int] = (430, 240), num_frames: int = 30, motion_type: str = 'linear', easing: str = 'ease_out', motion_params: dict | None = None, frame_width: int = 480, frame_height: int = 480, bg_color: tuple[int, int, int] = (255, 255, 255)) -> list", 'occurrence': 1})


def test_behavior_positive_1__0001_create_move_animation() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_move_animation', 'is_async': False, 'signature': "(object_type: str = 'emoji', object_data: dict | None = None, start_pos: tuple[int, int] = (50, 240), end_pos: tuple[int, int] = (430, 240), num_frames: int = 30, motion_type: str = 'linear', easing: str = 'ease_out', motion_params: dict | None = None, frame_width: int = 480, frame_height: int = 480, bg_color: tuple[int, int, int] = (255, 255, 255)) -> list", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_create_move_animation() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_move_animation', 'is_async': False, 'signature': "(object_type: str = 'emoji', object_data: dict | None = None, start_pos: tuple[int, int] = (50, 240), end_pos: tuple[int, int] = (430, 240), num_frames: int = 30, motion_type: str = 'linear', easing: str = 'ease_out', motion_params: dict | None = None, frame_width: int = 480, frame_height: int = 480, bg_color: tuple[int, int, int] = (255, 255, 255)) -> list", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_create_move_animation() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_move_animation', 'is_async': False, 'signature': "(object_type: str = 'emoji', object_data: dict | None = None, start_pos: tuple[int, int] = (50, 240), end_pos: tuple[int, int] = (430, 240), num_frames: int = 30, motion_type: str = 'linear', easing: str = 'ease_out', motion_params: dict | None = None, frame_width: int = 480, frame_height: int = 480, bg_color: tuple[int, int, int] = (255, 255, 255)) -> list", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_create_move_animation() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_move_animation', 'is_async': False, 'signature': "(object_type: str = 'emoji', object_data: dict | None = None, start_pos: tuple[int, int] = (50, 240), end_pos: tuple[int, int] = (430, 240), num_frames: int = 30, motion_type: str = 'linear', easing: str = 'ease_out', motion_params: dict | None = None, frame_width: int = 480, frame_height: int = 480, bg_color: tuple[int, int, int] = (255, 255, 255)) -> list", 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_create_path_from_points() -> None:
    assert_function_snapshot(SOURCE_FILE, 'create_path_from_points', {'qualname': 'create_path_from_points', 'is_async': False, 'signature': "(points: list[tuple[int, int]], num_frames: int = 60, easing: str = 'ease_in_out') -> list[tuple[int, int]]", 'occurrence': 1})


def test_behavior_positive_1__0002_create_path_from_points() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_path_from_points', 'is_async': False, 'signature': "(points: list[tuple[int, int]], num_frames: int = 60, easing: str = 'ease_in_out') -> list[tuple[int, int]]", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_create_path_from_points() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_path_from_points', 'is_async': False, 'signature': "(points: list[tuple[int, int]], num_frames: int = 60, easing: str = 'ease_in_out') -> list[tuple[int, int]]", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_create_path_from_points() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_path_from_points', 'is_async': False, 'signature': "(points: list[tuple[int, int]], num_frames: int = 60, easing: str = 'ease_in_out') -> list[tuple[int, int]]", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_create_path_from_points() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_path_from_points', 'is_async': False, 'signature': "(points: list[tuple[int, int]], num_frames: int = 60, easing: str = 'ease_in_out') -> list[tuple[int, int]]", 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_apply_trail_effect() -> None:
    assert_function_snapshot(SOURCE_FILE, 'apply_trail_effect', {'qualname': 'apply_trail_effect', 'is_async': False, 'signature': '(frames: list, trail_length: int = 5, fade_alpha: float = 0.3) -> list', 'occurrence': 1})


def test_behavior_positive_1__0003_apply_trail_effect() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'apply_trail_effect', 'is_async': False, 'signature': '(frames: list, trail_length: int = 5, fade_alpha: float = 0.3) -> list', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_apply_trail_effect() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'apply_trail_effect', 'is_async': False, 'signature': '(frames: list, trail_length: int = 5, fade_alpha: float = 0.3) -> list', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_apply_trail_effect() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'apply_trail_effect', 'is_async': False, 'signature': '(frames: list, trail_length: int = 5, fade_alpha: float = 0.3) -> list', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_apply_trail_effect() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'apply_trail_effect', 'is_async': False, 'signature': '(frames: list, trail_length: int = 5, fade_alpha: float = 0.3) -> list', 'occurrence': 1}, variant=2)
