import json
import os
import queue
import re
import shlex
import shutil
import subprocess
import sys
import threading
import time
from pathlib import Path
from typing import Any

sys.path.append(os.path.dirname(__file__))
sys.path.append(os.path.join(os.path.dirname(os.path.realpath(__file__)), ".."))
sys.path.append(os.path.join(os.path.dirname(os.path.realpath(__file__)), "../.."))

from src.common import logger, g_config
from src.doc_processor.parser.image_parser import is_image_document


class PaddleOcrParser:
    COMMAND = "paddleocr"
    INPUT_ARG = "--input"
    BOOLEAN_ARGS = [
        "use_layout_detection",
        "use_doc_orientation_classify",
        "use_doc_unwarping",
        "use_chart_recognition",
        "use_seal_recognition",
        "use_ocr_for_image_block",
    ]
    BOOLEAN_ARG_DEFAULTS = {
        "use_layout_detection": True,
        "use_doc_orientation_classify": False,
        "use_doc_unwarping": False,
        "use_chart_recognition": False,
        "use_seal_recognition": False,
        "use_ocr_for_image_block": False,
    }

    def __init__(self, file_path: str, output_dir, start_page: int = 0, end_page: int = 10000000000, callback=None):
        self.file_path = file_path
        self.output_dir = output_dir
        self.start_page = start_page
        self.end_page = end_page
        self.callback = callback
        paddleocr_config = g_config.get("document", {}).get("parser", {}).get("paddleocr", {})
        self.mode = self._normalize_mode(
            paddleocr_config.get("mode"),
            paddleocr_config.get("vl_rec_backend"),
        )
        self.vl_rec_backend = self._optional_value(
            "native" if self.mode == "local" else paddleocr_config.get("vl_rec_backend", "vllm-server"),
        )
        self.vl_rec_server_url = self._optional_value(
            "" if self.mode == "local" else paddleocr_config.get("vl_rec_server_url"),
        )
        self.vl_rec_model_name = self._optional_value(
            paddleocr_config.get("vl_rec_model_name", "PaddleOCR-VL-0.9B"),
        )
        self.vl_rec_api_model_name = self._optional_value(paddleocr_config.get("vl_rec_api_model_name"))
        self.vl_rec_api_key = self._optional_value(paddleocr_config.get("vl_rec_api_key"))
        self.vl_rec_max_concurrency = self._optional_value(paddleocr_config.get("vl_rec_max_concurrency"))
        self.device = self._optional_value(paddleocr_config.get("device"))
        self.pipeline_version = self._optional_value(paddleocr_config.get("pipeline_version"))
        self.vl_rec_model_dir = self._optional_value(paddleocr_config.get("vl_rec_model_dir"))
        self.layout_detection_model_dir = self._optional_value(paddleocr_config.get("layout_detection_model_dir"))
        self.require_local_models = self._bool_value(paddleocr_config.get("require_local_models"))
        self.idle_timeout_seconds = self._int_value(paddleocr_config.get("idle_timeout_seconds"), 300)
        self.cache_home = self._optional_value(paddleocr_config.get("cache_home"))
        self.boolean_args = {
            name: self._bool_value(paddleocr_config.get(name), fallback)
            for name, fallback in self.BOOLEAN_ARG_DEFAULTS.items()
        }
        self.extra_args = self._normalize_extra_args(paddleocr_config.get("extra_args"))

    @staticmethod
    def _optional_value(*values: Any) -> str:
        for value in values:
            text = str(value or "").strip()
            if text:
                return text
        return ""

    @staticmethod
    def _normalize_mode(mode: Any, backend: Any) -> str:
        mode_text = str(mode or "").strip().lower()
        backend_text = str(backend or "").strip().lower()
        if mode_text in {"local", "paddle", "paddlepaddle"}:
            return "local"
        if mode_text in {"server", "remote", "service"}:
            return "server"
        if backend_text in {"local", "none", "paddle", "paddlepaddle"}:
            return "local"
        return "server"

    @staticmethod
    def _bool_value(value: Any, fallback: bool = False) -> bool:
        if isinstance(value, bool):
            return value
        text = str(value or "").strip().lower()
        if not text:
            return fallback
        return text in {"1", "true", "yes", "y", "on"}

    @staticmethod
    def _int_value(value: Any, fallback: int) -> int:
        try:
            parsed = int(value)
        except (TypeError, ValueError):
            return fallback
        return parsed if parsed > 0 else fallback

    @staticmethod
    def _normalize_extra_args(value: Any) -> list[str]:
        if value in (None, ""):
            return []
        if isinstance(value, list):
            return [str(item) for item in value if str(item).strip()]
        text = str(value).strip()
        if text.startswith("[") and text.endswith("]"):
            try:
                parsed = json.loads(text)
            except json.JSONDecodeError:
                parsed = None
            if isinstance(parsed, list):
                return [str(item) for item in parsed if str(item).strip()]
        return shlex.split(text)

    def _effective_vl_rec_model_name(self) -> str:
        if self.vl_rec_backend.endswith("-server"):
            return ""
        return self.vl_rec_model_name

    def _effective_vl_rec_api_model_name(self) -> str:
        if not self.vl_rec_backend.endswith("-server"):
            return ""
        if self.vl_rec_api_model_name:
            return self.vl_rec_api_model_name
        return self.vl_rec_model_name

    @staticmethod
    def _redacted_args(args: list[str]) -> list[str]:
        redacted_args = []
        redact_next = False
        for arg in args:
            if redact_next:
                redacted_args.append("******")
                redact_next = False
                continue
            redacted_args.append(arg)
            if arg in {"--vl_rec_api_key"}:
                redact_next = True
        return redacted_args

    def _log_vlm_config(self) -> None:
        logger.info(
            "PaddleOCR VLM config: "
            f"mode={self.mode}, "
            f"backend={self.vl_rec_backend}, "
            f"configured_vl_rec_model_name={self.vl_rec_model_name or '<empty>'}, "
            f"configured_vl_rec_api_model_name={self.vl_rec_api_model_name or '<empty>'}, "
            f"effective_vl_rec_model_name={self._effective_vl_rec_model_name() or '<empty>'}, "
            f"effective_vl_rec_api_model_name={self._effective_vl_rec_api_model_name() or '<empty>'}, "
            f"server_url={self.vl_rec_server_url or '<empty>'}, "
            f"pipeline_version={self.pipeline_version or '<empty>'}, "
            f"max_concurrency={self.vl_rec_max_concurrency or '<empty>'}, "
            f"boolean_args={self.boolean_args}"
        )

    def _covert_to_pdf(self):
        from src.doc_processor.parser.pdf_converter import LibreOfficeConverter

        converter = LibreOfficeConverter(self.file_path)
        pdf_path = converter.convert_to_pdf()
        return pdf_path

    def _base_name(self) -> str:
        return os.path.splitext(os.path.basename(self.file_path))[0]

    def _paddle_output_dir(self) -> Path:
        return Path(self.output_dir) / self._base_name() / "paddleocr"

    @classmethod
    def _resolve_command(cls) -> str:
        executable = shutil.which(cls.COMMAND)
        if executable:
            return executable

        scripts_dir = Path(sys.executable).parent
        candidate_names = [cls.COMMAND]
        if os.name == "nt":
            candidate_names = [f"{cls.COMMAND}.exe", f"{cls.COMMAND}.cmd", f"{cls.COMMAND}.bat", cls.COMMAND]

        for candidate_name in candidate_names:
            candidate = scripts_dir / candidate_name
            if candidate.exists():
                return str(candidate)

        raise FileNotFoundError(
            "PaddleOCR command not found. Install it in the same Python environment that runs the API, "
            f'for example: "{sys.executable}" -m pip install "paddleocr[doc-parser]>=3.4.0". '
            f"Current Python executable: {sys.executable}"
        )

    def _subprocess_args(self, save_path: Path) -> list[str]:
        if self.vl_rec_backend == "vllm-server" and not self.vl_rec_server_url:
            raise ValueError(
                "PaddleOCR vl_rec_backend 'vllm-server' requires "
                "document.parser.paddleocr.vl_rec_server_url or PADDLEOCR_VL_REC_SERVER_URL."
            )

        args = [
            self._resolve_command(),
            "doc_parser",
            self.INPUT_ARG,
            self.file_path,
        ]
        if self.vl_rec_backend:
            args.extend(["--vl_rec_backend", self.vl_rec_backend])
        if self.vl_rec_server_url:
            args.extend(["--vl_rec_server_url", self.vl_rec_server_url])
        vl_rec_model_name = self._effective_vl_rec_model_name()
        vl_rec_api_model_name = self._effective_vl_rec_api_model_name()
        if vl_rec_model_name:
            args.extend(["--vl_rec_model_name", vl_rec_model_name])
        if vl_rec_api_model_name:
            args.extend(["--vl_rec_api_model_name", vl_rec_api_model_name])
        if self.vl_rec_api_key:
            args.extend(["--vl_rec_api_key", self.vl_rec_api_key])
        if self.vl_rec_max_concurrency:
            args.extend(["--vl_rec_max_concurrency", self.vl_rec_max_concurrency])
        if self.device:
            args.extend(["--device", self.device])
        if self.pipeline_version:
            args.extend(["--pipeline_version", self.pipeline_version])
        if self.vl_rec_model_dir:
            args.extend(["--vl_rec_model_dir", self.vl_rec_model_dir])
        if self.layout_detection_model_dir:
            args.extend(["--layout_detection_model_dir", self.layout_detection_model_dir])
        args.extend(["--save_path", str(save_path)])
        for name in self.BOOLEAN_ARGS:
            args.extend([f"--{name}", str(self.boolean_args[name])])
        args.extend(self.extra_args)
        return args

    def _validate_local_models(self) -> None:
        if self.mode != "local" or not self.require_local_models:
            return

        required_dirs = {
            "document.parser.paddleocr.vl_rec_model_dir or PADDLEOCR_VL_REC_MODEL_DIR": self.vl_rec_model_dir,
            "document.parser.paddleocr.layout_detection_model_dir or PADDLEOCR_LAYOUT_DETECTION_MODEL_DIR": self.layout_detection_model_dir,
        }
        missing = [name for name, path in required_dirs.items() if not path or not Path(path).exists()]
        if missing:
            raise ValueError(
                "PaddleOCR local mode is configured to require local models, but required model directories are missing: "
                + "; ".join(missing)
                + ". Set PADDLEOCR_REQUIRE_LOCAL_MODELS=false to allow downloading models."
            )

    def _subprocess_env(self, save_path: Path) -> dict[str, str]:
        env = os.environ.copy()
        env["PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK"] = "True"
        if self.cache_home:
            cache_dir = Path(self.cache_home).expanduser()
            cache_dir.mkdir(parents=True, exist_ok=True)
            env["PADDLE_PDX_CACHE_HOME"] = str(cache_dir)
            paddle_home = cache_dir / "home"
            paddle_home.mkdir(parents=True, exist_ok=True)
            env["HOME"] = str(paddle_home)
            env["USERPROFILE"] = str(paddle_home)
            env["XDG_CACHE_HOME"] = str(paddle_home / ".cache")
            env.setdefault("PADDLE_HOME", str(paddle_home / ".cache" / "paddle"))
        env.setdefault("PYTHONUNBUFFERED", "1")
        return env

    def _report(self, prog: float, msg: str) -> None:
        if self.callback:
            self.callback(prog=prog, msg=msg)

    def _run_subprocess(self, subprocess_args: list[str], save_path: Path) -> tuple[int, str]:
        process = subprocess.Popen(
            subprocess_args,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
            env=self._subprocess_env(save_path),
        )
        line_queue: queue.Queue[str | None] = queue.Queue()
        output_lines = []
        line_count = 0
        last_output_at = time.monotonic()

        def read_output() -> None:
            try:
                if process.stdout:
                    for line in process.stdout:
                        line_queue.put(line)
            finally:
                line_queue.put(None)

        reader = threading.Thread(target=read_output, daemon=True)
        reader.start()

        while True:
            try:
                line = line_queue.get(timeout=1)
            except queue.Empty:
                if process.poll() is not None:
                    break
                idle_for = time.monotonic() - last_output_at
                if idle_for >= self.idle_timeout_seconds:
                    message = (
                        f"PaddleOCR subprocess produced no output for {self.idle_timeout_seconds} seconds; "
                        "it may be stuck downloading models or running inference. "
                        "Configure local model directories or increase PADDLEOCR_IDLE_TIMEOUT_SECONDS."
                    )
                    logger.error(message)
                    output_lines.append(message)
                    self._report(-1.0, message)
                    process.terminate()
                    try:
                        process.wait(timeout=10)
                    except subprocess.TimeoutExpired:
                        process.kill()
                        process.wait()
                    break
                continue

            if line is None:
                break

            text = line.strip()
            if not text:
                continue
            last_output_at = time.monotonic()
            output_lines.append(text)
            line_count += 1
            logger.info(f"PaddleOcrParser output: {text}")
            progress = min(0.6, 0.15 + line_count * 0.02)
            self._report(progress, text[:240])

        return_code = process.wait()
        reader.join(timeout=1)
        return return_code, "\n".join(output_lines)

    @staticmethod
    def _natural_key(path: Path) -> list[Any]:
        parts = []
        for token in os.path.normpath(str(path)).split(os.sep):
            for piece in re.split(r"(\d+)", token):
                if piece.isdigit():
                    parts.append(int(piece))
                elif piece:
                    parts.append(piece.lower())
        return parts

    def _collect_markdown_files(self, save_path: Path, combined_path: Path) -> list[Path]:
        markdown_files = [
            path
            for path in save_path.rglob("*.md")
            if path.resolve() != combined_path.resolve()
        ]
        return sorted(markdown_files, key=self._natural_key)

    def _merge_markdown_files(self, markdown_files: list[Path], combined_path: Path) -> Path:
        if not markdown_files:
            raise Exception(f"PaddleOcrParser output markdown not found in {combined_path.parent}")

        if len(markdown_files) == 1:
            source_path = markdown_files[0]
            if source_path.resolve() == combined_path.resolve():
                return combined_path
            combined_path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source_path, combined_path)
            return combined_path

        combined_path.parent.mkdir(parents=True, exist_ok=True)
        contents = []
        for markdown_path in markdown_files:
            content = markdown_path.read_text(encoding="utf-8").strip()
            if content:
                contents.append(content)
        with combined_path.open("w", encoding="utf-8") as output_file:
            if contents:
                output_file.write("\n\n".join(contents))
                output_file.write("\n")
        return combined_path

    def do_parse(self):
        if self.file_path is None or not os.path.exists(self.file_path):
            raise Exception(f"file_path {self.file_path} not exist")

        if not self.file_path.lower().endswith(".pdf") and not is_image_document(self.file_path):
            self.file_path = self._covert_to_pdf()

        save_path = self._paddle_output_dir()
        save_path.mkdir(parents=True, exist_ok=True)
        combined_path = save_path / f"{self._base_name()}.md"
        if combined_path.exists():
            combined_path.unlink()
        self._validate_local_models()
        subprocess_args = self._subprocess_args(save_path)
        self._report(0.1, "PaddleOCR document parsing started")
        self._log_vlm_config()
        logger.info(f"PaddleOcrParser subprocess args: {self._redacted_args(subprocess_args)}")

        return_code, output = self._run_subprocess(subprocess_args, save_path)
        if return_code != 0:
            logger.error(f"PaddleOcrParser failed: {output}")
            raise Exception(f"PaddleOcrParser failed: {output}")

        logger.info(f"PaddleOcrParser succeeded: {output}")
        self._report(0.65, "PaddleOCR document parsing finished")
        md_path = self._merge_markdown_files(
            self._collect_markdown_files(save_path, combined_path) or ([combined_path] if combined_path.exists() else []),
            combined_path,
        )
        if not md_path.exists():
            raise Exception(f"PaddleOcrParser output markdown {md_path} not exist")

        self._report(0.8, "PaddleOCR markdown output ready")
        return str(md_path), str(save_path)


if __name__ == "__main__":
    file_path = "../test/test.pdf"
    output_dir = "../test/doc_parse_output"
    content = PaddleOcrParser(file_path, output_dir).do_parse()
    print(content)
