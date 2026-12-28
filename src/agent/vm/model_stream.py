"""Receive guest output while streaming model data over a single VM connection."""

from contextvars import copy_context
import logging
import selectors
import socket
import ssl
import threading

from . import wire


_LOG = logging.getLogger(__name__)
_BLOCK = 32 * 1024


class ModelRequestFailed(RuntimeError):
    def __init__(self):
        super().__init__("Virtual machine model request failed")


class TurnStream:
    """Keep all VM socket I/O on the calling thread, including for TLS.

    A per-call producer writes encoded deltas into a bounded local socket pair.
    The VM thread drains both sockets, including while the provider is waiting
    for another token. EOF from a successful producer is the model end barrier.
    """

    def __init__(self, channel, reader, closed):
        self.channel = channel
        self.reader = reader
        self.closed = closed
        self.more_buffered = False
        self._source = None
        self._selector = None
        self._complete = False
        self._auxiliary = False

    def close(self):
        if self._selector is not None:
            self._selector.close()
            self._selector = None
        if self._source is not None:
            self._source.close()
            self._source = None

    def start(self, model, frame):
        self._source, sink = socket.socketpair()
        self._complete = False
        try:
            args = frame.get("arguments")
            self._auxiliary = frame.get("stream") is False and isinstance(args, dict) and args.get("auxiliary") is True
            self._selector = selectors.DefaultSelector()
            self._selector.register(self.channel, selectors.EVENT_READ)
            self._selector.register(self._source, selectors.EVENT_READ)
            context = copy_context()

            def produce():
                with sink:
                    try:
                        model(frame, lambda item: sink.sendall(wire.encode(item)))
                        self._complete = True
                    except Exception as exc:
                        if not self.closed.is_set():
                            _LOG.warning("VM model stream failed (%s)", type(exc).__name__)

            thread = threading.Thread(target=context.run, args=(produce,), daemon=True, name="vm-model")
            thread.start()
            return thread
        except BaseException:
            sink.close()
            self.close()
            raise

    def _wait(self):
        while self._source is not None and not self.closed.is_set():
            # SSL can already hold decrypted records even when the fd is idle.
            pending = isinstance(self.channel, ssl.SSLSocket) and self.channel.pending()
            ready = self._selector.select(0 if pending else self.channel.gettimeout())
            if pending or any(key.fileobj is self.channel for key, _ in ready):
                return
            if not ready:
                raise TimeoutError("VM stream idle")
            block = self._source.recv(_BLOCK)
            if block:
                self.channel.sendall(block)
            else:
                self.close()
                if not self._complete and not self._auxiliary:
                    raise ModelRequestFailed()
                end = {"type": "end"} if self._complete else {"type": "end", "error": True}
                self.channel.sendall(wire.encode(end))

    def __iter__(self):
        # read1 consumes only what is available. A buffered readline can hide
        # further frames from the selector or wait for an incomplete line.
        pending = bytearray()
        while not self.closed.is_set():
            self._wait()
            if self.closed.is_set():
                return
            block = self.reader.read1(_BLOCK)
            if not block:
                raise EOFError("VM channel closed")
            start = 0
            last = block.rfind(b"\n")
            while start < len(block):
                end = block.find(b"\n", start)
                if end == -1:
                    pending.extend(block[start:])
                    if len(pending) >= wire.MAX_LINE:
                        raise ValueError("VM message exceeds size limit")
                    break
                pending.extend(block[start:end + 1])
                frame = wire.decode(pending)
                pending.clear()
                start = end + 1
                if self._source is not None and frame["type"] not in ("chunk", "tick", "error"):
                    raise ValueError("Unexpected VM operation during model streaming")
                self.more_buffered = end < last
                yield frame
