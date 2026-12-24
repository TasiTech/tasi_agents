from pathlib import Path

from src.knowledge_base.knowledge_databases.file_db import FileDB


def build_db(tmp_path: Path) -> FileDB:
    return FileDB(persist_directory=str(tmp_path / "file_kb"))


def test_file_db_extract_keywords_from_space_separated_text(tmp_path):
    db = build_db(tmp_path)

    assert db._extract_keywords_from_llm_response("alpha beta") == [
        "alpha",
        "beta",
    ]


def test_file_db_generate_search_keywords_from_space_separated_response(tmp_path, monkeypatch):
    db = build_db(tmp_path)
    monkeypatch.setattr(db, "_jieba_keywords", lambda query: [])

    class DummyMessage:
        content = "alpha beta"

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

    keywords = db._generate_search_keywords("alpha beta")

    assert "alpha beta" in keywords
    assert "alpha" in keywords
    assert "beta" in keywords
