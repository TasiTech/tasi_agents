import json
import base64
import asyncio
import threading
import time
from contextlib import closing
from datetime import datetime
import queue
from queue import Queue
from fastapi import WebSocket
from src.agent.agents_manager import AgentsManager
from src.agent.chat_routing import AUTO_AGENT, chat_mention, requested_name
from src.agent.runtime.usage import record_agent_invocation
from starlette.websockets import WebSocketState

from src.apps.constants import (
    ASR_AUTO_LANGUAGE,
    ASR_FINAL_DEDUP_WINDOW_SECONDS,
    RESPONSE_QUEUE_MAXSIZE,
)
from src.common.messages import AppRequestMessage, ChunkMessage, AppResponseMessage, Message
from src.common.constants import EOS

from src.common import logger, EventMessages
from src.common.session_store import append_session_message, read_session_record

from src.apps.base_app import BaseApp
from src.apps.tts_text import TtsTextStreamFilter
from src.audio import AudioClientFactory


class BiStreamingApp(BaseApp):
    def __init__(self, ws: WebSocket):
        super().__init__()
        self._closed = False
        self._close_started = False
        self.generating = False
        self._turn_lock = threading.Lock()
        self._current_turn_id = 0
        self._tts_client_id_counter = 0
        self._active_tts_client_id = 0
        self.timeout = 0.01
        self.agent = None
        self._agent_binding = None
        self._sandbox_agent = False
        self.history = []
        self.client_ws = ws
       
        self.asr_text_queue = Queue()
        self.response_queue = Queue(maxsize=RESPONSE_QUEUE_MAXSIZE)
        self._last_accepted_asr_text = ""
        self._last_accepted_asr_time = 0.0
        self._tts_response_active = False

        self.tts = self._get_tts_client(self._tts_client_overrides())
        self.tts.start()
        self.asr = self._get_asr_client({"language": ASR_AUTO_LANGUAGE})
        self.asr.start()

        self.generate_thread = threading.Thread(
            target=self._generate_loop,
            name="BiStreamingAppGenerateLoop",
            daemon=True,
        )
        self.generate_thread.start()

    def _get_tts_client(self, tts_config_overrides=None):
        with getattr(self, "_turn_lock", threading.Lock()):
            self._tts_client_id_counter = getattr(self, "_tts_client_id_counter", 0) + 1
            client_id = self._tts_client_id_counter
            self._active_tts_client_id = client_id

        return AudioClientFactory.load_tts_client(
            tts_callback=lambda message, callback_client_id=client_id: self.on_tts_message(
                message,
                client_id=callback_client_id,
            ),
            tts_config_overrides=tts_config_overrides,
        )

    def _next_turn_id(self) -> int:
        if not hasattr(self, "_turn_lock"):
            self._turn_lock = threading.Lock()
        with self._turn_lock:
            if not hasattr(self, "_current_turn_id"):
                self._current_turn_id = 0
            self._current_turn_id += 1
            return self._current_turn_id

    def _is_current_turn(self, turn_id: int) -> bool:
        return turn_id == getattr(self, "_current_turn_id", 0)

    @staticmethod
    def _clear_queue(target_queue: Queue):
        with target_queue.mutex:
            target_queue.queue.clear()

    def _has_pending_tts_work(self) -> bool:
        tts = getattr(self, "tts", None)
        if tts is None:
            return False
        for queue_name in ("text_queue", "sentence_queue"):
            target_queue = getattr(tts, queue_name, None)
            if target_queue is not None and not target_queue.empty():
                return True
        return bool(getattr(self, "_tts_response_active", False))

    def _has_active_response(self) -> bool:
        return self.generating or self._has_pending_tts_work() or not self.response_queue.empty()

    def _replace_tts_for_language(self):
        old_tts = getattr(self, "tts", None)
        if old_tts is not None:
            try:
                old_tts.stop()
                self._release_tts_client(old_tts)
            except Exception as exc:
                logger.warning("Failed to replace TTS client for language %s: %s", self.language, exc)
        self.tts = self._get_tts_client(self._tts_client_overrides())
        self.tts.start()

    def _cleanup_if_closed(self):
        return self._closed

    @staticmethod
    def _normalize_interrupt_text(text: str | None) -> str:
        return BaseApp._normalize_interrupt_text(text)

    @classmethod
    def _has_complete_interrupt_intent(cls, text: str, normalized_text: str | None = None) -> bool:
        return BaseApp._has_complete_interrupt_intent(text, normalized_text)

    @classmethod
    def should_interrupt(cls, message):
        # 只有识别到完整的提问、命令或明确请求时才打断；语气词、附和词和碎片短句不打断。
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


    def on_asr_message(self, message):
        if getattr(self, "_closed", False):
            return
        if message.result_type == "final" and self.should_interrupt(message=message):
            if self._is_duplicate_asr_final(message.text):
                logger.info("ASR duplicate final ignored")
                return

            is_active_response = self._has_active_response()
            turn_id = self._next_turn_id()
            if is_active_response:
                logger.info("ASR final result interrupted the previous response")

                self.generating = False
                self._tts_response_active = False
                self._clear_queue(self.response_queue)
                self._clear_queue(self.asr_text_queue)
                self._replace_tts_for_language()
            chunk = ChunkMessage(
                chunk_type="final_chunk",
                data_type="text",
                content=message.text,
                time=str(datetime.now()),
                agent_name="asr",
            )
            resp_msg = AppResponseMessage(
                user_id=self.user_id or "",
                session_id=self.session or "",
                agent_name="asr",
                chunk_message=chunk,
            )
            self.response_queue.put(resp_msg)
            if not getattr(self, "_sandbox_agent", False):
                append_session_message(
                    user_id=self.user_id or "",
                    session_id=self.session or "",
                    role="user",
                    content=message.text,
                    agent_name="asr",
                    source="bi_streaming_app",
                    record_type="asr_text",
                )

            if is_active_response:
                chunk_ev = ChunkMessage(
                    chunk_type="final_chunk",
                    data_type="event",
                    content=EventMessages.EVENT_MESSAGE_TYPE_STOP_PLAY.value,
                    time=str(datetime.now()),
                    agent_name="asr",
                )
                resp_ev = AppResponseMessage(
                    user_id=self.user_id or "",
                    session_id=self.session or "",
                    agent_name="asr",
                    chunk_message=chunk_ev,
                )
                self.response_queue.put(resp_ev)

            self.asr_text_queue.put((turn_id, message.text))
    
    def on_tts_message(self, message, client_id: int | None = None):
        if client_id is not None and client_id != getattr(self, "_active_tts_client_id", None):
            logger.info("Ignoring stale TTS callback from client_id=%s active_client_id=%s", client_id, getattr(self, "_active_tts_client_id", None))
            return
        if message == EOS:
            self._tts_response_active = False
            return
        logger.info(f"BaseApp received TTS data: {len(message)} bytes")
        if isinstance(message, bytes):
            self._tts_response_active = True
            audio_b64 = base64.b64encode(message).decode('utf-8')
            chunk = ChunkMessage(
                chunk_type="final_chunk",
                data_type="audio",
                content=audio_b64,
                time=str(datetime.now()),
            )
            resp_msg = AppResponseMessage(
                user_id=self.user_id or "",
                session_id=self.session or "",
                agent_name=(self.agent.name if self.agent else getattr(self, "agent_name", "tts")),
                chunk_message=chunk,
            )
            self.response_queue.put(resp_msg)
  
    async def run(self):
        response_task = asyncio.create_task(self._response_loop())
        try:
            await self._listen_loop()
        except asyncio.CancelledError:
            pass
        finally:
            logger.info("BiStreamingApp conversation connection closed")
            self._closed = True
            self.generating = False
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

    def _generate_loop(self):
        logger.info("BiStreamingApp generate loop started")
        while not self._closed:
            self.generate()
        logger.info("BiStreamingApp generate loop exited")

    def close(self):
        if getattr(self, "_close_started", False):
            return
        self._close_started = True
        logger.info("BiStreamingApp start close")
        self._closed = True
        self.generating = False

        for pending_queue_name in ("asr_text_queue", "response_queue"):
            pending_queue = getattr(self, pending_queue_name, None)
            if pending_queue is not None:
                with pending_queue.mutex:
                    pending_queue.queue.clear()

        try:
            super().close()
        finally:
            generate_thread = getattr(self, "generate_thread", None)
            if generate_thread and generate_thread is not threading.current_thread() and generate_thread.is_alive():
                generate_thread.join(timeout=2.0)
                if generate_thread.is_alive():
                    logger.warning("BiStreamingApp generate thread did not exit within 2 seconds")
        logger.info("BiStreamingApp closed")
    
    def _sandbox_chunks(self, request, turn_id):
        from src.agent.runtime.service import run_service

        def stopped():
            return self._closed or not self._is_current_turn(turn_id)

        if stopped():
            return
        user = request.user_id
        session = read_session_record(user_id=user, session_id=request.session_id) or {}
        request.history = session.get("messages", [])[-100:]
        if stopped():
            return
        run = run_service.start(request)
        run_id = run["id"]
        finished = False
        try:
            for raw in run_service.stream(user, run_id, stopped=stopped):
                if not raw.strip():
                    continue
                event = json.loads(raw)
                if event.get("type") == "chunk":
                    response = AppResponseMessage.model_validate(event["chunk"])
                    yield response.chunk_message.model_copy(update={"agent_name": response.agent_name})
                elif event.get("type") == "status":
                    finished = True
                    if event.get("status") == "failed":
                        raise RuntimeError("Voice tool turn failed")
        finally:
            if not finished:
                run_service.cancel(user, run_id)
            # An interrupted turn still owns the session until the worker exits.
            if not self._closed:
                deadline = time.monotonic() + 5
                while not self._closed and time.monotonic() < deadline:
                    if run_service.get(user, run_id)["worker_done"]:
                        break
                    time.sleep(0.05)

    def generate(self):
        sandbox = False
        try:
            queue_item = self.asr_text_queue.get(timeout=self.timeout)
            if isinstance(queue_item, tuple) and len(queue_item) == 2:
                turn_id, query = queue_item
            else:
                turn_id = getattr(self, "_current_turn_id", 0)
                query = queue_item
            if not self._is_current_turn(turn_id):
                logger.info("Skipping stale ASR query for turn_id=%s current_turn_id=%s", turn_id, self._current_turn_id)
                return
            mention, _ = chat_mention(query)
            sandbox = getattr(self, "_sandbox_agent", False) or bool(mention)
            name = (AUTO_AGENT if mention else self.agent_name) if sandbox else self.agent.name if self.agent else "agent"
            if sandbox:
                request = AppRequestMessage(
                    user_id=self.user_id, session_id=self.session, agent_name=name,
                    message=Message(text=query), agent_args=self.agent_args,
                )
                with closing(self._sandbox_chunks(request, turn_id)) as chunks:
                    self._deliver_reply(chunks, name, turn_id, flush_tts=True)
            elif self.agent is not None:
                append_session_message(
                    user_id=self.user_id or "",
                    session_id=self.session or "",
                    role="user",
                    content=query,
                    agent_name=name,
                    source="bi_streaming_app",
                    record_type="user_text",
                )
                record_agent_invocation(self.agent, user_turn=True)
                self._deliver_reply(self.agent.generate(query=query, history=self.history), name, turn_id)
        except queue.Empty:
            return
        except Exception as exc:
            if sandbox and not self._closed and self._is_current_turn(turn_id):
                logger.warning("Sandbox voice turn failed (%s)", type(exc).__name__)
                self._send_turn_chunk(ChunkMessage(
                    chunk_type="final_chunk", data_type="event",
                    content="VOICE_TOOL_TURN_FAILED", time=str(datetime.now()),
                ), name, turn_id)
            elif not sandbox:
                logger.info("BiStreamingApp generate error: %s", exc, exc_info=True)

    def _send_turn_chunk(self, chunk, name, turn_id):
        response = AppResponseMessage(
            user_id=self.user_id or "", session_id=self.session or "",
            agent_name=name, chunk_message=chunk,
        )
        while not getattr(self, "_closed", False) and self._is_current_turn(turn_id):
            try:
                self.response_queue.put(response, timeout=0.1)
                return
            except queue.Full:
                continue

    def _deliver_reply(self, chunks, name, turn_id, *, flush_tts=False):
        if not self._is_current_turn(turn_id) or getattr(self, "_closed", False):
            return
        self.generating = True
        tts_text_filter = TtsTextStreamFilter()
        try:
            for chunk in chunks:
                if not self.generating or not self._is_current_turn(turn_id):
                    return
                if not chunk.content:
                    continue
                self._send_turn_chunk(chunk, chunk.agent_name or name, turn_id)
                if chunk.chunk_type == "final_chunk" and chunk.data_type == "text":
                    text = tts_text_filter.feed(chunk.content)
                    if text and self._is_current_turn(turn_id):
                        self._speak(text, chunk.emotion)
            if self.generating and self._is_current_turn(turn_id):
                text = tts_text_filter.finish()
                if text:
                    self._speak(text)
                if flush_tts and self._tts_response_active:
                    self.tts.synthesize([EOS])
        finally:
            if self._is_current_turn(turn_id):
                self.generating = False

    def _speak(self, text, emotion=None):
        if not self.tts.is_running():
            self.tts.start()
        self._tts_response_active = True
        self.tts.synthesize([self._tts_input_message(text, emotion)])

    def _bind_agent(self, language_changed):
        from src.agent import vm
        from src.agent.vm.routing import is_local_qa, require_chat_tools

        binding = (self.user_id, self.session, self.agent_name)
        if binding == self._agent_binding and not language_changed:
            return
        sandbox = self.agent_name == AUTO_AGENT
        manager = None if sandbox else AgentsManager(user_id=self.user_id)
        if manager is not None and vm.required(self.user_id):
            config = manager.load_agent_config(self.agent_name)
            if not config:
                raise ValueError("Agent configuration not found")
            kind = config.get("agent_class")
            sandbox = not is_local_qa(config, manager._agentsDict.get(kind))
            if sandbox:
                require_chat_tools(self.user_id)
        if self._agent_binding is not None and binding != self._agent_binding:
            self._next_turn_id()
            self.generating = False
        self.agent = None if sandbox else manager.load_agent(
            agent_name=self.agent_name, user_id=self.user_id, session_id=self.session, args=self.agent_args,
        )
        self._sandbox_agent = sandbox
        self._agent_binding = binding

    async def listen(self):
        try:
            if self.client_ws.application_state != WebSocketState.CONNECTED:
                logger.info("WebSocket 已断开，listen 直接返回")
                self._closed = True
                self.generating = False
                return
            #logger.info("BiStreamingApp waiting for message...")
            message = await self.client_ws.receive()
            if message is None or ('type' in message and message['type'] == 'websocket.disconnect'):
                logger.info("收到断开连接消息，关闭 WebSocket")
                self._closed = True
                self.generating = False
                return
            if isinstance(message, dict):
                ##logger.debug(f"Received message dict: {message}")
                if "text" in message:
                    text_message = message['text']
                    
                    try:
                        json_message = json.loads(text_message)
                        app_message = AppRequestMessage(**json_message)
                        # record user/session for responses
                        language_changed = False
                        try:
                            self.session = self._resolve_session_id(app_message.session_id)
                            self.agent_name = requested_name(app_message.agent_name)
                            previous_agent_language = self.agent_args.get("language")
                            self.agent_args = app_message.merged_agent_args()
                            if app_message.agent_args and "language" in app_message.agent_args:
                                requested_language = self._resolve_response_language(
                                    app_message.agent_args["language"]
                                )
                                language_changed = previous_agent_language != requested_language
                                if self._set_response_language(requested_language):
                                    self._replace_tts_for_language()
                        except Exception:
                            pass
                        
                        self._bind_agent(language_changed)
                        
                        # Handle Input Audio
                        if app_message.message:
                            if app_message.message.event == "audio_end":
                                if self.asr and self.asr.is_running():
                                    logger.info("BiStreamingApp received audio_end event; committing ASR buffer")
                                    self.asr.commit_audio(force=True)

                            if app_message.message.audio:
                                audio_bytes = base64.b64decode(app_message.message.audio)
                                if len(audio_bytes) > 0:
                                    if not self.asr.is_running():
                                        self.asr.start()
                                    self.asr.recognize_stream(audio_bytes)

                            # Handle Text Input (if any, though 'text' key in json usually means chat text)
                            if app_message.message.text:
                                user_text = app_message.message.text
                                if user_text:
                                    turn_id = self._next_turn_id()
                                    self.asr_text_queue.put((turn_id, user_text))

                        self.history = app_message.history or []

                    except json.JSONDecodeError:
                        # Fallback for plain text messages (legacy or special commands)
                        logger.error("Failed to decode a voice call request")
                    except PermissionError:
                        from src.agent import vm
                        if not vm.required():
                            raise
                        self._closed = True
                        self.generating = False
                        await self.client_ws.close(code=4403, reason="Tool execution is not available")

        except asyncio.CancelledError:
            return
        except RuntimeError as e:
            logger.info(f"BiStreamingApp listen RuntimeError (connection likely closed): {e}")
            self._closed = True
            self.generating = False
        except Exception as e:
            logger.info(f"BiStreamingApp listen Exception (connection likely closed): {e}")
            self._closed = True
            self.generating = False

    async def response(self):
        try:
            if self._closed:
                return
            try:
                message = self.response_queue.get_nowait()
            except queue.Empty:
                await asyncio.sleep(self.timeout)
                return
            await self.client_ws.send_text(message.model_dump_json(ensure_ascii=False))
        except asyncio.CancelledError:
            return
        except Exception as e:
            logger.info(f"BiStreamingApp response error, marking closed: {e}")
            self._closed = True
