from abc import ABC, abstractmethod
from typing import List
from src.common import logger

class Embedding(ABC):
    """Interface for embedding models."""
    def __init__(self,  **kargs):
        self._model_name = kargs.get("model_name", None)
        self._params = dict(kargs.get("params") or {})
        self._timeout = self._params.get("timeout", kargs.get("timeout", 60))
        logger.info("Initialized embedding model %s", self._model_name)

    @abstractmethod
    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        """Embed search docs."""

    @abstractmethod
    def embed_query(self, text: str) -> List[float]:
        """Embed query text."""

    async def aembed_documents(self, texts: List[str]) -> List[List[float]]:
        """Asynchronous Embed search docs."""
        raise NotImplementedError

    async def aembed_query(self, text: str) -> List[float]:
        """Asynchronous Embed query text."""
        raise NotImplementedError
