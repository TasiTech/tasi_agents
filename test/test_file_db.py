import subprocess
from pathlib import Path

from src.knowledge_base.kb_defs import Chunk
from src.knowledge_base.knowledge_databases import base_db as base_db_module
from src.knowledge_base.knowledge_databases.file_db import FileDB
from src.common import RETRIEVAL_TYPE_KEYWORD, RETRIEVAL_TYPE_VECTOR


def build_chunk(content, filename=None):
    metadata = {"images": []}
    if filename is not None:
        metadata["filename"] = filename
    return Chunk(content=content, metadata=metadata)


def build_db(tmp_path: Path) -> FileDB:
    return FileDB(persist_directory=str(tmp_path / "file_kb"))


def test_file_db_initializes_image_embedding_from_config(tmp_path, monkeypatch):
    class DummyImageEmbedding:
        def __init__(self, model_name, params):
            self.model_name = model_name
            self.params = params

        def embedding_dim(self):
            return int(self.params["embedding_dim"])

    monkeypatch.setattr(
        base_db_module,
        "g_config",
        {
            "image": {
                "model_name": "qwen3-vl-embedding",
                "params": {
                    "endpoint": "https://example.com/multimodal-embedding",
                    "embedding_dim": 1024,
                },
            },
            "rerank": {},
        },
    )
    monkeypatch.setattr(base_db_module, "OpenAICompatibleImageEmbedding", DummyImageEmbedding)

    db = build_db(tmp_path)

    assert isinstance(db._image_embedding, DummyImageEmbedding)
    assert db._image_embedding.model_name == "qwen3-vl-embedding"
    assert db._image_embedding_dim == 1024


def test_file_db_add_search_delete_and_snapshot(tmp_path, monkeypatch):
    db = build_db(tmp_path)
    kb_id = "kb_test"

    monkeypatch.setattr(db, "_rerank_reference", lambda query, chunks: chunks)
    monkeypatch.setattr(db, "_detect_search_backend", lambda: (None, None))
    monkeypatch.setattr(
        db,
        "_generate_search_keywords",
        lambda query, metadata=None: [query, "apple", "orchard", "banana", "guide"],
    )

    db.add_texts(
        kb_id=kb_id,
        doc_id="doc_1",
        chunks=[
            build_chunk("apple orchard seasonal notes", "apple_guide.md"),
            build_chunk("apple orchard harvest guide", "apple_guide.md"),
        ],
        callback=None,
    )
    db.add_texts(
        kb_id=kb_id,
        doc_id="doc_2",
        chunks=[build_chunk("banana guide for storage and transport")],
        callback=None,
    )

    chunk_files = list((tmp_path / "file_kb").rglob("*.md"))
    assert len(chunk_files) == 2
    assert any("by_filename" in str(path) and "apple_guide" in str(path) for path in chunk_files)
    assert any("by_doc" in str(path) and "doc_2" in str(path) for path in chunk_files)

    apple_file = next(path for path in chunk_files if "apple_guide" in str(path))
    stored_text = apple_file.read_text(encoding="utf-8")
    assert stored_text.startswith("---\n")
    assert "file_metadata:" in stored_text
    assert stored_text.count("### CHUNK ") == 2

    vector_hits, _ = db.search(
        query="orchard",
        kb_id=kb_id,
        k=2,
        retrieval_type=RETRIEVAL_TYPE_VECTOR,
        retrieval_threshold=0.0,
    )
    assert vector_hits
    assert vector_hits[0]["metadata"]["kn_doc_id"] == "doc_1"

    keyword_hits, _ = db.search(
        query="banana guide",
        kb_id=kb_id,
        k=2,
        retrieval_type=RETRIEVAL_TYPE_KEYWORD,
        retrieval_threshold=0.0,
    )
    assert keyword_hits
    assert keyword_hits[0]["metadata"]["kn_doc_id"] == "doc_2"

    doc_ids = db.get_all_doc_ids(kb_id)
    assert doc_ids == ["doc_1", "doc_2"]

    snapshot = db.index_snapshot(["doc_1"], kb_id, ["filename", "kn_doc_id"])
    assert snapshot == [
        {"filename": "apple_guide.md", "kn_doc_id": "doc_1"},
        {"filename": "apple_guide.md", "kn_doc_id": "doc_1"},
    ]

    db.delete_doc(kb_id, "doc_1")
    remaining_doc_ids = db.get_all_doc_ids(kb_id)
    assert remaining_doc_ids == ["doc_2"]

    remaining_hits, _ = db.search(
        query="orchard",
        kb_id=kb_id,
        k=2,
        retrieval_type=RETRIEVAL_TYPE_VECTOR,
        retrieval_threshold=0.0,
    )
    assert all(hit["metadata"]["kn_doc_id"] == "doc_2" for hit in remaining_hits) or not remaining_hits


def test_file_db_uses_ripgrep_when_available(tmp_path, monkeypatch):
    db = build_db(tmp_path)
    kb_id = "kb_test"

    monkeypatch.setattr(db, "_rerank_reference", lambda query, chunks: chunks)
    monkeypatch.setattr(
        db,
        "_generate_search_keywords",
        lambda query, metadata=None: [query, "apple"],
    )

    db.add_texts(
        kb_id=kb_id,
        doc_id="doc_1",
        chunks=[build_chunk("apple orchard seasonal notes", "apple_guide.md")],
        callback=None,
    )

    stored_file = next((tmp_path / "file_kb").rglob("*.md"))
    recorded_commands = []

    monkeypatch.setattr(db, "_detect_search_backend", lambda: ("rg", "rg"))

    def fake_run(command, **kwargs):
        recorded_commands.append(command)
        return subprocess.CompletedProcess(command, 0, stdout=str(stored_file) + "\n", stderr="")

    monkeypatch.setattr(subprocess, "run", fake_run)

    hits, _ = db.search(
        query="apple",
        kb_id=kb_id,
        k=1,
        retrieval_type=RETRIEVAL_TYPE_VECTOR,
        retrieval_threshold=0.0,
    )
    assert hits
    assert recorded_commands
    assert recorded_commands[0][0] == "rg"
    assert "--files-with-matches" in recorded_commands[0]


def test_file_db_generate_search_keywords_includes_jieba_tokens(tmp_path, monkeypatch):
    db = build_db(tmp_path)

    monkeypatch.setattr(
        db,
        "_extract_keywords_from_llm_response",
        lambda content: ["人工智能", "知识库"],
    )

    class DummyMessage:
        content = '["人工智能", "知识库"]'

    class DummyChoice:
        message = DummyMessage()

    class DummyResponse:
        choices = [DummyChoice()]

    class DummyProvider:
        def chat_completion(self, **kwargs):
            return DummyResponse()

    monkeypatch.setattr(
        "src.knowledge_base.knowledge_databases.file_db.get_llm_provider",
        lambda model_name, llms: DummyProvider(),
    )
    monkeypatch.setattr(
        db,
        "_jieba_keywords",
        lambda query: ["人工智能", "智能体", "知识库"],
    )

    keywords = db._generate_search_keywords("人工智能知识库")

    assert "人工智能知识库" in keywords
    assert "人工智能" in keywords
    assert "智能体" in keywords
    assert "知识库" in keywords


def test_file_db_generate_search_keywords_prioritizes_synonyms(tmp_path, monkeypatch):
    db = build_db(tmp_path)

    class DummySynonyms:
        @staticmethod
        def seg(query):
            return (["人工智能", "知识库"], ["n", "n"])

        @staticmethod
        def nearby(term):
            mapping = {
                "人工智能": (["AI", "智能系统"], [0.9, 0.8]),
                "知识库": (["知识管理", "资料库"], [0.9, 0.7]),
            }
            return mapping.get(term, ([term], [1.0]))

    monkeypatch.setattr(
        "src.knowledge_base.knowledge_databases.file_db.synonyms",
        DummySynonyms(),
    )
    monkeypatch.setattr(
        db,
        "_jieba_keywords",
        lambda query: ["不应出现的jieba词"],
    )

    monkeypatch.setattr(
        "src.knowledge_base.knowledge_databases.file_db.get_llm_provider",
        lambda model_name, llms: (_ for _ in ()).throw(AssertionError("LLM should not be called when synonyms succeeds")),
    )

    keywords = db._generate_search_keywords("人工智能知识库")

    assert keywords[0] == "人工智能知识库"
    assert "人工智能" in keywords
    assert "AI" in keywords
    assert "智能系统" in keywords
    assert "知识管理" in keywords
    assert "资料库" in keywords
    assert "不应出现的jieba词" not in keywords
