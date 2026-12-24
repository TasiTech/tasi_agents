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

MODULE_PATH = "src.knowledge_base.knowledge_databases.elastic_search_db"
SOURCE_FILE = "src/knowledge_base/knowledge_databases/elastic_search_db.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['_init_filter', 'IndexBuilder', 'BaseRetrieval', 'DenseVectorRetrieval', 'KeywordRetrieval', 'ElasticSearchDB']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': '_init_filter', 'is_async': False, 'signature': '(chunk_list: list)', 'occurrence': 1}, {'qualname': 'IndexBuilder.index', 'is_async': False, 'signature': '(self, dims_length: Union[int, None], text_vector_query_field: str, pic_vector_query_field: str, file_name_vector_field: str, similarity: Union[DistanceStrategy, None]) -> Dict', 'occurrence': 1}, {'qualname': 'BaseRetrieval.query', 'is_async': False, 'signature': '(self, query_vector: Union[List[float], None], query: Union[str, None], k: int, fetch_k: int, vector_query_field: Union[str, None], text_field: Union[str, None], filter: List[dict], similarity: Union[DistanceStrategy, None]) -> Dict', 'occurrence': 1}, {'qualname': 'DenseVectorRetrieval.query', 'is_async': False, 'signature': '(self, query_vector: Union[List[float], None], k: int, fetch_k: int, text_vector_query_field: Union[str, None], file_name_vector_field: Union[str, None], filter: List[dict]) -> Dict', 'occurrence': 1}, {'qualname': 'KeywordRetrieval.query', 'is_async': False, 'signature': '(self, query: Union[str, None], k: int, text_field: Union[str, None], filter: List[dict]) -> Dict', 'occurrence': 1}, {'qualname': 'ElasticSearchDB.__init__', 'is_async': False, 'signature': '(self, **kwargs)', 'occurrence': 1}, {'qualname': 'ElasticSearchDB._check_kb_inputs', 'is_async': False, 'signature': '(self, kb_id: str)', 'occurrence': 1}, {'qualname': 'ElasticSearchDB.get_all_doc_ids', 'is_async': False, 'signature': '(self, kb_id: str) -> List[str]', 'occurrence': 1}, {'qualname': 'ElasticSearchDB._create_index_if_not_exists', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1}, {'qualname': 'ElasticSearchDB._build_doc', 'is_async': False, 'signature': '(self, hit: Dict, retrieval_type) -> Chunk', 'occurrence': 1}, {'qualname': 'ElasticSearchDB._search', 'is_async': False, 'signature': '(self, query_body, fields, retrieval_type, ids) -> List[Chunk]', 'occurrence': 1}, {'qualname': 'ElasticSearchDB.add_texts', 'is_async': False, 'signature': '(self, kb_id, doc_id, chunks: List[Dict], callback = None) -> List[str]', 'occurrence': 1}, {'qualname': 'ElasticSearchDB.index_snapshot', 'is_async': False, 'signature': '(self, kb_id, doc_ids, fields)', 'occurrence': 1}, {'qualname': 'ElasticSearchDB.knn_picture_search', 'is_async': False, 'signature': '(self, query, k: int = 4, **kwargs: Any) -> List[Chunk]', 'occurrence': 1}, {'qualname': 'ElasticSearchDB.search', 'is_async': False, 'signature': '(self, query: str, k: int = 4, **kwargs: Any) -> List[Chunk]', 'occurrence': 1}, {'qualname': 'ElasticSearchDB.delete_doc', 'is_async': False, 'signature': '(self, kb_id, doc_id) -> None', 'occurrence': 1}, {'qualname': 'ElasticSearchDB.delete_kb', 'is_async': False, 'signature': '(self, kb_id: str) -> None', 'occurrence': 1}]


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


def test_function_snapshot__0002_indexbuilder_index() -> None:
    assert_function_snapshot(SOURCE_FILE, 'IndexBuilder.index', {'qualname': 'IndexBuilder.index', 'is_async': False, 'signature': '(self, dims_length: Union[int, None], text_vector_query_field: str, pic_vector_query_field: str, file_name_vector_field: str, similarity: Union[DistanceStrategy, None]) -> Dict', 'occurrence': 1})


def test_behavior_positive_1__0002_indexbuilder_index() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'IndexBuilder.index', 'is_async': False, 'signature': '(self, dims_length: Union[int, None], text_vector_query_field: str, pic_vector_query_field: str, file_name_vector_field: str, similarity: Union[DistanceStrategy, None]) -> Dict', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_indexbuilder_index() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'IndexBuilder.index', 'is_async': False, 'signature': '(self, dims_length: Union[int, None], text_vector_query_field: str, pic_vector_query_field: str, file_name_vector_field: str, similarity: Union[DistanceStrategy, None]) -> Dict', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_indexbuilder_index() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'IndexBuilder.index', 'is_async': False, 'signature': '(self, dims_length: Union[int, None], text_vector_query_field: str, pic_vector_query_field: str, file_name_vector_field: str, similarity: Union[DistanceStrategy, None]) -> Dict', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_indexbuilder_index() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'IndexBuilder.index', 'is_async': False, 'signature': '(self, dims_length: Union[int, None], text_vector_query_field: str, pic_vector_query_field: str, file_name_vector_field: str, similarity: Union[DistanceStrategy, None]) -> Dict', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_baseretrieval_query() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseRetrieval.query', {'qualname': 'BaseRetrieval.query', 'is_async': False, 'signature': '(self, query_vector: Union[List[float], None], query: Union[str, None], k: int, fetch_k: int, vector_query_field: Union[str, None], text_field: Union[str, None], filter: List[dict], similarity: Union[DistanceStrategy, None]) -> Dict', 'occurrence': 1})


def test_behavior_positive_1__0003_baseretrieval_query() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseRetrieval.query', 'is_async': False, 'signature': '(self, query_vector: Union[List[float], None], query: Union[str, None], k: int, fetch_k: int, vector_query_field: Union[str, None], text_field: Union[str, None], filter: List[dict], similarity: Union[DistanceStrategy, None]) -> Dict', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_baseretrieval_query() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseRetrieval.query', 'is_async': False, 'signature': '(self, query_vector: Union[List[float], None], query: Union[str, None], k: int, fetch_k: int, vector_query_field: Union[str, None], text_field: Union[str, None], filter: List[dict], similarity: Union[DistanceStrategy, None]) -> Dict', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_baseretrieval_query() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseRetrieval.query', 'is_async': False, 'signature': '(self, query_vector: Union[List[float], None], query: Union[str, None], k: int, fetch_k: int, vector_query_field: Union[str, None], text_field: Union[str, None], filter: List[dict], similarity: Union[DistanceStrategy, None]) -> Dict', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_baseretrieval_query() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseRetrieval.query', 'is_async': False, 'signature': '(self, query_vector: Union[List[float], None], query: Union[str, None], k: int, fetch_k: int, vector_query_field: Union[str, None], text_field: Union[str, None], filter: List[dict], similarity: Union[DistanceStrategy, None]) -> Dict', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_densevectorretrieval_query() -> None:
    assert_function_snapshot(SOURCE_FILE, 'DenseVectorRetrieval.query', {'qualname': 'DenseVectorRetrieval.query', 'is_async': False, 'signature': '(self, query_vector: Union[List[float], None], k: int, fetch_k: int, text_vector_query_field: Union[str, None], file_name_vector_field: Union[str, None], filter: List[dict]) -> Dict', 'occurrence': 1})


def test_behavior_positive_1__0004_densevectorretrieval_query() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DenseVectorRetrieval.query', 'is_async': False, 'signature': '(self, query_vector: Union[List[float], None], k: int, fetch_k: int, text_vector_query_field: Union[str, None], file_name_vector_field: Union[str, None], filter: List[dict]) -> Dict', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_densevectorretrieval_query() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DenseVectorRetrieval.query', 'is_async': False, 'signature': '(self, query_vector: Union[List[float], None], k: int, fetch_k: int, text_vector_query_field: Union[str, None], file_name_vector_field: Union[str, None], filter: List[dict]) -> Dict', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_densevectorretrieval_query() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DenseVectorRetrieval.query', 'is_async': False, 'signature': '(self, query_vector: Union[List[float], None], k: int, fetch_k: int, text_vector_query_field: Union[str, None], file_name_vector_field: Union[str, None], filter: List[dict]) -> Dict', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_densevectorretrieval_query() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DenseVectorRetrieval.query', 'is_async': False, 'signature': '(self, query_vector: Union[List[float], None], k: int, fetch_k: int, text_vector_query_field: Union[str, None], file_name_vector_field: Union[str, None], filter: List[dict]) -> Dict', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_keywordretrieval_query() -> None:
    assert_function_snapshot(SOURCE_FILE, 'KeywordRetrieval.query', {'qualname': 'KeywordRetrieval.query', 'is_async': False, 'signature': '(self, query: Union[str, None], k: int, text_field: Union[str, None], filter: List[dict]) -> Dict', 'occurrence': 1})


def test_behavior_positive_1__0005_keywordretrieval_query() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'KeywordRetrieval.query', 'is_async': False, 'signature': '(self, query: Union[str, None], k: int, text_field: Union[str, None], filter: List[dict]) -> Dict', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_keywordretrieval_query() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'KeywordRetrieval.query', 'is_async': False, 'signature': '(self, query: Union[str, None], k: int, text_field: Union[str, None], filter: List[dict]) -> Dict', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_keywordretrieval_query() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'KeywordRetrieval.query', 'is_async': False, 'signature': '(self, query: Union[str, None], k: int, text_field: Union[str, None], filter: List[dict]) -> Dict', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_keywordretrieval_query() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'KeywordRetrieval.query', 'is_async': False, 'signature': '(self, query: Union[str, None], k: int, text_field: Union[str, None], filter: List[dict]) -> Dict', 'occurrence': 1}, variant=2)


def test_function_snapshot__0006_elasticsearchdb___init() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ElasticSearchDB.__init__', {'qualname': 'ElasticSearchDB.__init__', 'is_async': False, 'signature': '(self, **kwargs)', 'occurrence': 1})


def test_behavior_positive_1__0006_elasticsearchdb___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ElasticSearchDB.__init__', 'is_async': False, 'signature': '(self, **kwargs)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0006_elasticsearchdb___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ElasticSearchDB.__init__', 'is_async': False, 'signature': '(self, **kwargs)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0006_elasticsearchdb___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ElasticSearchDB.__init__', 'is_async': False, 'signature': '(self, **kwargs)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0006_elasticsearchdb___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ElasticSearchDB.__init__', 'is_async': False, 'signature': '(self, **kwargs)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0007_elasticsearchdb__check_kb_inputs() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ElasticSearchDB._check_kb_inputs', {'qualname': 'ElasticSearchDB._check_kb_inputs', 'is_async': False, 'signature': '(self, kb_id: str)', 'occurrence': 1})


def test_behavior_positive_1__0007_elasticsearchdb__check_kb_inputs() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ElasticSearchDB._check_kb_inputs', 'is_async': False, 'signature': '(self, kb_id: str)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0007_elasticsearchdb__check_kb_inputs() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ElasticSearchDB._check_kb_inputs', 'is_async': False, 'signature': '(self, kb_id: str)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0007_elasticsearchdb__check_kb_inputs() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ElasticSearchDB._check_kb_inputs', 'is_async': False, 'signature': '(self, kb_id: str)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0007_elasticsearchdb__check_kb_inputs() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ElasticSearchDB._check_kb_inputs', 'is_async': False, 'signature': '(self, kb_id: str)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0008_elasticsearchdb_get_all_doc_ids() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ElasticSearchDB.get_all_doc_ids', {'qualname': 'ElasticSearchDB.get_all_doc_ids', 'is_async': False, 'signature': '(self, kb_id: str) -> List[str]', 'occurrence': 1})


def test_behavior_positive_1__0008_elasticsearchdb_get_all_doc_ids() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ElasticSearchDB.get_all_doc_ids', 'is_async': False, 'signature': '(self, kb_id: str) -> List[str]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0008_elasticsearchdb_get_all_doc_ids() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ElasticSearchDB.get_all_doc_ids', 'is_async': False, 'signature': '(self, kb_id: str) -> List[str]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0008_elasticsearchdb_get_all_doc_ids() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ElasticSearchDB.get_all_doc_ids', 'is_async': False, 'signature': '(self, kb_id: str) -> List[str]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0008_elasticsearchdb_get_all_doc_ids() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ElasticSearchDB.get_all_doc_ids', 'is_async': False, 'signature': '(self, kb_id: str) -> List[str]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0009_elasticsearchdb__create_index_if_not_exists() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ElasticSearchDB._create_index_if_not_exists', {'qualname': 'ElasticSearchDB._create_index_if_not_exists', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1})


def test_behavior_positive_1__0009_elasticsearchdb__create_index_if_not_exists() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ElasticSearchDB._create_index_if_not_exists', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0009_elasticsearchdb__create_index_if_not_exists() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ElasticSearchDB._create_index_if_not_exists', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0009_elasticsearchdb__create_index_if_not_exists() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ElasticSearchDB._create_index_if_not_exists', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0009_elasticsearchdb__create_index_if_not_exists() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ElasticSearchDB._create_index_if_not_exists', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0010_elasticsearchdb__build_doc() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ElasticSearchDB._build_doc', {'qualname': 'ElasticSearchDB._build_doc', 'is_async': False, 'signature': '(self, hit: Dict, retrieval_type) -> Chunk', 'occurrence': 1})


def test_behavior_positive_1__0010_elasticsearchdb__build_doc() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ElasticSearchDB._build_doc', 'is_async': False, 'signature': '(self, hit: Dict, retrieval_type) -> Chunk', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0010_elasticsearchdb__build_doc() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ElasticSearchDB._build_doc', 'is_async': False, 'signature': '(self, hit: Dict, retrieval_type) -> Chunk', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0010_elasticsearchdb__build_doc() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ElasticSearchDB._build_doc', 'is_async': False, 'signature': '(self, hit: Dict, retrieval_type) -> Chunk', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0010_elasticsearchdb__build_doc() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ElasticSearchDB._build_doc', 'is_async': False, 'signature': '(self, hit: Dict, retrieval_type) -> Chunk', 'occurrence': 1}, variant=2)


def test_function_snapshot__0011_elasticsearchdb__search() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ElasticSearchDB._search', {'qualname': 'ElasticSearchDB._search', 'is_async': False, 'signature': '(self, query_body, fields, retrieval_type, ids) -> List[Chunk]', 'occurrence': 1})


def test_behavior_positive_1__0011_elasticsearchdb__search() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ElasticSearchDB._search', 'is_async': False, 'signature': '(self, query_body, fields, retrieval_type, ids) -> List[Chunk]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0011_elasticsearchdb__search() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ElasticSearchDB._search', 'is_async': False, 'signature': '(self, query_body, fields, retrieval_type, ids) -> List[Chunk]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0011_elasticsearchdb__search() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ElasticSearchDB._search', 'is_async': False, 'signature': '(self, query_body, fields, retrieval_type, ids) -> List[Chunk]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0011_elasticsearchdb__search() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ElasticSearchDB._search', 'is_async': False, 'signature': '(self, query_body, fields, retrieval_type, ids) -> List[Chunk]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0012_elasticsearchdb_add_texts() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ElasticSearchDB.add_texts', {'qualname': 'ElasticSearchDB.add_texts', 'is_async': False, 'signature': '(self, kb_id, doc_id, chunks: List[Dict], callback = None) -> List[str]', 'occurrence': 1})


def test_behavior_positive_1__0012_elasticsearchdb_add_texts() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ElasticSearchDB.add_texts', 'is_async': False, 'signature': '(self, kb_id, doc_id, chunks: List[Dict], callback = None) -> List[str]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0012_elasticsearchdb_add_texts() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ElasticSearchDB.add_texts', 'is_async': False, 'signature': '(self, kb_id, doc_id, chunks: List[Dict], callback = None) -> List[str]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0012_elasticsearchdb_add_texts() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ElasticSearchDB.add_texts', 'is_async': False, 'signature': '(self, kb_id, doc_id, chunks: List[Dict], callback = None) -> List[str]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0012_elasticsearchdb_add_texts() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ElasticSearchDB.add_texts', 'is_async': False, 'signature': '(self, kb_id, doc_id, chunks: List[Dict], callback = None) -> List[str]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0013_elasticsearchdb_index_snapshot() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ElasticSearchDB.index_snapshot', {'qualname': 'ElasticSearchDB.index_snapshot', 'is_async': False, 'signature': '(self, kb_id, doc_ids, fields)', 'occurrence': 1})


def test_behavior_positive_1__0013_elasticsearchdb_index_snapshot() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ElasticSearchDB.index_snapshot', 'is_async': False, 'signature': '(self, kb_id, doc_ids, fields)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0013_elasticsearchdb_index_snapshot() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ElasticSearchDB.index_snapshot', 'is_async': False, 'signature': '(self, kb_id, doc_ids, fields)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0013_elasticsearchdb_index_snapshot() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ElasticSearchDB.index_snapshot', 'is_async': False, 'signature': '(self, kb_id, doc_ids, fields)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0013_elasticsearchdb_index_snapshot() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ElasticSearchDB.index_snapshot', 'is_async': False, 'signature': '(self, kb_id, doc_ids, fields)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0014_elasticsearchdb_knn_picture_search() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ElasticSearchDB.knn_picture_search', {'qualname': 'ElasticSearchDB.knn_picture_search', 'is_async': False, 'signature': '(self, query, k: int = 4, **kwargs: Any) -> List[Chunk]', 'occurrence': 1})


def test_behavior_positive_1__0014_elasticsearchdb_knn_picture_search() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ElasticSearchDB.knn_picture_search', 'is_async': False, 'signature': '(self, query, k: int = 4, **kwargs: Any) -> List[Chunk]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0014_elasticsearchdb_knn_picture_search() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ElasticSearchDB.knn_picture_search', 'is_async': False, 'signature': '(self, query, k: int = 4, **kwargs: Any) -> List[Chunk]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0014_elasticsearchdb_knn_picture_search() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ElasticSearchDB.knn_picture_search', 'is_async': False, 'signature': '(self, query, k: int = 4, **kwargs: Any) -> List[Chunk]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0014_elasticsearchdb_knn_picture_search() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ElasticSearchDB.knn_picture_search', 'is_async': False, 'signature': '(self, query, k: int = 4, **kwargs: Any) -> List[Chunk]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0015_elasticsearchdb_search() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ElasticSearchDB.search', {'qualname': 'ElasticSearchDB.search', 'is_async': False, 'signature': '(self, query: str, k: int = 4, **kwargs: Any) -> List[Chunk]', 'occurrence': 1})


def test_behavior_positive_1__0015_elasticsearchdb_search() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ElasticSearchDB.search', 'is_async': False, 'signature': '(self, query: str, k: int = 4, **kwargs: Any) -> List[Chunk]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0015_elasticsearchdb_search() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ElasticSearchDB.search', 'is_async': False, 'signature': '(self, query: str, k: int = 4, **kwargs: Any) -> List[Chunk]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0015_elasticsearchdb_search() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ElasticSearchDB.search', 'is_async': False, 'signature': '(self, query: str, k: int = 4, **kwargs: Any) -> List[Chunk]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0015_elasticsearchdb_search() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ElasticSearchDB.search', 'is_async': False, 'signature': '(self, query: str, k: int = 4, **kwargs: Any) -> List[Chunk]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0016_elasticsearchdb_delete_doc() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ElasticSearchDB.delete_doc', {'qualname': 'ElasticSearchDB.delete_doc', 'is_async': False, 'signature': '(self, kb_id, doc_id) -> None', 'occurrence': 1})


def test_behavior_positive_1__0016_elasticsearchdb_delete_doc() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ElasticSearchDB.delete_doc', 'is_async': False, 'signature': '(self, kb_id, doc_id) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0016_elasticsearchdb_delete_doc() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ElasticSearchDB.delete_doc', 'is_async': False, 'signature': '(self, kb_id, doc_id) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0016_elasticsearchdb_delete_doc() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ElasticSearchDB.delete_doc', 'is_async': False, 'signature': '(self, kb_id, doc_id) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0016_elasticsearchdb_delete_doc() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ElasticSearchDB.delete_doc', 'is_async': False, 'signature': '(self, kb_id, doc_id) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0017_elasticsearchdb_delete_kb() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ElasticSearchDB.delete_kb', {'qualname': 'ElasticSearchDB.delete_kb', 'is_async': False, 'signature': '(self, kb_id: str) -> None', 'occurrence': 1})


def test_behavior_positive_1__0017_elasticsearchdb_delete_kb() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ElasticSearchDB.delete_kb', 'is_async': False, 'signature': '(self, kb_id: str) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0017_elasticsearchdb_delete_kb() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ElasticSearchDB.delete_kb', 'is_async': False, 'signature': '(self, kb_id: str) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0017_elasticsearchdb_delete_kb() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ElasticSearchDB.delete_kb', 'is_async': False, 'signature': '(self, kb_id: str) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0017_elasticsearchdb_delete_kb() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ElasticSearchDB.delete_kb', 'is_async': False, 'signature': '(self, kb_id: str) -> None', 'occurrence': 1}, variant=2)
