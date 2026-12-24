import os
import pickle
import re
import threading
import time
from typing import Any, Dict, List, Optional, Union
from uuid import uuid4

import numpy as np
import jieba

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
    split_batch,
)

embedding_config = g_config.get("embedding", {}) or {}
embedding_params = embedding_config.get("params", {}) or {}
embedding_batch_size = embedding_params.get("batch_size", 50)


class FaissDB(BaseDB):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._init_embedding(probe_dims=False)
        self._init_image_embedding()
        self._init_reranker()
        try:
            import faiss
        except ImportError:
            raise ValueError(
                "Could not import faiss python package. "
                "Please install it with `pip install faiss-cpu`."
            )

        self._faiss = faiss
        self.persist_directory = kwargs.get(
            "persist_directory",
            os.path.join(os.getcwd(), "data", "faiss_kb"),
        )
        os.makedirs(self.persist_directory, exist_ok=True)
        self._lock = threading.RLock()
        self._state_cache: Dict[str, tuple[Optional[tuple[int, int]], Dict[str, Any]]] = {}
        self._index_cache: Dict[tuple[str, str, int], tuple[Optional[tuple[int, int]], Any]] = {}
        self._vector_records_cache: Dict[tuple[str, int, str, int], List[Dict[str, Any]]] = {}

    def _sanitize_kb_id(self, kb_id: str) -> str:
        return re.sub(r"[^0-9A-Za-z._-]", "_", kb_id)

    def _kb_dir(self, kb_id: str) -> str:
        safe_kb_id = self._sanitize_kb_id(kb_id)
        return os.path.join(self.persist_directory, f"{KNOWLEDGE_BASE_INDEX_ROOT}_{safe_kb_id}")

    def _state_path(self, kb_id: str) -> str:
        return os.path.join(self._kb_dir(kb_id), "store.pkl")

    def _index_path(self, kb_id: str, name: str) -> str:
        return os.path.join(self._kb_dir(kb_id), f"{name}.faiss")

    def _empty_state(self) -> Dict[str, Any]:
        return {
            "text_records": [],
            "image_records": [],
        }

    def _ensure_kb_dir(self, kb_id: str) -> str:
        kb_dir = self._kb_dir(kb_id)
        os.makedirs(kb_dir, exist_ok=True)
        return kb_dir

    def _file_signature(self, path: str) -> Optional[tuple[int, int]]:
        try:
            stat = os.stat(path)
        except FileNotFoundError:
            return None
        return stat.st_mtime_ns, stat.st_size

    def _clear_kb_runtime_caches(self, kb_id: str, *, include_state: bool = False) -> None:
        if include_state:
            self._state_cache.pop(kb_id, None)
        self._index_cache = {key: value for key, value in self._index_cache.items() if key[0] != kb_id}
        self._vector_records_cache = {
            key: value for key, value in self._vector_records_cache.items() if key[0] != kb_id
        }

    def _normalize_state(self, state: Any) -> Dict[str, Any]:
        if not isinstance(state, dict):
            return self._empty_state()
        state.setdefault("text_records", [])
        state.setdefault("image_records", [])
        return state

    def _load_state(self, kb_id: str) -> Dict[str, Any]:
        state_path = self._state_path(kb_id)
        signature = self._file_signature(state_path)
        cached = self._state_cache.get(kb_id)
        if cached and cached[0] == signature:
            return cached[1]

        if not os.path.exists(state_path):
            state = self._empty_state()
            self._state_cache[kb_id] = (signature, state)
            self._clear_kb_runtime_caches(kb_id)
            return state
        with open(state_path, "rb") as f:
            state = self._normalize_state(pickle.load(f))
        self._state_cache[kb_id] = (signature, state)
        self._clear_kb_runtime_caches(kb_id)
        return state

    def _save_state(self, kb_id: str, state: Dict[str, Any]) -> None:
        self._ensure_kb_dir(kb_id)
        state_path = self._state_path(kb_id)
        with open(state_path, "wb") as f:
            pickle.dump(state, f)
        self._state_cache[kb_id] = (self._file_signature(state_path), self._normalize_state(state))
        self._clear_kb_runtime_caches(kb_id)

    def _normalize_vector(self, vector: Optional[Union[List[float], np.ndarray]]) -> Optional[np.ndarray]:
        if vector is None:
            return None
        arr = np.asarray(vector, dtype=np.float32)
        if arr.ndim != 1 or arr.size == 0:
            return None
        norm = np.linalg.norm(arr)
        if norm > 0:
            arr = arr / norm
        return arr

    def _build_index(self, vectors: List[List[float]], dim: int):
        index = self._faiss.IndexFlatIP(dim)
        if vectors:
            matrix = np.asarray(vectors, dtype=np.float32)
            self._faiss.normalize_L2(matrix)
            index.add(matrix)
        return index

    def _vectors_dim(self, vectors: List[List[float]], configured_dim: int, label: str) -> int:
        if not vectors:
            return configured_dim

        actual_dim = len(vectors[0])
        mismatched_dims = sorted({len(vector) for vector in vectors if len(vector) != actual_dim})
        if mismatched_dims:
            raise ValueError(f"{label} vectors have inconsistent dimensions: {[actual_dim, *mismatched_dims]}")

        if configured_dim and actual_dim != configured_dim:
            logger.warning(
                "FAISS %s vector dimension %s differs from configured dimension %s; using actual dimension.",
                label,
                actual_dim,
                configured_dim,
            )
        return actual_dim

    def _vector_dim(self, vector: Any) -> Optional[int]:
        normalized = self._normalize_vector(vector)
        if normalized is None:
            return None
        return int(normalized.size)

    def _record_vector_dim(self, vector: Any) -> Optional[int]:
        if vector is None:
            return None
        if isinstance(vector, np.ndarray):
            if vector.ndim != 1 or vector.size == 0:
                return None
            return int(vector.size)
        try:
            dim = len(vector)
        except TypeError:
            return None
        return int(dim) if dim > 0 else None

    def _record_has_vector(self, record: Dict[str, Any], vector_key: str, dim: int) -> bool:
        vector_dim = self._record_vector_dim(record.get(vector_key))
        return bool(vector_dim and (not dim or vector_dim == dim))

    def _resolve_text_dim(self, kb_id: str, state: Optional[Dict[str, Any]] = None) -> Optional[int]:
        if self._dims_length:
            return self._dims_length

        for name in ("text", "filename"):
            index_path = self._index_path(kb_id, name)
            if not os.path.exists(index_path):
                continue
            try:
                index = self._faiss.read_index(index_path)
                if getattr(index, "d", 0):
                    self._dims_length = int(index.d)
                    return self._dims_length
            except Exception as e:
                logger.warning("Failed to read FAISS %s index dimension for kb_id=%s: %s", name, kb_id, e)

        records = (state or {}).get("text_records", [])
        for record in records:
            for vector_key in ("content_vector", "file_name_vector"):
                dim = self._record_vector_dim(record.get(vector_key))
                if dim:
                    self._dims_length = dim
                    return dim
        return None

    def _records_with_vector(self, records: List[Dict[str, Any]], vector_key: str) -> List[Dict[str, Any]]:
        valid_records = []
        for record in records:
            if self._normalize_vector(record.get(vector_key)) is not None:
                valid_records.append(record)
        return valid_records

    def _cached_records_with_vector(
        self,
        kb_id: str,
        records: List[Dict[str, Any]],
        vector_key: str,
        dim: int,
    ) -> List[Dict[str, Any]]:
        cache_key = (kb_id, id(records), vector_key, dim or 0)
        cached = self._vector_records_cache.get(cache_key)
        if cached is not None:
            return cached

        valid_records = [record for record in records if self._record_has_vector(record, vector_key, dim)]
        self._vector_records_cache[cache_key] = valid_records
        return valid_records

    def _rebuild_indexes(self, kb_id: str, state: Dict[str, Any]) -> None:
        text_vectors = []
        filename_vectors = []
        image_vectors = []

        text_records = self._records_with_vector(state["text_records"], "content_vector")
        filename_records = self._records_with_vector(state["text_records"], "file_name_vector")
        image_records = self._records_with_vector(state["image_records"], "picture_vector")

        for record in text_records:
            content_vector = self._normalize_vector(record.get("content_vector"))
            if content_vector is not None:
                text_vectors.append(content_vector.tolist())

        for record in filename_records:
            file_name_vector = self._normalize_vector(record.get("file_name_vector"))
            if file_name_vector is not None:
                filename_vectors.append(file_name_vector.tolist())

        for record in image_records:
            picture_vector = self._normalize_vector(record.get("picture_vector"))
            if picture_vector is not None:
                image_vectors.append(picture_vector.tolist())

        kb_dir = self._ensure_kb_dir(kb_id)
        text_dim = self._vectors_dim(text_vectors or filename_vectors, self._dims_length or 0, "text")
        if text_dim:
            self._dims_length = text_dim
            text_index = self._build_index(text_vectors, text_dim)
            filename_index = self._build_index(filename_vectors, text_dim)
            self._faiss.write_index(text_index, self._index_path(kb_id, "text"))
            self._faiss.write_index(filename_index, self._index_path(kb_id, "filename"))
            self._remember_index(kb_id, "text", text_dim, text_index)
            self._remember_index(kb_id, "filename", text_dim, filename_index)

        image_dim = self._vectors_dim(image_vectors, self._image_embedding_dim, "image")
        self._image_embedding_dim = image_dim
        image_index = self._build_index(image_vectors, image_dim)
        self._faiss.write_index(image_index, self._index_path(kb_id, "image"))
        self._remember_index(kb_id, "image", image_dim, image_index)
        logger.debug(f"Rebuilt FAISS indexes for kb_id={kb_id} in {kb_dir}")

    def _load_index(self, kb_id: str, name: str, dim: int):
        index_path = self._index_path(kb_id, name)
        signature = self._file_signature(index_path)
        cache_key = (kb_id, name, dim)
        cached = self._index_cache.get(cache_key)
        if cached and cached[0] == signature:
            return cached[1]

        if os.path.exists(index_path):
            index = self._faiss.read_index(index_path)
        else:
            index = self._build_index([], dim)
        self._index_cache[cache_key] = (signature, index)
        return index

    def _remember_index(self, kb_id: str, name: str, dim: int, index: Any) -> None:
        self._index_cache[(kb_id, name, dim)] = (self._file_signature(self._index_path(kb_id, name)), index)

    def _emit_callback(self, callback, prog: float, msg: str) -> None:
        if callback:
            callback(prog=prog, msg=msg)

    def _load_images_for_chunk(self, metadata: Dict[str, Any]) -> List[bytes]:
        return [item["data"] for item in self._load_image_items_for_metadata(metadata)]

    @staticmethod
    def _keyword_tokens(query: str) -> List[str]:
        normalized = query.lower().strip()
        if not re.search(r"[\u4e00-\u9fff]", normalized):
            return [token for token in re.split(r"\s+", normalized) if token]
        stopwords = {"介绍", "一下", "请问", "什么", "如何", "哪些", "关于", "有关"}
        return list(dict.fromkeys(token for token in jieba.lcut(normalized) if token not in stopwords and (len(token.strip()) >= 2 or re.fullmatch(r"[a-z0-9]", token))))

    def _keyword_score(self, query: str, record: Dict[str, Any], tokens: Optional[List[str]] = None) -> float:
        metadata = record.get("metadata", {})
        searchable_fields = [
            record.get("content", ""),
            metadata.get("filename", ""),
            metadata.get("chaptername", ""),
            metadata.get("sectionname", ""),
            metadata.get("exhibition_introduction", ""),
            metadata.get("explanation_words", ""),
        ]
        searchable_text = " ".join(str(item) for item in searchable_fields if item)
        lowered = searchable_text.lower()
        query_lower = query.lower().strip()
        if not query_lower:
            return 0.0

        score = 0.0
        if query_lower in lowered:
            score += 2.0

        if tokens is None:
            tokens = self._keyword_tokens(query_lower)

        for token in tokens:
            if token in lowered:
                score += 1.0 + (lowered.count(token) * 0.1)

        return score

    def _build_chunk(self, record: Dict[str, Any], score: float, retrieval_type: str) -> Chunk:
        metadata = dict(record.get("metadata", {}))
        metadata["_score"] = score
        metadata["score"] = score
        metadata["retrieval_type"] = retrieval_type
        metadata["chunk_id"] = metadata.get("chunk_id", record.get("record_id"))
        metadata["record_id"] = record.get("record_id")
        return Chunk(
            content=record.get("content", ""),
            metadata=metadata,
        )

    def _record_matches(self, record: Dict[str, Any], chunk_id: str, doc_id: Optional[str] = None) -> bool:
        if doc_id and record.get("doc_id") != doc_id:
            return False
        metadata = record.get("metadata", {}) or {}
        candidates = {
            str(record.get("record_id") or ""),
            str(metadata.get("record_id") or ""),
            str(metadata.get("chunk_id") or ""),
        }
        return str(chunk_id) in candidates

    def _dedupe_chunks(self, chunk_list: List[Chunk]) -> List[Chunk]:
        chunk_map: Dict[str, Chunk] = {}
        for chunk in chunk_list:
            key = chunk.metadata.get("chunk_id") or chunk.metadata.get("record_id") or str(uuid4())
            if key not in chunk_map or chunk.metadata.get("score", 0.0) > chunk_map[key].metadata.get("score", 0.0):
                chunk_map[key] = chunk
        return list(chunk_map.values())

    def _search_index(
        self,
        index,
        records: List[Dict[str, Any]],
        query_vector: np.ndarray,
        k: int,
        doc_ids: Optional[List[str]],
        metadata_filter: Optional[Dict[str, Any]],
        retrieval_type: str,
    ) -> List[Chunk]:
        if not records or index.ntotal == 0:
            return []

        search_k = min(index.ntotal, len(records)) if doc_ids or metadata_filter else min(max(k, 1) * 4, len(records), index.ntotal)
        query_matrix = np.asarray([query_vector], dtype=np.float32)
        self._faiss.normalize_L2(query_matrix)
        scores, indices = index.search(query_matrix, search_k)
        result_chunks: List[Chunk] = []
        allowed_doc_ids = set(doc_ids or [])

        for score, idx in zip(scores[0], indices[0]):
            if idx < 0 or idx >= len(records):
                continue
            record = records[idx]
            if allowed_doc_ids and record.get("doc_id") not in allowed_doc_ids:
                continue
            if not self._metadata_matches_filter(record.get("metadata", {}), metadata_filter):
                continue
            result_chunks.append(self._build_chunk(record, float(score), retrieval_type))
        return result_chunks

    def add_texts(
        self,
        kb_id,
        doc_id,
        chunks: List[Dict],
        callback=None,
    ) -> List[str]:
        if not self._embedding:
            raise ValueError("Embedding function must be provided for indexing texts.")

        with self._lock:
            state = self._load_state(kb_id)
            chunk_ids: List[str] = []
            chunk_batches = split_batch(chunks, embedding_batch_size)
            chunks_num = len(chunks)

            for batch_index, chunk_batch in enumerate(chunk_batches):
                texts = [chunk.content for chunk in chunk_batch]
                metadatas = [dict(**chunk.metadata) for chunk in chunk_batch]
                text_embeddings = self._embedding.embed_documents(texts)
                if text_embeddings and not self._dims_length:
                    self._dims_length = len(text_embeddings[0])

                filename_embedding = None
                filename = ""
                if metadatas and metadatas[0].get("filename"):
                    filename = metadatas[0]["filename"]
                    try:
                        short_filename = filename.split("/")[-1].split("\\")[-1].split(".")[0]
                        filename_embedding = self._embedding.embed_documents([short_filename])[0]
                    except Exception as e:
                        logger.warning(f"Failed to embed filename for doc_id={doc_id}: {e}")

                for item_index, (text, metadata, embedding) in enumerate(zip(texts, metadatas, text_embeddings)):
                    metadata[self._file_id_key] = doc_id
                    metadata[self._kb_key] = kb_id

                    record_id = str(uuid4())
                    chunk_id = metadata.get("chunk_id", record_id)
                    metadata["chunk_id"] = chunk_id
                    if filename:
                        metadata.setdefault("filename", filename)

                    text_record = {
                        "record_id": record_id,
                        "doc_id": doc_id,
                        "kb_id": kb_id,
                        "content": text,
                        "metadata": metadata,
                        "content_vector": embedding,
                        "file_name_vector": filename_embedding,
                    }
                    state["text_records"].append(text_record)
                    chunk_ids.append(record_id)

                    image_items = self._load_image_items_for_metadata(metadata)
                    if image_items:
                        image_vectors = self._embed_images([item["data"] for item in image_items])
                        for item, image_vector in zip(image_items, image_vectors):
                            if not image_vector:
                                continue
                            image_metadata = dict(metadata)
                            image_metadata["image_name"] = str(item.get("name") or "")
                            if item.get("path"):
                                image_metadata["image_path"] = str(item["path"])
                            state["image_records"].append(
                                {
                                    "record_id": str(uuid4()),
                                    "parent_record_id": record_id,
                                    "doc_id": doc_id,
                                    "kb_id": kb_id,
                                    "content": text,
                                    "metadata": image_metadata,
                                    "picture_vector": image_vector,
                                }
                            )

                    progress = (batch_index * embedding_batch_size + item_index + 1) / max(chunks_num, 1)
                    if progress >= 1.0:
                        progress = 0.99
                    self._emit_callback(
                        callback,
                        progress,
                        f"Indexing document {doc_id} to knowledge base {kb_id}",
                    )

            self._save_state(kb_id, state)
            self._rebuild_indexes(kb_id, state)
            self._emit_callback(callback, 1.0, f"Finished indexing document {doc_id} to knowledge base {kb_id}")
            return chunk_ids

    def _iter_regex_chunks(self, kb_id, doc_ids):
        with self._lock:
            for record in self._load_state(kb_id)["text_records"]:
                if not doc_ids or record.get("doc_id") in doc_ids:
                    yield self._build_chunk(record, 1.0, RETRIEVAL_TYPE_REGEX)

    def search(self, query: str, k: int = 4, **kwargs: Any) -> List[Chunk]:
        if kwargs.get("retrieval_type") == RETRIEVAL_TYPE_REGEX:
            return self._search_regex(query, k, **kwargs)
        kb_id = kwargs.get("kb_id")
        if not kb_id:
            raise ValueError("kb_id is required")

        retrieval_type = kwargs.get("retrieval_type", RETRIEVAL_TYPE_VECTOR)
        retrieval_threshold = kwargs.get("retrieval_threshold", 0.0)
        doc_ids = kwargs.get("doc_ids")
        query_metadata = kwargs.get("metadata") or {}
        start_time = time.perf_counter()
        search_modes: List[str] = []

        with self._lock:
            lock_acquired_time = time.perf_counter()
            load_state_start = time.perf_counter()
            state = self._load_state(kb_id)
            load_state_ms = (time.perf_counter() - load_state_start) * 1000
            text_records = state["text_records"]
            doc_list: List[Chunk] = []
            vector_ms = 0.0
            query_embed_ms = 0.0
            resolve_dim_ms = 0.0
            vector_record_filter_ms = 0.0
            load_index_ms = 0.0
            index_search_ms = 0.0
            text_vector_count = 0
            file_name_vector_count = 0
            text_vector_hits = 0
            file_name_vector_hits = 0
            keyword_ms = 0.0
            keyword_hits_count = 0

            vector_unavailable = False
            if retrieval_type in [RETRIEVAL_TYPE_VECTOR, RETRIEVAL_TYPE_HYBRID]:
                try:
                    vector_start = time.perf_counter()
                    search_modes.append("faiss_vector")
                    if not self._embedding:
                        raise ValueError("_embedding cannot be None for vector retrieval.")
                    query_embed_start = time.perf_counter()
                    query_embedding = self._normalize_vector(self._embedding.embed_query(query))
                    query_embed_ms = (time.perf_counter() - query_embed_start) * 1000
                    if query_embedding is None:
                        raise ValueError("Failed to generate query embedding.")

                    resolve_dim_start = time.perf_counter()
                    text_dim = self._resolve_text_dim(kb_id, state) or int(query_embedding.size)
                    resolve_dim_ms = (time.perf_counter() - resolve_dim_start) * 1000
                    if text_dim:
                        self._dims_length = text_dim
                        vector_record_filter_start = time.perf_counter()
                        text_vector_records = self._cached_records_with_vector(
                            kb_id, text_records, "content_vector", text_dim
                        )
                        file_name_records = self._cached_records_with_vector(
                            kb_id, text_records, "file_name_vector", text_dim
                        )
                        vector_record_filter_ms = (time.perf_counter() - vector_record_filter_start) * 1000
                        text_vector_count = len(text_vector_records)
                        file_name_vector_count = len(file_name_records)

                        load_index_start = time.perf_counter()
                        text_index = self._load_index(kb_id, "text", text_dim)
                        file_name_index = self._load_index(kb_id, "filename", text_dim)
                        load_index_ms = (time.perf_counter() - load_index_start) * 1000

                        index_search_start = time.perf_counter()
                        text_hits = self._search_index(
                            text_index,
                            text_vector_records,
                            query_embedding,
                            k,
                            doc_ids,
                            query_metadata,
                            RETRIEVAL_TYPE_VECTOR,
                        )
                        file_name_hits = self._search_index(
                            file_name_index,
                            file_name_records,
                            query_embedding,
                            k,
                            doc_ids,
                            query_metadata,
                            RETRIEVAL_TYPE_VECTOR,
                        )
                        index_search_ms = (time.perf_counter() - index_search_start) * 1000
                        text_vector_hits = len(text_hits)
                        file_name_vector_hits = len(file_name_hits)
                        doc_list.extend(text_hits)
                        doc_list.extend(file_name_hits)
                    vector_ms = (time.perf_counter() - vector_start) * 1000
                    logger.info(
                        "FAISS retrieval vector phase kb_id=%s records=%s text_vectors=%s filename_vectors=%s text_hits=%s filename_hits=%s query_embed_ms=%.2f resolve_dim_ms=%.2f filter_records_ms=%.2f load_index_ms=%.2f index_search_ms=%.2f total_ms=%.2f",
                        kb_id,
                        len(text_records),
                        text_vector_count,
                        file_name_vector_count,
                        text_vector_hits,
                        file_name_vector_hits,
                        query_embed_ms,
                        resolve_dim_ms,
                        vector_record_filter_ms,
                        load_index_ms,
                        index_search_ms,
                        vector_ms,
                    )

                except Exception as exc:
                    if retrieval_type != RETRIEVAL_TYPE_HYBRID:
                        raise
                    vector_unavailable = True
                    doc_list = []
                    logger.warning("FAISS hybrid vector retrieval unavailable (%s); continuing with keyword retrieval for kb_id=%s", type(exc).__name__, kb_id)

            if retrieval_type in [RETRIEVAL_TYPE_KEYWORD, RETRIEVAL_TYPE_HYBRID]:
                keyword_start = time.perf_counter()
                search_modes.append("keyword_scan")
                keyword_hits: List[Chunk] = []
                allowed_doc_ids = set(doc_ids or [])
                keyword_tokens = self._keyword_tokens(query)
                for record in text_records:
                    if allowed_doc_ids and record.get("doc_id") not in allowed_doc_ids:
                        continue
                    if not self._metadata_matches_filter(record.get("metadata", {}), query_metadata):
                        continue
                    score = self._keyword_score(query, record, keyword_tokens)
                    if score > 0:
                        keyword_hits.append(self._build_chunk(record, score, RETRIEVAL_TYPE_KEYWORD))
                keyword_hits.sort(key=lambda item: item.metadata.get("score", 0.0), reverse=True)
                doc_list.extend(keyword_hits[: max(k * 2, 10)])
                keyword_hits_count = len(keyword_hits)
                keyword_ms = (time.perf_counter() - keyword_start) * 1000
                logger.info(
                    "FAISS retrieval keyword phase kb_id=%s records=%s keyword_hits=%s kept=%s total_ms=%.2f",
                    kb_id,
                    len(text_records),
                    keyword_hits_count,
                    min(keyword_hits_count, max(k * 2, 10)),
                    keyword_ms,
                )

            if vector_unavailable:
                for chunk in doc_list:
                    chunk.metadata["retrieval_fallback"] = "keyword"

            candidate_count = len(doc_list)
            dedupe_start = time.perf_counter()
            doc_list = self._dedupe_chunks(doc_list)
            dedupe_ms = (time.perf_counter() - dedupe_start) * 1000
            deduped_count = len(doc_list)
            rerank_start = time.perf_counter()
            doc_list = self._rerank_reference(query, doc_list)
            rerank_ms = (time.perf_counter() - rerank_start) * 1000
            sort_filter_start = time.perf_counter()
            doc_list.sort(key=lambda item: item.metadata.get("score", item.metadata.get("_score", 0.0)), reverse=True)
            doc_list, doc_len = self._filter_reference_list(
                chunk_list=doc_list,
                top_k=k,
                retrieval_threshold=retrieval_threshold,
            )
            sort_filter_ms = (time.perf_counter() - sort_filter_start) * 1000
            total_elapsed_seconds = time.perf_counter() - start_time
            logger.info(
                "FAISS retrieval post phase kb_id=%s candidates=%s deduped=%s final_hits=%s doc_len=%s dedupe_ms=%.2f rerank_ms=%.2f sort_filter_ms=%.2f lock_wait_ms=%.2f load_state_ms=%.2f vector_ms=%.2f keyword_ms=%.2f total_ms=%.2f",
                kb_id,
                candidate_count,
                deduped_count,
                len(doc_list),
                doc_len,
                dedupe_ms,
                rerank_ms,
                sort_filter_ms,
                (lock_acquired_time - start_time) * 1000,
                load_state_ms,
                vector_ms,
                keyword_ms,
                total_elapsed_seconds * 1000,
            )
            self._log_search_metrics(
                kb_id=kb_id,
                query=query,
                retrieval_type=retrieval_type,
                search_method="+".join(search_modes) or retrieval_type,
                k=k,
                hit_count=len(doc_list),
                elapsed_seconds=total_elapsed_seconds,
            )
            return doc_list, doc_len

    def knn_picture_search(self, query, k: int = 4, **kwargs: Any) -> List[Chunk]:
        kb_id = kwargs.get("kb_id") or kwargs.get("knowledge_base")
        if not kb_id:
            return []

        doc_ids = kwargs.get("doc_ids")
        query_metadata = kwargs.get("metadata") or {}
        with self._lock:
            state = self._load_state(kb_id)
            image_records = self._cached_records_with_vector(
                kb_id, state["image_records"], "picture_vector", self._image_embedding_dim
            )
            if not image_records:
                return []

            pic_embeddings = self._embed_picture_query(query)
            if not pic_embeddings:
                return []
            query_embedding = self._normalize_vector(pic_embeddings[0])
            if query_embedding is None or query_embedding.size != self._image_embedding_dim:
                logger.warning(
                    f"Skipping FAISS picture search due to dimension mismatch: "
                    f"{0 if query_embedding is None else query_embedding.size} != {self._image_embedding_dim}"
                )
                return []

            image_index = self._load_index(kb_id, "image", self._image_embedding_dim)
            chunks = self._search_index(
                image_index,
                image_records,
                query_embedding,
                k,
                doc_ids,
                query_metadata,
                RETRIEVAL_TYPE_VECTOR,
            )
            chunks = self._dedupe_chunks(chunks)
            chunks.sort(key=lambda item: item.metadata.get("score", 0.0), reverse=True)
            return chunks[:k]

    def delete_chunk(self, kb_id: str, chunk_id: str, **kwargs: Any) -> bool:
        doc_id = kwargs.get("doc_id")
        with self._lock:
            state = self._load_state(kb_id)
            removed_records = [
                record
                for record in state["text_records"]
                if self._record_matches(record, chunk_id, doc_id)
            ]
            if not removed_records:
                return False

            removed_record_ids = {record.get("record_id") for record in removed_records}
            state["text_records"] = [
                record
                for record in state["text_records"]
                if record.get("record_id") not in removed_record_ids
            ]
            state["image_records"] = [
                record
                for record in state["image_records"]
                if record.get("parent_record_id") not in removed_record_ids
                and not self._record_matches(record, chunk_id, doc_id)
            ]
            self._save_state(kb_id, state)
            self._rebuild_indexes(kb_id, state)
            return True

    def update_chunk(self, kb_id: str, chunk_id: str, content: str, **kwargs: Any) -> bool:
        if not self._embedding:
            raise ValueError("Embedding function must be provided for updating texts.")

        doc_id = kwargs.get("doc_id")
        with self._lock:
            state = self._load_state(kb_id)
            updated_record_ids = set()
            for record in state["text_records"]:
                if not self._record_matches(record, chunk_id, doc_id):
                    continue
                record["content"] = content
                record["content_vector"] = self._embedding.embed_documents([content])[0]
                metadata = record.setdefault("metadata", {})
                metadata["chunk_id"] = metadata.get("chunk_id") or record.get("record_id")
                metadata["record_id"] = record.get("record_id")
                updated_record_ids.add(record.get("record_id"))

            if not updated_record_ids:
                return False

            for record in state["image_records"]:
                if record.get("parent_record_id") in updated_record_ids:
                    record["content"] = content
            self._save_state(kb_id, state)
            self._rebuild_indexes(kb_id, state)
            return True

    def delete_doc(self, kb_id, doc_id) -> None:
        with self._lock:
            state = self._load_state(kb_id)
            kept_text_records = [record for record in state["text_records"] if record.get("doc_id") != doc_id]
            removed_parent_ids = {
                record["record_id"]
                for record in state["text_records"]
                if record.get("doc_id") == doc_id
            }
            kept_image_records = [
                record
                for record in state["image_records"]
                if record.get("doc_id") != doc_id and record.get("parent_record_id") not in removed_parent_ids
            ]
            state["text_records"] = kept_text_records
            state["image_records"] = kept_image_records
            self._save_state(kb_id, state)
            self._rebuild_indexes(kb_id, state)

    def delete_kb(self, kb_id: str) -> None:
        with self._lock:
            kb_dir = self._kb_dir(kb_id)
            if not os.path.exists(kb_dir):
                self._clear_kb_runtime_caches(kb_id, include_state=True)
                return
            for root, dirs, files in os.walk(kb_dir, topdown=False):
                for file_name in files:
                    os.remove(os.path.join(root, file_name))
                for dir_name in dirs:
                    os.rmdir(os.path.join(root, dir_name))
            os.rmdir(kb_dir)
            self._clear_kb_runtime_caches(kb_id, include_state=True)

    def index_snapshot(self, kb_id, doc_ids=None, fields=None):
        if isinstance(kb_id, list) or kb_id is None:
            kb_id, doc_ids = doc_ids, kb_id
        if not kb_id:
            return {"data": []}

        with self._lock:
            state = self._load_state(kb_id)
            data = []
            allowed_doc_ids = set(doc_ids or [])
            for record in state["text_records"]:
                if allowed_doc_ids and record.get("doc_id") not in allowed_doc_ids:
                    continue
                item = {
                    "_source": {
                        "metadata": {
                            **record.get("metadata", {}),
                            "record_id": record.get("record_id"),
                            "chunk_id": record.get("metadata", {}).get("chunk_id", record.get("record_id")),
                        },
                        self._content_key: record.get("content", ""),
                    }
                }
                data.append(item)

            if fields:
                res_list = []
                for hit in data:
                    metadata = hit["_source"].get("metadata", {})
                    res_item = {key: metadata[key] for key in metadata.keys() if key in fields}
                    res_list.append(res_item)
                return res_list

            return {"data": data}

    def get_all_doc_ids(self, kb_id: str) -> List[str]:
        with self._lock:
            state = self._load_state(kb_id)
            return sorted(
                {
                    record.get("doc_id")
                    for record in state["text_records"]
                    if record.get("doc_id")
                }
            )
