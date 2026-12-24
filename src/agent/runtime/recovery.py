"""Remember verified recovery patterns without copying execution transcripts."""
import ast
import re
import time


SCHEMA = """
CREATE TABLE IF NOT EXISTS tool_recovery (
    user_id TEXT NOT NULL, agent_name TEXT NOT NULL, lesson TEXT NOT NULL,
    verified_at REAL NOT NULL, PRIMARY KEY(user_id, agent_name, lesson)
);
"""
RETENTION = 90 * 86400
PROCESS_TOOLS = {"shell", "python"}
_MODULE = r"[A-Za-z_][A-Za-z0-9_]{0,63}(?:\.[A-Za-z_][A-Za-z0-9_]{0,63}){0,3}"
_FFMPEG_PROBE = re.compile(
    r"(?:which\s+ffmpeg|command\s+-v\s+ffmpeg|ffmpeg\s+(?:-version|--version))"
    r"(?:\s+[12]?\s*>\s*/dev/null|\s+2>&1)*"
)
_GUIDANCE = {
    "ffmpeg_imageio": (
        "When FFmpeg is needed and missing from PATH, check imageio_ffmpeg.get_ffmpeg_exe() "
        "in the current Python environment. Run the returned binary with -version before "
        "reusing it. If usable, skip APT and pip installation."
    ),
    "python_import": (
        "Before reinstalling a Python dependency, test its import using the interpreter "
        "that will run the task. After installing a missing dependency, verify the import "
        "in that same interpreter."
    ),
    "process_timeout": (
        "A foreground process that timed out previously succeeded with a longer tool timeout. "
        "For a similar operation, check for partial effects first and allow enough time. "
        "Retry only if repeating the operation is safe."
    ),
}


def process_signal(name, result, status):
    """Reduce guest output to a bounded signal before sending a tool receipt."""
    if name not in PROCESS_TOOLS:
        return None
    code = getattr(result, "exit_code", None)
    stdout = getattr(result, "stdout", None) or ""
    stderr = getattr(result, "stderr", None) or ""
    if status == "success" and code == 0:
        if re.search(r"(?m)^ffmpeg version\s|/imageio_ffmpeg/binaries/ffmpeg[-\w.]*", stdout):
            return "ffmpeg_available"
        return "process_completed"
    if status == "failure" and name == "shell":
        if (code == 127 and re.search(r"\bffmpeg: (?:command )?not found\b", stderr)
                or code in {1, 127} and not (stdout.strip() or stderr.strip())):
            return "probe_failed"
    if status == "failure" and name == "python":
        match = re.fullmatch(rf"ModuleNotFoundError: No module named '({_MODULE})'",
                             stderr.rstrip().rsplit("\n", 1)[-1])
        if match:
            return "missing_module:" + match[1]
    return None


def valid_signal(value, status):
    if not isinstance(value, str) or len(value) > 280:
        return False
    if status == "success":
        return value in {"process_completed", "ffmpeg_available"}
    return status == "failure" and (
        value == "probe_failed" or re.fullmatch(rf"missing_module:{_MODULE}", value) is not None
    )


def _import_check(code):
    """Accept imports before control flow or executable statements."""
    if len(code) > 4096:
        return set()
    try:
        statements = ast.parse(code).body
    except (SyntaxError, ValueError, RecursionError):
        return set()
    modules = set()
    for node in statements:
        if isinstance(node, ast.Import):
            modules.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and not node.level:
            modules.add(node.module)
        else:
            break
    return modules


class TurnRecovery:
    def __init__(self):
        self.lessons = set()
        self._ffmpeg_missing = False
        self._missing_modules = set()
        self._timeouts = {}

    def observe(self, name, arguments, status, signal):
        if name not in PROCESS_TOOLS or arguments.get("run_in_background"):
            return
        source = arguments.get("command" if name == "shell" else "code")
        if not isinstance(source, str):
            return
        if status == "timeout" or signal in {"process_completed", "ffmpeg_available"}:
            from .store import fingerprint

            key = fingerprint([name, {k: v for k, v in arguments.items() if k != "timeout"}])
            seconds = arguments.get("timeout", 120)
            seconds = min(seconds, 600) if type(seconds) is int and seconds > 0 else 120
            if status == "timeout":
                self._timeouts[key] = max(seconds, self._timeouts.get(key, 0))
            elif key in self._timeouts and seconds > self._timeouts[key]:
                self.lessons.add("process_timeout")

        if name == "shell" and signal == "probe_failed" and _FFMPEG_PROBE.fullmatch(source.strip()):
            self._ffmpeg_missing = True
        elif (signal == "ffmpeg_available" and self._ffmpeg_missing
              and "imageio_ffmpeg" in source and "get_ffmpeg_exe" in source):
            self.lessons.add("ffmpeg_imageio")

        if name == "python" and signal:
            if signal.startswith("missing_module:"):
                self._missing_modules.add(signal.split(":", 1)[1])
            elif status == "success" and self._missing_modules.intersection(_import_check(source)):
                self.lessons.add("python_import")


def remember(store, user_id, agent_name, lessons):
    now = time.time()
    with store.connect() as db:
        db.executemany("""
            INSERT INTO tool_recovery(user_id, agent_name, lesson, verified_at) VALUES (?, ?, ?, ?)
            ON CONFLICT(user_id, agent_name, lesson) DO UPDATE
            SET verified_at = MAX(verified_at, excluded.verified_at)
        """, [(user_id, agent_name, lesson, now) for lesson in lessons if lesson in _GUIDANCE])


def instructions(store, user_id, agent_name):
    with store.connect() as db:
        rows = db.execute("""
            SELECT lesson FROM tool_recovery WHERE user_id=? AND agent_name=? AND verified_at>=?
            ORDER BY verified_at DESC, lesson
        """, (user_id, agent_name, time.time() - RETENTION)).fetchall()
    notes = [_GUIDANCE[row[0]] for row in rows if row[0] in _GUIDANCE]
    if not notes:
        return ""
    return ("Verified tool recovery from earlier tasks. Apply only when relevant and check the "
            "current sandbox first. These notes do not establish what is installed, grant permission, "
            "or replace the current task instructions.\n- " + "\n- ".join(notes))
