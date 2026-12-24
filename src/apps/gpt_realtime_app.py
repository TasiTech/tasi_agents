import asyncio
import base64
import concurrent.futures
import datetime
import hashlib
import json
import queue
import threading
import time
from dataclasses import dataclass
from typing import Any

from fastapi import WebSocket
from starlette.websockets import WebSocketState

from src.agent.agents_manager import AgentsManager
from src.agent.runtime.usage import record_activity, record_agent_invocation
from src.apps.base_app import BaseApp
from src.apps.constants import (
    ASR_AUTO_LANGUAGE,
    ASR_FINAL_DEDUP_WINDOW_SECONDS,
    DEFAULT_OUTPUT_MODALITIES,
    DEFAULT_REALTIME_VOICE,
    OUTPUT_AUDIO_DELTA_TARGET_MS,
    RESPONSE_QUEUE_MAXSIZE,
)
from src.apps.tts_text import TtsTextStreamFilter, strip_markdown_for_tts
from src.audio import AudioClientFactory
from src.audio.audio_converter import AudioFormat, AudioStreamConverter, normalize_service_audio_format
from src.audio.tts_audio_recording import TtsAudioRecording, UserAudioRecording, create_tts_audio_recording, create_user_audio_recording
from src.common import g_config, logger
from src.common.constants import EOS, TTS_MESSAGE_FLUSH
from src.common.messages import ChunkMessage
from src.common.session_store import (
    append_session_event,
    append_session_message,
    append_session_tool_result,
    append_system_prompt_history,
    create_message_id,
    normalize_session_id,
)
from src.common.utils import random_uuid


@dataclass(frozen=True)
class _TimedTtsMessage:
    payload: Any
    received_at: float


@dataclass(frozen=True)
class _ResponseRequest:
    sequence: int
    event: dict[str, Any]
    queued_at: float


class GptRealtimeApp(BaseApp):
    """OpenAI Realtime WebSocket protocol adapter backed by TASI agents."""

    def __init__(
        self,
        ws: WebSocket,
        model: str | None = None,
        user_id: str | None = None,
        session_id: str | None = None,
    ):
        super().__init__()
        self.client_ws = ws
        self.user_id = self._resolve_user_id(user_id)
        self.session = normalize_session_id(session_id, create_if_missing=True)
        self.agent_name = self._resolve_agent_name(model)
        self.agent_args: dict[str, Any] = {"_disable_memory": True}
        self.history: list[dict[str, Any]] = []
        self.output_modalities = list(DEFAULT_OUTPUT_MODALITIES)
        self.instructions = ""
        self.realtime_tools: list[dict[str, Any]] = []
        self.realtime_tool_choice: Any = "auto"
        self._realtime_tool_names_by_call_id: dict[str, str] = {}
        self.voice = DEFAULT_REALTIME_VOICE
        self.audio_input_format: dict[str, Any] = {"type": "audio/pcm", "rate": 24000}
        self.audio_output_format: dict[str, Any] = {"type": "audio/pcm", "rate": 24000}
        self.input_audio_buffer = bytearray()
        self.pending_user_text = ""
        self.pending_user_item_id: str | None = None
        self.pending_transcription_item_id: str | None = None
        self._pending_user_text_key: tuple[str, str] | None = None
        self._last_resolved_user_input_key: tuple[str, str] | None = None
        self._user_input_times_by_key: dict[tuple[str, str], dict[str, Any]] = {}
        self._persisted_user_input_keys: set[tuple[str, str]] = set()
        self._asr_text_queue: queue.Queue[tuple[int, str] | str] = queue.Queue()
        self.response_queue: queue.Queue[dict[str, Any]] = queue.Queue(maxsize=RESPONSE_QUEUE_MAXSIZE)
        self._response_request_queue: queue.Queue[Any] = queue.Queue()
        self._closed = False
        self._close_started = False
        self._response_cancelled = False
        self._response_interrupted = False
        self._response_worker_busy = False
        self._active_response_id: str | None = None
        self._active_output_item_id: str | None = None
        self._audio_response_active = False
        self._tts_audio_queue: queue.Queue[Any] | None = None
        self._turn_lock = threading.Lock()
        self._current_turn_id = 0
        self._tts_client_id_counter = 0
        self._active_tts_client_id: int | None = None
        self._tts_clients_by_id: dict[int, Any] = {}
        self._last_accepted_asr_text = ""
        self._last_accepted_asr_time = 0.0
        self._server_vad_enabled = False
        self._server_vad_silence_duration_ms = 800
        self._server_vad_auto_response = True
        self._server_vad_interrupt_response = True
        self._server_vad_threshold = 0.2
        self._server_vad_prefix_padding_ms = 0
        self._auto_response_running = False
        self._event_loop: asyncio.AbstractEventLoop | None = None
        self._send_counter = 0
        self._response_sequence = 0
        self._response_worker_thread: threading.Thread | None = None
        self._active_response_future: concurrent.futures.Future[Any] | None = None
        self._asr_stream_converter = AudioStreamConverter()
        self._tts_stream_converter = AudioStreamConverter()
        self._asr_turn_chunks = 0
        self._asr_turn_client_audio_ms = 0.0
        self._asr_turn_service_audio_ms = 0.0
        self._asr_turn_started_at: float | None = None
        self._last_audio_append_at = 0.0
        self._asr_idle_commit_task: asyncio.Task[Any] | None = None
        self._asr_idle_commit_token = 0
        self._use_response_queue = False
        self._background_tasks: set[asyncio.Task[Any]] = set()
        self._pending_audio_client_events: list[dict[str, Any]] = []
        self._tts_recordings: dict[str, TtsAudioRecording] = {}
        self._user_audio_recording: UserAudioRecording | None = None

        self.agent = AgentsManager(user_id=self.user_id).load_agent(
            agent_name=self.agent_name,
            user_id=self.user_id,
            session_id=self.session,
            args=self.agent_args,
        )

    async def run(self):
        self._event_loop = asyncio.get_running_loop()
        self._use_response_queue = True
        self._start_response_worker()
        response_task = asyncio.create_task(self._response_loop(), name="GptRealtimeAppResponseLoop")
        try:
            await self._send_session_created()
            logger.info(
                "Realtime websocket run started: session=%s agent=%s %s",
                self.session,
                self.agent_name,
                self._ws_state_label(),
                )
            await self._listen_loop()
        except asyncio.CancelledError:
            logger.info(
                "Realtime websocket run cancelled: session=%s audio_response_active=%s tts_queue_size=%s %s",
                self.session,
                self._audio_response_active,
                self._tts_queue_size(),
                self._ws_state_label(),
            )
            raise
        except Exception as exc:
            if not self._closed:
                logger.info(
                    "GptRealtimeApp connection error: %s session=%s audio_response_active=%s tts_queue_size=%s %s",
                    exc,
                    self.session,
                    self._audio_response_active,
                    self._tts_queue_size(),
                    self._ws_state_label(),
                    exc_info=True,
                )
                await self._send_error(str(exc))
        finally:
            logger.info(
                "Realtime websocket run finalizing: session=%s audio_response_active=%s tts_queue_size=%s %s",
                self.session,
                self._audio_response_active,
                self._tts_queue_size(),
                self._ws_state_label(),
            )
            self._closed = True
            self._cancel_asr_idle_commit()
            for task in list(self._background_tasks):
                task.cancel()
            response_task.cancel()
            try:
                await response_task
            except (asyncio.CancelledError, Exception):
                pass
            self.close()

    async def _listen_loop(self):
        while not self._closed:
            await self.listen()

    async def _response_loop(self):
        while not self._closed:
            await self.response()

    def _start_response_worker(self) -> None:
        response_worker_thread = getattr(self, "_response_worker_thread", None)
        if response_worker_thread is not None and response_worker_thread.is_alive():
            return
        self._response_worker_thread = threading.Thread(
            target=self._response_generate_loop,
            name="GptRealtimeAppGenerateLoop",
            daemon=True,
        )
        self._response_worker_thread.start()

    def _response_generate_loop(self) -> None:
        logger.info("GptRealtimeApp response generate loop started")
        while not self._closed:
            try:
                request = self._response_request_queue.get(timeout=0.05)
            except queue.Empty:
                continue
            if request == EOS:
                break
            if not isinstance(request, _ResponseRequest):
                continue
            self._run_response_request(request)
        logger.info("GptRealtimeApp response generate loop exited")

    def _run_response_request(self, request: _ResponseRequest) -> None:
        loop = self._event_loop
        if loop is None or loop.is_closed() or self._closed:
            logger.info(
                "Realtime response.create dropped because event loop is unavailable: seq=%s queued_sec=%.3f %s",
                request.sequence,
                time.monotonic() - request.queued_at,
                self._ws_state_label(),
            )
            return
        started_at = time.monotonic()
        self._response_worker_busy = True
        logger.info(
            "Realtime response.create entered worker: seq=%s queued_sec=%.3f request_queue_size=%s %s pending_user_text_len=%s pending_asr_results=%s pending_tool_output=%s",
            request.sequence,
            started_at - request.queued_at,
            self._safe_queue_size(self._response_request_queue),
            self._client_event_summary(request.event),
            len(self.pending_user_text),
            self._safe_queue_size(self._asr_text_queue),
            self._agent_has_pending_realtime_tool_output(),
        )
        future = asyncio.run_coroutine_threadsafe(
            self._handle_response_create_locked(request.event, response_sequence=request.sequence),
            loop,
        )
        self._active_response_future = future
        try:
            while not self._closed:
                try:
                    future.result(timeout=0.1)
                    break
                except concurrent.futures.TimeoutError:
                    continue
        except concurrent.futures.CancelledError:
            logger.info(
                "Realtime response.create worker future cancelled: seq=%s elapsed_sec=%.3f audio_response_active=%s tts_queue_size=%s %s",
                request.sequence,
                time.monotonic() - started_at,
                self._audio_response_active,
                self._tts_queue_size(),
                self._ws_state_label(),
            )
        except Exception as exc:
            logger.info(
                "Realtime response.create worker failed: seq=%s elapsed_sec=%.3f exc_type=%s error=%s audio_response_active=%s tts_queue_size=%s %s",
                request.sequence,
                time.monotonic() - started_at,
                type(exc).__name__,
                exc,
                self._audio_response_active,
                self._tts_queue_size(),
                self._ws_state_label(),
                exc_info=True,
            )
        finally:
            if self._active_response_future is future:
                self._active_response_future = None
            self._active_response_id = None
            self._active_output_item_id = None
            self._response_worker_busy = False
            logger.info(
                "Realtime response.create exited worker: seq=%s elapsed_sec=%.3f audio_response_active=%s tts_queue_size=%s request_queue_size=%s %s",
                request.sequence,
                time.monotonic() - started_at,
                self._audio_response_active,
                self._tts_queue_size(),
                self._safe_queue_size(self._response_request_queue),
                self._ws_state_label(),
            )

    async def listen(self):
        try:
            if self.client_ws.application_state != WebSocketState.CONNECTED:
                logger.info(
                    "Realtime websocket listen skipped because websocket is not connected: session=%s audio_response_active=%s tts_queue_size=%s %s",
                    self.session,
                    self._audio_response_active,
                    self._tts_queue_size(),
                    self._ws_state_label(),
                )
                self._closed = True
                self._audio_response_active = False
                return
            message = await self.client_ws.receive()
            if message is None or message.get("type") == "websocket.disconnect":
                if isinstance(message, dict):
                    logger.info(
                        "Realtime websocket client disconnected: session=%s code=%s reason=%s audio_response_active=%s tts_queue_size=%s %s",
                        self.session,
                        message.get("code"),
                        message.get("reason"),
                        self._audio_response_active,
                        self._tts_queue_size(),
                        self._ws_state_label(),
                    )
                else:
                    logger.info(
                        "Realtime websocket receive returned no message: session=%s audio_response_active=%s tts_queue_size=%s %s",
                        self.session,
                        self._audio_response_active,
                        self._tts_queue_size(),
                        self._ws_state_label(),
                    )
                self._closed = True
                self._audio_response_active = False
                return
            if "text" in message:
                await self._handle_client_text(message["text"], background_response=True)
        except asyncio.CancelledError:
            return
        except RuntimeError as exc:
            logger.info(
                "Realtime websocket listen RuntimeError, marking closed: session=%s exc_type=%s error=%s audio_response_active=%s tts_queue_size=%s %s",
                self.session,
                type(exc).__name__,
                exc,
                self._audio_response_active,
                self._tts_queue_size(),
                self._ws_state_label(),
                exc_info=True,
            )
            self._closed = True
            self._audio_response_active = False
        except Exception as exc:
            logger.info(
                "Realtime websocket listen error, marking closed: session=%s exc_type=%s error=%s audio_response_active=%s tts_queue_size=%s %s",
                self.session,
                type(exc).__name__,
                exc,
                self._audio_response_active,
                self._tts_queue_size(),
                self._ws_state_label(),
                exc_info=True,
            )
            self._closed = True
            self._audio_response_active = False

    async def response(self):
        try:
            if self._closed:
                return
            try:
                payload = self.response_queue.get_nowait()
            except queue.Empty:
                await asyncio.sleep(0.01)
                return
            await self._send_now(payload)
        except asyncio.CancelledError:
            return
        except Exception as exc:
            logger.info(
                "Realtime websocket response error, marking closed: session=%s exc_type=%s error=%s audio_response_active=%s tts_queue_size=%s %s",
                self.session,
                type(exc).__name__,
                exc,
                self._audio_response_active,
                self._tts_queue_size(),
                self._ws_state_label(),
                exc_info=True,
            )
            self._closed = True
            self._audio_response_active = False

    async def _handle_client_text(self, text_message: str, *, background_response: bool = False):
        try:
            event = json.loads(text_message)
        except json.JSONDecodeError:
            logger.info(
                "Realtime websocket client event invalid JSON: text_len=%s %s",
                len(text_message),
                self._ws_state_label(),
            )
            self._persist_realtime_client_event(
                {
                    "type": "invalid_json",
                    "text_len": len(text_message),
                    "text_preview": text_message[:1000],
                },
                event_type="invalid_json",
            )
            await self._send_error("Invalid JSON event payload.")
            return

        event_type = event.get("type")
        if event_type == "input_audio_buffer.append":
            self._record_realtime_audio_append_event(event)
        else:
            if event_type in {"input_audio_buffer.commit", "input_audio_buffer.clear", "response.create"}:
                self._flush_realtime_audio_append_events(reason=str(event_type))
            self._persist_realtime_client_event(event)
        if event_type != "input_audio_buffer.append":
            logger.info(
                "Realtime websocket client event received: %s audio_response_active=%s tts_queue_size=%s %s",
                self._client_event_summary(event),
                self._audio_response_active,
                self._tts_queue_size(),
                self._ws_state_label(),
            )
        if event_type == "session.update":
            await self._handle_session_update(event)
        elif event_type == "conversation.item.create":
            await self._handle_conversation_item_create(event)
        elif event_type == "response.create":
            if background_response:
                task = asyncio.create_task(self._handle_response_create(event), name="GptRealtimeAppResponseCreate")
                self._background_tasks.add(task)
                task.add_done_callback(self._background_tasks.discard)
            else:
                await self._handle_response_create(event)
        elif event_type == "response.cancel":
            logger.info(
                "Realtime interrupt event received from client: %s active_response_id=%s worker_busy=%s audio_response_active=%s response_queue_size=%s request_queue_size=%s tts_queue_size=%s %s",
                self._client_event_summary(event),
                self._active_response_id,
                self._response_worker_busy,
                self._audio_response_active,
                self._safe_queue_size(self.response_queue),
                self._safe_queue_size(self._response_request_queue),
                self._tts_queue_size(),
                self._ws_state_label(),
            )
            self._interrupt_active_response("client_response_cancel")
            await self._send({"type": "response.cancelled", "event_id": self._event_id()})
        elif event_type == "input_audio_buffer.append":
            await self._handle_input_audio_append(event)
        elif event_type == "input_audio_buffer.commit":
            self._flush_realtime_audio_append_events(reason="input_audio_buffer.commit")
            await self._handle_input_audio_commit()
        elif event_type == "input_audio_buffer.clear":
            self._flush_realtime_audio_append_events(reason="input_audio_buffer.clear")
            self._finish_user_audio_recording("cleared")
            self.input_audio_buffer.clear()
            await self._send({"type": "input_audio_buffer.cleared", "event_id": self._event_id()})
        else:
            await self._send_error(f"Unsupported realtime client event: {event_type}", event)

    async def _handle_session_update(self, event: dict[str, Any]):
        self._event_loop = asyncio.get_running_loop()
        session_update = event.get("session") or {}
        if not isinstance(session_update, dict):
            await self._send_error("session.update requires a session object.", event)
            return
        from src.agent import vm
        if vm.required() and session_update.get("tools"):
            await self._send_error("Realtime client tools are disabled on the VM control plane.", event)
            return

        audio = session_update.get("audio") if isinstance(session_update.get("audio"), dict) else {}
        audio_input = audio.get("input") if isinstance(audio.get("input"), dict) else {}
        audio_output = audio.get("output") if isinstance(audio.get("output"), dict) else {}
        requested_language = audio_output.get("language") or session_update.get("language")
        language_changed = False
        if requested_language is not None:
            next_language = self._resolve_response_language(requested_language)
            language_changed = self.agent_args.get("language") != next_language
            self._set_response_language(next_language)
            self.agent_args["language"] = self.language

        model = session_update.get("model")
        next_agent_name = self._resolve_agent_name(model or self.agent_name)
        if next_agent_name != self.agent_name or language_changed:
            self.agent_name = next_agent_name
            self.agent = AgentsManager(user_id=self.user_id).load_agent(
                agent_name=self.agent_name,
                user_id=self.user_id,
                session_id=self.session,
                args=self.agent_args,
            )

        if "instructions" in session_update:
            self.instructions = str(session_update.get("instructions") or "")
            self._persist_realtime_client_instructions(self.instructions)
        else:
            self.instructions = str(self.instructions or "")
        self.output_modalities = self._normalize_modalities(
            session_update.get("output_modalities") or session_update.get("modalities") or self.output_modalities
        )
        input_format = audio_input.get("format") or session_update.get("input_audio_format")
        output_format = audio_output.get("format") or session_update.get("output_audio_format")
        if isinstance(input_format, dict):
            self.audio_input_format = input_format
        elif isinstance(input_format, str):
            self.audio_input_format = {"type": input_format}
        if isinstance(output_format, dict):
            self.audio_output_format = output_format
        elif isinstance(output_format, str):
            self.audio_output_format = {"type": output_format}
        requested_voice = audio_output.get("voice") or session_update.get("voice")
        turn_detection = audio_input.get("turn_detection")
        if turn_detection is None and "turn_detection" in session_update:
            turn_detection = session_update.get("turn_detection")
        if isinstance(turn_detection, dict):
            self._server_vad_enabled = turn_detection.get("type") in {"server_vad", "semantic_vad"}
            self._server_vad_silence_duration_ms = int(turn_detection.get("silence_duration_ms") or 500)
            self._server_vad_auto_response = bool(turn_detection.get("create_response", True))
            self._server_vad_interrupt_response = bool(
                turn_detection.get("interrupt_response", self._server_vad_interrupt_response)
            )
            self._server_vad_threshold = float(turn_detection.get("threshold") or self._server_vad_threshold)
            self._server_vad_prefix_padding_ms = int(turn_detection.get("prefix_padding_ms") or 0)
        elif turn_detection is None and audio_input:
            self._server_vad_enabled = False
        self._apply_asr_turn_detection_settings()
        self.realtime_tools = session_update.get("tools") if isinstance(session_update.get("tools"), list) else self.realtime_tools
        self.realtime_tool_choice = session_update.get("tool_choice", self.realtime_tool_choice)
        self._configure_agent_realtime_tools()
        self.voice = str(requested_voice or self.voice)
        if self._server_vad_enabled:
            await self._ensure_asr_client_for_session_update()
        await self._send({"type": "session.updated", "event_id": self._event_id(), "session": self._session_payload()})

    async def _handle_conversation_item_create(self, event: dict[str, Any]):
        item = event.get("item") or {}
        if not isinstance(item, dict):
            await self._send_error("conversation.item.create requires an item object.", event)
            return

        item_id = item.get("id") or f"item_{random_uuid()}"
        item["id"] = item_id
        if item.get("type") == "function_call_output":
            await self._handle_function_call_output_item(item, event)
            return
        text = self._extract_text_from_item(item)
        audio = self._extract_audio_from_item(item)
        if text:
            self.pending_user_text = text
            self.pending_user_item_id = item_id
            self._pending_user_text_key = ("item", str(item_id))
        if audio:
            self.pending_user_item_id = item_id
            self.pending_transcription_item_id = item_id
            if self._server_vad_enabled:
                await asyncio.to_thread(self._stream_audio_to_asr, audio)
            else:
                self.input_audio_buffer.extend(audio)

        await self._send({"type": "conversation.item.added", "event_id": self._event_id(), "item": item})
        await self._send({"type": "conversation.item.done", "event_id": self._event_id(), "item": item})

    async def _handle_function_call_output_item(self, item: dict[str, Any], event: dict[str, Any]) -> None:
        from src.agent import vm
        if vm.required():
            await self._send_error("Realtime tool outputs are disabled on the VM control plane.", event)
            return
        call_id = str(item.get("call_id") or "").strip()
        if not call_id:
            await self._send_error("function_call_output requires call_id.", event, code="invalid_event")
            return
        output = item.get("output")
        if output is None:
            output = ""
        handler = getattr(self.agent, "add_function_call_output", None)
        if not callable(handler):
            await self._send_error(
                f"Agent '{self.agent_name}' does not support realtime function_call_output.",
                event,
                code="unsupported_event",
            )
            return
        if not handler(call_id, str(output)):
            await self._send_error(f"Unknown realtime function call id: {call_id}", event, code="unknown_call_id")
            return
        tool_name = self._realtime_tool_names_by_call_id.get(call_id, "")
        try:
            append_session_tool_result(
                user_id=self.user_id,
                session_id=self.session,
                tool_call_id=call_id,
                tool_name=tool_name,
                content=str(output),
                agent_name=self.agent.name if self.agent else self.agent_name,
                source="gpt_realtime_app",
                success=True,
            )
            logger.info(
                "Realtime function_call_output persisted: call_id=%s name=%s output_len=%s",
                call_id,
                tool_name,
                len(str(output)),
            )
        except Exception as exc:
            logger.warning("Failed to persist realtime function_call_output: %s", exc)
        await self._send({"type": "conversation.item.created", "event_id": self._event_id(), "item": item})

    async def _handle_input_audio_append(self, event: dict[str, Any]):
        audio_b64 = event.get("audio")
        if not isinstance(audio_b64, str) or not audio_b64:
            await self._send_error("input_audio_buffer.append requires non-empty base64 audio.", event)
            return
        try:
            audio = base64.b64decode(audio_b64)
        except Exception:
            await self._send_error("input_audio_buffer.append audio is not valid base64.", event)
            return
        if not self.pending_user_item_id:
            self.pending_user_item_id = f"item_{random_uuid()}"
        if not self.pending_transcription_item_id:
            self.pending_transcription_item_id = self.pending_user_item_id
        if self._server_vad_enabled:
            await asyncio.to_thread(self._stream_audio_to_asr, audio)
            self._schedule_asr_idle_commit()
        else:
            self.input_audio_buffer.extend(audio)

    async def _handle_input_audio_commit(self):
        item_id = self.pending_user_item_id or f"item_{random_uuid()}"
        self.pending_user_item_id = item_id
        self.pending_transcription_item_id = item_id
        self._cancel_asr_idle_commit()
        await self._send_input_audio_committed(item_id)
        if self._server_vad_enabled:
            await asyncio.to_thread(self._force_commit_asr_stream)
        else:
            await asyncio.to_thread(self._commit_audio_to_asr)

    async def _handle_response_create(self, event: dict[str, Any]):
        self._flush_realtime_audio_append_events(reason="response.create")
        response_active = self._has_active_response()
        if response_active:
            logger.info(
                "Realtime response.create enqueued behind active response: %s audio_response_active=%s tts_queue_size=%s request_queue_size=%s %s",
                self._client_event_summary(event),
                self._audio_response_active,
                self._tts_queue_size(),
                self._safe_queue_size(self._response_request_queue),
                self._ws_state_label(),
            )
        self._response_sequence += 1
        response_sequence = self._response_sequence
        request = _ResponseRequest(sequence=response_sequence, event=event, queued_at=time.monotonic())
        if not self._use_response_queue or self._event_loop is None or self._event_loop.is_closed():
            logger.info(
                "Realtime response.create running inline: seq=%s %s pending_user_text_len=%s pending_asr_results=%s pending_tool_output=%s %s",
                response_sequence,
                self._client_event_summary(event),
                len(self.pending_user_text),
                self._safe_queue_size(self._asr_text_queue),
                self._agent_has_pending_realtime_tool_output(),
                self._ws_state_label(),
            )
            await self._handle_response_create_locked(event, response_sequence=response_sequence)
            return
        self._response_request_queue.put(request)
        logger.info(
            "Realtime response.create enqueued: seq=%s queue_size=%s active_before_enqueue=%s %s",
            response_sequence,
            self._safe_queue_size(self._response_request_queue),
            response_active,
            self._client_event_summary(event),
        )

    async def _handle_response_create_locked(self, event: dict[str, Any], *, response_sequence: int):
        response_config = event.get("response") if isinstance(event.get("response"), dict) else {}
        modalities = self._normalize_modalities(
            response_config.get("output_modalities") or response_config.get("modalities") or self.output_modalities
        )
        response_id = f"resp_{random_uuid()}"
        output_item_id = f"item_{random_uuid()}"
        content_part_id = f"part_{random_uuid()}"
        self._response_cancelled = False
        self._response_interrupted = False
        self._active_response_id = response_id
        self._active_output_item_id = output_item_id
        logger.info(
            "Realtime response.create handling: seq=%s response_id=%s modalities=%s pending_tool_output=%s pending_asr_results=%s",
            response_sequence,
            response_id,
            modalities,
            self._agent_has_pending_realtime_tool_output(),
            self._safe_queue_size(self._asr_text_queue),
        )

        await self._send(
            {
                "type": "response.created",
                "event_id": self._event_id(),
                "response": self._response_payload(response_id, status="in_progress", output=[]),
            }
        )

        pending_tool_output = self._agent_has_pending_realtime_tool_output()
        query = "" if pending_tool_output else await self._resolve_pending_text()
        if not query and not pending_tool_output:
            await self._finish_empty_response(response_id)
            return
        if self.agent is None:
            await self._send_error(f"Agent '{self.agent_name}' could not be loaded.")
            await self._finish_empty_response(response_id, status="failed")
            return

        if query:
            self._persist_user_message_once(query)

        await self._send(
            {
                "type": "response.output_item.added",
                "event_id": self._event_id(),
                "response_id": response_id,
                "output_index": 0,
                "item": self._assistant_item(output_item_id, status="in_progress"),
            }
        )

        if "text" in modalities:
            await self._send(
                {
                    "type": "response.content_part.added",
                    "event_id": self._event_id(),
                    "response_id": response_id,
                    "item_id": output_item_id,
                    "output_index": 0,
                    "content_index": 0,
                    "part": {"id": content_part_id, "type": "output_text", "text": ""},
                }
            )

        assistant_text = ""
        assistant_message_id = create_message_id()
        assistant_has_realtime_tool_call = False
        assistant_started_at: str | None = None
        tts = None
        tts_producer_done: asyncio.Event | None = None
        tts_audio_task: asyncio.Task | None = None
        tts_start_failed = False
        tts_text_filter = TtsTextStreamFilter()
        for chunk_message in self._iter_agent_chunks(query):
            if self._response_cancelled:
                logger.info(
                    "Realtime response generation interrupted before processing next chunk: seq=%s response_id=%s assistant_text_len=%s audio_response_active=%s tts_queue_size=%s %s",
                    response_sequence,
                    response_id,
                    len(assistant_text),
                    self._audio_response_active,
                    self._tts_queue_size(),
                    self._ws_state_label(),
                )
                break
            if getattr(chunk_message, "data_type", "") == "realtime_function_call":
                assistant_has_realtime_tool_call = True
                if tts is not None:
                    self._flush_tts_text(tts, stream_filter=tts_text_filter, reason="before_realtime_function_call")
                await self._send_realtime_function_call(
                    chunk_message.content,
                    response_id=response_id,
                    item_id=output_item_id,
                )
                continue
            if getattr(chunk_message, "data_type", "") == "reasoning_content":
                continue
            delta = str(getattr(chunk_message, "content", "") or "")
            if not delta:
                continue
            if assistant_started_at is None:
                chunk_time = str(getattr(chunk_message, "time", "") or "").strip()
                assistant_started_at = chunk_time or datetime.datetime.now().isoformat()
            assistant_text += delta
            if "text" in modalities:
                await self._send(
                    {
                        "type": "response.output_text.delta",
                        "event_id": self._event_id(),
                        "response_id": response_id,
                        "item_id": output_item_id,
                        "output_index": 0,
                        "content_index": 0,
                        "delta": delta,
                    }
                )
            if "audio" in modalities:
                await self._send(
                    {
                        "type": "response.output_audio_transcript.delta",
                        "event_id": self._event_id(),
                        "response_id": response_id,
                        "item_id": output_item_id,
                        "output_index": 0,
                        "content_index": 0,
                        "delta": delta,
                    }
                )
            if "audio" in modalities and tts is None and not tts_start_failed:
                tts, tts_producer_done, tts_audio_task = await self._start_streaming_audio_response(
                    response_id,
                    output_item_id,
                )
                tts_start_failed = tts is None
            if tts is not None:
                try:
                    self._send_tts_text(tts, delta, tts_text_filter)
                except Exception as exc:
                    logger.info("GptRealtimeApp streaming TTS text enqueue failed: %s", exc, exc_info=True)
                    if tts_producer_done is not None:
                        tts_producer_done.set()
                    tts_start_failed = True
                    tts = None
            await asyncio.sleep(0)

        if "text" in modalities:
            await self._send(
                {
                    "type": "response.output_text.done",
                    "event_id": self._event_id(),
                    "response_id": response_id,
                    "item_id": output_item_id,
                    "output_index": 0,
                    "content_index": 0,
                    "text": assistant_text,
                }
            )
            await self._send(
                {
                    "type": "response.content_part.done",
                    "event_id": self._event_id(),
                    "response_id": response_id,
                    "item_id": output_item_id,
                    "output_index": 0,
                    "content_index": 0,
                    "part": {"id": content_part_id, "type": "output_text", "text": assistant_text},
                }
            )

        if "audio" in modalities:
            await self._send(
                {
                    "type": "response.output_audio_transcript.done",
                    "event_id": self._event_id(),
                    "response_id": response_id,
                    "item_id": output_item_id,
                    "output_index": 0,
                    "content_index": 0,
                    "transcript": assistant_text,
                }
            )

        if tts_audio_task is not None:
            try:
                if tts is not None:
                    self._flush_tts_text(tts, stream_filter=tts_text_filter, reason="response_done")
                    tts.synthesize([EOS])
            except Exception as exc:
                logger.info("GptRealtimeApp TTS EOS enqueue failed: %s", exc, exc_info=True)
            if tts_producer_done is not None:
                tts_producer_done.set()
            await tts_audio_task
        elif "audio" in modalities:
            await self._send_output_audio_done(response_id, output_item_id)

        if assistant_text and not assistant_has_realtime_tool_call:
            assistant_completed_at = datetime.datetime.now().isoformat()
            append_session_message(
                user_id=self.user_id,
                session_id=self.session,
                role="assistant",
                content=assistant_text,
                message_id=assistant_message_id,
                agent_name=self.agent.name if self.agent else self.agent_name,
                source="gpt_realtime_app",
                record_type="final_result",
                started_at=assistant_started_at or assistant_completed_at,
                completed_at=assistant_completed_at,
            )
        output_item = self._assistant_item(output_item_id, status="completed", text=assistant_text)
        await self._send(
            {
                "type": "response.output_item.done",
                "event_id": self._event_id(),
                "response_id": response_id,
                "output_index": 0,
                "item": output_item,
            }
        )
        status = "cancelled" if self._response_cancelled else "completed"
        if status == "cancelled":
            logger.info(
                "Realtime response completing as cancelled: seq=%s response_id=%s interrupted=%s assistant_text_len=%s audio_response_active=%s tts_queue_size=%s %s",
                response_sequence,
                response_id,
                self._response_interrupted,
                len(assistant_text),
                self._audio_response_active,
                self._tts_queue_size(),
                self._ws_state_label(),
            )
        await self._send(
            {
                "type": "response.done",
                "event_id": self._event_id(),
                "response": self._response_payload(response_id, status=status, output=[output_item]),
            }
        )
        await self._send_rate_limits()
        if self._active_response_id == response_id:
            self._active_response_id = None
            self._active_output_item_id = None

    def _iter_agent_chunks(self, query: str):
        result_queue: queue.Queue[Any] = queue.Queue()
        generation_id = f"gen_{random_uuid()}"
        started_at = time.monotonic()
        last_empty_log_at = started_at
        consumed_count = 0

        logger.info(
            "GptRealtimeApp agent generation worker starting: generation_id=%s query_len=%s history_len=%s agent=%s %s",
            generation_id,
            len(str(query or "")),
            len(self.history),
            self.agent_name,
            self._ws_state_label(),
        )

        def worker():
            produced_count = 0
            try:
                if query:
                    record_agent_invocation(self.agent)
                for chunk_message in self.agent.generate(query=query, history=self.history):
                    if self._response_cancelled:
                        logger.info(
                            "GptRealtimeApp agent generation worker cancelled before enqueue: generation_id=%s produced=%s elapsed_sec=%.3f",
                            generation_id,
                            produced_count,
                            time.monotonic() - started_at,
                        )
                        break
                    produced_count += 1
                    logger.info(
                        "GptRealtimeApp agent generation produced chunk: generation_id=%s produced=%s chunk_type=%s data_type=%s content_len=%s content_preview=%s",
                        generation_id,
                        produced_count,
                        getattr(chunk_message, "chunk_type", ""),
                        getattr(chunk_message, "data_type", ""),
                        len(str(getattr(chunk_message, "content", "") or "")),
                        self._preview_for_log(getattr(chunk_message, "content", ""), limit=240),
                    )
                    result_queue.put(chunk_message)
            except Exception as exc:
                logger.info(
                    "GptRealtimeApp agent generation worker failed: generation_id=%s produced=%s elapsed_sec=%.3f error=%s",
                    generation_id,
                    produced_count,
                    time.monotonic() - started_at,
                    exc,
                    exc_info=True,
                )
                result_queue.put(exc)
            finally:
                result_queue.put(EOS)
                logger.info(
                    "GptRealtimeApp agent generation worker finished: generation_id=%s produced=%s elapsed_sec=%.3f queue_size=%s",
                    generation_id,
                    produced_count,
                    time.monotonic() - started_at,
                    self._safe_queue_size(result_queue),
                )

        thread = threading.Thread(target=worker, name="GptRealtimeAgentGenerate", daemon=True)
        thread.start()
        while True:
            try:
                item = result_queue.get(timeout=0.05)
            except queue.Empty:
                if self._response_cancelled:
                    logger.info(
                        "GptRealtimeApp agent generation consumer cancelled while waiting: generation_id=%s consumed=%s elapsed_sec=%.3f worker_alive=%s",
                        generation_id,
                        consumed_count,
                        time.monotonic() - started_at,
                        thread.is_alive(),
                    )
                    break
                now = time.monotonic()
                if now - last_empty_log_at >= 1.0:
                    logger.info(
                        "GptRealtimeApp agent generation queue still empty: generation_id=%s consumed=%s elapsed_sec=%.3f worker_alive=%s response_cancelled=%s",
                        generation_id,
                        consumed_count,
                        now - started_at,
                        thread.is_alive(),
                        self._response_cancelled,
                    )
                    last_empty_log_at = now
                continue
            if item == EOS:
                logger.info(
                    "GptRealtimeApp agent generation consumer received EOS: generation_id=%s consumed=%s elapsed_sec=%.3f worker_alive=%s",
                    generation_id,
                    consumed_count,
                    time.monotonic() - started_at,
                    thread.is_alive(),
                )
                break
            if isinstance(item, Exception):
                logger.info("GptRealtimeApp agent generation failed: %s", item)
                yield ChunkMessage(
                    chunk_type="final_chunk",
                    data_type="text",
                    content=f"LLM request failed: {item}",
                    time=str(datetime.datetime.now()),
                    agent_name=self.agent_name,
                )
                break
            consumed_count += 1
            logger.info(
                "GptRealtimeApp agent generation yielding chunk: generation_id=%s consumed=%s chunk_type=%s data_type=%s content_len=%s content_preview=%s",
                generation_id,
                consumed_count,
                getattr(item, "chunk_type", ""),
                getattr(item, "data_type", ""),
                len(str(getattr(item, "content", "") or "")),
                self._preview_for_log(getattr(item, "content", ""), limit=240),
            )
            yield item

    def _iter_agent_text(self, query: str):
        for chunk_message in self._iter_agent_chunks(query):
            chunk_content = getattr(chunk_message, "content", None)
            if chunk_content and getattr(chunk_message, "data_type", "") not in {"realtime_function_call", "reasoning_content"}:
                yield str(chunk_content)

    async def _start_streaming_audio_response(
        self,
        response_id: str,
        item_id: str,
    ) -> tuple[Any | None, asyncio.Event | None, asyncio.Task | None]:
        audio_queue: queue.Queue[Any] = queue.Queue()
        producer_done = asyncio.Event()
        started_at = time.monotonic()
        tts = None
        self._audio_response_active = True
        self._tts_audio_queue = audio_queue
        try:
            tts_overrides = self._tts_client_overrides()
            tts = self._get_tts_client(tts_overrides)
            if not tts.is_running():
                tts.start()
            self._start_tts_recording(response_id, tts)
            audio_task = asyncio.create_task(
                self._drain_streaming_tts_audio(
                    response_id=response_id,
                    item_id=item_id,
                    tts=tts,
                    audio_queue=audio_queue,
                    producer_done=producer_done,
                    started_at=started_at,
                )
            )
            return tts, producer_done, audio_task
        except Exception as exc:
            logger.info(
                "GptRealtimeApp streaming TTS failed to start: %s response_id=%s elapsed_sec=%.3f %s",
                exc,
                response_id,
                time.monotonic() - started_at,
                self._ws_state_label(),
                exc_info=True,
            )
            self._audio_response_active = False
            self._tts_stream_converter.reset()
            if tts is not None:
                try:
                    tts.stop()
                    self._release_tts_client(tts)
                except Exception:
                    pass
            self._tts_audio_queue = None
            producer_done.set()
            return None, None, None

    def _send_tts_text(self, tts: Any, text: str, stream_filter: TtsTextStreamFilter) -> None:
        tts_text = stream_filter.feed(text)
        if not tts_text:
            return
        tts.synthesize(
            [
                self._tts_input_message(tts_text)
            ]
        )

    def _flush_tts_text(self, tts: Any, *, stream_filter: TtsTextStreamFilter | None = None, reason: str) -> None:
        try:
            if stream_filter is not None:
                tts_text = stream_filter.finish()
                if tts_text:
                    tts.synthesize([self._tts_input_message(tts_text)])
            tts.synthesize([TTS_MESSAGE_FLUSH])
            logger.info("GptRealtimeApp streaming TTS text flush enqueued: reason=%s", reason)
        except Exception as exc:
            logger.info("GptRealtimeApp streaming TTS text flush failed: reason=%s error=%s", reason, exc, exc_info=True)

    async def _drain_streaming_tts_audio(
        self,
        *,
        response_id: str,
        item_id: str,
        tts: Any,
        audio_queue: queue.Queue[Any],
        producer_done: asyncio.Event,
        started_at: float,
    ) -> None:
        audio_done_sent = False
        audio_chunk_count = 0
        output_audio_bytes_total = 0
        exit_reason = "loop_condition"
        try:
            idle_started_at: float | None = None
            while self._audio_response_active and not self._response_cancelled:
                try:
                    queue_message = audio_queue.get(timeout=0.05)
                except queue.Empty:
                    has_pending = False
                    for queue_name in ("text_queue", "sentence_queue"):
                        pending_queue = getattr(tts, queue_name, None)
                        has_pending = has_pending or bool(pending_queue is not None and not pending_queue.empty())
                    if has_pending or not producer_done.is_set():
                        idle_started_at = None
                    else:
                        idle_started_at = idle_started_at or time.monotonic()
                        if time.monotonic() - idle_started_at > 1.0:
                            exit_reason = "idle_timeout"
                            break
                    await asyncio.sleep(0)
                    continue
                message, received_at = self._unwrap_tts_queue_message(queue_message)
                idle_started_at = None
                if message == EOS:
                    exit_reason = "tts_eos"
                    break
                audio_bytes, tts_format = self._extract_tts_audio_bytes(message, tts)
                if audio_bytes:
                    client_format = self._client_output_audio_format()
                    output_audio = self._convert_audio_or_original(
                        audio_bytes,
                        tts_format,
                        client_format,
                        "realtime streaming tts output",
                        stream_converter=self._tts_stream_converter,
                    )
                    for output_chunk in self._iter_output_audio_chunks(output_audio, client_format):
                        if self._closed or not self._audio_response_active:
                            exit_reason = "closed" if self._closed else "audio_inactive"
                            break
                        audio_chunk_count += 1
                        output_audio_bytes_total += len(output_chunk)
                        await self._send(
                            {
                                "type": "response.output_audio.delta",
                                "event_id": self._event_id(),
                                "response_id": response_id,
                                "item_id": item_id,
                                "output_index": 0,
                                "content_index": 0,
                                "delta": base64.b64encode(output_chunk).decode("utf-8"),
                            }
                        )
                        logger.info(
                            "GptRealtimeApp output audio delta queued: response_id=%s item_id=%s chunk=%s bytes=%s duration_sec=%.3f total_bytes=%s source_queue_size=%s response_queue_size=%s elapsed_sec=%.3f %s",
                            response_id,
                            item_id,
                            audio_chunk_count,
                            len(output_chunk),
                            self._audio_duration_seconds(output_chunk, client_format),
                            output_audio_bytes_total,
                            self._safe_queue_size(audio_queue),
                            self._safe_queue_size(self.response_queue),
                            time.monotonic() - started_at,
                            self._ws_state_label(),
                        )
                        await self._throttle_output_audio(output_chunk, client_format)
            if self._response_cancelled:
                exit_reason = "response_cancelled"
            elif self._closed:
                exit_reason = "closed"
            elif not self._audio_response_active and exit_reason == "loop_condition":
                exit_reason = "audio_inactive"
            logger.info(
                "GptRealtimeApp streaming TTS drain exiting: response_id=%s item_id=%s reason=%s chunks=%s output_bytes=%s source_queue_size=%s response_queue_size=%s producer_done=%s response_cancelled=%s audio_response_active=%s elapsed_sec=%.3f %s",
                response_id,
                item_id,
                exit_reason,
                audio_chunk_count,
                output_audio_bytes_total,
                self._safe_queue_size(audio_queue),
                self._safe_queue_size(self.response_queue),
                producer_done.is_set(),
                self._response_cancelled,
                self._audio_response_active,
                time.monotonic() - started_at,
                self._ws_state_label(),
            )
            await self._send_output_audio_done(response_id, item_id)
            audio_done_sent = True
        except Exception as exc:
            logger.info(
                "GptRealtimeApp streaming TTS failed: %s response_id=%s chunks=%s output_bytes=%s elapsed_sec=%.3f %s",
                exc,
                response_id,
                audio_chunk_count,
                output_audio_bytes_total,
                time.monotonic() - started_at,
                self._ws_state_label(),
                exc_info=True,
            )
        finally:
            if not audio_done_sent:
                if not self._closed and self.client_ws.application_state == WebSocketState.CONNECTED:
                    await self._send_output_audio_done(response_id, item_id)
            self._audio_response_active = False
            self._tts_stream_converter.reset()
            try:
                tts.stop()
                self._release_tts_client(tts)
            except Exception:
                pass
            self._forget_tts_client(tts)
            self._tts_audio_queue = None

    async def _send_output_audio_done(self, response_id: str, item_id: str) -> None:
        await self._send(
            {
                "type": "response.output_audio.done",
                "event_id": self._event_id(),
                "response_id": response_id,
                "item_id": item_id,
                "output_index": 0,
                "content_index": 0,
            }
        )

    async def _synthesize_audio_response(self, response_id: str, item_id: str, text: str):
        audio_queue: queue.Queue[Any] = queue.Queue()

        tts = None
        audio_done_sent = False
        audio_chunk_count = 0
        output_audio_bytes_total = 0
        started_at = time.monotonic()
        previous_active_response_id = self._active_response_id
        previous_active_output_item_id = self._active_output_item_id
        self._active_response_id = response_id
        self._active_output_item_id = item_id
        self._audio_response_active = True
        try:
            self._tts_audio_queue = audio_queue
            tts_overrides = self._tts_client_overrides()
            tts = self._get_tts_client(tts_overrides)
            if not tts.is_running():
                tts.start()
            self._start_tts_recording(response_id, tts)
            tts_text = strip_markdown_for_tts(text)
            if tts_text:
                tts.synthesize(
                    [
                        self._tts_input_message(tts_text)
                    ]
                )
            tts.synthesize([EOS])

            idle_started_at: float | None = None
            while self._audio_response_active and not self._response_cancelled:
                try:
                    queue_message = audio_queue.get(timeout=0.05)
                except queue.Empty:
                    has_pending = False
                    for queue_name in ("text_queue", "sentence_queue"):
                        pending_queue = getattr(tts, queue_name, None)
                        has_pending = has_pending or bool(pending_queue is not None and not pending_queue.empty())
                    if has_pending:
                        idle_started_at = None
                    else:
                        idle_started_at = idle_started_at or time.monotonic()
                        if time.monotonic() - idle_started_at > 1.0:
                            break
                    await asyncio.sleep(0)
                    continue
                message, received_at = self._unwrap_tts_queue_message(queue_message)
                idle_started_at = None
                if message == EOS:
                    break
                audio_bytes, tts_format = self._extract_tts_audio_bytes(message, tts)
                if audio_bytes:
                    client_format = self._client_output_audio_format()
                    output_audio = self._convert_audio_or_original(
                        audio_bytes,
                        tts_format,
                        client_format,
                        "realtime tts output",
                        stream_converter=self._tts_stream_converter,
                    )
                    for output_chunk in self._iter_output_audio_chunks(output_audio, client_format):
                        if self._closed or not self._audio_response_active:
                            break
                        audio_chunk_count += 1
                        output_audio_bytes_total += len(output_chunk)
                        await self._send(
                            {
                                "type": "response.output_audio.delta",
                                "event_id": self._event_id(),
                                "response_id": response_id,
                                "item_id": item_id,
                                "output_index": 0,
                                "content_index": 0,
                                "delta": base64.b64encode(output_chunk).decode("utf-8"),
                            }
                        )
                        await self._throttle_output_audio(output_chunk, client_format)
            await self._send(
                {
                    "type": "response.output_audio.done",
                    "event_id": self._event_id(),
                    "response_id": response_id,
                    "item_id": item_id,
                    "output_index": 0,
                    "content_index": 0,
                }
            )
            audio_done_sent = True
        except Exception as exc:
            logger.info(
                "GptRealtimeApp TTS failed: %s response_id=%s chunks=%s output_bytes=%s elapsed_sec=%.3f %s",
                exc,
                response_id,
                audio_chunk_count,
                output_audio_bytes_total,
                time.monotonic() - started_at,
                self._ws_state_label(),
                exc_info=True,
            )
        finally:
            if not audio_done_sent:
                if not self._closed and self.client_ws.application_state == WebSocketState.CONNECTED:
                    await self._send(
                        {
                            "type": "response.output_audio.done",
                            "event_id": self._event_id(),
                            "response_id": response_id,
                            "item_id": item_id,
                            "output_index": 0,
                            "content_index": 0,
                        }
                    )
            self._audio_response_active = False
            self._tts_stream_converter.reset()
            if tts is not None:
                try:
                    tts.stop()
                    self._release_tts_client(tts)
                except Exception:
                    pass
                self._forget_tts_client(tts)
            if self._active_response_id == response_id:
                self._active_response_id = previous_active_response_id
                self._active_output_item_id = previous_active_output_item_id
            self._tts_audio_queue = None

    def _commit_audio_to_asr(self):
        if not self.input_audio_buffer:
            logger.info("Realtime ASR commit skipped: empty input_audio_buffer")
            return
        self._ensure_asr_client()
        client_format = self._client_input_audio_format()
        asr_format = self._asr_audio_format(self.asr)
        input_audio = bytes(self.input_audio_buffer)
        asr_audio = self._convert_audio_or_original(input_audio, client_format, asr_format, "realtime asr input")
        self._record_user_input_audio(input_audio, client_format)
        self.asr.recognize_stream(asr_audio)
        self.input_audio_buffer.clear()
        self.asr.commit_audio(force=True)

    def _stream_audio_to_asr(self, audio: bytes):
        if not audio:
            return
        self._ensure_asr_client()
        client_format = self._client_input_audio_format()
        asr_format = self._asr_audio_format(self.asr)
        asr_audio = self._convert_audio_or_original(
            audio,
            client_format,
            asr_format,
            "realtime asr stream",
            stream_converter=self._asr_stream_converter,
        )
        self._record_asr_stream_audio(audio, asr_audio, client_format, asr_format)
        self.asr.recognize_stream(asr_audio)

    def _force_commit_asr_stream(self):
        if self.asr is not None and self.asr.is_running():
            self.asr.commit_audio(force=True)

    def _append_asr_silence_padding(self, duration_ms: int) -> None:
        if self.asr is None or not self.asr.is_running():
            return
        asr_format = self._asr_audio_format(self.asr)
        silence = self._build_silence_audio(duration_ms, asr_format)
        if not silence:
            return
        self.asr.recognize_stream(silence)

    def _schedule_asr_idle_commit(self) -> None:
        loop = self._event_loop
        if loop is None or loop.is_closed():
            try:
                loop = asyncio.get_running_loop()
                self._event_loop = loop
            except RuntimeError:
                return
        self._last_audio_append_at = time.monotonic()
        self._asr_idle_commit_token += 1
        token = self._asr_idle_commit_token
        if self._asr_idle_commit_task is not None and not self._asr_idle_commit_task.done():
            self._asr_idle_commit_task.cancel()
        self._asr_idle_commit_task = loop.create_task(self._commit_asr_after_input_idle(token))

    def _cancel_asr_idle_commit(self) -> None:
        self._asr_idle_commit_token += 1
        if self._asr_idle_commit_task is not None and not self._asr_idle_commit_task.done():
            self._asr_idle_commit_task.cancel()
        self._asr_idle_commit_task = None

    async def _commit_asr_after_input_idle(self, token: int) -> None:
        delay = max(0.1, self._server_vad_silence_duration_ms / 1000)
        try:
            await asyncio.sleep(delay)
        except asyncio.CancelledError:
            return
        if token != self._asr_idle_commit_token or self._closed:
            return
        idle_ms = (time.monotonic() - self._last_audio_append_at) * 1000
        if idle_ms + 1 < self._server_vad_silence_duration_ms:
            return
        if self._asr_turn_chunks <= 0:
            return
        silence_ms = max(self._server_vad_silence_duration_ms + 100, 300)
        await asyncio.to_thread(self._append_asr_silence_padding, silence_ms)
        fallback_delay = max(0.2, self._server_vad_silence_duration_ms / 1000)
        try:
            await asyncio.sleep(fallback_delay)
        except asyncio.CancelledError:
            return
        if token != self._asr_idle_commit_token or self._closed:
            return
        if self._asr_turn_chunks <= 0:
            return
        await asyncio.to_thread(self._force_commit_asr_stream)

    def _record_asr_stream_audio(
        self,
        client_audio: bytes,
        asr_audio: bytes,
        client_format: AudioFormat,
        asr_format: AudioFormat,
    ) -> None:
        if self._asr_turn_started_at is None:
            self._asr_turn_started_at = time.monotonic()
        self._asr_turn_chunks += 1
        self._asr_turn_client_audio_ms += self._audio_duration_ms(len(client_audio), client_format)
        self._asr_turn_service_audio_ms += self._audio_duration_ms(len(asr_audio), asr_format)
        self._record_user_input_audio(client_audio, client_format)

    def _record_user_input_audio(self, audio: bytes, audio_format: AudioFormat) -> None:
        if not audio or not self._tts_recording_enabled():
            return
        recording = self._user_audio_recording
        if recording is None:
            try:
                recording = create_user_audio_recording(
                    user_id=self.user_id,
                    session_id=self.session,
                    turn_id=f"turn_{self._current_turn_id + 1}",
                    metadata={
                        "agent": self.agent_name,
                        "clientFormat": audio_format.label(),
                    },
                )
            except Exception as exc:
                logger.warning("Failed to start user audio recording: %s", exc)
                return
            if recording is None:
                logger.warning("User audio recording directory is unavailable")
                return
            self._user_audio_recording = recording
            logger.info("User audio recording started: input=%s timeline=%s", recording.input_path, recording.timeline_path)
        try:
            recording.write_input(audio, audio_format)
        except Exception as exc:
            logger.warning("Failed to record user input audio: %s", exc)

    def _finish_user_audio_recording(self, reason: str) -> None:
        recording = self._user_audio_recording
        if recording is None:
            return
        self._user_audio_recording = None
        try:
            summary = recording.close(reason)
            input_stage = (summary.get("stages") or {}).get("input")
            if isinstance(input_stage, dict) and self._current_turn_id > 0:
                input_key = ("asr_turn", str(self._current_turn_id))
                self._user_input_times_by_key[input_key] = {
                    "startedAt": input_stage.get("audioStartedAt"),
                    "completedAt": input_stage.get("audioEndedAt"),
                    "audioMs": input_stage.get("audioMs"),
                    "audioChunks": input_stage.get("chunks"),
                }
            logger.info(
                "User audio recording saved: reason=%s input=%s timeline=%s stages=%s",
                reason,
                summary.get("input"),
                summary.get("timeline"),
                summary.get("stages"),
            )
        except Exception as exc:
            logger.warning("Failed to finish user audio recording: %s", exc)

    def _reset_asr_turn_audio_stats(self) -> None:
        self._finish_user_audio_recording("completed")
        self._asr_turn_chunks = 0
        self._asr_turn_client_audio_ms = 0.0
        self._asr_turn_service_audio_ms = 0.0
        self._asr_turn_started_at = None
        self._asr_stream_converter.reset()

    @staticmethod
    def _audio_duration_ms(byte_count: int, audio_format: AudioFormat) -> float:
        bytes_per_sample = 1 if audio_format.kind in {"pcmu", "pcma"} else audio_format.sample_width
        bytes_per_second = audio_format.sample_rate * audio_format.channels * bytes_per_sample
        if bytes_per_second <= 0:
            return 0.0
        return byte_count / bytes_per_second * 1000

    @staticmethod
    def _build_silence_audio(duration_ms: int, audio_format: AudioFormat) -> bytes:
        sample_rate = max(1, audio_format.sample_rate)
        channels = max(1, audio_format.channels)
        bytes_per_sample = 1 if audio_format.kind in {"pcmu", "pcma"} else max(1, audio_format.sample_width)
        frame_count = max(1, int(sample_rate * max(1, duration_ms) / 1000))
        byte_count = frame_count * channels * bytes_per_sample
        if audio_format.kind == "pcmu":
            return b"\xff" * byte_count
        if audio_format.kind == "pcma":
            return b"\xd5" * byte_count
        return b"\x00" * byte_count

    async def _ensure_asr_client_for_session_update(self) -> None:
        asr_config = g_config.get("asr") if isinstance(g_config.get("asr"), dict) else {}
        timeout = max(1.0, float(asr_config.get("connect_timeout") or 5) + 0.5)
        started_at = time.monotonic()
        try:
            await asyncio.wait_for(asyncio.to_thread(self._ensure_asr_client), timeout=timeout)
        except TimeoutError:
            logger.warning(
                "Realtime ASR session prewarm timed out after %.2fs; sending client session.updated and leaving ASR to continue connecting in background",
                time.monotonic() - started_at,
            )
        except Exception as exc:
            logger.warning(
                "Realtime ASR session prewarm failed; sending client session.updated so websocket handshake can continue: %s",
                exc,
                exc_info=True,
            )

    def _ensure_asr_client(self):
        overrides = self._asr_config_overrides()
        if self.asr is None:
            self.asr = self._get_asr_client(overrides)
        self._apply_asr_turn_detection_settings()
        if not self.asr.is_running():
            self.asr.start()

    def _asr_config_overrides(self) -> dict[str, Any]:
        return {
            "language": ASR_AUTO_LANGUAGE,
            "enable_server_vad": self._server_vad_enabled,
            "vad_threshold": self._server_vad_threshold,
            "vad_silence_ms": self._server_vad_silence_duration_ms,
            "vad_prefix_padding_ms": self._server_vad_prefix_padding_ms,
        }

    def _apply_asr_turn_detection_settings(self):
        if self.asr is None:
            return
        self.asr.enable_server_vad = self._server_vad_enabled
        self.asr.vad_threshold = self._server_vad_threshold
        self.asr.vad_silence_ms = self._server_vad_silence_duration_ms
        self.asr.vad_prefix_padding_ms = self._server_vad_prefix_padding_ms
        config = getattr(self.asr, "config", None)
        if isinstance(config, dict):
            config.update(self._asr_config_overrides())

    def _next_turn_id(self) -> int:
        with self._turn_lock:
            self._current_turn_id += 1
            return self._current_turn_id

    def _is_current_turn(self, turn_id: int) -> bool:
        return turn_id == self._current_turn_id

    @staticmethod
    def _normalize_interrupt_text(text: str | None) -> str:
        return BaseApp._normalize_interrupt_text(text)

    @classmethod
    def _has_complete_interrupt_intent(cls, text: str, normalized_text: str | None = None) -> bool:
        return BaseApp._has_complete_interrupt_intent(text, normalized_text)

    @classmethod
    def should_interrupt(cls, message) -> bool:
        return BaseApp.should_interrupt(message)

    def _is_duplicate_asr_final(self, text: str) -> bool:
        normalized_text = self._normalize_interrupt_text(text)
        if not normalized_text:
            return True
        now = time.monotonic()
        if (
            normalized_text == self._last_accepted_asr_text
            and now - self._last_accepted_asr_time <= ASR_FINAL_DEDUP_WINDOW_SECONDS
        ):
            return True
        self._last_accepted_asr_text = normalized_text
        self._last_accepted_asr_time = now
        return False

    def _has_active_response(self) -> bool:
        return (
            self._response_worker_busy
            or self._audio_response_active
            or self._tts_queue_size() not in {"0", "none", "unknown"}
            or not self.response_queue.empty()
            or not self._response_request_queue.empty()
        )

    def _interrupt_active_response(self, reason: str, text: str = "") -> None:
        response_queue_size_before = self._safe_queue_size(self.response_queue)
        request_queue_size_before = self._safe_queue_size(self._response_request_queue)
        tts_queue_size_before = self._tts_queue_size()
        active_tts_client_id_before = self._active_tts_client_id
        if (
            self._response_cancelled
            and not self._audio_response_active
            and self.response_queue.empty()
            and self._response_request_queue.empty()
        ):
            logger.info(
                "Realtime active response interrupt skipped because response is already idle/cancelled: reason=%s text_preview=%s active_response_id=%s active_item_id=%s worker_busy=%s tts_client_id=%s %s",
                reason,
                self._preview_for_log(text, limit=160),
                self._active_response_id,
                self._active_output_item_id,
                self._response_worker_busy,
                active_tts_client_id_before,
                self._ws_state_label(),
            )
            return
        logger.info(
            "Realtime active response interrupt requested: reason=%s text_preview=%s active_response_id=%s active_item_id=%s worker_busy=%s audio_response_active=%s response_queue_size=%s request_queue_size=%s tts_queue_size=%s tts_client_id=%s %s",
            reason,
            self._preview_for_log(text, limit=160),
            self._active_response_id,
            self._active_output_item_id,
            self._response_worker_busy,
            self._audio_response_active,
            response_queue_size_before,
            request_queue_size_before,
            tts_queue_size_before,
            active_tts_client_id_before,
            self._ws_state_label(),
        )
        self._response_cancelled = True
        self._response_interrupted = True
        self._audio_response_active = False
        self._clear_queue(self.response_queue)
        self._clear_queue(self._response_request_queue)
        if self._tts_audio_queue is not None:
            self._clear_queue(self._tts_audio_queue)
        self._active_tts_client_id = None
        logger.info(
            "Realtime active response interrupt applied: reason=%s active_response_id=%s active_item_id=%s response_queue_size_before=%s response_queue_size_after=%s request_queue_size_before=%s request_queue_size_after=%s tts_queue_size_before=%s tts_queue_size_after=%s old_tts_client_id=%s new_tts_client_id=%s response_cancelled=%s response_interrupted=%s audio_response_active=%s %s",
            reason,
            self._active_response_id,
            self._active_output_item_id,
            response_queue_size_before,
            self._safe_queue_size(self.response_queue),
            request_queue_size_before,
            self._safe_queue_size(self._response_request_queue),
            tts_queue_size_before,
            self._tts_queue_size(),
            active_tts_client_id_before,
            self._active_tts_client_id,
            self._response_cancelled,
            self._response_interrupted,
            self._audio_response_active,
            self._ws_state_label(),
        )

    def on_asr_message(self, message):
        text = str(getattr(message, "text", "") or "")
        result_type = getattr(message, "result_type", None)
        if result_type == "partial" and text:
            return
        if result_type == "final" and getattr(message, "text", None):
            interrupt_intent = self.should_interrupt(message)
            active_before = self._has_active_response()
            logger.info(
                "Realtime ASR final received: text_len=%s text_preview=%s interrupt_intent=%s active_response=%s server_vad_interrupt_response=%s audio_response_active=%s response_queue_size=%s request_queue_size=%s tts_queue_size=%s current_turn_id=%s %s",
                len(text),
                self._preview_for_log(text, limit=240),
                interrupt_intent,
                active_before,
                self._server_vad_interrupt_response,
                self._audio_response_active,
                self._safe_queue_size(self.response_queue),
                self._safe_queue_size(self._response_request_queue),
                self._tts_queue_size(),
                self._current_turn_id,
                self._ws_state_label(),
            )
            if not interrupt_intent:
                logger.info(
                    "Realtime ASR final ignored for interrupt intent: text_len=%s text_preview=%s",
                    len(text),
                    self._preview_for_log(text, limit=240),
                )
                self._cancel_asr_idle_commit()
                self._reset_asr_turn_audio_stats()
                return
            if self._is_duplicate_asr_final(text):
                logger.info(
                    "Realtime ASR final ignored as duplicate: text_len=%s text_preview=%s current_turn_id=%s",
                    len(text),
                    self._preview_for_log(text, limit=240),
                    self._current_turn_id,
                )
                self._cancel_asr_idle_commit()
                self._reset_asr_turn_audio_stats()
                return
            turn_id = self._next_turn_id()
            will_interrupt_active_response = self._server_vad_interrupt_response and active_before
            logger.info(
                "Realtime ASR final accepted: turn_id=%s previous_turn_id=%s will_interrupt_active_response=%s text_len=%s text_preview=%s",
                turn_id,
                turn_id - 1,
                will_interrupt_active_response,
                len(text),
                self._preview_for_log(text, limit=240),
            )
            if will_interrupt_active_response:
                self._interrupt_active_response("asr_final", text)
                asr_queue_size_before_clear = self._safe_queue_size(self._asr_text_queue)
                self._clear_queue(self._asr_text_queue)
                logger.info(
                    "Realtime ASR pending queue cleared after interrupt: turn_id=%s asr_queue_size_before=%s asr_queue_size_after=%s",
                    turn_id,
                    asr_queue_size_before_clear,
                    self._safe_queue_size(self._asr_text_queue),
                )
            self._asr_text_queue.put((turn_id, text))
            logger.info(
                "Realtime ASR final queued for response: turn_id=%s asr_queue_size=%s auto_response=%s server_vad_enabled=%s",
                turn_id,
                self._safe_queue_size(self._asr_text_queue),
                self._server_vad_auto_response,
                self._server_vad_enabled,
            )
            self._cancel_asr_idle_commit()
            self._reset_asr_turn_audio_stats()
            if self._server_vad_enabled:
                logger.info(
                    "Realtime ASR final scheduling server VAD response: turn_id=%s auto_response=%s text_preview=%s",
                    turn_id,
                    self._server_vad_auto_response,
                    self._preview_for_log(text, limit=160),
                )
                self._schedule_server_vad_final_response(text)

    def _get_tts_client(self, tts_config_overrides=None):
        with self._turn_lock:
            self._tts_client_id_counter += 1
            client_id = self._tts_client_id_counter
            self._active_tts_client_id = client_id
        tts = AudioClientFactory.load_tts_client(
            tts_callback=lambda message, callback_client_id=client_id: self.on_tts_message(
                message,
                client_id=callback_client_id,
            ),
            tts_config_overrides=tts_config_overrides,
        )
        try:
            setattr(tts, "_gpt_realtime_client_id", client_id)
        except Exception:
            pass
        self._tts_clients_by_id[client_id] = tts
        return tts

    def _forget_tts_client(self, tts: Any) -> None:
        client_id = getattr(tts, "_gpt_realtime_client_id", None)
        if isinstance(client_id, int):
            self._tts_clients_by_id.pop(client_id, None)
            if self._active_tts_client_id == client_id:
                self._active_tts_client_id = None

    def on_tts_message(self, message, client_id: int | None = None):
        if client_id is not None and client_id != self._active_tts_client_id:
            logger.info(
                "Ignoring stale realtime TTS callback: callback_client_id=%s active_client_id=%s message_type=%s",
                client_id,
                self._active_tts_client_id,
                type(message).__name__,
            )
            return
        received_at = time.monotonic()
        tts = self._tts_clients_by_id.get(client_id) if client_id is not None else None
        response_id = self._active_response_id
        if response_id and message != EOS:
            try:
                audio_bytes, tts_format = self._extract_tts_audio_bytes(message, tts)
            except Exception as exc:
                logger.warning(
                    "Failed to inspect realtime TTS callback for source recording: response_id=%s client_id=%s message_type=%s error=%s",
                    response_id,
                    client_id,
                    type(message).__name__,
                    exc,
                )
            else:
                if audio_bytes:
                    self._record_tts_source_audio(
                        response_id,
                        audio_bytes,
                        tts_format,
                        observed_at=received_at,
                    )
                    logger.info(
                        "GptRealtimeApp source TTS audio recorded from callback: response_id=%s client_id=%s bytes=%s format=%s tts_queue_size=%s audio_response_active=%s",
                        response_id,
                        client_id,
                        len(audio_bytes),
                        tts_format.label(),
                        self._tts_queue_size(),
                        self._audio_response_active,
                    )
        if self._tts_audio_queue is not None:
            self._tts_audio_queue.put(
                _TimedTtsMessage(payload=message, received_at=received_at)
            )

    @staticmethod
    def _unwrap_tts_queue_message(message: Any) -> tuple[Any, float | None]:
        if isinstance(message, _TimedTtsMessage):
            return message.payload, message.received_at
        return message, None

    def _extract_tts_audio_bytes(self, message: Any, tts: Any):
        if isinstance(message, bytes):
            return message, self._tts_audio_format(tts)
        audio_data = getattr(message, "audio_data", None)
        if isinstance(audio_data, bytes):
            tts_format = normalize_service_audio_format(
                {
                    "format": getattr(message, "format", None),
                    "sample_rate": getattr(message, "sample_rate", None),
                },
                default_rate=self._tts_audio_format(tts).sample_rate,
            )
            return audio_data, tts_format
        return b"", self._tts_audio_format(tts)

    def _persist_user_message_once(self, query: str) -> None:
        text = str(query or "")
        if not text.strip():
            return
        input_key = self._last_resolved_user_input_key
        if input_key is None:
            fallback_key = self.pending_user_item_id or self.pending_transcription_item_id or str(time.monotonic_ns())
            input_key = ("fallback", str(fallback_key))
        if input_key in self._persisted_user_input_keys:
            logger.info(
                "Realtime user session message skipped as duplicate: input_key=%s text_len=%s text_preview=%s",
                ":".join(input_key),
                len(text),
                self._preview_for_log(text, limit=160),
            )
            return
        self._persisted_user_input_keys.add(input_key)
        record_activity(self.user_id, agent=self.agent_name, user_turns=1)
        input_times = self._user_input_times_by_key.get(input_key, {})
        extra: dict[str, Any] = {"inputKey": ":".join(input_key)}
        if input_times:
            extra.update(
                {
                    "audioStartedAt": input_times.get("startedAt"),
                    "audioEndedAt": input_times.get("completedAt"),
                    "audioMs": input_times.get("audioMs"),
                    "audioChunks": input_times.get("audioChunks"),
                }
            )
        append_session_message(
            user_id=self.user_id,
            session_id=self.session,
            role="user",
            content=text,
            agent_name=self.agent_name,
            source="gpt_realtime_app",
            record_type="user_text",
            extra=extra,
            started_at=input_times.get("startedAt"),
            completed_at=input_times.get("completedAt"),
        )

    async def _resolve_pending_text(self) -> str:
        self._last_resolved_user_input_key = None
        if self.pending_user_text:
            text = self.pending_user_text
            self.pending_user_text = ""
            self._last_resolved_user_input_key = self._pending_user_text_key or (
                "text",
                str(self.pending_user_item_id or time.monotonic_ns()),
            )
            self._pending_user_text_key = None
            return text
        start = time.monotonic()
        while time.monotonic() - start < 10.0:
            latest_text = ""
            latest_key: tuple[str, str] | None = None
            while True:
                try:
                    queue_item = self._asr_text_queue.get_nowait()
                except queue.Empty:
                    break
                if isinstance(queue_item, tuple) and len(queue_item) == 2:
                    turn_id, text = queue_item
                else:
                    turn_id = self._current_turn_id
                    text = str(queue_item)
                if not self._is_current_turn(int(turn_id)):
                    continue
                latest_text = str(text)
                latest_key = ("asr_turn", str(turn_id))
            if latest_text:
                self._last_resolved_user_input_key = latest_key or ("asr_turn", str(self._current_turn_id))
                await self._send_input_audio_transcription_completed(latest_text)
                return latest_text
            await asyncio.sleep(0.05)
        return ""

    async def _send_input_audio_transcription_completed(self, transcript: str) -> None:
        item_id = self.pending_transcription_item_id or self.pending_user_item_id
        if not item_id or not transcript:
            return
        self.pending_transcription_item_id = None
        await self._send(
            {
                "type": "conversation.item.input_audio_transcription.completed",
                "event_id": self._event_id(),
                "item_id": item_id,
                "content_index": 0,
                "transcript": transcript,
            }
        )

    async def _send_input_audio_committed(self, item_id: str) -> None:
        await self._send(
            {
                "type": "input_audio_buffer.committed",
                "event_id": self._event_id(),
                "item_id": item_id,
                "previous_item_id": None,
            }
        )

    def _schedule_server_vad_final_response(self, transcript: str) -> None:
        loop = self._event_loop
        if loop is None or loop.is_closed():
            return
        try:
            asyncio.run_coroutine_threadsafe(self._handle_server_vad_final_transcript(transcript), loop)
        except RuntimeError as exc:
            logger.warning("Failed to schedule server VAD final transcript handling: %s", exc)

    async def _handle_server_vad_final_transcript(self, transcript: str) -> None:
        if not transcript or self._auto_response_running:
            logger.info(
                "Realtime server VAD final response skipped: transcript_len=%s auto_response_running=%s text_preview=%s",
                len(transcript or ""),
                self._auto_response_running,
                self._preview_for_log(transcript, limit=160),
            )
            return
        item_id = self.pending_user_item_id or f"item_{random_uuid()}"
        self.pending_user_item_id = item_id
        self.pending_transcription_item_id = self.pending_transcription_item_id or item_id
        logger.info(
            "Realtime server VAD final response handling: item_id=%s auto_response=%s text_len=%s text_preview=%s audio_response_active=%s request_queue_size=%s %s",
            item_id,
            self._server_vad_auto_response,
            len(transcript),
            self._preview_for_log(transcript, limit=160),
            self._audio_response_active,
            self._safe_queue_size(self._response_request_queue),
            self._ws_state_label(),
        )
        await self._send_input_audio_committed(item_id)
        if not self._server_vad_auto_response:
            logger.info(
                "Realtime server VAD final response committed without auto response: item_id=%s text_len=%s",
                item_id,
                len(transcript),
            )
            return
        self._auto_response_running = True
        try:
            logger.info(
                "Realtime server VAD final response creating response: item_id=%s modalities=%s request_queue_size=%s",
                item_id,
                self.output_modalities,
                self._safe_queue_size(self._response_request_queue),
            )
            await self._handle_response_create(
                {"type": "response.create", "response": {"output_modalities": self.output_modalities}}
            )
        finally:
            self._auto_response_running = False

    async def _finish_empty_response(self, response_id: str, status: str = "completed"):
        await self._send({"type": "response.done", "event_id": self._event_id(), "response": self._response_payload(response_id, status=status, output=[])})

    async def _send_session_created(self):
        await self._send({"type": "session.created", "event_id": self._event_id(), "session": self._session_payload()})

    async def _send_rate_limits(self):
        await self._send({"type": "rate_limits.updated", "event_id": self._event_id(), "rate_limits": []})

    async def _send_error(self, message: str, event: dict[str, Any] | None = None, code: str = "invalid_realtime_event"):
        await self._send(
            {
                "type": "error",
                "event_id": self._event_id(),
                "error": {
                    "type": "invalid_request_error",
                    "code": code,
                    "message": message,
                    "event_id": event.get("event_id") if isinstance(event, dict) else None,
                },
            }
        )

    async def _send(self, payload: dict[str, Any]):
        if self._use_response_queue:
            if self._closed:
                logger.info(
                    "Realtime websocket queue send skipped because app is closed: %s %s",
                    self._payload_summary(payload),
                    self._ws_state_label(),
                )
                return
            await self._put_response_payload(payload)
            return
        await self._send_now(payload)

    async def _put_response_payload(self, payload: dict[str, Any]):
        wait_logged = False
        while not self._closed:
            try:
                self.response_queue.put_nowait(payload)
                return
            except queue.Full:
                if not wait_logged:
                    logger.info(
                        "Realtime websocket response queue full, applying backpressure: maxsize=%s %s %s",
                        self.response_queue.maxsize,
                        self._payload_summary(payload),
                        self._ws_state_label(),
                    )
                    wait_logged = True
                await asyncio.sleep(0.01)
        logger.info(
            "Realtime websocket queue send skipped after close while waiting for backpressure: %s %s",
            self._payload_summary(payload),
            self._ws_state_label(),
        )

    async def _send_now(self, payload: dict[str, Any]):
        if self._closed or self.client_ws.application_state != WebSocketState.CONNECTED:
            logger.info(
                "Realtime websocket send skipped: %s %s",
                self._payload_summary(payload),
                self._ws_state_label(),
            )
            self._closed = True
            return
        self._send_counter += 1
        send_index = self._send_counter
        should_log_success = self._should_log_send(payload)
        if should_log_success:
            logger.info(
                "Realtime websocket send starting: index=%s %s %s",
                send_index,
                self._payload_summary(payload),
                self._ws_state_label(),
            )
        try:
            await self.client_ws.send_text(json.dumps(payload, ensure_ascii=False))
        except Exception as exc:
            self._closed = True
            self._audio_response_active = False
            self._finish_tts_recording(str(payload.get("response_id") or ""), "send_failed")
            logger.info(
                "Realtime websocket send failed: index=%s exc_type=%s error=%s %s %s",
                send_index,
                type(exc).__name__,
                exc,
                self._payload_summary(payload),
                self._ws_state_label(),
                exc_info=True,
            )
            raise
        self._record_sent_tts_payload(payload)
        if should_log_success:
            logger.info(
                "Realtime websocket send completed: index=%s %s %s",
                send_index,
                self._payload_summary(payload),
                self._ws_state_label(),
            )

    def close(self):
        if getattr(self, "_close_started", False):
            return
        self._close_started = True
        logger.info("GptRealtimeApp start close")
        self._closed = True
        self._response_cancelled = True
        self._audio_response_active = False
        self._cancel_asr_idle_commit()
        self._flush_realtime_audio_append_events(reason="close")

        for target_queue in (
            getattr(self, "_asr_text_queue", None),
            getattr(self, "response_queue", None),
            getattr(self, "_response_request_queue", None),
            getattr(self, "_tts_audio_queue", None),
        ):
            if target_queue is not None:
                self._clear_queue(target_queue)

        active_future = getattr(self, "_active_response_future", None)
        if active_future is not None and not active_future.done():
            active_future.cancel()

        for task in list(getattr(self, "_background_tasks", set())):
            task.cancel()
        self._background_tasks.clear()
        self._finish_all_tts_recordings("connection_closed")
        self._finish_user_audio_recording("connection_closed")
        try:
            super().close()
        finally:
            response_worker_thread = getattr(self, "_response_worker_thread", None)
            if (
                response_worker_thread
                and response_worker_thread is not threading.current_thread()
                and response_worker_thread.is_alive()
            ):
                response_worker_thread.join(timeout=2.0)
                if response_worker_thread.is_alive():
                    logger.warning("GptRealtimeApp response worker did not exit within 2 seconds")
            self._use_response_queue = False
        logger.info("GptRealtimeApp closed")

    def _ws_state_label(self) -> str:
        return (
            f"client_state={getattr(self.client_ws, 'client_state', None)} "
            f"application_state={getattr(self.client_ws, 'application_state', None)} "
            f"closed={self._closed}"
        )

    def _tts_queue_size(self) -> str:
        if self._tts_audio_queue is None:
            return "none"
        return self._safe_queue_size(self._tts_audio_queue)

    @staticmethod
    def _tts_recording_enabled() -> bool:
        value = (g_config.get("tts") or {}).get("record_audio", False)
        if isinstance(value, str):
            return value.strip().lower() not in {"0", "false", "no", "off", "disabled"}
        return bool(value)

    def _start_tts_recording(self, response_id: str, tts: Any) -> TtsAudioRecording | None:
        if not response_id or not self._tts_recording_enabled():
            return None
        existing = self._tts_recordings.get(response_id)
        if existing is not None:
            return existing
        try:
            recording = create_tts_audio_recording(
                user_id=self.user_id,
                session_id=self.session,
                response_id=response_id,
                metadata={
                    "agent": self.agent_name,
                    "voice": getattr(tts, "voice", None),
                    "sourceFormat": self._tts_audio_format(tts).label(),
                    "clientFormat": self._client_output_audio_format().label(),
                },
            )
        except Exception as exc:
            logger.warning("Failed to start TTS audio recording for response_id=%s: %s", response_id, exc)
            return None
        if recording is None:
            logger.warning("TTS audio recording directory is unavailable for response_id=%s", response_id)
            return None
        self._tts_recordings[response_id] = recording
        logger.info(
            "TTS audio recording started: response_id=%s timeline=%s",
            response_id,
            recording.timeline_path,
        )
        return recording

    def _record_tts_source_audio(
        self,
        response_id: str,
        audio: bytes,
        audio_format: AudioFormat,
        *,
        observed_at: float | None = None,
    ) -> None:
        recording = self._tts_recordings.get(response_id)
        if recording is None:
            return
        try:
            recording.write_source(audio, audio_format, observed_at=observed_at)
        except Exception as exc:
            logger.warning("Failed to record source TTS audio for response_id=%s: %s", response_id, exc)

    def _record_sent_tts_payload(self, payload: dict[str, Any]) -> None:
        event_type = str(payload.get("type") or "")
        response_id = str(payload.get("response_id") or "")
        if not response_id:
            return
        if event_type == "response.output_audio.delta":
            recording = self._tts_recordings.get(response_id)
            if recording is None:
                return
            try:
                audio = base64.b64decode(str(payload.get("delta") or ""), validate=True)
                recording.write_client(audio, self._client_output_audio_format())
            except Exception as exc:
                logger.warning("Failed to record sent TTS audio for response_id=%s: %s", response_id, exc)
        elif event_type == "response.output_audio.done":
            self._finish_tts_recording(response_id, "completed")

    def _finish_tts_recording(self, response_id: str, reason: str) -> None:
        if not response_id:
            return
        recording = self._tts_recordings.pop(response_id, None)
        if recording is None:
            return
        try:
            summary = recording.close(reason)
            logger.info(
                "TTS audio recording saved: response_id=%s reason=%s source=%s client=%s timeline=%s stages=%s",
                response_id,
                reason,
                summary.get("source"),
                summary.get("client"),
                summary.get("timeline"),
                summary.get("stages"),
            )
        except Exception as exc:
            logger.warning("Failed to finish TTS audio recording for response_id=%s: %s", response_id, exc)

    def _finish_all_tts_recordings(self, reason: str) -> None:
        for response_id in list(getattr(self, "_tts_recordings", {})):
            self._finish_tts_recording(response_id, reason)

    def _iter_output_audio_chunks(self, audio: bytes, audio_format: AudioFormat):
        bytes_per_second = self._audio_bytes_per_second(audio_format)
        target_bytes = max(1, int(bytes_per_second * OUTPUT_AUDIO_DELTA_TARGET_MS / 1000))
        offset = 0
        while offset < len(audio):
            chunk = audio[offset : offset + target_bytes]
            if chunk:
                yield chunk
            offset += len(chunk)

    async def _throttle_output_audio(self, audio: bytes, audio_format: AudioFormat):
        duration_seconds = self._audio_duration_seconds(audio, audio_format)
        if duration_seconds <= 0:
            return
        await asyncio.sleep(duration_seconds)

    def _audio_duration_seconds(self, audio: bytes, audio_format: AudioFormat) -> float:
        bytes_per_second = self._audio_bytes_per_second(audio_format)
        if bytes_per_second <= 0:
            return 0.0
        return len(audio) / bytes_per_second

    @staticmethod
    def _audio_bytes_per_second(audio_format: AudioFormat) -> int:
        sample_width = 1 if audio_format.kind in {"pcmu", "pcma"} else audio_format.sample_width
        return audio_format.sample_rate * audio_format.channels * sample_width

    @staticmethod
    def _safe_queue_size(target_queue: queue.Queue[Any] | None) -> str:
        if target_queue is None:
            return "none"
        try:
            return str(target_queue.qsize())
        except NotImplementedError:
            return "unknown"

    @staticmethod
    def _preview_for_log(value: Any, *, limit: int = 240) -> str:
        text = str(value or "").replace("\r", "\\r").replace("\n", "\\n")
        if len(text) <= limit:
            return text
        return f"{text[:limit]}...(truncated, total_len={len(text)})"

    @staticmethod
    def _clear_queue(target_queue: queue.Queue[Any]) -> None:
        with target_queue.mutex:
            target_queue.queue.clear()

    @staticmethod
    def _payload_summary(payload: dict[str, Any]) -> str:
        event_type = str(payload.get("type") or "")
        parts = [f"type={event_type}"]
        for key in ("event_id", "response_id", "item_id", "call_id"):
            if payload.get(key) is not None:
                parts.append(f"{key}={payload.get(key)}")
        if event_type == "response.output_audio.delta":
            parts.append(f"delta_b64_len={len(str(payload.get('delta') or ''))}")
        if event_type == "response.output_text.delta":
            parts.append(f"delta_chars={len(str(payload.get('delta') or ''))}")
        return " ".join(parts)

    @staticmethod
    def _client_event_summary(event: dict[str, Any]) -> str:
        event_type = str(event.get("type") or "")
        parts = [f"type={event_type}"]
        if event.get("event_id") is not None:
            parts.append(f"event_id={event.get('event_id')}")
        if event_type == "input_audio_buffer.append":
            parts.append(f"audio_b64_len={len(str(event.get('audio') or ''))}")
        item = event.get("item")
        if isinstance(item, dict):
            parts.append(f"item_type={item.get('type')}")
            if item.get("id") is not None:
                parts.append(f"item_id={item.get('id')}")
            if item.get("call_id") is not None:
                parts.append(f"call_id={item.get('call_id')}")
        response = event.get("response")
        if isinstance(response, dict):
            modalities = response.get("output_modalities") or response.get("modalities")
            if modalities is not None:
                parts.append(f"modalities={modalities}")
        return " ".join(parts)

    def _persist_realtime_client_event(self, event: dict[str, Any], *, event_type: str | None = None) -> None:
        event_type = str(event_type or event.get("type") or "unknown")
        try:
            sanitized = self._sanitize_realtime_payload(event)
            append_session_event(
                user_id=self.user_id,
                session_id=self.session,
                event_type="realtime_client_event",
                content=json.dumps(sanitized, ensure_ascii=False, indent=2),
                agent_name=self.agent_name,
                data_type="realtime_client_event",
                extra={
                    "direction": "client_to_server",
                    "eventType": event_type,
                    "summary": self._client_event_summary(event),
                    "payload": sanitized,
                },
            )
        except Exception:
            logger.info(
                "Realtime client event session persistence failed: event_type=%s %s",
                event_type,
                self._ws_state_label(),
                exc_info=True,
            )

    def _persist_realtime_client_instructions(self, instructions: Any) -> None:
        prompt = "" if instructions is None else str(instructions)
        if not prompt.strip():
            return
        try:
            append_system_prompt_history(
                user_id=self.user_id,
                session_id=self.session,
                prompt=prompt,
                agent_name=self.agent_name,
                model_name=self.agent_name,
                source="Realtime Client session.update",
            )
        except Exception:
            logger.info(
                "Realtime client instructions session persistence failed: prompt_len=%s %s",
                len(prompt),
                self._ws_state_label(),
                exc_info=True,
            )

    @classmethod
    def _sanitize_realtime_payload(cls, value: Any) -> Any:
        if isinstance(value, dict):
            sanitized: dict[str, Any] = {}
            for key, item in value.items():
                key_text = str(key)
                if isinstance(item, str) and cls._is_large_realtime_blob(key_text, item):
                    sanitized[key_text] = cls._summarize_realtime_blob(item)
                    continue
                sanitized[key_text] = cls._sanitize_realtime_payload(item)
            return sanitized
        if isinstance(value, list):
            return [cls._sanitize_realtime_payload(item) for item in value]
        if isinstance(value, (str, int, float, bool)) or value is None:
            return value
        return str(value)

    @staticmethod
    def _is_large_realtime_blob(key: Any, value: str) -> bool:
        normalized_key = str(key or "").lower()
        return normalized_key in {"audio", "delta", "data"} and bool(value)

    @staticmethod
    def _summarize_realtime_blob(value: str) -> dict[str, Any]:
        return {
            "omitted": True,
            "encoding": "base64",
            "length": len(value),
            "sha256": hashlib.sha256(value.encode("utf-8")).hexdigest(),
        }

    def _record_realtime_audio_append_event(self, event: dict[str, Any]) -> None:
        audio_b64 = str(event.get("audio") or "")
        self._pending_audio_client_events.append(
            {
                "event_id": event.get("event_id"),
                "type": event.get("type") or "input_audio_buffer.append",
                "audio": self._summarize_realtime_blob(audio_b64) if audio_b64 else "",
            }
        )

    def _flush_realtime_audio_append_events(self, *, reason: str) -> None:
        if not self._pending_audio_client_events:
            return
        events = self._pending_audio_client_events
        self._pending_audio_client_events = []
        total_b64_chars = sum(
            int(item.get("audio", {}).get("length") or 0)
            for item in events
            if isinstance(item.get("audio"), dict)
        )
        payload = {
            "type": "input_audio_buffer.append.batch",
            "reason": reason,
            "count": len(events),
            "total_audio_b64_chars": total_b64_chars,
            "events": events,
        }
        self._persist_realtime_client_event(payload, event_type="input_audio_buffer.append.batch")

    @staticmethod
    def _should_log_send(payload: dict[str, Any]) -> bool:
        event_type = str(payload.get("type") or "")
        if event_type in {
            "error",
            "session.created",
            "session.updated",
            "response.created",
            "response.done",
            "response.cancelled",
            "response.output_audio.delta",
            "response.output_audio.done",
            "response.output_audio_transcript.done",
            "response.output_item.done",
            "response.function_call_arguments.done",
            "conversation.item.input_audio_transcription.completed",
            "input_audio_buffer.committed",
        }:
            return True
        return False

    def _session_payload(self) -> dict[str, Any]:
        return {
            "id": self.session,
            "type": "realtime",
            "object": "realtime.session",
            "model": self.agent_name,
            "output_modalities": self.output_modalities,
            "instructions": self.instructions,
            "tools": self.realtime_tools,
            "tool_choice": self.realtime_tool_choice,
            "audio": {
                "input": {
                    "format": self.audio_input_format,
                    "turn_detection": {
                        "type": "server_vad" if self._server_vad_enabled else "none",
                        "silence_duration_ms": self._server_vad_silence_duration_ms,
                        "create_response": self._server_vad_auto_response,
                        "interrupt_response": self._server_vad_interrupt_response,
                        "threshold": self._server_vad_threshold,
                        "prefix_padding_ms": self._server_vad_prefix_padding_ms,
                    },
                },
                "output": {"format": self.audio_output_format, "voice": self.voice},
            },
        }

    def _response_payload(self, response_id: str, status: str, output: list[dict[str, Any]]) -> dict[str, Any]:
        return {
            "id": response_id,
            "object": "realtime.response",
            "status": status,
            "output": output,
            "output_modalities": self.output_modalities,
        }

    @staticmethod
    def _assistant_item(item_id: str, status: str, text: str = "") -> dict[str, Any]:
        content = []
        if text:
            content.append({"type": "output_text", "text": text})
        return {"id": item_id, "type": "message", "status": status, "role": "assistant", "content": content}

    @staticmethod
    def _normalize_modalities(value: Any) -> list[str]:
        return BaseApp._normalize_output_modalities(value)

    @staticmethod
    def _extract_text_from_item(item: dict[str, Any]) -> str:
        content = item.get("content")
        if isinstance(content, str):
            return content
        if not isinstance(content, list):
            return ""
        parts = []
        for part in content:
            if not isinstance(part, dict):
                continue
            if part.get("type") in {"input_text", "text"} and part.get("text"):
                parts.append(str(part["text"]))
        return "\n".join(parts).strip()

    @staticmethod
    def _extract_audio_from_item(item: dict[str, Any]) -> bytes:
        content = item.get("content")
        if not isinstance(content, list):
            return b""
        chunks = []
        for part in content:
            if not isinstance(part, dict) or part.get("type") not in {"input_audio", "audio"}:
                continue
            audio_b64 = part.get("audio") or part.get("data")
            if isinstance(audio_b64, str) and audio_b64:
                chunks.append(base64.b64decode(audio_b64))
        return b"".join(chunks)

    @staticmethod
    def _event_id() -> str:
        return f"event_{random_uuid()}"

    def _configure_agent_realtime_tools(self) -> None:
        if self.agent is None:
            return
        configure = getattr(self.agent, "set_realtime_tools", None)
        if callable(configure):
            configure(self.realtime_tools, self.realtime_tool_choice)

    def _agent_has_pending_realtime_tool_output(self) -> bool:
        checker = getattr(self.agent, "has_pending_realtime_tool_output", None)
        return bool(callable(checker) and checker())

    def _tts_client_overrides(self) -> dict[str, Any]:
        overrides = super()._tts_client_overrides()
        requested_voice = str(self.voice or "").strip()
        if not requested_voice:
            return overrides
        if self._should_ignore_client_voice_for_tts(requested_voice):
            return overrides
        overrides["voice"] = requested_voice
        return overrides

    @staticmethod
    def _should_ignore_client_voice_for_tts(voice: str) -> bool:
        return BaseApp._should_ignore_client_voice_for_tts(voice)

    async def _send_realtime_function_call(
        self,
        tool_call: Any,
        *,
        response_id: str,
        item_id: str,
    ) -> None:
        if not isinstance(tool_call, dict):
            return
        function = tool_call.get("function") if isinstance(tool_call.get("function"), dict) else {}
        arguments = function.get("arguments")
        if not isinstance(arguments, str) or not arguments.strip():
            arguments = "{}"
        call_id = str(tool_call.get("id") or f"call_{random_uuid()}")
        tool_name = str(function.get("name") or "")
        if call_id:
            self._realtime_tool_names_by_call_id[call_id] = tool_name
        logger.info(
            "Realtime backend tool call passthrough: response_id=%s item_id=%s call_id=%s name=%s arguments_len=%s %s",
            response_id,
            item_id,
            call_id,
            tool_name,
            len(arguments),
            self._ws_state_label(),
        )
        await self._send(
            {
                "type": "response.function_call_arguments.done",
                "event_id": self._event_id(),
                "response_id": response_id,
                "item_id": item_id,
                "output_index": 0,
                "call_id": call_id,
                "name": tool_name,
                "arguments": arguments,
            }
        )
