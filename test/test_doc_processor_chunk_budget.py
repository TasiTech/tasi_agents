from pathlib import Path

import pytest

from src.common.config import g_config
from src.doc_processor.doc_processor import DocProcessor


def test_long_structure_blocks_are_split_without_losing_text(monkeypatch, tmp_path: Path):
    monkeypatch.setitem(g_config, "document", {
        "chunk_mode": "structure",
        "chunk_size": 128,
        "chunk_overlap": 0,
        "index_images": False,
    })
    content = "This is a long section. " * 100 + "END OF SECTION"
    source = tmp_path / "notes.txt"
    source.write_text(content, encoding="utf-8")

    chunks = DocProcessor("notes.txt", str(source), "local").get_chunks()

    assert len(chunks) > 1
    assert all(len(chunk.content) <= 128 for chunk in chunks)
    assert content in "".join(chunk.content for chunk in chunks)
    assert all(chunk.metadata["doc_path"] == str(source) for chunk in chunks)


def test_appended_image_caption_is_split_without_losing_text(monkeypatch, tmp_path: Path):
    monkeypatch.setitem(g_config, "document", {
        "chunk_size": 128,
        "chunk_overlap": 0,
        "index_images": False,
        "image_caption": {"source": "model"},
    })
    caption = "Visible text from the image. " * 100 + "END OF CAPTION"

    class FakeCaptioner:
        def caption_file(self, image_path):
            return caption

    monkeypatch.setattr(
        "src.doc_processor.doc_processor.ImageCaptioner.from_config",
        lambda config: FakeCaptioner(),
    )
    source = tmp_path / "chart.png"
    source.write_bytes(b"fake image")

    chunks = DocProcessor("chart.png", str(source), "local").get_chunks()

    assert len(chunks) > 1
    assert all(len(chunk.content) <= 128 for chunk in chunks)
    assert caption in "".join(chunk.content for chunk in chunks)
    assert all(chunk.metadata["image_captions"][0]["caption"] == caption for chunk in chunks)


@pytest.mark.parametrize("size, overlap", [(0, 0), (-1, 0), (80, 80), (80, -1)])
def test_invalid_chunk_budget_is_rejected(monkeypatch, size, overlap):
    monkeypatch.setitem(g_config, "document", {"chunk_size": size, "chunk_overlap": overlap})

    with pytest.raises(ValueError, match="document.chunk_size"):
        DocProcessor("notes.txt", "notes.txt", "local")
