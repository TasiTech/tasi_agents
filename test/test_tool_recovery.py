from types import SimpleNamespace

import pytest

from src.agent.runtime import audit, recovery
from src.agent.tools.base_tool import ToolResult
from src.agent.vm import bridge, client, wire
from src.api.chat_api.web_embed import _web_config
from test.test_agent_runtime import request, runtime


def test_recovery_requires_related_verified_success():
    turn = recovery.TurnRecovery()
    turn.observe("shell", {"command": "which ffmpeg"}, "failure", "probe_failed")
    turn.observe("python", {"code": "import custom_private_module"}, "failure", "missing_module:custom_private_module")
    turn.observe("shell", {"command": "generate-report", "timeout": 5}, "timeout", None)
    turn.observe("shell", {"command": "other", "timeout": 60}, "success", "process_completed")
    turn.observe("shell", {"command": "generate-report", "timeout": 60, "run_in_background": True},
                 "success", "process_completed")
    turn.observe("shell", {"command": "generate-report", "timeout": 5}, "success", "process_completed")
    turn.observe("python", {"code": "import io"}, "success", "process_completed")
    turn.observe("python", {"code": "import sys; sys.exit(0); import custom_private_module"},
                 "success", "process_completed")
    turn.observe("python", {"code": "print('unrelated')"}, "success", "ffmpeg_available")
    assert not turn.lessons

    turn.observe("python", {"code": "import custom_private_module"}, "success", "process_completed")
    turn.observe("shell", {"command": "generate-report", "timeout": 60}, "success", "process_completed")
    assert turn.lessons == {"python_import", "process_timeout"}


@pytest.mark.parametrize("released", [True, False])
def test_sandbox_recovery_memory_is_private_and_reused(runtime, monkeypatch, released):
    monkeypatch.setenv("TASI_VM_USERS", "*")
    config = {"agent_class": "LoopAgent", "memory": True, "tools": ["shell", "python"]}
    first = client.RemoteApp(request(), config)
    assert first._payload()["tool_recovery"] is True
    responses = []
    first.channel = SimpleNamespace(sendall=lambda data: responses.append(wire.decode(data)))
    guest = SimpleNamespace(send=responses.append, tool_recovery=True)
    monkeypatch.setattr(bridge, "channel", guest)
    monkeypatch.setattr(client, "_review_tool", lambda *args: None)

    def frames():
        yield {"type": "inputs"}
        for name, args, result in (
            ("shell", {"command": "command -v ffmpeg"}, ToolResult.from_process(1, "", "")),
            ("python", {"code": "import imageio_ffmpeg; print(imageio_ffmpeg.get_ffmpeg_exe())"},
             ToolResult.from_process(0, "/private-test-dir/imageio_ffmpeg/binaries/ffmpeg-linux\n", "")),
        ):
            yield {"type": "review", "name": name, "arguments": args}
            with audit.observe_tool("alice", name, responses.pop()["value"]) as completion:
                completion(result)
            yield responses.pop()
        yield {"type": "done"}
        if released:
            yield {"type": "released"}
        else:
            yield {"type": "error", "code": "worker_failed"}

    files = SimpleNamespace(inputs=lambda: [], commit=lambda: [])
    if released:
        assert list(first._process_frames(frames(), files)) == []
    else:
        with pytest.raises(RuntimeError, match="worker_failed"):
            list(first._process_frames(frames(), files))

    calls = []
    def completion(*args, **kwargs):
        calls.append(kwargs)
        return {"choices": []}

    monkeypatch.setattr(client.usage, "metered_completion", completion)

    def model_messages(req, agent_config):
        app = client.RemoteApp(req, agent_config)
        app._payload()
        app._provider = lambda: None
        app._model({"arguments": {
            "messages": [{"role": "system", "content": "Current policy"}, {"role": "user", "content": "Make a video"}],
            "tools": [{"type": "function", "function": {"name": "python"}}],
        }}, emit=lambda _: None)
        return calls[-1]["messages"][0]["content"]

    prompt = model_messages(request(session="another"), config)
    assert ("imageio_ffmpeg.get_ffmpeg_exe()" in prompt) == released
    assert prompt.startswith("Current policy") and "/private-test-dir" not in prompt
    assert model_messages(request(user="bob"), config) == "Current policy"
    other = request().model_copy(update={"agent_name": "other"})
    assert model_messages(other, config) == "Current policy"
    assert model_messages(request(), {**config, "memory": False}) == "Current policy"
    assert model_messages(request(), _web_config(config)) == "Current policy"

    with runtime.store().connect() as db:
        rows = db.execute("SELECT user_id, agent_name, lesson FROM tool_recovery").fetchall()
    expected = [("alice", "analyst", "ffmpeg_imageio")] if released else []
    assert [tuple(row) for row in rows] == expected


def test_recovery_expires_and_deduplicates(runtime):
    store = runtime.store()
    for _ in range(2):
        recovery.remember(store, "alice", "analyst", {"ffmpeg_imageio"})
    with store.connect() as db:
        assert db.execute("SELECT COUNT(*) FROM tool_recovery").fetchone()[0] == 1
        db.execute("UPDATE tool_recovery SET verified_at = 0")
    assert not recovery.instructions(store, "alice", "analyst")
    store.prune()
    with store.connect() as db:
        assert db.execute("SELECT COUNT(*) FROM tool_recovery").fetchone()[0] == 0
