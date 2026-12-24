from src.common.messages import AppRequestMessage


def test_chat_request_merges_top_level_reasoning_switch_into_agent_args() -> None:
    req = AppRequestMessage(
        reasoning_enabled=False,
        agent_args={"language": "Chinese"},
    )

    assert req.merged_agent_args() == {
        "language": "Chinese",
        "reasoning_enabled": False,
    }


def test_chat_request_agent_args_override_top_level_reasoning_switch() -> None:
    req = AppRequestMessage(
        reasoning_enabled=False,
        agent_args={"reasoning_enabled": True},
    )

    assert req.merged_agent_args()["reasoning_enabled"] is True
