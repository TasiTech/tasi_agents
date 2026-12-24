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

MODULE_PATH = "src.knowledge_base.embeddings.base_embedding"
SOURCE_FILE = "src/knowledge_base/embeddings/base_embedding.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['Embedding']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'Embedding.__init__', 'is_async': False, 'signature': '(self, **kargs)', 'occurrence': 1}, {'qualname': 'Embedding.embed_documents', 'is_async': False, 'signature': '(self, texts: List[str]) -> List[List[float]]', 'occurrence': 1}, {'qualname': 'Embedding.embed_query', 'is_async': False, 'signature': '(self, text: str) -> List[float]', 'occurrence': 1}, {'qualname': 'Embedding.aembed_documents', 'is_async': True, 'signature': '(self, texts: List[str]) -> List[List[float]]', 'occurrence': 1}, {'qualname': 'Embedding.aembed_query', 'is_async': True, 'signature': '(self, text: str) -> List[float]', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_embedding___init() -> None:
    assert_function_snapshot(SOURCE_FILE, 'Embedding.__init__', {'qualname': 'Embedding.__init__', 'is_async': False, 'signature': '(self, **kargs)', 'occurrence': 1})


def test_behavior_positive_1__0001_embedding___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Embedding.__init__', 'is_async': False, 'signature': '(self, **kargs)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_embedding___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Embedding.__init__', 'is_async': False, 'signature': '(self, **kargs)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_embedding___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Embedding.__init__', 'is_async': False, 'signature': '(self, **kargs)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_embedding___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Embedding.__init__', 'is_async': False, 'signature': '(self, **kargs)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_embedding_embed_documents() -> None:
    assert_function_snapshot(SOURCE_FILE, 'Embedding.embed_documents', {'qualname': 'Embedding.embed_documents', 'is_async': False, 'signature': '(self, texts: List[str]) -> List[List[float]]', 'occurrence': 1})


def test_behavior_positive_1__0002_embedding_embed_documents() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Embedding.embed_documents', 'is_async': False, 'signature': '(self, texts: List[str]) -> List[List[float]]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_embedding_embed_documents() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Embedding.embed_documents', 'is_async': False, 'signature': '(self, texts: List[str]) -> List[List[float]]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_embedding_embed_documents() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Embedding.embed_documents', 'is_async': False, 'signature': '(self, texts: List[str]) -> List[List[float]]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_embedding_embed_documents() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Embedding.embed_documents', 'is_async': False, 'signature': '(self, texts: List[str]) -> List[List[float]]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_embedding_embed_query() -> None:
    assert_function_snapshot(SOURCE_FILE, 'Embedding.embed_query', {'qualname': 'Embedding.embed_query', 'is_async': False, 'signature': '(self, text: str) -> List[float]', 'occurrence': 1})


def test_behavior_positive_1__0003_embedding_embed_query() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Embedding.embed_query', 'is_async': False, 'signature': '(self, text: str) -> List[float]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_embedding_embed_query() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Embedding.embed_query', 'is_async': False, 'signature': '(self, text: str) -> List[float]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_embedding_embed_query() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Embedding.embed_query', 'is_async': False, 'signature': '(self, text: str) -> List[float]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_embedding_embed_query() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Embedding.embed_query', 'is_async': False, 'signature': '(self, text: str) -> List[float]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_embedding_aembed_documents() -> None:
    assert_function_snapshot(SOURCE_FILE, 'Embedding.aembed_documents', {'qualname': 'Embedding.aembed_documents', 'is_async': True, 'signature': '(self, texts: List[str]) -> List[List[float]]', 'occurrence': 1})


def test_behavior_positive_1__0004_embedding_aembed_documents() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Embedding.aembed_documents', 'is_async': True, 'signature': '(self, texts: List[str]) -> List[List[float]]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_embedding_aembed_documents() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Embedding.aembed_documents', 'is_async': True, 'signature': '(self, texts: List[str]) -> List[List[float]]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_embedding_aembed_documents() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Embedding.aembed_documents', 'is_async': True, 'signature': '(self, texts: List[str]) -> List[List[float]]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_embedding_aembed_documents() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Embedding.aembed_documents', 'is_async': True, 'signature': '(self, texts: List[str]) -> List[List[float]]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_embedding_aembed_query() -> None:
    assert_function_snapshot(SOURCE_FILE, 'Embedding.aembed_query', {'qualname': 'Embedding.aembed_query', 'is_async': True, 'signature': '(self, text: str) -> List[float]', 'occurrence': 1})


def test_behavior_positive_1__0005_embedding_aembed_query() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Embedding.aembed_query', 'is_async': True, 'signature': '(self, text: str) -> List[float]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_embedding_aembed_query() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Embedding.aembed_query', 'is_async': True, 'signature': '(self, text: str) -> List[float]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_embedding_aembed_query() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Embedding.aembed_query', 'is_async': True, 'signature': '(self, text: str) -> List[float]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_embedding_aembed_query() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Embedding.aembed_query', 'is_async': True, 'signature': '(self, text: str) -> List[float]', 'occurrence': 1}, variant=2)
