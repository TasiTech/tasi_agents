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

MODULE_PATH = "src.knowledge_base.embeddings.remote_embedding"
SOURCE_FILE = "src/knowledge_base/embeddings/remote_embedding.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['ebd_post_request', 'RemoteEmbedding']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'ebd_post_request', 'is_async': False, 'signature': '(texts: List[str], model_name: str, url, timeout)', 'occurrence': 1}, {'qualname': 'RemoteEmbedding.__init__', 'is_async': False, 'signature': '(self, **kargs)', 'occurrence': 1}, {'qualname': 'RemoteEmbedding.embed_query', 'is_async': False, 'signature': '(self, text: str) -> List[float]', 'occurrence': 1}, {'qualname': 'RemoteEmbedding.embed_documents', 'is_async': False, 'signature': '(self, texts: List[str]) -> List[List[float]]', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_ebd_post_request() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ebd_post_request', {'qualname': 'ebd_post_request', 'is_async': False, 'signature': '(texts: List[str], model_name: str, url, timeout)', 'occurrence': 1})


def test_behavior_positive_1__0001_ebd_post_request() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ebd_post_request', 'is_async': False, 'signature': '(texts: List[str], model_name: str, url, timeout)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_ebd_post_request() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ebd_post_request', 'is_async': False, 'signature': '(texts: List[str], model_name: str, url, timeout)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_ebd_post_request() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ebd_post_request', 'is_async': False, 'signature': '(texts: List[str], model_name: str, url, timeout)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_ebd_post_request() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ebd_post_request', 'is_async': False, 'signature': '(texts: List[str], model_name: str, url, timeout)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_remoteembedding___init() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RemoteEmbedding.__init__', {'qualname': 'RemoteEmbedding.__init__', 'is_async': False, 'signature': '(self, **kargs)', 'occurrence': 1})


def test_behavior_positive_1__0002_remoteembedding___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RemoteEmbedding.__init__', 'is_async': False, 'signature': '(self, **kargs)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_remoteembedding___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RemoteEmbedding.__init__', 'is_async': False, 'signature': '(self, **kargs)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_remoteembedding___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RemoteEmbedding.__init__', 'is_async': False, 'signature': '(self, **kargs)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_remoteembedding___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RemoteEmbedding.__init__', 'is_async': False, 'signature': '(self, **kargs)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_remoteembedding_embed_query() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RemoteEmbedding.embed_query', {'qualname': 'RemoteEmbedding.embed_query', 'is_async': False, 'signature': '(self, text: str) -> List[float]', 'occurrence': 1})


def test_behavior_positive_1__0003_remoteembedding_embed_query() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RemoteEmbedding.embed_query', 'is_async': False, 'signature': '(self, text: str) -> List[float]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_remoteembedding_embed_query() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RemoteEmbedding.embed_query', 'is_async': False, 'signature': '(self, text: str) -> List[float]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_remoteembedding_embed_query() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RemoteEmbedding.embed_query', 'is_async': False, 'signature': '(self, text: str) -> List[float]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_remoteembedding_embed_query() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RemoteEmbedding.embed_query', 'is_async': False, 'signature': '(self, text: str) -> List[float]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_remoteembedding_embed_documents() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RemoteEmbedding.embed_documents', {'qualname': 'RemoteEmbedding.embed_documents', 'is_async': False, 'signature': '(self, texts: List[str]) -> List[List[float]]', 'occurrence': 1})


def test_behavior_positive_1__0004_remoteembedding_embed_documents() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RemoteEmbedding.embed_documents', 'is_async': False, 'signature': '(self, texts: List[str]) -> List[List[float]]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_remoteembedding_embed_documents() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RemoteEmbedding.embed_documents', 'is_async': False, 'signature': '(self, texts: List[str]) -> List[List[float]]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_remoteembedding_embed_documents() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RemoteEmbedding.embed_documents', 'is_async': False, 'signature': '(self, texts: List[str]) -> List[List[float]]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_remoteembedding_embed_documents() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RemoteEmbedding.embed_documents', 'is_async': False, 'signature': '(self, texts: List[str]) -> List[List[float]]', 'occurrence': 1}, variant=2)
