import time
from typing import Any, List

from src.common import logger
from src.knowledge_base.kb_defs import Chunk

from .base_reranker import Reranker
from .openai_compatible_client import OpenAICompatibleClient


class OpenAICompatibleReranker(Reranker):
    def __init__(self, model_name: str, params: dict):
        self.model_name = model_name
        self.params = self._normalize_params(model_name, params)
        if not self.model_name:
            raise ValueError("rerank.model_name is required.")
        self._client = OpenAICompatibleClient(self.params, default_endpoint_path="rerank")

    def _normalize_params(self, model_name: str, params: dict) -> dict:
        next_params = dict(params or {})
        if str(model_name).strip() != "qwen3-rerank":
            return next_params

        base_url = str(next_params.get("base_url") or "").strip().rstrip("/")
        endpoint = str(next_params.get("endpoint") or "").strip()
        if endpoint:
            return next_params

        if base_url.endswith("/compatible-mode/v1") or base_url.endswith("/compatible-mode/v1/rerank"):
            compatible_base = base_url.replace("/compatible-mode/v1", "/compatible-api/v1")
            if compatible_base.endswith("/rerank"):
                compatible_base = compatible_base[: -len("/rerank")]
            next_params["base_url"] = compatible_base
            next_params["endpoint"] = f"{compatible_base}/reranks"
        elif base_url.endswith("/compatible-api/v1"):
            next_params["endpoint"] = f"{base_url}/reranks"
        return next_params

    def rerank(self, query: str, docs_list: List[Chunk]) -> List[Chunk]:
        if not docs_list:
            return docs_list

        start = time.time()
        body = self._client.request_body(
            self.model_name,
            {
                "query": query,
                "documents": [doc.content for doc in docs_list],
            },
        )
        scores = self._parse_response(self._client.request(body), expected_count=len(docs_list))
        logger.info("rerank time: %s", time.time() - start)
        logger.info("rerank scores: %s", scores)

        for index, doc in enumerate(docs_list):
            doc.metadata["score"] = scores[index]
        return docs_list

    def _parse_response(self, payload: Any, expected_count: int) -> List[float]:
        if isinstance(payload, dict):
            payload = payload.get("results") or payload.get("data")
        if not isinstance(payload, list):
            raise ValueError("OpenAI-compatible rerank response must contain results or data.")

        sorted_results = sorted(payload, key=lambda item: item.get("index", 0))
        scores = [item.get("relevance_score", item.get("score")) for item in sorted_results]
        if len(scores) != expected_count or any(score is None for score in scores):
            raise ValueError("OpenAI-compatible rerank response size does not match request documents.")
        return [float(score) for score in scores]
