import json
import math
import os
import re
import shutil
import subprocess
import threading
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple
from uuid import uuid4

import yaml
try:
    import jieba
except ImportError:
    jieba = None

from src.knowledge_base.knowledge_databases.base_db import BaseDB
from src.knowledge_base.kb_defs import Chunk
from src.common import (
    KNOWLEDGE_BASE_INDEX_ROOT,
    RETRIEVAL_TYPE_HYBRID,
    RETRIEVAL_TYPE_KEYWORD,
    RETRIEVAL_TYPE_REGEX,
    RETRIEVAL_TYPE_VECTOR,
    g_config,
    logger,
)
from src.agent.providers.llm import get_llm_provider


class FileDB(BaseDB):
    _chunk_line_prefix = "### CHUNK "
    _chunk_line_separator = "\t"
    _chunk_only_metadata_keys = {
        "chunk_id",
        "record_id",
        "score",
        "_score",
        "retrieval_type",
        "source_path",
    }

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._init_embedding(probe_dims=False)
        self._init_image_embedding()
        self._init_reranker()
        self.persist_directory = kwargs.get(
            "persist_directory",
            os.path.join(os.getcwd(), "data", "file_kb"),
        )
        os.makedirs(self.persist_directory, exist_ok=True)
        self._lock = threading.RLock()
        self._keyword_model = kwargs.get("keyword_model") or self._resolve_keyword_model()

    def _resolve_keyword_model(self) -> Optional[str]:
        configured_model = (
            g_config.get("knowledge_base", {})
            .get("retrieval", {})
            .get("keyword_model")
        )
        if configured_model:
            return configured_model

        llms = g_config.get("llms", {})
        for preferred in ("gpt-5.4-mini", "gpt-4o", "deepseek-chat"):
            if preferred in llms:
                return preferred
        return next(iter(llms.keys()), None)

    def _sanitize_name(self, value: Any, default: str = "unknown") -> str:
        text = str(value or "").strip()
        if not text:
            return default
        sanitized = re.sub(r"[^0-9A-Za-z._\-\u4e00-\u9fff]+", "_", text)
        sanitized = sanitized.strip("._")
        return sanitized or default

    def _kb_dir(self, kb_id: str) -> Path:
        safe_kb_id = self._sanitize_name(kb_id, "default_kb")
        return Path(self.persist_directory) / f"{KNOWLEDGE_BASE_INDEX_ROOT}_{safe_kb_id}"

    def _ensure_kb_dir(self, kb_id: str) -> Path:
        kb_dir = self._kb_dir(kb_id)
        kb_dir.mkdir(parents=True, exist_ok=True)
        return kb_dir

    def _doc_dir(self, kb_id: str, doc_id: str, metadata: Dict[str, Any]) -> Path:
        kb_dir = self._ensure_kb_dir(kb_id)
        filename = metadata.get("filename") or metadata.get("doc_name") or ""
        if filename:
            file_stem = Path(str(filename)).stem
            return kb_dir / "by_filename" / self._sanitize_name(file_stem, "unnamed")
        return kb_dir / "by_doc" / self._sanitize_name(doc_id, "unknown_doc")

    def _coerce_chunk(self, chunk: Any) -> Chunk:
        if isinstance(chunk, Chunk):
            return chunk
        content = getattr(chunk, "content", None)
        metadata = getattr(chunk, "metadata", None)
        if content is not None:
            return Chunk(content=str(content), metadata=dict(metadata or {}))
        if isinstance(chunk, dict):
            return Chunk(content=str(chunk.get("content", "")), metadata=dict(chunk.get("metadata", {})))
        raise TypeError(f"Unsupported chunk type: {type(chunk)}")

    def _build_chunk_payload(
        self,
        *,
        kb_id: str,
        doc_id: str,
        record_id: str,
        chunk_id: str,
        metadata: Dict[str, Any],
        content: str,
    ) -> Dict[str, Any]:
        normalized_metadata = dict(metadata)
        normalized_metadata[self._file_id_key] = doc_id
        normalized_metadata[self._kb_key] = kb_id
        normalized_metadata["chunk_id"] = chunk_id
        return {
            "record_id": record_id,
            "kb_id": kb_id,
            "doc_id": doc_id,
            "chunk_id": chunk_id,
            "filename": normalized_metadata.get("filename") or normalized_metadata.get("doc_name", ""),
            "metadata": normalized_metadata,
            "content": content,
        }

    def _front_matter_text(self, metadata: Dict[str, Any]) -> str:
        return "---\n" + yaml.safe_dump(metadata, allow_unicode=True, sort_keys=False) + "---\n\n"

    def _split_front_matter(self, text: str) -> Tuple[Dict[str, Any], str]:
        metadata: Dict[str, Any] = {}
        body = text
        if not text.startswith("---\n"):
            return metadata, body

        end_marker = "\n---\n"
        end_index = text.find(end_marker, 4)
        if end_index == -1:
            return metadata, body

        raw_front_matter = text[4:end_index]
        parsed = yaml.safe_load(raw_front_matter) or {}
        if isinstance(parsed, dict):
            metadata = parsed
        body = text[end_index + len(end_marker):].lstrip("\r\n")
        return metadata, body

    def _file_metadata_candidates(self, metadata: Dict[str, Any]) -> Dict[str, Any]:
        return {
            key: value
            for key, value in metadata.items()
            if key not in self._chunk_only_metadata_keys
        }

    def _build_doc_file_metadata(
        self,
        *,
        kb_id: str,
        doc_id: str,
        filename: str,
        chunk_metadatas: Sequence[Dict[str, Any]],
    ) -> Dict[str, Any]:
        timestamp = datetime.utcnow().isoformat(timespec="seconds") + "Z"
        shared_metadata: Dict[str, Any] = {}
        candidates = [self._file_metadata_candidates(metadata) for metadata in chunk_metadatas if metadata]
        if candidates:
            first = candidates[0]
            for key, value in first.items():
                if all(candidate.get(key) == value for candidate in candidates[1:]):
                    shared_metadata[key] = value

        shared_metadata[self._file_id_key] = doc_id
        shared_metadata[self._kb_key] = kb_id
        if filename:
            shared_metadata["filename"] = filename

        return {
            "kb_id": kb_id,
            "doc_id": doc_id,
            "filename": filename,
            "created_at": timestamp,
            "updated_at": timestamp,
            "file_metadata": shared_metadata,
        }

    def _build_chunk_line(self, payload: Dict[str, Any], file_metadata: Dict[str, Any]) -> str:
        shared_metadata = dict(file_metadata.get("file_metadata") or {})
        chunk_metadata = {}
        for key, value in payload.get("metadata", {}).items():
            if shared_metadata.get(key) != value:
                chunk_metadata[key] = value

        chunk_header = {
            "record_id": payload.get("record_id"),
            "chunk_id": payload.get("chunk_id"),
            "metadata": chunk_metadata,
        }
        chunk_content = {"content": payload.get("content", "")}
        return (
            f"{self._chunk_line_prefix}"
            f"{json.dumps(chunk_header, ensure_ascii=False, sort_keys=True)}"
            f"{self._chunk_line_separator}"
            f"{json.dumps(chunk_content, ensure_ascii=False)}"
        )

    def _write_doc_file(
        self,
        file_path: Path,
        *,
        file_metadata: Dict[str, Any],
        chunk_payloads: Sequence[Dict[str, Any]],
    ) -> None:
        file_path.parent.mkdir(parents=True, exist_ok=True)
        lines = [self._front_matter_text(file_metadata).rstrip("\n")]
        for payload in chunk_payloads:
            lines.append(self._build_chunk_line(payload, file_metadata))
        file_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    def _read_legacy_chunk_file(self, file_path: Path, text: str) -> Optional[List[Dict[str, Any]]]:
        metadata, content = self._split_front_matter(text)
        payload = {
            "record_id": metadata.get("record_id") or file_path.stem,
            "kb_id": metadata.get("kb_id"),
            "doc_id": metadata.get("doc_id"),
            "chunk_id": metadata.get("chunk_id") or file_path.stem,
            "filename": metadata.get("filename", ""),
            "metadata": dict(metadata.get("metadata") or {}),
            "content": content,
            "path": str(file_path),
        }
        payload["metadata"].setdefault("chunk_id", payload["chunk_id"])
        if payload["doc_id"]:
            payload["metadata"].setdefault(self._file_id_key, payload["doc_id"])
        if payload["kb_id"]:
            payload["metadata"].setdefault(self._kb_key, payload["kb_id"])
        if payload["filename"]:
            payload["metadata"].setdefault("filename", payload["filename"])
        payload["metadata"]["source_path"] = str(file_path)
        return [payload]

    def _read_doc_file_header(self, file_path: Path) -> Optional[Dict[str, Any]]:
        try:
            text = file_path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            text = file_path.read_text(encoding="utf-8", errors="ignore")
        except FileNotFoundError:
            return None

        metadata, _ = self._split_front_matter(text)
        if not metadata:
            return None
        metadata.setdefault("file_metadata", {})
        return metadata

    def _read_doc_file(self, file_path: Path) -> List[Dict[str, Any]]:
        try:
            text = file_path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            text = file_path.read_text(encoding="utf-8", errors="ignore")
        except FileNotFoundError:
            return []

        file_header, body = self._split_front_matter(text)
        if self._chunk_line_prefix not in body:
            legacy_payloads = self._read_legacy_chunk_file(file_path, text)
            return legacy_payloads or []

        file_metadata = dict(file_header.get("file_metadata") or {})
        file_metadata.setdefault(self._file_id_key, file_header.get("doc_id"))
        file_metadata.setdefault(self._kb_key, file_header.get("kb_id"))
        if file_header.get("filename"):
            file_metadata.setdefault("filename", file_header.get("filename"))

        payloads: List[Dict[str, Any]] = []
        for raw_line in body.splitlines():
            line = raw_line.strip()
            if not line or not line.startswith(self._chunk_line_prefix):
                continue
            chunk_body = line[len(self._chunk_line_prefix):]
            try:
                header_part, content_part = chunk_body.split(self._chunk_line_separator, 1)
                chunk_header = json.loads(header_part)
                content_payload = json.loads(content_part)
            except Exception as e:
                logger.warning("Failed to parse chunk line in %s: %s", file_path, e)
                continue

            metadata = dict(file_metadata)
            metadata.update(dict(chunk_header.get("metadata") or {}))
            chunk_id = chunk_header.get("chunk_id") or chunk_header.get("record_id") or str(uuid4())
            metadata["chunk_id"] = chunk_id
            metadata["source_path"] = str(file_path)

            payloads.append(
                {
                    "record_id": chunk_header.get("record_id") or chunk_id,
                    "kb_id": file_header.get("kb_id"),
                    "doc_id": file_header.get("doc_id"),
                    "chunk_id": chunk_id,
                    "filename": file_header.get("filename", ""),
                    "metadata": metadata,
                    "content": content_payload.get("content", ""),
                    "path": str(file_path),
                }
            )
        return payloads

    def _iter_chunk_files(self, kb_id: str) -> Iterable[Path]:
        kb_dir = self._kb_dir(kb_id)
        if not kb_dir.exists():
            return []
        return kb_dir.rglob("*.md")

    def _cleanup_empty_dirs(self, root: Path) -> None:
        if not root.exists():
            return
        for current_root, dirs, _ in os.walk(root, topdown=False):
            for dir_name in dirs:
                dir_path = Path(current_root) / dir_name
                try:
                    dir_path.rmdir()
                except OSError:
                    continue

    def _chunk_matches(self, payload: Dict[str, Any], chunk_id: str, doc_id: Optional[str] = None) -> bool:
        if doc_id and payload.get("doc_id") != doc_id:
            return False
        metadata = payload.get("metadata", {}) or {}
        candidates = {
            str(payload.get("record_id") or ""),
            str(payload.get("chunk_id") or ""),
            str(metadata.get("record_id") or ""),
            str(metadata.get("chunk_id") or ""),
        }
        return str(chunk_id) in candidates

    def _file_metadata_for_rewrite(self, file_path: Path, payloads: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
        header = self._read_doc_file_header(file_path)
        if header:
            header = dict(header)
            header["updated_at"] = datetime.utcnow().isoformat(timespec="seconds") + "Z"
            header.setdefault("file_metadata", {})
            return header

        first = payloads[0] if payloads else {}
        return self._build_doc_file_metadata(
            kb_id=first.get("kb_id", ""),
            doc_id=first.get("doc_id", ""),
            filename=first.get("filename", ""),
            chunk_metadatas=[payload.get("metadata", {}) for payload in payloads],
        )

    def _rewrite_payloads(self, file_path: Path, payloads: Sequence[Dict[str, Any]]) -> None:
        if payloads:
            self._write_doc_file(
                file_path,
                file_metadata=self._file_metadata_for_rewrite(file_path, payloads),
                chunk_payloads=payloads,
            )
        else:
            try:
                file_path.unlink(missing_ok=True)
            except TypeError:
                if file_path.exists():
                    file_path.unlink()

    def _jieba_keywords(self, query: str) -> List[str]:
        if not jieba:
            logger.warning("Jieba library is not available, skipping jieba-based keyword generation.")
            return []

        try:
            return self._dedupe_terms(
                [
                    token.strip()
                    for token in jieba.cut_for_search(query)
                    if token and len(token.strip()) >= 2
                ]
            )
        except Exception as e:
            logger.warning(f"Failed to segment query with jieba: {e}")
            return []

    def _dedupe_terms(self, terms: Sequence[str], max_terms: int = 12) -> List[str]:
        result: List[str] = []
        seen = set()
        for term in terms:
            normalized = str(term or "").strip()
            if not normalized:
                continue
            lowered = normalized.lower()
            if lowered in seen:
                continue
            result.append(normalized)
            seen.add(lowered)
            if len(result) >= max_terms:
                break
        return result

    def _extract_keywords_from_llm_response(self, content: str) -> List[str]:
        if not content:
            return []

        cleaned = content.strip()
        if cleaned.startswith("```"):
            cleaned = re.sub(r"^```(?:text|markdown)?\s*|\s*```$", "", cleaned, flags=re.IGNORECASE | re.DOTALL).strip()

        normalized = re.sub(r"[\r\n,]+", " ", cleaned)
        parts = re.split(r"\s+", normalized)
        return [part.lstrip("-*0123456789. ").strip() for part in parts if part.strip()]

    def _generate_search_keywords(self, query: str, metadata: Optional[Dict[str, Any]] = None) -> List[str]:
        logger.info("Generating search keywords for query: %s", query)
        keyword_metadata = {
            key: value
            for key, value in (metadata or {}).items()
            if key not in {"doc_version", "document_version", "version"}
        }
        jieba_terms = self._jieba_keywords(query)
        if jieba_terms:
            return self._dedupe_terms(jieba_terms)
        
        logger.info("No jieba-based keywords generated, falling back to LLM-based keyword generation.")
        if not self._keyword_model:
            return []

        try:
            provider = get_llm_provider(self._keyword_model, g_config.get("llms", {}))
            prompt = {
                "query": query,
                "metadata": keyword_metadata,
                "requirements": [
                    "Return only 3 to 8 concise search keywords or phrases separated by single spaces.",
                    "Keep important entities, aliases, abbreviations, file-name clues, and domain terms.",
                    "Prefer terms useful for text search over explanations.",
                ],
            }
            response = provider.chat_completion(
                messages=[
                    {
                        "role": "system",
                        "content": "You generate retrieval keywords for local markdown search. Respond with space-separated keywords only. No JSON, no commas, no explanations.",
                    },
                    {"role": "user", "content": json.dumps(prompt, ensure_ascii=False)},
                ],
                stream=False,
                timeout=10,
            )
            content = ""
            if getattr(response, "choices", None):
                content = response.choices[0].message.content or ""
            llm_terms = self._extract_keywords_from_llm_response(content)
            logger.info("LLM generated keywords: %s", llm_terms)
            return self._dedupe_terms([query, *llm_terms])
        except Exception as e:
            logger.warning(f"Failed to generate retrieval keywords with LLM: {e}")
            return []

    def _detect_search_backend(self) -> Tuple[Optional[str], Optional[str]]:
        rg_path = shutil.which("rg")
        if rg_path:
            return "rg", rg_path
        grep_path = shutil.which("grep")
        if grep_path:
            return "grep", grep_path
        return None, None

    def _external_search(self, kb_id: str, keywords: Sequence[str]) -> Optional[List[str]]:
        backend, binary_path = self._detect_search_backend()
        if not backend or not binary_path:
            return None

        kb_dir = self._kb_dir(kb_id)
        if not kb_dir.exists():
            return []

        keywords = [keyword for keyword in keywords if str(keyword or "").strip()]
        if not keywords:
            return []

        try:
            if backend == "rg":
                command = [binary_path, "--files-with-matches", "--ignore-case", "--glob", "*.md"]
                for keyword in keywords:
                    command.extend(["-e", re.escape(keyword)])
                command.append(str(kb_dir))
            else:
                combined_pattern = "|".join(re.escape(keyword) for keyword in keywords)
                command = [binary_path, "-rliE", "--include=*.md", combined_pattern, str(kb_dir)]

            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="ignore",
                check=False,
            )
            if result.returncode not in (0, 1):
                logger.warning(
                    "External text search failed for %s with code %s: %s",
                    backend,
                    result.returncode,
                    result.stderr.strip(),
                )
                return None
            return [line.strip() for line in result.stdout.splitlines() if line.strip()]
        except Exception as e:
            logger.warning(f"External text search failed and will fall back to Python regex: {e}")
            return None

    def _python_regex_search(self, kb_id: str, keywords: Sequence[str]) -> List[str]:
        escaped_keywords = [re.escape(keyword) for keyword in keywords if str(keyword or "").strip()]
        if not escaped_keywords:
            return []
        pattern = re.compile("|".join(escaped_keywords), re.IGNORECASE)
        matched_files: List[str] = []
        for file_path in self._iter_chunk_files(kb_id):
            try:
                content = file_path.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                content = file_path.read_text(encoding="utf-8", errors="ignore")
            except FileNotFoundError:
                continue
            if pattern.search(content):
                matched_files.append(str(file_path))
        return matched_files

    def _score_payload(
        self,
        *,
        query: str,
        keywords: Sequence[str],
        payload: Dict[str, Any],
        retrieval_type: str,
    ) -> float:
        content = payload.get("content", "")
        metadata = payload.get("metadata", {})
        metadata_text = yaml.safe_dump(metadata, allow_unicode=True, sort_keys=False)
        content_lower = content.lower()
        metadata_lower = metadata_text.lower()
        filename_lower = str(metadata.get("filename", payload.get("filename", ""))).lower()
        query_lower = query.lower().strip()

        score = 0.0
        if query_lower and query_lower in content_lower:
            score += 4.0
        if query_lower and query_lower in metadata_lower:
            score += 2.5

        for keyword in keywords:
            keyword_lower = keyword.lower().strip()
            if not keyword_lower:
                continue
            if keyword_lower in content_lower:
                score += 1.5 + (content_lower.count(keyword_lower) * 0.15)
            if keyword_lower in metadata_lower:
                score += 1.0 + (metadata_lower.count(keyword_lower) * 0.1)
            if keyword_lower in filename_lower:
                score += 1.5

        if retrieval_type == RETRIEVAL_TYPE_HYBRID:
            score += 0.3
        elif retrieval_type == RETRIEVAL_TYPE_VECTOR:
            score += 0.2

        return score

    def _build_chunk(self, payload: Dict[str, Any], score: float, retrieval_type: str) -> Chunk:
        metadata = dict(payload.get("metadata", {}))
        metadata["score"] = score
        metadata["_score"] = score
        metadata["retrieval_type"] = retrieval_type
        metadata["record_id"] = payload.get("record_id")
        metadata["chunk_id"] = metadata.get("chunk_id", payload.get("chunk_id"))
        metadata["source_path"] = payload.get("path", metadata.get("source_path"))
        return Chunk(content=payload.get("content", ""), metadata=metadata)

    def add_texts(
        self,
        kb_id,
        doc_id,
        chunks: List[Dict],
        callback=None,
    ) -> List[str]:
        with self._lock:
            file_ids: List[str] = []
            total = max(len(chunks), 1)
            grouped_chunks: Dict[str, Dict[str, Any]] = {}
            for index, chunk_item in enumerate(chunks):
                chunk = self._coerce_chunk(chunk_item)
                metadata = dict(chunk.metadata or {})
                record_id = str(uuid4())
                chunk_id = metadata.get("chunk_id") or record_id
                payload = self._build_chunk_payload(
                    kb_id=kb_id,
                    doc_id=doc_id,
                    record_id=record_id,
                    chunk_id=chunk_id,
                    metadata=metadata,
                    content=chunk.content,
                )
                doc_dir = self._doc_dir(kb_id, doc_id, payload["metadata"])
                filename_prefix = self._sanitize_name(
                    Path(str(payload.get("filename") or doc_id)).stem,
                    self._sanitize_name(doc_id, "document"),
                )
                file_path = doc_dir / f"{self._sanitize_name(doc_id, filename_prefix)}.md"
                group = grouped_chunks.setdefault(
                    str(file_path),
                    {
                        "path": file_path,
                        "filename": payload.get("filename", ""),
                        "payloads": [],
                    },
                )
                group["payloads"].append(payload)

                if callback:
                    progress = (index + 1) / total
                    callback(
                        prog=min(progress, 0.99 if progress < 1.0 else 1.0),
                        msg=f"Stored chunk {index + 1}/{len(chunks)} for document {doc_id} in knowledge base {kb_id}",
                    )

            for group in grouped_chunks.values():
                payloads = list(group["payloads"])
                file_metadata = self._build_doc_file_metadata(
                    kb_id=kb_id,
                    doc_id=doc_id,
                    filename=group.get("filename", ""),
                    chunk_metadatas=[payload.get("metadata", {}) for payload in payloads],
                )
                self._write_doc_file(
                    group["path"],
                    file_metadata=file_metadata,
                    chunk_payloads=payloads,
                )
                file_ids.append(str(group["path"]))

            if callback:
                callback(prog=1.0, msg=f"Finished indexing document {doc_id} to knowledge base {kb_id}")
            return file_ids

    def _iter_regex_chunks(self, kb_id, doc_ids):
        with self._lock:
            for path in self._iter_chunk_files(kb_id):
                for payload in self._read_doc_file(path):
                    if not doc_ids or payload.get("doc_id") in doc_ids:
                        yield self._build_chunk(payload, 1.0, RETRIEVAL_TYPE_REGEX)

    def search(self, query: str, k: int = 4, **kwargs: Any) -> List[Chunk]:
        if kwargs.get("retrieval_type") == RETRIEVAL_TYPE_REGEX:
            return self._search_regex(query, k, **kwargs)
        kb_id = kwargs.get("kb_id")
        if not kb_id:
            raise ValueError("kb_id is required")

        retrieval_type = kwargs.get("retrieval_type", RETRIEVAL_TYPE_VECTOR)
        retrieval_threshold = kwargs.get("retrieval_threshold", 0.0)
        doc_ids = set(kwargs.get("doc_ids") or [])
        query_metadata = kwargs.get("metadata") or {}
        search_backend = "python_regex"
        start_time = time.perf_counter()

        with self._lock:
            logger.debug(
                 "Starting search in FileDB: kb_id=%s, retrieval_type=%s, search_method=%s, k=%d, query=%s",
                 kb_id,
                 retrieval_type,
                 search_backend,
                 k,
                 query,
            )
            keywords = self._generate_search_keywords(query, query_metadata)
            logger.debug(f"Generated search keywords: {keywords}")
            external_backend, _ = self._detect_search_backend()
            matched_files = self._external_search(kb_id, keywords)
            if matched_files is None:
                matched_files = self._python_regex_search(kb_id, keywords)
            elif external_backend:
                search_backend = external_backend

            logger.debug(f"Found {len(matched_files)} matched files using {search_backend}")

            chunk_list: List[Chunk] = []
            for file_name in matched_files:
                for payload in self._read_doc_file(Path(file_name)):
                    if doc_ids and payload.get("doc_id") not in doc_ids:
                        continue
                    if not self._metadata_matches_filter(payload.get("metadata", {}), query_metadata):
                        continue
                    score = self._score_payload(
                        query=query,
                        keywords=keywords,
                        payload=payload,
                        retrieval_type=retrieval_type,
                    )
                    if score <= 0:
                        continue
                    chunk_list.append(self._build_chunk(payload, score, retrieval_type))

            chunk_list = self._rerank_reference(query, chunk_list)
            chunk_list.sort(
                key=lambda item: item.metadata.get("score", item.metadata.get("_score", 0.0)),
                reverse=True,
            )
            reference_list, doc_len = self._filter_reference_list(
                chunk_list=chunk_list,
                top_k=k,
                retrieval_threshold=retrieval_threshold,
            )
            self._log_search_metrics(
                kb_id=kb_id,
                query=query,
                retrieval_type=retrieval_type,
                search_method=search_backend,
                k=k,
                hit_count=len(reference_list),
                elapsed_seconds=time.perf_counter() - start_time,
            )
            return reference_list, doc_len

    def _cosine_similarity(self, left: Sequence[float], right: Sequence[float]) -> float:
        if len(left) != len(right) or not left or not right:
            return 0.0

        dot = 0.0
        left_norm = 0.0
        right_norm = 0.0
        for left_value, right_value in zip(left, right):
            left_float = float(left_value)
            right_float = float(right_value)
            dot += left_float * right_float
            left_norm += left_float * left_float
            right_norm += right_float * right_float
        if left_norm <= 0 or right_norm <= 0:
            return 0.0
        return dot / (math.sqrt(left_norm) * math.sqrt(right_norm))

    def knn_picture_search(self, query, k: int = 4, **kwargs: Any) -> List[Chunk]:
        kb_id = kwargs.get("kb_id") or kwargs.get("knowledge_base")
        if not kb_id:
            raise ValueError("kb_id is required")
        if not self._image_embedding:
            logger.warning("FileDB picture search skipped because image embedding is not configured.")
            return []

        retrieval_threshold = kwargs.get("retrieval_threshold", 0.0)
        doc_ids = set(kwargs.get("doc_ids") or [])
        query_metadata = kwargs.get("metadata") or {}
        start_time = time.perf_counter()

        with self._lock:
            try:
                query_embeddings = self._embed_picture_query(query)
            except Exception as e:
                logger.warning(f"FileDB picture query embedding failed: {e}")
                return []
            if not query_embeddings:
                return []
            query_embedding = query_embeddings[0]

            chunk_list: List[Chunk] = []
            for file_path in self._iter_chunk_files(kb_id):
                for payload in self._read_doc_file(file_path):
                    if doc_ids and payload.get("doc_id") not in doc_ids:
                        continue
                    if not self._metadata_matches_filter(payload.get("metadata", {}), query_metadata):
                        continue

                    image_items = self._load_image_items_for_metadata(payload.get("metadata", {}))
                    if not image_items:
                        continue

                    try:
                        image_vectors = self._embed_images([item["data"] for item in image_items])
                    except Exception as e:
                        logger.warning(f"FileDB picture candidate embedding failed for {file_path}: {e}")
                        continue

                    best_score = 0.0
                    best_image = ""
                    for image_item, image_vector in zip(image_items, image_vectors):
                        score = self._cosine_similarity(query_embedding, image_vector)
                        if score > best_score:
                            best_score = score
                            best_image = str(image_item.get("name") or image_item.get("path") or "")

                    if best_score < retrieval_threshold:
                        continue

                    chunk = self._build_chunk(payload, best_score, "rt_picture")
                    chunk.metadata["matched_image"] = best_image
                    chunk.metadata["image_score"] = best_score
                    chunk_list.append(chunk)

            chunk_list.sort(
                key=lambda item: item.metadata.get("score", item.metadata.get("_score", 0.0)),
                reverse=True,
            )
            result = chunk_list[:k]
            self._log_search_metrics(
                kb_id=kb_id,
                query="<picture>",
                retrieval_type="rt_picture",
                search_method="file_image_embedding",
                k=k,
                hit_count=len(result),
                elapsed_seconds=time.perf_counter() - start_time,
            )
            return result

    def delete_chunk(self, kb_id: str, chunk_id: str, **kwargs: Any) -> bool:
        doc_id = kwargs.get("doc_id")
        removed = False
        with self._lock:
            kb_dir = self._kb_dir(kb_id)
            for file_path in list(self._iter_chunk_files(kb_id)):
                payloads = self._read_doc_file(file_path)
                next_payloads = [
                    payload
                    for payload in payloads
                    if not self._chunk_matches(payload, chunk_id, doc_id)
                ]
                if len(next_payloads) == len(payloads):
                    continue
                self._rewrite_payloads(file_path, next_payloads)
                removed = True
            self._cleanup_empty_dirs(kb_dir)
        return removed

    def update_chunk(self, kb_id: str, chunk_id: str, content: str, **kwargs: Any) -> bool:
        doc_id = kwargs.get("doc_id")
        updated = False
        with self._lock:
            for file_path in self._iter_chunk_files(kb_id):
                payloads = self._read_doc_file(file_path)
                changed = False
                for payload in payloads:
                    if self._chunk_matches(payload, chunk_id, doc_id):
                        payload["content"] = content
                        changed = True
                        updated = True
                if changed:
                    self._rewrite_payloads(file_path, payloads)
        return updated

    def delete_doc(self, kb_id, doc_id) -> None:
        with self._lock:
            kb_dir = self._kb_dir(kb_id)
            if not kb_dir.exists():
                return
            for file_path in list(self._iter_chunk_files(kb_id)):
                header = self._read_doc_file_header(file_path)
                payloads = self._read_doc_file(file_path) if header is None else []
                file_doc_id = header.get("doc_id") if header else None
                if file_doc_id is None and payloads:
                    file_doc_id = payloads[0].get("doc_id")
                if file_doc_id == doc_id:
                    try:
                        file_path.unlink(missing_ok=True)
                    except TypeError:
                        if file_path.exists():
                            file_path.unlink()
            self._cleanup_empty_dirs(kb_dir)

    def delete_kb(self, kb_id: str) -> None:
        with self._lock:
            kb_dir = self._kb_dir(kb_id)
            if kb_dir.exists():
                shutil.rmtree(kb_dir)

    def index_snapshot(self, kb_id, doc_ids=None, fields=None):
        if isinstance(kb_id, list) or kb_id is None:
            kb_id, doc_ids = doc_ids, kb_id
        if not kb_id:
            return {"data": []}

        allowed_doc_ids = set(doc_ids or [])
        with self._lock:
            data = []
            for file_path in self._iter_chunk_files(kb_id):
                for payload in self._read_doc_file(file_path):
                    if allowed_doc_ids and payload.get("doc_id") not in allowed_doc_ids:
                        continue
                    item = {
                        "_source": {
                            "metadata": {
                                **payload.get("metadata", {}),
                                "record_id": payload.get("record_id"),
                                "chunk_id": payload.get("chunk_id"),
                            },
                            self._content_key: payload.get("content", ""),
                        }
                    }
                    data.append(item)

            if fields:
                result = []
                for item in data:
                    metadata = item["_source"].get("metadata", {})
                    result.append({field: metadata[field] for field in fields if field in metadata})
                return result

            return {"data": data}

    def get_all_doc_ids(self, kb_id: str) -> List[str]:
        with self._lock:
            doc_ids = set()
            for file_path in self._iter_chunk_files(kb_id):
                header = self._read_doc_file_header(file_path)
                if header and header.get("doc_id"):
                    doc_ids.add(header["doc_id"])
                    continue
                for payload in self._read_doc_file(file_path):
                    if payload.get("doc_id"):
                        doc_ids.add(payload["doc_id"])
            return sorted(doc_ids)
