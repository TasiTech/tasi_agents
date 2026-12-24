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

MODULE_PATH = "src.agent.skills.document-skills.pptx.scripts.inventory"
SOURCE_FILE = "src/agent/skills/document-skills/pptx/scripts/inventory.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['main', 'ShapeWithPosition', 'ParagraphData', 'ShapeData', 'is_valid_shape', 'collect_shapes_with_absolute_positions', 'sort_shapes_by_position', 'calculate_overlap', 'detect_overlaps', 'extract_text_inventory', 'get_inventory_as_dict', 'save_inventory']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'main', 'is_async': False, 'signature': '()', 'occurrence': 1}, {'qualname': 'ParagraphData.__init__', 'is_async': False, 'signature': '(self, paragraph: Any)', 'occurrence': 1}, {'qualname': 'ParagraphData.to_dict', 'is_async': False, 'signature': '(self) -> ParagraphDict', 'occurrence': 1}, {'qualname': 'ShapeData.emu_to_inches', 'is_async': False, 'signature': '(emu: int) -> float', 'occurrence': 1}, {'qualname': 'ShapeData.inches_to_pixels', 'is_async': False, 'signature': '(inches: float, dpi: int = 96) -> int', 'occurrence': 1}, {'qualname': 'ShapeData.get_font_path', 'is_async': False, 'signature': '(font_name: str) -> Optional[str]', 'occurrence': 1}, {'qualname': 'ShapeData.get_slide_dimensions', 'is_async': False, 'signature': '(slide: Any) -> tuple[Optional[int], Optional[int]]', 'occurrence': 1}, {'qualname': 'ShapeData.get_default_font_size', 'is_async': False, 'signature': '(shape: BaseShape, slide_layout: Any) -> Optional[float]', 'occurrence': 1}, {'qualname': 'ShapeData.__init__', 'is_async': False, 'signature': '(self, shape: BaseShape, absolute_left: Optional[int] = None, absolute_top: Optional[int] = None, slide: Optional[Any] = None)', 'occurrence': 1}, {'qualname': 'ShapeData.paragraphs', 'is_async': False, 'signature': '(self) -> List[ParagraphData]', 'occurrence': 1}, {'qualname': 'ShapeData._get_default_font_size', 'is_async': False, 'signature': '(self) -> int', 'occurrence': 1}, {'qualname': 'ShapeData._get_usable_dimensions', 'is_async': False, 'signature': '(self, text_frame) -> Tuple[int, int]', 'occurrence': 1}, {'qualname': 'ShapeData._wrap_text_line', 'is_async': False, 'signature': '(self, line: str, max_width_px: int, draw, font) -> List[str]', 'occurrence': 1}, {'qualname': 'ShapeData._estimate_frame_overflow', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1}, {'qualname': 'ShapeData._calculate_slide_overflow', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1}, {'qualname': 'ShapeData._detect_bullet_issues', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1}, {'qualname': 'ShapeData.has_any_issues', 'is_async': False, 'signature': '(self) -> bool', 'occurrence': 1}, {'qualname': 'ShapeData.to_dict', 'is_async': False, 'signature': '(self) -> ShapeDict', 'occurrence': 1}, {'qualname': 'is_valid_shape', 'is_async': False, 'signature': '(shape: BaseShape) -> bool', 'occurrence': 1}, {'qualname': 'collect_shapes_with_absolute_positions', 'is_async': False, 'signature': '(shape: BaseShape, parent_left: int = 0, parent_top: int = 0) -> List[ShapeWithPosition]', 'occurrence': 1}, {'qualname': 'sort_shapes_by_position', 'is_async': False, 'signature': '(shapes: List[ShapeData]) -> List[ShapeData]', 'occurrence': 1}, {'qualname': 'calculate_overlap', 'is_async': False, 'signature': '(rect1: Tuple[float, float, float, float], rect2: Tuple[float, float, float, float], tolerance: float = 0.05) -> Tuple[bool, float]', 'occurrence': 1}, {'qualname': 'detect_overlaps', 'is_async': False, 'signature': '(shapes: List[ShapeData]) -> None', 'occurrence': 1}, {'qualname': 'extract_text_inventory', 'is_async': False, 'signature': '(pptx_path: Path, prs: Optional[Any] = None, issues_only: bool = False) -> InventoryData', 'occurrence': 1}, {'qualname': 'get_inventory_as_dict', 'is_async': False, 'signature': '(pptx_path: Path, issues_only: bool = False) -> InventoryDict', 'occurrence': 1}, {'qualname': 'save_inventory', 'is_async': False, 'signature': '(inventory: InventoryData, output_path: Path) -> None', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_main() -> None:
    assert_function_snapshot(SOURCE_FILE, 'main', {'qualname': 'main', 'is_async': False, 'signature': '()', 'occurrence': 1})


def test_behavior_positive_1__0001_main() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'main', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_main() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'main', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_main() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'main', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_main() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'main', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_paragraphdata___init() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ParagraphData.__init__', {'qualname': 'ParagraphData.__init__', 'is_async': False, 'signature': '(self, paragraph: Any)', 'occurrence': 1})


def test_behavior_positive_1__0002_paragraphdata___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ParagraphData.__init__', 'is_async': False, 'signature': '(self, paragraph: Any)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_paragraphdata___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ParagraphData.__init__', 'is_async': False, 'signature': '(self, paragraph: Any)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_paragraphdata___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ParagraphData.__init__', 'is_async': False, 'signature': '(self, paragraph: Any)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_paragraphdata___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ParagraphData.__init__', 'is_async': False, 'signature': '(self, paragraph: Any)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_paragraphdata_to_dict() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ParagraphData.to_dict', {'qualname': 'ParagraphData.to_dict', 'is_async': False, 'signature': '(self) -> ParagraphDict', 'occurrence': 1})


def test_behavior_positive_1__0003_paragraphdata_to_dict() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ParagraphData.to_dict', 'is_async': False, 'signature': '(self) -> ParagraphDict', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_paragraphdata_to_dict() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ParagraphData.to_dict', 'is_async': False, 'signature': '(self) -> ParagraphDict', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_paragraphdata_to_dict() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ParagraphData.to_dict', 'is_async': False, 'signature': '(self) -> ParagraphDict', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_paragraphdata_to_dict() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ParagraphData.to_dict', 'is_async': False, 'signature': '(self) -> ParagraphDict', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_shapedata_emu_to_inches() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ShapeData.emu_to_inches', {'qualname': 'ShapeData.emu_to_inches', 'is_async': False, 'signature': '(emu: int) -> float', 'occurrence': 1})


def test_behavior_positive_1__0004_shapedata_emu_to_inches() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShapeData.emu_to_inches', 'is_async': False, 'signature': '(emu: int) -> float', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_shapedata_emu_to_inches() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShapeData.emu_to_inches', 'is_async': False, 'signature': '(emu: int) -> float', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_shapedata_emu_to_inches() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShapeData.emu_to_inches', 'is_async': False, 'signature': '(emu: int) -> float', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_shapedata_emu_to_inches() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShapeData.emu_to_inches', 'is_async': False, 'signature': '(emu: int) -> float', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_shapedata_inches_to_pixels() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ShapeData.inches_to_pixels', {'qualname': 'ShapeData.inches_to_pixels', 'is_async': False, 'signature': '(inches: float, dpi: int = 96) -> int', 'occurrence': 1})


def test_behavior_positive_1__0005_shapedata_inches_to_pixels() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShapeData.inches_to_pixels', 'is_async': False, 'signature': '(inches: float, dpi: int = 96) -> int', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_shapedata_inches_to_pixels() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShapeData.inches_to_pixels', 'is_async': False, 'signature': '(inches: float, dpi: int = 96) -> int', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_shapedata_inches_to_pixels() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShapeData.inches_to_pixels', 'is_async': False, 'signature': '(inches: float, dpi: int = 96) -> int', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_shapedata_inches_to_pixels() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShapeData.inches_to_pixels', 'is_async': False, 'signature': '(inches: float, dpi: int = 96) -> int', 'occurrence': 1}, variant=2)


def test_function_snapshot__0006_shapedata_get_font_path() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ShapeData.get_font_path', {'qualname': 'ShapeData.get_font_path', 'is_async': False, 'signature': '(font_name: str) -> Optional[str]', 'occurrence': 1})


def test_behavior_positive_1__0006_shapedata_get_font_path() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShapeData.get_font_path', 'is_async': False, 'signature': '(font_name: str) -> Optional[str]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0006_shapedata_get_font_path() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShapeData.get_font_path', 'is_async': False, 'signature': '(font_name: str) -> Optional[str]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0006_shapedata_get_font_path() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShapeData.get_font_path', 'is_async': False, 'signature': '(font_name: str) -> Optional[str]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0006_shapedata_get_font_path() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShapeData.get_font_path', 'is_async': False, 'signature': '(font_name: str) -> Optional[str]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0007_shapedata_get_slide_dimensions() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ShapeData.get_slide_dimensions', {'qualname': 'ShapeData.get_slide_dimensions', 'is_async': False, 'signature': '(slide: Any) -> tuple[Optional[int], Optional[int]]', 'occurrence': 1})


def test_behavior_positive_1__0007_shapedata_get_slide_dimensions() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShapeData.get_slide_dimensions', 'is_async': False, 'signature': '(slide: Any) -> tuple[Optional[int], Optional[int]]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0007_shapedata_get_slide_dimensions() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShapeData.get_slide_dimensions', 'is_async': False, 'signature': '(slide: Any) -> tuple[Optional[int], Optional[int]]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0007_shapedata_get_slide_dimensions() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShapeData.get_slide_dimensions', 'is_async': False, 'signature': '(slide: Any) -> tuple[Optional[int], Optional[int]]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0007_shapedata_get_slide_dimensions() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShapeData.get_slide_dimensions', 'is_async': False, 'signature': '(slide: Any) -> tuple[Optional[int], Optional[int]]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0008_shapedata_get_default_font_size() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ShapeData.get_default_font_size', {'qualname': 'ShapeData.get_default_font_size', 'is_async': False, 'signature': '(shape: BaseShape, slide_layout: Any) -> Optional[float]', 'occurrence': 1})


def test_behavior_positive_1__0008_shapedata_get_default_font_size() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShapeData.get_default_font_size', 'is_async': False, 'signature': '(shape: BaseShape, slide_layout: Any) -> Optional[float]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0008_shapedata_get_default_font_size() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShapeData.get_default_font_size', 'is_async': False, 'signature': '(shape: BaseShape, slide_layout: Any) -> Optional[float]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0008_shapedata_get_default_font_size() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShapeData.get_default_font_size', 'is_async': False, 'signature': '(shape: BaseShape, slide_layout: Any) -> Optional[float]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0008_shapedata_get_default_font_size() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShapeData.get_default_font_size', 'is_async': False, 'signature': '(shape: BaseShape, slide_layout: Any) -> Optional[float]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0009_shapedata___init() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ShapeData.__init__', {'qualname': 'ShapeData.__init__', 'is_async': False, 'signature': '(self, shape: BaseShape, absolute_left: Optional[int] = None, absolute_top: Optional[int] = None, slide: Optional[Any] = None)', 'occurrence': 1})


def test_behavior_positive_1__0009_shapedata___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShapeData.__init__', 'is_async': False, 'signature': '(self, shape: BaseShape, absolute_left: Optional[int] = None, absolute_top: Optional[int] = None, slide: Optional[Any] = None)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0009_shapedata___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShapeData.__init__', 'is_async': False, 'signature': '(self, shape: BaseShape, absolute_left: Optional[int] = None, absolute_top: Optional[int] = None, slide: Optional[Any] = None)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0009_shapedata___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShapeData.__init__', 'is_async': False, 'signature': '(self, shape: BaseShape, absolute_left: Optional[int] = None, absolute_top: Optional[int] = None, slide: Optional[Any] = None)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0009_shapedata___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShapeData.__init__', 'is_async': False, 'signature': '(self, shape: BaseShape, absolute_left: Optional[int] = None, absolute_top: Optional[int] = None, slide: Optional[Any] = None)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0010_shapedata_paragraphs() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ShapeData.paragraphs', {'qualname': 'ShapeData.paragraphs', 'is_async': False, 'signature': '(self) -> List[ParagraphData]', 'occurrence': 1})


def test_behavior_positive_1__0010_shapedata_paragraphs() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShapeData.paragraphs', 'is_async': False, 'signature': '(self) -> List[ParagraphData]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0010_shapedata_paragraphs() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShapeData.paragraphs', 'is_async': False, 'signature': '(self) -> List[ParagraphData]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0010_shapedata_paragraphs() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShapeData.paragraphs', 'is_async': False, 'signature': '(self) -> List[ParagraphData]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0010_shapedata_paragraphs() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShapeData.paragraphs', 'is_async': False, 'signature': '(self) -> List[ParagraphData]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0011_shapedata__get_default_font_size() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ShapeData._get_default_font_size', {'qualname': 'ShapeData._get_default_font_size', 'is_async': False, 'signature': '(self) -> int', 'occurrence': 1})


def test_behavior_positive_1__0011_shapedata__get_default_font_size() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShapeData._get_default_font_size', 'is_async': False, 'signature': '(self) -> int', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0011_shapedata__get_default_font_size() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShapeData._get_default_font_size', 'is_async': False, 'signature': '(self) -> int', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0011_shapedata__get_default_font_size() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShapeData._get_default_font_size', 'is_async': False, 'signature': '(self) -> int', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0011_shapedata__get_default_font_size() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShapeData._get_default_font_size', 'is_async': False, 'signature': '(self) -> int', 'occurrence': 1}, variant=2)


def test_function_snapshot__0012_shapedata__get_usable_dimensions() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ShapeData._get_usable_dimensions', {'qualname': 'ShapeData._get_usable_dimensions', 'is_async': False, 'signature': '(self, text_frame) -> Tuple[int, int]', 'occurrence': 1})


def test_behavior_positive_1__0012_shapedata__get_usable_dimensions() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShapeData._get_usable_dimensions', 'is_async': False, 'signature': '(self, text_frame) -> Tuple[int, int]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0012_shapedata__get_usable_dimensions() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShapeData._get_usable_dimensions', 'is_async': False, 'signature': '(self, text_frame) -> Tuple[int, int]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0012_shapedata__get_usable_dimensions() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShapeData._get_usable_dimensions', 'is_async': False, 'signature': '(self, text_frame) -> Tuple[int, int]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0012_shapedata__get_usable_dimensions() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShapeData._get_usable_dimensions', 'is_async': False, 'signature': '(self, text_frame) -> Tuple[int, int]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0013_shapedata__wrap_text_line() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ShapeData._wrap_text_line', {'qualname': 'ShapeData._wrap_text_line', 'is_async': False, 'signature': '(self, line: str, max_width_px: int, draw, font) -> List[str]', 'occurrence': 1})


def test_behavior_positive_1__0013_shapedata__wrap_text_line() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShapeData._wrap_text_line', 'is_async': False, 'signature': '(self, line: str, max_width_px: int, draw, font) -> List[str]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0013_shapedata__wrap_text_line() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShapeData._wrap_text_line', 'is_async': False, 'signature': '(self, line: str, max_width_px: int, draw, font) -> List[str]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0013_shapedata__wrap_text_line() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShapeData._wrap_text_line', 'is_async': False, 'signature': '(self, line: str, max_width_px: int, draw, font) -> List[str]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0013_shapedata__wrap_text_line() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShapeData._wrap_text_line', 'is_async': False, 'signature': '(self, line: str, max_width_px: int, draw, font) -> List[str]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0014_shapedata__estimate_frame_overflow() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ShapeData._estimate_frame_overflow', {'qualname': 'ShapeData._estimate_frame_overflow', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1})


def test_behavior_positive_1__0014_shapedata__estimate_frame_overflow() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShapeData._estimate_frame_overflow', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0014_shapedata__estimate_frame_overflow() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShapeData._estimate_frame_overflow', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0014_shapedata__estimate_frame_overflow() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShapeData._estimate_frame_overflow', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0014_shapedata__estimate_frame_overflow() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShapeData._estimate_frame_overflow', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0015_shapedata__calculate_slide_overflow() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ShapeData._calculate_slide_overflow', {'qualname': 'ShapeData._calculate_slide_overflow', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1})


def test_behavior_positive_1__0015_shapedata__calculate_slide_overflow() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShapeData._calculate_slide_overflow', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0015_shapedata__calculate_slide_overflow() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShapeData._calculate_slide_overflow', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0015_shapedata__calculate_slide_overflow() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShapeData._calculate_slide_overflow', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0015_shapedata__calculate_slide_overflow() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShapeData._calculate_slide_overflow', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0016_shapedata__detect_bullet_issues() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ShapeData._detect_bullet_issues', {'qualname': 'ShapeData._detect_bullet_issues', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1})


def test_behavior_positive_1__0016_shapedata__detect_bullet_issues() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShapeData._detect_bullet_issues', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0016_shapedata__detect_bullet_issues() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShapeData._detect_bullet_issues', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0016_shapedata__detect_bullet_issues() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShapeData._detect_bullet_issues', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0016_shapedata__detect_bullet_issues() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShapeData._detect_bullet_issues', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0017_shapedata_has_any_issues() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ShapeData.has_any_issues', {'qualname': 'ShapeData.has_any_issues', 'is_async': False, 'signature': '(self) -> bool', 'occurrence': 1})


def test_behavior_positive_1__0017_shapedata_has_any_issues() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShapeData.has_any_issues', 'is_async': False, 'signature': '(self) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0017_shapedata_has_any_issues() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShapeData.has_any_issues', 'is_async': False, 'signature': '(self) -> bool', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0017_shapedata_has_any_issues() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShapeData.has_any_issues', 'is_async': False, 'signature': '(self) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0017_shapedata_has_any_issues() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShapeData.has_any_issues', 'is_async': False, 'signature': '(self) -> bool', 'occurrence': 1}, variant=2)


def test_function_snapshot__0018_shapedata_to_dict() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ShapeData.to_dict', {'qualname': 'ShapeData.to_dict', 'is_async': False, 'signature': '(self) -> ShapeDict', 'occurrence': 1})


def test_behavior_positive_1__0018_shapedata_to_dict() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShapeData.to_dict', 'is_async': False, 'signature': '(self) -> ShapeDict', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0018_shapedata_to_dict() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShapeData.to_dict', 'is_async': False, 'signature': '(self) -> ShapeDict', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0018_shapedata_to_dict() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShapeData.to_dict', 'is_async': False, 'signature': '(self) -> ShapeDict', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0018_shapedata_to_dict() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ShapeData.to_dict', 'is_async': False, 'signature': '(self) -> ShapeDict', 'occurrence': 1}, variant=2)


def test_function_snapshot__0019_is_valid_shape() -> None:
    assert_function_snapshot(SOURCE_FILE, 'is_valid_shape', {'qualname': 'is_valid_shape', 'is_async': False, 'signature': '(shape: BaseShape) -> bool', 'occurrence': 1})


def test_behavior_positive_1__0019_is_valid_shape() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'is_valid_shape', 'is_async': False, 'signature': '(shape: BaseShape) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0019_is_valid_shape() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'is_valid_shape', 'is_async': False, 'signature': '(shape: BaseShape) -> bool', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0019_is_valid_shape() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'is_valid_shape', 'is_async': False, 'signature': '(shape: BaseShape) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0019_is_valid_shape() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'is_valid_shape', 'is_async': False, 'signature': '(shape: BaseShape) -> bool', 'occurrence': 1}, variant=2)


def test_function_snapshot__0020_collect_shapes_with_absolute_positions() -> None:
    assert_function_snapshot(SOURCE_FILE, 'collect_shapes_with_absolute_positions', {'qualname': 'collect_shapes_with_absolute_positions', 'is_async': False, 'signature': '(shape: BaseShape, parent_left: int = 0, parent_top: int = 0) -> List[ShapeWithPosition]', 'occurrence': 1})


def test_behavior_positive_1__0020_collect_shapes_with_absolute_positions() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'collect_shapes_with_absolute_positions', 'is_async': False, 'signature': '(shape: BaseShape, parent_left: int = 0, parent_top: int = 0) -> List[ShapeWithPosition]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0020_collect_shapes_with_absolute_positions() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'collect_shapes_with_absolute_positions', 'is_async': False, 'signature': '(shape: BaseShape, parent_left: int = 0, parent_top: int = 0) -> List[ShapeWithPosition]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0020_collect_shapes_with_absolute_positions() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'collect_shapes_with_absolute_positions', 'is_async': False, 'signature': '(shape: BaseShape, parent_left: int = 0, parent_top: int = 0) -> List[ShapeWithPosition]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0020_collect_shapes_with_absolute_positions() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'collect_shapes_with_absolute_positions', 'is_async': False, 'signature': '(shape: BaseShape, parent_left: int = 0, parent_top: int = 0) -> List[ShapeWithPosition]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0021_sort_shapes_by_position() -> None:
    assert_function_snapshot(SOURCE_FILE, 'sort_shapes_by_position', {'qualname': 'sort_shapes_by_position', 'is_async': False, 'signature': '(shapes: List[ShapeData]) -> List[ShapeData]', 'occurrence': 1})


def test_behavior_positive_1__0021_sort_shapes_by_position() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'sort_shapes_by_position', 'is_async': False, 'signature': '(shapes: List[ShapeData]) -> List[ShapeData]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0021_sort_shapes_by_position() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'sort_shapes_by_position', 'is_async': False, 'signature': '(shapes: List[ShapeData]) -> List[ShapeData]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0021_sort_shapes_by_position() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'sort_shapes_by_position', 'is_async': False, 'signature': '(shapes: List[ShapeData]) -> List[ShapeData]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0021_sort_shapes_by_position() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'sort_shapes_by_position', 'is_async': False, 'signature': '(shapes: List[ShapeData]) -> List[ShapeData]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0022_calculate_overlap() -> None:
    assert_function_snapshot(SOURCE_FILE, 'calculate_overlap', {'qualname': 'calculate_overlap', 'is_async': False, 'signature': '(rect1: Tuple[float, float, float, float], rect2: Tuple[float, float, float, float], tolerance: float = 0.05) -> Tuple[bool, float]', 'occurrence': 1})


def test_behavior_positive_1__0022_calculate_overlap() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'calculate_overlap', 'is_async': False, 'signature': '(rect1: Tuple[float, float, float, float], rect2: Tuple[float, float, float, float], tolerance: float = 0.05) -> Tuple[bool, float]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0022_calculate_overlap() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'calculate_overlap', 'is_async': False, 'signature': '(rect1: Tuple[float, float, float, float], rect2: Tuple[float, float, float, float], tolerance: float = 0.05) -> Tuple[bool, float]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0022_calculate_overlap() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'calculate_overlap', 'is_async': False, 'signature': '(rect1: Tuple[float, float, float, float], rect2: Tuple[float, float, float, float], tolerance: float = 0.05) -> Tuple[bool, float]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0022_calculate_overlap() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'calculate_overlap', 'is_async': False, 'signature': '(rect1: Tuple[float, float, float, float], rect2: Tuple[float, float, float, float], tolerance: float = 0.05) -> Tuple[bool, float]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0023_detect_overlaps() -> None:
    assert_function_snapshot(SOURCE_FILE, 'detect_overlaps', {'qualname': 'detect_overlaps', 'is_async': False, 'signature': '(shapes: List[ShapeData]) -> None', 'occurrence': 1})


def test_behavior_positive_1__0023_detect_overlaps() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'detect_overlaps', 'is_async': False, 'signature': '(shapes: List[ShapeData]) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0023_detect_overlaps() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'detect_overlaps', 'is_async': False, 'signature': '(shapes: List[ShapeData]) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0023_detect_overlaps() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'detect_overlaps', 'is_async': False, 'signature': '(shapes: List[ShapeData]) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0023_detect_overlaps() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'detect_overlaps', 'is_async': False, 'signature': '(shapes: List[ShapeData]) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0024_extract_text_inventory() -> None:
    assert_function_snapshot(SOURCE_FILE, 'extract_text_inventory', {'qualname': 'extract_text_inventory', 'is_async': False, 'signature': '(pptx_path: Path, prs: Optional[Any] = None, issues_only: bool = False) -> InventoryData', 'occurrence': 1})


def test_behavior_positive_1__0024_extract_text_inventory() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'extract_text_inventory', 'is_async': False, 'signature': '(pptx_path: Path, prs: Optional[Any] = None, issues_only: bool = False) -> InventoryData', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0024_extract_text_inventory() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'extract_text_inventory', 'is_async': False, 'signature': '(pptx_path: Path, prs: Optional[Any] = None, issues_only: bool = False) -> InventoryData', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0024_extract_text_inventory() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'extract_text_inventory', 'is_async': False, 'signature': '(pptx_path: Path, prs: Optional[Any] = None, issues_only: bool = False) -> InventoryData', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0024_extract_text_inventory() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'extract_text_inventory', 'is_async': False, 'signature': '(pptx_path: Path, prs: Optional[Any] = None, issues_only: bool = False) -> InventoryData', 'occurrence': 1}, variant=2)


def test_function_snapshot__0025_get_inventory_as_dict() -> None:
    assert_function_snapshot(SOURCE_FILE, 'get_inventory_as_dict', {'qualname': 'get_inventory_as_dict', 'is_async': False, 'signature': '(pptx_path: Path, issues_only: bool = False) -> InventoryDict', 'occurrence': 1})


def test_behavior_positive_1__0025_get_inventory_as_dict() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_inventory_as_dict', 'is_async': False, 'signature': '(pptx_path: Path, issues_only: bool = False) -> InventoryDict', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0025_get_inventory_as_dict() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_inventory_as_dict', 'is_async': False, 'signature': '(pptx_path: Path, issues_only: bool = False) -> InventoryDict', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0025_get_inventory_as_dict() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_inventory_as_dict', 'is_async': False, 'signature': '(pptx_path: Path, issues_only: bool = False) -> InventoryDict', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0025_get_inventory_as_dict() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_inventory_as_dict', 'is_async': False, 'signature': '(pptx_path: Path, issues_only: bool = False) -> InventoryDict', 'occurrence': 1}, variant=2)


def test_function_snapshot__0026_save_inventory() -> None:
    assert_function_snapshot(SOURCE_FILE, 'save_inventory', {'qualname': 'save_inventory', 'is_async': False, 'signature': '(inventory: InventoryData, output_path: Path) -> None', 'occurrence': 1})


def test_behavior_positive_1__0026_save_inventory() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'save_inventory', 'is_async': False, 'signature': '(inventory: InventoryData, output_path: Path) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0026_save_inventory() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'save_inventory', 'is_async': False, 'signature': '(inventory: InventoryData, output_path: Path) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0026_save_inventory() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'save_inventory', 'is_async': False, 'signature': '(inventory: InventoryData, output_path: Path) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0026_save_inventory() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'save_inventory', 'is_async': False, 'signature': '(inventory: InventoryData, output_path: Path) -> None', 'occurrence': 1}, variant=2)
