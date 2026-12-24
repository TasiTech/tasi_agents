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

MODULE_PATH = "src.knowledge_base.embeddings.remote_reranker"
SOURCE_FILE = "src/knowledge_base/embeddings/remote_reranker.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['sigmoid', 'vector_score_worker', 'RemoteReranker']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'sigmoid', 'is_async': False, 'signature': '(score)', 'occurrence': 1}, {'qualname': 'vector_score_worker', 'is_async': False, 'signature': '(query, docs_list: List[Chunk], results, rerank_url, request_timeout)', 'occurrence': 1}, {'qualname': 'RemoteReranker.__init__', 'is_async': False, 'signature': '(self, rerank_url, rerank_model, request_timeout)', 'occurrence': 1}, {'qualname': 'RemoteReranker.rerank', 'is_async': False, 'signature': '(self, query, docs_list: List[Chunk]) -> List[Chunk]', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_sigmoid() -> None:
    assert_function_snapshot(SOURCE_FILE, 'sigmoid', {'qualname': 'sigmoid', 'is_async': False, 'signature': '(score)', 'occurrence': 1})


def test_behavior_positive_1__0001_sigmoid() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'sigmoid', 'is_async': False, 'signature': '(score)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_sigmoid() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'sigmoid', 'is_async': False, 'signature': '(score)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_sigmoid() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'sigmoid', 'is_async': False, 'signature': '(score)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_sigmoid() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'sigmoid', 'is_async': False, 'signature': '(score)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_vector_score_worker() -> None:
    assert_function_snapshot(SOURCE_FILE, 'vector_score_worker', {'qualname': 'vector_score_worker', 'is_async': False, 'signature': '(query, docs_list: List[Chunk], results, rerank_url, request_timeout)', 'occurrence': 1})


def test_behavior_positive_1__0002_vector_score_worker() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'vector_score_worker', 'is_async': False, 'signature': '(query, docs_list: List[Chunk], results, rerank_url, request_timeout)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_vector_score_worker() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'vector_score_worker', 'is_async': False, 'signature': '(query, docs_list: List[Chunk], results, rerank_url, request_timeout)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_vector_score_worker() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'vector_score_worker', 'is_async': False, 'signature': '(query, docs_list: List[Chunk], results, rerank_url, request_timeout)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_vector_score_worker() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'vector_score_worker', 'is_async': False, 'signature': '(query, docs_list: List[Chunk], results, rerank_url, request_timeout)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_remotereranker___init() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RemoteReranker.__init__', {'qualname': 'RemoteReranker.__init__', 'is_async': False, 'signature': '(self, rerank_url, rerank_model, request_timeout)', 'occurrence': 1})


def test_behavior_positive_1__0003_remotereranker___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RemoteReranker.__init__', 'is_async': False, 'signature': '(self, rerank_url, rerank_model, request_timeout)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_remotereranker___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RemoteReranker.__init__', 'is_async': False, 'signature': '(self, rerank_url, rerank_model, request_timeout)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_remotereranker___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RemoteReranker.__init__', 'is_async': False, 'signature': '(self, rerank_url, rerank_model, request_timeout)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_remotereranker___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RemoteReranker.__init__', 'is_async': False, 'signature': '(self, rerank_url, rerank_model, request_timeout)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_remotereranker_rerank() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RemoteReranker.rerank', {'qualname': 'RemoteReranker.rerank', 'is_async': False, 'signature': '(self, query, docs_list: List[Chunk]) -> List[Chunk]', 'occurrence': 1})


def test_behavior_positive_1__0004_remotereranker_rerank() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RemoteReranker.rerank', 'is_async': False, 'signature': '(self, query, docs_list: List[Chunk]) -> List[Chunk]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_remotereranker_rerank() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RemoteReranker.rerank', 'is_async': False, 'signature': '(self, query, docs_list: List[Chunk]) -> List[Chunk]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_remotereranker_rerank() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RemoteReranker.rerank', 'is_async': False, 'signature': '(self, query, docs_list: List[Chunk]) -> List[Chunk]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_remotereranker_rerank() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RemoteReranker.rerank', 'is_async': False, 'signature': '(self, query, docs_list: List[Chunk]) -> List[Chunk]', 'occurrence': 1}, variant=2)
