from src.audio.audio_converter import AudioFormat, AudioStreamConverter, convert_audio


def test_stream_converter_preserves_resampler_state_across_pcmu_chunks() -> None:
    source = AudioFormat(kind="pcmu", sample_rate=8000)
    target = AudioFormat(kind="pcm", sample_rate=16000)
    chunks = [b"\xff" * 160 for _ in range(100)]

    stateless_total = sum(len(convert_audio(chunk, source, target)) for chunk in chunks)
    stream_converter = AudioStreamConverter()
    streaming_total = sum(len(stream_converter.convert(chunk, source, target)) for chunk in chunks)

    assert stateless_total == 63800
    assert streaming_total == 63998
