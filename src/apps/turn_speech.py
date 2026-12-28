"""Platform speech services for a single sandbox-backed chat turn."""
import base64
from queue import Empty, Full, Queue
from threading import Event
from time import monotonic

from src.apps.base_app import BaseApp
from src.apps.constants import ASR_AUTO_LANGUAGE
from src.apps.tts_text import strip_markdown_for_tts
from src.audio.audio_converter import AudioFormat, AudioStreamConverter, strip_wav_header
from src.common import logger
from src.common.constants import EOS

BROWSER_AUDIO = AudioFormat("pcm", 16000)
MAX_AUDIO_BYTES = 16 * 1024 * 1024


class TurnSpeech(BaseApp):
    def __init__(self, closed: Event, language: str | None):
        super().__init__()
        self.closed = closed
        self._transcript = Queue(maxsize=1)
        self._tts_done = Event()
        self._set_response_language(language)

    def _receive(self, messages: Queue, timeout: float):
        deadline = monotonic() + timeout
        while not self.closed.is_set():
            remaining = deadline - monotonic()
            if remaining <= 0:
                raise TimeoutError()
            try:
                return messages.get(timeout=min(0.2, remaining))
            except Empty:
                continue
        return None

    def on_asr_message(self, message):
        if message.result_type == "final":
            try:
                self._transcript.put_nowait((message.text or "").strip())
            except Full:
                pass

    def transcribe(self, encoded: str) -> str:
        try:
            if len(encoded) > 4 * ((MAX_AUDIO_BYTES + 2) // 3):
                raise ValueError()
            audio = strip_wav_header(base64.b64decode(encoded, validate=True))
            if not audio or len(audio) > MAX_AUDIO_BYTES or len(audio) % 2:
                raise ValueError()
        except ValueError:
            raise RuntimeError("Invalid voice recording") from None

        client = None
        try:
            client = self._get_asr_client({"language": ASR_AUTO_LANGUAGE, "enable_server_vad": False})
            client.start()
            # HTTP ASR must receive the entire utterance; realtime clients
            # handle provider-specific chunking internally.
            client.recognize_stream(audio)
            client.commit_audio(force=True)
            result = self._receive(self._transcript, 60)
        except Exception as exc:
            logger.warning("Speech recognition failed (%s)", type(exc).__name__)
            raise RuntimeError("Speech recognition unavailable") from None
        finally:
            if client is not None:
                try:
                    self._release_asr_client(client)
                except Exception:
                    logger.warning("Could not release speech recognition client")
        if result is None:
            return ""  # Turn cancelled
        if not result:
            raise RuntimeError("No speech recognized")
        return result

    def on_tts_message(self, message):
        if isinstance(message, bytes) or message == EOS:
            while not self.closed.is_set() and not self._tts_done.is_set():
                try:
                    self.response_queue.put(message, timeout=0.2)
                    return
                except Full:
                    continue

    def speak(self, reply: str, emotion=None):
        text = strip_markdown_for_tts(reply)
        if not text or self.closed.is_set():
            return
        client = None
        try:
            client = self._get_tts_client({**self._tts_client_overrides(), "format": "pcm"})
            source = self._tts_audio_format(client)
            converter = AudioStreamConverter()
            client.start()
            client.synthesize([self._tts_input_message(text, emotion), EOS])
            while True:
                message = self._receive(self.response_queue, 60)
                if message is None or message == EOS:
                    return
                pcm = converter.convert(message, source, BROWSER_AUDIO)
                for offset in range(0, len(pcm), 32000):
                    yield pcm[offset : offset + 32000]
        except Exception as exc:
            logger.warning("Speech synthesis failed (%s)", type(exc).__name__)
        finally:
            self._tts_done.set()
            if client is not None:
                try:
                    self._release_tts_client(client)
                except Exception:
                    logger.warning("Could not release speech synthesis client")
