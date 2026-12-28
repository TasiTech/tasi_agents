import base64
import json
import queue
import asyncio
import datetime
import threading
import traceback

from src.common.messages import AppRequestMessage, ChunkMessage, AppResponseMessage

from src.agent.agents_manager import AgentsManager
from src.agent.runtime.usage import record_agent_invocation
from src.agent.tools.workspace_paths import get_user_workspace_root
from src.audio.audio_converter import strip_wav_header as _strip_wav_header
from src.apps.base_app import BaseApp
from src.apps.constants import ASR_AUTO_LANGUAGE, RESPONSE_QUEUE_MAXSIZE
from src.apps.tts_text import TtsTextStreamFilter, strip_markdown_for_tts
from src.common import logger, AppState
from src.common.messages import Message
from src.common.constants import EOS, ResponseMessageType
from src.common.session_store import (
    append_session_event,
    append_session_message,
    update_session_metadata,
)

def _session_domain_from_args(agent_args: dict | None) -> str:
    args = agent_args or {}
    value = args.get("domain") or args.get("intent_domain") or args.get("intent_domains")
    if isinstance(value, list):
        return str(value[0]).strip() if value else ""
    return str(value or "").strip()


class InteractiveApp(BaseApp):
    personalize = False

    def __init__(self, req: AppRequestMessage = None, *, resolved_config: dict | None = None):
        super().__init__()
        self.timeout = 0.001
        self.session = self._resolve_session_id(req.session_id if req else None)
        self.user_id = self._resolve_user_id(req.user_id if req else None)
        self.message:Message = req.message if req else None
        self.agent_name = self._resolve_agent_name(req.agent_name if req else None)
        self.queue_live_task = req.queue_live_task if req else False
        self.response_type = req.response_type if req else ResponseMessageType.MESSAGE_TYPE_TEXT.value
        self.agent_args = req.merged_agent_args() if req else {}
        requested_language = self.agent_args.get("language") if req else None
        self._set_response_language(requested_language)
        self.response_queue = queue.Queue(maxsize=RESPONSE_QUEUE_MAXSIZE)
        self.history = (req.history or []) if req else []
        self.pending_images = self._message_images(self.message)

        self._persist_session_metadata()

        if resolved_config is None:
            self.agent = AgentsManager(user_id=self.user_id).load_agent(agent_name=self.agent_name, user_id=self.user_id, session_id=self.session, args=self.agent_args)
        else:
            # Keep the exact server-side configuration the VM router admitted.
            self.agent = AgentsManager.create_agent(resolved_config, user_id=self.user_id,
                                                    session_id=self.session, args=self.agent_args)
        if req and req.message and req.message.audio:
            self.asr = self._get_asr_client({"language": ASR_AUTO_LANGUAGE})
            self.asr.enable_server_vad = False
            self.asr.start()
        
        self.state = AppState.APP_STATE_INIT
        self.listener_thread = None

    def _persist_session_metadata(self):
        try:
            user_workspace = get_user_workspace_root(self.user_id, create=True)
            last_execution = {"mode": "workspace"}
            if user_workspace is not None:
                last_execution["workspaceDir"] = str(user_workspace)
            update_session_metadata(
                user_id=self.user_id,
                session_id=self.session,
                domain=_session_domain_from_args(self.agent_args),
                last_execution=last_execution,
            )
        except Exception as e:
            logger.warning("Failed to persist session metadata: %s", e)

    @staticmethod
    def _chunk_log_summary(chunk_message):
        if not isinstance(chunk_message, ChunkMessage):
            return str(type(chunk_message))

        content = "" if chunk_message.content is None else str(chunk_message.content)
        preview = content[:80].encode("ascii", errors="backslashreplace").decode("ascii")
        if len(content) > 80:
            preview = f"{preview}..."

        return (
            f"type={chunk_message.chunk_type} "
            f"data_type={chunk_message.data_type} "
            f"agent_name={chunk_message.agent_name} "
            f"content_len={len(content)} "
            f"preview={preview}"
        )

    def run(self):
        logger.info("InteractiveApp start run")
        self.state = AppState.APP_STATE_RUNNING
        # 启动后台线程并行执行 listen()
        self.listener_thread = threading.Thread(target=self.listen, daemon=True)
        self.listener_thread.start()
        for chunk in self.response():
            yield chunk

    def close(self):
        self.state = AppState.APP_STATE_CLOSE
        try:
            self.response_queue.put_nowait(EOS)
        except Exception:
            pass
        super().close()
        # Wait briefly for the background listener thread to finish.
        listener_thread = getattr(self, "listener_thread", None)
        if listener_thread and listener_thread.is_alive():
            try:
                listener_thread.join(timeout=0.5)
            except Exception:
                pass


    def on_asr_message(self, message):
        append_session_message(
            user_id=self.user_id,
            session_id=self.session,
            role="user",
            content=message.text,
            agent_name="asr",
            source="interactive_app",
            record_type="asr_text",
        )
        chunk = ChunkMessage(
            chunk_type="final_chunk",
            data_type="text",
            content=message.text,
            time=str(datetime.datetime.now()),
            agent_name="asr",
        )
        resp_msg = AppResponseMessage(
            user_id=self.user_id or "",
            session_id=self.session or "",
            agent_name="asr",
            chunk_message=chunk,
        )
        logger.info(f"InteractiveApp send back ASR message: {resp_msg}")
        self.response_queue.put(resp_msg)

        images = self.pending_images
        self.pending_images = []
        self.generate(message.text, images=images)

    def on_tts_message(self, message):
        if message == EOS:
            self.response_queue.put(EOS)
        else:
            chunk_message = {"chunk_type": "final_chunk", "data_type":"audio", "time": str(datetime.datetime.now()), "content": base64.b64encode(message).decode('utf-8')}
            resp_msg = AppResponseMessage(user_id=self.user_id, session_id=self.session, agent_name=self.agent.name if self.agent else "agent", chunk_message=chunk_message)
            self.response_queue.put(resp_msg)

    def _enqueue_error_response(self, error: Exception):
        chunk_message = ChunkMessage(
            chunk_type="final_chunk",
            data_type="text",
            content=f"LLM request failed: {error}",
            time=str(datetime.datetime.now()),
            agent_name=self.agent.name if self.agent else "agent",
        )
        resp_msg = AppResponseMessage(
            user_id=self.user_id,
            session_id=self.session,
            agent_name=self.agent.name if self.agent else "agent",
            chunk_message=chunk_message,
        )
        self.response_queue.put(resp_msg)

    def _send_audio_stream(self, audio_data: bytes):
        chunk_size = int(getattr(self.asr, "config", {}).get("recognize_chunk_size", 8000))
        for start in range(0, len(audio_data), chunk_size):
            self.asr.recognize_stream(audio_data[start : start + chunk_size])

    @staticmethod
    def _message_images(message: Message | None):
        if message is None:
            return []
        images = []
        if message.image:
            if isinstance(message.image, list):
                images.extend(message.image)
            else:
                images.append(message.image)
        if message.images:
            images.extend(message.images)
        return images

    def _agent_generate(self, query, images=None):
        if getattr(self, "queue_live_task", False):
            from src.agent.live_agent import LiveAgent

            if not getattr(self, "_background_usage_recorded", False):
                raise PermissionError("Submit Live Agent tasks through a background chat run")
            if not isinstance(self.agent, LiveAgent):
                raise ValueError("Direct task submission requires a Live Agent")
            return self.agent.submit_background_task(query, history=self.history)
        if not images:
            return self.agent.generate(query=query, history=self.history)

        previous_images = getattr(self.agent, "_current_images", None)
        setattr(self.agent, "_current_images", images)

        def _generate_with_images():
            try:
                yield from self.agent.generate(query=query, history=self.history)
            finally:
                if previous_images is None:
                    try:
                        delattr(self.agent, "_current_images")
                    except AttributeError:
                        pass
                else:
                    setattr(self.agent, "_current_images", previous_images)

        return _generate_with_images()

    def generate(self, query, images=None):
        from src.agent.runtime.personalization import preference_scope, turn_preferences

        preferences = None
        if self.personalize:
            preferences = turn_preferences(self.user_id, query, self.agent_args.get("language"),
                                           session_id=self.session)
        with preference_scope(self.user_id, preferences):
            self._generate_reply(query, images)

    def _generate_reply(self, query, images=None):
        try:
            logger.info(f"InteractiveApp received query: {query}")
            if self.agent is None:
                raise RuntimeError(
                    f"Agent '{self.agent_name}' failed to load. Check the llms section in config.yaml."
                )
            attachments = getattr(self, "input_attachments", None)
            append_session_message(
                user_id=self.user_id,
                session_id=self.session,
                role="user",
                content=query,
                agent_name=self.agent.name if self.agent else self.agent_name,
                source="interactive_app",
                record_type="user_text",
                extra={"attachments": attachments} if attachments else None,
            )
            if not getattr(self, "_background_usage_recorded", False):
                record_agent_invocation(self.agent, user_turn=True)
            results_generator = self._agent_generate(query, images=images)
            tts_text_filter = TtsTextStreamFilter()
            for chunk_message in results_generator:
                if self.state == AppState.APP_STATE_CLOSE:
                    break
                #logger.info(f"InteractiveApp generated chunk_message: {type(chunk_message)} {isinstance(chunk_message, ChunkMessage)}")
                #logger.info(
                #    "InteractiveApp generated chunk_message summary: %s",
                #    self._chunk_log_summary(chunk_message),
                #)
                chunk_content = chunk_message.content
                if not chunk_content:
                    continue

                if chunk_message.data_type == "followup_turn":
                    text = self.steering.deliver(chunk_content)
                    append_session_message(user_id=self.user_id, session_id=self.session, role="user",
                                           content=text, agent_name=self.agent.name,
                                           source="live_input", record_type="user_text")
                    self.response_queue.put(AppResponseMessage(user_id=self.user_id, session_id=self.session,
                        agent_name=self.agent.name, chunk_message=chunk_message.model_copy(update={"content": text})))
                    tts_text_filter = TtsTextStreamFilter()
                    continue

                if chunk_message.chunk_type == "intermediate_chunk":
                    append_session_event(
                        user_id=self.user_id,
                        session_id=self.session,
                        event_type="chunk",
                        content=chunk_content,
                        agent_name=chunk_message.agent_name or (self.agent.name if self.agent else "agent"),
                        chunk_type=chunk_message.chunk_type,
                        data_type=chunk_message.data_type,
                        extra={"emotion": chunk_message.emotion} if chunk_message.emotion else None,
                    )

                if self.response_type in [ResponseMessageType.MESSAGE_TYPE_TEXT.value, ResponseMessageType.MESSAGE_TYPE_MIXED.value]:
                    resp_msg = AppResponseMessage(user_id=self.user_id, session_id=self.session, agent_name=self.agent.name if self.agent else "agent", chunk_message=chunk_message)
                    self.response_queue.put(resp_msg)

                if (
                    chunk_message.chunk_type == "final_chunk"
                    and chunk_message.data_type == "text"
                    and self.response_type in [ResponseMessageType.MESSAGE_TYPE_AUDIO.value, ResponseMessageType.MESSAGE_TYPE_MIXED.value]
                ):
                    tts_text = tts_text_filter.feed(chunk_content)
                    if not tts_text:
                        continue
                    tts_message = self._tts_input_message(tts_text, chunk_message.emotion)
                    if self.tts is None:
                        self.tts = self._get_tts_client(self._tts_client_overrides())

                    if self.tts.is_running() == False:
                        self.tts.start()
                    self.tts.synthesize([tts_message])
                    
            if self.response_type == ResponseMessageType.MESSAGE_TYPE_TEXT.value:
                self.response_queue.put(EOS)

            if self.tts:
                tts_text = tts_text_filter.finish()
                if tts_text:
                    tts_message = self._tts_input_message(tts_text, None)
                    self.tts.synthesize([tts_message])
                self.tts.synthesize([EOS])
        except Exception as e:
            logger.error(f"InteractiveApp generate exception: {e} {traceback.format_exc()}")
            self.run_error = str(e)
            if self.response_type in [ResponseMessageType.MESSAGE_TYPE_TEXT.value, ResponseMessageType.MESSAGE_TYPE_MIXED.value]:
                self._enqueue_error_response(e)
            self.response_queue.put(EOS)


    def listen(self):
        try:
            if self.message is None:
                return
            message = self.message
            self.last_message_time = datetime.datetime.now()
            if message.text:
                text = message.text
                images = self._message_images(message)
                self.pending_images = []
                self.generate(text, images=images)
            elif (message.image or message.images) and not message.audio:
                images = self._message_images(message)
                self.pending_images = []
                self.generate("Please analyze the attached image.", images=images)
            if message.audio:
                bytes_message = base64.b64decode(message.audio)
                bytes_message = _strip_wav_header(bytes_message)
                if len(bytes_message) > 0:
                    if self.asr is None:
                        self.asr = self._get_asr_client({"language": ASR_AUTO_LANGUAGE})
                        self.asr.enable_server_vad = False
                        self.asr.start()
                    elif not self.asr.is_running():
                        self.asr.start()
                    self._send_audio_stream(bytes_message)
                    self.asr.commit_audio()
                logger.info("InteractiveApp received audio message")

        except Exception as e:
            logger.error(str(e))

    def response(self):
        while True:
            try:
                resp_msg = self.response_queue.get(timeout=self.timeout)
                if resp_msg == EOS:
                    break
                try:
                    yield f"{resp_msg.model_dump_json(ensure_ascii=False)}\n"
                except Exception as e:
                    logger.error(f"InteractiveApp response serialization exception: {e}")
                    # Fallback: send raw json
                    try:
                        yield f"{resp_msg.model_dump_json(ensure_ascii=False)}\n"
                    except Exception:
                        yield f"{str(resp_msg)}\n"
            except queue.Empty:
                if self.state == AppState.APP_STATE_CLOSE:
                    break
                pass
            except Exception as e:
                logger.error("InteractiveApp response queue exception: " + str(e))
                break
