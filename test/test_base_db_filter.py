from src.knowledge_base.kb_defs import Chunk
from src.knowledge_base.knowledge_databases.base_db import BaseDB


class DummyDB(BaseDB):
    def add_texts(self, kb_id, doc_id, chunks, callback=None):
        return []

    def search(self, query: str, k: int = 4, **kwargs):
        return []

    def get_all_doc_ids(self, kb_id):
        return []


def test_filter_reference_list_defaults_none_limits_and_thresholds():
    db = DummyDB()
    chunks = [
        Chunk(content="alpha", metadata={"score": 0.2}),
        Chunk(content="beta", metadata={"score": 0.1}),
    ]

    refs, doc_len = db._filter_reference_list(chunks, top_k=None, retrieval_threshold=None)

    assert [item["content"] for item in refs] == ["alpha", "beta"]
    assert doc_len == len("alpha") + len("beta")


def test_filter_reference_list_uses_positive_limit_and_numeric_threshold():
    db = DummyDB()
    chunks = [
        Chunk(content="alpha", metadata={"score": 0.2}),
        Chunk(content="beta", metadata={"score": 0.1}),
    ]

    refs, doc_len = db._filter_reference_list(chunks, top_k=1, retrieval_threshold=0.15)

    assert [item["content"] for item in refs] == ["alpha"]
    assert doc_len == len("alpha")
