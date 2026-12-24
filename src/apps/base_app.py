import asyncio
import os
import sys
from abc import ABC
from queue import Queue
from enum import IntEnum

sys.path.append(os.path.dirname(__file__))
sys.path.append(os.path.join(os.path.dirname(os.path.realpath(__file__)), ".."))


from src.common.constants import ResponseMessageType
from src.common import logger, g_config
from audio import AudioClientFactory
from src.apps.app_behavior import AppBehaviorMixin
from src.apps.constants import (
    DEFAULT_AGENT_NAME,
    DEFAULT_OUTPUT_MODALITIES,
    DEFAULT_RESPONSE_LANGUAGE,
    DEFAULT_SESSION_ID,
    DEFAULT_USER_ID,
    RESPONSE_QUEUE_MAXSIZE,
)
from src.audio.audio_converter import (
    AudioConversionError,
    AudioFormat,
    convert_audio,
    normalize_realtime_audio_format,
    normalize_service_audio_format,
)

class BaseApp(AppBehaviorMixin, ABC):
    def __init__(self):
        self.asr = None
        self.tts = None
        self.user_id = DEFAULT_USER_ID
        self.session = DEFAULT_SESSION_ID
        self.agent_name = DEFAULT_AGENT_NAME
        self.agent_args = {}
        self.language = DEFAULT_RESPONSE_LANGUAGE
        self.output_modalities = list(DEFAULT_OUTPUT_MODALITIES)
        self.response_queue = Queue(maxsize=RESPONSE_QUEUE_MAXSIZE)

    def __del__(self):
        try:
            self.close()
        except Exception:
            pass

    def _get_asr_client(self, asr_config_overrides=None):
        return AudioClientFactory.load_asr_client(asr_callback=self.on_asr_message, asr_config_overrides=asr_config_overrides)
            
    def _get_tts_client(self, tts_config_overrides=None):
        return AudioClientFactory.load_tts_client(
            tts_callback=self.on_tts_message,
            tts_config_overrides=tts_config_overrides,
        )
    
    def _release_asr_client(self, client):
        AudioClientFactory.release_asr_client(client)

    def _release_tts_client(self, client):
        AudioClientFactory.release_tts_client(client)

    def _asr_audio_format(self, client=None) -> AudioFormat:
        config = dict(g_config.get("asr") or {})
        if client is not None:
            client_config = getattr(client, "config", None) or getattr(client, "asr_config", None) or {}
            if isinstance(client_config, dict):
                config.update(client_config)
            if getattr(client, "audio_format", None):
                config["audio_format"] = getattr(client, "audio_format")
            if getattr(client, "sample_rate", None):
                config["sample_rate"] = getattr(client, "sample_rate")
        return normalize_service_audio_format(config, default_rate=16000)

    def _tts_audio_format(self, client=None) -> AudioFormat:
        config = dict(g_config.get("tts") or {})
        if client is not None:
            client_config = getattr(client, "config", None) or getattr(client, "tts_config", None) or {}
            if isinstance(client_config, dict):
                config.update(client_config)
            if getattr(client, "audio_format", None):
                config["audio_format"] = getattr(client, "audio_format")
            if getattr(client, "sample_rate", None):
                config["sample_rate"] = getattr(client, "sample_rate")
        return normalize_service_audio_format(config, default_rate=16000)

    def _client_input_audio_format(self) -> AudioFormat:
        return normalize_realtime_audio_format(getattr(self, "audio_input_format", None))

    def _client_output_audio_format(self) -> AudioFormat:
        return normalize_realtime_audio_format(getattr(self, "audio_output_format", None))

    def _convert_audio_or_original(self, audio: bytes, source: AudioFormat, target: AudioFormat, label: str, stream_converter=None) -> bytes:
        try:
            converted = (
                stream_converter.convert(audio, source, target)
                if stream_converter is not None
                else convert_audio(audio, source, target)
            )
        except AudioConversionError as exc:
            logger.warning("Audio conversion skipped for %s: %s", label, exc)
            return audio
        except Exception as exc:
            logger.warning("Audio conversion failed for %s: %s", label, exc)
            return audio
        
        return converted
    
    def on_asr_message(self, message):
        pass

    def on_tts_message(self, message):
        logger.debug("BaseApp on_tts_message called")
        pass
    
    async def run(self):
        pass

    def stop(self):
        logger.info("BaseApp stopping audio clients...")
        asr = getattr(self, "asr", None)
        if asr:
            asr.stop()
            self._release_asr_client(asr)
            self.asr = None
        tts = getattr(self, "tts", None)
        if tts:
            tts.stop()
            self._release_tts_client(tts)
            self.tts = None

    def close(self):
        logger.info("BaseApp closing, stopping audio clients...")
        self.stop()
