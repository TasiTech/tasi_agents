from __future__ import annotations

from typing import Any, Dict, Iterable

from src.common import g_config, logger
from src.agent.memory.factory import MemoryFactory


class Memory:
    def __init__(self, config: Dict[str, Any] | None = None) -> None:
        self.config = config or {}
        self._backend = None

    @classmethod
    def from_config(cls, config: Dict[str, Any] | None = None) -> "Memory":
        return cls(config=config)

    def _ensure_backend(self, user_id: str | None = None):
        if self._backend is not None:
            return self._backend

        normalized_user_id = str(user_id or "default_user").strip() or "default_user"
        memory_config = g_config.get("memory", {}) or {}
        vector_store_config = (self.config or {}).get("vector_store", {}).get("config", {})
        vector_store_provider = str((self.config or {}).get("vector_store", {}).get("provider", "")).strip().lower()
        memory_dir = vector_store_config.get("path")
        if not memory_dir:
            memory_dir = memory_config.get("path")
        if not memory_dir:
            memory_dir = "./data/memory"

        backend = vector_store_provider or str(memory_config.get("backend", "file")).strip().lower() or "file"
        self._backend = MemoryFactory.create(
            user_id=normalized_user_id,
            memory_dir=str(memory_dir),
            backend=backend,
        )
        logger.info("Initialized local Memory backend for user %s at %s", normalized_user_id, memory_dir)
        return self._backend

    def add(
        self,
        messages: Iterable[Dict[str, Any]],
        user_id: str | None = None,
        session_id: str | None = None,
    ) -> Dict[str, Any]:
        backend = self._ensure_backend(user_id=user_id)
        return backend.add(messages, user_id=user_id, session_id=session_id)

    def search(self, query: str, user_id: str | None = None) -> Dict[str, Any]:
        backend = self._ensure_backend(user_id=user_id)
        return backend.search(query, user_id=user_id)
