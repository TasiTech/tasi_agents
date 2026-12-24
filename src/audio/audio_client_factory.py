import threading
from queue import Queue
from signal import SIG_DFL, SIGINT, signal

from src.common import g_config, logger

use_pool = False

asr_config = g_config.get("asr", None)
tts_config = g_config.get("tts", None)

ASR_POOL_SIZE = 1
TTS_POOL_SIZE = 1

_asr_client_pool = Queue()
_tts_client_pool = Queue()

_asr_pool_lock = threading.Lock()
_tts_pool_lock = threading.Lock()
_active_asr_clients = {}
_active_tts_clients = {}


def _track_active_client(active_clients, lock, client):
    with lock:
        active_clients[id(client)] = client


def _untrack_active_client(active_clients, lock, client):
    with lock:
        active_clients.pop(id(client), None)


def _close_client(client, label):
    try:
        if hasattr(client, "stop"):
            client.stop()
        if hasattr(client, "close"):
            client.close()
    except Exception as exc:
        logger.warning("Failed to close %s audio client during shutdown: %s", label, exc)


def _drain_queue(client_queue):
    clients = []
    while not client_queue.empty():
        clients.append(client_queue.get())
    return clients


def _redact_config(config):
    safe_config = dict(config or {})
    for key in ("api_key", "apikey", "access_key", "secret_key", "token"):
        if safe_config.get(key):
            safe_config[key] = "***"
    return safe_config


def _get_asr_client_class():
    asr_type = (g_config.get("asr") or {}).get("type", "ali")
    asr_type = str(asr_type).lower()
    if asr_type in {"qwen-asr-realtime"}:
        from src.audio.ali_qwen_stream_asr_client import AliQwenStreamAsrClient

        return AliQwenStreamAsrClient
    if asr_type in {"openai-asr", "vllm-asr"}:
        from src.audio.openai_asr_client import OpenAIAsrClient

        return OpenAIAsrClient
    from src.audio.ali_qwen_asr_client import AliQwenAsrClient

    return AliQwenAsrClient


def _init_asr_pool():
    client_cls = _get_asr_client_class()
    for _ in range(ASR_POOL_SIZE):
        _asr_client_pool.put(client_cls(asr_config=asr_config))


def _get_tts_client_class(effective_tts_config=None):
    tts_type = (effective_tts_config or tts_config or {}).get("type", "ali")
    tts_type = str(tts_type).lower()
    if tts_type in {"qwen-tts-realtime"}:
        from src.audio.ali_qwen_stream_tts_client import AliQwenStreamTtsClient

        return AliQwenStreamTtsClient
    if tts_type in {"openai-tts", "vllm-tts"}:
        from src.audio.openai_tts_client import OpenAITtsClient

        return OpenAITtsClient
    from src.audio.ali_qwen_tts_client import AliQwenTtsClient

    return AliQwenTtsClient


def _init_tts_pool():
    client_cls = _get_tts_client_class(tts_config)
    for _ in range(TTS_POOL_SIZE):
        _tts_client_pool.put(client_cls(tts_config=tts_config))


def signal_handler(sig, frame):
    logger.info("Signal received, cleaning up audio clients...")
    AudioClientFactory.shutdown_all()
    logger.info("Cleanup complete. Exiting.")
    signal(SIGINT, SIG_DFL)


if use_pool:
    _init_asr_pool()
    _init_tts_pool()
    signal(SIGINT, signal_handler)


class AudioClientFactory(object):
    @classmethod
    def load_asr_client(cls, asr_callback=None, asr_config_overrides=None):
        effective_asr_config = dict(g_config.get("asr") or {})
        if asr_config_overrides:
            effective_asr_config.update(
                {key: value for key, value in asr_config_overrides.items() if value is not None}
            )
        logger.info(f"Loading ASR client with config: {_redact_config(effective_asr_config)}")
        client = None
        if use_pool:
            with _asr_pool_lock:
                if not _asr_client_pool.empty():
                    client = _asr_client_pool.get()

        if client is None:
            client_cls = _get_asr_client_class()
            client = client_cls(asr_config=effective_asr_config)
        else:
            client.config.update(effective_asr_config)
            client.language = effective_asr_config.get("language", getattr(client, "language", "auto"))
        if asr_callback:
            client.result_callback = asr_callback
        _track_active_client(_active_asr_clients, _asr_pool_lock, client)
        return client

    @classmethod
    def release_asr_client(cls, client):
        if client is None:
            return
        _untrack_active_client(_active_asr_clients, _asr_pool_lock, client)
        if use_pool:
            with _asr_pool_lock:
                if not _asr_client_pool.full():
                    _asr_client_pool.put(client)
                else:
                    client.close()
        else:
            client.close()

    @classmethod
    def load_tts_client(cls, tts_callback=None, tts_config_overrides=None):
        effective_tts_config = dict(g_config.get("tts") or {})
        if tts_config_overrides:
            effective_tts_config.update(
                {key: value for key, value in tts_config_overrides.items() if value is not None}
            )
        logger.info(f"Loading TTS client with config: {_redact_config(effective_tts_config)}")
        client = None
        if use_pool:
            with _tts_pool_lock:
                if not _tts_client_pool.empty():
                    client = _tts_client_pool.get()
        if client is None:
            client_cls = _get_tts_client_class(effective_tts_config)
            client = client_cls(tts_config=effective_tts_config)
        else:
            client.config.update(effective_tts_config)
            client.language = effective_tts_config.get("language", getattr(client, "language", "Chinese"))
        if tts_callback:
            client.result_callback = tts_callback
        _track_active_client(_active_tts_clients, _tts_pool_lock, client)
        return client

    @classmethod
    def release_tts_client(cls, client):
        if client is None:
            return
        _untrack_active_client(_active_tts_clients, _tts_pool_lock, client)
        if use_pool:
            with _tts_pool_lock:
                if not _tts_client_pool.full():
                    _tts_client_pool.put(client)
                else:
                    client.close()
        else:
            client.close()

    @classmethod
    def shutdown_all(cls):
        clients = {}
        with _asr_pool_lock:
            for client in _active_asr_clients.values():
                clients[id(client)] = ("ASR", client)
            _active_asr_clients.clear()
            for client in _drain_queue(_asr_client_pool):
                clients[id(client)] = ("ASR", client)

        with _tts_pool_lock:
            for client in _active_tts_clients.values():
                clients[id(client)] = ("TTS", client)
            _active_tts_clients.clear()
            for client in _drain_queue(_tts_client_pool):
                clients[id(client)] = ("TTS", client)

        for label, client in clients.values():
            _close_client(client, label)


logger.info("AudioClientFactory initialized")
