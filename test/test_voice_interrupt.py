from types import SimpleNamespace

import pytest

from src.apps.bi_streaming_app import BiStreamingApp
from src.apps.gpt_realtime_app import GptRealtimeApp
from src.apps.voice_behavior import normalize_interrupt_text, should_interrupt_message


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("嗯。", False),
        ("好的，请继续。", False),
        ("今天天气怎么样？", True),
        ("别说了！", True),
        ("Uh-huh...", False),
        ("Yes, please continue.", False),
        ("Got it!", False),
        ("What's the weather today?", True),
        ("Please stop talking.", True),
    ],
)
def test_bilingual_interrupt_behavior_is_shared(text: str, expected: bool) -> None:
    message = SimpleNamespace(text=text)

    assert should_interrupt_message(message) is expected
    assert BiStreamingApp.should_interrupt(message) is expected
    assert GptRealtimeApp.should_interrupt(message) is expected


def test_interrupt_normalization_handles_unicode_width_case_and_punctuation() -> None:
    assert normalize_interrupt_text(" ＧＯＴ＿ＩＴ！ ") == "gotit"
