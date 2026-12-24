from src.doc_processor.parser.image_captioner import ImageCaptioner


def test_image_captioner_forwards_generation_params(monkeypatch) -> None:
    captured = {}

    def fake_request(self, body):
        captured["body"] = body
        return {"choices": [{"message": {"content": "caption"}}]}

    monkeypatch.setattr(
        "src.knowledge_base.embeddings.openai_compatible_client.OpenAICompatibleClient.request",
        fake_request,
    )

    captioner = ImageCaptioner(
        model_name="Qwen/Qwen3-32B",
        params={
            "endpoint": "http://127.0.0.1:60100/v1/chat/completions",
            "temperature": 0.2,
            "max_tokens": 256,
            "enable_thinking": False,
        },
    )

    assert captioner.caption_bytes(b"fake image", mime_type="image/png") == "caption"
    assert captured["body"]["model"] == "Qwen/Qwen3-32B"
    assert captured["body"]["temperature"] == 0.2
    assert captured["body"]["max_tokens"] == 256
    assert captured["body"]["enable_thinking"] is False
