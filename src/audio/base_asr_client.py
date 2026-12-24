from abc import ABC, abstractmethod
import queue
import threading
import time
from typing import Optional

from src.common import logger, ASR_MESSAGE_STOP, ASR_MESSAGE_CLOSE, ASR_MESSAGE_COMMIT, ASR_MESSAGE_ERROR
from src.common.constants import AsrClientState


class BaseASRClient(ABC):
    def __init__(self, asr_config, asr_callback=None):
        self.asr_config = asr_config
        self.asr_callback = asr_callback
 
        self.audio_queue: "queue.Queue[object]" = queue.Queue()
        self._thread_lock = threading.Lock()
        self._worker_thread: Optional[threading.Thread] = None
        self.state = AsrClientState.ASR_CLIENT_STATE_INIT

    def open(self):
        logger.info(f"Opening ASR client: {self.__class__.__name__} state: {self.state}")
        if self.state == AsrClientState.ASR_CLIENT_STATE_OPENED:
            return
        self._open_connection()
        logger.info(f"{self.__class__.__name__} opened")
        self.state = AsrClientState.ASR_CLIENT_STATE_OPENED

    def start(self):
        logger.info(f"Starting ASR client: {self.__class__.__name__} state: {self.state}")
        if self.state == AsrClientState.ASR_CLIENT_STATE_RUNNING:
            return
        self._open_connection()
        self.state = AsrClientState.ASR_CLIENT_STATE_RUNNING
        self._start_worker_thread()
        self._start_session()
        logger.info(f"{self.__class__.__name__} started")

    def stop(self):
        logger.info(f"Stopping ASR client: {self.__class__.__name__} state: {self.state}")
        if self.state in (AsrClientState.ASR_CLIENT_STATE_STOP, AsrClientState.ASR_CLIENT_STATE_CLOSE):
            return
        
        self.state = AsrClientState.ASR_CLIENT_STATE_STOP
        self.audio_queue.put(ASR_MESSAGE_STOP)
        self._join_worker_thread()
        self._stop_session()
        logger.info(f"{self.__class__.__name__} stopped")


    def close(self):
        logger.info(f"Closing ASR client: {self.__class__.__name__} state: {self.state}")
        if self.state == AsrClientState.ASR_CLIENT_STATE_CLOSE:
            return
        self.state = AsrClientState.ASR_CLIENT_STATE_CLOSE
        self.audio_queue.put(ASR_MESSAGE_CLOSE)
        self._join_worker_thread()
        self._stop_session()
        self._close_connection()
        logger.info(f"{self.__class__.__name__} closed")

    def recognize_stream(self, audio_data: bytes):
        logger.debug(f"ASR recognize_stream called with audio data: {len(audio_data)} bytes, state: {self.state}")
        if self.state != AsrClientState.ASR_CLIENT_STATE_RUNNING:
            logger.warning("ASR 客户端未运行，无法发送音频数据")
            return
        if not audio_data:
            return
        logger.debug(f"ASR recognize_stream called with audio data: {len(audio_data)} bytes")
        self.audio_queue.put(audio_data)

    def commit_audio(self, force: bool = False):
        logger.info(f"ASR commit_audio called, state: {self.state}")
        if self.state != AsrClientState.ASR_CLIENT_STATE_RUNNING:
            logger.warning("ASR client is not running, cannot commit audio")
            return
        self.audio_queue.put((ASR_MESSAGE_COMMIT, force))

    def recognize(self, audio_data: bytes):
        logger.info(f"ASR recognize called with audio data: {len(audio_data)} bytes, state: {self.state}")
        if not audio_data:
            return
        # 按配置分块发送，默认每块 8000 字节（可通过 asr_config['recognize_chunk_size'] 配置）
        chunk_size = 8000
        total = len(audio_data)
        start = 0
        chunk_idx = 0
        while start < total:
            end = min(start + chunk_size, total)
            chunk = audio_data[start:end]
            logger.debug(f"ASR recognize sending chunk {chunk_idx} size {len(chunk)} bytes")
            try:
                self._process_audio(chunk)
            except Exception as e:
                logger.error(f"Error processing audio chunk {chunk_idx}: {e}")
            start = end
            chunk_idx += 1

    def is_running(self) -> bool:
        return self.state == AsrClientState.ASR_CLIENT_STATE_RUNNING

    def _start_worker_thread(self):
        logger.info(f"Starting ASR worker thread for {self.__class__.__name__}")
        with self._thread_lock:
            if self._worker_thread is None or not self._worker_thread.is_alive():
                self._worker_thread = threading.Thread(target=self._worker_loop, daemon=True)
                self._worker_thread.start()

    def _join_worker_thread(self):
        with self._thread_lock:
            if self._worker_thread and self._worker_thread.is_alive():
                self._worker_thread.join(timeout=2)
            self._worker_thread = None

    def _worker_loop(self):
        logger.info(f"{self.__class__.__name__} worker loop started {self.state}")
        while self.state != AsrClientState.ASR_CLIENT_STATE_CLOSE and self.state != AsrClientState.ASR_CLIENT_STATE_STOP:
            try:
                #logger.debug(f"{self.__class__.__name__} worker loop waiting for audio data...")
                msg = self.audio_queue.get(timeout=0.01)
                if msg in (ASR_MESSAGE_STOP, ASR_MESSAGE_CLOSE):
                    break
                if msg == ASR_MESSAGE_ERROR:
                    continue
                if isinstance(msg, tuple) and msg and msg[0] == ASR_MESSAGE_COMMIT:
                    self._commit_audio(force=bool(msg[1]) if len(msg) > 1 else False)
                    continue
                if isinstance(msg, bytes):
                    logger.debug(f"ASR worker loop got audio data: {len(msg)} bytes")
                    self._process_audio(msg)
            except queue.Empty:
                continue
            except Exception as e:
                logger.error(f"{self.__class__.__name__} worker error: {e}")

    @abstractmethod
    def _process_audio(self, audio_data: bytes, mode: Optional[str] = None):
        raise NotImplementedError()

    def _open_connection(self):
        pass

    def _start_session(self):
        pass

    def _stop_session(self):
        pass

    def _commit_audio(self, force: bool = False):
        pass

    def _close_connection(self):
        pass
