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

MODULE_PATH = "src.doc_processor.parser.markdown_chunker"
SOURCE_FILE = "src/doc_processor/parser/markdown_chunker.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['_remove_punctuation', '_calculate_overlap', '_parse_content', 'LineType', 'HeaderType', 'MarkdownHeaderTextSplitter', '_split_text_with_regex', 'TextSplitter', 'RecursiveCharacterTextSplitter', 'MarkdownChunker']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': '_remove_punctuation', 'is_async': False, 'signature': '(text)', 'occurrence': 1}, {'qualname': '_calculate_overlap', 'is_async': False, 'signature': '(str1, str2)', 'occurrence': 1}, {'qualname': '_parse_content', 'is_async': False, 'signature': '(block)', 'occurrence': 1}, {'qualname': 'MarkdownHeaderTextSplitter.__init__', 'is_async': False, 'signature': '(self, headers_to_split_on: List[Tuple[str, str]], return_each_line: bool = False, strip_headers: bool = True)', 'occurrence': 1}, {'qualname': 'MarkdownHeaderTextSplitter.aggregate_lines_to_chunks', 'is_async': False, 'signature': '(self, lines: List[LineType]) -> List[dict]', 'occurrence': 1}, {'qualname': 'MarkdownHeaderTextSplitter.split_text', 'is_async': False, 'signature': '(self, text: str) -> List[dict]', 'occurrence': 1}, {'qualname': '_split_text_with_regex', 'is_async': False, 'signature': "(text: str, separator: str, keep_separator: Union[bool, Literal['start', 'end']]) -> List[str]", 'occurrence': 1}, {'qualname': 'TextSplitter.__init__', 'is_async': False, 'signature': "(self, chunk_size: int = 500, chunk_overlap: int = 50, length_function: Callable[[str], int] = len, keep_separator: Union[bool, Literal['start', 'end']] = False, add_start_index: bool = False, strip_whitespace: bool = True) -> None", 'occurrence': 1}, {'qualname': 'TextSplitter.split_text', 'is_async': False, 'signature': '(self, text: str) -> List[str]', 'occurrence': 1}, {'qualname': 'TextSplitter.create_documents', 'is_async': False, 'signature': '(self, texts: List[str], metadatas: Optional[List[dict]] = None) -> List[dict]', 'occurrence': 1}, {'qualname': 'TextSplitter.split_documents', 'is_async': False, 'signature': '(self, documents: List[dict]) -> List[dict]', 'occurrence': 1}, {'qualname': 'TextSplitter._join_docs', 'is_async': False, 'signature': '(self, docs: List[str], separator: str) -> Optional[str]', 'occurrence': 1}, {'qualname': 'TextSplitter._merge_splits', 'is_async': False, 'signature': '(self, splits: Iterable[str], separator: str) -> List[str]', 'occurrence': 1}, {'qualname': 'RecursiveCharacterTextSplitter.__init__', 'is_async': False, 'signature': '(self, separators: Optional[List[str]] = None, keep_separator: bool = True, is_separator_regex: bool = False, **kwargs: Any) -> None', 'occurrence': 1}, {'qualname': 'RecursiveCharacterTextSplitter._split_text', 'is_async': False, 'signature': '(self, text: str, separators: List[str]) -> List[str]', 'occurrence': 1}, {'qualname': 'RecursiveCharacterTextSplitter.split_text', 'is_async': False, 'signature': '(self, text: str) -> List[str]', 'occurrence': 1}, {'qualname': 'MarkdownChunker.__call__', 'is_async': False, 'signature': '(self, filename, binary = None, chunk_size = 500, chunk_overlap = 50, from_page = 0, to_page = 100000, callback = None, **kwargs)', 'occurrence': 1}, {'qualname': 'MarkdownChunker._split_by_bold_text', 'is_async': False, 'signature': '(block) -> List[dict]', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_remove_punctuation() -> None:
    assert_function_snapshot(SOURCE_FILE, '_remove_punctuation', {'qualname': '_remove_punctuation', 'is_async': False, 'signature': '(text)', 'occurrence': 1})


def test_behavior_positive_1__0001_remove_punctuation() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_remove_punctuation', 'is_async': False, 'signature': '(text)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_remove_punctuation() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_remove_punctuation', 'is_async': False, 'signature': '(text)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_remove_punctuation() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_remove_punctuation', 'is_async': False, 'signature': '(text)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_remove_punctuation() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_remove_punctuation', 'is_async': False, 'signature': '(text)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_calculate_overlap() -> None:
    assert_function_snapshot(SOURCE_FILE, '_calculate_overlap', {'qualname': '_calculate_overlap', 'is_async': False, 'signature': '(str1, str2)', 'occurrence': 1})


def test_behavior_positive_1__0002_calculate_overlap() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_calculate_overlap', 'is_async': False, 'signature': '(str1, str2)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_calculate_overlap() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_calculate_overlap', 'is_async': False, 'signature': '(str1, str2)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_calculate_overlap() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_calculate_overlap', 'is_async': False, 'signature': '(str1, str2)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_calculate_overlap() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_calculate_overlap', 'is_async': False, 'signature': '(str1, str2)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_parse_content() -> None:
    assert_function_snapshot(SOURCE_FILE, '_parse_content', {'qualname': '_parse_content', 'is_async': False, 'signature': '(block)', 'occurrence': 1})


def test_behavior_positive_1__0003_parse_content() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_parse_content', 'is_async': False, 'signature': '(block)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_parse_content() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_parse_content', 'is_async': False, 'signature': '(block)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_parse_content() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_parse_content', 'is_async': False, 'signature': '(block)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_parse_content() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_parse_content', 'is_async': False, 'signature': '(block)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_markdownheadertextsplitter___init() -> None:
    assert_function_snapshot(SOURCE_FILE, 'MarkdownHeaderTextSplitter.__init__', {'qualname': 'MarkdownHeaderTextSplitter.__init__', 'is_async': False, 'signature': '(self, headers_to_split_on: List[Tuple[str, str]], return_each_line: bool = False, strip_headers: bool = True)', 'occurrence': 1})


def test_behavior_positive_1__0004_markdownheadertextsplitter___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'MarkdownHeaderTextSplitter.__init__', 'is_async': False, 'signature': '(self, headers_to_split_on: List[Tuple[str, str]], return_each_line: bool = False, strip_headers: bool = True)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_markdownheadertextsplitter___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'MarkdownHeaderTextSplitter.__init__', 'is_async': False, 'signature': '(self, headers_to_split_on: List[Tuple[str, str]], return_each_line: bool = False, strip_headers: bool = True)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_markdownheadertextsplitter___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'MarkdownHeaderTextSplitter.__init__', 'is_async': False, 'signature': '(self, headers_to_split_on: List[Tuple[str, str]], return_each_line: bool = False, strip_headers: bool = True)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_markdownheadertextsplitter___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'MarkdownHeaderTextSplitter.__init__', 'is_async': False, 'signature': '(self, headers_to_split_on: List[Tuple[str, str]], return_each_line: bool = False, strip_headers: bool = True)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_markdownheadertextsplitter_aggregate_lines_to_chunks() -> None:
    assert_function_snapshot(SOURCE_FILE, 'MarkdownHeaderTextSplitter.aggregate_lines_to_chunks', {'qualname': 'MarkdownHeaderTextSplitter.aggregate_lines_to_chunks', 'is_async': False, 'signature': '(self, lines: List[LineType]) -> List[dict]', 'occurrence': 1})


def test_behavior_positive_1__0005_markdownheadertextsplitter_aggregate_lines_to_chunks() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'MarkdownHeaderTextSplitter.aggregate_lines_to_chunks', 'is_async': False, 'signature': '(self, lines: List[LineType]) -> List[dict]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_markdownheadertextsplitter_aggregate_lines_to_chunks() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'MarkdownHeaderTextSplitter.aggregate_lines_to_chunks', 'is_async': False, 'signature': '(self, lines: List[LineType]) -> List[dict]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_markdownheadertextsplitter_aggregate_lines_to_chunks() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'MarkdownHeaderTextSplitter.aggregate_lines_to_chunks', 'is_async': False, 'signature': '(self, lines: List[LineType]) -> List[dict]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_markdownheadertextsplitter_aggregate_lines_to_chunks() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'MarkdownHeaderTextSplitter.aggregate_lines_to_chunks', 'is_async': False, 'signature': '(self, lines: List[LineType]) -> List[dict]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0006_markdownheadertextsplitter_split_text() -> None:
    assert_function_snapshot(SOURCE_FILE, 'MarkdownHeaderTextSplitter.split_text', {'qualname': 'MarkdownHeaderTextSplitter.split_text', 'is_async': False, 'signature': '(self, text: str) -> List[dict]', 'occurrence': 1})


def test_behavior_positive_1__0006_markdownheadertextsplitter_split_text() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'MarkdownHeaderTextSplitter.split_text', 'is_async': False, 'signature': '(self, text: str) -> List[dict]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0006_markdownheadertextsplitter_split_text() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'MarkdownHeaderTextSplitter.split_text', 'is_async': False, 'signature': '(self, text: str) -> List[dict]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0006_markdownheadertextsplitter_split_text() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'MarkdownHeaderTextSplitter.split_text', 'is_async': False, 'signature': '(self, text: str) -> List[dict]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0006_markdownheadertextsplitter_split_text() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'MarkdownHeaderTextSplitter.split_text', 'is_async': False, 'signature': '(self, text: str) -> List[dict]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0007_split_text_with_regex() -> None:
    assert_function_snapshot(SOURCE_FILE, '_split_text_with_regex', {'qualname': '_split_text_with_regex', 'is_async': False, 'signature': "(text: str, separator: str, keep_separator: Union[bool, Literal['start', 'end']]) -> List[str]", 'occurrence': 1})


def test_behavior_positive_1__0007_split_text_with_regex() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_split_text_with_regex', 'is_async': False, 'signature': "(text: str, separator: str, keep_separator: Union[bool, Literal['start', 'end']]) -> List[str]", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0007_split_text_with_regex() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_split_text_with_regex', 'is_async': False, 'signature': "(text: str, separator: str, keep_separator: Union[bool, Literal['start', 'end']]) -> List[str]", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0007_split_text_with_regex() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_split_text_with_regex', 'is_async': False, 'signature': "(text: str, separator: str, keep_separator: Union[bool, Literal['start', 'end']]) -> List[str]", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0007_split_text_with_regex() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_split_text_with_regex', 'is_async': False, 'signature': "(text: str, separator: str, keep_separator: Union[bool, Literal['start', 'end']]) -> List[str]", 'occurrence': 1}, variant=2)


def test_function_snapshot__0008_textsplitter___init() -> None:
    assert_function_snapshot(SOURCE_FILE, 'TextSplitter.__init__', {'qualname': 'TextSplitter.__init__', 'is_async': False, 'signature': "(self, chunk_size: int = 500, chunk_overlap: int = 50, length_function: Callable[[str], int] = len, keep_separator: Union[bool, Literal['start', 'end']] = False, add_start_index: bool = False, strip_whitespace: bool = True) -> None", 'occurrence': 1})


def test_behavior_positive_1__0008_textsplitter___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'TextSplitter.__init__', 'is_async': False, 'signature': "(self, chunk_size: int = 500, chunk_overlap: int = 50, length_function: Callable[[str], int] = len, keep_separator: Union[bool, Literal['start', 'end']] = False, add_start_index: bool = False, strip_whitespace: bool = True) -> None", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0008_textsplitter___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'TextSplitter.__init__', 'is_async': False, 'signature': "(self, chunk_size: int = 500, chunk_overlap: int = 50, length_function: Callable[[str], int] = len, keep_separator: Union[bool, Literal['start', 'end']] = False, add_start_index: bool = False, strip_whitespace: bool = True) -> None", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0008_textsplitter___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'TextSplitter.__init__', 'is_async': False, 'signature': "(self, chunk_size: int = 500, chunk_overlap: int = 50, length_function: Callable[[str], int] = len, keep_separator: Union[bool, Literal['start', 'end']] = False, add_start_index: bool = False, strip_whitespace: bool = True) -> None", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0008_textsplitter___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'TextSplitter.__init__', 'is_async': False, 'signature': "(self, chunk_size: int = 500, chunk_overlap: int = 50, length_function: Callable[[str], int] = len, keep_separator: Union[bool, Literal['start', 'end']] = False, add_start_index: bool = False, strip_whitespace: bool = True) -> None", 'occurrence': 1}, variant=2)


def test_function_snapshot__0009_textsplitter_split_text() -> None:
    assert_function_snapshot(SOURCE_FILE, 'TextSplitter.split_text', {'qualname': 'TextSplitter.split_text', 'is_async': False, 'signature': '(self, text: str) -> List[str]', 'occurrence': 1})


def test_behavior_positive_1__0009_textsplitter_split_text() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'TextSplitter.split_text', 'is_async': False, 'signature': '(self, text: str) -> List[str]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0009_textsplitter_split_text() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'TextSplitter.split_text', 'is_async': False, 'signature': '(self, text: str) -> List[str]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0009_textsplitter_split_text() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'TextSplitter.split_text', 'is_async': False, 'signature': '(self, text: str) -> List[str]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0009_textsplitter_split_text() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'TextSplitter.split_text', 'is_async': False, 'signature': '(self, text: str) -> List[str]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0010_textsplitter_create_documents() -> None:
    assert_function_snapshot(SOURCE_FILE, 'TextSplitter.create_documents', {'qualname': 'TextSplitter.create_documents', 'is_async': False, 'signature': '(self, texts: List[str], metadatas: Optional[List[dict]] = None) -> List[dict]', 'occurrence': 1})


def test_behavior_positive_1__0010_textsplitter_create_documents() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'TextSplitter.create_documents', 'is_async': False, 'signature': '(self, texts: List[str], metadatas: Optional[List[dict]] = None) -> List[dict]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0010_textsplitter_create_documents() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'TextSplitter.create_documents', 'is_async': False, 'signature': '(self, texts: List[str], metadatas: Optional[List[dict]] = None) -> List[dict]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0010_textsplitter_create_documents() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'TextSplitter.create_documents', 'is_async': False, 'signature': '(self, texts: List[str], metadatas: Optional[List[dict]] = None) -> List[dict]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0010_textsplitter_create_documents() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'TextSplitter.create_documents', 'is_async': False, 'signature': '(self, texts: List[str], metadatas: Optional[List[dict]] = None) -> List[dict]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0011_textsplitter_split_documents() -> None:
    assert_function_snapshot(SOURCE_FILE, 'TextSplitter.split_documents', {'qualname': 'TextSplitter.split_documents', 'is_async': False, 'signature': '(self, documents: List[dict]) -> List[dict]', 'occurrence': 1})


def test_behavior_positive_1__0011_textsplitter_split_documents() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'TextSplitter.split_documents', 'is_async': False, 'signature': '(self, documents: List[dict]) -> List[dict]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0011_textsplitter_split_documents() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'TextSplitter.split_documents', 'is_async': False, 'signature': '(self, documents: List[dict]) -> List[dict]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0011_textsplitter_split_documents() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'TextSplitter.split_documents', 'is_async': False, 'signature': '(self, documents: List[dict]) -> List[dict]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0011_textsplitter_split_documents() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'TextSplitter.split_documents', 'is_async': False, 'signature': '(self, documents: List[dict]) -> List[dict]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0012_textsplitter__join_docs() -> None:
    assert_function_snapshot(SOURCE_FILE, 'TextSplitter._join_docs', {'qualname': 'TextSplitter._join_docs', 'is_async': False, 'signature': '(self, docs: List[str], separator: str) -> Optional[str]', 'occurrence': 1})


def test_behavior_positive_1__0012_textsplitter__join_docs() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'TextSplitter._join_docs', 'is_async': False, 'signature': '(self, docs: List[str], separator: str) -> Optional[str]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0012_textsplitter__join_docs() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'TextSplitter._join_docs', 'is_async': False, 'signature': '(self, docs: List[str], separator: str) -> Optional[str]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0012_textsplitter__join_docs() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'TextSplitter._join_docs', 'is_async': False, 'signature': '(self, docs: List[str], separator: str) -> Optional[str]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0012_textsplitter__join_docs() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'TextSplitter._join_docs', 'is_async': False, 'signature': '(self, docs: List[str], separator: str) -> Optional[str]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0013_textsplitter__merge_splits() -> None:
    assert_function_snapshot(SOURCE_FILE, 'TextSplitter._merge_splits', {'qualname': 'TextSplitter._merge_splits', 'is_async': False, 'signature': '(self, splits: Iterable[str], separator: str) -> List[str]', 'occurrence': 1})


def test_behavior_positive_1__0013_textsplitter__merge_splits() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'TextSplitter._merge_splits', 'is_async': False, 'signature': '(self, splits: Iterable[str], separator: str) -> List[str]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0013_textsplitter__merge_splits() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'TextSplitter._merge_splits', 'is_async': False, 'signature': '(self, splits: Iterable[str], separator: str) -> List[str]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0013_textsplitter__merge_splits() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'TextSplitter._merge_splits', 'is_async': False, 'signature': '(self, splits: Iterable[str], separator: str) -> List[str]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0013_textsplitter__merge_splits() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'TextSplitter._merge_splits', 'is_async': False, 'signature': '(self, splits: Iterable[str], separator: str) -> List[str]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0014_recursivecharactertextsplitter___init() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RecursiveCharacterTextSplitter.__init__', {'qualname': 'RecursiveCharacterTextSplitter.__init__', 'is_async': False, 'signature': '(self, separators: Optional[List[str]] = None, keep_separator: bool = True, is_separator_regex: bool = False, **kwargs: Any) -> None', 'occurrence': 1})


def test_behavior_positive_1__0014_recursivecharactertextsplitter___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RecursiveCharacterTextSplitter.__init__', 'is_async': False, 'signature': '(self, separators: Optional[List[str]] = None, keep_separator: bool = True, is_separator_regex: bool = False, **kwargs: Any) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0014_recursivecharactertextsplitter___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RecursiveCharacterTextSplitter.__init__', 'is_async': False, 'signature': '(self, separators: Optional[List[str]] = None, keep_separator: bool = True, is_separator_regex: bool = False, **kwargs: Any) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0014_recursivecharactertextsplitter___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RecursiveCharacterTextSplitter.__init__', 'is_async': False, 'signature': '(self, separators: Optional[List[str]] = None, keep_separator: bool = True, is_separator_regex: bool = False, **kwargs: Any) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0014_recursivecharactertextsplitter___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RecursiveCharacterTextSplitter.__init__', 'is_async': False, 'signature': '(self, separators: Optional[List[str]] = None, keep_separator: bool = True, is_separator_regex: bool = False, **kwargs: Any) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0015_recursivecharactertextsplitter__split_text() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RecursiveCharacterTextSplitter._split_text', {'qualname': 'RecursiveCharacterTextSplitter._split_text', 'is_async': False, 'signature': '(self, text: str, separators: List[str]) -> List[str]', 'occurrence': 1})


def test_behavior_positive_1__0015_recursivecharactertextsplitter__split_text() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RecursiveCharacterTextSplitter._split_text', 'is_async': False, 'signature': '(self, text: str, separators: List[str]) -> List[str]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0015_recursivecharactertextsplitter__split_text() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RecursiveCharacterTextSplitter._split_text', 'is_async': False, 'signature': '(self, text: str, separators: List[str]) -> List[str]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0015_recursivecharactertextsplitter__split_text() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RecursiveCharacterTextSplitter._split_text', 'is_async': False, 'signature': '(self, text: str, separators: List[str]) -> List[str]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0015_recursivecharactertextsplitter__split_text() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RecursiveCharacterTextSplitter._split_text', 'is_async': False, 'signature': '(self, text: str, separators: List[str]) -> List[str]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0016_recursivecharactertextsplitter_split_text() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RecursiveCharacterTextSplitter.split_text', {'qualname': 'RecursiveCharacterTextSplitter.split_text', 'is_async': False, 'signature': '(self, text: str) -> List[str]', 'occurrence': 1})


def test_behavior_positive_1__0016_recursivecharactertextsplitter_split_text() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RecursiveCharacterTextSplitter.split_text', 'is_async': False, 'signature': '(self, text: str) -> List[str]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0016_recursivecharactertextsplitter_split_text() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RecursiveCharacterTextSplitter.split_text', 'is_async': False, 'signature': '(self, text: str) -> List[str]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0016_recursivecharactertextsplitter_split_text() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RecursiveCharacterTextSplitter.split_text', 'is_async': False, 'signature': '(self, text: str) -> List[str]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0016_recursivecharactertextsplitter_split_text() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RecursiveCharacterTextSplitter.split_text', 'is_async': False, 'signature': '(self, text: str) -> List[str]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0017_markdownchunker___call() -> None:
    assert_function_snapshot(SOURCE_FILE, 'MarkdownChunker.__call__', {'qualname': 'MarkdownChunker.__call__', 'is_async': False, 'signature': '(self, filename, binary = None, chunk_size = 500, chunk_overlap = 50, from_page = 0, to_page = 100000, callback = None, **kwargs)', 'occurrence': 1})


def test_behavior_positive_1__0017_markdownchunker___call() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'MarkdownChunker.__call__', 'is_async': False, 'signature': '(self, filename, binary = None, chunk_size = 500, chunk_overlap = 50, from_page = 0, to_page = 100000, callback = None, **kwargs)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0017_markdownchunker___call() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'MarkdownChunker.__call__', 'is_async': False, 'signature': '(self, filename, binary = None, chunk_size = 500, chunk_overlap = 50, from_page = 0, to_page = 100000, callback = None, **kwargs)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0017_markdownchunker___call() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'MarkdownChunker.__call__', 'is_async': False, 'signature': '(self, filename, binary = None, chunk_size = 500, chunk_overlap = 50, from_page = 0, to_page = 100000, callback = None, **kwargs)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0017_markdownchunker___call() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'MarkdownChunker.__call__', 'is_async': False, 'signature': '(self, filename, binary = None, chunk_size = 500, chunk_overlap = 50, from_page = 0, to_page = 100000, callback = None, **kwargs)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0018_markdownchunker__split_by_bold_text() -> None:
    assert_function_snapshot(SOURCE_FILE, 'MarkdownChunker._split_by_bold_text', {'qualname': 'MarkdownChunker._split_by_bold_text', 'is_async': False, 'signature': '(block) -> List[dict]', 'occurrence': 1})


def test_behavior_positive_1__0018_markdownchunker__split_by_bold_text() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'MarkdownChunker._split_by_bold_text', 'is_async': False, 'signature': '(block) -> List[dict]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0018_markdownchunker__split_by_bold_text() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'MarkdownChunker._split_by_bold_text', 'is_async': False, 'signature': '(block) -> List[dict]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0018_markdownchunker__split_by_bold_text() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'MarkdownChunker._split_by_bold_text', 'is_async': False, 'signature': '(block) -> List[dict]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0018_markdownchunker__split_by_bold_text() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'MarkdownChunker._split_by_bold_text', 'is_async': False, 'signature': '(block) -> List[dict]', 'occurrence': 1}, variant=2)
