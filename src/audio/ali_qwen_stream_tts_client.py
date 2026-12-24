import base64
import json
import os
import queue
import threading
import time
from typing import Any, Dict, Optional

import websocket

from src.common import logger, TTS_MESSAGE_ERROR
from src.common.constants import TTSClientState, EOS
from src.audio.audio_message import TtsInputMessage
from src.common.utils import emotion_to_chinese
from src.audio.base_tts_client import BaseTTSClient

DEFAULT_QWEN_REALTIME_WS_URL = "wss://dashscope.aliyuncs.com/api-ws/v1/realtime"
LEGACY_QWEN_TTS_GENERATION_PATH = "/api/v1/services/aigc/multimodal-generation/generation"
DEFAULT_QWEN_REALTIME_MODEL = "qwen3-tts-flash-realtime"
DEFAULT_QWEN_CANTONESE_REALTIME_MODEL = "qwen3-tts-flash-realtime"
DEFAULT_QWEN_CANTONESE_VOICE = "Kiki"
CANTONESE_LANGUAGE_KEYS = {"cantonese", "yue"}
QWEN_REALTIME_LANGUAGE_TYPES = {
	"auto": "Auto",
	"chinese": "Chinese",
	"zh": "Chinese",
	"zh-cn": "Chinese",
	"mandarin": "Chinese",
	"cantonese": "Chinese",
	"yue": "Chinese",
	"english": "English",
	"en": "English",
	"german": "German",
	"de": "German",
	"italian": "Italian",
	"it": "Italian",
	"portuguese": "Portuguese",
	"pt": "Portuguese",
	"spanish": "Spanish",
	"es": "Spanish",
	"japanese": "Japanese",
	"ja": "Japanese",
	"korean": "Korean",
	"ko": "Korean",
	"french": "French",
	"fr": "French",
	"russian": "Russian",
	"ru": "Russian",
}


def _is_cantonese_language(language: Optional[str]) -> bool:
	return str(language or "").strip().lower() in CANTONESE_LANGUAGE_KEYS


def _model_supports_cantonese_voice(model: Optional[str]) -> bool:
	model_name = str(model or "").strip().lower()
	return model_name.startswith("qwen3-tts-flash") and "realtime" in model_name


def _resolve_realtime_model_for_language(model: Optional[str], language: Optional[str], config: Dict[str, Any]) -> str:
	model_name = str(model or DEFAULT_QWEN_REALTIME_MODEL).strip()
	if _is_cantonese_language(language) and not _model_supports_cantonese_voice(model_name):
		return str(config.get("cantonese_model") or DEFAULT_QWEN_CANTONESE_REALTIME_MODEL).strip()
	return model_name


def _normalize_realtime_base_url(base_url: Optional[str]) -> str:
	url = (base_url or DEFAULT_QWEN_REALTIME_WS_URL).strip()
	if not url:
		return DEFAULT_QWEN_REALTIME_WS_URL
	if LEGACY_QWEN_TTS_GENERATION_PATH in url:
		logger.warning(
			"Qwen realtime TTS requires a WebSocket endpoint; replacing legacy generation base_url %s",
			url,
		)
		return DEFAULT_QWEN_REALTIME_WS_URL
	if url.startswith("https://"):
		return "wss://" + url[len("https://"):]
	if url.startswith("http://"):
		return "ws://" + url[len("http://"):]
	return url


def _build_realtime_url(base_url: str, model: str) -> str:
	if "?" in base_url:
		return base_url
	return f"{base_url}?model={model}"


class AliQwenStreamTtsClient(BaseTTSClient):
	"""
	阿里百炼 Qwen Realtime TTS 客户端（WebSocket）。
	支持实时合成音频流，按块回调 PCM 数据。
	"""

	def __init__(self, tts_config: Dict[str, Any], tts_callback=None):
		super().__init__(tts_config, tts_callback)
		self.config = tts_config or {}
		self.phrase_flush_enabled = self._config_bool("phrase_flush", True)
		self.result_callback = tts_callback

		self.api_key = self.config.get("api_key") or os.getenv("DASHSCOPE_API_KEY")
		self.language = self.config.get("language", "Chinese")
		self.model = _resolve_realtime_model_for_language(
			self.config.get("model", DEFAULT_QWEN_REALTIME_MODEL),
			self.language,
			self.config,
		)
		self.base_url = _normalize_realtime_base_url(self.config.get("base_url"))
		configured_url = self.config.get("url")
		if configured_url:
			self.url = _build_realtime_url(_normalize_realtime_base_url(configured_url), self.model)
		else:
			self.url = _build_realtime_url(self.base_url, self.model)
		self._default_voice = self.config.get("voice", "Cherry")
		self._cantonese_voice = self.config.get("cantonese_voice", DEFAULT_QWEN_CANTONESE_VOICE)
		self.voice = self._default_voice
		self.audio_format = self.config.get("format") or self.config.get("aformat", "pcm")
		self.sample_rate = int(self.config.get("sample_rate", 16000))
		self.speed = float(self.config.get("speed", self.config.get("speech_rate", 1.0)))
		self.volume = float(self.config.get("volume", 1.0))
		self.pitch = float(self.config.get("pitch_rate", 1.0))
		self.emotion = self.config.get("emotion")
		self.mode = self.config.get("mode", "commit")
		self.connect_timeout = int(self.config.get("connect_timeout", 30))
		self.finish_timeout = float(self.config.get("finish_timeout", 8.0))
		self.finish_idle_timeout = float(self.config.get("finish_idle_timeout", 2.0))
		self.response_idle_timeout = float(
			self.config.get("response_idle_timeout", max(self.finish_idle_timeout, 8.0))
		)
		self.max_finish_timeout = float(self.config.get("max_finish_timeout", 300.0))
		self.ping_interval = float(self.config.get("ping_interval", 0.0))
		self.ping_timeout = float(self.config.get("ping_timeout", 10.0))

		self._ws_thread = None
		self._ready_event = threading.Event()
		self._session_updated_event = threading.Event()
		self._response_done_event = threading.Event()
		self._session_finished_event = threading.Event()
		self._ws: Optional[websocket.WebSocketApp] = None
		self._session_mode: Optional[str] = None
		self._current_emotion: Optional[str] = None
		self._current_speed: Optional[float] = None
		self._current_volume: Optional[float] = None
		self._current_pitch: Optional[float] = None
		self._current_voice: Optional[str] = None
		self._current_language_type: Optional[str] = None
		self._first_audio_at: Optional[float] = None
		self._last_audio_at: Optional[float] = None
		self._send_started_at: Optional[float] = None
		self._model_unavailable = False
		self._retry_not_before = 0.0
		self.rate_limit_cooldown = max(1.0, float(self.config.get("rate_limit_cooldown", 60.0)))
		self._connection_failed = False
		self._tts_unavailable_logged = False
		self._eos_fired = False
		self._unsupported_language_voice_logged = False
		self._session_restart_in_progress = False
		
		self._session_started = False

		if not self.api_key:
			logger.warning("DashScope API 密钥缺失，AliQwenTtsClient 无法正常运行。")

		super().open()

	def _open_connection(self):
		logger.info("Starting AliQwen TTS session...")
		self._ready_event.clear()
		with self._thread_lock:
			if self._ws_thread is None or not self._ws_thread.is_alive():
				self._ws_thread = threading.Thread(target=self._run_ws, daemon=True)
				self._ws_thread.start()

	def _start_session(self):
		self._ready_event.wait(timeout=self.connect_timeout)
		if not self._ws or not self._ws.sock or not self._ws.sock.connected:
			logger.warning("AliQwen TTS WebSocket is not ready; session prewarm skipped.")
			return
		logger.info("AliQwen TTS WebSocket is ready; session config will be sent with first text input")

	def _stop_session(self):
		logger.info("Stopping AliQwen TTS session...")
		self._send_session_finish()
		self._reset_detected_text_language()

	def _close_connection(self):
		logger.info("Closing AliQwen TTS WebSocket connection...")
		self._ready_event.clear()
		self._close_ws()
		self._join_ws_thread()

	def _run_ws(self):
		if not self.api_key:
			self._mark_connection_failed()
			return
		headers = [
			"Authorization: Bearer " + self.api_key,
			"OpenAI-Beta: realtime=v1",
		]
		self._ws = websocket.WebSocketApp(
			self.url,
			header=headers,
			on_open=self._on_open,
			on_message=self._on_message,
			on_error=self._on_error,
			on_close=self._on_close,
		)
		try:
			run_kwargs = {}
			if self.ping_interval > 0:
				run_kwargs["ping_interval"] = self.ping_interval
				run_kwargs["ping_timeout"] = self.ping_timeout
			else:
				logger.info("AliQwen TTS WebSocket client ping disabled")
			self._ws.run_forever(**run_kwargs)
			if not self._ws or not self._ws.sock or not self._ws.sock.connected:
				self._mark_connection_failed()
		except Exception as e:
			logger.error(f"AliQwen TTS WebSocket 运行异常: {e}")
			self._mark_connection_failed()

	def _on_open(self, ws):
		logger.info("AliQwen TTS WebSocket 已连接。")
		self._connection_failed = False
		self._tts_unavailable_logged = False
		self._session_started = False
		self._session_mode: Optional[str] = None
		self._current_emotion: Optional[str] = None
		self._current_speed: Optional[float] = None
		self._current_volume: Optional[float] = None
		self._current_pitch: Optional[float] = None
		self._current_voice: Optional[str] = None
		self._current_language_type: Optional[str] = None

	def _on_message(self, ws, message: str):
		try:
			#logger.debug(f"AliQwen TTS WebSocket 收到消息: {message[:400]}...")  # Log the beginning of the message for reference
			data = json.loads(message)
			msg_type = data.get("type", "")
			if msg_type == "session.created":
				logger.info(f"TTS 会话已创建。{message}")
				self._session_mode = data.get("session", {}).get("mode")
				logger.info(f"TTS 会话模式: {self._session_mode}")
				self._session_started = False
			
			if msg_type == "session.created":
				self._ready_event.set()

			if msg_type == "session.updated":
				logger.info(f"TTS 会话已更新。{message}")
				session = data.get("session") or {}
				if isinstance(session, dict):
					self._session_mode = session.get("mode")
			# 音频块
			if msg_type == "session.updated":
				self._session_updated_event.set()
			audio_b64 = self._extract_audio_base64(data)
			if audio_b64:
				logger.debug(f"AliQwen TTS 收到音频数据块，长度: {len(audio_b64)} 字节（Base64编码）")
				try:
					self._last_audio_at = time.monotonic()
					if self._first_audio_at is None:
						self._first_audio_at = self._last_audio_at
						if self._send_started_at is not None:
							logger.info(
								"AliQwen TTS first audio chunk latency %.2fs",
								self._first_audio_at - self._send_started_at,
							)
					audio_bytes = base64.b64decode(audio_b64)
					self._fire_callback(audio_bytes)
				except Exception as e:
					logger.error(f"Qwen TTS 解码音频失败: {e}")
			# 完成事件
			if msg_type in {"response.done", "response.completed"}:
				logger.info(f"TTS response completed event: {message}")
				self._response_done_event.set()
			elif msg_type == "session.finished":
				logger.info(f"TTS session finished event: {message}")
				self._session_started = False
				self._session_finished_event.set()
				if not getattr(self, "_session_restart_in_progress", False):
					self._fire_eos_once()
			elif msg_type == "error":
				logger.error(f"AliQwen TTS error message: {message}")
				self._record_rate_limit(message)
				self._mark_connection_failed()
				self._fire_eos_once()
			elif msg_type not in {"session.created", "session.updated"} and not audio_b64:
				logger.debug(f"AliQwen TTS ignored message type={msg_type}: {message[:400]}")
		except json.JSONDecodeError:
			logger.error(f"AliQwen TTS 收到无法解析的消息: {message}")
		except Exception as e:
			logger.error(f"AliQwen TTS 处理消息异常: {e}")

	def _on_error(self, ws, error):
		error_text = str(error)
		self._record_rate_limit(error_text)
		self._mark_connection_failed()
		if "UNEXPECTED_EOF_WHILE_READING" in error_text:
			logger.warning(f"AliQwen TTS WebSocket 连接异常结束: {error_text}")
			self.state = TTSClientState.TTS_CLIENT_STATE_CLOSE
			self.text_queue.put(TTS_MESSAGE_ERROR)
			return
		logger.warning(f"AliQwen TTS WebSocket error: {error_text}")

	def _on_close(self, ws, close_status_code, close_msg):
		logger.info(f"AliQwen TTS WebSocket 连接关闭: {close_status_code} - {close_msg}")
		self._record_rate_limit(str(close_msg or ""))
		self._ready_event.clear()
		if (
			self.state not in (TTSClientState.TTS_CLIENT_STATE_STOP, TTSClientState.TTS_CLIENT_STATE_CLOSE)
			and not getattr(self, "_session_restart_in_progress", False)
		):
			self._mark_connection_failed()

	def _process_tts_msg(self, tts_msg: TtsInputMessage):
		if self._connection_failed or not self._is_ws_connected():
			if not self._ensure_connection_ready():
				self._mark_connection_failed()
				self._log_tts_unavailable_once()
				return
		self._ready_event.wait(timeout=min(self.connect_timeout, 1.0))
		if not self._is_ws_connected():
			self._mark_connection_failed()
			self._log_tts_unavailable_once()
			return
		try:
			self._send_msg(tts_msg)
		except websocket.WebSocketConnectionClosedException:
			self._mark_connection_failed()
			self._log_tts_unavailable_once()
			return
		if self.mode == "commit":
			self._wait_for_response_done(tts_msg.text)

	def _on_eos(self):
		finish_started_at = time.monotonic()
		self._send_session_finish()
		if not self._ws or not self._ws.sock or not self._ws.sock.connected:
			self._fire_eos_once()
			self._reset_detected_text_language()
			return
		no_audio_deadline = finish_started_at + self.finish_timeout
		max_deadline = finish_started_at + max(self.max_finish_timeout, self.finish_timeout)
		while True:
			now = time.monotonic()
			if now >= max_deadline:
				logger.warning("AliQwen TTS max finish timeout reached; ending response")
				self._fire_eos_once()
				self._reset_detected_text_language()
				return
			wait_timeout = min(0.2, max_deadline - now)
			if self._session_finished_event.wait(timeout=wait_timeout):
				if self._connection_failed:
					self._fire_eos_once()
				self._reset_detected_text_language()
				return

			now = time.monotonic()
			last_audio_at = self._last_audio_at
			if last_audio_at is not None and last_audio_at >= finish_started_at:
				if now - last_audio_at >= self.finish_idle_timeout:
					logger.info(
						"AliQwen TTS audio stream idle for %.2fs after finish; ending response",
						now - last_audio_at,
					)
					self._fire_eos_once()
					self._reset_detected_text_language()
					return
				continue

			if now >= no_audio_deadline:
				logger.warning("AliQwen TTS did not receive audio or completion before timeout; ending response")
				self._fire_eos_once()
				self._reset_detected_text_language()
				return

	def _fire_eos_once(self):
		if self._eos_fired:
			return
		self._eos_fired = True
		self._fire_callback(EOS)

	def _wait_for_response_done(self, text: Optional[str]):
		"""Keep committed TTS responses ordered and avoid closing before queued audio is complete."""
		if not self._ws or not self._ws.sock or not self._ws.sock.connected:
			return
		started_at = self._send_started_at or time.monotonic()
		text_len = len(text or "")
		timeout = max(self.finish_timeout, min(self.max_finish_timeout, 8.0 + text_len * 0.08))
		deadline = started_at + timeout
		while True:
			now = time.monotonic()
			if now >= deadline:
				logger.warning("AliQwen TTS response.done wait timed out after %.2fs; continuing", timeout)
				return
			wait_timeout = min(0.2, deadline - now)
			if self._response_done_event.wait(timeout=wait_timeout):
				return
			last_audio_at = self._last_audio_at
			if (
				last_audio_at is not None
				and last_audio_at >= started_at
				and now - last_audio_at >= self.response_idle_timeout
			):
				logger.info(
					"AliQwen TTS response audio idle for %.2fs before response.done; continuing",
					now - last_audio_at,
				)
				return

	def _mark_connection_failed(self):
		self._connection_failed = True
		self._ready_event.set()
		self._session_updated_event.set()
		self._response_done_event.set()
		self._session_finished_event.set()

	def _is_ws_connected(self) -> bool:
		return bool(self._ws and self._ws.sock and self._ws.sock.connected)

	def _record_rate_limit(self, message: str):
		if "model not exist" in message.lower():
			self._model_unavailable = True
			logger.error(
				"AliQwen TTS model %s is unavailable at %s; check model access and endpoint region, "
				"then recreate the client after updating configuration. Automatic reconnect disabled.",
				self.model, self.base_url,
			)
		if "rate limit" in message.lower() or "throttl" in message.lower():
			self._retry_not_before = time.monotonic() + self.rate_limit_cooldown
			logger.warning("AliQwen TTS rate limited; reconnect paused for %.1fs", self.rate_limit_cooldown)

	def _ensure_connection_ready(self) -> bool:
		if self._model_unavailable or time.monotonic() < self._retry_not_before:
			return False
		if self._is_ws_connected() and not self._connection_failed:
			return True
		if self.state in (TTSClientState.TTS_CLIENT_STATE_STOP, TTSClientState.TTS_CLIENT_STATE_CLOSE):
			return False
		logger.info("AliQwen TTS WebSocket is disconnected; attempting reconnect before next TTS turn")
		self._connection_failed = False
		self._ready_event.clear()
		self._session_updated_event.clear()
		self._response_done_event.clear()
		self._session_finished_event.clear()
		self._session_started = False
		if self._ws_thread and self._ws_thread.is_alive():
			self._close_ws()
			self._join_ws_thread()
		self._open_connection()
		self._ready_event.wait(timeout=self.connect_timeout)
		return self._is_ws_connected()

	def _log_tts_unavailable_once(self):
		if self._tts_unavailable_logged:
			return
		self._tts_unavailable_logged = True
		logger.warning("TTS WebSocket is not connected; skipping this TTS turn")

	def _send_msg(self, tts_msg: TtsInputMessage):
		logger.info(f"Sending TTS message: {tts_msg.text[:200]}...")  # Log the beginning of the text for reference
		text = (tts_msg.text or "").strip()
		if not text:
			return
		self._ready_event.wait(timeout=self.connect_timeout)
		if not self._ws or not self._ws.sock or not self._ws.sock.connected:
			return
		self._eos_fired = False
		self._response_done_event.clear()
		self._send_started_at = time.monotonic()
		self._first_audio_at = None
		self._last_audio_at = None

		logger.info(f"准备发送 TTS 消息，文本长度: {len(text)}")
		emotion = tts_msg.emotion or self.emotion
		speed = tts_msg.speed or self.speed
		volume = tts_msg.volume or self.volume
		language = self._language_for_text(tts_msg.language or self.language, text)

		self.voice = self._voice_for_language(language)
		language_type = self._language_type_for_session(language)

		logger.info(f"TTS 消息参数 - Emotion: {emotion}, Speed: {speed}, Volume: {volume}, Language: {language}, session_started: {self._session_started}, current_emotion: {self._current_emotion}, current_speed: {self._current_speed}, current_volume: {self._current_volume}")
		language_config_changed = (
			self._session_started
			and (
				self.voice != self._current_voice
				or language_type != self._current_language_type
			)
		)
		if language_config_changed:
			if not self._restart_session_for_config():
				logger.warning(
					"AliQwen TTS could not restart mode=%s session for language change %s -> %s; "
					"sending text with the current session language.",
					self.mode,
					self._current_language_type,
					language_type,
				)
				self.voice = self._current_voice or self.voice
				language_type = self._current_language_type or language_type
		if not self._session_started:
			self._update_session_emotion(emotion, speed, volume, language_type)
		elif ((emotion and emotion != self._current_emotion) \
			or (speed is not None and speed != self._current_speed) \
			or (volume is not None and volume != self._current_volume) \
			or (self.voice != self._current_voice) \
			or (language_type != self._current_language_type)):
			logger.warning(
				"AliQwen TTS session config changed after session start; keeping current session config to avoid server invalid_value error."
			)

		# Failure also wakes the session update waiter; it is not an acknowledgement.
		if self._connection_failed or not self._is_ws_connected() or not self._session_started:
			return

		append_event = {
			"event_id": f"event_{int(time.time()*1000)}",
			"type": "input_text_buffer.append",
			"text": text,
		}
	    
		logger.info(f"发送 TTS 文本消息: {append_event}")
		self._ws.send(json.dumps(append_event))
		if self.mode == "commit":
			commit_event = {"event_id": f"event_{int(time.time()*1000)}", "type": "input_text_buffer.commit"}
			logger.info(f"发送 TTS 文本提交消息: {commit_event}")
			self._ws.send(json.dumps(commit_event))
		self._session_started = True

	def _restart_session_for_config(self) -> bool:
		if self.mode != "commit":
			logger.warning(
				"AliQwen TTS cannot change language inside mode=%s before buffered text is committed.",
				self.mode,
			)
			return False

		logger.info("AliQwen TTS restarting WebSocket session to apply language or voice change")
		self._session_restart_in_progress = True
		try:
			if self._is_ws_connected():
				self._session_finished_event.clear()
				self._send_session_finish()
				self._session_finished_event.wait(timeout=min(float(self.connect_timeout), 2.0))

			self._ready_event.clear()
			self._close_ws()
			self._join_ws_thread()
			self._connection_failed = False
			self._session_updated_event.clear()
			self._response_done_event.clear()
			self._session_finished_event.clear()
			self._session_started = False
			self._current_emotion = None
			self._current_speed = None
			self._current_volume = None
			self._current_pitch = None
			self._current_voice = None
			self._current_language_type = None
			self._open_connection()
			self._ready_event.wait(timeout=self.connect_timeout)
			return self._is_ws_connected()
		finally:
			self._session_restart_in_progress = False

	def _update_session_emotion(self, emotion: Optional[str], speed: Optional[float]=None, volume: Optional[float]=None, language_type: Optional[str]=None):
		logger.info(f"Updating TTS session emotion to: {emotion}, speed: {speed}, volume: {volume}")
		self._ready_event.wait(timeout=self.connect_timeout)
		if not self._ws or not self._ws.sock or not self._ws.sock.connected:
			return
		instruction = "使用更自然的语音合成，适合对话场景。"
		if emotion:
			emotion_chinese = emotion_to_chinese(emotion)
			instruction = f"使用{emotion_chinese}的语气进行语音合成，适合对话场景。"

		session = {
			"modalities": ["audio"],
			"mode": self.mode,
			"response_format": self.audio_format,
			"sample_rate": self.sample_rate,
			"voice": self.voice,
			"speech_rate": self.speed,
			"volume": self.volume
		}
		if language_type:
			session["language_type"] = language_type

		if speed is not None:
			session["speech_rate"] = speed
		if volume is not None:
			session["volume"] = volume

		if "instruct" in self.model:
			session["optimize_instructions"] = True
			session["instructions"] = instruction

		session_update = {
			"event_id": f"event_{int(time.time()*1000)}",
			"type": "session.update",
			"session": session,
		}
		logger.info(f"更新 TTS 会话: {session_update}")
		self._session_updated_event.clear()
		self._ws.send(json.dumps(session_update))
		if not self._session_updated_event.wait(timeout=self.connect_timeout):
			logger.warning("AliQwen TTS session.updated wait timed out; skipping text on unconfirmed session.")
			self._mark_connection_failed()
			return
		if self._connection_failed or not self._is_ws_connected():
			return
		self._current_emotion = emotion
		self._current_speed = speed
		self._current_volume = volume
		self._current_pitch = self.pitch
		self._current_voice = self.voice
		self._current_language_type = language_type
		self._session_started = True

	def _voice_for_language(self, language: Optional[str]) -> str:
		if _is_cantonese_language(language) and _model_supports_cantonese_voice(self.model):
			return self._cantonese_voice
		if _is_cantonese_language(language) and not self._unsupported_language_voice_logged:
			logger.warning(
				"Qwen realtime TTS model %s does not support Cantonese system voices; using configured voice %s.",
				self.model,
				self._default_voice,
			)
			self._unsupported_language_voice_logged = True
		return self._default_voice

	def _language_type_for_session(self, language: Optional[str]) -> str:
		key = str(language or self.language or "Chinese").strip().lower()
		language_type = QWEN_REALTIME_LANGUAGE_TYPES.get(key)
		if language_type:
			return language_type
		logger.warning("Unsupported Qwen realtime TTS language %s; falling back to Chinese.", language)
		return "Chinese"

	def _send_session_finish(self):
		if not self._ws or not self._ws.sock or not self._ws.sock.connected:
			return
		self._session_finished_event.clear()
		close_event = {"event_id": f"event_{int(time.time()*1000)}", "type": "session.finish"}
		self._ws.send(json.dumps(close_event))

	def _close_ws(self):
		try:
			if self._ws:
				self._ws.close()
		except Exception:
			pass

	def _join_ws_thread(self):
		with self._thread_lock:
			if self._ws_thread and self._ws_thread.is_alive():
				if self._ws_thread is threading.current_thread():
					return
				self._ws_thread.join(timeout=2)
			self._ws_thread = None

	def _extract_audio_base64(self, data: Dict[str, Any]) -> Optional[str]:
		if not isinstance(data, dict):
			return None
		# 常见字段兜底
		for key in ("audio", "delta", "audio_delta"):
			if key in data and data.get(key):
				return str(data.get(key))
		# 兼容 OpenAI Realtime 风格
		if data.get("type", "").endswith("audio.delta"):
			return str(data.get("delta", ""))
		output = data.get("output") or {}
		if isinstance(output, dict):
			for key in ("audio", "delta"):
				if key in output and output.get(key):
					return str(output.get(key))
		return None
