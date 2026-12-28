"""Defer automatic selection until the platform has recognized a voice message."""
import threading

from src.apps.turn_speech import TurnSpeech
from src.agent.runtime.steering import bind_steering
from src.common.messages import AppResponseMessage, ChunkMessage
from src.common.session_store import now_iso


class AutoVoiceApp:
    agent = None
    agent_name = "auto"
    run_error = ""
    _background_usage_recorded = False
    personalize = False

    def __init__(self, request, route):
        self.request = request
        self.route = route
        self.closed = threading.Event()
        self.delegate = None
        self._lock = threading.Lock()

    @property
    def listener_thread(self):
        return getattr(self.delegate, "listener_thread", None)

    def _response(self, name, text):
        return AppResponseMessage(
            user_id=self.request.user_id, session_id=self.request.session_id, agent_name=name,
            chunk_message=ChunkMessage(chunk_type="final_chunk", data_type="text", time=now_iso(),
                                       agent_name=name, content=text),
        ).model_dump_json() + "\n"

    def run(self):
        if self.closed.is_set():
            return
        req = self.request
        speech = TurnSpeech(self.closed, req.merged_agent_args().get("language"))
        try:
            text = speech.transcribe(req.message.audio)
        except RuntimeError as exc:
            if self.closed.is_set():
                return
            self.run_error = str(exc)
            raise
        if self.closed.is_set():
            return
        yield self._response("asr", text)
        if self.closed.is_set():
            return
        message = req.message.model_copy(update={"text": text, "audio": None})
        try:
            delegate = self.route(req.model_copy(update={"message": message}))
        except (PermissionError, ValueError) as exc:
            self.run_error = str(exc)
            raise RuntimeError(self.run_error) from exc
        with self._lock:
            if self.closed.is_set():
                delegate.close()
                return
            self.delegate = delegate
            self.agent_name = delegate.agent_name
            delegate._background_usage_recorded = self._background_usage_recorded
            delegate.personalize = self.personalize
            if source := getattr(self, "steering", None):
                bind_steering(delegate, source)
        try:
            yield from delegate.run()
        finally:
            self.run_error = getattr(delegate, "run_error", "")

    def failure_message(self):
        if self.delegate and hasattr(self.delegate, "failure_message"):
            return self.delegate.failure_message()
        language = self.request.merged_agent_args().get("language")
        english = isinstance(language, str) and language.lower().startswith("en")
        text = ("Unable to process the voice message. Please try again." if english
                else "语音消息处理失败，请重试。")
        return self._response(self.agent_name, text)

    def close(self):
        with self._lock:
            if self.closed.is_set():
                return
            self.closed.set()
            if self.delegate:
                self.delegate.close()
