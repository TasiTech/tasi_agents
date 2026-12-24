from __future__ import annotations

from typing import Any, Dict, Iterable, List

from src.agent.memory.base import BaseMemory
from src.knowledge_base.kb_defs import Chunk
from src.knowledge_base.knowledge_databases.faiss_db import FaissDB


class FaissMemory(BaseMemory):
    def __init__(self, *, user_id: str, memory_dir: str, top_k: int = 5) -> None:
        super().__init__(user_id=user_id, memory_dir=memory_dir, top_k=top_k)
        self._db = FaissDB(persist_directory=memory_dir)

    def _existing_doc_chunks(self, doc_id: str) -> List[Chunk]:
        snapshot = self._db.index_snapshot(self.kb_id, [doc_id], None)
        chunks: List[Chunk] = []
        for item in snapshot.get("data") or []:
            source = item.get("_source") or {}
            metadata = dict(source.get("metadata") or {})
            for key in ("score", "_score", "retrieval_type"):
                metadata.pop(key, None)
            chunks.append(Chunk(content=str(source.get("content") or ""), metadata=metadata))
        return chunks

    def add(
        self,
        messages: Iterable[Dict[str, Any]],
        user_id: str | None = None,
        session_id: str | None = None,
    ) -> Dict[str, Any]:
        doc_id = self._user_doc_id(user_id)
        new_chunks = self._build_memory_chunks(messages, user_id=user_id, session_id=session_id)
        if not new_chunks:
            return {"results": []}
        chunks = self._merge_memory_chunks(self._existing_doc_chunks(doc_id), new_chunks)
        self._db.delete_doc(self.kb_id, doc_id)
        ids = self._db.add_texts(kb_id=self.kb_id, doc_id=doc_id, chunks=chunks, callback=None)
        return {"results": [{"id": doc_id, "storage_ids": ids}]}

    def search(self, query: str, user_id: str | None = None, limit: int | None = None) -> Dict[str, Any]:
        hits, _ = self._db.search(
            query=query,
            kb_id=self.kb_id,
            k=limit or self.top_k,
            retrieval_type="rt_hybrid",
            retrieval_threshold=0.0,
            doc_ids=[self._user_doc_id(user_id)],
        )
        return self._wrap_results(hits)
