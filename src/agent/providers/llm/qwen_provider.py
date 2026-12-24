from __future__ import annotations

from .openai_provider import OpenAIProvider


class QwenProvider(OpenAIProvider):
    """DashScope/Qwen provider using OpenAI-compatible chat completions."""

    endpoint_path = "/compatible-mode/v1/chat/completions"

    def _build_url(self) -> str:
        base_url = self._normalize_chat_completions_url(self.base_url)
        if base_url.endswith("/chat/completions"):
            return base_url
        if base_url.endswith("/v1"):
            return f"{base_url}/chat/completions"
        if base_url.endswith("/compatible-mode/v1"):
            return f"{base_url}/chat/completions"
        if base_url.endswith("/compatible-mode"):
            return f"{base_url}/v1/chat/completions"
        return f"{base_url}{self.endpoint_path}"
