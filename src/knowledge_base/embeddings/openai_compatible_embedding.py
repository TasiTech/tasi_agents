from typing import Any, Dict, List

from .base_embedding import Embedding
from .openai_compatible_client import OpenAICompatibleClient


class OpenAICompatibleEmbedding(Embedding):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        if not self._model_name:
            raise ValueError("embedding.model_name is required.")
        self._client = OpenAICompatibleClient(self._params, default_endpoint_path="embeddings")

    def embed_query(self, text: str) -> List[float]:
        """Embed query text."""
        return self.embed_documents([text])[0]

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        body = self._client.request_body(self._model_name, {"input": texts})
        return self._parse_response(self._client.request(body), expected_count=len(texts))

    def _parse_response(self, payload: Any, expected_count: int) -> List[List[float]]:
        if not isinstance(payload, dict) or not isinstance(payload.get("data"), list):
            raise ValueError("OpenAI-compatible embeddings response must contain a data list.")

        data = sorted(payload["data"], key=lambda item: item.get("index", 0))
        embeddings = [item.get("embedding") for item in data]
        if len(embeddings) != expected_count or any(not isinstance(item, list) for item in embeddings):
            raise ValueError("OpenAI-compatible embeddings response size does not match request input.")
        return embeddings
