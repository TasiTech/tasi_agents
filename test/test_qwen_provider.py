from src.agent.providers.llm.qwen_provider import QwenProvider
from src.agent.providers.llm.registry import get_llm_provider


def test_qwen_provider_builds_dashscope_compatible_url_from_root():
    provider = QwenProvider(
        model_name="qwen-test",
        config={
            "base_url": "https://dashscope.aliyuncs.com",
            "api_key": "test-key",
        },
    )

    assert provider._build_url() == "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions"


def test_qwen_provider_builds_dashscope_compatible_url_from_compatible_mode():
    provider = QwenProvider(
        model_name="qwen-test",
        config={
            "base_url": "https://dashscope.aliyuncs.com/compatible-mode",
            "api_key": "test-key",
        },
    )

    assert provider._build_url() == "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions"


def test_qwen_provider_builds_dashscope_compatible_url_from_v1():
    provider = QwenProvider(
        model_name="qwen-test",
        config={
            "base_url": "https://dashscope.aliyuncs.com/compatible-mode/v1",
            "api_key": "test-key",
        },
    )

    assert provider._build_url() == "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions"


def test_qwen_provider_keeps_openai_compatible_v1_base_url():
    provider = QwenProvider(
        model_name="qwen-test",
        config={
            "base_url": "https://soildapi.com/v1",
            "api_key": "test-key",
        },
    )

    assert provider._build_url() == "https://soildapi.com/v1/chat/completions"


def test_qwen_provider_keeps_full_chat_completions_url():
    provider = QwenProvider(
        model_name="qwen-test",
        config={
            "base_url": "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions",
            "api_key": "test-key",
        },
    )

    assert provider._build_url() == "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions"


def test_qwen_provider_normalizes_legacy_completions_url():
    provider = QwenProvider(
        model_name="qwen-test",
        config={
            "base_url": "http://192.168.12.48:60100/v1/completions",
            "api_key": "test-key",
        },
    )

    assert provider._build_url() == "http://192.168.12.48:60100/v1/chat/completions"


def test_registry_returns_qwen_provider():
    provider = get_llm_provider(
        "qwen-plus",
        llms_config={
            "qwen-plus": {
                "vendor": "qwen",
                "base_url": "https://dashscope.aliyuncs.com",
                "api_key": "test-key",
            }
        },
    )

    assert isinstance(provider, QwenProvider)
