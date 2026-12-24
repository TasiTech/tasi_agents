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

MODULE_PATH = "src.knowledge_base.knowledge_databases.file_db"
SOURCE_FILE = "src/knowledge_base/knowledge_databases/file_db.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['FileDB']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'FileDB.__init__', 'is_async': False, 'signature': '(self, **kwargs)', 'occurrence': 1}, {'qualname': 'FileDB._resolve_keyword_model', 'is_async': False, 'signature': '(self) -> Optional[str]', 'occurrence': 1}, {'qualname': 'FileDB._sanitize_name', 'is_async': False, 'signature': "(self, value: Any, default: str = 'unknown') -> str", 'occurrence': 1}, {'qualname': 'FileDB._kb_dir', 'is_async': False, 'signature': '(self, kb_id: str) -> Path', 'occurrence': 1}, {'qualname': 'FileDB._ensure_kb_dir', 'is_async': False, 'signature': '(self, kb_id: str) -> Path', 'occurrence': 1}, {'qualname': 'FileDB._doc_dir', 'is_async': False, 'signature': '(self, kb_id: str, doc_id: str, metadata: Dict[str, Any]) -> Path', 'occurrence': 1}, {'qualname': 'FileDB._coerce_chunk', 'is_async': False, 'signature': '(self, chunk: Any) -> Chunk', 'occurrence': 1}, {'qualname': 'FileDB._build_chunk_payload', 'is_async': False, 'signature': '(self, *, kb_id: str, doc_id: str, record_id: str, chunk_id: str, metadata: Dict[str, Any], content: str) -> Dict[str, Any]', 'occurrence': 1}, {'qualname': 'FileDB._front_matter_text', 'is_async': False, 'signature': '(self, metadata: Dict[str, Any]) -> str', 'occurrence': 1}, {'qualname': 'FileDB._split_front_matter', 'is_async': False, 'signature': '(self, text: str) -> Tuple[Dict[str, Any], str]', 'occurrence': 1}, {'qualname': 'FileDB._file_metadata_candidates', 'is_async': False, 'signature': '(self, metadata: Dict[str, Any]) -> Dict[str, Any]', 'occurrence': 1}, {'qualname': 'FileDB._build_doc_file_metadata', 'is_async': False, 'signature': '(self, *, kb_id: str, doc_id: str, filename: str, chunk_metadatas: Sequence[Dict[str, Any]]) -> Dict[str, Any]', 'occurrence': 1}, {'qualname': 'FileDB._build_chunk_line', 'is_async': False, 'signature': '(self, payload: Dict[str, Any], file_metadata: Dict[str, Any]) -> str', 'occurrence': 1}, {'qualname': 'FileDB._write_doc_file', 'is_async': False, 'signature': '(self, file_path: Path, *, file_metadata: Dict[str, Any], chunk_payloads: Sequence[Dict[str, Any]]) -> None', 'occurrence': 1}, {'qualname': 'FileDB._read_legacy_chunk_file', 'is_async': False, 'signature': '(self, file_path: Path, text: str) -> Optional[List[Dict[str, Any]]]', 'occurrence': 1}, {'qualname': 'FileDB._read_doc_file_header', 'is_async': False, 'signature': '(self, file_path: Path) -> Optional[Dict[str, Any]]', 'occurrence': 1}, {'qualname': 'FileDB._read_doc_file', 'is_async': False, 'signature': '(self, file_path: Path) -> List[Dict[str, Any]]', 'occurrence': 1}, {'qualname': 'FileDB._iter_chunk_files', 'is_async': False, 'signature': '(self, kb_id: str) -> Iterable[Path]', 'occurrence': 1}, {'qualname': 'FileDB._cleanup_empty_dirs', 'is_async': False, 'signature': '(self, root: Path) -> None', 'occurrence': 1}, {'qualname': 'FileDB._jieba_keywords', 'is_async': False, 'signature': '(self, query: str) -> List[str]', 'occurrence': 1}, {'qualname': 'FileDB._dedupe_terms', 'is_async': False, 'signature': '(self, terms: Sequence[str], max_terms: int = 12) -> List[str]', 'occurrence': 1}, {'qualname': 'FileDB._extract_keywords_from_llm_response', 'is_async': False, 'signature': '(self, content: str) -> List[str]', 'occurrence': 1}, {'qualname': 'FileDB._generate_search_keywords', 'is_async': False, 'signature': '(self, query: str, metadata: Optional[Dict[str, Any]] = None) -> List[str]', 'occurrence': 1}, {'qualname': 'FileDB._detect_search_backend', 'is_async': False, 'signature': '(self) -> Tuple[Optional[str], Optional[str]]', 'occurrence': 1}, {'qualname': 'FileDB._external_search', 'is_async': False, 'signature': '(self, kb_id: str, keywords: Sequence[str]) -> Optional[List[str]]', 'occurrence': 1}, {'qualname': 'FileDB._python_regex_search', 'is_async': False, 'signature': '(self, kb_id: str, keywords: Sequence[str]) -> List[str]', 'occurrence': 1}, {'qualname': 'FileDB._score_payload', 'is_async': False, 'signature': '(self, *, query: str, keywords: Sequence[str], payload: Dict[str, Any], retrieval_type: str) -> float', 'occurrence': 1}, {'qualname': 'FileDB._build_chunk', 'is_async': False, 'signature': '(self, payload: Dict[str, Any], score: float, retrieval_type: str) -> Chunk', 'occurrence': 1}, {'qualname': 'FileDB.add_texts', 'is_async': False, 'signature': '(self, kb_id, doc_id, chunks: List[Dict], callback = None) -> List[str]', 'occurrence': 1}, {'qualname': 'FileDB.search', 'is_async': False, 'signature': '(self, query: str, k: int = 4, **kwargs: Any) -> List[Chunk]', 'occurrence': 1}, {'qualname': 'FileDB.knn_picture_search', 'is_async': False, 'signature': '(self, query, k: int = 4, **kwargs: Any) -> List[Chunk]', 'occurrence': 1}, {'qualname': 'FileDB.delete_doc', 'is_async': False, 'signature': '(self, kb_id, doc_id) -> None', 'occurrence': 1}, {'qualname': 'FileDB.delete_kb', 'is_async': False, 'signature': '(self, kb_id: str) -> None', 'occurrence': 1}, {'qualname': 'FileDB.index_snapshot', 'is_async': False, 'signature': '(self, kb_id, doc_ids = None, fields = None)', 'occurrence': 1}, {'qualname': 'FileDB.get_all_doc_ids', 'is_async': False, 'signature': '(self, kb_id: str) -> List[str]', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_filedb___init() -> None:
    assert_function_snapshot(SOURCE_FILE, 'FileDB.__init__', {'qualname': 'FileDB.__init__', 'is_async': False, 'signature': '(self, **kwargs)', 'occurrence': 1})


def test_behavior_positive_1__0001_filedb___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB.__init__', 'is_async': False, 'signature': '(self, **kwargs)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_filedb___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB.__init__', 'is_async': False, 'signature': '(self, **kwargs)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_filedb___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB.__init__', 'is_async': False, 'signature': '(self, **kwargs)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_filedb___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB.__init__', 'is_async': False, 'signature': '(self, **kwargs)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_filedb__resolve_keyword_model() -> None:
    assert_function_snapshot(SOURCE_FILE, 'FileDB._resolve_keyword_model', {'qualname': 'FileDB._resolve_keyword_model', 'is_async': False, 'signature': '(self) -> Optional[str]', 'occurrence': 1})


def test_behavior_positive_1__0002_filedb__resolve_keyword_model() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._resolve_keyword_model', 'is_async': False, 'signature': '(self) -> Optional[str]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_filedb__resolve_keyword_model() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._resolve_keyword_model', 'is_async': False, 'signature': '(self) -> Optional[str]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_filedb__resolve_keyword_model() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._resolve_keyword_model', 'is_async': False, 'signature': '(self) -> Optional[str]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_filedb__resolve_keyword_model() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._resolve_keyword_model', 'is_async': False, 'signature': '(self) -> Optional[str]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_filedb__sanitize_name() -> None:
    assert_function_snapshot(SOURCE_FILE, 'FileDB._sanitize_name', {'qualname': 'FileDB._sanitize_name', 'is_async': False, 'signature': "(self, value: Any, default: str = 'unknown') -> str", 'occurrence': 1})


def test_behavior_positive_1__0003_filedb__sanitize_name() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._sanitize_name', 'is_async': False, 'signature': "(self, value: Any, default: str = 'unknown') -> str", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_filedb__sanitize_name() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._sanitize_name', 'is_async': False, 'signature': "(self, value: Any, default: str = 'unknown') -> str", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_filedb__sanitize_name() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._sanitize_name', 'is_async': False, 'signature': "(self, value: Any, default: str = 'unknown') -> str", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_filedb__sanitize_name() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._sanitize_name', 'is_async': False, 'signature': "(self, value: Any, default: str = 'unknown') -> str", 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_filedb__kb_dir() -> None:
    assert_function_snapshot(SOURCE_FILE, 'FileDB._kb_dir', {'qualname': 'FileDB._kb_dir', 'is_async': False, 'signature': '(self, kb_id: str) -> Path', 'occurrence': 1})


def test_behavior_positive_1__0004_filedb__kb_dir() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._kb_dir', 'is_async': False, 'signature': '(self, kb_id: str) -> Path', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_filedb__kb_dir() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._kb_dir', 'is_async': False, 'signature': '(self, kb_id: str) -> Path', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_filedb__kb_dir() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._kb_dir', 'is_async': False, 'signature': '(self, kb_id: str) -> Path', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_filedb__kb_dir() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._kb_dir', 'is_async': False, 'signature': '(self, kb_id: str) -> Path', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_filedb__ensure_kb_dir() -> None:
    assert_function_snapshot(SOURCE_FILE, 'FileDB._ensure_kb_dir', {'qualname': 'FileDB._ensure_kb_dir', 'is_async': False, 'signature': '(self, kb_id: str) -> Path', 'occurrence': 1})


def test_behavior_positive_1__0005_filedb__ensure_kb_dir() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._ensure_kb_dir', 'is_async': False, 'signature': '(self, kb_id: str) -> Path', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_filedb__ensure_kb_dir() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._ensure_kb_dir', 'is_async': False, 'signature': '(self, kb_id: str) -> Path', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_filedb__ensure_kb_dir() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._ensure_kb_dir', 'is_async': False, 'signature': '(self, kb_id: str) -> Path', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_filedb__ensure_kb_dir() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._ensure_kb_dir', 'is_async': False, 'signature': '(self, kb_id: str) -> Path', 'occurrence': 1}, variant=2)


def test_function_snapshot__0006_filedb__doc_dir() -> None:
    assert_function_snapshot(SOURCE_FILE, 'FileDB._doc_dir', {'qualname': 'FileDB._doc_dir', 'is_async': False, 'signature': '(self, kb_id: str, doc_id: str, metadata: Dict[str, Any]) -> Path', 'occurrence': 1})


def test_behavior_positive_1__0006_filedb__doc_dir() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._doc_dir', 'is_async': False, 'signature': '(self, kb_id: str, doc_id: str, metadata: Dict[str, Any]) -> Path', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0006_filedb__doc_dir() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._doc_dir', 'is_async': False, 'signature': '(self, kb_id: str, doc_id: str, metadata: Dict[str, Any]) -> Path', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0006_filedb__doc_dir() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._doc_dir', 'is_async': False, 'signature': '(self, kb_id: str, doc_id: str, metadata: Dict[str, Any]) -> Path', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0006_filedb__doc_dir() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._doc_dir', 'is_async': False, 'signature': '(self, kb_id: str, doc_id: str, metadata: Dict[str, Any]) -> Path', 'occurrence': 1}, variant=2)


def test_function_snapshot__0007_filedb__coerce_chunk() -> None:
    assert_function_snapshot(SOURCE_FILE, 'FileDB._coerce_chunk', {'qualname': 'FileDB._coerce_chunk', 'is_async': False, 'signature': '(self, chunk: Any) -> Chunk', 'occurrence': 1})


def test_behavior_positive_1__0007_filedb__coerce_chunk() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._coerce_chunk', 'is_async': False, 'signature': '(self, chunk: Any) -> Chunk', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0007_filedb__coerce_chunk() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._coerce_chunk', 'is_async': False, 'signature': '(self, chunk: Any) -> Chunk', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0007_filedb__coerce_chunk() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._coerce_chunk', 'is_async': False, 'signature': '(self, chunk: Any) -> Chunk', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0007_filedb__coerce_chunk() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._coerce_chunk', 'is_async': False, 'signature': '(self, chunk: Any) -> Chunk', 'occurrence': 1}, variant=2)


def test_function_snapshot__0008_filedb__build_chunk_payload() -> None:
    assert_function_snapshot(SOURCE_FILE, 'FileDB._build_chunk_payload', {'qualname': 'FileDB._build_chunk_payload', 'is_async': False, 'signature': '(self, *, kb_id: str, doc_id: str, record_id: str, chunk_id: str, metadata: Dict[str, Any], content: str) -> Dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0008_filedb__build_chunk_payload() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._build_chunk_payload', 'is_async': False, 'signature': '(self, *, kb_id: str, doc_id: str, record_id: str, chunk_id: str, metadata: Dict[str, Any], content: str) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0008_filedb__build_chunk_payload() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._build_chunk_payload', 'is_async': False, 'signature': '(self, *, kb_id: str, doc_id: str, record_id: str, chunk_id: str, metadata: Dict[str, Any], content: str) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0008_filedb__build_chunk_payload() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._build_chunk_payload', 'is_async': False, 'signature': '(self, *, kb_id: str, doc_id: str, record_id: str, chunk_id: str, metadata: Dict[str, Any], content: str) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0008_filedb__build_chunk_payload() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._build_chunk_payload', 'is_async': False, 'signature': '(self, *, kb_id: str, doc_id: str, record_id: str, chunk_id: str, metadata: Dict[str, Any], content: str) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0009_filedb__front_matter_text() -> None:
    assert_function_snapshot(SOURCE_FILE, 'FileDB._front_matter_text', {'qualname': 'FileDB._front_matter_text', 'is_async': False, 'signature': '(self, metadata: Dict[str, Any]) -> str', 'occurrence': 1})


def test_behavior_positive_1__0009_filedb__front_matter_text() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._front_matter_text', 'is_async': False, 'signature': '(self, metadata: Dict[str, Any]) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0009_filedb__front_matter_text() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._front_matter_text', 'is_async': False, 'signature': '(self, metadata: Dict[str, Any]) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0009_filedb__front_matter_text() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._front_matter_text', 'is_async': False, 'signature': '(self, metadata: Dict[str, Any]) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0009_filedb__front_matter_text() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._front_matter_text', 'is_async': False, 'signature': '(self, metadata: Dict[str, Any]) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0010_filedb__split_front_matter() -> None:
    assert_function_snapshot(SOURCE_FILE, 'FileDB._split_front_matter', {'qualname': 'FileDB._split_front_matter', 'is_async': False, 'signature': '(self, text: str) -> Tuple[Dict[str, Any], str]', 'occurrence': 1})


def test_behavior_positive_1__0010_filedb__split_front_matter() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._split_front_matter', 'is_async': False, 'signature': '(self, text: str) -> Tuple[Dict[str, Any], str]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0010_filedb__split_front_matter() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._split_front_matter', 'is_async': False, 'signature': '(self, text: str) -> Tuple[Dict[str, Any], str]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0010_filedb__split_front_matter() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._split_front_matter', 'is_async': False, 'signature': '(self, text: str) -> Tuple[Dict[str, Any], str]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0010_filedb__split_front_matter() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._split_front_matter', 'is_async': False, 'signature': '(self, text: str) -> Tuple[Dict[str, Any], str]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0011_filedb__file_metadata_candidates() -> None:
    assert_function_snapshot(SOURCE_FILE, 'FileDB._file_metadata_candidates', {'qualname': 'FileDB._file_metadata_candidates', 'is_async': False, 'signature': '(self, metadata: Dict[str, Any]) -> Dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0011_filedb__file_metadata_candidates() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._file_metadata_candidates', 'is_async': False, 'signature': '(self, metadata: Dict[str, Any]) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0011_filedb__file_metadata_candidates() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._file_metadata_candidates', 'is_async': False, 'signature': '(self, metadata: Dict[str, Any]) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0011_filedb__file_metadata_candidates() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._file_metadata_candidates', 'is_async': False, 'signature': '(self, metadata: Dict[str, Any]) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0011_filedb__file_metadata_candidates() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._file_metadata_candidates', 'is_async': False, 'signature': '(self, metadata: Dict[str, Any]) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0012_filedb__build_doc_file_metadata() -> None:
    assert_function_snapshot(SOURCE_FILE, 'FileDB._build_doc_file_metadata', {'qualname': 'FileDB._build_doc_file_metadata', 'is_async': False, 'signature': '(self, *, kb_id: str, doc_id: str, filename: str, chunk_metadatas: Sequence[Dict[str, Any]]) -> Dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0012_filedb__build_doc_file_metadata() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._build_doc_file_metadata', 'is_async': False, 'signature': '(self, *, kb_id: str, doc_id: str, filename: str, chunk_metadatas: Sequence[Dict[str, Any]]) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0012_filedb__build_doc_file_metadata() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._build_doc_file_metadata', 'is_async': False, 'signature': '(self, *, kb_id: str, doc_id: str, filename: str, chunk_metadatas: Sequence[Dict[str, Any]]) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0012_filedb__build_doc_file_metadata() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._build_doc_file_metadata', 'is_async': False, 'signature': '(self, *, kb_id: str, doc_id: str, filename: str, chunk_metadatas: Sequence[Dict[str, Any]]) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0012_filedb__build_doc_file_metadata() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._build_doc_file_metadata', 'is_async': False, 'signature': '(self, *, kb_id: str, doc_id: str, filename: str, chunk_metadatas: Sequence[Dict[str, Any]]) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0013_filedb__build_chunk_line() -> None:
    assert_function_snapshot(SOURCE_FILE, 'FileDB._build_chunk_line', {'qualname': 'FileDB._build_chunk_line', 'is_async': False, 'signature': '(self, payload: Dict[str, Any], file_metadata: Dict[str, Any]) -> str', 'occurrence': 1})


def test_behavior_positive_1__0013_filedb__build_chunk_line() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._build_chunk_line', 'is_async': False, 'signature': '(self, payload: Dict[str, Any], file_metadata: Dict[str, Any]) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0013_filedb__build_chunk_line() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._build_chunk_line', 'is_async': False, 'signature': '(self, payload: Dict[str, Any], file_metadata: Dict[str, Any]) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0013_filedb__build_chunk_line() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._build_chunk_line', 'is_async': False, 'signature': '(self, payload: Dict[str, Any], file_metadata: Dict[str, Any]) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0013_filedb__build_chunk_line() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._build_chunk_line', 'is_async': False, 'signature': '(self, payload: Dict[str, Any], file_metadata: Dict[str, Any]) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0014_filedb__write_doc_file() -> None:
    assert_function_snapshot(SOURCE_FILE, 'FileDB._write_doc_file', {'qualname': 'FileDB._write_doc_file', 'is_async': False, 'signature': '(self, file_path: Path, *, file_metadata: Dict[str, Any], chunk_payloads: Sequence[Dict[str, Any]]) -> None', 'occurrence': 1})


def test_behavior_positive_1__0014_filedb__write_doc_file() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._write_doc_file', 'is_async': False, 'signature': '(self, file_path: Path, *, file_metadata: Dict[str, Any], chunk_payloads: Sequence[Dict[str, Any]]) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0014_filedb__write_doc_file() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._write_doc_file', 'is_async': False, 'signature': '(self, file_path: Path, *, file_metadata: Dict[str, Any], chunk_payloads: Sequence[Dict[str, Any]]) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0014_filedb__write_doc_file() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._write_doc_file', 'is_async': False, 'signature': '(self, file_path: Path, *, file_metadata: Dict[str, Any], chunk_payloads: Sequence[Dict[str, Any]]) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0014_filedb__write_doc_file() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._write_doc_file', 'is_async': False, 'signature': '(self, file_path: Path, *, file_metadata: Dict[str, Any], chunk_payloads: Sequence[Dict[str, Any]]) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0015_filedb__read_legacy_chunk_file() -> None:
    assert_function_snapshot(SOURCE_FILE, 'FileDB._read_legacy_chunk_file', {'qualname': 'FileDB._read_legacy_chunk_file', 'is_async': False, 'signature': '(self, file_path: Path, text: str) -> Optional[List[Dict[str, Any]]]', 'occurrence': 1})


def test_behavior_positive_1__0015_filedb__read_legacy_chunk_file() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._read_legacy_chunk_file', 'is_async': False, 'signature': '(self, file_path: Path, text: str) -> Optional[List[Dict[str, Any]]]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0015_filedb__read_legacy_chunk_file() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._read_legacy_chunk_file', 'is_async': False, 'signature': '(self, file_path: Path, text: str) -> Optional[List[Dict[str, Any]]]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0015_filedb__read_legacy_chunk_file() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._read_legacy_chunk_file', 'is_async': False, 'signature': '(self, file_path: Path, text: str) -> Optional[List[Dict[str, Any]]]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0015_filedb__read_legacy_chunk_file() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._read_legacy_chunk_file', 'is_async': False, 'signature': '(self, file_path: Path, text: str) -> Optional[List[Dict[str, Any]]]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0016_filedb__read_doc_file_header() -> None:
    assert_function_snapshot(SOURCE_FILE, 'FileDB._read_doc_file_header', {'qualname': 'FileDB._read_doc_file_header', 'is_async': False, 'signature': '(self, file_path: Path) -> Optional[Dict[str, Any]]', 'occurrence': 1})


def test_behavior_positive_1__0016_filedb__read_doc_file_header() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._read_doc_file_header', 'is_async': False, 'signature': '(self, file_path: Path) -> Optional[Dict[str, Any]]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0016_filedb__read_doc_file_header() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._read_doc_file_header', 'is_async': False, 'signature': '(self, file_path: Path) -> Optional[Dict[str, Any]]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0016_filedb__read_doc_file_header() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._read_doc_file_header', 'is_async': False, 'signature': '(self, file_path: Path) -> Optional[Dict[str, Any]]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0016_filedb__read_doc_file_header() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._read_doc_file_header', 'is_async': False, 'signature': '(self, file_path: Path) -> Optional[Dict[str, Any]]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0017_filedb__read_doc_file() -> None:
    assert_function_snapshot(SOURCE_FILE, 'FileDB._read_doc_file', {'qualname': 'FileDB._read_doc_file', 'is_async': False, 'signature': '(self, file_path: Path) -> List[Dict[str, Any]]', 'occurrence': 1})


def test_behavior_positive_1__0017_filedb__read_doc_file() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._read_doc_file', 'is_async': False, 'signature': '(self, file_path: Path) -> List[Dict[str, Any]]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0017_filedb__read_doc_file() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._read_doc_file', 'is_async': False, 'signature': '(self, file_path: Path) -> List[Dict[str, Any]]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0017_filedb__read_doc_file() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._read_doc_file', 'is_async': False, 'signature': '(self, file_path: Path) -> List[Dict[str, Any]]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0017_filedb__read_doc_file() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._read_doc_file', 'is_async': False, 'signature': '(self, file_path: Path) -> List[Dict[str, Any]]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0018_filedb__iter_chunk_files() -> None:
    assert_function_snapshot(SOURCE_FILE, 'FileDB._iter_chunk_files', {'qualname': 'FileDB._iter_chunk_files', 'is_async': False, 'signature': '(self, kb_id: str) -> Iterable[Path]', 'occurrence': 1})


def test_behavior_positive_1__0018_filedb__iter_chunk_files() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._iter_chunk_files', 'is_async': False, 'signature': '(self, kb_id: str) -> Iterable[Path]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0018_filedb__iter_chunk_files() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._iter_chunk_files', 'is_async': False, 'signature': '(self, kb_id: str) -> Iterable[Path]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0018_filedb__iter_chunk_files() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._iter_chunk_files', 'is_async': False, 'signature': '(self, kb_id: str) -> Iterable[Path]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0018_filedb__iter_chunk_files() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._iter_chunk_files', 'is_async': False, 'signature': '(self, kb_id: str) -> Iterable[Path]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0019_filedb__cleanup_empty_dirs() -> None:
    assert_function_snapshot(SOURCE_FILE, 'FileDB._cleanup_empty_dirs', {'qualname': 'FileDB._cleanup_empty_dirs', 'is_async': False, 'signature': '(self, root: Path) -> None', 'occurrence': 1})


def test_behavior_positive_1__0019_filedb__cleanup_empty_dirs() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._cleanup_empty_dirs', 'is_async': False, 'signature': '(self, root: Path) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0019_filedb__cleanup_empty_dirs() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._cleanup_empty_dirs', 'is_async': False, 'signature': '(self, root: Path) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0019_filedb__cleanup_empty_dirs() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._cleanup_empty_dirs', 'is_async': False, 'signature': '(self, root: Path) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0019_filedb__cleanup_empty_dirs() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._cleanup_empty_dirs', 'is_async': False, 'signature': '(self, root: Path) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0020_filedb__jieba_keywords() -> None:
    assert_function_snapshot(SOURCE_FILE, 'FileDB._jieba_keywords', {'qualname': 'FileDB._jieba_keywords', 'is_async': False, 'signature': '(self, query: str) -> List[str]', 'occurrence': 1})


def test_behavior_positive_1__0020_filedb__jieba_keywords() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._jieba_keywords', 'is_async': False, 'signature': '(self, query: str) -> List[str]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0020_filedb__jieba_keywords() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._jieba_keywords', 'is_async': False, 'signature': '(self, query: str) -> List[str]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0020_filedb__jieba_keywords() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._jieba_keywords', 'is_async': False, 'signature': '(self, query: str) -> List[str]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0020_filedb__jieba_keywords() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._jieba_keywords', 'is_async': False, 'signature': '(self, query: str) -> List[str]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0021_filedb__dedupe_terms() -> None:
    assert_function_snapshot(SOURCE_FILE, 'FileDB._dedupe_terms', {'qualname': 'FileDB._dedupe_terms', 'is_async': False, 'signature': '(self, terms: Sequence[str], max_terms: int = 12) -> List[str]', 'occurrence': 1})


def test_behavior_positive_1__0021_filedb__dedupe_terms() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._dedupe_terms', 'is_async': False, 'signature': '(self, terms: Sequence[str], max_terms: int = 12) -> List[str]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0021_filedb__dedupe_terms() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._dedupe_terms', 'is_async': False, 'signature': '(self, terms: Sequence[str], max_terms: int = 12) -> List[str]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0021_filedb__dedupe_terms() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._dedupe_terms', 'is_async': False, 'signature': '(self, terms: Sequence[str], max_terms: int = 12) -> List[str]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0021_filedb__dedupe_terms() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._dedupe_terms', 'is_async': False, 'signature': '(self, terms: Sequence[str], max_terms: int = 12) -> List[str]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0022_filedb__extract_keywords_from_llm_response() -> None:
    assert_function_snapshot(SOURCE_FILE, 'FileDB._extract_keywords_from_llm_response', {'qualname': 'FileDB._extract_keywords_from_llm_response', 'is_async': False, 'signature': '(self, content: str) -> List[str]', 'occurrence': 1})


def test_behavior_positive_1__0022_filedb__extract_keywords_from_llm_response() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._extract_keywords_from_llm_response', 'is_async': False, 'signature': '(self, content: str) -> List[str]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0022_filedb__extract_keywords_from_llm_response() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._extract_keywords_from_llm_response', 'is_async': False, 'signature': '(self, content: str) -> List[str]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0022_filedb__extract_keywords_from_llm_response() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._extract_keywords_from_llm_response', 'is_async': False, 'signature': '(self, content: str) -> List[str]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0022_filedb__extract_keywords_from_llm_response() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._extract_keywords_from_llm_response', 'is_async': False, 'signature': '(self, content: str) -> List[str]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0023_filedb__generate_search_keywords() -> None:
    assert_function_snapshot(SOURCE_FILE, 'FileDB._generate_search_keywords', {'qualname': 'FileDB._generate_search_keywords', 'is_async': False, 'signature': '(self, query: str, metadata: Optional[Dict[str, Any]] = None) -> List[str]', 'occurrence': 1})


def test_behavior_positive_1__0023_filedb__generate_search_keywords() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._generate_search_keywords', 'is_async': False, 'signature': '(self, query: str, metadata: Optional[Dict[str, Any]] = None) -> List[str]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0023_filedb__generate_search_keywords() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._generate_search_keywords', 'is_async': False, 'signature': '(self, query: str, metadata: Optional[Dict[str, Any]] = None) -> List[str]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0023_filedb__generate_search_keywords() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._generate_search_keywords', 'is_async': False, 'signature': '(self, query: str, metadata: Optional[Dict[str, Any]] = None) -> List[str]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0023_filedb__generate_search_keywords() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._generate_search_keywords', 'is_async': False, 'signature': '(self, query: str, metadata: Optional[Dict[str, Any]] = None) -> List[str]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0024_filedb__detect_search_backend() -> None:
    assert_function_snapshot(SOURCE_FILE, 'FileDB._detect_search_backend', {'qualname': 'FileDB._detect_search_backend', 'is_async': False, 'signature': '(self) -> Tuple[Optional[str], Optional[str]]', 'occurrence': 1})


def test_behavior_positive_1__0024_filedb__detect_search_backend() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._detect_search_backend', 'is_async': False, 'signature': '(self) -> Tuple[Optional[str], Optional[str]]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0024_filedb__detect_search_backend() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._detect_search_backend', 'is_async': False, 'signature': '(self) -> Tuple[Optional[str], Optional[str]]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0024_filedb__detect_search_backend() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._detect_search_backend', 'is_async': False, 'signature': '(self) -> Tuple[Optional[str], Optional[str]]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0024_filedb__detect_search_backend() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._detect_search_backend', 'is_async': False, 'signature': '(self) -> Tuple[Optional[str], Optional[str]]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0025_filedb__external_search() -> None:
    assert_function_snapshot(SOURCE_FILE, 'FileDB._external_search', {'qualname': 'FileDB._external_search', 'is_async': False, 'signature': '(self, kb_id: str, keywords: Sequence[str]) -> Optional[List[str]]', 'occurrence': 1})


def test_behavior_positive_1__0025_filedb__external_search() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._external_search', 'is_async': False, 'signature': '(self, kb_id: str, keywords: Sequence[str]) -> Optional[List[str]]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0025_filedb__external_search() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._external_search', 'is_async': False, 'signature': '(self, kb_id: str, keywords: Sequence[str]) -> Optional[List[str]]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0025_filedb__external_search() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._external_search', 'is_async': False, 'signature': '(self, kb_id: str, keywords: Sequence[str]) -> Optional[List[str]]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0025_filedb__external_search() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._external_search', 'is_async': False, 'signature': '(self, kb_id: str, keywords: Sequence[str]) -> Optional[List[str]]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0026_filedb__python_regex_search() -> None:
    assert_function_snapshot(SOURCE_FILE, 'FileDB._python_regex_search', {'qualname': 'FileDB._python_regex_search', 'is_async': False, 'signature': '(self, kb_id: str, keywords: Sequence[str]) -> List[str]', 'occurrence': 1})


def test_behavior_positive_1__0026_filedb__python_regex_search() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._python_regex_search', 'is_async': False, 'signature': '(self, kb_id: str, keywords: Sequence[str]) -> List[str]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0026_filedb__python_regex_search() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._python_regex_search', 'is_async': False, 'signature': '(self, kb_id: str, keywords: Sequence[str]) -> List[str]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0026_filedb__python_regex_search() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._python_regex_search', 'is_async': False, 'signature': '(self, kb_id: str, keywords: Sequence[str]) -> List[str]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0026_filedb__python_regex_search() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._python_regex_search', 'is_async': False, 'signature': '(self, kb_id: str, keywords: Sequence[str]) -> List[str]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0027_filedb__score_payload() -> None:
    assert_function_snapshot(SOURCE_FILE, 'FileDB._score_payload', {'qualname': 'FileDB._score_payload', 'is_async': False, 'signature': '(self, *, query: str, keywords: Sequence[str], payload: Dict[str, Any], retrieval_type: str) -> float', 'occurrence': 1})


def test_behavior_positive_1__0027_filedb__score_payload() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._score_payload', 'is_async': False, 'signature': '(self, *, query: str, keywords: Sequence[str], payload: Dict[str, Any], retrieval_type: str) -> float', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0027_filedb__score_payload() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._score_payload', 'is_async': False, 'signature': '(self, *, query: str, keywords: Sequence[str], payload: Dict[str, Any], retrieval_type: str) -> float', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0027_filedb__score_payload() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._score_payload', 'is_async': False, 'signature': '(self, *, query: str, keywords: Sequence[str], payload: Dict[str, Any], retrieval_type: str) -> float', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0027_filedb__score_payload() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._score_payload', 'is_async': False, 'signature': '(self, *, query: str, keywords: Sequence[str], payload: Dict[str, Any], retrieval_type: str) -> float', 'occurrence': 1}, variant=2)


def test_function_snapshot__0028_filedb__build_chunk() -> None:
    assert_function_snapshot(SOURCE_FILE, 'FileDB._build_chunk', {'qualname': 'FileDB._build_chunk', 'is_async': False, 'signature': '(self, payload: Dict[str, Any], score: float, retrieval_type: str) -> Chunk', 'occurrence': 1})


def test_behavior_positive_1__0028_filedb__build_chunk() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._build_chunk', 'is_async': False, 'signature': '(self, payload: Dict[str, Any], score: float, retrieval_type: str) -> Chunk', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0028_filedb__build_chunk() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._build_chunk', 'is_async': False, 'signature': '(self, payload: Dict[str, Any], score: float, retrieval_type: str) -> Chunk', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0028_filedb__build_chunk() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._build_chunk', 'is_async': False, 'signature': '(self, payload: Dict[str, Any], score: float, retrieval_type: str) -> Chunk', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0028_filedb__build_chunk() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB._build_chunk', 'is_async': False, 'signature': '(self, payload: Dict[str, Any], score: float, retrieval_type: str) -> Chunk', 'occurrence': 1}, variant=2)


def test_function_snapshot__0029_filedb_add_texts() -> None:
    assert_function_snapshot(SOURCE_FILE, 'FileDB.add_texts', {'qualname': 'FileDB.add_texts', 'is_async': False, 'signature': '(self, kb_id, doc_id, chunks: List[Dict], callback = None) -> List[str]', 'occurrence': 1})


def test_behavior_positive_1__0029_filedb_add_texts() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB.add_texts', 'is_async': False, 'signature': '(self, kb_id, doc_id, chunks: List[Dict], callback = None) -> List[str]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0029_filedb_add_texts() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB.add_texts', 'is_async': False, 'signature': '(self, kb_id, doc_id, chunks: List[Dict], callback = None) -> List[str]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0029_filedb_add_texts() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB.add_texts', 'is_async': False, 'signature': '(self, kb_id, doc_id, chunks: List[Dict], callback = None) -> List[str]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0029_filedb_add_texts() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB.add_texts', 'is_async': False, 'signature': '(self, kb_id, doc_id, chunks: List[Dict], callback = None) -> List[str]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0030_filedb_search() -> None:
    assert_function_snapshot(SOURCE_FILE, 'FileDB.search', {'qualname': 'FileDB.search', 'is_async': False, 'signature': '(self, query: str, k: int = 4, **kwargs: Any) -> List[Chunk]', 'occurrence': 1})


def test_behavior_positive_1__0030_filedb_search() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB.search', 'is_async': False, 'signature': '(self, query: str, k: int = 4, **kwargs: Any) -> List[Chunk]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0030_filedb_search() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB.search', 'is_async': False, 'signature': '(self, query: str, k: int = 4, **kwargs: Any) -> List[Chunk]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0030_filedb_search() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB.search', 'is_async': False, 'signature': '(self, query: str, k: int = 4, **kwargs: Any) -> List[Chunk]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0030_filedb_search() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB.search', 'is_async': False, 'signature': '(self, query: str, k: int = 4, **kwargs: Any) -> List[Chunk]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0031_filedb_knn_picture_search() -> None:
    assert_function_snapshot(SOURCE_FILE, 'FileDB.knn_picture_search', {'qualname': 'FileDB.knn_picture_search', 'is_async': False, 'signature': '(self, query, k: int = 4, **kwargs: Any) -> List[Chunk]', 'occurrence': 1})


def test_behavior_positive_1__0031_filedb_knn_picture_search() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB.knn_picture_search', 'is_async': False, 'signature': '(self, query, k: int = 4, **kwargs: Any) -> List[Chunk]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0031_filedb_knn_picture_search() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB.knn_picture_search', 'is_async': False, 'signature': '(self, query, k: int = 4, **kwargs: Any) -> List[Chunk]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0031_filedb_knn_picture_search() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB.knn_picture_search', 'is_async': False, 'signature': '(self, query, k: int = 4, **kwargs: Any) -> List[Chunk]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0031_filedb_knn_picture_search() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB.knn_picture_search', 'is_async': False, 'signature': '(self, query, k: int = 4, **kwargs: Any) -> List[Chunk]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0032_filedb_delete_doc() -> None:
    assert_function_snapshot(SOURCE_FILE, 'FileDB.delete_doc', {'qualname': 'FileDB.delete_doc', 'is_async': False, 'signature': '(self, kb_id, doc_id) -> None', 'occurrence': 1})


def test_behavior_positive_1__0032_filedb_delete_doc() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB.delete_doc', 'is_async': False, 'signature': '(self, kb_id, doc_id) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0032_filedb_delete_doc() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB.delete_doc', 'is_async': False, 'signature': '(self, kb_id, doc_id) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0032_filedb_delete_doc() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB.delete_doc', 'is_async': False, 'signature': '(self, kb_id, doc_id) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0032_filedb_delete_doc() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB.delete_doc', 'is_async': False, 'signature': '(self, kb_id, doc_id) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0033_filedb_delete_kb() -> None:
    assert_function_snapshot(SOURCE_FILE, 'FileDB.delete_kb', {'qualname': 'FileDB.delete_kb', 'is_async': False, 'signature': '(self, kb_id: str) -> None', 'occurrence': 1})


def test_behavior_positive_1__0033_filedb_delete_kb() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB.delete_kb', 'is_async': False, 'signature': '(self, kb_id: str) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0033_filedb_delete_kb() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB.delete_kb', 'is_async': False, 'signature': '(self, kb_id: str) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0033_filedb_delete_kb() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB.delete_kb', 'is_async': False, 'signature': '(self, kb_id: str) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0033_filedb_delete_kb() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB.delete_kb', 'is_async': False, 'signature': '(self, kb_id: str) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0034_filedb_index_snapshot() -> None:
    assert_function_snapshot(SOURCE_FILE, 'FileDB.index_snapshot', {'qualname': 'FileDB.index_snapshot', 'is_async': False, 'signature': '(self, kb_id, doc_ids = None, fields = None)', 'occurrence': 1})


def test_behavior_positive_1__0034_filedb_index_snapshot() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB.index_snapshot', 'is_async': False, 'signature': '(self, kb_id, doc_ids = None, fields = None)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0034_filedb_index_snapshot() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB.index_snapshot', 'is_async': False, 'signature': '(self, kb_id, doc_ids = None, fields = None)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0034_filedb_index_snapshot() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB.index_snapshot', 'is_async': False, 'signature': '(self, kb_id, doc_ids = None, fields = None)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0034_filedb_index_snapshot() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB.index_snapshot', 'is_async': False, 'signature': '(self, kb_id, doc_ids = None, fields = None)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0035_filedb_get_all_doc_ids() -> None:
    assert_function_snapshot(SOURCE_FILE, 'FileDB.get_all_doc_ids', {'qualname': 'FileDB.get_all_doc_ids', 'is_async': False, 'signature': '(self, kb_id: str) -> List[str]', 'occurrence': 1})


def test_behavior_positive_1__0035_filedb_get_all_doc_ids() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB.get_all_doc_ids', 'is_async': False, 'signature': '(self, kb_id: str) -> List[str]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0035_filedb_get_all_doc_ids() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB.get_all_doc_ids', 'is_async': False, 'signature': '(self, kb_id: str) -> List[str]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0035_filedb_get_all_doc_ids() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB.get_all_doc_ids', 'is_async': False, 'signature': '(self, kb_id: str) -> List[str]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0035_filedb_get_all_doc_ids() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileDB.get_all_doc_ids', 'is_async': False, 'signature': '(self, kb_id: str) -> List[str]', 'occurrence': 1}, variant=2)
