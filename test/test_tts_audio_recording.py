import json
import re
import wave
from datetime import timedelta
from pathlib import Path

from src.audio.audio_converter import AudioFormat
from src.audio.tts_audio_recording import (
    TtsAudioRecording,
    UserAudioRecording,
    _timestamp_ms,
    create_user_audio_recording,
)


def test_tts_audio_recording_writes_wav_files_and_chunk_timeline(tmp_path) -> None:
    audio_format = AudioFormat(kind="pcm", sample_rate=16000, channels=1)
    audio = b"\x01\x00" * 160
    recording = TtsAudioRecording(
        tmp_path,
        "resp_test",
        metadata={"responseId": "resp_test"},
    )

    recording.write_source(audio, audio_format)
    recording.write_client(audio, audio_format)
    summary = recording.close("completed")

    filename_pattern = re.compile(
        r"^\d{8}_\d{6}_\d{3}_\d{8}_\d{6}_\d{3}_assistant_resp_test_(source|client|timeline)\.(wav|jsonl)$"
    )
    assert filename_pattern.match(Path(summary["source"]).name)
    assert filename_pattern.match(Path(summary["client"]).name)
    assert filename_pattern.match(Path(summary["timeline"]).name)

    with wave.open(summary["source"], "rb") as source_wav:
        assert source_wav.getframerate() == 16000
        assert source_wav.getnchannels() == 1
        assert source_wav.getsampwidth() == 2
        assert source_wav.readframes(160) == audio

    with wave.open(summary["client"], "rb") as client_wav:
        assert client_wav.readframes(160) == audio

    events = [
        json.loads(line)
        for line in Path(summary["timeline"]).read_text(encoding="utf-8").splitlines()
    ]
    chunks = [event for event in events if event.get("event") == "audio.chunk"]

    assert [chunk["stage"] for chunk in chunks] == ["source", "client"]
    assert chunks[0]["audioMs"] == 10.0
    assert events[-1]["event"] == "recording.finished"
    assert events[-1]["reason"] == "completed"


def test_user_audio_recording_uses_user_prefix_and_millisecond_range(tmp_path) -> None:
    audio_format = AudioFormat(kind="pcm", sample_rate=16000, channels=1)
    recording = UserAudioRecording(tmp_path, "turn_3", metadata={"turnId": 3})

    recording.write_input(b"\x01\x00" * 160, audio_format)
    summary = recording.close("completed")

    assert re.match(r"^\d{8}_\d{6}_\d{3}_\d{8}_\d{6}_\d{3}_user_turn_3_input\.wav$", Path(summary["input"]).name)
    with wave.open(summary["input"], "rb") as input_wav:
        assert input_wav.getframerate() == 16000
        assert input_wav.readframes(160) == b"\x01\x00" * 160


def test_realtime_recording_dir_normalizes_legacy_sess_prefix(monkeypatch, tmp_path) -> None:
    captured = {}

    def fake_workspace_subdir(user_id, *parts, create=True):
        captured["parts"] = parts
        return tmp_path.joinpath(*parts)

    monkeypatch.setattr(
        "src.audio.tts_audio_recording.get_user_workspace_subdir",
        fake_workspace_subdir,
    )

    recording = create_user_audio_recording(
        user_id="u1",
        session_id="sess_abc123",
        turn_id="turn_1",
    )

    assert recording is not None
    assert captured["parts"] == ("recordings", "realtime", "session_abc123")
    assert recording.directory.name == "session_abc123"


def test_audio_recording_filename_uses_actual_packet_range(tmp_path) -> None:
    audio_format = AudioFormat(kind="pcm", sample_rate=8000, channels=1)
    audio = b"\x01\x00" * 160
    recording = TtsAudioRecording(tmp_path, "resp_packet")

    packet_started_at = recording._started_wall_at + timedelta(seconds=1)
    packet_ended_at = packet_started_at + timedelta(milliseconds=20)
    recording.write_source(audio, audio_format, observed_at=recording._started_at + 1.0)
    summary = recording.close("completed")

    expected_name = (
        f"{_timestamp_ms(packet_started_at)}_{_timestamp_ms(packet_ended_at)}"
        "_assistant_resp_packet_source.wav"
    )
    assert Path(summary["source"]).name == expected_name

    events = [
        json.loads(line)
        for line in Path(summary["timeline"]).read_text(encoding="utf-8").splitlines()
    ]
    assert events[1]["audioStartedAt"] == packet_started_at.isoformat(timespec="milliseconds")
    assert events[1]["audioEndedAt"] == packet_ended_at.isoformat(timespec="milliseconds")
    assert events[-1]["audioStartedAt"] == packet_started_at.isoformat(timespec="milliseconds")
    assert events[-1]["audioEndedAt"] == packet_ended_at.isoformat(timespec="milliseconds")
