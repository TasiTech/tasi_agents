from pathlib import Path

from src.doc_processor import doc_processor as doc_processor_module
from src.doc_processor import process_doc
from src.doc_processor.parser import paddleocr as paddleocr_module
from src.doc_processor.parser.paddleocr import PaddleOcrParser


def _replace_document_config(document_config):
    original_parser_document = paddleocr_module.g_config.get("document")
    original_processor_document = doc_processor_module.g_config.get("document")
    paddleocr_module.g_config["document"] = document_config
    doc_processor_module.g_config["document"] = document_config
    return original_parser_document, original_processor_document


def _restore_document_config(original_document):
    original_parser_document, original_processor_document = original_document
    paddleocr_module.g_config["document"] = original_parser_document
    doc_processor_module.g_config["document"] = original_processor_document


def test_paddleocr_parser_runs_doc_parser_and_merges_markdown(monkeypatch, tmp_path: Path) -> None:
    monkeypatch.delenv("PADDLE_PDX_CACHE_HOME", raising=False)
    original_document = _replace_document_config(
        {
            "parser": {
                "paddleocr": {
                    "vl_rec_backend": "vllm-server",
                    "vl_rec_server_url": "http://223.87.244.65:15555/v1",
                    "vl_rec_model_name": "PaddleOCR-VL-0.9B",
                }
            }
        }
    )
    source = tmp_path / "download.file_split.pdf"
    source.write_bytes(b"%PDF-1.4\n")
    captured = {}
    progress = []

    def fake_run(self, args, save_path):
        captured["args"] = args
        captured["env"] = self._subprocess_env(save_path)
        save_path.mkdir(parents=True, exist_ok=True)
        (save_path / "page_1.md").write_text("# Page 1\n\nalpha", encoding="utf-8")
        (save_path / "page_2.md").write_text("# Page 2\n\nbeta", encoding="utf-8")
        self._report(0.2, "page 1 parsed")
        return 0, "ok"

    monkeypatch.setattr(
        "src.doc_processor.parser.paddleocr.PaddleOcrParser._resolve_command",
        staticmethod(lambda: "paddleocr"),
    )
    monkeypatch.setattr("src.doc_processor.parser.paddleocr.PaddleOcrParser._run_subprocess", fake_run)

    try:
        md_path, images_dir = PaddleOcrParser(
            str(source),
            str(tmp_path / "output"),
            callback=lambda prog=None, msg="": progress.append((prog, msg)),
        ).do_parse()
    finally:
        _restore_document_config(original_document)

    assert captured["args"] == [
        "paddleocr",
        "doc_parser",
        "--input",
        str(source),
        "--vl_rec_backend",
        "vllm-server",
        "--vl_rec_server_url",
        "http://223.87.244.65:15555/v1",
        "--vl_rec_api_model_name",
        "PaddleOCR-VL-0.9B",
        "--save_path",
        str(tmp_path / "output" / "download.file_split" / "paddleocr"),
        "--use_layout_detection",
        "True",
        "--use_doc_orientation_classify",
        "False",
        "--use_doc_unwarping",
        "False",
        "--use_chart_recognition",
        "False",
        "--use_seal_recognition",
        "False",
        "--use_ocr_for_image_block",
        "False",
    ]
    assert Path(md_path).name == "download.file_split.md"
    assert Path(images_dir) == tmp_path / "output" / "download.file_split" / "paddleocr"
    assert (0.1, "PaddleOCR document parsing started") in progress
    assert (0.2, "page 1 parsed") in progress
    assert (0.65, "PaddleOCR document parsing finished") in progress
    assert (0.8, "PaddleOCR markdown output ready") in progress
    assert captured["env"]["PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK"] == "True"
    assert "PADDLE_PDX_CACHE_HOME" not in captured["env"]
    assert Path(md_path).read_text(encoding="utf-8") == "# Page 1\n\nalpha\n\n# Page 2\n\nbeta\n"


def test_paddleocr_parser_accepts_json_extra_args_config(monkeypatch, tmp_path: Path) -> None:
    original_document = _replace_document_config(
        {
            "parser": {
                "paddleocr": {
                    "vl_rec_server_url": "http://127.0.0.1:15555/v1",
                    "extra_args": '["--foo","bar"]',
                }
            }
        }
    )
    source = tmp_path / "paper.pdf"
    source.write_bytes(b"%PDF-1.4\n")
    captured = {}

    def fake_run(self, args, save_path):
        captured["args"] = args
        save_path.mkdir(parents=True, exist_ok=True)
        (save_path / "paper.md").write_text("# Parsed", encoding="utf-8")
        return 0, "ok"

    monkeypatch.setattr(
        "src.doc_processor.parser.paddleocr.PaddleOcrParser._resolve_command",
        staticmethod(lambda: "paddleocr"),
    )
    monkeypatch.setattr("src.doc_processor.parser.paddleocr.PaddleOcrParser._run_subprocess", fake_run)

    try:
        PaddleOcrParser(str(source), str(tmp_path / "output")).do_parse()
    finally:
        _restore_document_config(original_document)

    assert captured["args"][-2:] == ["--foo", "bar"]
    assert "--use_layout_detection" in captured["args"]
    assert "--use_doc_orientation_classify" in captured["args"]


def test_paddleocr_parser_uses_configured_boolean_args(monkeypatch, tmp_path: Path) -> None:
    original_document = _replace_document_config(
        {
            "parser": {
                "paddleocr": {
                    "vl_rec_server_url": "http://127.0.0.1:15555/v1",
                    "use_layout_detection": False,
                    "use_doc_orientation_classify": True,
                    "use_doc_unwarping": True,
                    "use_chart_recognition": True,
                    "use_seal_recognition": True,
                    "use_ocr_for_image_block": True,
                }
            }
        }
    )
    source = tmp_path / "paper.pdf"
    source.write_bytes(b"%PDF-1.4\n")
    captured = {}

    def fake_run(self, args, save_path):
        captured["args"] = args
        save_path.mkdir(parents=True, exist_ok=True)
        (save_path / "paper.md").write_text("# Parsed", encoding="utf-8")
        return 0, "ok"

    monkeypatch.setattr(
        "src.doc_processor.parser.paddleocr.PaddleOcrParser._resolve_command",
        staticmethod(lambda: "paddleocr"),
    )
    monkeypatch.setattr("src.doc_processor.parser.paddleocr.PaddleOcrParser._run_subprocess", fake_run)

    try:
        PaddleOcrParser(str(source), str(tmp_path / "output")).do_parse()
    finally:
        _restore_document_config(original_document)

    assert captured["args"][captured["args"].index("--use_layout_detection") + 1] == "False"
    assert captured["args"][captured["args"].index("--use_doc_orientation_classify") + 1] == "True"
    assert captured["args"][captured["args"].index("--use_doc_unwarping") + 1] == "True"
    assert captured["args"][captured["args"].index("--use_chart_recognition") + 1] == "True"
    assert captured["args"][captured["args"].index("--use_seal_recognition") + 1] == "True"
    assert captured["args"][captured["args"].index("--use_ocr_for_image_block") + 1] == "True"


def test_paddleocr_parser_uses_configured_cache_home(tmp_path: Path) -> None:
    cache_home = tmp_path / "paddle-cache"
    original_document = _replace_document_config(
        {
            "parser": {
                "paddleocr": {
                    "cache_home": str(cache_home),
                }
            }
        }
    )

    try:
        parser = PaddleOcrParser(str(tmp_path / "paper.pdf"), str(tmp_path / "output"))
        env = parser._subprocess_env(tmp_path / "save")
    finally:
        _restore_document_config(original_document)

    assert env["PADDLE_PDX_CACHE_HOME"] == str(cache_home)
    assert env["PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK"] == "True"
    assert env["USERPROFILE"] == str(cache_home / "home")
    assert env["HOME"] == env["USERPROFILE"]
    assert env["PADDLE_HOME"].endswith(".cache\\paddle") or env["PADDLE_HOME"].endswith(".cache/paddle")


def test_paddleocr_parser_accepts_image_input_without_pdf_conversion(monkeypatch, tmp_path: Path) -> None:
    original_document = _replace_document_config(
        {
            "parser": {
                "paddleocr": {
                    "vl_rec_backend": "vllm-server",
                    "vl_rec_server_url": "http://127.0.0.1:15555/v1",
                }
            }
        }
    )
    source = tmp_path / "diagram.png"
    source.write_bytes(b"fake image")
    captured = {}

    def fake_convert(self):
        raise AssertionError("image input should not be converted to PDF")

    def fake_run(self, args, save_path):
        captured["args"] = args
        save_path.mkdir(parents=True, exist_ok=True)
        (save_path / "diagram.md").write_text("# Parsed image", encoding="utf-8")
        return 0, "ok"

    monkeypatch.setattr(
        "src.doc_processor.parser.paddleocr.PaddleOcrParser._resolve_command",
        staticmethod(lambda: "paddleocr"),
    )
    monkeypatch.setattr("src.doc_processor.parser.paddleocr.PaddleOcrParser._covert_to_pdf", fake_convert)
    monkeypatch.setattr("src.doc_processor.parser.paddleocr.PaddleOcrParser._run_subprocess", fake_run)

    try:
        PaddleOcrParser(str(source), str(tmp_path / "output")).do_parse()
    finally:
        _restore_document_config(original_document)

    assert captured["args"][captured["args"].index("--input") + 1] == str(source)


def test_paddleocr_parser_separates_remote_api_model_name(monkeypatch, tmp_path: Path) -> None:
    original_document = _replace_document_config(
        {
            "parser": {
                "paddleocr": {
                    "mode": "server",
                    "vl_rec_backend": "vllm-server",
                    "vl_rec_server_url": "http://127.0.0.1:15555/v1",
                    "vl_rec_model_name": "PaddleOCR-VL-1.6-0.9B",
                    "pipeline_version": "v1.5",
                    "vl_rec_api_key": "test-key",
                    "vl_rec_max_concurrency": 4,
                }
            }
        }
    )
    source = tmp_path / "paper.pdf"
    source.write_bytes(b"%PDF-1.4\n")
    captured = {}

    def fake_run(self, args, save_path):
        captured["args"] = args
        save_path.mkdir(parents=True, exist_ok=True)
        (save_path / "paper.md").write_text("# Parsed", encoding="utf-8")
        return 0, "ok"

    monkeypatch.setattr(
        "src.doc_processor.parser.paddleocr.PaddleOcrParser._resolve_command",
        staticmethod(lambda: "paddleocr"),
    )
    monkeypatch.setattr("src.doc_processor.parser.paddleocr.PaddleOcrParser._run_subprocess", fake_run)

    try:
        PaddleOcrParser(str(source), str(tmp_path / "output")).do_parse()
    finally:
        _restore_document_config(original_document)

    assert "--vl_rec_model_name" not in captured["args"]
    assert captured["args"][captured["args"].index("--vl_rec_api_model_name") + 1] == "PaddleOCR-VL-1.6-0.9B"
    assert captured["args"][captured["args"].index("--vl_rec_api_key") + 1] == "test-key"
    assert captured["args"][captured["args"].index("--vl_rec_max_concurrency") + 1] == "4"


def test_paddleocr_parser_uses_configured_server_api_model_name(monkeypatch, tmp_path: Path) -> None:
    original_document = _replace_document_config(
        {
            "parser": {
                "paddleocr": {
                    "mode": "server",
                    "vl_rec_backend": "vllm-server",
                    "vl_rec_server_url": "http://127.0.0.1:15555/v1",
                    "vl_rec_model_name": "PaddleOCR-VL-0.9B",
                    "vl_rec_api_model_name": "PaddleOCR-VL-1.6-0.9B",
                    "pipeline_version": "v1.5",
                }
            }
        }
    )
    source = tmp_path / "paper.pdf"
    source.write_bytes(b"%PDF-1.4\n")
    captured = {}

    def fake_run(self, args, save_path):
        captured["args"] = args
        save_path.mkdir(parents=True, exist_ok=True)
        (save_path / "paper.md").write_text("# Parsed", encoding="utf-8")
        return 0, "ok"

    monkeypatch.setattr(
        "src.doc_processor.parser.paddleocr.PaddleOcrParser._resolve_command",
        staticmethod(lambda: "paddleocr"),
    )
    monkeypatch.setattr("src.doc_processor.parser.paddleocr.PaddleOcrParser._run_subprocess", fake_run)

    try:
        PaddleOcrParser(str(source), str(tmp_path / "output")).do_parse()
    finally:
        _restore_document_config(original_document)

    assert "--vl_rec_model_name" not in captured["args"]
    assert captured["args"][captured["args"].index("--vl_rec_api_model_name") + 1] == "PaddleOCR-VL-1.6-0.9B"


def test_paddleocr_parser_redacts_api_key_in_logged_args() -> None:
    assert PaddleOcrParser._redacted_args(["paddleocr", "--vl_rec_api_key", "test-key", "--device", "cpu"]) == [
        "paddleocr",
        "--vl_rec_api_key",
        "******",
        "--device",
        "cpu",
    ]


def test_paddleocr_parser_local_mode_skips_vlm_server_args(monkeypatch, tmp_path: Path) -> None:
    original_document = _replace_document_config(
        {
            "parser": {
                "paddleocr": {
                    "mode": "local",
                    "vl_rec_backend": "vllm-server",
                    "vl_rec_server_url": "http://127.0.0.1:15555/v1",
                    "vl_rec_model_name": "PaddleOCR-VL-0.9B",
                    "device": "cpu",
                    "pipeline_version": "v1.5",
                    "vl_rec_model_dir": "/models/paddleocr-vl",
                    "layout_detection_model_dir": "/models/layout",
                }
            }
        }
    )
    source = tmp_path / "paper.pdf"
    source.write_bytes(b"%PDF-1.4\n")
    captured = {}

    def fake_run(self, args, save_path):
        captured["args"] = args
        save_path.mkdir(parents=True, exist_ok=True)
        (save_path / "paper.md").write_text("# Parsed", encoding="utf-8")
        return 0, "ok"

    monkeypatch.setattr(
        "src.doc_processor.parser.paddleocr.PaddleOcrParser._resolve_command",
        staticmethod(lambda: "paddleocr"),
    )
    monkeypatch.setattr("src.doc_processor.parser.paddleocr.PaddleOcrParser._run_subprocess", fake_run)

    try:
        PaddleOcrParser(str(source), str(tmp_path / "output")).do_parse()
    finally:
        _restore_document_config(original_document)

    assert "--vl_rec_backend" in captured["args"]
    assert captured["args"][captured["args"].index("--vl_rec_backend") + 1] == "native"
    assert "--vl_rec_server_url" not in captured["args"]
    assert captured["args"][captured["args"].index("--use_layout_detection") + 1] == "True"
    assert captured["args"][captured["args"].index("--use_doc_orientation_classify") + 1] == "False"
    assert captured["args"][captured["args"].index("--use_doc_unwarping") + 1] == "False"
    assert captured["args"][captured["args"].index("--use_chart_recognition") + 1] == "False"
    assert captured["args"][captured["args"].index("--use_seal_recognition") + 1] == "False"
    assert captured["args"][captured["args"].index("--use_ocr_for_image_block") + 1] == "False"
    assert "--vl_rec_model_name" in captured["args"]
    assert "--engine" not in captured["args"]
    assert "--device" in captured["args"]
    assert captured["args"][captured["args"].index("--device") + 1] == "cpu"
    assert "--pipeline_version" in captured["args"]
    assert captured["args"][captured["args"].index("--pipeline_version") + 1] == "v1.5"
    assert "--vl_rec_model_dir" in captured["args"]
    assert captured["args"][captured["args"].index("--vl_rec_model_dir") + 1] == "/models/paddleocr-vl"
    assert "--layout_detection_model_dir" in captured["args"]
    assert captured["args"][captured["args"].index("--layout_detection_model_dir") + 1] == "/models/layout"


def test_paddleocr_parser_require_local_models_fails_fast(monkeypatch, tmp_path: Path) -> None:
    original_document = _replace_document_config(
        {
            "parser": {
                "paddleocr": {
                    "mode": "local",
                    "require_local_models": True,
                    "vl_rec_model_dir": str(tmp_path / "missing-vl"),
                    "layout_detection_model_dir": str(tmp_path / "missing-layout"),
                }
            }
        }
    )
    source = tmp_path / "paper.pdf"
    source.write_bytes(b"%PDF-1.4\n")
    monkeypatch.setattr(
        "src.doc_processor.parser.paddleocr.PaddleOcrParser._resolve_command",
        staticmethod(lambda: "paddleocr"),
    )

    try:
        try:
            PaddleOcrParser(str(source), str(tmp_path / "output")).do_parse()
        finally:
            _restore_document_config(original_document)
    except ValueError as exc:
        message = str(exc)
    else:
        raise AssertionError("Expected missing local model directory error")

    assert "require local models" in message
    assert "PADDLEOCR_VL_REC_MODEL_DIR" in message
    assert "PADDLEOCR_LAYOUT_DETECTION_MODEL_DIR" in message


def test_paddleocr_parser_streams_subprocess_output(monkeypatch, tmp_path: Path) -> None:
    class FakeProcess:
        stdout = iter(["loading pipeline\n", "page 1 parsed\n"])

        def wait(self):
            return 0

    captured = {}

    def fake_popen(args, **kwargs):
        captured["args"] = args
        captured["kwargs"] = kwargs
        return FakeProcess()

    progress = []
    monkeypatch.setattr("src.doc_processor.parser.paddleocr.subprocess.Popen", fake_popen)

    parser = PaddleOcrParser(
        str(tmp_path / "paper.pdf"),
        str(tmp_path / "output"),
        callback=lambda prog=None, msg="": progress.append((prog, msg)),
    )
    return_code, output = parser._run_subprocess(["paddleocr", "doc_parser"], tmp_path / "save")

    assert return_code == 0
    assert output == "loading pipeline\npage 1 parsed"
    assert captured["kwargs"]["stdout"] is not None
    assert captured["kwargs"]["stderr"] is not None
    assert any(msg == "loading pipeline" for _, msg in progress)
    assert any(msg == "page 1 parsed" for _, msg in progress)


def test_paddleocr_parser_reports_missing_command(monkeypatch, tmp_path: Path) -> None:
    original_document = _replace_document_config(
        {
            "parser": {
                "paddleocr": {
                    "vl_rec_backend": "vllm-server",
                    "vl_rec_server_url": "http://127.0.0.1:15555/v1",
                }
            }
        }
    )
    monkeypatch.setattr("src.doc_processor.parser.paddleocr.shutil.which", lambda command: None)
    monkeypatch.setattr("src.doc_processor.parser.paddleocr.Path.exists", lambda self: False)

    source = tmp_path / "paper.pdf"
    source.write_bytes(b"%PDF-1.4\n")

    try:
        try:
            PaddleOcrParser(str(source), str(tmp_path / "output")).do_parse()
        finally:
            _restore_document_config(original_document)
    except FileNotFoundError as exc:
        message = str(exc)
    else:
        raise AssertionError("Expected PaddleOCR missing command error")

    assert "PaddleOCR command not found" in message
    assert "paddleocr[doc-parser]>=3.4.0" in message


def test_process_doc_uses_paddleocr_parser_when_configured(monkeypatch, tmp_path: Path) -> None:
    original_document = _replace_document_config(
        {
            "parser": {"type": "paddleocr"},
            "index_images": False,
        }
    )
    source = tmp_path / "paper.pdf"
    source.write_bytes(b"%PDF-1.4\n")
    captured = {}

    class FakePaddleOcrParser:
        def __init__(self, file_path, output_dir, start_page=0, end_page=10000000000, callback=None):
            captured.update(
                {
                    "file_path": file_path,
                    "output_dir": output_dir,
                    "start_page": start_page,
                    "end_page": end_page,
                    "callback": callback,
                }
            )

        def do_parse(self):
            output_dir = Path(captured["output_dir"])
            output_dir.mkdir(parents=True, exist_ok=True)
            md_path = output_dir / "paper.md"
            images_dir = output_dir / "images"
            images_dir.mkdir(parents=True, exist_ok=True)
            md_path.write_text("# Parsed\n\nalpha", encoding="utf-8")
            return str(md_path), str(images_dir)

    monkeypatch.setattr("src.doc_processor.doc_processor.PaddleOcrParser", FakePaddleOcrParser)

    try:
        chunks = process_doc(
            doc_id="doc_pdf",
            doc_name="paper.pdf",
            doc_store_mode="local",
            doc_location=str(source),
            callback=lambda prog=None, msg="": None,
            start_page=2,
            end_page=5,
        )
    finally:
        _restore_document_config(original_document)

    assert captured["file_path"] == str(source)
    assert Path(captured["output_dir"]) == tmp_path / "paper"
    assert captured["start_page"] == 2
    assert captured["end_page"] == 5
    assert captured["callback"] is not None
    assert chunks
    assert any("alpha" in chunk.content for chunk in chunks)


def test_process_doc_passes_configured_chunk_mode(monkeypatch, tmp_path: Path) -> None:
    original_document = _replace_document_config(
        {
            "parser": {"type": "paddleocr"},
            "chunk_mode": "paragraph",
            "chunk_size": 240,
            "chunk_overlap": 20,
            "index_images": False,
        }
    )
    source = tmp_path / "paper.pdf"
    source.write_bytes(b"%PDF-1.4\n")
    captured = {}

    class FakePaddleOcrParser:
        def __init__(self, file_path, output_dir, start_page=0, end_page=10000000000, callback=None):
            self.output_dir = Path(output_dir)

        def do_parse(self):
            self.output_dir.mkdir(parents=True, exist_ok=True)
            md_path = self.output_dir / "paper.md"
            images_dir = self.output_dir / "images"
            images_dir.mkdir(parents=True, exist_ok=True)
            md_path.write_text("# Parsed\n\nalpha", encoding="utf-8")
            return str(md_path), str(images_dir)

    class FakeChunker:
        def __call__(self, filename, **kwargs):
            captured["filename"] = filename
            captured["kwargs"] = kwargs
            return [{"content": "alpha", "images": [], "meta_header": (), "meta_position": [0, 4]}]

    monkeypatch.setattr("src.doc_processor.doc_processor.PaddleOcrParser", FakePaddleOcrParser)
    monkeypatch.setattr("src.doc_processor.doc_processor.MarkdownChunker", lambda: FakeChunker())

    try:
        chunks = process_doc(
            doc_id="doc_pdf",
            doc_name="paper.pdf",
            doc_store_mode="local",
            doc_location=str(source),
            callback=lambda prog=None, msg="": None,
        )
    finally:
        _restore_document_config(original_document)

    assert chunks
    assert captured["kwargs"]["chunk_mode"] == "paragraph"
    assert captured["kwargs"]["chunk_size"] == 240
    assert captured["kwargs"]["chunk_overlap"] == 20


def test_process_doc_uses_parser_json_for_image_captions(monkeypatch, tmp_path: Path) -> None:
    original_document = _replace_document_config(
        {
            "parser": {"type": "paddleocr"},
            "index_images": False,
            "image_caption": {
                "enabled": True,
                "source": "parser_json",
                "params": {"parser_json_max_chars": 300},
            },
        }
    )
    source = tmp_path / "paper.pdf"
    source.write_bytes(b"%PDF-1.4\n")

    class FakePaddleOcrParser:
        def __init__(self, file_path, output_dir, start_page=0, end_page=10000000000, callback=None):
            self.output_dir = Path(output_dir)

        def do_parse(self):
            output_dir = self.output_dir / "paper" / "paddleocr"
            images_dir = output_dir / "images"
            images_dir.mkdir(parents=True, exist_ok=True)
            md_path = output_dir / "paper.md"
            md_path.write_text("# Page\n\n![screen](images/page_0.png)\n", encoding="utf-8")
            (output_dir / "paper_0_res.json").write_text(
                '{"page_index": 0, "parsing_res_list": [{"block_content": "visible OCR text from parser json"}]}',
                encoding="utf-8",
            )
            return str(md_path), str(images_dir)

    monkeypatch.setattr("src.doc_processor.doc_processor.PaddleOcrParser", FakePaddleOcrParser)

    try:
        chunks = process_doc(
            doc_id="doc_pdf",
            doc_name="paper.pdf",
            doc_store_mode="local",
            doc_location=str(source),
            callback=lambda prog=None, msg="": None,
        )
    finally:
        _restore_document_config(original_document)

    assert chunks
    assert any("visible OCR text from parser json" in chunk.content for chunk in chunks)
    caption_metadata = [chunk.metadata.get("image_captions") for chunk in chunks if chunk.metadata.get("image_captions")]
    assert caption_metadata
    assert caption_metadata[0][0]["source"] == "parser_json"
