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

MODULE_PATH = "src.agent.skills.slack-gif-creator.templates.kaleidoscope"
SOURCE_FILE = "src/agent/skills/slack-gif-creator/templates/kaleidoscope.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['apply_kaleidoscope', 'apply_simple_mirror', 'create_kaleidoscope_animation']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'apply_kaleidoscope', 'is_async': False, 'signature': '(frame: Image.Image, segments: int = 8, center: tuple[int, int] | None = None) -> Image.Image', 'occurrence': 1}, {'qualname': 'apply_simple_mirror', 'is_async': False, 'signature': "(frame: Image.Image, mode: str = 'quad') -> Image.Image", 'occurrence': 1}, {'qualname': 'create_kaleidoscope_animation', 'is_async': False, 'signature': '(base_frame: Image.Image | None = None, num_frames: int = 30, segments: int = 8, rotation_speed: float = 1.0, width: int = 480, height: int = 480) -> list[Image.Image]', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_apply_kaleidoscope() -> None:
    assert_function_snapshot(SOURCE_FILE, 'apply_kaleidoscope', {'qualname': 'apply_kaleidoscope', 'is_async': False, 'signature': '(frame: Image.Image, segments: int = 8, center: tuple[int, int] | None = None) -> Image.Image', 'occurrence': 1})


def test_behavior_positive_1__0001_apply_kaleidoscope() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'apply_kaleidoscope', 'is_async': False, 'signature': '(frame: Image.Image, segments: int = 8, center: tuple[int, int] | None = None) -> Image.Image', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_apply_kaleidoscope() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'apply_kaleidoscope', 'is_async': False, 'signature': '(frame: Image.Image, segments: int = 8, center: tuple[int, int] | None = None) -> Image.Image', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_apply_kaleidoscope() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'apply_kaleidoscope', 'is_async': False, 'signature': '(frame: Image.Image, segments: int = 8, center: tuple[int, int] | None = None) -> Image.Image', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_apply_kaleidoscope() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'apply_kaleidoscope', 'is_async': False, 'signature': '(frame: Image.Image, segments: int = 8, center: tuple[int, int] | None = None) -> Image.Image', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_apply_simple_mirror() -> None:
    assert_function_snapshot(SOURCE_FILE, 'apply_simple_mirror', {'qualname': 'apply_simple_mirror', 'is_async': False, 'signature': "(frame: Image.Image, mode: str = 'quad') -> Image.Image", 'occurrence': 1})


def test_behavior_positive_1__0002_apply_simple_mirror() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'apply_simple_mirror', 'is_async': False, 'signature': "(frame: Image.Image, mode: str = 'quad') -> Image.Image", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_apply_simple_mirror() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'apply_simple_mirror', 'is_async': False, 'signature': "(frame: Image.Image, mode: str = 'quad') -> Image.Image", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_apply_simple_mirror() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'apply_simple_mirror', 'is_async': False, 'signature': "(frame: Image.Image, mode: str = 'quad') -> Image.Image", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_apply_simple_mirror() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'apply_simple_mirror', 'is_async': False, 'signature': "(frame: Image.Image, mode: str = 'quad') -> Image.Image", 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_create_kaleidoscope_animation() -> None:
    assert_function_snapshot(SOURCE_FILE, 'create_kaleidoscope_animation', {'qualname': 'create_kaleidoscope_animation', 'is_async': False, 'signature': '(base_frame: Image.Image | None = None, num_frames: int = 30, segments: int = 8, rotation_speed: float = 1.0, width: int = 480, height: int = 480) -> list[Image.Image]', 'occurrence': 1})


def test_behavior_positive_1__0003_create_kaleidoscope_animation() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_kaleidoscope_animation', 'is_async': False, 'signature': '(base_frame: Image.Image | None = None, num_frames: int = 30, segments: int = 8, rotation_speed: float = 1.0, width: int = 480, height: int = 480) -> list[Image.Image]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_create_kaleidoscope_animation() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_kaleidoscope_animation', 'is_async': False, 'signature': '(base_frame: Image.Image | None = None, num_frames: int = 30, segments: int = 8, rotation_speed: float = 1.0, width: int = 480, height: int = 480) -> list[Image.Image]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_create_kaleidoscope_animation() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_kaleidoscope_animation', 'is_async': False, 'signature': '(base_frame: Image.Image | None = None, num_frames: int = 30, segments: int = 8, rotation_speed: float = 1.0, width: int = 480, height: int = 480) -> list[Image.Image]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_create_kaleidoscope_animation() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_kaleidoscope_animation', 'is_async': False, 'signature': '(base_frame: Image.Image | None = None, num_frames: int = 30, segments: int = 8, rotation_speed: float = 1.0, width: int = 480, height: int = 480) -> list[Image.Image]', 'occurrence': 1}, variant=2)
