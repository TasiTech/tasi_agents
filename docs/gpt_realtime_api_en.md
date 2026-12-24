# GPT Realtime WebSocket API

[English](gpt_realtime_api_en.md) | [中文](gpt_realtime_api.md) | [Back to Home](../README_EN.md)

This document describes the GPT Realtime WebSocket compatibility endpoint in TASI Agents. The endpoint follows the OpenAI Realtime WebSocket event model and maps the OpenAI protocol `model` parameter to a TASI Agents `agent_name`.

## Endpoint

OpenAI-compatible path:

```text
WebSocket /v1/realtime?model=<agent_name>
```

Internal project path:

```text
WebSocket /chat/gpt_realtime?model=<agent_name>
```

Default local URL:

```text
ws://127.0.0.1:10706/v1/realtime?model=root_agent
```

## Query Parameters

| Parameter | Type | Required | Default | Description |
| --- | --- | --- | --- | --- |
| `model` | `string` | no | `loop_agent` | Maps to the TASI Agents `agent_name`, such as `root_agent`, `rag_agent`, or a user-defined agent. |
| `user_id` | `string` | no | `111111` | TASI user ID. It scopes workspaces, agent configs, and history. |
| `session_id` | `string` | no | auto-generated | TASI session ID. It is also used as the Realtime session id. |

## Supported Client Events

The current implementation covers the main text conversation flow and provides basic audio input/output adaptation. `model` always maps to a TASI Agents `agent_name`.

| Client event | Support | Description |
| --- | --- | --- |
| `session.update` | Supported | Updates session config. `session.model` reloads the mapped agent. `output_modalities` supports `text` and `audio`. `audio.input.format`, `audio.output.format`, and `audio.output.voice` are stored on the session. `audio.input.turn_detection.type=server_vad/semantic_vad` enables server-side VAD auto-commit. |
| `conversation.item.create` | Supported | Adds a user message. Text is read from `content[].type=input_text/text` and the `text` field. Audio is read from `content[].type=input_audio/audio` and the `audio` or `data` field. |
| `response.create` | Supported | Triggers agent generation. Text output is streamed as Realtime `response.*` events. |
| `response.cancel` | Supported | Marks the current response as cancelled. |
| `input_audio_buffer.append` | Supported | Appends Base64 audio bytes. |
| `input_audio_buffer.commit` | Supported | Commits buffered audio to ASR, then waits for final text before responding. Sends `conversation.item.input_audio_transcription.completed` when the final transcript is available. |
| `input_audio_buffer.clear` | Supported | Clears the current audio buffer. |

Unsupported client events return an `error` event. OpenAI Realtime tools/function calling is not bridged yet. `session.update.tools` is ignored, and unlisted client events such as `conversation.item.truncate` are unsupported.

## Server Events

Common server events:

| Server event | Trigger |
| --- | --- |
| `session.created` | Sent immediately after the WebSocket connection is accepted. |
| `session.updated` | Sent after a valid `session.update`. |
| `conversation.item.added` / `conversation.item.done` | Sent after `conversation.item.create`. |
| `input_audio_buffer.speech_started` / `input_audio_buffer.speech_stopped` | Sent when `server_vad` or `semantic_vad` is enabled and the adapter detects rough speech boundaries in the audio stream. |
| `input_audio_buffer.committed` | Sent when `input_audio_buffer.commit` is received, or automatically after VAD detects the end of speech. |
| `conversation.item.input_audio_transcription.completed` | Sent after ASR returns a final transcript. |
| `response.created` | Sent when agent response generation starts. |
| `response.output_text.delta` / `response.output_text.done` | Sent when `output_modalities` includes `text`. |
| `response.output_audio_transcript.delta` / `response.output_audio_transcript.done` | Sent when `output_modalities` includes `audio`, so clients such as tau2 can record the assistant transcript for the audio response. |
| `response.output_audio.delta` / `response.output_audio.done` | Sent when `output_modalities` includes `audio`. The server sends `response.output_audio.done` even if TTS fails, so clients can finish the current audio segment. |
| `response.output_item.added` / `response.output_item.done` | Sent when the assistant message item starts and completes. |
| `response.done` | Sent when the current response is completed, failed, or cancelled. |
| `rate_limits.updated` | Sent as an empty compatibility placeholder after each completed response. |
| `error` | Sent for malformed requests or unsupported events. |

## Server Event Flow

After a WebSocket connection is accepted, the server first sends:

```json
{
  "type": "session.created",
  "session": {
    "id": "sess_xxx",
    "type": "realtime",
    "object": "realtime.session",
    "model": "root_agent",
    "output_modalities": ["text"]
  }
}
```

Typical text request flow:

1. Client sends `session.update`
2. Server sends `session.updated`
3. Client sends `conversation.item.create`
4. Server sends `conversation.item.added` and `conversation.item.done`
5. Client sends `response.create`
6. Server sends `response.created`
7. Server streams `response.output_text.delta`
8. Server sends `response.output_text.done`
9. Server sends `response.done`
10. Server sends `rate_limits.updated`

## Text Example

Send session config:

```json
{
  "type": "session.update",
  "session": {
    "type": "realtime",
    "model": "root_agent",
    "output_modalities": ["text"],
    "instructions": "Answer concisely."
  }
}
```

Send a user message:

```json
{
  "type": "conversation.item.create",
  "item": {
    "type": "message",
    "role": "user",
    "content": [
      {
        "type": "input_text",
        "text": "Hello, what can you help me with?"
      }
    ]
  }
}
```

Trigger a response:

```json
{
  "type": "response.create",
  "response": {
    "output_modalities": ["text"]
  }
}
```

Server text delta:

```json
{
  "type": "response.output_text.delta",
  "response_id": "resp_xxx",
  "item_id": "item_xxx",
  "output_index": 0,
  "content_index": 0,
  "delta": "Hello, "
}
```

Server completion event:

```json
{
  "type": "response.done",
  "response": {
    "id": "resp_xxx",
    "object": "realtime.response",
    "status": "completed",
    "output": [
      {
        "type": "message",
        "role": "assistant",
        "content": [
          {
            "type": "output_text",
            "text": "Hello, I can help with chat, knowledge retrieval, tool use, and task workflows."
          }
        ]
      }
    ]
  }
}
```

## Audio Notes

Audio input uses the Realtime `input_audio_buffer.append` event. The `audio` field is Base64-encoded raw audio bytes; a WAV container is not required:

```json
{
  "type": "input_audio_buffer.append",
  "audio": "<base64 raw audio bytes>"
}
```

Then commit the buffer:

```json
{
  "type": "input_audio_buffer.commit"
}
```

You can also enable server-side VAD in `session.update`. The server will auto-commit and trigger a response after it detects trailing silence:

```json
{
  "type": "session.update",
  "session": {
    "output_modalities": ["audio"],
    "audio": {
      "input": {
        "format": {"type": "audio/pcmu"},
        "turn_detection": {
          "type": "server_vad",
          "silence_duration_ms": 500
        }
      },
      "output": {
        "format": {"type": "audio/pcmu"},
        "voice": "alloy"
      }
    }
  }
}
```

Recognized input format metadata:

| Format | Notes |
| --- | --- |
| `{"type": "audio/pcmu"}` | G.711 μ-law. Duration and silence are estimated as 8kHz, 1 byte/sample. |
| `{"type": "audio/pcma"}` | G.711 A-law. Duration and silence are estimated as 8kHz, 1 byte/sample. |
| `{"type": "audio/pcm", "rate": 24000}` | PCM. Duration is estimated as 24kHz, 16-bit little-endian by default. |

When `output_modalities` includes `audio`, the server tries to call the currently configured project TTS client and returns:

```json
{
  "type": "response.output_audio.delta",
  "delta": "<base64 audio bytes>"
}
```

`audio.output.format` is stored on the session for protocol compatibility. Actual output bytes are still produced by the current TASI `tts` configuration. The text smoke test does not require ASR/TTS; audio input requires a working `asr` config, and audio output requires a working `tts` config.

## tau2 Voice Compatibility

The tau2 voice OpenAI provider connects to the official `wss://api.openai.com/v1/realtime` endpoint by default, and the current tau2 source does not expose a CLI flag for overriding the base URL. To test this local endpoint with tau2, add an environment-variable override such as `TAU2_OPENAI_REALTIME_BASE_URL` in tau2's `OpenAIRealtimeProvider`, then point it to:

```text
ws://127.0.0.1:10706/v1/realtime
```

Then run:

```powershell
cd D:\public_projects\tau2-bench
$env:TAU2_OPENAI_REALTIME_BASE_URL = "ws://127.0.0.1:10706/v1/realtime"
$env:OPENAI_API_KEY = "dummy"

uv run tau2 run --domain retail `
  --audio-native `
  --audio-native-provider openai `
  --audio-native-model live_agent `
  --speech-complexity control `
  --num-tasks 1 `
  --verbose-logs
```

`--audio-native-model live_agent` maps to `model=live_agent`, which loads the TASI `live_agent`.

Note: tau2 full-duplex voice uses ElevenLabs to synthesize the simulated user's speech. That is a tau2 dependency, not authentication for this endpoint. Full benchmark scoring also depends on tau2 function calling/tool interactions. This endpoint does not yet bridge `session.update.tools` into tau2 function-call events, so it is best used as a Realtime audio transport compatibility test for now.

## Test Script

Start the service:

```bash
uv run python -m src.app --host 127.0.0.1 --port 10706
```

Run the smoke test:

```bash
uv run python test/test_gpt_realtime_ws.py --model root_agent --text "Hello, briefly introduce yourself."
```

Test the audio response event flow:

```bash
uv run python test/test_gpt_realtime_ws.py --model live_agent --modalities audio --text "Hello"
```

Use a full URL, user, and session:

```bash
uv run python test/test_gpt_realtime_ws.py \
  --url "ws://127.0.0.1:10706/v1/realtime" \
  --model root_agent \
  --user-id default_user \
  --session-id realtime-demo \
  --text "Explain TASI Agents in three short sentences."
```

The script prints every server event and then prints the assembled final text.
