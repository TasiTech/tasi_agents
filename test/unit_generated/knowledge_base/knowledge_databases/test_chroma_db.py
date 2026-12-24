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

MODULE_PATH = "src.knowledge_base.knowledge_databases.chroma_db"
SOURCE_FILE = "src/knowledge_base/knowledge_databases/chroma_db.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['_init_filter', 'ChromaDB']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': '_init_filter', 'is_async': False, 'signature': '(chunk_list: list)', 'occurrence': 1}, {'qualname': 'ChromaDB.__init__', 'is_async': False, 'signature': '(self, **kwargs)', 'occurrence': 1}, {'qualname': 'ChromaDB._get_collection_names', 'is_async': False, 'signature': '(self, kb_id: str)', 'occurrence': 1}, {'qualname': 'ChromaDB._get_or_create_collection', 'is_async': False, 'signature': '(self, name: str, embedding_dim: int = None)', 'occurrence': 1}, {'qualname': 'ChromaDB._delete_collections', 'is_async': False, 'signature': '(self, kb_id: str)', 'occurrence': 1}, {'qualname': 'ChromaDB.add_texts', 'is_async': False, 'signature': '(self, kb_id, doc_id, chunks: List[Dict], callback = None) -> List[str]', 'occurrence': 1}, {'qualname': 'ChromaDB._build_chunk', 'is_async': False, 'signature': "(self, id: str, document: str, metadata: dict, score: float = 0.0, retrieval_type = 'vector') -> Chunk", 'occurrence': 1}, {'qualname': 'ChromaDB.search', 'is_async': False, 'signature': '(self, query: str, k: int = 4, **kwargs: Any) -> List[Chunk]', 'occurrence': 1}, {'qualname': 'ChromaDB.knn_picture_search', 'is_async': False, 'signature': '(self, query, k: int = 4, **kwargs: Any) -> List[Chunk]', 'occurrence': 1}, {'qualname': 'ChromaDB.delete_doc', 'is_async': False, 'signature': '(self, kb_id, doc_id) -> None', 'occurrence': 1}, {'qualname': 'ChromaDB.delete_kb', 'is_async': False, 'signature': '(self, kb_id: str) -> None', 'occurrence': 1}, {'qualname': 'ChromaDB.index_snapshot', 'is_async': False, 'signature': '(self, kb_id, doc_ids, fields)', 'occurrence': 1}, {'qualname': 'ChromaDB.get_all_doc_ids', 'is_async': False, 'signature': '(self, kb_id: str) -> List[str]', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_init_filter() -> None:
    assert_function_snapshot(SOURCE_FILE, '_init_filter', {'qualname': '_init_filter', 'is_async': False, 'signature': '(chunk_list: list)', 'occurrence': 1})


def test_behavior_positive_1__0001_init_filter() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_init_filter', 'is_async': False, 'signature': '(chunk_list: list)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_init_filter() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_init_filter', 'is_async': False, 'signature': '(chunk_list: list)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_init_filter() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_init_filter', 'is_async': False, 'signature': '(chunk_list: list)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_init_filter() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_init_filter', 'is_async': False, 'signature': '(chunk_list: list)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_chromadb___init() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ChromaDB.__init__', {'qualname': 'ChromaDB.__init__', 'is_async': False, 'signature': '(self, **kwargs)', 'occurrence': 1})


def test_behavior_positive_1__0002_chromadb___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ChromaDB.__init__', 'is_async': False, 'signature': '(self, **kwargs)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_chromadb___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ChromaDB.__init__', 'is_async': False, 'signature': '(self, **kwargs)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_chromadb___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ChromaDB.__init__', 'is_async': False, 'signature': '(self, **kwargs)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_chromadb___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ChromaDB.__init__', 'is_async': False, 'signature': '(self, **kwargs)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_chromadb__get_collection_names() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ChromaDB._get_collection_names', {'qualname': 'ChromaDB._get_collection_names', 'is_async': False, 'signature': '(self, kb_id: str)', 'occurrence': 1})


def test_behavior_positive_1__0003_chromadb__get_collection_names() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ChromaDB._get_collection_names', 'is_async': False, 'signature': '(self, kb_id: str)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_chromadb__get_collection_names() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ChromaDB._get_collection_names', 'is_async': False, 'signature': '(self, kb_id: str)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_chromadb__get_collection_names() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ChromaDB._get_collection_names', 'is_async': False, 'signature': '(self, kb_id: str)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_chromadb__get_collection_names() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ChromaDB._get_collection_names', 'is_async': False, 'signature': '(self, kb_id: str)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_chromadb__get_or_create_collection() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ChromaDB._get_or_create_collection', {'qualname': 'ChromaDB._get_or_create_collection', 'is_async': False, 'signature': '(self, name: str, embedding_dim: int = None)', 'occurrence': 1})


def test_behavior_positive_1__0004_chromadb__get_or_create_collection() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ChromaDB._get_or_create_collection', 'is_async': False, 'signature': '(self, name: str, embedding_dim: int = None)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_chromadb__get_or_create_collection() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ChromaDB._get_or_create_collection', 'is_async': False, 'signature': '(self, name: str, embedding_dim: int = None)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_chromadb__get_or_create_collection() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ChromaDB._get_or_create_collection', 'is_async': False, 'signature': '(self, name: str, embedding_dim: int = None)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_chromadb__get_or_create_collection() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ChromaDB._get_or_create_collection', 'is_async': False, 'signature': '(self, name: str, embedding_dim: int = None)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_chromadb__delete_collections() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ChromaDB._delete_collections', {'qualname': 'ChromaDB._delete_collections', 'is_async': False, 'signature': '(self, kb_id: str)', 'occurrence': 1})


def test_behavior_positive_1__0005_chromadb__delete_collections() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ChromaDB._delete_collections', 'is_async': False, 'signature': '(self, kb_id: str)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_chromadb__delete_collections() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ChromaDB._delete_collections', 'is_async': False, 'signature': '(self, kb_id: str)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_chromadb__delete_collections() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ChromaDB._delete_collections', 'is_async': False, 'signature': '(self, kb_id: str)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_chromadb__delete_collections() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ChromaDB._delete_collections', 'is_async': False, 'signature': '(self, kb_id: str)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0006_chromadb_add_texts() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ChromaDB.add_texts', {'qualname': 'ChromaDB.add_texts', 'is_async': False, 'signature': '(self, kb_id, doc_id, chunks: List[Dict], callback = None) -> List[str]', 'occurrence': 1})


def test_behavior_positive_1__0006_chromadb_add_texts() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ChromaDB.add_texts', 'is_async': False, 'signature': '(self, kb_id, doc_id, chunks: List[Dict], callback = None) -> List[str]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0006_chromadb_add_texts() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ChromaDB.add_texts', 'is_async': False, 'signature': '(self, kb_id, doc_id, chunks: List[Dict], callback = None) -> List[str]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0006_chromadb_add_texts() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ChromaDB.add_texts', 'is_async': False, 'signature': '(self, kb_id, doc_id, chunks: List[Dict], callback = None) -> List[str]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0006_chromadb_add_texts() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ChromaDB.add_texts', 'is_async': False, 'signature': '(self, kb_id, doc_id, chunks: List[Dict], callback = None) -> List[str]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0007_chromadb__build_chunk() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ChromaDB._build_chunk', {'qualname': 'ChromaDB._build_chunk', 'is_async': False, 'signature': "(self, id: str, document: str, metadata: dict, score: float = 0.0, retrieval_type = 'vector') -> Chunk", 'occurrence': 1})


def test_behavior_positive_1__0007_chromadb__build_chunk() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ChromaDB._build_chunk', 'is_async': False, 'signature': "(self, id: str, document: str, metadata: dict, score: float = 0.0, retrieval_type = 'vector') -> Chunk", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0007_chromadb__build_chunk() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ChromaDB._build_chunk', 'is_async': False, 'signature': "(self, id: str, document: str, metadata: dict, score: float = 0.0, retrieval_type = 'vector') -> Chunk", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0007_chromadb__build_chunk() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ChromaDB._build_chunk', 'is_async': False, 'signature': "(self, id: str, document: str, metadata: dict, score: float = 0.0, retrieval_type = 'vector') -> Chunk", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0007_chromadb__build_chunk() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ChromaDB._build_chunk', 'is_async': False, 'signature': "(self, id: str, document: str, metadata: dict, score: float = 0.0, retrieval_type = 'vector') -> Chunk", 'occurrence': 1}, variant=2)


def test_function_snapshot__0008_chromadb_search() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ChromaDB.search', {'qualname': 'ChromaDB.search', 'is_async': False, 'signature': '(self, query: str, k: int = 4, **kwargs: Any) -> List[Chunk]', 'occurrence': 1})


def test_behavior_positive_1__0008_chromadb_search() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ChromaDB.search', 'is_async': False, 'signature': '(self, query: str, k: int = 4, **kwargs: Any) -> List[Chunk]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0008_chromadb_search() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ChromaDB.search', 'is_async': False, 'signature': '(self, query: str, k: int = 4, **kwargs: Any) -> List[Chunk]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0008_chromadb_search() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ChromaDB.search', 'is_async': False, 'signature': '(self, query: str, k: int = 4, **kwargs: Any) -> List[Chunk]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0008_chromadb_search() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ChromaDB.search', 'is_async': False, 'signature': '(self, query: str, k: int = 4, **kwargs: Any) -> List[Chunk]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0009_chromadb_knn_picture_search() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ChromaDB.knn_picture_search', {'qualname': 'ChromaDB.knn_picture_search', 'is_async': False, 'signature': '(self, query, k: int = 4, **kwargs: Any) -> List[Chunk]', 'occurrence': 1})


def test_behavior_positive_1__0009_chromadb_knn_picture_search() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ChromaDB.knn_picture_search', 'is_async': False, 'signature': '(self, query, k: int = 4, **kwargs: Any) -> List[Chunk]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0009_chromadb_knn_picture_search() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ChromaDB.knn_picture_search', 'is_async': False, 'signature': '(self, query, k: int = 4, **kwargs: Any) -> List[Chunk]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0009_chromadb_knn_picture_search() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ChromaDB.knn_picture_search', 'is_async': False, 'signature': '(self, query, k: int = 4, **kwargs: Any) -> List[Chunk]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0009_chromadb_knn_picture_search() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ChromaDB.knn_picture_search', 'is_async': False, 'signature': '(self, query, k: int = 4, **kwargs: Any) -> List[Chunk]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0010_chromadb_delete_doc() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ChromaDB.delete_doc', {'qualname': 'ChromaDB.delete_doc', 'is_async': False, 'signature': '(self, kb_id, doc_id) -> None', 'occurrence': 1})


def test_behavior_positive_1__0010_chromadb_delete_doc() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ChromaDB.delete_doc', 'is_async': False, 'signature': '(self, kb_id, doc_id) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0010_chromadb_delete_doc() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ChromaDB.delete_doc', 'is_async': False, 'signature': '(self, kb_id, doc_id) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0010_chromadb_delete_doc() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ChromaDB.delete_doc', 'is_async': False, 'signature': '(self, kb_id, doc_id) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0010_chromadb_delete_doc() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ChromaDB.delete_doc', 'is_async': False, 'signature': '(self, kb_id, doc_id) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0011_chromadb_delete_kb() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ChromaDB.delete_kb', {'qualname': 'ChromaDB.delete_kb', 'is_async': False, 'signature': '(self, kb_id: str) -> None', 'occurrence': 1})


def test_behavior_positive_1__0011_chromadb_delete_kb() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ChromaDB.delete_kb', 'is_async': False, 'signature': '(self, kb_id: str) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0011_chromadb_delete_kb() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ChromaDB.delete_kb', 'is_async': False, 'signature': '(self, kb_id: str) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0011_chromadb_delete_kb() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ChromaDB.delete_kb', 'is_async': False, 'signature': '(self, kb_id: str) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0011_chromadb_delete_kb() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ChromaDB.delete_kb', 'is_async': False, 'signature': '(self, kb_id: str) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0012_chromadb_index_snapshot() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ChromaDB.index_snapshot', {'qualname': 'ChromaDB.index_snapshot', 'is_async': False, 'signature': '(self, kb_id, doc_ids, fields)', 'occurrence': 1})


def test_behavior_positive_1__0012_chromadb_index_snapshot() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ChromaDB.index_snapshot', 'is_async': False, 'signature': '(self, kb_id, doc_ids, fields)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0012_chromadb_index_snapshot() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ChromaDB.index_snapshot', 'is_async': False, 'signature': '(self, kb_id, doc_ids, fields)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0012_chromadb_index_snapshot() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ChromaDB.index_snapshot', 'is_async': False, 'signature': '(self, kb_id, doc_ids, fields)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0012_chromadb_index_snapshot() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ChromaDB.index_snapshot', 'is_async': False, 'signature': '(self, kb_id, doc_ids, fields)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0013_chromadb_get_all_doc_ids() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ChromaDB.get_all_doc_ids', {'qualname': 'ChromaDB.get_all_doc_ids', 'is_async': False, 'signature': '(self, kb_id: str) -> List[str]', 'occurrence': 1})


def test_behavior_positive_1__0013_chromadb_get_all_doc_ids() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ChromaDB.get_all_doc_ids', 'is_async': False, 'signature': '(self, kb_id: str) -> List[str]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0013_chromadb_get_all_doc_ids() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ChromaDB.get_all_doc_ids', 'is_async': False, 'signature': '(self, kb_id: str) -> List[str]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0013_chromadb_get_all_doc_ids() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ChromaDB.get_all_doc_ids', 'is_async': False, 'signature': '(self, kb_id: str) -> List[str]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0013_chromadb_get_all_doc_ids() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ChromaDB.get_all_doc_ids', 'is_async': False, 'signature': '(self, kb_id: str) -> List[str]', 'occurrence': 1}, variant=2)
