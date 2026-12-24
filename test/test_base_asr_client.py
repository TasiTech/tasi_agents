import time

from src.audio.base_asr_client import BaseASRClient
from src.common.constants import AsrClientState


class DummyASRClient(BaseASRClient):
    def __init__(self):
        super().__init__({})
        self.commits = 0
        self.open_count = 0
        self.processed = []
        self.events = []

    def _open_connection(self):
        self.open_count += 1

    def _process_audio(self, audio_data: bytes, mode=None):
        self.processed.append(audio_data)
        self.events.append(("audio", audio_data))

    def _commit_audio(self, force=False):
        self.commits += 1
        self.events.append(("commit", force))


def test_asr_start_from_stop_keeps_worker_alive() -> None:
    client = DummyASRClient()
    client.state = AsrClientState.ASR_CLIENT_STATE_STOP

    client.start()

    assert client.is_running()
    assert client._worker_thread is not None
    assert client._worker_thread.is_alive()

    client.close()


def test_asr_start_from_close_reopens_connection() -> None:
    client = DummyASRClient()
    client.state = AsrClientState.ASR_CLIENT_STATE_CLOSE

    client.start()

    assert client.is_running()
    assert client.open_count == 1

    client.close()


def test_commit_audio_only_runs_while_client_is_running() -> None:
    client = DummyASRClient()

    client.commit_audio()
    assert client.commits == 0

    client.start()
    client.commit_audio()
    time.sleep(0.05)
    assert client.commits == 1

    client.recognize_stream(b"abc")
    time.sleep(0.05)
    assert client.processed == [b"abc"]

    client.close()


def test_commit_audio_is_processed_after_queued_audio() -> None:
    client = DummyASRClient()
    client.start()

    client.recognize_stream(b"first")
    client.recognize_stream(b"last")
    client.commit_audio(force=True)

    deadline = time.time() + 1.0
    while len(client.events) < 3 and time.time() < deadline:
        time.sleep(0.01)

    assert client.events == [
        ("audio", b"first"),
        ("audio", b"last"),
        ("commit", True),
    ]

    client.close()
