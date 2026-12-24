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

MODULE_PATH = "src.agent.skills.slack-gif-creator.templates.spin"
SOURCE_FILE = "src/agent/skills/slack-gif-creator/templates/spin.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['create_spin_animation', 'create_loading_spinner']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'create_spin_animation', 'is_async': False, 'signature': "(object_type: str = 'emoji', object_data: dict | None = None, num_frames: int = 30, rotation_type: str = 'clockwise', full_rotations: float = 1.0, easing: str = 'linear', center_pos: tuple[int, int] = (240, 240), frame_width: int = 480, frame_height: int = 480, bg_color: tuple[int, int, int] = (255, 255, 255)) -> list[Image.Image]", 'occurrence': 1}, {'qualname': 'create_loading_spinner', 'is_async': False, 'signature': "(num_frames: int = 20, spinner_type: str = 'dots', size: int = 100, color: tuple[int, int, int] = (100, 150, 255), frame_width: int = 128, frame_height: int = 128, bg_color: tuple[int, int, int] = (255, 255, 255)) -> list[Image.Image]", 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_create_spin_animation() -> None:
    assert_function_snapshot(SOURCE_FILE, 'create_spin_animation', {'qualname': 'create_spin_animation', 'is_async': False, 'signature': "(object_type: str = 'emoji', object_data: dict | None = None, num_frames: int = 30, rotation_type: str = 'clockwise', full_rotations: float = 1.0, easing: str = 'linear', center_pos: tuple[int, int] = (240, 240), frame_width: int = 480, frame_height: int = 480, bg_color: tuple[int, int, int] = (255, 255, 255)) -> list[Image.Image]", 'occurrence': 1})


def test_behavior_positive_1__0001_create_spin_animation() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_spin_animation', 'is_async': False, 'signature': "(object_type: str = 'emoji', object_data: dict | None = None, num_frames: int = 30, rotation_type: str = 'clockwise', full_rotations: float = 1.0, easing: str = 'linear', center_pos: tuple[int, int] = (240, 240), frame_width: int = 480, frame_height: int = 480, bg_color: tuple[int, int, int] = (255, 255, 255)) -> list[Image.Image]", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_create_spin_animation() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_spin_animation', 'is_async': False, 'signature': "(object_type: str = 'emoji', object_data: dict | None = None, num_frames: int = 30, rotation_type: str = 'clockwise', full_rotations: float = 1.0, easing: str = 'linear', center_pos: tuple[int, int] = (240, 240), frame_width: int = 480, frame_height: int = 480, bg_color: tuple[int, int, int] = (255, 255, 255)) -> list[Image.Image]", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_create_spin_animation() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_spin_animation', 'is_async': False, 'signature': "(object_type: str = 'emoji', object_data: dict | None = None, num_frames: int = 30, rotation_type: str = 'clockwise', full_rotations: float = 1.0, easing: str = 'linear', center_pos: tuple[int, int] = (240, 240), frame_width: int = 480, frame_height: int = 480, bg_color: tuple[int, int, int] = (255, 255, 255)) -> list[Image.Image]", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_create_spin_animation() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_spin_animation', 'is_async': False, 'signature': "(object_type: str = 'emoji', object_data: dict | None = None, num_frames: int = 30, rotation_type: str = 'clockwise', full_rotations: float = 1.0, easing: str = 'linear', center_pos: tuple[int, int] = (240, 240), frame_width: int = 480, frame_height: int = 480, bg_color: tuple[int, int, int] = (255, 255, 255)) -> list[Image.Image]", 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_create_loading_spinner() -> None:
    assert_function_snapshot(SOURCE_FILE, 'create_loading_spinner', {'qualname': 'create_loading_spinner', 'is_async': False, 'signature': "(num_frames: int = 20, spinner_type: str = 'dots', size: int = 100, color: tuple[int, int, int] = (100, 150, 255), frame_width: int = 128, frame_height: int = 128, bg_color: tuple[int, int, int] = (255, 255, 255)) -> list[Image.Image]", 'occurrence': 1})


def test_behavior_positive_1__0002_create_loading_spinner() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_loading_spinner', 'is_async': False, 'signature': "(num_frames: int = 20, spinner_type: str = 'dots', size: int = 100, color: tuple[int, int, int] = (100, 150, 255), frame_width: int = 128, frame_height: int = 128, bg_color: tuple[int, int, int] = (255, 255, 255)) -> list[Image.Image]", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_create_loading_spinner() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_loading_spinner', 'is_async': False, 'signature': "(num_frames: int = 20, spinner_type: str = 'dots', size: int = 100, color: tuple[int, int, int] = (100, 150, 255), frame_width: int = 128, frame_height: int = 128, bg_color: tuple[int, int, int] = (255, 255, 255)) -> list[Image.Image]", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_create_loading_spinner() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_loading_spinner', 'is_async': False, 'signature': "(num_frames: int = 20, spinner_type: str = 'dots', size: int = 100, color: tuple[int, int, int] = (100, 150, 255), frame_width: int = 128, frame_height: int = 128, bg_color: tuple[int, int, int] = (255, 255, 255)) -> list[Image.Image]", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_create_loading_spinner() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_loading_spinner', 'is_async': False, 'signature': "(num_frames: int = 20, spinner_type: str = 'dots', size: int = 100, color: tuple[int, int, int] = (100, 150, 255), frame_width: int = 128, frame_height: int = 128, bg_color: tuple[int, int, int] = (255, 255, 255)) -> list[Image.Image]", 'occurrence': 1}, variant=2)
