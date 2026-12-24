from abc import ABC, abstractmethod
import queue
import re
import threading
import time
import traceback
import unicodedata
from typing import Optional

from src.common import logger, TTS_MESSAGE_STOP, TTS_MESSAGE_CLOSE, TTS_MESSAGE_ERROR, TTS_MESSAGE_FLUSH
from src.common.constants import TTSClientState, EOS
from src.audio.audio_message import TtsInputMessage
from src.apps.tts_text import strip_markdown_for_tts


_CJK_RE = re.compile(r"[\u3400-\u9fff]")
_LATIN_RE = re.compile(r"[A-Za-z\u00c0-\u024f]")


class BaseTTSClient(ABC):
    def __init__(self, tts_config, tts_callback=None):
        self.tts_config = tts_config
        self.tts_callback = tts_callback

        self.text_queue: "queue.Queue[object]" = queue.Queue()
        self.sentence_queue: "queue.Queue[object]" = queue.Queue()
        self._thread_lock = threading.Lock()
        self._merger_thread: Optional[threading.Thread] = None
        self._worker_thread: Optional[threading.Thread] = None
        self.state = TTSClientState.TTS_CLIENT_STATE_INIT
        self._callback_suppressed = False
        self._discard_on_stop = False
        self._last_detected_text_language: Optional[str] = None
        self.phrase_flush_enabled = self._config_bool("phrase_flush", False)
        self.phrase_flush_min_chars = self._config_int("phrase_flush_min_chars", 16)
        self.phrase_flush_target_chars = self._config_int("phrase_flush_target_chars", 24)
        self.phrase_flush_max_chars = self._config_int("phrase_flush_max_chars", 40)
        self.phrase_flush_first_timeout = self._config_float("phrase_flush_first_timeout", 0.22)
        self.phrase_flush_timeout = self._config_float("phrase_flush_timeout", 0.45)
        self.phrase_flush_cjk_min_chars = self._config_int("phrase_flush_cjk_min_chars", 8)
        self.phrase_flush_cjk_target_chars = self._config_int("phrase_flush_cjk_target_chars", 14)
        self.phrase_flush_cjk_max_chars = self._config_int("phrase_flush_cjk_max_chars", 22)

    def open(self):
        logger.info(f"Opening TTS client: {self.__class__.__name__} state: {self.state}")
        if self.state == TTSClientState.TTS_CLIENT_STATE_OPENED:
            return
        self._open_connection()
        logger.info(f"{self.__class__.__name__} opened")
        self.state = TTSClientState.TTS_CLIENT_STATE_OPENED

    def start(self):
        logger.info(f"Starting TTS client: {self.__class__.__name__} state: {self.state}")
        if self.state == TTSClientState.TTS_CLIENT_STATE_RUNNING:
            return
        self._callback_suppressed = False
        self.state = TTSClientState.TTS_CLIENT_STATE_RUNNING
        self._start_session()
        self._start_worker_thread()
        logger.info(f"{self.__class__.__name__} started")

    def stop(self):
        logger.info(f"Stopping TTS client: {self.__class__.__name__} state: {self.state}")
        if self.state in (TTSClientState.TTS_CLIENT_STATE_STOP, TTSClientState.TTS_CLIENT_STATE_CLOSE):
            return
        self._callback_suppressed = True
        self._discard_on_stop = True
        self.state = TTSClientState.TTS_CLIENT_STATE_STOP
        self.text_queue.put(TTS_MESSAGE_STOP)
        self._join_worker_thread()
        self._stop_session()
        logger.info(f"{self.__class__.__name__} stopped")

    def close(self):
        logger.info(f"Closing TTS client: {self.__class__.__name__} state: {self.state}")
        if self.state == TTSClientState.TTS_CLIENT_STATE_CLOSE:
            return
        self.state = TTSClientState.TTS_CLIENT_STATE_CLOSE
        self.text_queue.put(TTS_MESSAGE_CLOSE)
        self._join_worker_thread()
        self._stop_session()
        self._close_connection()

        logger.info(f"{self.__class__.__name__} closed")

    def synthesize_stream(self, tts_messages: list[TtsInputMessage]):
        if self.state != TTSClientState.TTS_CLIENT_STATE_RUNNING:
            logger.warning("TTS 客户端未运行，无法合成文本")
            return

        try:
            for tts_message in tts_messages:
                self.text_queue.put(tts_message)
            logger.info(f"TTS 合成请求已入队，数量: {len(tts_messages)}")
        except Exception as e:
            logger.error(f"TTS 入队失败: {e} {traceback.format_exc()}")

    def synthesize(self, tts_messages: list[TtsInputMessage]):
        if self.state != TTSClientState.TTS_CLIENT_STATE_RUNNING:
            logger.warning("TTS 客户端未运行，无法合成文本")
            return

        try:
            for tts_message in tts_messages:
                logger.debug(f"Enqueuing TTS message: {tts_message}")  # Log the beginning of the text for reference
                self.text_queue.put(tts_message)
            #logger.info(f"TTS 合成请求已入队，数量: {len(tts_messages)}")
        except Exception as e:
            logger.error(f"TTS 入队失败: {e} {traceback.format_exc()}")

    def is_running(self):
        return self.state == TTSClientState.TTS_CLIENT_STATE_RUNNING

    def _config_bool(self, key: str, default: bool) -> bool:
        config = getattr(self, "tts_config", None) or getattr(self, "config", None) or {}
        value = config.get(key, default)
        if isinstance(value, str):
            return value.strip().lower() not in {"0", "false", "no", "off", "disabled"}
        return bool(value)

    def _config_int(self, key: str, default: int) -> int:
        config = getattr(self, "tts_config", None) or getattr(self, "config", None) or {}
        try:
            return int(config.get(key, default))
        except (TypeError, ValueError):
            return default

    def _config_float(self, key: str, default: float) -> float:
        config = getattr(self, "tts_config", None) or getattr(self, "config", None) or {}
        try:
            return float(config.get(key, default))
        except (TypeError, ValueError):
            return default

    def _fire_callback(self, data):
        """Invoke tts_callback only when not suppressed (e.g. after stop())."""
        logger.debug(f"Firing TTS callback with data type: {type(data)}, suppressed: {self._callback_suppressed}")
        if self._callback_suppressed:
            return
        cb = getattr(self, 'result_callback', None) or self.tts_callback
        if cb:
            cb(data)

    def clear_buffer(self):
        with self.text_queue.mutex:
            self.text_queue.queue.clear()
        with self.sentence_queue.mutex:
            self.sentence_queue.queue.clear()

    def _language_for_text(self, language: Optional[str], text: str) -> str:
        configured = str(language or getattr(self, "language", None) or "Chinese").strip() or "Chinese"
        detected = self._detect_language_from_text(text)
        if detected:
            self._last_detected_text_language = detected
        elif self._should_inherit_detected_language(text):
            detected = getattr(self, "_last_detected_text_language", None)

        if configured.lower() in {"auto", "detect", "auto-detect", "autodetect"}:
            return detected or "Auto"
        if not self._auto_detect_text_language_enabled():
            return configured

        configured_language = self._canonical_detectable_language(configured)
        if detected and configured_language and detected != configured_language:
            logger.info(
                "%s detected %s text while language=%s; using detected language.",
                self.__class__.__name__,
                detected,
                configured,
            )
            return detected
        return configured

    @classmethod
    def _should_override_chinese_language_for_english_text(cls, language: str, text: str) -> bool:
        if str(language or "").strip().lower() not in {"chinese", "zh", "zh-cn", "mandarin"}:
            return False
        detected = cls._detect_language_from_text(text)
        return detected == "English"

    def _auto_detect_text_language_enabled(self) -> bool:
        config = getattr(self, "tts_config", None) or getattr(self, "config", None) or {}
        value = config.get("auto_detect_language", True)
        if isinstance(value, str):
            return value.strip().lower() not in {"0", "false", "no", "off", "disabled"}
        return bool(value)

    @staticmethod
    def _canonical_detectable_language(language: str) -> Optional[str]:
        key = str(language or "").strip().lower()
        if key in {"chinese", "zh", "zh-cn", "mandarin"}:
            return "Chinese"
        if key in {"english", "en", "en-us", "en-gb"}:
            return "English"
        return None

    def _should_inherit_detected_language(self, text: str) -> bool:
        if not getattr(self, "_last_detected_text_language", None) or not text:
            return False
        normalized = unicodedata.normalize("NFKC", str(text))
        cjk_count = len(_CJK_RE.findall(normalized))
        latin_count = len(_LATIN_RE.findall(normalized))
        return cjk_count == 0 and latin_count < 3 and any(char.isdigit() for char in normalized)

    def _reset_detected_text_language(self) -> None:
        self._last_detected_text_language = None

    @staticmethod
    def _detect_language_from_text(text: str) -> Optional[str]:
        if not text:
            return None
        normalized = unicodedata.normalize("NFKC", str(text))
        cjk_count = len(_CJK_RE.findall(normalized))
        latin_count = len(_LATIN_RE.findall(normalized))
        if cjk_count == 0 and latin_count >= 3:
            return "English"
        if latin_count >= 6 and latin_count >= cjk_count * 3:
            return "English"
        if cjk_count > 0:
            return "Chinese"
        return None

    def _start_worker_thread(self):
        logger.info(f"Starting TTS worker thread for {self.__class__.__name__}")
        with self._thread_lock:
            if self._merger_thread is None or not self._merger_thread.is_alive():
                self._merger_thread = threading.Thread(target=self._merger_loop, daemon=True)
                self._merger_thread.start()
            if self._worker_thread is None or not self._worker_thread.is_alive():
                self._worker_thread = threading.Thread(target=self._worker_loop, daemon=True)
                self._worker_thread.start()

    def _join_worker_thread(self):
        with self._thread_lock:
            if self._merger_thread and self._merger_thread.is_alive():
                self._merger_thread.join(timeout=2)
            self._merger_thread = None
            if self._worker_thread and self._worker_thread.is_alive():
                self._worker_thread.join(timeout=2)
            self._worker_thread = None

    def _merger_loop(self):
        """从 text_queue 读取消息，先过滤 URL，再按句正则断句后写入 sentence_queue。"""
        logger.info(f"{self.__class__.__name__} merger loop started")

        _URL_RE = re.compile(r'https?://\S+')
        # 末尾不完整 URL 片段（等待后续文本补全）
        _PARTIAL_URL_RE = re.compile(r'https?://\S*$')
        # 断句：中文标点/常见符号 | 英文句号后跟空格+大写字母（排除小数点、域名）
        _SENT_SPLIT_RE = re.compile(r'(?<=[，。！？；…!?;,\n])|(?<=\.)\s+(?=[A-Z])')
        # 句末判断：中文标点 | 英文句号（排除前面是数字的小数点）
        _SENT_END_RE = re.compile(r'[，。！？；…!?;,\n]$|\.\s*$')

        current_text: str = ''
        first_msg: Optional[TtsInputMessage] = None
        phrase_started_at: Optional[float] = None
        phrase_last_flush_at: Optional[float] = None

        def append_text_chunk(current: str, chunk: str) -> str:
            if not chunk:
                return current
            if not current:
                return chunk
            if current[-1].isspace() or chunk[0].isspace():
                return current + chunk
            # Markdown can split emphasis across stream chunks, e.g. "Land" + "marks**".
            if re.match(r"^[A-Za-z]+[*_~]+(?:\s|$)", chunk):
                return current + chunk
            if chunk[0] in ".,;:!?)]}%，。？！；：、":
                return current + chunk
            if current[-1] in "([{（《“‘\"'":
                return current + chunk
            if current[-1].isascii() and current[-1].isalnum() and chunk[0].isascii() and chunk[0].isalnum():
                return current + " " + chunk
            return current + chunk

        def make_message(text: str) -> TtsInputMessage:
            return TtsInputMessage(
                text=text,
                voice=first_msg.voice,
                speed=first_msg.speed,
                volume=first_msg.volume,
                pitch=first_msg.pitch,
                format=first_msg.format,
                emotion=first_msg.emotion,
                language=first_msg.language,
            )

        def put_phrase(text: str, reason: str) -> None:
            clean_text = text.strip()
            if not clean_text or first_msg is None:
                return
            self.sentence_queue.put(make_message(clean_text))
            if getattr(self, "phrase_flush_enabled", False):
                logger.info(
                    "%s TTS phrase flush: reason=%s chars=%s text_preview=%s",
                    self.__class__.__name__,
                    reason,
                    len(clean_text),
                    clean_text[:120],
                )

        def is_cjk_text(text: str) -> bool:
            cjk_count = len(_CJK_RE.findall(text))
            latin_count = len(_LATIN_RE.findall(text))
            return cjk_count > 0 and latin_count < cjk_count * 3

        def split_phrase_boundary(text: str, target_chars: int, max_chars: int) -> Optional[int]:
            stripped = text.strip()
            if len(stripped) < target_chars:
                return None

            limit = min(len(text), max_chars)
            window = text[:limit]
            for i in range(target_chars, len(window)):
                char = window[i]
                if char.isspace():
                    return i
                if char in ",，、:：":
                    return i + 1

            if is_cjk_text(window):
                return min(target_chars, len(window))

            if len(stripped) >= max_chars:
                for i in range(len(window) - 1, 0, -1):
                    if window[i].isspace():
                        return i
                return limit
            return None

        def try_phrase_flush(force_timeout: bool = False):
            nonlocal current_text, first_msg, phrase_started_at, phrase_last_flush_at
            if not getattr(self, "phrase_flush_enabled", False) or first_msg is None:
                return

            text = current_text.strip()
            if not text or _PARTIAL_URL_RE.search(text):
                return

            cjk_text = is_cjk_text(text)
            min_chars = self.phrase_flush_cjk_min_chars if cjk_text else self.phrase_flush_min_chars
            target_chars = self.phrase_flush_cjk_target_chars if cjk_text else self.phrase_flush_target_chars
            max_chars = self.phrase_flush_cjk_max_chars if cjk_text else self.phrase_flush_max_chars
            if len(text) < min_chars:
                return

            now = time.monotonic()
            cut_at = split_phrase_boundary(text, target_chars, max_chars)
            reason = "target_chars" if cut_at is not None else None
            if cut_at is None and force_timeout:
                age = now - (phrase_started_at or now)
                since_flush = now - (phrase_last_flush_at or phrase_started_at or now)
                timeout = self.phrase_flush_first_timeout if phrase_last_flush_at is None else self.phrase_flush_timeout
                if age >= timeout and since_flush >= timeout:
                    cut_at = split_phrase_boundary(text, min_chars, max_chars)
                    if cut_at is None and len(text) >= target_chars:
                        cut_at = len(text)
                    reason = "timeout" if cut_at is not None else None

            if cut_at is None or reason is None:
                return

            phrase = text[:cut_at].strip()
            remainder = text[cut_at:].lstrip()
            if len(phrase) < min_chars and remainder:
                return

            put_phrase(phrase, reason)
            current_text = remainder
            phrase_last_flush_at = now
            phrase_started_at = now if current_text else None
            if not current_text:
                first_msg = None

        def try_split():
            nonlocal current_text, first_msg, phrase_started_at
            # 检测末尾是否有不完整的 URL 片段（https?:// 开头但尚未收到完整内容）
            # 若有则暂存，避免 _URL_RE 将其过滤后丢失
            partial_match = _PARTIAL_URL_RE.search(current_text)
            if partial_match:
                safe_text = current_text[:partial_match.start()]
                tail = current_text[partial_match.start():]
            else:
                safe_text = current_text
                tail = ''
            # 对已确认完整的部分过滤 URL，再断句
            filtered = strip_markdown_for_tts(_URL_RE.sub('', safe_text))
            parts = _SENT_SPLIT_RE.split(filtered)
            # 最后一段若不以句末符结尾则保留为 remainder
            if parts and not _SENT_END_RE.search(parts[-1]):
                remainder = parts.pop()
            else:
                remainder = ''
            pending_prefix = ''
            for part in parts:
                part = part.strip()
                if not part:
                    continue
                if re.fullmatch(r"[，。！？；…!?;,\n]+", part):
                    pending_prefix += part
                    continue
                if pending_prefix:
                    part = pending_prefix + part
                    pending_prefix = ''
                put_phrase(part, "sentence")
            if pending_prefix:
                remainder = pending_prefix + remainder
            # remainder 拼回不完整 URL 片段，继续等待后续文本
            current_text = remainder + tail
            if not current_text:
                first_msg = None
                phrase_started_at = None
            elif phrase_started_at is None:
                phrase_started_at = time.monotonic()
            try_phrase_flush()

        def flush():
            nonlocal current_text, first_msg, phrase_started_at, phrase_last_flush_at
            if current_text.strip() and first_msg is not None:
                clean_text = strip_markdown_for_tts(_URL_RE.sub('', current_text))
                if clean_text:
                    put_phrase(clean_text, "flush")
            current_text = ''
            first_msg = None
            phrase_started_at = None
            phrase_last_flush_at = None

        while True:
            try:
                timeout = 0.05 if getattr(self, "phrase_flush_enabled", False) and current_text else 0.5
                msg = self.text_queue.get(timeout=timeout)
                if msg in (TTS_MESSAGE_STOP, TTS_MESSAGE_CLOSE):
                    if getattr(self, "_discard_on_stop", False):
                        current_text = ''
                        first_msg = None
                        phrase_started_at = None
                        phrase_last_flush_at = None
                        with self.sentence_queue.mutex:
                            self.sentence_queue.queue.clear()
                    else:
                        flush()
                    self._discard_on_stop = False
                    self.sentence_queue.put(msg)
                    break
                if msg == EOS:
                    flush()
                    self.sentence_queue.put(EOS)
                    continue
                if msg == TTS_MESSAGE_FLUSH:
                    flush()
                    continue
                if msg == TTS_MESSAGE_ERROR:
                    self.sentence_queue.put(msg)
                    continue
                # TtsInputMessage：累积原始文本
                if first_msg is None:
                    first_msg = msg
                    phrase_started_at = time.monotonic()
                    phrase_last_flush_at = None
                current_text = append_text_chunk(current_text, msg.text)
                try_split()
            except queue.Empty:
                try_phrase_flush(force_timeout=True)
                continue
            except Exception as e:
                logger.error(f"{self.__class__.__name__} merger error: {e}")


    def _worker_loop(self):
        logger.info(f"{self.__class__.__name__} worker loop started")
        while True:
            try:
                #logger.info(f"Worker loop waiting for message...")
                msg = self.sentence_queue.get(timeout=0.5)
                logger.info(f"Worker loop got message: {msg if isinstance(msg, str) else type(msg)}")
                if msg in (TTS_MESSAGE_STOP, TTS_MESSAGE_CLOSE):
                    break
                if msg == EOS:
                    self._on_eos()
                    continue
                if msg == TTS_MESSAGE_ERROR:
                    continue

                self._process_tts_msg(msg)
            except queue.Empty:
                continue
            except Exception as e:
                logger.error(f"{self.__class__.__name__} worker error: {e}")

    @abstractmethod
    def _process_tts_msg(self, tts_msg: TtsInputMessage):
        raise NotImplementedError()

    def _on_eos(self):
        pass

    def _start_session(self):
        pass

    def _stop_session(self):
        pass

    def _open_connection(self):
        pass

    def _close_connection(self):
        pass
