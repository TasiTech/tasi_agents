from datetime import datetime
from contextlib import closing
from time import monotonic
import logging
import base64
import os
from enum import Enum
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any, Dict, Generator, List, Optional

import regex

from src.knowledge_base.kb_defs import Chunk
from src.common.constants import (
    KNOWLEDGE_BASE_KNDB_KEY,
    KNOWLEDGE_BASE_CONTENT_KEY,
    KNOWLEDGE_BASE_FILE_ID_KEY,
    KNOWLEDGE_BASE_FILE_NAME_KEY,
    KNOWLEDGE_BASE_PICTURE_KEY,
    KNOWLEDGE_BASE_SPARSE_VECTOR_KEY,
    KNOWLEDGE_BASE_CONTENT_VECTOR_KEY,
    KNOWLEDGE_BASE_PICTURE_VECTOR_KEY,
    KNOWLEDGE_BASE_FILE_NAME_VECTOR_KEY,
)
from src.common import S3Conn, g_config, logger
from src.knowledge_base.embeddings import (
    OpenAICompatibleEmbedding,
    OpenAICompatibleImageEmbedding,
    OpenAICompatibleReranker,
)


def _config_section_params(section_config: Dict[str, Any]) -> Dict[str, Any]:
    return dict(section_config.get("params") or {})


def _positive_int(value: Any) -> Optional[int]:
    try:
        parsed = int(value)
    except (TypeError, ValueError):
        return None
    return parsed if parsed > 0 else None


class DistanceStrategy(str, Enum):
    """Enumerator of the Distance strategies for calculating distances between vectors."""

    EUCLIDEAN_DISTANCE = "EUCLIDEAN_DISTANCE"
    MAX_INNER_PRODUCT = "MAX_INNER_PRODUCT"
    DOT_PRODUCT = "DOT_PRODUCT"
    JACCARD = "JACCARD"
    COSINE = "COSINE"


class RegexSearchError(ValueError):
    """An invalid or over-budget text retrieval request."""


class BaseDB(ABC):
    def __init__(self, **kwargs):
        self._kb_key = KNOWLEDGE_BASE_KNDB_KEY
        self._content_key = KNOWLEDGE_BASE_CONTENT_KEY
        self._file_id_key = KNOWLEDGE_BASE_FILE_ID_KEY
        self._file_name_key = KNOWLEDGE_BASE_FILE_NAME_KEY
        self._picture_key = KNOWLEDGE_BASE_PICTURE_KEY

        self._content_vector_key = KNOWLEDGE_BASE_CONTENT_VECTOR_KEY
        self._sparse_vector_key = KNOWLEDGE_BASE_SPARSE_VECTOR_KEY
        self._picture_vector_key = KNOWLEDGE_BASE_PICTURE_VECTOR_KEY
        self._file_name_vector_key = KNOWLEDGE_BASE_FILE_NAME_VECTOR_KEY

        self._username = kwargs.get("username", None)
        self._password = kwargs.get("password", None)
        self._client_url = kwargs.get("url", None)
        self._client_key = kwargs.get("key", None)

        self._embedding = None
        self._image_embedding = None
        self._image_embedding_dim = 2048
        self._reranker = None
        self._dims_length = None

    def _init_embedding(self, *, probe_dims: bool = True) -> None:
        embedding_config = g_config.get("embedding", {}) or {}
        model_name = embedding_config.get("model_name")
        params = _config_section_params(embedding_config)
        if not model_name or not (params.get("base_url") or params.get("endpoint")):
            self._embedding = None
            self._dims_length = None
            return

        try:
            self._embedding = OpenAICompatibleEmbedding(
                model_name=model_name,
                params=params,
            )
            self._dims_length = (
                _positive_int(params.get("dimensions"))
                or _positive_int(params.get("dimension"))
                or _positive_int(params.get("embedding_dim"))
            )
            if probe_dims and not self._dims_length:
                self._set_embedding_dims_length()
        except Exception as e:
            logger.warning(f"Initialize embedding failed, fallback to non-embedding mode: {e}")
            self._embedding = None
            self._dims_length = None

    def _init_image_embedding(self) -> None:
        image_config = g_config.get("image", {}) or {}
        model_name = image_config.get("model_name")
        params = _config_section_params(image_config)
        self._image_embedding_dim = int(params.get("embedding_dim", 2048))
        if not model_name or not (params.get("base_url") or params.get("endpoint")):
            self._image_embedding = None
            return

        try:
            self._image_embedding = OpenAICompatibleImageEmbedding(
                model_name=model_name,
                params=params,
            )
            self._image_embedding_dim = self._image_embedding.embedding_dim()
        except Exception as e:
            logger.warning(f"Initialize image embedding failed, fallback to non-image-embedding mode: {e}")
            self._image_embedding = None

    def _embed_images(self, images: Any) -> List[List[float]]:
        if images is None:
            return []
        if not isinstance(images, list):
            images = [images]
        if not self._image_embedding:
            raise ValueError("Image embedding config is required to index or search pictures.")
        return self._image_embedding.embed_images(images)

    def _iter_regex_chunks(self, kb_id: str, doc_ids: set[str]) -> Generator[Chunk, None, None]:
        """Yield text chunks from one knowledge base without a ranked preselection."""
        raise NotImplementedError

    def _search_regex(self, query: str, k: int, *, kb_id: str, doc_ids=None, metadata=None, **_):
        if not kb_id:
            raise RegexSearchError("A knowledge base is required")
        if not query.strip() or len(query) > 512:
            raise RegexSearchError("Regular expression must contain 1 to 512 characters")
        if not 1 <= k <= 100:
            raise RegexSearchError("Regular expression Top K must be between 1 and 100")
        try:
            pattern = regex.compile(query)
        except (regex.error, OverflowError, RecursionError, ValueError) as exc:
            raise RegexSearchError("Invalid regular expression") from exc

        hits = []
        deadline = monotonic() + 10
        # Closing the iterator also releases local locks and remote scrolls on early exit.
        with closing(self._iter_regex_chunks(kb_id, set(doc_ids or []))) as chunks:
            for chunk in chunks:
                remaining = deadline - monotonic()
                if remaining <= 0:
                    raise RegexSearchError("Regular expression search timed out")
                if not chunk.content or not self._metadata_matches_filter(chunk.metadata, metadata):
                    continue
                try:
                    match = pattern.search(chunk.content, timeout=min(0.02, remaining), concurrent=True)
                except TimeoutError as exc:
                    raise RegexSearchError("Regular expression search timed out") from exc
                if match is not None:
                    hits.append(chunk)
                    if len(hits) == k:
                        break
        return self._filter_reference_list(hits, k, 0)

    def _resolve_local_image_path(self, images_dir: str, image_name: str) -> Optional[Path]:
        image_ref = str(image_name or "").strip()
        if not image_ref:
            return None

        image_path = Path(image_ref)
        if image_path.is_absolute() and image_path.exists():
            return image_path

        root = Path(images_dir or "")
        candidates = [
            root / image_ref,
            root.parent / image_ref,
        ]
        for candidate in candidates:
            if candidate.exists():
                return candidate
        return None

    def _load_image_items_for_metadata(self, metadata: Dict[str, Any]) -> List[Dict[str, Any]]:
        chunk_images = metadata.get("images", [])
        if not chunk_images:
            return []

        doc_mode = metadata.get("doc_mode", "")
        images_dir = metadata.get("images_dir", "")
        items: List[Dict[str, Any]] = []
        try:
            if doc_mode == "s3":
                s3_client = S3Conn()
                bucket = str(images_dir or "").rstrip("/")
                for image_name in chunk_images:
                    key = os.path.basename(str(image_name))
                    image = s3_client.get(bucket, key)
                    if image:
                        items.append({"name": image_name, "data": image})
                return items

            if not images_dir:
                return []

            for image_name in chunk_images:
                image_path = self._resolve_local_image_path(images_dir, image_name)
                if not image_path:
                    continue
                with image_path.open("rb") as file_obj:
                    items.append({"name": image_name, "path": str(image_path), "data": file_obj.read()})
        except Exception as e:
            logger.error(f"Error loading chunk images: {e}")
        return items

    def _embed_picture_query(self, query: Any) -> List[List[float]]:
        if isinstance(query, str):
            value = query.strip()
            if value.startswith("data:image/"):
                _, encoded = value.split(",", 1)
                return self._embed_images(base64.b64decode(encoded))
            if value.startswith("http://") or value.startswith("https://") or Path(value).exists():
                return self._embed_images(value)
            if not self._embedding:
                return []
            vector = self._embedding.embed_query(value)
            return [vector] if vector else []
        return self._embed_images(query)

    def _set_embedding_dims_length(self) -> None:
        self._dims_length = None
        if not self._embedding:
            return

        try:
            embedding = self._embedding.embed_query("测试编码长度")
            logger.info(f"get embedding len {len(embedding)}")
            self._dims_length = len(embedding)
            logger.info(f"set embedding dims length {self._dims_length}")
        except Exception as e:
            logging.error(f"get embedding len error {e}")
            self._dims_length = None

    def _init_reranker(self) -> None:
        rerank_config = g_config.get("rerank", {}) or {}
        model_name = rerank_config.get("model_name")
        params = _config_section_params(rerank_config)
        if not model_name or not (params.get("base_url") or params.get("endpoint")):
            self._reranker = None
            return

        try:
            self._reranker = OpenAICompatibleReranker(
                model_name=model_name,
                params=params,
            )
        except Exception as e:
            logger.warning(f"Initialize reranker failed, fallback to non-rerank mode: {e}")
            self._reranker = None

    def _rerank_reference(self, query, chunk_list):
        if self._reranker:
            try:
                return self._reranker.rerank(query, chunk_list)
            except Exception as e:
                logger.warning(f"Rerank failed, fallback to original retrieval order: {e}")
        return chunk_list

    def _log_search_metrics(
        self,
        *,
        kb_id: str,
        query: str,
        retrieval_type: str,
        search_method: str,
        k: int,
        hit_count: int,
        elapsed_seconds: float,
    ) -> None:
        logger.info(
            "Knowledge search completed kb_id=%s retrieval_type=%s method=%s top_k=%s hits=%s elapsed_ms=%.2f query=%r",
            kb_id,
            retrieval_type,
            search_method,
            k,
            hit_count,
            elapsed_seconds * 1000,
            query,
        )

    @abstractmethod
    def add_texts(
        self,
        kb_id,
        doc_id,
        chunks: List[Dict],
        callback=None,
    ) -> List[str]:
        """Run more texts through the embeddings and add to the vectorstore."""

    @abstractmethod
    def search(
        self, query: str, k: int = 4, **kwargs: Any
    ) -> List[Chunk]:
        """Return docs most similar to query."""

    def delete(self, ids: Optional[List[str]] = None, **kwargs: Any) -> Optional[bool]:
        raise NotImplementedError("delete method must be implemented by subclass.")

    def delete_chunk(self, kb_id: str, chunk_id: str, **kwargs: Any) -> bool:
        raise NotImplementedError("delete_chunk method must be implemented by subclass.")

    def update_chunk(self, kb_id: str, chunk_id: str, content: str, **kwargs: Any) -> bool:
        raise NotImplementedError("update_chunk method must be implemented by subclass.")

    @abstractmethod
    def get_all_doc_ids(self, kb_id: str) -> List[str]:
        raise NotImplementedError("get_all_doc_ids method must be implemented by subclass.")

    def _filter_reference_list(self, chunk_list, top_k, retrieval_threshold):
        reference_list = []
        document_len = 0
        try:
            normalized_top_k = int(top_k)
        except (TypeError, ValueError):
            normalized_top_k = 4
        if normalized_top_k <= 0:
            normalized_top_k = 4
        try:
            normalized_threshold = float(retrieval_threshold)
        except (TypeError, ValueError):
            normalized_threshold = 0.0
        for i, doc in enumerate(chunk_list):
            score = doc.metadata.get("score", 0.0)
            try:
                comparable_score = float(score)
            except (TypeError, ValueError):
                comparable_score = 0.0
            if i < normalized_top_k and comparable_score >= normalized_threshold:
                document_len += len(doc.content)
                reference_list.append(
                    {
                        "content": doc.content,
                        "metadata": doc.metadata,
                        "score": score,
                    }
                )

        return reference_list, document_len

    def _metadata_matches_filter(self, metadata: Dict[str, Any], metadata_filter: Optional[Dict[str, Any]]) -> bool:
        if not metadata_filter:
            return True

        for key, expected in metadata_filter.items():
            if expected is None or expected == "":
                continue

            candidate_keys = [key]
            if key == "doc_version":
                candidate_keys.extend(["document_version", "version"])
            elif key in {"document_version", "version"}:
                candidate_keys.append("doc_version")

            actual = next((metadata.get(candidate_key) for candidate_key in candidate_keys if metadata.get(candidate_key) not in (None, "")), None)
            if isinstance(expected, (list, tuple, set)):
                allowed = {str(item).strip() for item in expected if item is not None and str(item).strip()}
                if allowed and str(actual or "").strip() not in allowed:
                    return False
            elif str(actual or "").strip() != str(expected).strip():
                return False

        return True

    def _filter_expired_chunks(self, chunk_list):
        ids = []
        return_list = []
        try:
            for chunk in chunk_list:
                if chunk["metadata"]["chunk_id"] in ids:
                    continue
                if (
                    "validity_end_time" in chunk["metadata"]
                    and chunk["metadata"]["validity_end_time"] is not None
                    and len(chunk["metadata"]["validity_end_time"].strip()) != 0
                ):
                    validity_end_time = datetime.strptime(
                        chunk["metadata"]["validity_end_time"], "%Y-%m-%d %H:%M:%S"
                    )
                    current_date = datetime.now()
                    if validity_end_time < current_date:
                        logging.info(f"this chunk is filtered for overdue: {chunk}")
                        continue
                return_list.append(chunk)
                ids.append(chunk["metadata"]["chunk_id"])
            return return_list
        except Exception as e:
            logging.error(f"parse validity end time failed: {e}")
            return chunk_list
