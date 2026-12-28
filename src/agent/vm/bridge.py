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

    def steering_checkpoint(self):
        from src.agent.runtime.steering import SteeringUpdate

        with self.lock:
            self.send({"type": "model", "steering_checkpoint": True})
            frame = read(self.reader)
            if frame.get("type") != "delta" or not isinstance(frame.get("steering"), list):
                raise ValueError("Unexpected live input response")
            if read(self.reader).get("type") != "end":
                raise ValueError("Missing live input response barrier")
            return SteeringUpdate(frame["steering"])

    def chat_completion(self, *, stream, steering=False, **kwargs):
        from src.agent.providers.llm.response import ProviderResponse
        from src.agent.runtime.steering import SteeringUpdate

        def chunks():
            terminal = None
            with self.lock:
                request = {"type": "model", "stream": stream, "arguments": kwargs}
                if steering:
                    request["steering"] = True
                self.send(request)
                while True:
                    frame = read(self.reader)
                    if frame.get("type") == "end":
                        if frame.get("error"):
                            raise RuntimeError("Model request was not completed")
                        break
                    if frame.get("type") != "delta":
                        raise ValueError("Unexpected model response")
                    if "steering" in frame:
                        if not steering:
                            raise ValueError("Unexpected live input")
                        update = SteeringUpdate(frame["steering"], frame.get("previous_answer", ""))
                        update.apply(kwargs["messages"])
                        terminal = None
                        yield update
                        continue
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
