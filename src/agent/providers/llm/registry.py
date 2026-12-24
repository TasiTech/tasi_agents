from __future__ import annotations

from typing import Any

from .base import BaseLLMProvider
from .codex_provider import CodexProvider
from .deepseek_provider import DeepSeekProvider
from .openai_provider import OpenAIProvider
from .qwen_provider import QwenProvider
from .vllm_provider import VLLMProvider
from src.common import g_config


_COMPATIBLE_PROVIDER_MAP = {
    "openai": "openai",
    "codex": "codex",
    "vllm": "vllm",
    "deepseek": "deepseek",
    "qwen": "qwen",
    "kimi": "openai",
    "moonshot": "openai",
    "glm": "openai",
    "zhipu": "openai",
    "stepfun": "openai",
    "doubao": "openai",
    "siliconflow": "openai",
}

_PROVIDER_CLASSES = {
    "openai": OpenAIProvider,
    "codex": CodexProvider,
    "deepseek": DeepSeekProvider,
    "qwen": QwenProvider,
    "vllm": VLLMProvider,
}

_PROVIDER_CACHE: dict[str, BaseLLMProvider] = {}


def get_llm_provider(model_name: str, llms_config: dict[str, Any] | None = None) -> BaseLLMProvider:
    if model_name in _PROVIDER_CACHE:
        return _PROVIDER_CACHE[model_name]

    llms = llms_config or g_config.get("llms", {})
    if model_name not in llms:
        raise ValueError(f"LLM config '{model_name}' not found.")
    model_config = llms.get(model_name)
    if not isinstance(model_config, dict):
        raise ValueError(f"LLM config '{model_name}' is invalid.")

    provider_name = model_config.get("provider") or model_config.get("vendor") or "openai"
    normalized_provider = _COMPATIBLE_PROVIDER_MAP.get(str(provider_name).lower(), "openai")
    provider_cls = _PROVIDER_CLASSES[normalized_provider]
    provider = provider_cls(model_name=model_name, config=model_config)
    _PROVIDER_CACHE[model_name] = provider
    return provider
