"""Dedicated Docker controller acceptance test, no application imports or network.

Inside a disposable Python 3.12 container with only the test controller socket
mounted, feed this file to: python -I -B - --dedicated-test [--models]
The two test volumes are retained. Never target a production controller.
"""
import argparse
import base64
from contextlib import ExitStack, contextmanager
import hashlib
import json
import socket
import time
import uuid


SOCKET = "/run/tasi-execution/kata-v1.sock"
USERS = ("docker-smoke-a", "docker-smoke-b")
MAX_LINE = 8 * 1024 * 1024
FILE = "report.txt"


def check(condition, message):
    if not condition:
        raise RuntimeError(message)


def send(sock, **message):
    sock.sendall(json.dumps(message, separators=(",", ":")).encode() + b"\n")


def receive(reader, deadline):
    while time.monotonic() < deadline:
        line = reader.readline(MAX_LINE + 1)
        check(len(line) <= MAX_LINE and line.endswith(b"\n"), "Controller disconnected or sent an invalid frame")
        row = json.loads(line)
        if row["type"] == "error":
            raise RuntimeError("Controller error: " + str(row.get("code", "unknown"))[:48])
        if row["type"] != "tick":
            return row
    raise TimeoutError("Controller did not progress before the deadline")


@contextmanager
def channel(**message):
    with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as sock:
        sock.settimeout(60)
        sock.connect(SOCKET)
        with sock.makefile("rb") as reader:
            send(sock, **message)
            yield sock, reader


def admin(operation, **params):
    with channel(type=operation, **params) as (_, reader):
        response = receive(reader, time.monotonic() + 60)
        check(response["type"] == "result", "Controller administration failed")
        return response["result"]


def inventory():
    result = admin("instances")
    check(result.get("isolation_ready") is True, "Kata isolation is unavailable")
    check(result["limits"]["max_vms"] >= 2 and result["limits"]["max_sessions"] >= 2,
          "Need two containers and two simultaneous sessions per user")
    check("docker" in result.get("runtimes", ["docker"]), "Docker execution is not enabled")
    rows = result["instances"]
    check(all(item["user_id"] in USERS for item in rows), "Not an isolated test controller")
    by_user = {item["user_id"]: item for item in rows}
    check(len(rows) == len(by_user), "A user has more than one instance")
    return by_user


class Turn:
    def __init__(self, user, session, content=None, kind="WorkflowAgent"):
        self.user, self.session, self.kind = user, session, kind
        self.run_id = uuid.uuid4().hex
        self.tool = "read_file" if content is None else "write_file"
        self.args = {"path": FILE}
        if content is not None:
            self.args["content"] = content
        self.calls = 0

    def open(self, stack):
        config = {"agent_class": self.kind, "name": "analyst", "tools": [self.tool], "args": {}, "skills": []}
        if self.kind == "WorkflowAgent":
            config["workflow"] = {"start": "check", "nodes": {
                "check": {"type": "tool", "tool": self.tool, "args": self.args, "return_content": True,
                          "next": "answer"},
                "answer": {"type": "answer", "content": "Report ready"},
            }}
        self.sock, self.reader = stack.enter_context(channel(
            type="run", user_id=self.user, session_id=self.session, run_id=self.run_id,
            config=config, args={}, query="Check the report", images=[], history=[], skills={},
        ))

    def ready(self):
        first = receive(self.reader, time.monotonic() + 180)
        check(first["type"] == "inputs", "Worker did not request inputs")

    def model(self):
        check(self.kind in ("LiveAgent", "LoopAgent") and self.calls < 12, "Unexpected model request")
        self.calls += 1
        if self.calls == 1:
            delta = {"tool_calls": [{"id": "save", "type": "function", "index": 0,
                                     "function": {"name": self.tool, "arguments": json.dumps(self.args)}}]}
            reason = "tool_calls"
        else:
            delta, reason = {"content": "Report ready"}, "stop"
        send(self.sock, type="delta", value={"choices": [
            {"delta": delta, "message": delta, "finish_reason": reason}]})
        send(self.sock, type="end")

    def finish(self):
        done = reviewed = artifact = False
        chunks = []
        deadline = time.monotonic() + 120
        while True:
            row = receive(self.reader, deadline)
            op = row["type"]
            if op == "released":
                check(done and reviewed, "Session released without successful reviewed work")
                break
            check(not done, "Unexpected frame after completion")
            if op == "model":
                self.model()
            elif op == "review":
                args = dict(row["arguments"])
                check(args.pop("user_id", self.user) == self.user
                      and args.pop("session_id", self.session) == self.session, "Unexpected tool identity")
                check(not reviewed and row["name"] == self.tool and args == self.args,
                      "Unexpected tool or tool arguments")
                send(self.sock, type="reply", ok=True, value=None)
                reviewed = True
            elif op == "chunk":
                chunks.append(json.dumps(row["value"], ensure_ascii=False))
            elif op == "artifact":
                check(not artifact and self.tool == "write_file" and row["relative_path"] == FILE,
                      "Unexpected output file")
                data = self.args["content"].encode()
                check(row["offset"] == 0 and row["size"] == len(data)
                      and row["sha256"] == hashlib.sha256(data).hexdigest()
                      and base64.b64decode(row["data"], validate=True) == data, "Artifact integrity failure")
                artifact = True
            elif op == "done":
                done = True
            else:
                raise RuntimeError("Unexpected worker operation")
        text = "".join(chunks)
        check(artifact == (self.tool == "write_file"), "Missing or unexpected artifact")
        check("Report ready" in text and (self.kind == "WorkflowAgent" or self.calls >= 2),
              "Missing expected Agent completion")
        return text


def execute(turns, *, simultaneous=False):
    with ExitStack() as stack:
        for turn in turns:
            turn.open(stack)
        for turn in turns:
            turn.ready()
        # Workers wait here. Do not restore files or release the barrier until
        # every independent worker actually reported readiness.
        if simultaneous:
            rows = inventory()
            check(set(rows) == set(USERS) and len({r["vm_id"] for r in rows.values()}) == 2,
                  "Expected one distinct container per test user")
            for user, row in rows.items():
                expected = {(t.session, t.run_id) for t in turns if t.user == user}
                active = {(j["session_id"], j["run_id"]) for j in row["sessions"] if j["status"] == "running"}
                check(active == expected and row["active_sessions"] == len(expected), "Concurrency mismatch")
        for turn in turns:
            send(turn.sock, type="end")
        return [turn.finish() for turn in turns]


def smoke(models=False):
    initial = inventory()
    check(all(row["status"] == "stopped" and not row["sessions"] for row in initial.values()),
          "Test controller is not idle")
    a, b = USERS
    prefix = uuid.uuid4().hex[:12]
    sessions = [(a, prefix + "-one"), (a, prefix + "-two"), (b, prefix + "-one")]
    tokens = [uuid.uuid4().hex for _ in sessions]

    def verify(index):
        text, = execute([Turn(*sessions[index])])
        check([token in text for token in tokens] == [i == index for i in range(3)],
              "Missing or cross-session content")

    try:
        execute([Turn(*session, token) for session, token in zip(sessions, tokens)], simultaneous=True)
        warm = inventory()
        check(all(not row["sessions"] for row in warm.values()), "Worker reservation not released")
        print("PASS  Two users, three live sessions, reviewed writes and artifact digests", flush=True)
        for index in range(3):
            verify(index)
        reused = inventory()
        for user in USERS:
            check(all(reused[user][k] == warm[user][k] for k in ("generation", "vm_id")),
                  "Unexpected container recreation during reuse")
        print("PASS  Warm reuse and distinct files at identical paths", flush=True)
        check(admin("stop", user_id=a) and inventory()[a]["status"] == "stopped", "Stop not confirmed")
        verify(0)
        restarted = inventory()
        check(restarted[a]["vm_id"] == warm[a]["vm_id"] and restarted[a]["generation"] > warm[a]["generation"],
              "Cold restart did not preserve the logical instance")
        check(restarted[b]["generation"] == warm[b]["generation"] and restarted[b]["status"] == "running",
              "Another user's container was interrupted")
        print("PASS  Cold restart and persistent session data without file restoration", flush=True)
        if models:
            for agent in ("LoopAgent", "LiveAgent"):
                execute([Turn(a, prefix + "-" + agent, uuid.uuid4().hex, agent)])
                print("PASS ", agent, "offline model and reviewed tool call", flush=True)
    finally:
        for user, row in inventory().items():
            if row["status"] == "running" and not row["sessions"]:
                check(admin("stop", user_id=user), "Failed to stop test container")
    check(all(row["status"] == "stopped" and not row["sessions"] for row in inventory().values()),
          "Test containers remain active")
    print("PASS  Test containers stopped, test volumes retained", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dedicated-test", action="store_true", required=True,
                        help="Confirm the mounted controller belongs to a disposable isolated test deployment")
    parser.add_argument("--models", action="store_true", help="Exercise Loop and Live with scripted model responses")
    smoke(parser.parse_args().models)
