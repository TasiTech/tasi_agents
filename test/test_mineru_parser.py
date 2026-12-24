from pathlib import Path

from src.doc_processor.parser import mineru as mineru_module
from src.doc_processor.parser.mineru import MinerUParser


def test_mineru_parser_accepts_image_input_without_pdf_conversion(monkeypatch, tmp_path: Path) -> None:
    original_document = mineru_module.g_config.get("document")
    mineru_module.g_config["document"] = {"parser": {"mineru": {"backend": "pipeline"}}}
    source = tmp_path / "diagram.png"
    source.write_bytes(b"fake image")
    captured = {}

    def fake_convert(self):
        raise AssertionError("image input should not be converted to PDF")

    def fake_run(args, capture_output=True, text=True):
        captured["args"] = args
        output_dir = Path(args[args.index("-o") + 1])
        md_dir = output_dir / "diagram" / "auto"
        md_dir.mkdir(parents=True, exist_ok=True)
        (md_dir / "diagram.md").write_text("# Parsed image", encoding="utf-8")

        class Result:
            returncode = 0
            stdout = "ok"
            stderr = ""

        return Result()

    monkeypatch.setattr("src.doc_processor.parser.mineru.MinerUParser._covert_to_pdf", fake_convert)
    monkeypatch.setattr("src.doc_processor.parser.mineru.subprocess.run", fake_run)

    try:
        md_path, images_dir = MinerUParser(str(source), str(tmp_path / "output")).do_parse()
    finally:
        mineru_module.g_config["document"] = original_document

    assert captured["args"][captured["args"].index("-p") + 1] == str(source)
    assert Path(md_path).name == "diagram.md"
    assert Path(images_dir) == tmp_path / "output" / "diagram" / "auto" / "images"


def test_mineru_reports_incompatible_cli_with_recovery_hint(monkeypatch, tmp_path):
    from types import SimpleNamespace
    import pytest

    monkeypatch.setitem(mineru_module.g_config, "document", {"parser": {"mineru": {"backend": "pipeline"}}})
    source = tmp_path / "input.pdf"
    source.write_bytes(b"test")
    monkeypatch.setattr(mineru_module.subprocess, "run", lambda *args, **kwargs: SimpleNamespace(
        returncode=2, stdout="", stderr="No such option '-p'."
    ))
    with pytest.raises(RuntimeError, match="requires MinerU 3.x"):
        MinerUParser(str(source), str(tmp_path / "out")).do_parse()
