from src.audio import audio_client_factory as factory_module
from src.audio.audio_client_factory import AudioClientFactory


class _FakeAudioClient:
    def __init__(self, asr_config=None, tts_config=None) -> None:
        self.config = dict(asr_config or tts_config or {})
        self.language = self.config.get("language", "auto")
        self.stop_called = 0
        self.close_called = 0

    def stop(self) -> None:
        self.stop_called += 1

    def close(self) -> None:
        self.close_called += 1


def _reset_factory_state() -> None:
    factory_module._active_asr_clients.clear()
    factory_module._active_tts_clients.clear()
    while not factory_module._asr_client_pool.empty():
        factory_module._asr_client_pool.get()
    while not factory_module._tts_client_pool.empty():
        factory_module._tts_client_pool.get()


def test_release_asr_client_untracks_and_closes_non_pooled_client(monkeypatch) -> None:
    _reset_factory_state()
    monkeypatch.setattr(factory_module, "use_pool", False)
    monkeypatch.setattr(factory_module, "_get_asr_client_class", lambda: _FakeAudioClient)

    client = AudioClientFactory.load_asr_client(asr_config_overrides={"language": "Chinese"})
    assert factory_module._active_asr_clients[id(client)] is client

    AudioClientFactory.release_asr_client(client)

    assert id(client) not in factory_module._active_asr_clients
    assert client.close_called == 1


def test_shutdown_all_closes_active_and_pooled_audio_clients(monkeypatch) -> None:
    _reset_factory_state()
    monkeypatch.setattr(factory_module, "use_pool", True)
    active_asr = _FakeAudioClient()
    pooled_tts = _FakeAudioClient()
    factory_module._active_asr_clients[id(active_asr)] = active_asr
    factory_module._tts_client_pool.put(pooled_tts)

    AudioClientFactory.shutdown_all()

    assert factory_module._active_asr_clients == {}
    assert factory_module._active_tts_clients == {}
    assert factory_module._tts_client_pool.empty()
    assert active_asr.stop_called == 1
    assert active_asr.close_called == 1
    assert pooled_tts.stop_called == 1
    assert pooled_tts.close_called == 1


def test_tts_uses_latest_config_after_settings_reload(monkeypatch) -> None:
    _reset_factory_state()
    monkeypatch.setattr(factory_module, "use_pool", False)
    monkeypatch.setattr(factory_module, "tts_config", {"model": "old-model"})
    monkeypatch.setitem(factory_module.g_config, "tts", {"model": "qwen3-tts-flash-realtime"})
    monkeypatch.setattr(factory_module, "_get_tts_client_class", lambda config: _FakeAudioClient)
    client = AudioClientFactory.load_tts_client()
    try:
        assert client.config["model"] == "qwen3-tts-flash-realtime"
    finally:
        AudioClientFactory.release_tts_client(client)


def test_tts_explicit_override_still_takes_priority(monkeypatch) -> None:
    _reset_factory_state()
    monkeypatch.setattr(factory_module, "use_pool", False)
    monkeypatch.setitem(factory_module.g_config, "tts", {"model": "base-model"})
    monkeypatch.setattr(factory_module, "_get_tts_client_class", lambda config: _FakeAudioClient)
    client = AudioClientFactory.load_tts_client(tts_config_overrides={"model": "override-model"})
    try:
        assert client.config["model"] == "override-model"
    finally:
        AudioClientFactory.release_tts_client(client)


def test_asr_uses_latest_config_after_settings_reload(monkeypatch) -> None:
    _reset_factory_state()
    monkeypatch.setattr(factory_module, "use_pool", False)
    monkeypatch.setattr(factory_module, "asr_config", {"vad_silence_ms": 200})
    monkeypatch.setitem(factory_module.g_config, "asr", {"vad_silence_ms": 800})
    monkeypatch.setattr(factory_module, "_get_asr_client_class", lambda: _FakeAudioClient)
    client = AudioClientFactory.load_asr_client()
    try:
        assert client.config["vad_silence_ms"] == 800
    finally:
        AudioClientFactory.release_asr_client(client)
