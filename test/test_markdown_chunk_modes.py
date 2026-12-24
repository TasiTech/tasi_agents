from pathlib import Path

import pytest

from src.doc_processor.parser.markdown_chunker import MarkdownChunker


@pytest.mark.parametrize(
    "mode",
    [
        "markdown",
        "hybrid",
        "recursive",
        "fixed_size",
        "sentence",
        "paragraph",
        "page",
        "qa_pair",
        "structure",
        "semantic",
    ],
)
def test_markdown_chunker_supports_configured_chunk_modes(tmp_path: Path, mode: str) -> None:
    source = tmp_path / "doc.md"
    source.write_text(
        "# Page 1\n\n"
        "Q: What is TASI?\n"
        "A: TASI is a travel assistant system.\n\n"
        "Alpha sentence. Beta sentence!\n\n"
        "## Details\n\n"
        "Gamma paragraph about upload data.\n\n"
        "Delta paragraph about parsing documents.\n",
        encoding="utf-8",
    )

    chunks = MarkdownChunker()(str(source), chunk_mode=mode, chunk_size=80, chunk_overlap=10)

    assert chunks
    assert all("content" in chunk for chunk in chunks)
    assert all("images" in chunk for chunk in chunks)
    assert all("meta_position" in chunk for chunk in chunks)


def test_markdown_chunker_normalizes_chunk_mode_alias(tmp_path: Path) -> None:
    source = tmp_path / "doc.md"
    source.write_text("Q: Hello?\nA: World.\n", encoding="utf-8")

    chunks = MarkdownChunker()(str(source), chunk_mode="qa", chunk_size=80, chunk_overlap=10)

    assert len(chunks) == 1
    assert "Q: Hello?" in chunks[0]["content"]
