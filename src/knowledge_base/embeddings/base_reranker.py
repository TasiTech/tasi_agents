from abc import ABC, abstractmethod
from typing import List

from src.knowledge_base.kb_defs import Chunk


class Reranker(ABC):
    @abstractmethod
    def rerank(self, query: str, docs_list: List[Chunk]) -> List[Chunk]:
        """Return documents with updated rerank scores."""
