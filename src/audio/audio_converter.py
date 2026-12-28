import audioop
from dataclasses import dataclass
from typing import Any


class AudioConversionError(ValueError):
    pass


def strip_wav_header(audio_bytes: bytes) -> bytes:
    if len(audio_bytes) < 44 or audio_bytes[:4] != b"RIFF" or audio_bytes[8:12] != b"WAVE":
        return audio_bytes

    index = 12
    while index + 8 <= len(audio_bytes):
        chunk_id = audio_bytes[index : index + 4]
        chunk_size = int.from_bytes(audio_bytes[index + 4 : index + 8], "little")
        data_start = index + 8
        if chunk_id == b"data":
            return audio_bytes[data_start : data_start + chunk_size]
        index = data_start + chunk_size + (chunk_size % 2)
    return audio_bytes[44:]


@dataclass(frozen=True)
class AudioFormat:
    kind: str
    sample_rate: int
    sample_width: int = 2
    channels: int = 1

    def label(self) -> str:
        return f"{self.kind}@{self.sample_rate}Hz/{self.channels}ch"


_PCM_ALIASES = {"pcm", "pcm16", "audio/pcm", "audio/pcm16", "linear16", "audio/l16", "s16le"}
_PCMU_ALIASES = {"pcmu", "audio/pcmu", "mulaw", "mu-law", "ulaw", "audio/mulaw", "g711_ulaw", "g711u"}
_PCMA_ALIASES = {"pcma", "audio/pcma", "alaw", "a-law", "audio/alaw", "g711_alaw", "g711a"}


def _canonical_kind(value: Any) -> str:
    kind = str(value or "pcm").strip().lower().replace("_", "-")
    normalized = kind.replace("-", "")
    if kind in _PCM_ALIASES or normalized in {"pcm", "pcm16", "audiopcm", "audiopcm16", "linear16", "audiol16", "s16le"}:
        return "pcm"
    if kind in _PCMU_ALIASES or normalized in {"pcmu", "audiopcmu", "mulaw", "ulaw", "audiomulaw", "g711ulaw", "g711u"}:
        return "pcmu"
    if kind in _PCMA_ALIASES or normalized in {"pcma", "audiopcma", "alaw", "audioalaw", "g711alaw", "g711a"}:
        return "pcma"
    return kind


def normalize_realtime_audio_format(value: Any, *, default_rate: int | None = None) -> AudioFormat:
    if isinstance(value, dict):
        kind = _canonical_kind(value.get("type") or value.get("format") or value.get("audio_format"))
        rate_value = value.get("rate") or value.get("sample_rate") or default_rate
        channels_value = value.get("channels") or 1
    else:
        kind = _canonical_kind(value)
        rate_value = default_rate
        channels_value = 1
    if rate_value is None:
        rate_value = 8000 if kind in {"pcmu", "pcma"} else 24000
    return AudioFormat(kind=kind, sample_rate=int(rate_value), channels=int(channels_value or 1))


def normalize_service_audio_format(value: Any, *, default_rate: int = 16000) -> AudioFormat:
    config = value if isinstance(value, dict) else {}
    kind = _canonical_kind(
        config.get("audio_format")
        or config.get("format")
        or config.get("aformat")
        or config.get("response_format")
        or value
    )
    rate = int(config.get("sample_rate") or config.get("rate") or default_rate)
    channels = int(config.get("channels") or 1)
    return AudioFormat(kind=kind, sample_rate=rate, channels=channels)


def audio_formats_match(source: AudioFormat, target: AudioFormat) -> bool:
    return (
        source.kind == target.kind
        and source.sample_rate == target.sample_rate
        and source.sample_width == target.sample_width
        and source.channels == target.channels
    )


def convert_audio(data: bytes, source: AudioFormat, target: AudioFormat) -> bytes:
    if not data or audio_formats_match(source, target):
        return data
    if source.channels != target.channels:
        raise AudioConversionError(f"channel conversion is not supported: {source.label()} -> {target.label()}")

    pcm = _decode_to_pcm16(data, source)
    if source.sample_rate != target.sample_rate:
        pcm, _ = audioop.ratecv(
            pcm,
            source.sample_width,
            source.channels,
            source.sample_rate,
            target.sample_rate,
            None,
        )
    return _encode_from_pcm16(pcm, target)


def _decode_to_pcm16(data: bytes, source: AudioFormat) -> bytes:
    if source.kind == "pcm":
        if source.sample_width == 2:
            return data
        return audioop.lin2lin(data, source.sample_width, 2)
    if source.kind == "pcmu":
        return audioop.ulaw2lin(data, 2)
    if source.kind == "pcma":
        return audioop.alaw2lin(data, 2)
    raise AudioConversionError(f"unsupported input audio format: {source.kind}")


def _encode_from_pcm16(pcm: bytes, target: AudioFormat) -> bytes:
    if target.kind == "pcm":
        if target.sample_width == 2:
            return pcm
        return audioop.lin2lin(pcm, 2, target.sample_width)
    if target.kind == "pcmu":
        return audioop.lin2ulaw(pcm, 2)
    if target.kind == "pcma":
        return audioop.lin2alaw(pcm, 2)
    raise AudioConversionError(f"unsupported output audio format: {target.kind}")


class AudioStreamConverter:
    """Incremental audio converter that preserves resampler state across chunks."""

    def __init__(self) -> None:
        self._rate_state: Any = None
        self._format_key: tuple[AudioFormat, AudioFormat] | None = None

    def reset(self) -> None:
        self._rate_state = None
        self._format_key = None

    def convert(self, data: bytes, source: AudioFormat, target: AudioFormat) -> bytes:
        if not data or audio_formats_match(source, target):
            return data
        if source.channels != target.channels:
            raise AudioConversionError(f"channel conversion is not supported: {source.label()} -> {target.label()}")

        format_key = (source, target)
        if format_key != self._format_key:
            self._rate_state = None
            self._format_key = format_key

        pcm = _decode_to_pcm16(data, source)
        if source.sample_rate != target.sample_rate:
            pcm, self._rate_state = audioop.ratecv(
                pcm,
                source.sample_width,
                source.channels,
                source.sample_rate,
                target.sample_rate,
                self._rate_state,
            )
        return _encode_from_pcm16(pcm, target)
