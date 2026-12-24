import json
import re
import threading
import time
import wave
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

from src.agent.tools.workspace_paths import get_user_workspace_subdir
from src.audio.audio_converter import AudioFormat, AudioStreamConverter
from src.common.session_store import normalize_session_id


_SAFE_COMPONENT_RE = re.compile(r"[^A-Za-z0-9._-]+")


def _safe_component(value: Any, fallback: str) -> str:
    cleaned = _SAFE_COMPONENT_RE.sub("_", str(value or "").strip()).strip("._-")
    return cleaned or fallback


def _timestamp_ms(value: datetime | None = None) -> str:
    timestamp = value or datetime.now()
    return timestamp.strftime("%Y%m%d_%H%M%S_") + f"{timestamp.microsecond // 1000:03d}"


def _unique_path(path: Path) -> Path:
    if not path.exists():
        return path
    stem = path.stem
    suffix = path.suffix
    for index in range(1, 1000):
        candidate = path.with_name(f"{stem}_{index}{suffix}")
        if not candidate.exists():
            return candidate
    return path.with_name(f"{stem}_{time.monotonic_ns()}{suffix}")


def _audio_duration_ms(byte_count: int, audio_format: AudioFormat) -> float:
    bytes_per_sample = 1 if audio_format.kind in {"pcmu", "pcma"} else audio_format.sample_width
    bytes_per_second = audio_format.sample_rate * audio_format.channels * bytes_per_sample
    return byte_count / bytes_per_second * 1000 if bytes_per_second > 0 else 0.0


class AudioStageRecording:
    """Record one or more audio stages and rename files with start/end timestamps."""

    def __init__(
        self,
        directory: Path,
        stem: str,
        *,
        prefix: str,
        stages: dict[str, str],
        metadata: dict[str, Any] | None = None,
    ) -> None:
        self.directory = Path(directory)
        self.directory.mkdir(parents=True, exist_ok=True)
        self.stem = _safe_component(stem, "tts")
        self.prefix = _safe_component(prefix, "audio")
        self.stage_suffixes = {stage: _safe_component(suffix, stage) for stage, suffix in stages.items()}
        self._started_wall_at = datetime.now()
        self._started_token = _timestamp_ms(self._started_wall_at)
        active_stem = f"{self._started_token}_active_{self.prefix}_{self.stem}"
        self.stage_paths = {
            stage: self.directory / f"{active_stem}_{suffix}.wav"
            for stage, suffix in self.stage_suffixes.items()
        }
        self.timeline_path = self.directory / f"{active_stem}_timeline.jsonl"
        self._lock = threading.Lock()
        self._started_at = time.monotonic()
        self._first_audio_wall_at: datetime | None = None
        self._last_audio_wall_at: datetime | None = None
        self._closed = False
        self._timeline = self.timeline_path.open("w", encoding="utf-8")
        self._stages: dict[str, dict[str, Any]] = {}
        self._write_timeline_locked(
            {
                "event": "recording.started",
                "createdAt": self._started_wall_at.isoformat(timespec="milliseconds"),
                "startedAt": self._started_wall_at.isoformat(timespec="milliseconds"),
                "metadata": dict(metadata or {}),
            }
        )

    def write_stage(
        self,
        stage: str,
        audio: bytes,
        audio_format: AudioFormat,
        *,
        observed_at: float | None = None,
    ) -> None:
        path = self.stage_paths.get(stage)
        if path is None:
            return
        self._write_audio(
            stage,
            audio,
            audio_format,
            path,
            observed_at=observed_at,
        )

    def _final_stem(self, finished_at: datetime) -> str:
        started_at = self._first_audio_wall_at or self._started_wall_at
        ended_at = self._last_audio_wall_at or finished_at
        if ended_at < started_at:
            ended_at = started_at
        return f"{_timestamp_ms(started_at)}_{_timestamp_ms(ended_at)}_{self.prefix}_{self.stem}"

    def _finalize_paths_locked(self, finished_at: datetime) -> None:
        final_stem = self._final_stem(finished_at)
        for stage, current_path in list(self.stage_paths.items()):
            suffix = self.stage_suffixes[stage]
            target_path = _unique_path(self.directory / f"{final_stem}_{suffix}.wav")
            if current_path.exists():
                current_path.replace(target_path)
            self.stage_paths[stage] = target_path
        final_timeline_path = _unique_path(self.directory / f"{final_stem}_timeline.jsonl")
        if self.timeline_path.exists():
            self.timeline_path.replace(final_timeline_path)
        self.timeline_path = final_timeline_path

    def _write_audio(
        self,
        stage: str,
        audio: bytes,
        audio_format: AudioFormat,
        path: Path,
        *,
        observed_at: float | None = None,
    ) -> None:
        if not audio:
            return
        with self._lock:
            if self._closed:
                return
            stage_state = self._stages.get(stage)
            if stage_state is None:
                pcm_format = AudioFormat(
                    kind="pcm",
                    sample_rate=audio_format.sample_rate,
                    sample_width=2,
                    channels=audio_format.channels,
                )
                writer = wave.open(str(path), "wb")
                writer.setnchannels(pcm_format.channels)
                writer.setsampwidth(pcm_format.sample_width)
                writer.setframerate(pcm_format.sample_rate)
                stage_state = {
                    "writer": writer,
                    "converter": AudioStreamConverter(),
                    "input_format": audio_format,
                    "pcm_format": pcm_format,
                    "sequence": 0,
                    "bytes": 0,
                    "audio_ms": 0.0,
                    "last_elapsed_ms": None,
                }
                self._stages[stage] = stage_state

            input_format = stage_state["input_format"]
            if (
                input_format.kind != audio_format.kind
                or input_format.sample_rate != audio_format.sample_rate
                or input_format.channels != audio_format.channels
            ):
                self._write_timeline_locked(
                    {
                        "event": "audio.format_changed",
                        "stage": stage,
                        "expected": input_format.label(),
                        "received": audio_format.label(),
                    }
                )
                return

            pcm_audio = stage_state["converter"].convert(
                audio,
                audio_format,
                stage_state["pcm_format"],
            )
            stage_state["writer"].writeframesraw(pcm_audio)
            event_time = observed_at if observed_at is not None else time.monotonic()
            elapsed_ms = (event_time - self._started_at) * 1000
            previous_elapsed_ms = stage_state["last_elapsed_ms"]
            duration_ms = _audio_duration_ms(len(audio), audio_format)
            if observed_at is not None:
                audio_started_at = self._started_wall_at + timedelta(seconds=event_time - self._started_at)
            else:
                audio_started_at = datetime.now()
            audio_ended_at = audio_started_at + timedelta(milliseconds=duration_ms)
            if self._first_audio_wall_at is None or audio_started_at < self._first_audio_wall_at:
                self._first_audio_wall_at = audio_started_at
            if self._last_audio_wall_at is None or audio_ended_at > self._last_audio_wall_at:
                self._last_audio_wall_at = audio_ended_at
            stage_state["sequence"] += 1
            stage_state["bytes"] += len(audio)
            stage_state["audio_ms"] += duration_ms
            stage_state["last_elapsed_ms"] = elapsed_ms
            first_stage_audio_started_at = stage_state.get("first_audio_started_at")
            if first_stage_audio_started_at is None or audio_started_at < first_stage_audio_started_at:
                stage_state["first_audio_started_at"] = audio_started_at
            last_stage_audio_ended_at = stage_state.get("last_audio_ended_at")
            if last_stage_audio_ended_at is None or audio_ended_at > last_stage_audio_ended_at:
                stage_state["last_audio_ended_at"] = audio_ended_at
            self._write_timeline_locked(
                {
                    "event": "audio.chunk",
                    "stage": stage,
                    "sequence": stage_state["sequence"],
                    "elapsedMs": round(elapsed_ms, 3),
                    "audioStartedAt": audio_started_at.isoformat(timespec="milliseconds"),
                    "audioEndedAt": audio_ended_at.isoformat(timespec="milliseconds"),
                    "gapMs": (
                        round(elapsed_ms - previous_elapsed_ms, 3)
                        if previous_elapsed_ms is not None
                        else None
                    ),
                    "audioMs": round(duration_ms, 3),
                    "bytes": len(audio),
                    "format": audio_format.label(),
                }
            )

    def close(self, reason: str = "completed") -> dict[str, Any]:
        with self._lock:
            if self._closed:
                return self.summary()
            self._closed = True
            finished_at = datetime.now()
            stages = {
                stage: {
                    "chunks": state["sequence"],
                    "bytes": state["bytes"],
                    "audioMs": round(state["audio_ms"], 3),
                    "audioStartedAt": (
                        state["first_audio_started_at"].isoformat(timespec="milliseconds")
                        if state.get("first_audio_started_at")
                        else None
                    ),
                    "audioEndedAt": (
                        state["last_audio_ended_at"].isoformat(timespec="milliseconds")
                        if state.get("last_audio_ended_at")
                        else None
                    ),
                }
                for stage, state in self._stages.items()
            }
            self._write_timeline_locked(
                {
                    "event": "recording.finished",
                    "reason": reason,
                    "finishedAt": finished_at.isoformat(timespec="milliseconds"),
                    "audioStartedAt": (
                        self._first_audio_wall_at.isoformat(timespec="milliseconds")
                        if self._first_audio_wall_at
                        else None
                    ),
                    "audioEndedAt": (
                        self._last_audio_wall_at.isoformat(timespec="milliseconds")
                        if self._last_audio_wall_at
                        else None
                    ),
                    "elapsedMs": round((time.monotonic() - self._started_at) * 1000, 3),
                    "stages": stages,
                }
            )
            for state in self._stages.values():
                state["writer"].close()
            self._timeline.close()
            self._finalize_paths_locked(finished_at)
            return self.summary(stages=stages)

    def summary(self, *, stages: dict[str, Any] | None = None) -> dict[str, Any]:
        if stages is None:
            stages = {
                stage: {
                    "chunks": state["sequence"],
                    "bytes": state["bytes"],
                    "audioMs": round(state["audio_ms"], 3),
                    "audioStartedAt": (
                        state["first_audio_started_at"].isoformat(timespec="milliseconds")
                        if state.get("first_audio_started_at")
                        else None
                    ),
                    "audioEndedAt": (
                        state["last_audio_ended_at"].isoformat(timespec="milliseconds")
                        if state.get("last_audio_ended_at")
                        else None
                    ),
                }
                for stage, state in self._stages.items()
            }
        return {
            **{stage: str(path) if path.exists() else "" for stage, path in self.stage_paths.items()},
            "timeline": str(self.timeline_path),
            "stages": stages,
        }

    def _write_timeline_locked(self, payload: dict[str, Any]) -> None:
        self._timeline.write(json.dumps(payload, ensure_ascii=False) + "\n")
        self._timeline.flush()


class TtsAudioRecording(AudioStageRecording):
    """Record raw TTS callbacks, successfully sent client audio, and chunk timing."""

    def __init__(
        self,
        directory: Path,
        stem: str,
        *,
        metadata: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(
            directory,
            stem,
            prefix="assistant",
            stages={"source": "source", "client": "client"},
            metadata=metadata,
        )

    @property
    def source_path(self) -> Path:
        return self.stage_paths["source"]

    @property
    def client_path(self) -> Path:
        return self.stage_paths["client"]

    def write_source(
        self,
        audio: bytes,
        audio_format: AudioFormat,
        *,
        observed_at: float | None = None,
    ) -> None:
        self.write_stage("source", audio, audio_format, observed_at=observed_at)

    def write_client(self, audio: bytes, audio_format: AudioFormat) -> None:
        self.write_stage("client", audio, audio_format)

    def summary(self, *, stages: dict[str, Any] | None = None) -> dict[str, Any]:
        return super().summary(stages=stages)


class UserAudioRecording(AudioStageRecording):
    """Record user input audio for a realtime turn."""

    def __init__(
        self,
        directory: Path,
        stem: str,
        *,
        metadata: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(
            directory,
            stem,
            prefix="user",
            stages={"input": "input"},
            metadata=metadata,
        )

    @property
    def input_path(self) -> Path:
        return self.stage_paths["input"]

    def write_input(self, audio: bytes, audio_format: AudioFormat) -> None:
        self.write_stage("input", audio, audio_format)


def _realtime_recording_dir(user_id: str, session_id: str) -> Path | None:
    return get_user_workspace_subdir(
        user_id,
        "recordings",
        "realtime",
        _safe_component(normalize_session_id(session_id), "default_session"),
        create=True,
    )


def create_tts_audio_recording(
    *,
    user_id: str,
    session_id: str,
    response_id: str,
    metadata: dict[str, Any] | None = None,
) -> TtsAudioRecording | None:
    directory = _realtime_recording_dir(user_id, session_id)
    if directory is None:
        return None
    stem = _safe_component(response_id, "response")
    return TtsAudioRecording(directory, stem, metadata=metadata)


def create_user_audio_recording(
    *,
    user_id: str,
    session_id: str,
    turn_id: str,
    metadata: dict[str, Any] | None = None,
) -> UserAudioRecording | None:
    directory = _realtime_recording_dir(user_id, session_id)
    if directory is None:
        return None
    stem = _safe_component(turn_id, "turn")
    return UserAudioRecording(directory, stem, metadata=metadata)
