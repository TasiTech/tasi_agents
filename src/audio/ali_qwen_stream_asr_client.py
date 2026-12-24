import base64
import json
import os
import queue
import threading
import time
from typing import Any, Dict, Optional

import websocket

from src.common import logger, ASR_MESSAGE_ERROR
from src.common.constants import AsrClientState
from src.audio.base_asr_client import BaseASRClient
from src.audio.audio_message import AsrOutputMessage


class AliQwenStreamAsrClient(BaseASRClient):
	"""
	阿里百炼 Qwen Realtime ASR 客户端（WebSocket）。
	基于实时流式接口，支持队列式送入音频并回调识别结果。
	"""

	def __init__(self, asr_config: Dict[str, Any], asr_callback=None):
		super().__init__(asr_config=asr_config, asr_callback=asr_callback)
		self.config = asr_config or {}
		self.result_callback = asr_callback

		self.api_key = self.config.get("api_key") or os.getenv("DASHSCOPE_API_KEY")
		self.model = self.config.get("model", "qwen3-asr-flash-realtime")
		self.base_url = self.config.get(
			"base_url",
			"wss://dashscope.aliyuncs.com/api-ws/v1/realtime",
		)
		self.url = self.config.get("url") or f"{self.base_url}?model={self.model}"
		self.audio_format = self.config.get("format") or self.config.get("audio_format") or self.config.get("aformat", "pcm")
		self.sample_rate = int(self.config.get("sample_rate", 16000))
		self.language = self.config.get("language", "auto")
		self.enable_server_vad = bool(self.config.get("enable_server_vad", True))
		self.vad_threshold = float(self.config.get("vad_threshold", 0.0))
		self.vad_silence_ms = int(self.config.get("vad_silence_ms", 800))
		self.vad_prefix_padding_ms = int(self.config.get("vad_prefix_padding_ms", 0))
		self.max_audio_chunk_size = int(self.config.get("max_audio_chunk_size", 32000))
		self.connect_timeout = int(self.config.get("connect_timeout", 5))
		self._ws_thread = None
		self._ready_event = threading.Event()
		self._session_updated_event = threading.Event()
		self._ws: Optional[websocket.WebSocketApp] = None
		self._session_created = False
		self._session_started = False
		if not self.api_key:
			logger.warning("DashScope API 密钥缺失，AliQwenAsrClient 无法正常运行。")
		
		super().open()

	def _open_connection(self):
		with self._thread_lock:
			if self._ws_thread is None or not self._ws_thread.is_alive():
				if hasattr(self, "_ready_event"):
					self._ready_event.clear()
				self._ws = None
				self._ws_thread = threading.Thread(target=self._run_ws, daemon=True)
				self._ws_thread.start()
			elif getattr(self, "_session_created", False):
				self._ready_event.set()

	def _start_session(self):
		self._ready_event.wait(timeout=self.connect_timeout)
		if not self._ws or not self._ws.sock or not self._ws.sock.connected:
			logger.warning("AliQwen ASR WebSocket is not ready; session prewarm skipped.")
			return
		if not self._session_started:
			logger.info("AliQwen ASR prewarming session before audio input")
			self._update_session_mode()

	def _stop_session(self):
		self._send_session_finish()

	def _close_connection(self):
		if hasattr(self, "_ready_event"):
			self._ready_event.clear()
		self._close_ws()
		self._join_ws_thread()

	def _run_ws(self):
		if not self.api_key:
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
			self._ws.run_forever(ping_interval=20, ping_timeout=10)
		except Exception as e:
			logger.error(f"AliQwen ASR WebSocket 运行异常: {e}")

		finally:
			self._mark_ws_disconnected()

	def _on_open(self, ws):
		self._session_created = False
		self._session_started = False
		logger.info("AliQwen ASR WebSocket 已连接。")
		
	def _on_message(self, ws, message: str):
		try:
			logger.debug(f"AliQwen ASR 收到消息: {message}")
			data = json.loads(message)
			msg_type = data.get("type")

			msg_type = data.get("type", "")
			if msg_type == "session.created":
				logger.info(f"TTS 会话已创建。{message}")
				self._session_created = True
				self._session_started = False
				self._ready_event.set()

			if msg_type == "session.updated":
				logger.info(f"TTS 会话已更新。{message}")
				self._session_updated_event.set()

			asr_msg = self._extract_asr_message(data)
			logger.debug(f"AliQwen ASR 提取文本: {asr_msg} self.result_callback {self.result_callback}")
			if asr_msg and self.result_callback:
				self.result_callback(asr_msg)
			if msg_type == "session.finished":
				self.state = AsrClientState.ASR_CLIENT_STATE_CLOSE
				self._close_ws()
		except json.JSONDecodeError:
			logger.error(f"AliQwen ASR 收到无法解析的消息: {message}")
		except Exception as e:
			logger.error(f"AliQwen ASR 处理消息异常: {e}")

	def _on_error(self, ws, error):
		error_text = str(error)
		logger.warning(f"AliQwen ASR WebSocket 连接异常结束: {error_text}")
		self._mark_ws_disconnected()
		self.state = AsrClientState.ASR_CLIENT_STATE_CLOSE
		self.audio_queue.put(ASR_MESSAGE_ERROR)
		return
	
	def _update_session_mode(self):
		logger.info(f"AliQwen ASR 会话模式更新")
		# 可以根据不同模式调整内部状态或行为，例如是否启用情感识别等
		logger.info(f"Updating ASR session")
		if not self._ws or not self._ws.sock or not self._ws.sock.connected:
			return
	
		language = self._normalize_language(self.language)
		logger.info(f"AliQwen ASR 会话语言设置: {language}")
		self._session_updated_event.clear()
		session = {
			"modalities": ["text"],
			"input_audio_format": self.audio_format,
			"sample_rate": self.sample_rate,
		}
		if language != "auto":
			session["language"] = language

		if self.enable_server_vad:
			session["turn_detection"] = {
				"type": "server_vad",
				"threshold": self.vad_threshold,
				"silence_duration_ms": self.vad_silence_ms,
			}
			if self.vad_prefix_padding_ms:
				session["turn_detection"]["prefix_padding_ms"] = self.vad_prefix_padding_ms
		else:
			session["turn_detection"] = None
		event = {"event_id": f"event_{int(time.time()*1000)}", "type": "session.update", "session": session}
		if not self._send_json_event(event, "session.update"):
			return
		self._session_started = True
		if not self._session_updated_event.wait(timeout=self.connect_timeout):
			logger.warning(
				"AliQwen ASR session.updated wait timed out; sending audio with latest requested session config: event_id=%s connected=%s",
				event.get("event_id"),
				self._is_ws_connected(),
			)

	def _on_close(self, ws, close_status_code, close_msg):
		logger.info(f"AliQwen ASR WebSocket 连接关闭: {close_status_code} - {close_msg}")
		self._mark_ws_disconnected()
		self.state = AsrClientState.ASR_CLIENT_STATE_CLOSE

	def _process_audio(self, audio_data: bytes):
		logger.debug(f"AliQwen ASR _process_audio called with data size: {len(audio_data)} bytes")
		chunk_size = max(1, int(getattr(self, "max_audio_chunk_size", 32000) or 32000))
		if len(audio_data) <= chunk_size:
			self._send_audio_chunk(audio_data)
			return
		total_chunks = (len(audio_data) + chunk_size - 1) // chunk_size
		logger.info(
			"AliQwen ASR splitting large audio payload: total_bytes=%s chunk_size=%s chunks=%s",
			len(audio_data),
			chunk_size,
			total_chunks,
		)
		for index, start in enumerate(range(0, len(audio_data), chunk_size), start=1):
			chunk = audio_data[start : start + chunk_size]
			logger.debug(
				"AliQwen ASR sending split audio chunk %s/%s size=%s bytes",
				index,
				total_chunks,
				len(chunk),
			)
			self._send_audio_chunk(chunk)

	def _send_audio_chunk(self, audio_data: bytes):
		self._ready_event.wait(timeout=self.connect_timeout)
		if not self._ws or not self._ws.sock or not self._ws.sock.connected:
			logger.warning("ASR WebSocket 未连接，无法发送音频数据")
			return
		
		logger.debug(f"AliQwen ASR 发送音频数据，大小: {len(audio_data)} bytes self._session_started: {self._session_started}")
		if self._session_started is False:
			self._update_session_mode()
			self._session_started = True
			logger.info("AliQwen ASR 会话已开始，发送第一块音频")
        
		encoded = base64.b64encode(audio_data).decode("utf-8")
		event = {
			"event_id": f"event_{int(time.time()*1000)}",
			"type": "input_audio_buffer.append",
			"audio": encoded,
		}
		logger.debug(f"AliQwen ASR 发送音频数据，大小: {len(audio_data)} bytes")
		self._send_json_event(event, "audio.append")

	def _send_session_finish(self):
		if not self._ws or not self._ws.sock or not self._ws.sock.connected:
			return
		self._commit_audio(force=True)
		finish_event = {"event_id": f"event_{int(time.time()*1000)}", "type": "session.finish"}
		logger.debug("AliQwen ASR 发送会话结束事件")
		self._send_json_event(finish_event, "session.finish")

	def _commit_audio(self, force: bool = False):
		if not self._ws or not self._ws.sock or not self._ws.sock.connected:
			return
		if self.enable_server_vad and not force:
			logger.debug("AliQwen ASR server VAD enabled; explicit audio commit skipped")
			return
		commit_event = {"event_id": f"event_{int(time.time()*1000)}", "type": "input_audio_buffer.commit"}
		logger.debug("AliQwen ASR sending audio commit event")
		self._send_json_event(commit_event, "audio.commit")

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

	def _mark_ws_disconnected(self) -> None:
		if hasattr(self, "_ready_event"):
			self._ready_event.clear()
		if hasattr(self, "_session_updated_event"):
			self._session_updated_event.clear()
		self._session_created = False
		self._session_started = False

	def _is_ws_connected(self) -> bool:
		return bool(self._ws and self._ws.sock and self._ws.sock.connected)

	def _send_json_event(self, event: Dict[str, Any], description: str) -> bool:
		if not self._is_ws_connected():
			logger.warning("AliQwen ASR WebSocket is not connected; cannot send %s event_id=%s", description, event.get("event_id"))
			return False
		logger.debug("AliQwen ASR sending %s event_id=%s type=%s", description, event.get("event_id"), event.get("type"))
		try:
			self._ws.send(json.dumps(event, ensure_ascii=False))
		except Exception as exc:
			logger.warning(
				"AliQwen ASR failed to send %s event_id=%s: %s",
				description,
				event.get("event_id"),
				exc,
				exc_info=True,
			)
			self._mark_ws_disconnected()
			self.state = AsrClientState.ASR_CLIENT_STATE_CLOSE
			audio_queue = getattr(self, "audio_queue", None)
			if audio_queue is not None:
				audio_queue.put(ASR_MESSAGE_ERROR)
			return False
		logger.debug("AliQwen ASR sent %s event_id=%s", description, event.get("event_id"))
		return True

	def _extract_asr_message(self, data: Dict[str, Any]) -> AsrOutputMessage:
		if not isinstance(data, dict):
			return None
		msg_type = str(data.get("type") or "")
		if msg_type == "conversation.item.input_audio_transcription.text":
			text = str(data.get("text") or "")
			stash = str(data.get("stash") or "")
			preview = f"{text}{stash}"
			if not preview:
				return None
			return AsrOutputMessage(
				text=preview,
				language=data.get("language", "unknown"),
				emotion=data.get("emotion", None),
				result_type="partial",
			)
		if msg_type == "conversation.item.input_audio_transcription.completed":
			transcript = str(data.get("transcript") or "")
			if not transcript:
				return None
			return AsrOutputMessage(
				text=transcript,
				language=data.get("language", "unknown"),
				emotion=data.get("emotion", None),
				result_type="final",
			)
		if "transcript" not in data:
			return None

		return AsrOutputMessage(text=data["transcript"], language=data.get("language", "unknown"), emotion=data.get("emotion", None), result_type="final")

	def _normalize_language(self, language: Optional[str]) -> str:
		if not language:
			return "auto"
		language_map = {
			"auto": "auto",
			"cantonese": "zh",
			"粤语": "zh",
			"中文": "zh",
			"chinese": "zh",
			"mandarin": "zh",
			"普通话": "zh",
			"zh-cn": "zh",
			"zh_cn": "zh",
			"zh": "zh",
			"english": "en",
			"en-us": "en",
			"en_us": "en",
			"en": "en",
		}
		normalized = language.strip().lower()
		return language_map.get(normalized, language)
