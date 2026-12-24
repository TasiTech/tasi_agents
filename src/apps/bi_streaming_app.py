import json
import base64
import asyncio
import threading
import time
from datetime import datetime
from queue import Queue
import queue
import traceback
from fastapi import WebSocket
from src.agent.agents_manager import AgentsManager
from src.agent.runtime.usage import record_agent_invocation
from starlette.websockets import WebSocketState

from src.apps.constants import (
    ASR_AUTO_LANGUAGE,
    ASR_FINAL_DEDUP_WINDOW_SECONDS,
    RESPONSE_QUEUE_MAXSIZE,
)
from src.common.messages import AppRequestMessage, ChunkMessage, AppResponseMessage
from src.common.constants import EOS

from src.audio.audio_message import AsrOutputMessage
from src.common import logger, AppState, EventMessages
from src.common.session_store import append_session_message

from src.apps.base_app import BaseApp
from src.apps.tts_text import TtsTextStreamFilter, strip_markdown_for_tts
from src.audio import AudioClientFactory


class BiStreamingApp(BaseApp):
    def __init__(self, ws: WebSocket):
        super().__init__()
        self._turn_lock = threading.Lock()
        self._current_turn_id = 0
        self._tts_client_id_counter = 0
        self._active_tts_client_id = 0
        self.tts = self._get_tts_client(self._tts_client_overrides())
        self.tts.start()
            
        self.asr = self._get_asr_client({"language": ASR_AUTO_LANGUAGE})
        self.asr.start()

        self.timeout = 0.01
        self.agent = None
        self.history = []
        self.client_ws = ws
       
        self.asr_text_queue = Queue()
        self.response_queue = Queue(maxsize=RESPONSE_QUEUE_MAXSIZE)
        self._last_accepted_asr_text = ""
        self._last_accepted_asr_time = 0.0
        self._tts_response_active = False

        self.generate_thread = threading.Thread(
            target=self._generate_loop,
            name="BiStreamingAppGenerateLoop",
            daemon=True,
        )
        self.generate_thread.start()
        self.generating = False
        self._closed = False
        self._close_started = False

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
        if message.result_type == "final" and self.should_interrupt(message=message):
            if self._is_duplicate_asr_final(message.text):
                logger.info("ASR duplicate final ignored: %s", message.text)
                return

            is_active_response = self._has_active_response()
            turn_id = self._next_turn_id()
            if is_active_response:
                logger.info("ASR final result received, interrupting TTS and generation event {}".format(message.text))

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
                agent_name=(self.agent.name if self.agent else "tts"),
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
    
    def generate(self):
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
            append_session_message(
                user_id=self.user_id or "",
                session_id=self.session or "",
                role="user",
                content=query,
                agent_name=self.agent.name if self.agent else "agent",
                source="bi_streaming_app",
                record_type="user_text",
            )
            record_agent_invocation(self.agent, user_turn=True)
            results_generator = self.agent.generate(query=query, history=self.history)
            self.generating = True
            tts_text_filter = TtsTextStreamFilter()
            for chunk_message in results_generator:
                if not self.generating or not self._is_current_turn(turn_id):
                    break
                chunk_content = chunk_message.content
                if not chunk_content:
                    continue
                # Wrap agent chunk into AppResponseMessage for the client
                try:
                    resp = AppResponseMessage(
                        user_id=self.user_id or "",
                        session_id=self.session or "",
                        agent_name=self.agent.name if self.agent else "agent",
                        chunk_message=chunk_message,
                    )
                    logger.debug(f"Generated chunk: {resp}")
                    if self._is_current_turn(turn_id):
                        self.response_queue.put(resp)
                except Exception:
                    # fallback to raw chunk
                    logger.error(f"Failed to wrap chunk into AppResponseMessage, sending raw chunk. Error: {traceback.format_exc()}")

                if not self._is_current_turn(turn_id):
                    break
                if not self.tts.is_running():
                    self.tts.start()
               
                if chunk_message.chunk_type == "final_chunk" and chunk_message.data_type == "text":
                    tts_text = tts_text_filter.feed(chunk_content)
                    if not tts_text:
                        continue
                    tts_message = self._tts_input_message(tts_text, chunk_message.emotion)
                    if self._is_current_turn(turn_id):
                        self._tts_response_active = True
                        self.tts.synthesize([tts_message])
            tts_text = tts_text_filter.finish()
            if tts_text and self._is_current_turn(turn_id):
                if not self.tts.is_running():
                    self.tts.start()
                self._tts_response_active = True
                self.tts.synthesize([self._tts_input_message(tts_text)])
                

        except queue.Empty:
            pass
        except Exception as e:
            logger.info(f"BiStreamingApp generate error: {e} {traceback.format_exc()}")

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
                            self.user_id = self._resolve_user_id(app_message.user_id)
                            self.session = self._resolve_session_id(app_message.session_id)
                            self.agent_name = self._resolve_agent_name(app_message.agent_name)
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
                        
                        if self.agent_name and (
                            self.agent is None
                            or self.agent.name != self.agent_name
                            or language_changed
                        ):
                            logger.info(f"BiStreamingApp loading agent: {self.agent_name}")
                            self.agent = AgentsManager(user_id=self.user_id).load_agent(
                                agent_name=self.agent_name,
                                user_id=self.user_id,
                                session_id=self.session,
                                args=self.agent_args,
                            )
                            logger.info(f"BiStreamingApp loaded agent: {self.agent_name}")
                        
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
                        logger.error(f"Failed to decode JSON message: {text_message}")
                    except PermissionError:
                        from src.agent import vm
                        if not vm.required():
                            raise
                        self._closed = True
                        self.generating = False
                        await self.client_ws.close(code=4403, reason="Tool-enabled streaming Agents require VM chat")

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
