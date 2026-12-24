import copy
from pathlib import Path

import src.doc_processor.doc_processor as doc_processor_module
from src.common.config import g_config
from src.doc_processor import process_doc
from src.doc_processor.parser.image_parser import ImageParser, is_image_document


def test_image_parser_recognizes_image_files() -> None:
    assert is_image_document("diagram.png")
    assert is_image_document("photo.JPG")
    assert is_image_document("scan.webp")
    assert not is_image_document("notes.txt")


def test_image_parser_wraps_image_without_image_embedding_config(tmp_path: Path) -> None:
    source = tmp_path / "diagram.png"
    source.write_bytes(b"fake image")

    md_path, images_dir = ImageParser(str(source), str(tmp_path / "out")).parse()

    assert Path(md_path).read_text(encoding="utf-8") == "# diagram.png\n\n![diagram.png](images/diagram.png)\n"
    assert (Path(images_dir) / "diagram.png").read_bytes() == b"fake image"


def test_process_doc_uses_image_parser_when_image_embedding_config_exists(tmp_path: Path) -> None:
    original_global_config = copy.deepcopy(g_config)
    source = tmp_path / "diagram.png"
    source.write_bytes(b"fake image")
    progress: list[float] = []
    try:
        g_config.clear()
        g_config.update(
            {
                "document": {"parser": {"image_mode": "simple"}},
                "image": {"model_name": "clip", "params": {"endpoint": "http://image-embedding.local"}},
            }
        )

        chunks = process_doc(
            doc_id="doc_image",
            doc_name="diagram.png",
            doc_store_mode="local",
            doc_location=str(source),
            callback=lambda prog=None, msg="": progress.append(prog),
        )
    finally:
        g_config.clear()
        g_config.update(original_global_config)

    assert chunks
    assert chunks[0].metadata["images"] == ["images/diagram.png"]
    assert Path(chunks[0].metadata["images_dir"]).exists()
    assert 0.8 in progress


def test_process_doc_uses_document_parser_for_image_when_configured(monkeypatch, tmp_path: Path) -> None:
    original_global_config = copy.deepcopy(g_config)
    source = tmp_path / "diagram.png"
    source.write_bytes(b"fake image")
    captured = {}

    class FakePaddleOcrParser:
        def __init__(self, file_path, output_dir, start_page=0, end_page=10000000000, callback=None):
            captured["file_path"] = file_path
            self.output_dir = Path(output_dir)

        def do_parse(self):
            output_dir = self.output_dir / "diagram" / "paddleocr"
            output_dir.mkdir(parents=True, exist_ok=True)
            md_path = output_dir / "diagram.md"
            md_path.write_text("# Parsed\n\nalpha", encoding="utf-8")
            (output_dir / "diagram_0_res.json").write_text(
                (
                    '{"input_path": "diagram.png", "parsing_res_list": ['
                    '{"block_label": "ocr", "block_content": "模数 $m$ 6.3\\\\n齿数 $z_2$ 34"}'
                    "]}"
                ),
                encoding="utf-8",
            )
            return str(md_path), str(output_dir)

    monkeypatch.setattr(doc_processor_module, "PaddleOcrParser", FakePaddleOcrParser)

    try:
        g_config.clear()
        g_config.update(
            {
                "document": {
                    "parser": {"type": "paddleocr", "image_mode": "parser"},
                    "index_images": False,
                    "image_caption": {
                        "enabled": True,
                        "source": "parser_json",
                        "params": {"parser_json_max_chars": 300},
                    },
                }
            }
        )

        chunks = process_doc(
            doc_id="doc_image",
            doc_name="diagram.png",
            doc_store_mode="local",
            doc_location=str(source),
            callback=lambda prog=None, msg="": None,
        )
    finally:
        g_config.clear()
        g_config.update(original_global_config)

    assert captured["file_path"] == str(source)
    assert chunks
    assert not any("alpha" in chunk.content for chunk in chunks)
    assert not any("![diagram.png]" in chunk.content for chunk in chunks)
    assert any("[Image: diagram.png]" in chunk.content for chunk in chunks)
    assert any("```json" in chunk.content for chunk in chunks)
    assert not any("Parser JSON structured" in chunk.content for chunk in chunks)
    assert any("模数 $m$ 6.3" in chunk.content for chunk in chunks)
    assert any('"source":"ocr_lines"' in chunk.content for chunk in chunks)
    assert any('"cells":["齿数 $z_2$ 34"]' in chunk.content for chunk in chunks)
    assert not any("Parser JSON page" in chunk.content for chunk in chunks)
    caption_metadata = [chunk.metadata.get("image_captions") for chunk in chunks if chunk.metadata.get("image_captions")]
    assert caption_metadata
    assert caption_metadata[0][0]["source"] == "parser_json"


def test_process_doc_uses_image_parser_for_image_when_caption_source_is_model(monkeypatch, tmp_path: Path) -> None:
    original_global_config = copy.deepcopy(g_config)
    source = tmp_path / "diagram.png"
    source.write_bytes(b"fake image")

    class FailingPaddleOcrParser:
        def __init__(self, *args, **kwargs):
            raise AssertionError("PaddleOCR should not be used for model image captions")

    class FakeCaptioner:
        def caption_file(self, image_path: str) -> str:
            return "model caption"

    monkeypatch.setattr(doc_processor_module, "PaddleOcrParser", FailingPaddleOcrParser)
    monkeypatch.setattr(doc_processor_module.ImageCaptioner, "from_config", lambda config: FakeCaptioner())

    try:
        g_config.clear()
        g_config.update(
            {
                "document": {
                    "parser": {"type": "paddleocr", "image_mode": "parser"},
                    "index_images": False,
                    "image_caption": {
                        "enabled": True,
                        "source": "model",
                        "model_name": "vl-model",
                        "params": {"endpoint": "http://caption.local/v1/chat/completions"},
                    },
                }
            }
        )

        chunks = process_doc(
            doc_id="doc_image",
            doc_name="diagram.png",
            doc_store_mode="local",
            doc_location=str(source),
            callback=lambda prog=None, msg="": None,
        )
    finally:
        g_config.clear()
        g_config.update(original_global_config)

    assert chunks
    assert any("[Image: images/diagram.png]" in chunk.content for chunk in chunks)
    assert any("model caption" in chunk.content for chunk in chunks)
    caption_metadata = [chunk.metadata.get("image_captions") for chunk in chunks if chunk.metadata.get("image_captions")]
    assert caption_metadata
    assert caption_metadata[0][0]["source"] == "model"


def test_parsed_office_document_images_are_not_indexed(monkeypatch, tmp_path: Path) -> None:
    original_global_config = copy.deepcopy(g_config)
    source = tmp_path / "report.docx"
    source.write_bytes(b"fake office")
    output_md = tmp_path / "parsed.md"
    output_md.write_text("# Report\n\n![chart](images/chart.png)\n\nbody", encoding="utf-8")
    images_dir = tmp_path / "images"
    images_dir.mkdir()

    def fake_parse(self):
        return str(output_md), str(images_dir)

    monkeypatch.setattr(doc_processor_module.OfficeParser, "parse", fake_parse)

    try:
        g_config.clear()
        g_config.update({"document": {"index_images": False}})

        chunks = process_doc(
            doc_id="doc_office",
            doc_name="report.docx",
            doc_store_mode="local",
            doc_location=str(source),
            callback=lambda prog=None, msg="": None,
        )
    finally:
        g_config.clear()
        g_config.update(original_global_config)

    assert chunks
    assert all(chunk.metadata["images"] == [] for chunk in chunks)
