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

MODULE_PATH = "src.knowledge_base.knowledge_databases.base_db"
SOURCE_FILE = "src/knowledge_base/knowledge_databases/base_db.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['DistanceStrategy', 'BaseDB']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'BaseDB.__init__', 'is_async': False, 'signature': '(self, **kwargs)', 'occurrence': 1}, {'qualname': 'BaseDB._init_embedding', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1}, {'qualname': 'BaseDB._set_embedding_dims_length', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1}, {'qualname': 'BaseDB._init_reranker', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1}, {'qualname': 'BaseDB._rerank_reference', 'is_async': False, 'signature': '(self, query, chunk_list)', 'occurrence': 1}, {'qualname': 'BaseDB._log_search_metrics', 'is_async': False, 'signature': '(self, *, kb_id: str, query: str, retrieval_type: str, search_method: str, k: int, hit_count: int, elapsed_seconds: float) -> None', 'occurrence': 1}, {'qualname': 'BaseDB.add_texts', 'is_async': False, 'signature': '(self, kb_id, doc_id, chunks: List[Dict], callback = None) -> List[str]', 'occurrence': 1}, {'qualname': 'BaseDB.search', 'is_async': False, 'signature': '(self, query: str, k: int = 4, **kwargs: Any) -> List[Chunk]', 'occurrence': 1}, {'qualname': 'BaseDB.delete', 'is_async': False, 'signature': '(self, ids: Optional[List[str]] = None, **kwargs: Any) -> Optional[bool]', 'occurrence': 1}, {'qualname': 'BaseDB.get_all_doc_ids', 'is_async': False, 'signature': '(self, kb_id: str) -> List[str]', 'occurrence': 1}, {'qualname': 'BaseDB._filter_reference_list', 'is_async': False, 'signature': '(self, chunk_list, top_k, retrieval_threshold)', 'occurrence': 1}, {'qualname': 'BaseDB._filter_expired_chunks', 'is_async': False, 'signature': '(self, chunk_list)', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_basedb___init() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseDB.__init__', {'qualname': 'BaseDB.__init__', 'is_async': False, 'signature': '(self, **kwargs)', 'occurrence': 1})


def test_behavior_positive_1__0001_basedb___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseDB.__init__', 'is_async': False, 'signature': '(self, **kwargs)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_basedb___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseDB.__init__', 'is_async': False, 'signature': '(self, **kwargs)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_basedb___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseDB.__init__', 'is_async': False, 'signature': '(self, **kwargs)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_basedb___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseDB.__init__', 'is_async': False, 'signature': '(self, **kwargs)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_basedb__init_embedding() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseDB._init_embedding', {'qualname': 'BaseDB._init_embedding', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1})


def test_behavior_positive_1__0002_basedb__init_embedding() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseDB._init_embedding', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_basedb__init_embedding() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseDB._init_embedding', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_basedb__init_embedding() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseDB._init_embedding', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_basedb__init_embedding() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseDB._init_embedding', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_basedb__set_embedding_dims_length() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseDB._set_embedding_dims_length', {'qualname': 'BaseDB._set_embedding_dims_length', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1})


def test_behavior_positive_1__0003_basedb__set_embedding_dims_length() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseDB._set_embedding_dims_length', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_basedb__set_embedding_dims_length() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseDB._set_embedding_dims_length', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_basedb__set_embedding_dims_length() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseDB._set_embedding_dims_length', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_basedb__set_embedding_dims_length() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseDB._set_embedding_dims_length', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_basedb__init_reranker() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseDB._init_reranker', {'qualname': 'BaseDB._init_reranker', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1})


def test_behavior_positive_1__0004_basedb__init_reranker() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseDB._init_reranker', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_basedb__init_reranker() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseDB._init_reranker', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_basedb__init_reranker() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseDB._init_reranker', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_basedb__init_reranker() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseDB._init_reranker', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_basedb__rerank_reference() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseDB._rerank_reference', {'qualname': 'BaseDB._rerank_reference', 'is_async': False, 'signature': '(self, query, chunk_list)', 'occurrence': 1})


def test_behavior_positive_1__0005_basedb__rerank_reference() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseDB._rerank_reference', 'is_async': False, 'signature': '(self, query, chunk_list)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_basedb__rerank_reference() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseDB._rerank_reference', 'is_async': False, 'signature': '(self, query, chunk_list)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_basedb__rerank_reference() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseDB._rerank_reference', 'is_async': False, 'signature': '(self, query, chunk_list)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_basedb__rerank_reference() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseDB._rerank_reference', 'is_async': False, 'signature': '(self, query, chunk_list)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0006_basedb__log_search_metrics() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseDB._log_search_metrics', {'qualname': 'BaseDB._log_search_metrics', 'is_async': False, 'signature': '(self, *, kb_id: str, query: str, retrieval_type: str, search_method: str, k: int, hit_count: int, elapsed_seconds: float) -> None', 'occurrence': 1})


def test_behavior_positive_1__0006_basedb__log_search_metrics() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseDB._log_search_metrics', 'is_async': False, 'signature': '(self, *, kb_id: str, query: str, retrieval_type: str, search_method: str, k: int, hit_count: int, elapsed_seconds: float) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0006_basedb__log_search_metrics() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseDB._log_search_metrics', 'is_async': False, 'signature': '(self, *, kb_id: str, query: str, retrieval_type: str, search_method: str, k: int, hit_count: int, elapsed_seconds: float) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0006_basedb__log_search_metrics() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseDB._log_search_metrics', 'is_async': False, 'signature': '(self, *, kb_id: str, query: str, retrieval_type: str, search_method: str, k: int, hit_count: int, elapsed_seconds: float) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0006_basedb__log_search_metrics() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseDB._log_search_metrics', 'is_async': False, 'signature': '(self, *, kb_id: str, query: str, retrieval_type: str, search_method: str, k: int, hit_count: int, elapsed_seconds: float) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0007_basedb_add_texts() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseDB.add_texts', {'qualname': 'BaseDB.add_texts', 'is_async': False, 'signature': '(self, kb_id, doc_id, chunks: List[Dict], callback = None) -> List[str]', 'occurrence': 1})


def test_behavior_positive_1__0007_basedb_add_texts() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseDB.add_texts', 'is_async': False, 'signature': '(self, kb_id, doc_id, chunks: List[Dict], callback = None) -> List[str]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0007_basedb_add_texts() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseDB.add_texts', 'is_async': False, 'signature': '(self, kb_id, doc_id, chunks: List[Dict], callback = None) -> List[str]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0007_basedb_add_texts() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseDB.add_texts', 'is_async': False, 'signature': '(self, kb_id, doc_id, chunks: List[Dict], callback = None) -> List[str]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0007_basedb_add_texts() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseDB.add_texts', 'is_async': False, 'signature': '(self, kb_id, doc_id, chunks: List[Dict], callback = None) -> List[str]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0008_basedb_search() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseDB.search', {'qualname': 'BaseDB.search', 'is_async': False, 'signature': '(self, query: str, k: int = 4, **kwargs: Any) -> List[Chunk]', 'occurrence': 1})


def test_behavior_positive_1__0008_basedb_search() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseDB.search', 'is_async': False, 'signature': '(self, query: str, k: int = 4, **kwargs: Any) -> List[Chunk]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0008_basedb_search() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseDB.search', 'is_async': False, 'signature': '(self, query: str, k: int = 4, **kwargs: Any) -> List[Chunk]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0008_basedb_search() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseDB.search', 'is_async': False, 'signature': '(self, query: str, k: int = 4, **kwargs: Any) -> List[Chunk]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0008_basedb_search() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseDB.search', 'is_async': False, 'signature': '(self, query: str, k: int = 4, **kwargs: Any) -> List[Chunk]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0009_basedb_delete() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseDB.delete', {'qualname': 'BaseDB.delete', 'is_async': False, 'signature': '(self, ids: Optional[List[str]] = None, **kwargs: Any) -> Optional[bool]', 'occurrence': 1})


def test_behavior_positive_1__0009_basedb_delete() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseDB.delete', 'is_async': False, 'signature': '(self, ids: Optional[List[str]] = None, **kwargs: Any) -> Optional[bool]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0009_basedb_delete() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseDB.delete', 'is_async': False, 'signature': '(self, ids: Optional[List[str]] = None, **kwargs: Any) -> Optional[bool]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0009_basedb_delete() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseDB.delete', 'is_async': False, 'signature': '(self, ids: Optional[List[str]] = None, **kwargs: Any) -> Optional[bool]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0009_basedb_delete() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseDB.delete', 'is_async': False, 'signature': '(self, ids: Optional[List[str]] = None, **kwargs: Any) -> Optional[bool]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0010_basedb_get_all_doc_ids() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseDB.get_all_doc_ids', {'qualname': 'BaseDB.get_all_doc_ids', 'is_async': False, 'signature': '(self, kb_id: str) -> List[str]', 'occurrence': 1})


def test_behavior_positive_1__0010_basedb_get_all_doc_ids() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseDB.get_all_doc_ids', 'is_async': False, 'signature': '(self, kb_id: str) -> List[str]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0010_basedb_get_all_doc_ids() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseDB.get_all_doc_ids', 'is_async': False, 'signature': '(self, kb_id: str) -> List[str]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0010_basedb_get_all_doc_ids() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseDB.get_all_doc_ids', 'is_async': False, 'signature': '(self, kb_id: str) -> List[str]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0010_basedb_get_all_doc_ids() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseDB.get_all_doc_ids', 'is_async': False, 'signature': '(self, kb_id: str) -> List[str]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0011_basedb__filter_reference_list() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseDB._filter_reference_list', {'qualname': 'BaseDB._filter_reference_list', 'is_async': False, 'signature': '(self, chunk_list, top_k, retrieval_threshold)', 'occurrence': 1})


def test_behavior_positive_1__0011_basedb__filter_reference_list() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseDB._filter_reference_list', 'is_async': False, 'signature': '(self, chunk_list, top_k, retrieval_threshold)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0011_basedb__filter_reference_list() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseDB._filter_reference_list', 'is_async': False, 'signature': '(self, chunk_list, top_k, retrieval_threshold)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0011_basedb__filter_reference_list() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseDB._filter_reference_list', 'is_async': False, 'signature': '(self, chunk_list, top_k, retrieval_threshold)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0011_basedb__filter_reference_list() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseDB._filter_reference_list', 'is_async': False, 'signature': '(self, chunk_list, top_k, retrieval_threshold)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0012_basedb__filter_expired_chunks() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseDB._filter_expired_chunks', {'qualname': 'BaseDB._filter_expired_chunks', 'is_async': False, 'signature': '(self, chunk_list)', 'occurrence': 1})


def test_behavior_positive_1__0012_basedb__filter_expired_chunks() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseDB._filter_expired_chunks', 'is_async': False, 'signature': '(self, chunk_list)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0012_basedb__filter_expired_chunks() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseDB._filter_expired_chunks', 'is_async': False, 'signature': '(self, chunk_list)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0012_basedb__filter_expired_chunks() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseDB._filter_expired_chunks', 'is_async': False, 'signature': '(self, chunk_list)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0012_basedb__filter_expired_chunks() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseDB._filter_expired_chunks', 'is_async': False, 'signature': '(self, chunk_list)', 'occurrence': 1}, variant=2)
