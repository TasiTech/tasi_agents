from __future__ import annotations

from src.common import g_config, logger


class MemoryFactory:
    @classmethod
    def create(cls, *, user_id: str, memory_dir: str, backend: str | None = None):
        memory_config = g_config.get("memory", {}) or {}
        backend = str(backend or memory_config.get("backend", "file")).strip().lower() or "file"
        top_k = int(memory_config.get("top_k", 5))
        embedding_config = g_config.get("embedding", {}) or {}

        if backend == "faiss" and not embedding_config:
            logger.warning("No embedding config found. Force memory backend from faiss to file.")
            backend = "file"

        if backend == "faiss":
            from src.agent.memory.faiss_memory import FaissMemory
            return FaissMemory(user_id=user_id, memory_dir=memory_dir, top_k=top_k)
        if backend == "file":
            from src.agent.memory.file_memory import FileMemory
            return FileMemory(user_id=user_id, memory_dir=memory_dir, top_k=top_k)

        raise KeyError(f"Unsupported memory backend: {backend}")
