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

MODULE_PATH = "src.agent.skills.slack-gif-creator.core.gif_builder"
SOURCE_FILE = "src/agent/skills/slack-gif-creator/core/gif_builder.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['GIFBuilder']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'GIFBuilder.__init__', 'is_async': False, 'signature': '(self, width: int = 480, height: int = 480, fps: int = 15)', 'occurrence': 1}, {'qualname': 'GIFBuilder.add_frame', 'is_async': False, 'signature': '(self, frame: np.ndarray | Image.Image)', 'occurrence': 1}, {'qualname': 'GIFBuilder.add_frames', 'is_async': False, 'signature': '(self, frames: list[np.ndarray | Image.Image])', 'occurrence': 1}, {'qualname': 'GIFBuilder.optimize_colors', 'is_async': False, 'signature': '(self, num_colors: int = 128, use_global_palette: bool = True) -> list[np.ndarray]', 'occurrence': 1}, {'qualname': 'GIFBuilder.deduplicate_frames', 'is_async': False, 'signature': '(self, threshold: float = 0.9995) -> int', 'occurrence': 1}, {'qualname': 'GIFBuilder.save', 'is_async': False, 'signature': '(self, output_path: str | Path, num_colors: int = 128, optimize_for_emoji: bool = False, remove_duplicates: bool = False) -> dict', 'occurrence': 1}, {'qualname': 'GIFBuilder.clear', 'is_async': False, 'signature': '(self)', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_gifbuilder___init() -> None:
    assert_function_snapshot(SOURCE_FILE, 'GIFBuilder.__init__', {'qualname': 'GIFBuilder.__init__', 'is_async': False, 'signature': '(self, width: int = 480, height: int = 480, fps: int = 15)', 'occurrence': 1})


def test_behavior_positive_1__0001_gifbuilder___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'GIFBuilder.__init__', 'is_async': False, 'signature': '(self, width: int = 480, height: int = 480, fps: int = 15)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_gifbuilder___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'GIFBuilder.__init__', 'is_async': False, 'signature': '(self, width: int = 480, height: int = 480, fps: int = 15)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_gifbuilder___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'GIFBuilder.__init__', 'is_async': False, 'signature': '(self, width: int = 480, height: int = 480, fps: int = 15)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_gifbuilder___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'GIFBuilder.__init__', 'is_async': False, 'signature': '(self, width: int = 480, height: int = 480, fps: int = 15)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_gifbuilder_add_frame() -> None:
    assert_function_snapshot(SOURCE_FILE, 'GIFBuilder.add_frame', {'qualname': 'GIFBuilder.add_frame', 'is_async': False, 'signature': '(self, frame: np.ndarray | Image.Image)', 'occurrence': 1})


def test_behavior_positive_1__0002_gifbuilder_add_frame() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'GIFBuilder.add_frame', 'is_async': False, 'signature': '(self, frame: np.ndarray | Image.Image)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_gifbuilder_add_frame() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'GIFBuilder.add_frame', 'is_async': False, 'signature': '(self, frame: np.ndarray | Image.Image)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_gifbuilder_add_frame() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'GIFBuilder.add_frame', 'is_async': False, 'signature': '(self, frame: np.ndarray | Image.Image)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_gifbuilder_add_frame() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'GIFBuilder.add_frame', 'is_async': False, 'signature': '(self, frame: np.ndarray | Image.Image)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_gifbuilder_add_frames() -> None:
    assert_function_snapshot(SOURCE_FILE, 'GIFBuilder.add_frames', {'qualname': 'GIFBuilder.add_frames', 'is_async': False, 'signature': '(self, frames: list[np.ndarray | Image.Image])', 'occurrence': 1})


def test_behavior_positive_1__0003_gifbuilder_add_frames() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'GIFBuilder.add_frames', 'is_async': False, 'signature': '(self, frames: list[np.ndarray | Image.Image])', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_gifbuilder_add_frames() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'GIFBuilder.add_frames', 'is_async': False, 'signature': '(self, frames: list[np.ndarray | Image.Image])', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_gifbuilder_add_frames() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'GIFBuilder.add_frames', 'is_async': False, 'signature': '(self, frames: list[np.ndarray | Image.Image])', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_gifbuilder_add_frames() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'GIFBuilder.add_frames', 'is_async': False, 'signature': '(self, frames: list[np.ndarray | Image.Image])', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_gifbuilder_optimize_colors() -> None:
    assert_function_snapshot(SOURCE_FILE, 'GIFBuilder.optimize_colors', {'qualname': 'GIFBuilder.optimize_colors', 'is_async': False, 'signature': '(self, num_colors: int = 128, use_global_palette: bool = True) -> list[np.ndarray]', 'occurrence': 1})


def test_behavior_positive_1__0004_gifbuilder_optimize_colors() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'GIFBuilder.optimize_colors', 'is_async': False, 'signature': '(self, num_colors: int = 128, use_global_palette: bool = True) -> list[np.ndarray]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_gifbuilder_optimize_colors() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'GIFBuilder.optimize_colors', 'is_async': False, 'signature': '(self, num_colors: int = 128, use_global_palette: bool = True) -> list[np.ndarray]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_gifbuilder_optimize_colors() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'GIFBuilder.optimize_colors', 'is_async': False, 'signature': '(self, num_colors: int = 128, use_global_palette: bool = True) -> list[np.ndarray]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_gifbuilder_optimize_colors() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'GIFBuilder.optimize_colors', 'is_async': False, 'signature': '(self, num_colors: int = 128, use_global_palette: bool = True) -> list[np.ndarray]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_gifbuilder_deduplicate_frames() -> None:
    assert_function_snapshot(SOURCE_FILE, 'GIFBuilder.deduplicate_frames', {'qualname': 'GIFBuilder.deduplicate_frames', 'is_async': False, 'signature': '(self, threshold: float = 0.9995) -> int', 'occurrence': 1})


def test_behavior_positive_1__0005_gifbuilder_deduplicate_frames() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'GIFBuilder.deduplicate_frames', 'is_async': False, 'signature': '(self, threshold: float = 0.9995) -> int', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_gifbuilder_deduplicate_frames() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'GIFBuilder.deduplicate_frames', 'is_async': False, 'signature': '(self, threshold: float = 0.9995) -> int', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_gifbuilder_deduplicate_frames() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'GIFBuilder.deduplicate_frames', 'is_async': False, 'signature': '(self, threshold: float = 0.9995) -> int', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_gifbuilder_deduplicate_frames() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'GIFBuilder.deduplicate_frames', 'is_async': False, 'signature': '(self, threshold: float = 0.9995) -> int', 'occurrence': 1}, variant=2)


def test_function_snapshot__0006_gifbuilder_save() -> None:
    assert_function_snapshot(SOURCE_FILE, 'GIFBuilder.save', {'qualname': 'GIFBuilder.save', 'is_async': False, 'signature': '(self, output_path: str | Path, num_colors: int = 128, optimize_for_emoji: bool = False, remove_duplicates: bool = False) -> dict', 'occurrence': 1})


def test_behavior_positive_1__0006_gifbuilder_save() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'GIFBuilder.save', 'is_async': False, 'signature': '(self, output_path: str | Path, num_colors: int = 128, optimize_for_emoji: bool = False, remove_duplicates: bool = False) -> dict', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0006_gifbuilder_save() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'GIFBuilder.save', 'is_async': False, 'signature': '(self, output_path: str | Path, num_colors: int = 128, optimize_for_emoji: bool = False, remove_duplicates: bool = False) -> dict', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0006_gifbuilder_save() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'GIFBuilder.save', 'is_async': False, 'signature': '(self, output_path: str | Path, num_colors: int = 128, optimize_for_emoji: bool = False, remove_duplicates: bool = False) -> dict', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0006_gifbuilder_save() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'GIFBuilder.save', 'is_async': False, 'signature': '(self, output_path: str | Path, num_colors: int = 128, optimize_for_emoji: bool = False, remove_duplicates: bool = False) -> dict', 'occurrence': 1}, variant=2)


def test_function_snapshot__0007_gifbuilder_clear() -> None:
    assert_function_snapshot(SOURCE_FILE, 'GIFBuilder.clear', {'qualname': 'GIFBuilder.clear', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0007_gifbuilder_clear() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'GIFBuilder.clear', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0007_gifbuilder_clear() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'GIFBuilder.clear', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0007_gifbuilder_clear() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'GIFBuilder.clear', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0007_gifbuilder_clear() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'GIFBuilder.clear', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)
