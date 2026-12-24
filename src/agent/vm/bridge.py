"""Session-local RPC adapter. Installed only by the single-run guest entry point."""
from threading import RLock

from .wire import encode, read


class Bridge:
    def __init__(self, reader, writer):
        self.reader, self.writer = reader, writer
        self.lock = RLock()
        self.tools = None
        self.files = None

    def send(self, obj):
        with self.lock:
            self.writer.write(encode(obj))
            self.writer.flush()

    def request(self, operation, **arguments):
        with self.lock:
            self.send({"type": operation, **arguments})
            result = read(self.reader)
            if result.get("type") != "reply" or not result.get("ok"):
                raise PermissionError(result.get("message") or "Platform rejected this operation")
            return result.get("value")

    def chat_completion(self, *, stream, **kwargs):
        from src.agent.providers.llm.response import ProviderResponse

        def chunks():
            terminal = None
            with self.lock:
                self.send({"type": "model", "stream": stream, "arguments": kwargs})
                while True:
                    frame = read(self.reader)
                    if frame.get("type") == "end":
                        if frame.get("error"):
                            raise RuntimeError("Model request was not completed")
                        break
                    if frame.get("type") != "delta":
                        raise ValueError("Unexpected model response")
                    item = ProviderResponse.from_payload(frame["value"])
                    # LoopAgent may call a tool synchronously on the final
                    # delta. Drain the model channel before yielding it.
                    if terminal is not None:
                        if item.choices:
                            raise ValueError("Unexpected data after final delta")
                    elif item.choices and item.choices[0].finish_reason:
                        terminal = item
                    else:
                        yield item
            if terminal is not None:
                yield terminal
        if stream:
            return chunks()
        items = list(chunks())
        if len(items) != 1:
            raise ValueError("Missing model response")
        return items[0]


channel: Bridge | None = None
