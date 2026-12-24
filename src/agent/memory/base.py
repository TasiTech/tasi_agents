from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import datetime
import hashlib
import re
from typing import Any, Dict, Iterable, List, Optional

from src.knowledge_base.kb_defs import Chunk


MEMORY_ALLOWED_ROLES = {"user", "assistant"}
MEMORY_MAX_ATOMIC_CHARS = 700
MEMORY_MAX_RESULT_CHARS = 900
MEMORY_MAX_RESULTS_CHARS = 3200
MEMORY_MAX_STORED_CHUNKS = 500
MEMORY_USER_DOC_PREFIX = "mem_user"

_PREFERENCE_PATTERN = re.compile(
    r"(记住|以后|以后都|总是|默认|偏好|喜欢|希望|不要|别|prefer|preference|always|never|remember|default)",
    re.IGNORECASE,
)
_TECHNICAL_PATTERN = re.compile(
    r"(`[^`]+`|[A-Za-z]:\\|/[\w.\-/]+|[\w./-]+\.(py|ts|tsx|js|jsx|md|yaml|yml|toml|json|css)|"
    r"\b(npm|pnpm|uv|pytest|python|node|docker|git|cargo)\b|"
    r"根因|原因|修复|已修复|验证|注意|接口|配置|测试|构建|路径|命令|失败|报错)",
    re.IGNORECASE,
)


def _clip_text(text: str, max_chars: int) -> str:
    if len(text) <= max_chars:
        return text
    return f"{text[:max_chars].rstrip()}\n...[truncated]"


class BaseMemory(ABC):
    def __init__(self, *, user_id: str, memory_dir: str, top_k: int = 5) -> None:
        self.user_id = user_id
        self.memory_dir = memory_dir
        self.top_k = top_k
        self.kb_id = "memory"

    def _normalize_messages(self, messages: Iterable[Dict[str, Any]]) -> List[Dict[str, str]]:
        normalized: List[Dict[str, str]] = []
        for message in messages or []:
            if not isinstance(message, dict):
                continue
            role = str(message.get("role") or "").strip() or "unknown"
            if role not in MEMORY_ALLOWED_ROLES:
                continue
            content = str(message.get("content") or "").strip()
            if not content:
                continue
            normalized.append({"role": role, "content": content})
        return normalized

    def _sanitize_id(self, value: str, default: str = "default_session") -> str:
        normalized = str(value or "").strip()
        if not normalized:
            return default
        sanitized = re.sub(r"[^0-9A-Za-z._\-\u4e00-\u9fff]+", "_", normalized)
        sanitized = sanitized.strip("._")
        return sanitized or default

    def _user_doc_id(self, user_id: str | None = None) -> str:
        return f"{MEMORY_USER_DOC_PREFIX}_{self._sanitize_id(user_id or self.user_id, 'default_user')}"

    def _normalize_memory_key_text(self, text: str) -> str:
        normalized = re.sub(r"\s+", " ", text).strip().lower()
        return normalized[:1000]

    def _memory_key(self, category: str, content: str) -> str:
        key_source = f"{category}:{self._normalize_memory_key_text(content)}"
        return hashlib.sha256(key_source.encode("utf-8")).hexdigest()[:20]

    def _strip_non_memory_blocks(self, text: str) -> str:
        text = re.sub(r"```.*?```", " ", text, flags=re.DOTALL)
        text = re.sub(r"<!--.*?-->", " ", text, flags=re.DOTALL)
        return text

    def _split_memory_units(self, text: str) -> List[str]:
        text = self._strip_non_memory_blocks(text)
        raw_units: List[str] = []
        for line in text.splitlines():
            cleaned = re.sub(r"^\s*(?:[-*+]|\d+[.)])\s*", "", line).strip()
            if not cleaned:
                continue
            if len(cleaned) > MEMORY_MAX_ATOMIC_CHARS:
                raw_units.extend(part.strip() for part in re.split(r"(?<=[。！？!?；;])\s*", cleaned) if part.strip())
            else:
                raw_units.append(cleaned)

        units: List[str] = []
        for unit in raw_units:
            if len(unit) < 8:
                continue
            units.append(_clip_text(unit, MEMORY_MAX_ATOMIC_CHARS))
        return units

    def _classify_user_unit(self, unit: str) -> Optional[str]:
        if _PREFERENCE_PATTERN.search(unit):
            return "preference"
        if _TECHNICAL_PATTERN.search(unit):
            return "project_note"
        return None

    def _classify_assistant_unit(self, unit: str) -> Optional[str]:
        if _PREFERENCE_PATTERN.search(unit):
            return "preference"
        if _TECHNICAL_PATTERN.search(unit):
            return "project_note"
        return None

    def _extract_atomic_memories(self, messages: Iterable[Dict[str, Any]]) -> List[Dict[str, str]]:
        extracted: List[Dict[str, str]] = []
        for message in self._normalize_messages(messages):
            role = message["role"]
            for unit in self._split_memory_units(message["content"]):
                category = self._classify_user_unit(unit) if role == "user" else self._classify_assistant_unit(unit)
                if not category:
                    continue
                prefix = "User preference" if category == "preference" else "Project note"
                extracted.append(
                    {
                        "category": category,
                        "role": role,
                        "content": f"{prefix}: {unit}",
                    }
                )
        return extracted

    def _memory_metadata(
        self,
        *,
        doc_id: str,
        memory_key: str,
        category: str,
        role: str,
        session_id: str | None,
    ) -> Dict[str, Any]:
        timestamp = datetime.utcnow().isoformat(timespec="seconds") + "Z"
        safe_session_id = str(session_id or "default_session").strip() or "default_session"
        return {
            "doc_name": "memory",
            "filename": f"{doc_id}.md",
            "doc_id": doc_id,
            "memory_key": memory_key,
            "category": category,
            "role": role,
            "session_id": safe_session_id,
            "created_at": timestamp,
            "images": [],
        }

    def _build_memory_chunks(
        self,
        messages: Iterable[Dict[str, Any]],
        *,
        user_id: str | None = None,
        session_id: str | None = None,
    ) -> List[Chunk]:
        doc_id = self._user_doc_id(user_id)
        chunks: List[Chunk] = []
        for item in self._extract_atomic_memories(messages):
            content = _clip_text(item["content"], MEMORY_MAX_ATOMIC_CHARS)
            memory_key = self._memory_key(item["category"], content)
            chunks.append(
                Chunk(
                    content=content,
                    metadata=self._memory_metadata(
                        doc_id=doc_id,
                        memory_key=memory_key,
                        category=item["category"],
                        role=item["role"],
                        session_id=session_id,
                    ),
                )
            )
        return self._merge_memory_chunks([], chunks)

    def _chunk_key(self, chunk: Chunk) -> str:
        metadata = dict(chunk.metadata or {})
        key = str(metadata.get("memory_key") or "").strip()
        if key:
            return key
        category = str(metadata.get("category") or "memory")
        return self._memory_key(category, chunk.content)

    def _merge_memory_chunks(self, existing: Iterable[Chunk], new: Iterable[Chunk]) -> List[Chunk]:
        merged: Dict[str, Chunk] = {}
        order: List[str] = []
        for chunk in list(existing or []) + list(new or []):
            content = str(getattr(chunk, "content", "") or "").strip()
            if not content:
                continue
            key = self._chunk_key(chunk)
            if key not in merged:
                order.append(key)
            merged[key] = Chunk(content=_clip_text(content, MEMORY_MAX_ATOMIC_CHARS), metadata=dict(chunk.metadata or {}))

        if len(order) > MEMORY_MAX_STORED_CHUNKS:
            order = order[-MEMORY_MAX_STORED_CHUNKS:]
        return [merged[key] for key in order if key in merged]

    def _wrap_results(self, search_results: List[Dict[str, Any]]) -> Dict[str, List[Dict[str, Any]]]:
        wrapped = []
        used_chars = 0
        for item in search_results or []:
            raw_memory = str(item.get("content", "") or "")
            if not raw_memory:
                continue
            remaining = MEMORY_MAX_RESULTS_CHARS - used_chars
            if remaining <= 0:
                break
            memory = _clip_text(raw_memory, min(MEMORY_MAX_RESULT_CHARS, remaining))
            used_chars += len(memory)
            metadata = dict(item.get("metadata") or {})
            wrapped.append(
                {
                    "memory": memory,
                    "metadata": metadata,
                    "score": item.get("score", metadata.get("score")),
                }
            )
        return {"results": wrapped}

    @abstractmethod
    def add(
        self,
        messages: Iterable[Dict[str, Any]],
        user_id: str | None = None,
        session_id: str | None = None,
    ) -> Dict[str, Any]:
        raise NotImplementedError

    @abstractmethod
    def search(self, query: str, user_id: str | None = None, limit: int | None = None) -> Dict[str, Any]:
        raise NotImplementedError
