from pathlib import Path

import pytest

from src.knowledge_base.kb_defs import Chunk
from src.knowledge_base.knowledge_databases.faiss_db import FaissDB
from src.common import RETRIEVAL_TYPE_HYBRID, RETRIEVAL_TYPE_KEYWORD, RETRIEVAL_TYPE_VECTOR, g_config


faiss = pytest.importorskip("faiss")


class DummyEmbedding:
    def embed_documents(self, texts):
        return [self.embed_query(text) for text in texts]

    def embed_query(self, text):
        value = text.lower()
        return [
            2.0 if "apple" in value else 0.0,
            2.0 if "banana" in value else 0.0,
            1.0 if "fruit" in value else 0.0,
            float(len(value) % 7) / 10.0,
        ]


class DummyImageEmbedding:
    def embed_images(self, images):
        return [[1.0, 0.0, 0.0] for _ in images]


def build_chunk(content, filename):
    return Chunk(
        content=content,
        metadata={
            "filename": filename,
            "images": [],
        },
    )


def build_db(tmp_path: Path) -> FaissDB:
    db = FaissDB(persist_directory=str(tmp_path / "faiss_kb"))
    db._embedding = DummyEmbedding()
    db._dims_length = 4
    db._reranker = None
    return db


def test_hybrid_keeps_keyword_results_when_vector_service_fails(tmp_path):
    db = build_db(tmp_path)
    db.add_texts(kb_id="kb_test", doc_id="doc_1", chunks=[build_chunk("天龙山石窟位于太原。", "天龙山.md")])
    db.add_texts(kb_id="kb_test", doc_id="doc_2", chunks=[build_chunk("天龙山其他资料。", "其他.md")])

    class DeniedEmbedding:
        def embed_query(self, query):
            raise RuntimeError("HTTP 403: IP access denied by API-Key restriction")

    db._embedding = DeniedEmbedding()
    hits, length = db.search("介绍一下天龙山", k=3, kb_id="kb_test", doc_ids=["doc_1"], retrieval_type=RETRIEVAL_TYPE_HYBRID, retrieval_threshold=0.1)
    assert len(hits) == 1
    assert length > 0
    assert hits[0]["metadata"]["kn_doc_id"] == "doc_1"
    assert hits[0]["metadata"]["retrieval_type"] == RETRIEVAL_TYPE_KEYWORD
    assert hits[0]["metadata"]["retrieval_fallback"] == "keyword"

    with pytest.raises(RuntimeError, match="403"):
        db.search("天龙山", kb_id="kb_test", retrieval_type=RETRIEVAL_TYPE_VECTOR)


def test_keyword_retrieval_does_not_call_vector_service(tmp_path):
    db = build_db(tmp_path)
    db.add_texts(kb_id="kb_test", doc_id="doc_1", chunks=[build_chunk("天龙山石窟位于太原。", "天龙山.md")])

    class UnexpectedEmbedding:
        def embed_query(self, query):
            raise AssertionError("Keyword retrieval must not call embeddings")

    db._embedding = UnexpectedEmbedding()
    hits, _ = db.search("介绍一下天龙山", kb_id="kb_test", retrieval_type=RETRIEVAL_TYPE_KEYWORD)
    assert hits


def chunk_content(hit):
    return hit.content if hasattr(hit, "content") else hit.get("content", "")


def chunk_metadata(hit):
    return hit.metadata if hasattr(hit, "metadata") else hit.get("metadata", {})


def test_faiss_db_add_search_delete_and_snapshot(tmp_path):
    db = build_db(tmp_path)
    kb_id = "kb_test"

    db.add_texts(
        kb_id=kb_id,
        doc_id="doc_1",
        chunks=[
            build_chunk("apple fruit introduction", "apple_doc.md"),
            build_chunk("banana harvest notes", "banana_doc.md"),
        ],
        callback=None,
    )
    db.add_texts(
        kb_id=kb_id,
        doc_id="doc_2",
        chunks=[build_chunk("banana fruit guide", "banana_guide.md")],
        callback=None,
    )

    vector_hits, _ = db.search(
        query="apple",
        kb_id=kb_id,
        k=2,
        retrieval_type=RETRIEVAL_TYPE_VECTOR,
        retrieval_threshold=0.0,
    )
    assert vector_hits
    assert "apple" in chunk_content(vector_hits[0])

    keyword_hits, _ = db.search(
        query="banana guide",
        kb_id=kb_id,
        k=2,
        retrieval_type=RETRIEVAL_TYPE_KEYWORD,
        retrieval_threshold=0.0,
    )
    assert keyword_hits
    assert chunk_metadata(keyword_hits[0])["kn_doc_id"] == "doc_2"

    doc_ids = db.get_all_doc_ids(kb_id)
    assert doc_ids == ["doc_1", "doc_2"]

    snapshot = db.index_snapshot(["doc_1"], kb_id, ["filename", "kn_doc_id"])
    assert snapshot == [{"filename": "apple_doc.md", "kn_doc_id": "doc_1"}, {"filename": "banana_doc.md", "kn_doc_id": "doc_1"}]

    db.delete_doc(kb_id, "doc_1")
    remaining_doc_ids = db.get_all_doc_ids(kb_id)
    assert remaining_doc_ids == ["doc_2"]

    remaining_hits, _ = db.search(
        query="apple",
        kb_id=kb_id,
        k=2,
        retrieval_type=RETRIEVAL_TYPE_VECTOR,
        retrieval_threshold=0.0,
    )
    assert all(chunk_metadata(hit)["kn_doc_id"] == "doc_2" for hit in remaining_hits) or not remaining_hits


def test_faiss_db_uses_actual_image_vector_dim_for_new_index(tmp_path):
    db = build_db(tmp_path)
    db._image_embedding = DummyImageEmbedding()
    db._image_embedding_dim = 2048

    def fake_load_image_items(metadata):
        if not metadata.get("images"):
            return []
        return [{"data": b"image-bytes", "name": "sample.png"}]

    db._load_image_items_for_metadata = fake_load_image_items
    kb_id = "kb_image_dim"
    chunk = build_chunk("apple fruit with image", "apple_doc.md")
    chunk.metadata["images"] = ["sample.png"]

    db.add_texts(kb_id=kb_id, doc_id="doc_1", chunks=[chunk], callback=None)

    image_index = faiss.read_index(db._index_path(kb_id, "image"))
    assert image_index.d == 3
    assert db._image_embedding_dim == 3


def test_faiss_db_init_skips_remote_dimension_probe(monkeypatch, tmp_path):
    calls = []

    class InitOnlyEmbedding:
        def __init__(self, model_name, params):
            calls.append(("init", model_name, params))

        def embed_query(self, text):
            calls.append(("embed_query", text))
            raise AssertionError("FAISS init should not probe embedding dimensions remotely")

    import src.knowledge_base.knowledge_databases.base_db as base_db_module

    monkeypatch.setattr(base_db_module, "OpenAICompatibleEmbedding", InitOnlyEmbedding)
    monkeypatch.setitem(
        g_config,
        "embedding",
        {"model_name": "dummy-embedding", "params": {"base_url": "http://embedding.local"}},
    )
    monkeypatch.setitem(g_config, "image", {})
    monkeypatch.setitem(g_config, "rerank", {})

    db = FaissDB(persist_directory=str(tmp_path / "faiss_kb"))

    assert len(calls) == 1
    assert calls[0][0] == "init"
    assert db._dims_length is None


def test_faiss_db_search_resolves_text_dim_from_existing_index(tmp_path):
    persist_directory = str(tmp_path / "faiss_kb")
    kb_id = "kb_existing_index"
    db = FaissDB(persist_directory=persist_directory)
    db._embedding = DummyEmbedding()
    db._dims_length = 4
    db._reranker = None
    db.add_texts(kb_id=kb_id, doc_id="doc_1", chunks=[build_chunk("apple fruit introduction", "apple_doc.md")])

    reopened = FaissDB(persist_directory=persist_directory)
    reopened._embedding = DummyEmbedding()
    reopened._dims_length = None
    reopened._reranker = None

    hits, _ = reopened.search(
        query="apple",
        kb_id=kb_id,
        k=1,
        retrieval_type=RETRIEVAL_TYPE_VECTOR,
        retrieval_threshold=0.0,
    )

    assert reopened._dims_length == 4
    assert hits
    assert "apple" in chunk_content(hits[0])


def test_faiss_db_search_reuses_state_and_vector_record_caches(monkeypatch, tmp_path):
    persist_directory = str(tmp_path / "faiss_kb")
    kb_id = "kb_cache"
    db = FaissDB(persist_directory=persist_directory)
    db._embedding = DummyEmbedding()
    db._dims_length = 4
    db._reranker = None
    db.add_texts(
        kb_id=kb_id,
        doc_id="doc_1",
        chunks=[
            build_chunk("apple fruit introduction", "apple_doc.md"),
            build_chunk("banana fruit guide", "banana_guide.md"),
        ],
    )

    reopened = FaissDB(persist_directory=persist_directory)
    reopened._embedding = DummyEmbedding()
    reopened._dims_length = None
    reopened._reranker = None

    import src.knowledge_base.knowledge_databases.faiss_db as faiss_db_module

    original_pickle_load = faiss_db_module.pickle.load
    load_calls = []

    def counting_pickle_load(file_obj):
        load_calls.append(file_obj.name)
        return original_pickle_load(file_obj)

    record_checks = 0
    original_record_has_vector = reopened._record_has_vector

    def counting_record_has_vector(record, vector_key, dim):
        nonlocal record_checks
        record_checks += 1
        return original_record_has_vector(record, vector_key, dim)

    monkeypatch.setattr(faiss_db_module.pickle, "load", counting_pickle_load)
    monkeypatch.setattr(reopened, "_record_has_vector", counting_record_has_vector)

    first_hits, _ = reopened.search(
        query="apple",
        kb_id=kb_id,
        k=1,
        retrieval_type=RETRIEVAL_TYPE_VECTOR,
        retrieval_threshold=0.0,
    )
    first_record_checks = record_checks
    second_hits, _ = reopened.search(
        query="banana",
        kb_id=kb_id,
        k=1,
        retrieval_type=RETRIEVAL_TYPE_VECTOR,
        retrieval_threshold=0.0,
    )

    assert first_hits
    assert second_hits
    assert len(load_calls) == 1
    assert first_record_checks > 0
    assert record_checks == first_record_checks
