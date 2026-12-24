import base64
import json
import mimetypes
import re
from pathlib import Path
from typing import Any, Dict, Optional

from src.common import logger
from src.knowledge_base.embeddings.openai_compatible_client import OpenAICompatibleClient


DEFAULT_IMAGE_CAPTION_PROMPT = (
    "Describe this image for knowledge base retrieval. Include visible text, "
    "objects, people, scene, layout, and any useful keywords. Keep it concise."
)


class ImageCaptioner:
    def __init__(self, model_name: str, params: Dict[str, Any]):
        self.model_name = model_name
        self.params = dict(params or {})
        if not self.model_name:
            raise ValueError("document.image_caption.model_name is required.")
        self._client = OpenAICompatibleClient(self.params, default_endpoint_path="chat/completions")
        self._prompt = str(self.params.get("prompt") or DEFAULT_IMAGE_CAPTION_PROMPT)

    @classmethod
    def from_config(cls, config: Dict[str, Any]) -> Optional["ImageCaptioner"]:
        caption_config = ((config.get("document", {}) or {}).get("image_caption", {}) or {})
        enabled = bool(caption_config.get("enabled", False))
        params = caption_config.get("params", {}) or {}
        if not enabled or not caption_config.get("model_name") or not (params.get("base_url") or params.get("endpoint")):
            return None
        return cls(model_name=caption_config.get("model_name", ""), params=params)

    def caption_file(self, image_path: str) -> str:
        try:
            mime_type = mimetypes.guess_type(image_path)[0] or "image/png"
            with open(image_path, "rb") as file_obj:
                return self.caption_bytes(file_obj.read(), mime_type=mime_type)
        except Exception as exc:
            logger.warning(f"Image caption failed for {image_path}: {exc}")
            return ""

    def caption_bytes(self, image_data: bytes, *, mime_type: str = "image/png") -> str:
        image_url = f"data:{mime_type};base64,{base64.b64encode(image_data).decode('utf-8')}"
        body = self._client.request_body(
            self.model_name,
            {
                "messages": [
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": self._prompt},
                            {"type": "image_url", "image_url": {"url": image_url}},
                        ],
                    }
                ],
                "temperature": self.params.get("temperature", 0.1),
                "max_tokens": self.params.get("max_tokens", 512),
            },
        )
        return self._parse_response(self._client.request(body))

    def _parse_response(self, payload: Any) -> str:
        choices = payload.get("choices") if isinstance(payload, dict) else None
        if not choices:
            return ""
        message = choices[0].get("message", {}) if isinstance(choices[0], dict) else {}
        content = message.get("content")
        if isinstance(content, str):
            return content.strip()
        if isinstance(content, list):
            parts = []
            for item in content:
                if isinstance(item, dict) and isinstance(item.get("text"), str):
                    parts.append(item["text"])
            return "\n".join(parts).strip()
        return ""


class ParserJsonCaptioner:
    TEXT_KEYS = {
        "block_content",
        "content",
        "text",
        "markdown",
        "html",
        "table_body",
        "rec_text",
        "rec_texts",
        "description",
        "caption",
    }
    SKIP_KEYS = {
        "input_path",
        "path",
        "img_path",
        "image_path",
        "image_url",
        "image_base64",
        "base64",
        "data",
    }
    TABLE_LABELS = {"table", "table_body", "table_caption"}

    def __init__(self, max_chars: int = 1200):
        self.max_chars = max(max_chars, 100)
        self._cache: Dict[str, list[Dict[str, Any]]] = {}

    @classmethod
    def from_config(cls, config: Dict[str, Any]) -> Optional["ParserJsonCaptioner"]:
        caption_config = ((config.get("document", {}) or {}).get("image_caption", {}) or {})
        if not bool(caption_config.get("enabled", False)):
            return None
        source = str(caption_config.get("source") or "auto").strip().lower()
        if source not in {"auto", "parser_json", "json", "structured"}:
            return None
        params = caption_config.get("params", {}) or {}
        try:
            max_chars = int(params.get("parser_json_max_chars", 1200))
        except (TypeError, ValueError):
            max_chars = 1200
        return cls(max_chars=max_chars)

    def caption_file(self, image_name: str, images_dir: str) -> str:
        docs = self._load_docs(images_dir)
        if not docs:
            return ""

        image_ref = str(image_name or "")
        image_basename = Path(image_ref).name
        candidates = [doc for doc in docs if self._json_mentions(doc["data"], image_basename)]
        if not candidates:
            candidates = self._docs_for_image_page(docs, image_basename)
        if not candidates and len(docs) == 1:
            candidates = docs
        if not candidates:
            return ""

        parts = []
        for doc in candidates[:2]:
            text = doc.get("text", "")
            structured_json = doc.get("structured_json", "")
            if structured_json:
                parts.append(structured_json)
                continue
            if not text:
                continue
            parts.append(text)
        return self._clean_text("\n".join(parts))[: self.max_chars].strip()

    def _load_docs(self, images_dir: str) -> list[Dict[str, Any]]:
        roots = self._json_roots(images_dir)
        cache_key = "|".join(str(root) for root in roots)
        if cache_key in self._cache:
            return self._cache[cache_key]

        docs = []
        for root in roots:
            if not root.exists() or not root.is_dir():
                continue
            for json_path in sorted(root.glob("*.json"), key=lambda item: item.name.lower()):
                try:
                    data = json.loads(json_path.read_text(encoding="utf-8"))
                except Exception as exc:
                    logger.warning(f"Failed to read parser JSON {json_path}: {exc}")
                    continue
                text = self._clean_text("\n".join(self._extract_text(data)))
                if not text:
                    continue
                docs.append(
                    {
                        "path": json_path,
                        "data": data,
                        "page_index": self._page_index(data, json_path),
                        "structured_json": self._structured_json(data),
                        "text": text[: self.max_chars],
                    }
                )

        self._cache[cache_key] = docs
        return docs

    @staticmethod
    def _json_roots(images_dir: str) -> list[Path]:
        root = Path(images_dir or "")
        candidates = [root]
        if root.name.lower() == "images":
            candidates.append(root.parent)
        else:
            candidates.append(root.parent)
        unique = []
        for candidate in candidates:
            if candidate and candidate not in unique:
                unique.append(candidate)
        return unique

    def _extract_text(self, value: Any, key: str = "") -> list[str]:
        if isinstance(value, dict):
            parts = []
            for item_key, item_value in value.items():
                if item_key in self.SKIP_KEYS:
                    continue
                if item_key in self.TEXT_KEYS:
                    parts.extend(self._string_values(item_value))
                else:
                    parts.extend(self._extract_text(item_value, item_key))
            return parts
        if isinstance(value, list):
            parts = []
            for item in value:
                parts.extend(self._extract_text(item, key))
            return parts
        if key in self.TEXT_KEYS:
            return self._string_values(value)
        return []

    def _string_values(self, value: Any) -> list[str]:
        if isinstance(value, str):
            text = self._clean_text(value)
            if len(text) >= 2 and not self._looks_like_path_or_blob(text):
                return [text]
            return []
        if isinstance(value, list):
            parts = []
            for item in value:
                parts.extend(self._string_values(item))
            return parts
        if isinstance(value, dict):
            return self._extract_text(value)
        return []

    @staticmethod
    def _clean_text(text: str) -> str:
        text = re.sub(r"\s+", " ", str(text or "")).strip()
        return text

    @staticmethod
    def _normalize_multiline_text(text: str) -> str:
        text = str(text or "").replace("\\r\\n", "\n").replace("\\n", "\n").replace("\\r", "\n")
        return text.replace("\r\n", "\n").replace("\r", "\n")

    def _structured_json(self, data: Any) -> str:
        pages = []
        for page in self._iter_parser_pages(data):
            tables = self._tables_from_page(page)
            if not tables:
                continue
            page_payload: Dict[str, Any] = {"tables": tables}
            page_index = self._page_index(page, Path(""))
            if page_index is not None:
                page_payload["page_index"] = page_index
            for key in ("width", "height"):
                if isinstance(page.get(key), int):
                    page_payload[key] = page[key]
            pages.append(page_payload)

        if not pages:
            return ""
        return json.dumps({"pages": pages}, ensure_ascii=False, separators=(",", ":"))[: self.max_chars]

    def _iter_parser_pages(self, data: Any) -> list[Dict[str, Any]]:
        if isinstance(data, dict):
            res = data.get("res")
            if isinstance(res, dict) and isinstance(res.get("parsing_res_list"), list):
                return [res]
            if isinstance(data.get("parsing_res_list"), list):
                return [data]
            pages = data.get("pages") or data.get("page_info") or data.get("page_res_list")
            if isinstance(pages, list):
                return [page for page in pages if isinstance(page, dict)]
        if isinstance(data, list):
            return [page for page in data if isinstance(page, dict) and isinstance(page.get("parsing_res_list"), list)]
        return []

    def _tables_from_page(self, page: Dict[str, Any]) -> list[Dict[str, Any]]:
        blocks = page.get("parsing_res_list")
        if not isinstance(blocks, list):
            return []

        tables = []
        for block in blocks:
            if not isinstance(block, dict):
                continue
            label = str(block.get("block_label") or block.get("type") or "").strip().lower()
            content = self._block_table_text(block)
            rows = []
            source = ""
            if any(table_label in label for table_label in self.TABLE_LABELS):
                rows = self._rows_from_table_text(content)
                source = "table_block"
            elif label == "ocr" or (not label and content):
                rows = self._rows_from_ocr_text(content)
                source = "ocr_lines"
            if not rows:
                continue

            table_payload: Dict[str, Any] = {"source": source, "rows": rows}
            bbox = block.get("block_bbox") or block.get("bbox")
            if isinstance(bbox, list):
                table_payload["bbox"] = bbox
            tables.append(table_payload)
        return tables

    def _block_table_text(self, block: Dict[str, Any]) -> str:
        for key in ("table_body", "block_content", "markdown", "html", "content", "text"):
            value = block.get(key)
            if isinstance(value, str) and value.strip():
                return self._normalize_multiline_text(value)
        return ""

    def _rows_from_table_text(self, text: str) -> list[Dict[str, Any]]:
        lines = [line.strip() for line in self._normalize_multiline_text(text).splitlines() if line.strip()]
        markdown_rows = [line for line in lines if "|" in line]
        if markdown_rows:
            rows = []
            for line in markdown_rows:
                cells = [cell.strip() for cell in line.strip("|").split("|")]
                if not cells or all(re.fullmatch(r":?-{2,}:?", cell or "") for cell in cells):
                    continue
                rows.append({"cells": cells})
            if rows:
                return rows
        return self._rows_from_ocr_text(text)

    def _rows_from_ocr_text(self, text: str) -> list[Dict[str, Any]]:
        lines = [self._clean_text(line) for line in self._normalize_multiline_text(text).splitlines()]
        lines = [line for line in lines if line]
        if len(lines) < 2:
            return []
        return [{"cells": [line]} for line in lines]

    @staticmethod
    def _looks_like_path_or_blob(text: str) -> bool:
        lowered = text.lower()
        if lowered.startswith(("data:image/", "http://", "https://")):
            return True
        if re.search(r"\.(png|jpe?g|webp|gif|bmp|pdf|json)$", lowered):
            return True
        return len(text) > 500 and re.fullmatch(r"[A-Za-z0-9+/=\s]+", text) is not None

    @staticmethod
    def _page_index(data: Any, json_path: Path) -> Optional[int]:
        if isinstance(data, dict):
            for key in ("page_index", "page_no", "page_num", "page"):
                value = data.get(key)
                if isinstance(value, int):
                    return value
                if isinstance(value, str) and value.isdigit():
                    return int(value)
        match = re.search(r"(?:^|_)(\d+)_res$", json_path.stem)
        if match:
            return int(match.group(1))
        match = re.search(r"page[_-]?(\d+)", json_path.stem, re.IGNORECASE)
        if match:
            return int(match.group(1))
        return None

    def _docs_for_image_page(self, docs: list[Dict[str, Any]], image_basename: str) -> list[Dict[str, Any]]:
        tokens = {int(token) for token in re.findall(r"\d+", image_basename)}
        if not tokens:
            return []
        exact_matches = []
        one_based_matches = []
        for doc in docs:
            page_index = doc.get("page_index")
            if page_index is None:
                continue
            if page_index in tokens:
                exact_matches.append(doc)
            elif page_index + 1 in tokens:
                one_based_matches.append(doc)
        return exact_matches or one_based_matches

    def _json_mentions(self, value: Any, image_basename: str) -> bool:
        if not image_basename:
            return False
        if isinstance(value, dict):
            return any(self._json_mentions(item, image_basename) for item in value.values())
        if isinstance(value, list):
            return any(self._json_mentions(item, image_basename) for item in value)
        if isinstance(value, str):
            return image_basename in value or Path(value).name == image_basename
        return False
