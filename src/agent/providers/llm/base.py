from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, Iterable, Optional


class BaseLLMProvider(ABC):
    DEFAULT_TIMEOUT_SECONDS = 60.0
    DEFAULT_STREAM_TIMEOUT_SECONDS = 300.0

    def __init__(self, *, model_name: str, config: dict[str, Any]) -> None:
        self.config = config
        self.model_name = model_name
        self.base_url = config.get("base_url", "")
        self.api_key = config.get("api_key", "")
        self.timeout = self._coerce_timeout(config.get("timeout"), self.DEFAULT_TIMEOUT_SECONDS)
        self.stream_timeout = self._coerce_timeout(
            config.get("stream_timeout"),
            max(self.timeout, self.DEFAULT_STREAM_TIMEOUT_SECONDS),
        )
        self.max_retries = max(0, int(config.get("max_retries", 2) or 0))
        self.retry_delay = max(0.0, float(config.get("retry_delay", 1.0) or 0.0))
        self.retry_backoff = max(1.0, float(config.get("retry_backoff", 2.0) or 1.0))
        self.retry_status_codes = {
            int(code)
            for code in config.get("retry_status_codes", [408, 429, 500, 502, 503, 504])
        }
        self.supports_response_format = bool(config.get("supports_response_format", True))
        self.retry_without_response_format_on_timeout = bool(
            config.get("retry_without_response_format_on_timeout", True)
        )

    @abstractmethod
    def chat_completion(
        self,
        *,
        messages: list[dict[str, Any]],
        stream: bool,
        tools: Optional[list[dict[str, Any]]] = None,
        tool_choice: Optional[str] = None,
        response_format: Optional[dict[str, Any]] = None,
        timeout: Optional[float] = None,
        **kwargs: Any,
    ) -> Any:
        raise NotImplementedError

    def close(self) -> None:
        return None

    async def aclose(self) -> None:
        self.close()

    def _resolve_timeout(self, timeout: Optional[float]) -> Optional[float]:
        if timeout is not None:
            return timeout
        return self.timeout

    def _resolve_request_timeout(self, timeout: Optional[float], *, stream: bool) -> Optional[float]:
        resolved_timeout = self._resolve_timeout(timeout)
        if not stream or resolved_timeout is None:
            return resolved_timeout
        return max(float(resolved_timeout), self.stream_timeout)

    @staticmethod
    def _coerce_timeout(value: Any, default: float) -> float:
        if value in (None, ""):
            return default
        try:
            parsed = float(value)
        except (TypeError, ValueError):
            return default
        if parsed <= 0:
            return default
        return parsed

    def _retry_delay_for_attempt(self, retry_index: int) -> float:
        return self.retry_delay * (self.retry_backoff ** retry_index)

    @staticmethod
    def _normalize_messages(messages: Iterable[dict[str, Any]]) -> list[dict[str, Any]]:
        normalized: list[dict[str, Any]] = []
        for message in messages:
            if not isinstance(message, dict):
                continue
            normalized.append(dict(message))
        return normalized
