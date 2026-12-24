import io
import os
import wave
from typing import Any, Dict, Optional

import requests

from src.audio.audio_message import AsrOutputMessage
from src.audio.base_asr_client import BaseASRClient
from src.common import logger


class OpenAIAsrClient(BaseASRClient):
    def __init__(self, asr_config: Dict[str, Any], asr_callback=None):
        super().__init__(asr_config=asr_config, asr_callback=asr_callback)
        self.config = asr_config or {}
        self.result_callback = asr_callback
        self.api_key = self.config.get("api_key") or os.getenv("OPENAI_API_KEY") or "local"
        self.model = self.config.get("model", "Qwen/Qwen3-ASR-0.6B")
        self.base_url = self.config.get("base_url", "http://localhost:8000/v1/audio/transcriptions")
        self.audio_format = self.config.get("format") or self.config.get("audio_format") or "pcm"
        self.sample_rate = int(self.config.get("sample_rate", 16000))
        self.language = self.config.get("language", "auto")
        self.timeout = int(self.config.get("timeout", 60))
        self._audio_buffer = bytearray()
        super().open()

    def _process_audio(self, audio_data: bytes, mode: Optional[str] = None):
        if audio_data:
            self._audio_buffer.extend(audio_data)

    def _commit_audio(self, force: bool = False):
        if not self._audio_buffer:
            return
        audio_data = bytes(self._audio_buffer)
        self._audio_buffer.clear()
        self._transcribe(audio_data)

    def _stop_session(self):
        if self._audio_buffer:
            self._commit_audio(force=True)

    def _transcribe(self, audio_data: bytes):
        payload = {
            "model": self.model,
        }
        language = self._normalize_language(self.language)
        if language != "auto":
            payload["language"] = language

        audio_bytes, filename, content_type = self._prepare_audio_file(audio_data)
        headers = {"Authorization": f"Bearer {self.api_key}"}
        try:
            response = requests.post(
                self.base_url,
                data=payload,
                files={"file": (filename, audio_bytes, content_type)},
                headers=headers,
                timeout=self.timeout,
            )
            response.raise_for_status()
            result = response.json()
            text = result.get("text", "")
            if text and self.result_callback:
                self.result_callback(
                    AsrOutputMessage(
                        text=text,
                        language=result.get("language", language),
                        result_type="final",
                    )
                )
        except requests.exceptions.HTTPError as exc:
            logger.error("OpenAI ASR HTTP error %s: %s", exc.response.status_code, exc.response.text)
        except Exception as exc:
            logger.error("OpenAI ASR request failed: %s", exc)

    def _prepare_audio_file(self, audio_data: bytes) -> tuple[bytes, str, str]:
        if self.audio_format.lower() == "wav":
            return audio_data, "audio.wav", "audio/wav"

        output = io.BytesIO()
        with wave.open(output, "wb") as wav_file:
            wav_file.setnchannels(1)
            wav_file.setsampwidth(2)
            wav_file.setframerate(self.sample_rate)
            wav_file.writeframes(audio_data)
        return output.getvalue(), "audio.wav", "audio/wav"

    def _normalize_language(self, language: Optional[str]) -> str:
        if not language:
            return "auto"
        normalized = str(language).lower()
        if normalized in {"auto", "automatic"}:
            return "auto"
        if normalized in {"chinese", "zh", "zh-cn"}:
            return "zh"
        if normalized in {"english", "en", "en-us"}:
            return "en"
        return normalized
