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

MODULE_PATH = "src.knowledge_base.knowledge_databases.faiss_db"
SOURCE_FILE = "src/knowledge_base/knowledge_databases/faiss_db.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['FaissDB']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'FaissDB.__init__', 'is_async': False, 'signature': '(self, **kwargs)', 'occurrence': 1}, {'qualname': 'FaissDB._sanitize_kb_id', 'is_async': False, 'signature': '(self, kb_id: str) -> str', 'occurrence': 1}, {'qualname': 'FaissDB._kb_dir', 'is_async': False, 'signature': '(self, kb_id: str) -> str', 'occurrence': 1}, {'qualname': 'FaissDB._state_path', 'is_async': False, 'signature': '(self, kb_id: str) -> str', 'occurrence': 1}, {'qualname': 'FaissDB._index_path', 'is_async': False, 'signature': '(self, kb_id: str, name: str) -> str', 'occurrence': 1}, {'qualname': 'FaissDB._empty_state', 'is_async': False, 'signature': '(self) -> Dict[str, Any]', 'occurrence': 1}, {'qualname': 'FaissDB._ensure_kb_dir', 'is_async': False, 'signature': '(self, kb_id: str) -> str', 'occurrence': 1}, {'qualname': 'FaissDB._load_state', 'is_async': False, 'signature': '(self, kb_id: str) -> Dict[str, Any]', 'occurrence': 1}, {'qualname': 'FaissDB._save_state', 'is_async': False, 'signature': '(self, kb_id: str, state: Dict[str, Any]) -> None', 'occurrence': 1}, {'qualname': 'FaissDB._normalize_vector', 'is_async': False, 'signature': '(self, vector: Optional[Union[List[float], np.ndarray]]) -> Optional[np.ndarray]', 'occurrence': 1}, {'qualname': 'FaissDB._build_index', 'is_async': False, 'signature': '(self, vectors: List[List[float]], dim: int)', 'occurrence': 1}, {'qualname': 'FaissDB._records_with_vector', 'is_async': False, 'signature': '(self, records: List[Dict[str, Any]], vector_key: str) -> List[Dict[str, Any]]', 'occurrence': 1}, {'qualname': 'FaissDB._rebuild_indexes', 'is_async': False, 'signature': '(self, kb_id: str, state: Dict[str, Any]) -> None', 'occurrence': 1}, {'qualname': 'FaissDB._load_index', 'is_async': False, 'signature': '(self, kb_id: str, name: str, dim: int)', 'occurrence': 1}, {'qualname': 'FaissDB._emit_callback', 'is_async': False, 'signature': '(self, callback, prog: float, msg: str) -> None', 'occurrence': 1}, {'qualname': 'FaissDB._load_images_for_chunk', 'is_async': False, 'signature': '(self, metadata: Dict[str, Any]) -> List[bytes]', 'occurrence': 1}, {'qualname': 'FaissDB._keyword_score', 'is_async': False, 'signature': '(self, query: str, record: Dict[str, Any]) -> float', 'occurrence': 1}, {'qualname': 'FaissDB._build_chunk', 'is_async': False, 'signature': '(self, record: Dict[str, Any], score: float, retrieval_type: str) -> Chunk', 'occurrence': 1}, {'qualname': 'FaissDB._dedupe_chunks', 'is_async': False, 'signature': '(self, chunk_list: List[Chunk]) -> List[Chunk]', 'occurrence': 1}, {'qualname': 'FaissDB._search_index', 'is_async': False, 'signature': '(self, index, records: List[Dict[str, Any]], query_vector: np.ndarray, k: int, doc_ids: Optional[List[str]], retrieval_type: str) -> List[Chunk]', 'occurrence': 1}, {'qualname': 'FaissDB.add_texts', 'is_async': False, 'signature': '(self, kb_id, doc_id, chunks: List[Dict], callback = None) -> List[str]', 'occurrence': 1}, {'qualname': 'FaissDB.search', 'is_async': False, 'signature': '(self, query: str, k: int = 4, **kwargs: Any) -> List[Chunk]', 'occurrence': 1}, {'qualname': 'FaissDB.knn_picture_search', 'is_async': False, 'signature': '(self, query, k: int = 4, **kwargs: Any) -> List[Chunk]', 'occurrence': 1}, {'qualname': 'FaissDB.delete_doc', 'is_async': False, 'signature': '(self, kb_id, doc_id) -> None', 'occurrence': 1}, {'qualname': 'FaissDB.delete_kb', 'is_async': False, 'signature': '(self, kb_id: str) -> None', 'occurrence': 1}, {'qualname': 'FaissDB.index_snapshot', 'is_async': False, 'signature': '(self, kb_id, doc_ids = None, fields = None)', 'occurrence': 1}, {'qualname': 'FaissDB.get_all_doc_ids', 'is_async': False, 'signature': '(self, kb_id: str) -> List[str]', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_faissdb___init() -> None:
    assert_function_snapshot(SOURCE_FILE, 'FaissDB.__init__', {'qualname': 'FaissDB.__init__', 'is_async': False, 'signature': '(self, **kwargs)', 'occurrence': 1})


def test_behavior_positive_1__0001_faissdb___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB.__init__', 'is_async': False, 'signature': '(self, **kwargs)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_faissdb___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB.__init__', 'is_async': False, 'signature': '(self, **kwargs)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_faissdb___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB.__init__', 'is_async': False, 'signature': '(self, **kwargs)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_faissdb___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB.__init__', 'is_async': False, 'signature': '(self, **kwargs)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_faissdb__sanitize_kb_id() -> None:
    assert_function_snapshot(SOURCE_FILE, 'FaissDB._sanitize_kb_id', {'qualname': 'FaissDB._sanitize_kb_id', 'is_async': False, 'signature': '(self, kb_id: str) -> str', 'occurrence': 1})


def test_behavior_positive_1__0002_faissdb__sanitize_kb_id() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB._sanitize_kb_id', 'is_async': False, 'signature': '(self, kb_id: str) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_faissdb__sanitize_kb_id() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB._sanitize_kb_id', 'is_async': False, 'signature': '(self, kb_id: str) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_faissdb__sanitize_kb_id() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB._sanitize_kb_id', 'is_async': False, 'signature': '(self, kb_id: str) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_faissdb__sanitize_kb_id() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB._sanitize_kb_id', 'is_async': False, 'signature': '(self, kb_id: str) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_faissdb__kb_dir() -> None:
    assert_function_snapshot(SOURCE_FILE, 'FaissDB._kb_dir', {'qualname': 'FaissDB._kb_dir', 'is_async': False, 'signature': '(self, kb_id: str) -> str', 'occurrence': 1})


def test_behavior_positive_1__0003_faissdb__kb_dir() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB._kb_dir', 'is_async': False, 'signature': '(self, kb_id: str) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_faissdb__kb_dir() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB._kb_dir', 'is_async': False, 'signature': '(self, kb_id: str) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_faissdb__kb_dir() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB._kb_dir', 'is_async': False, 'signature': '(self, kb_id: str) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_faissdb__kb_dir() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB._kb_dir', 'is_async': False, 'signature': '(self, kb_id: str) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_faissdb__state_path() -> None:
    assert_function_snapshot(SOURCE_FILE, 'FaissDB._state_path', {'qualname': 'FaissDB._state_path', 'is_async': False, 'signature': '(self, kb_id: str) -> str', 'occurrence': 1})


def test_behavior_positive_1__0004_faissdb__state_path() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB._state_path', 'is_async': False, 'signature': '(self, kb_id: str) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_faissdb__state_path() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB._state_path', 'is_async': False, 'signature': '(self, kb_id: str) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_faissdb__state_path() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB._state_path', 'is_async': False, 'signature': '(self, kb_id: str) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_faissdb__state_path() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB._state_path', 'is_async': False, 'signature': '(self, kb_id: str) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_faissdb__index_path() -> None:
    assert_function_snapshot(SOURCE_FILE, 'FaissDB._index_path', {'qualname': 'FaissDB._index_path', 'is_async': False, 'signature': '(self, kb_id: str, name: str) -> str', 'occurrence': 1})


def test_behavior_positive_1__0005_faissdb__index_path() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB._index_path', 'is_async': False, 'signature': '(self, kb_id: str, name: str) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_faissdb__index_path() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB._index_path', 'is_async': False, 'signature': '(self, kb_id: str, name: str) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_faissdb__index_path() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB._index_path', 'is_async': False, 'signature': '(self, kb_id: str, name: str) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_faissdb__index_path() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB._index_path', 'is_async': False, 'signature': '(self, kb_id: str, name: str) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0006_faissdb__empty_state() -> None:
    assert_function_snapshot(SOURCE_FILE, 'FaissDB._empty_state', {'qualname': 'FaissDB._empty_state', 'is_async': False, 'signature': '(self) -> Dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0006_faissdb__empty_state() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB._empty_state', 'is_async': False, 'signature': '(self) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0006_faissdb__empty_state() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB._empty_state', 'is_async': False, 'signature': '(self) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0006_faissdb__empty_state() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB._empty_state', 'is_async': False, 'signature': '(self) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0006_faissdb__empty_state() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB._empty_state', 'is_async': False, 'signature': '(self) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0007_faissdb__ensure_kb_dir() -> None:
    assert_function_snapshot(SOURCE_FILE, 'FaissDB._ensure_kb_dir', {'qualname': 'FaissDB._ensure_kb_dir', 'is_async': False, 'signature': '(self, kb_id: str) -> str', 'occurrence': 1})


def test_behavior_positive_1__0007_faissdb__ensure_kb_dir() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB._ensure_kb_dir', 'is_async': False, 'signature': '(self, kb_id: str) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0007_faissdb__ensure_kb_dir() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB._ensure_kb_dir', 'is_async': False, 'signature': '(self, kb_id: str) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0007_faissdb__ensure_kb_dir() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB._ensure_kb_dir', 'is_async': False, 'signature': '(self, kb_id: str) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0007_faissdb__ensure_kb_dir() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB._ensure_kb_dir', 'is_async': False, 'signature': '(self, kb_id: str) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0008_faissdb__load_state() -> None:
    assert_function_snapshot(SOURCE_FILE, 'FaissDB._load_state', {'qualname': 'FaissDB._load_state', 'is_async': False, 'signature': '(self, kb_id: str) -> Dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0008_faissdb__load_state() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB._load_state', 'is_async': False, 'signature': '(self, kb_id: str) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0008_faissdb__load_state() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB._load_state', 'is_async': False, 'signature': '(self, kb_id: str) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0008_faissdb__load_state() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB._load_state', 'is_async': False, 'signature': '(self, kb_id: str) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0008_faissdb__load_state() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB._load_state', 'is_async': False, 'signature': '(self, kb_id: str) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0009_faissdb__save_state() -> None:
    assert_function_snapshot(SOURCE_FILE, 'FaissDB._save_state', {'qualname': 'FaissDB._save_state', 'is_async': False, 'signature': '(self, kb_id: str, state: Dict[str, Any]) -> None', 'occurrence': 1})


def test_behavior_positive_1__0009_faissdb__save_state() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB._save_state', 'is_async': False, 'signature': '(self, kb_id: str, state: Dict[str, Any]) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0009_faissdb__save_state() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB._save_state', 'is_async': False, 'signature': '(self, kb_id: str, state: Dict[str, Any]) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0009_faissdb__save_state() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB._save_state', 'is_async': False, 'signature': '(self, kb_id: str, state: Dict[str, Any]) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0009_faissdb__save_state() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB._save_state', 'is_async': False, 'signature': '(self, kb_id: str, state: Dict[str, Any]) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0010_faissdb__normalize_vector() -> None:
    assert_function_snapshot(SOURCE_FILE, 'FaissDB._normalize_vector', {'qualname': 'FaissDB._normalize_vector', 'is_async': False, 'signature': '(self, vector: Optional[Union[List[float], np.ndarray]]) -> Optional[np.ndarray]', 'occurrence': 1})


def test_behavior_positive_1__0010_faissdb__normalize_vector() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB._normalize_vector', 'is_async': False, 'signature': '(self, vector: Optional[Union[List[float], np.ndarray]]) -> Optional[np.ndarray]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0010_faissdb__normalize_vector() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB._normalize_vector', 'is_async': False, 'signature': '(self, vector: Optional[Union[List[float], np.ndarray]]) -> Optional[np.ndarray]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0010_faissdb__normalize_vector() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB._normalize_vector', 'is_async': False, 'signature': '(self, vector: Optional[Union[List[float], np.ndarray]]) -> Optional[np.ndarray]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0010_faissdb__normalize_vector() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB._normalize_vector', 'is_async': False, 'signature': '(self, vector: Optional[Union[List[float], np.ndarray]]) -> Optional[np.ndarray]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0011_faissdb__build_index() -> None:
    assert_function_snapshot(SOURCE_FILE, 'FaissDB._build_index', {'qualname': 'FaissDB._build_index', 'is_async': False, 'signature': '(self, vectors: List[List[float]], dim: int)', 'occurrence': 1})


def test_behavior_positive_1__0011_faissdb__build_index() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB._build_index', 'is_async': False, 'signature': '(self, vectors: List[List[float]], dim: int)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0011_faissdb__build_index() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB._build_index', 'is_async': False, 'signature': '(self, vectors: List[List[float]], dim: int)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0011_faissdb__build_index() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB._build_index', 'is_async': False, 'signature': '(self, vectors: List[List[float]], dim: int)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0011_faissdb__build_index() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB._build_index', 'is_async': False, 'signature': '(self, vectors: List[List[float]], dim: int)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0012_faissdb__records_with_vector() -> None:
    assert_function_snapshot(SOURCE_FILE, 'FaissDB._records_with_vector', {'qualname': 'FaissDB._records_with_vector', 'is_async': False, 'signature': '(self, records: List[Dict[str, Any]], vector_key: str) -> List[Dict[str, Any]]', 'occurrence': 1})


def test_behavior_positive_1__0012_faissdb__records_with_vector() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB._records_with_vector', 'is_async': False, 'signature': '(self, records: List[Dict[str, Any]], vector_key: str) -> List[Dict[str, Any]]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0012_faissdb__records_with_vector() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB._records_with_vector', 'is_async': False, 'signature': '(self, records: List[Dict[str, Any]], vector_key: str) -> List[Dict[str, Any]]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0012_faissdb__records_with_vector() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB._records_with_vector', 'is_async': False, 'signature': '(self, records: List[Dict[str, Any]], vector_key: str) -> List[Dict[str, Any]]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0012_faissdb__records_with_vector() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB._records_with_vector', 'is_async': False, 'signature': '(self, records: List[Dict[str, Any]], vector_key: str) -> List[Dict[str, Any]]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0013_faissdb__rebuild_indexes() -> None:
    assert_function_snapshot(SOURCE_FILE, 'FaissDB._rebuild_indexes', {'qualname': 'FaissDB._rebuild_indexes', 'is_async': False, 'signature': '(self, kb_id: str, state: Dict[str, Any]) -> None', 'occurrence': 1})


def test_behavior_positive_1__0013_faissdb__rebuild_indexes() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB._rebuild_indexes', 'is_async': False, 'signature': '(self, kb_id: str, state: Dict[str, Any]) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0013_faissdb__rebuild_indexes() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB._rebuild_indexes', 'is_async': False, 'signature': '(self, kb_id: str, state: Dict[str, Any]) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0013_faissdb__rebuild_indexes() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB._rebuild_indexes', 'is_async': False, 'signature': '(self, kb_id: str, state: Dict[str, Any]) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0013_faissdb__rebuild_indexes() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB._rebuild_indexes', 'is_async': False, 'signature': '(self, kb_id: str, state: Dict[str, Any]) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0014_faissdb__load_index() -> None:
    assert_function_snapshot(SOURCE_FILE, 'FaissDB._load_index', {'qualname': 'FaissDB._load_index', 'is_async': False, 'signature': '(self, kb_id: str, name: str, dim: int)', 'occurrence': 1})


def test_behavior_positive_1__0014_faissdb__load_index() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB._load_index', 'is_async': False, 'signature': '(self, kb_id: str, name: str, dim: int)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0014_faissdb__load_index() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB._load_index', 'is_async': False, 'signature': '(self, kb_id: str, name: str, dim: int)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0014_faissdb__load_index() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB._load_index', 'is_async': False, 'signature': '(self, kb_id: str, name: str, dim: int)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0014_faissdb__load_index() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB._load_index', 'is_async': False, 'signature': '(self, kb_id: str, name: str, dim: int)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0015_faissdb__emit_callback() -> None:
    assert_function_snapshot(SOURCE_FILE, 'FaissDB._emit_callback', {'qualname': 'FaissDB._emit_callback', 'is_async': False, 'signature': '(self, callback, prog: float, msg: str) -> None', 'occurrence': 1})


def test_behavior_positive_1__0015_faissdb__emit_callback() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB._emit_callback', 'is_async': False, 'signature': '(self, callback, prog: float, msg: str) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0015_faissdb__emit_callback() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB._emit_callback', 'is_async': False, 'signature': '(self, callback, prog: float, msg: str) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0015_faissdb__emit_callback() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB._emit_callback', 'is_async': False, 'signature': '(self, callback, prog: float, msg: str) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0015_faissdb__emit_callback() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB._emit_callback', 'is_async': False, 'signature': '(self, callback, prog: float, msg: str) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0016_faissdb__load_images_for_chunk() -> None:
    assert_function_snapshot(SOURCE_FILE, 'FaissDB._load_images_for_chunk', {'qualname': 'FaissDB._load_images_for_chunk', 'is_async': False, 'signature': '(self, metadata: Dict[str, Any]) -> List[bytes]', 'occurrence': 1})


def test_behavior_positive_1__0016_faissdb__load_images_for_chunk() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB._load_images_for_chunk', 'is_async': False, 'signature': '(self, metadata: Dict[str, Any]) -> List[bytes]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0016_faissdb__load_images_for_chunk() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB._load_images_for_chunk', 'is_async': False, 'signature': '(self, metadata: Dict[str, Any]) -> List[bytes]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0016_faissdb__load_images_for_chunk() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB._load_images_for_chunk', 'is_async': False, 'signature': '(self, metadata: Dict[str, Any]) -> List[bytes]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0016_faissdb__load_images_for_chunk() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB._load_images_for_chunk', 'is_async': False, 'signature': '(self, metadata: Dict[str, Any]) -> List[bytes]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0017_faissdb__keyword_score() -> None:
    assert_function_snapshot(SOURCE_FILE, 'FaissDB._keyword_score', {'qualname': 'FaissDB._keyword_score', 'is_async': False, 'signature': '(self, query: str, record: Dict[str, Any]) -> float', 'occurrence': 1})


def test_behavior_positive_1__0017_faissdb__keyword_score() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB._keyword_score', 'is_async': False, 'signature': '(self, query: str, record: Dict[str, Any]) -> float', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0017_faissdb__keyword_score() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB._keyword_score', 'is_async': False, 'signature': '(self, query: str, record: Dict[str, Any]) -> float', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0017_faissdb__keyword_score() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB._keyword_score', 'is_async': False, 'signature': '(self, query: str, record: Dict[str, Any]) -> float', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0017_faissdb__keyword_score() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB._keyword_score', 'is_async': False, 'signature': '(self, query: str, record: Dict[str, Any]) -> float', 'occurrence': 1}, variant=2)


def test_function_snapshot__0018_faissdb__build_chunk() -> None:
    assert_function_snapshot(SOURCE_FILE, 'FaissDB._build_chunk', {'qualname': 'FaissDB._build_chunk', 'is_async': False, 'signature': '(self, record: Dict[str, Any], score: float, retrieval_type: str) -> Chunk', 'occurrence': 1})


def test_behavior_positive_1__0018_faissdb__build_chunk() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB._build_chunk', 'is_async': False, 'signature': '(self, record: Dict[str, Any], score: float, retrieval_type: str) -> Chunk', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0018_faissdb__build_chunk() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB._build_chunk', 'is_async': False, 'signature': '(self, record: Dict[str, Any], score: float, retrieval_type: str) -> Chunk', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0018_faissdb__build_chunk() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB._build_chunk', 'is_async': False, 'signature': '(self, record: Dict[str, Any], score: float, retrieval_type: str) -> Chunk', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0018_faissdb__build_chunk() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB._build_chunk', 'is_async': False, 'signature': '(self, record: Dict[str, Any], score: float, retrieval_type: str) -> Chunk', 'occurrence': 1}, variant=2)


def test_function_snapshot__0019_faissdb__dedupe_chunks() -> None:
    assert_function_snapshot(SOURCE_FILE, 'FaissDB._dedupe_chunks', {'qualname': 'FaissDB._dedupe_chunks', 'is_async': False, 'signature': '(self, chunk_list: List[Chunk]) -> List[Chunk]', 'occurrence': 1})


def test_behavior_positive_1__0019_faissdb__dedupe_chunks() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB._dedupe_chunks', 'is_async': False, 'signature': '(self, chunk_list: List[Chunk]) -> List[Chunk]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0019_faissdb__dedupe_chunks() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB._dedupe_chunks', 'is_async': False, 'signature': '(self, chunk_list: List[Chunk]) -> List[Chunk]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0019_faissdb__dedupe_chunks() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB._dedupe_chunks', 'is_async': False, 'signature': '(self, chunk_list: List[Chunk]) -> List[Chunk]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0019_faissdb__dedupe_chunks() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB._dedupe_chunks', 'is_async': False, 'signature': '(self, chunk_list: List[Chunk]) -> List[Chunk]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0020_faissdb__search_index() -> None:
    assert_function_snapshot(SOURCE_FILE, 'FaissDB._search_index', {'qualname': 'FaissDB._search_index', 'is_async': False, 'signature': '(self, index, records: List[Dict[str, Any]], query_vector: np.ndarray, k: int, doc_ids: Optional[List[str]], retrieval_type: str) -> List[Chunk]', 'occurrence': 1})


def test_behavior_positive_1__0020_faissdb__search_index() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB._search_index', 'is_async': False, 'signature': '(self, index, records: List[Dict[str, Any]], query_vector: np.ndarray, k: int, doc_ids: Optional[List[str]], retrieval_type: str) -> List[Chunk]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0020_faissdb__search_index() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB._search_index', 'is_async': False, 'signature': '(self, index, records: List[Dict[str, Any]], query_vector: np.ndarray, k: int, doc_ids: Optional[List[str]], retrieval_type: str) -> List[Chunk]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0020_faissdb__search_index() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB._search_index', 'is_async': False, 'signature': '(self, index, records: List[Dict[str, Any]], query_vector: np.ndarray, k: int, doc_ids: Optional[List[str]], retrieval_type: str) -> List[Chunk]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0020_faissdb__search_index() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB._search_index', 'is_async': False, 'signature': '(self, index, records: List[Dict[str, Any]], query_vector: np.ndarray, k: int, doc_ids: Optional[List[str]], retrieval_type: str) -> List[Chunk]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0021_faissdb_add_texts() -> None:
    assert_function_snapshot(SOURCE_FILE, 'FaissDB.add_texts', {'qualname': 'FaissDB.add_texts', 'is_async': False, 'signature': '(self, kb_id, doc_id, chunks: List[Dict], callback = None) -> List[str]', 'occurrence': 1})


def test_behavior_positive_1__0021_faissdb_add_texts() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB.add_texts', 'is_async': False, 'signature': '(self, kb_id, doc_id, chunks: List[Dict], callback = None) -> List[str]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0021_faissdb_add_texts() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB.add_texts', 'is_async': False, 'signature': '(self, kb_id, doc_id, chunks: List[Dict], callback = None) -> List[str]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0021_faissdb_add_texts() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB.add_texts', 'is_async': False, 'signature': '(self, kb_id, doc_id, chunks: List[Dict], callback = None) -> List[str]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0021_faissdb_add_texts() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB.add_texts', 'is_async': False, 'signature': '(self, kb_id, doc_id, chunks: List[Dict], callback = None) -> List[str]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0022_faissdb_search() -> None:
    assert_function_snapshot(SOURCE_FILE, 'FaissDB.search', {'qualname': 'FaissDB.search', 'is_async': False, 'signature': '(self, query: str, k: int = 4, **kwargs: Any) -> List[Chunk]', 'occurrence': 1})


def test_behavior_positive_1__0022_faissdb_search() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB.search', 'is_async': False, 'signature': '(self, query: str, k: int = 4, **kwargs: Any) -> List[Chunk]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0022_faissdb_search() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB.search', 'is_async': False, 'signature': '(self, query: str, k: int = 4, **kwargs: Any) -> List[Chunk]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0022_faissdb_search() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB.search', 'is_async': False, 'signature': '(self, query: str, k: int = 4, **kwargs: Any) -> List[Chunk]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0022_faissdb_search() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB.search', 'is_async': False, 'signature': '(self, query: str, k: int = 4, **kwargs: Any) -> List[Chunk]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0023_faissdb_knn_picture_search() -> None:
    assert_function_snapshot(SOURCE_FILE, 'FaissDB.knn_picture_search', {'qualname': 'FaissDB.knn_picture_search', 'is_async': False, 'signature': '(self, query, k: int = 4, **kwargs: Any) -> List[Chunk]', 'occurrence': 1})


def test_behavior_positive_1__0023_faissdb_knn_picture_search() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB.knn_picture_search', 'is_async': False, 'signature': '(self, query, k: int = 4, **kwargs: Any) -> List[Chunk]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0023_faissdb_knn_picture_search() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB.knn_picture_search', 'is_async': False, 'signature': '(self, query, k: int = 4, **kwargs: Any) -> List[Chunk]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0023_faissdb_knn_picture_search() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB.knn_picture_search', 'is_async': False, 'signature': '(self, query, k: int = 4, **kwargs: Any) -> List[Chunk]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0023_faissdb_knn_picture_search() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB.knn_picture_search', 'is_async': False, 'signature': '(self, query, k: int = 4, **kwargs: Any) -> List[Chunk]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0024_faissdb_delete_doc() -> None:
    assert_function_snapshot(SOURCE_FILE, 'FaissDB.delete_doc', {'qualname': 'FaissDB.delete_doc', 'is_async': False, 'signature': '(self, kb_id, doc_id) -> None', 'occurrence': 1})


def test_behavior_positive_1__0024_faissdb_delete_doc() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB.delete_doc', 'is_async': False, 'signature': '(self, kb_id, doc_id) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0024_faissdb_delete_doc() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB.delete_doc', 'is_async': False, 'signature': '(self, kb_id, doc_id) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0024_faissdb_delete_doc() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB.delete_doc', 'is_async': False, 'signature': '(self, kb_id, doc_id) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0024_faissdb_delete_doc() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB.delete_doc', 'is_async': False, 'signature': '(self, kb_id, doc_id) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0025_faissdb_delete_kb() -> None:
    assert_function_snapshot(SOURCE_FILE, 'FaissDB.delete_kb', {'qualname': 'FaissDB.delete_kb', 'is_async': False, 'signature': '(self, kb_id: str) -> None', 'occurrence': 1})


def test_behavior_positive_1__0025_faissdb_delete_kb() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB.delete_kb', 'is_async': False, 'signature': '(self, kb_id: str) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0025_faissdb_delete_kb() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB.delete_kb', 'is_async': False, 'signature': '(self, kb_id: str) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0025_faissdb_delete_kb() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB.delete_kb', 'is_async': False, 'signature': '(self, kb_id: str) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0025_faissdb_delete_kb() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB.delete_kb', 'is_async': False, 'signature': '(self, kb_id: str) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0026_faissdb_index_snapshot() -> None:
    assert_function_snapshot(SOURCE_FILE, 'FaissDB.index_snapshot', {'qualname': 'FaissDB.index_snapshot', 'is_async': False, 'signature': '(self, kb_id, doc_ids = None, fields = None)', 'occurrence': 1})


def test_behavior_positive_1__0026_faissdb_index_snapshot() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB.index_snapshot', 'is_async': False, 'signature': '(self, kb_id, doc_ids = None, fields = None)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0026_faissdb_index_snapshot() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB.index_snapshot', 'is_async': False, 'signature': '(self, kb_id, doc_ids = None, fields = None)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0026_faissdb_index_snapshot() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB.index_snapshot', 'is_async': False, 'signature': '(self, kb_id, doc_ids = None, fields = None)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0026_faissdb_index_snapshot() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB.index_snapshot', 'is_async': False, 'signature': '(self, kb_id, doc_ids = None, fields = None)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0027_faissdb_get_all_doc_ids() -> None:
    assert_function_snapshot(SOURCE_FILE, 'FaissDB.get_all_doc_ids', {'qualname': 'FaissDB.get_all_doc_ids', 'is_async': False, 'signature': '(self, kb_id: str) -> List[str]', 'occurrence': 1})


def test_behavior_positive_1__0027_faissdb_get_all_doc_ids() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB.get_all_doc_ids', 'is_async': False, 'signature': '(self, kb_id: str) -> List[str]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0027_faissdb_get_all_doc_ids() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB.get_all_doc_ids', 'is_async': False, 'signature': '(self, kb_id: str) -> List[str]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0027_faissdb_get_all_doc_ids() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB.get_all_doc_ids', 'is_async': False, 'signature': '(self, kb_id: str) -> List[str]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0027_faissdb_get_all_doc_ids() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FaissDB.get_all_doc_ids', 'is_async': False, 'signature': '(self, kb_id: str) -> List[str]', 'occurrence': 1}, variant=2)
