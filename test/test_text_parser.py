from pathlib import Path

from src.doc_processor import process_doc
from src.doc_processor.parser.text_parser import TextParser, is_text_document


def test_text_parser_recognizes_text_and_code_files() -> None:
    assert is_text_document("notes.txt")
    assert is_text_document("README.md")
    assert is_text_document("index.html")
    assert is_text_document("main.py")
    assert is_text_document("Dockerfile")
    assert not is_text_document("paper.pdf")


def test_text_parser_converts_html_to_markdown_text(tmp_path: Path) -> None:
    source = tmp_path / "page.html"
    source.write_text(
        "<html><head><style>.x{}</style></head><body><h1>Title</h1><script>hidden()</script><p>Hello <b>world</b></p></body></html>",
        encoding="utf-8",
    )

    md_path, images_dir = TextParser(str(source), str(tmp_path / "out")).parse()

    markdown = Path(md_path).read_text(encoding="utf-8")
    assert "# page.html" in markdown
    assert "Title" in markdown
    assert "Hello world" in markdown
    assert "hidden()" not in markdown
    assert Path(images_dir).exists()


def test_process_doc_uses_text_parser_for_txt(tmp_path: Path) -> None:
    source = tmp_path / "notes.txt"
    source.write_text("alpha\n\nbeta", encoding="utf-8")
    progress: list[tuple[float, str]] = []

    chunks = process_doc(
        doc_id="doc_txt",
        doc_name="notes.txt",
        doc_store_mode="local",
        doc_location=str(source),
        callback=lambda prog=None, msg="": progress.append((prog, msg)),
    )

    assert chunks
    assert any("alpha" in chunk.content for chunk in chunks)
    assert any(item[0] == 0.8 for item in progress)


def test_text_parser_wraps_code_in_fenced_block(tmp_path: Path) -> None:
    source = tmp_path / "main.py"
    source.write_text("print('hello')", encoding="utf-8")

    md_path, _ = TextParser(str(source), str(tmp_path / "out")).parse()

    markdown = Path(md_path).read_text(encoding="utf-8")
    assert "# main.py" in markdown
    assert "````python" in markdown
    assert "print('hello')" in markdown
