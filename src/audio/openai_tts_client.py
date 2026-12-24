import os
from typing import Any, Dict

import requests

from src.audio.audio_message import TtsInputMessage
from src.audio.base_tts_client import BaseTTSClient
from src.common import logger
from src.common.constants import EOS


class OpenAITtsClient(BaseTTSClient):
    def __init__(self, tts_config: Dict[str, Any], tts_callback=None):
        super().__init__(tts_config=tts_config, tts_callback=tts_callback)
        self.config = tts_config or {}
        self.result_callback = tts_callback
        self.api_key = self.config.get("api_key") or os.getenv("OPENAI_API_KEY") or "local"
        self.model = self.config.get("model", "tts-1")
        self.base_url = self.config.get("base_url", "http://localhost:8000/v1/audio/speech")
        self.voice = self.config.get("voice", "alloy")
        self.audio_format = self.config.get("format") or self.config.get("aformat", "pcm")
        self.timeout = int(self.config.get("timeout", 60))
        super().open()

    def _process_tts_msg(self, tts_msg: TtsInputMessage):
        text = (tts_msg.text or "").strip()
        if not text:
            return
        payload = {
            "model": self.model,
            "input": text,
            "voice": tts_msg.voice or self.voice,
            "response_format": tts_msg.format or self.audio_format,
        }
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        try:
            response = requests.post(
                self.base_url,
                json=payload,
                headers=headers,
                timeout=self.timeout,
            )
            response.raise_for_status()
            if response.content:
                self._fire_callback(response.content)
        except requests.exceptions.HTTPError as exc:
            logger.error("OpenAI TTS HTTP error %s: %s", exc.response.status_code, exc.response.text)
        except Exception as exc:
            logger.error("OpenAI TTS request failed: %s", exc)

    def _on_eos(self):
        self._fire_callback(EOS)
