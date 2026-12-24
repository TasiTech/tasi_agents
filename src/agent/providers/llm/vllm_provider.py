from .openai_provider import OpenAIProvider


class VLLMProvider(OpenAIProvider):
    def _default_reasoning_mode_payload(self, enabled: bool) -> dict:
        chat_template_kwargs = {}
        extra_body = self.config.get("extra_body")
        if isinstance(extra_body, dict) and isinstance(extra_body.get("chat_template_kwargs"), dict):
            chat_template_kwargs.update(extra_body["chat_template_kwargs"])
        chat_template_kwargs["enable_thinking"] = enabled
        return {"chat_template_kwargs": chat_template_kwargs}
