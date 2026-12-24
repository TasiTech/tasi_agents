from src.agent.base_agent import normalize_response_language
from src.apps.constants import (
    DEFAULT_AGENT_NAME,
    DEFAULT_OUTPUT_MODALITIES,
    DEFAULT_RESPONSE_LANGUAGE,
    DEFAULT_SESSION_ID,
    DEFAULT_USER_ID,
    OPENAI_REALTIME_VOICES,
)
from src.apps.voice_behavior import (
    has_complete_interrupt_intent,
    normalize_interrupt_text,
    should_interrupt_message,
)
from src.audio.audio_message import TtsInputMessage
from src.common import g_config
from src.common.constants import EmotionType


class AppBehaviorMixin:
    @staticmethod
    def _resolve_user_id(value=None) -> str:
        return str(value or "").strip() or DEFAULT_USER_ID

    @staticmethod
    def _resolve_session_id(value=None) -> str:
        return str(value or "").strip() or DEFAULT_SESSION_ID

    @staticmethod
    def _resolve_agent_name(value=None) -> str:
        return str(value or "").strip() or DEFAULT_AGENT_NAME

    @staticmethod
    def _resolve_response_language(value=None) -> str:
        return normalize_response_language(value) or DEFAULT_RESPONSE_LANGUAGE

    def _set_response_language(self, value=None) -> bool:
        next_language = self._resolve_response_language(value)
        changed = next_language != getattr(self, "language", DEFAULT_RESPONSE_LANGUAGE)
        self.language = next_language
        return changed

    @staticmethod
    def _normalize_interrupt_text(text: str | None) -> str:
        return normalize_interrupt_text(text)

    @classmethod
    def _has_complete_interrupt_intent(cls, text: str, normalized_text: str | None = None) -> bool:
        return has_complete_interrupt_intent(text, normalized_text)

    @classmethod
    def should_interrupt(cls, message) -> bool:
        return should_interrupt_message(message)

    @staticmethod
    def _normalize_output_modalities(value) -> list[str]:
        if isinstance(value, str):
            value = [value]
        if not isinstance(value, (list, tuple)):
            return list(DEFAULT_OUTPUT_MODALITIES)
        normalized = []
        for item in value:
            modality = str(item).strip()
            if modality in {"text", "audio"} and modality not in normalized:
                normalized.append(modality)
        return normalized or list(DEFAULT_OUTPUT_MODALITIES)

    def _tts_input_message(self, text, emotion=None) -> TtsInputMessage:
        return TtsInputMessage(
            text="" if text is None else str(text),
            emotion=emotion or EmotionType.EMOTION_TYPE_NEUTRAL.value,
            language=self._resolve_response_language(getattr(self, "language", None)),
        )

    def _tts_client_overrides(self) -> dict:
        return {"language": self._resolve_response_language(getattr(self, "language", None))}

    @staticmethod
    def _should_ignore_client_voice_for_tts(voice: str) -> bool:
        tts_type = str((g_config.get("tts") or {}).get("type") or "").lower()
        if tts_type in {"ali", "qwen-tts", "qwen-tts-realtime"} or "qwen" in tts_type:
            return voice.strip().lower() in OPENAI_REALTIME_VOICES
        return False
