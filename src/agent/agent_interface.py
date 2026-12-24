from __future__ import annotations

from typing import Any, Iterable, Optional, Protocol, runtime_checkable

from src.common.messages import ChunkMessage


@runtime_checkable
class Agent(Protocol):
    """Minimal runtime contract shared by agent implementations."""

    name: str

    @property
    def description(self) -> str:
        ...

    def generate(
        self,
        query: str,
        history: Optional[list[dict[str, Any]]] = None,
    ) -> Iterable[ChunkMessage]:
        ...

    async def close(self) -> None:
        ...
