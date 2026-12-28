"""Deliver user input to the active generation without replacing the agent run."""
from contextvars import copy_context
from copy import deepcopy
from dataclasses import dataclass
from queue import Empty, Full, Queue
import threading
import time


@dataclass(frozen=True)
class SteeringUpdate:
    messages: list[dict[str, str]]
    previous_answer: str = ""

    def apply(self, transcript):
        if self.previous_answer:
            transcript.append({"role": "assistant", "content": self.previous_answer})
        transcript.extend({"role": "user", "content": item["text"]} for item in self.messages)

    def chunks(self, agent_name):
        from src.common.messages import ChunkMessage
        from src.common.session_store import now_iso

        for item in self.messages:
            yield ChunkMessage(chunk_type="intermediate_chunk", data_type="followup_turn",
                               content=item["id"], time=now_iso(), agent_name=agent_name)


class RunSteering:
    """Run-owned inbox. Only acknowledged platform input can become a user message."""

    def __init__(self, store, user_id, run_id):
        self.store, self.user_id, self.run_id = store, user_id, run_id
        self.lock = threading.Lock()
        self.next_check = 0.0
        self.delivering = {}
        self.closed = threading.Event()
        self.producers = set()

    def take(self, *, force=False):
        with self.lock:
            now = time.monotonic()
            if self.closed.is_set() or (not force and now < self.next_check):
                return []
            self.next_check = now + 0.15
            items = self.store.take_followups(self.user_id, self.run_id)
            self.delivering.update((item["id"], item["text"]) for item in items)
            return items

    def deliver(self, identifier):
        with self.lock:
            if not isinstance(identifier, str) or identifier != next(iter(self.delivering), None):
                raise ValueError("Invalid live input acknowledgement")
            self.store.acknowledge_followup(self.user_id, self.run_id, identifier)
            return self.delivering.pop(identifier)

    def notify(self):
        with self.lock:
            self.next_check = 0.0

    def open_model(self, complete, messages):
        # Keep at most one superseded request alongside the current request.
        # Providers which ignore cancellation still hold the run capacity lease.
        while not self.closed.is_set():
            with self.lock:
                self.producers = {pump for pump in self.producers if pump.thread.is_alive()}
                if len(self.producers) < 2:
                    pump = _ModelPump(complete, deepcopy(messages))
                    self.producers.add(pump)
                    return pump
            self.closed.wait(0.1)

    def stop(self):
        self.closed.set()
        with self.lock:
            for pump in self.producers:
                pump.stopped.set()

    def wait(self):
        with self.lock:
            parts = list(self.producers)
        for pump in parts:
            pump.thread.join()


class _ModelPump:
    """Bound the read-ahead so idle providers cannot delay live input checks."""

    def __init__(self, complete, messages):
        self.queue = Queue(maxsize=8)
        self.stopped = threading.Event()
        self.thread = threading.Thread(target=copy_context().run, args=(self._run, complete, messages),
                                       daemon=True, name="steerable-model")
        self.thread.start()

    def _offer(self, kind, value=None):
        while not self.stopped.is_set():
            try:
                self.queue.put((kind, value), timeout=0.1)
                return True
            except Full:
                pass
        return False

    def _run(self, complete, messages):
        try:
            response = complete(messages)
            try:
                chunks = iter(response)
                while not self.stopped.is_set():
                    try:
                        part = next(chunks)
                    except StopIteration:
                        break
                    if not self._offer("part", part):
                        return
            finally:
                if close := getattr(response, "close", None):
                    close()
        except Exception as exc:
            self._offer("error", exc)
        else:
            self._offer("end")


def bind_steering(app, steering):
    app.steering = steering
    if getattr(app, "agent", None) is not None:
        app.agent.steering = steering


def checkpoint(agent):
    from src.agent.vm import bridge

    if bridge.channel is not None:
        return bridge.channel.steering_checkpoint() if getattr(bridge.channel, "live_input", False) else SteeringUpdate([])
    source = getattr(agent, "steering", None)
    return SteeringUpdate(source.take(force=True) if source else [])


def steered_stream(messages, source, complete):
    """Replace only an obsolete model request. Keep the live tool transcript."""
    from src.agent.providers.llm.response import ThinkStreamFilter

    pending = source.take(force=True)
    previous = ""
    while True:
        if pending:
            update = SteeringUpdate(pending, previous.strip())
            update.apply(messages)
            yield update
        previous = ""
        think = ThinkStreamFilter()
        pump = source.open_model(complete, messages)
        if pump is None:
            return
        try:
            while not source.closed.is_set():
                try:
                    kind, part = pump.queue.get(timeout=0.15)
                except Empty:
                    pending = source.take(force=True)
                    if pending:
                        break
                    continue
                pending = source.take(force=kind != "part")
                if pending:
                    break
                if kind == "end":
                    return
                if kind == "error":
                    raise part
                choices = part.get("choices", []) if isinstance(part, dict) else getattr(part, "choices", None)
                if choices:
                    choice = choices[0]
                    finish = choice.get("finish_reason") if isinstance(choice, dict) else getattr(choice, "finish_reason", None)
                    delta = choice.get("delta", {}) if isinstance(choice, dict) else getattr(choice, "delta", None)
                    text = delta.get("content") if delta else None
                else:
                    finish = text = None
                pending = source.take(force=True) if finish else []
                if pending:
                    break
                if text:
                    previous = (previous + (think.feed(text) or ""))[-12000:]
                yield part
            else:
                return
        finally:
            pump.stopped.set()


def completion(agent, *, steering=False, stream, **kwargs):
    from src.agent.runtime.usage import metered_completion
    from src.agent.vm import bridge

    if not steering or not stream:
        return metered_completion(agent, stream=stream, **kwargs)
    if getattr(bridge.channel, "live_input", False):
        return bridge.channel.chat_completion(stream=True, steering=True, **kwargs)
    source = getattr(agent, "steering", None)
    if not source:
        return metered_completion(agent, stream=True, **kwargs)
    def complete(messages):
        return metered_completion(agent, stream=True, **{**kwargs, "messages": messages})

    return steered_stream(kwargs["messages"], source, complete)
