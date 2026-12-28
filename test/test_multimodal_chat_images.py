from __future__ import annotations

from pathlib import Path

from src.agent.base_agent import BaseAgent
from src.common.citations import citations_from_session_context


def _bare_agent() -> BaseAgent:
    agent = object.__new__(BaseAgent)
    agent.user_id = "user1"
    agent.max_conversation_docs = 10
    agent.max_conversation_images = 6
    agent.max_conversation_image_bytes = 8 * 1024 * 1024
    return agent


def test_direct_message_image_becomes_multimodal_user_content() -> None:
    agent = _bare_agent()
    agent._current_images = ["ZmFrZS1pbWFnZQ=="]

    messages = agent._build_messages("describe it", "system prompt", history=[])

    content = messages[-1]["content"]
    assert isinstance(content, list)
    assert content[0]["type"] == "text"
    assert content[1] == {
        "type": "image_url",
        "image_url": {"url": "data:image/png;base64,ZmFrZS1pbWFnZQ=="},
    }


def test_session_image_attachment_becomes_multimodal_user_content(tmp_path: Path, monkeypatch) -> None:
    image_path = tmp_path / "photo.png"
    image_path.write_bytes(b"fake-image")
    doc_info = {
        "doc_name": "photo.png",
        "doc_type": "image",
        "content_type": "image/png",
        "doc_store_mode": "local",
        "doc_location": str(image_path),
    }

    from src.common import session_documents

    monkeypatch.setattr(session_documents.database_client, "hget", lambda key, doc_id: doc_info)

    agent = _bare_agent()
    history = [
        {
            "type": "session_context",
            "text": "uploaded image",
            "extra": {
                "attachments": [
                    {"doc_id": "doc1", "filename": "photo.png", "kind": "image"},
                ],
            },
        }
    ]

    messages = agent._build_messages("what is in the image?", "system prompt", history=history)

    content = messages[-1]["content"]
    assert isinstance(content, list)
    source, = citations_from_session_context(history)
    image_index = next(index for index, part in enumerate(content) if part["type"] == "image_url")
    assert content[image_index - 1] == {
        "type": "text", "text": f"Citation ID: {source['id']} | Session image attachment: photo.png",
    }
    assert content[image_index] == {
        "type": "image_url", "image_url": {"url": "data:image/png;base64,ZmFrZS1pbWFnZQ=="},
    }
