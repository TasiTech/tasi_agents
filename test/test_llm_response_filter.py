from src.agent.providers.llm.response import ThinkStreamFilter, strip_think_content


def test_strip_think_content_removes_complete_block() -> None:
    assert strip_think_content("<think>hidden</think>visible") == "visible"


def test_think_stream_filter_removes_split_think_block() -> None:
    stream_filter = ThinkStreamFilter()

    parts = [
        "<th",
        "ink>hidden",
        " text</th",
        "ink>visible",
        " tail",
    ]
    emitted = "".join(stream_filter.feed(part) or "" for part in parts)

    assert emitted == "visible tail"
