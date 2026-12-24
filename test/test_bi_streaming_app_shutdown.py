from queue import Queue

from src.apps.bi_streaming_app import BiStreamingApp


class _DummyTts:
    def __init__(self) -> None:
        self.stop_called = 0

    def stop(self) -> None:
        self.stop_called += 1


class _StuckThread:
    def __init__(self) -> None:
        self.join_timeout = None

    def is_alive(self) -> bool:
        return True

    def join(self, timeout=None) -> None:
        self.join_timeout = timeout


def test_close_marks_closed_and_does_not_wait_forever_for_generate_thread() -> None:
    app = BiStreamingApp.__new__(BiStreamingApp)
    app.asr = None
    tts = _DummyTts()
    app.tts = tts
    app.generating = True
    app._closed = False
    app._close_started = False
    app.asr_text_queue = Queue()
    app.response_queue = Queue()
    app.generate_thread = _StuckThread()
    app._release_asr_client = lambda client: None
    app._release_tts_client = lambda client: None
    app.asr_text_queue.put("pending query")
    app.response_queue.put("pending response")

    app.close()

    assert app._closed is True
    assert app.generating is False
    assert tts.stop_called == 1
    assert app.generate_thread.join_timeout == 2.0
    assert app.asr_text_queue.empty()
    assert app.response_queue.empty()
