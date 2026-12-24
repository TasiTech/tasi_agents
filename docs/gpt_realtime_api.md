# GPT Realtime WebSocket API

[English](gpt_realtime_api_en.md) | [中文](gpt_realtime_api.md) | [返回首页](../README.md)

本文档说明 TASI Agents 新增的 GPT Realtime WebSocket 兼容接口。该接口参考 OpenAI Realtime WebSocket 的事件模型实现，用 TASI Agents 中的 `agent_name` 承接 OpenAI 协议里的 `model` 参数。

## Endpoint

兼容 OpenAI 风格路径：

```text
WebSocket /v1/realtime?model=<agent_name>
```

项目内部路径：

```text
WebSocket /chat/gpt_realtime?model=<agent_name>
```

本地默认地址：

```text
ws://127.0.0.1:10706/v1/realtime?model=root_agent
```

## Query Parameters

| 参数 | 类型 | 必填 | 默认值 | 说明 |
| --- | --- | --- | --- | --- |
| `model` | `string` | 否 | `loop_agent` | 映射到 TASI Agents 的 `agent_name`。例如 `root_agent`、`rag_agent` 或用户自定义 agent。 |
| `user_id` | `string` | 否 | `111111` | TASI 用户 ID，用于隔离 workspace、agent 配置和历史。 |
| `session_id` | `string` | 否 | 自动生成 | TASI 会话 ID，同时作为 Realtime session id。 |

## Supported Client Events

当前实现覆盖文本对话的主要 Realtime 事件流，并提供音频输入/输出的基础适配。`model` 始终映射为 TASI Agents 的 `agent_name`。

| Client event | 支持情况 | 说明 |
| --- | --- | --- |
| `session.update` | 支持 | 更新 session 配置。`session.model` 会重新加载对应 agent；`output_modalities` 支持 `text`、`audio`；`audio.input.format`、`audio.output.format`、`audio.output.voice` 会保存到 session；`audio.input.turn_detection.type=server_vad/semantic_vad` 会启用服务端 VAD 自动提交。 |
| `conversation.item.create` | 支持 | 添加用户消息。文本内容读取 `content[].type=input_text/text` 的 `text` 字段；音频内容读取 `content[].type=input_audio/audio` 的 `audio` 或 `data` 字段。 |
| `response.create` | 支持 | 触发 agent 生成回复。文本输出按 Realtime `response.*` 事件流返回。 |
| `response.cancel` | 支持 | 标记当前响应取消。 |
| `input_audio_buffer.append` | 支持 | 追加 Base64 音频 bytes。 |
| `input_audio_buffer.commit` | 支持 | 提交音频给 ASR，等待最终文本后再响应，并返回 `conversation.item.input_audio_transcription.completed`。 |
| `input_audio_buffer.clear` | 支持 | 清空当前音频缓冲。 |

未支持的事件会返回 `error` 事件。当前未桥接 OpenAI Realtime tools/function calling；`session.update.tools` 会被忽略，`conversation.item.truncate` 等未列出的客户端事件不支持。

## Server Events

常见服务端事件如下：

| Server event | 触发条件 |
| --- | --- |
| `session.created` | WebSocket 连接建立后立即发送。 |
| `session.updated` | 收到合法 `session.update` 后发送。 |
| `conversation.item.added` / `conversation.item.done` | 收到 `conversation.item.create` 后发送。 |
| `input_audio_buffer.speech_started` / `input_audio_buffer.speech_stopped` | 启用 `server_vad` 或 `semantic_vad` 后，根据音频流粗略检测起止点。 |
| `input_audio_buffer.committed` | 收到 `input_audio_buffer.commit`，或 VAD 判断说话结束后自动提交。 |
| `conversation.item.input_audio_transcription.completed` | ASR 返回最终文本后发送。 |
| `response.created` | 开始生成 agent 响应。 |
| `response.output_text.delta` / `response.output_text.done` | `output_modalities` 包含 `text` 时发送文本增量和完成事件。 |
| `response.output_audio_transcript.delta` / `response.output_audio_transcript.done` | `output_modalities` 包含 `audio` 时发送音频对应的文本转写增量和完成事件，便于 tau2 等客户端记录 assistant transcript。 |
| `response.output_audio.delta` / `response.output_audio.done` | `output_modalities` 包含 `audio` 时发送 TTS 音频增量和完成事件。即使 TTS 失败，也会发送 `response.output_audio.done` 结束当前音频段。 |
| `response.output_item.added` / `response.output_item.done` | assistant message item 开始和结束。 |
| `response.done` | 当前响应完成、失败或取消。 |
| `rate_limits.updated` | 当前响应完成后发送空数组占位，兼容 Realtime 客户端。 |
| `error` | 请求格式错误或事件不支持。 |

## Server Event Flow

连接建立后，服务端会先发送：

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

典型文本请求流程：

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

发送 session 配置：

```json
{
  "type": "session.update",
  "session": {
    "type": "realtime",
    "model": "root_agent",
    "output_modalities": ["text"],
    "instructions": "请用简洁中文回答。"
  }
}
```

发送用户消息：

```json
{
  "type": "conversation.item.create",
  "item": {
    "type": "message",
    "role": "user",
    "content": [
      {
        "type": "input_text",
        "text": "你好，请介绍一下你能做什么。"
      }
    ]
  }
}
```

触发响应：

```json
{
  "type": "response.create",
  "response": {
    "output_modalities": ["text"]
  }
}
```

服务端文本增量：

```json
{
  "type": "response.output_text.delta",
  "response_id": "resp_xxx",
  "item_id": "item_xxx",
  "output_index": 0,
  "content_index": 0,
  "delta": "你好，"
}
```

服务端完成事件：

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
            "text": "你好，我可以帮助你进行对话、检索知识库、调用工具和处理任务。"
          }
        ]
      }
    ]
  }
}
```

## Audio Notes

音频输入使用 Realtime 协议的 `input_audio_buffer.append`。`audio` 字段是 Base64 编码的原始音频 bytes，不要求 WAV 容器：

```json
{
  "type": "input_audio_buffer.append",
  "audio": "<base64 raw audio bytes>"
}
```

随后提交：

```json
{
  "type": "input_audio_buffer.commit"
}
```

也可以在 `session.update` 中启用服务端 VAD，让服务端在检测到静音结束后自动提交并触发响应：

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

当前识别的输入格式元数据包括：

| Format | 说明 |
| --- | --- |
| `{"type": "audio/pcmu"}` | G.711 μ-law，按 8kHz、1 byte/sample 估算时长和静音。 |
| `{"type": "audio/pcma"}` | G.711 A-law，按 8kHz、1 byte/sample 估算时长和静音。 |
| `{"type": "audio/pcm", "rate": 24000}` | PCM，默认按 24kHz、16-bit little-endian 估算时长。 |

当 `output_modalities` 包含 `audio` 时，服务端会尝试调用项目当前配置的 TTS 客户端，并返回：

```json
{
  "type": "response.output_audio.delta",
  "delta": "<base64 audio bytes>"
}
```

`audio.output.format` 会记录在 session 中用于协议兼容；实际输出 bytes 仍由当前 TASI `tts` 配置决定。文本协议 smoke test 不依赖 ASR/TTS；音频输入需要当前 `asr` 配置可用，音频输出需要当前 `tts` 配置可用。

## tau2 Voice 兼容测试

tau2 voice 的 OpenAI provider 默认连接官方 `wss://api.openai.com/v1/realtime`，当前 tau2 源码没有命令行参数覆盖 base URL。要用 tau2 测本地接口，需要在 tau2 的 `OpenAIRealtimeProvider` 中增加一个环境变量覆盖，例如 `TAU2_OPENAI_REALTIME_BASE_URL`，让它连接：

```text
ws://127.0.0.1:10706/v1/realtime
```

然后运行：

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

`--audio-native-model live_agent` 会映射成 `model=live_agent`，即加载 TASI 的 `live_agent`。

注意：tau2 full-duplex voice 需要 ElevenLabs 为用户模拟器生成用户侧语音；这属于 tau2 依赖，不是本接口鉴权。完整 benchmark 还依赖 tau2 的 function calling/tool 交互，当前接口未桥接 `session.update.tools` 到 tau2 function call 协议，因此更适合作为 Realtime 音频链路兼容测试。

## Test Script

启动服务：

```bash
uv run python -m src.app --host 127.0.0.1 --port 10706
```

运行测试脚本：

```bash
uv run python test/test_gpt_realtime_ws.py --model root_agent --text "你好，请简单介绍一下你自己。"
```

测试音频输出事件流：

```bash
uv run python test/test_gpt_realtime_ws.py --model live_agent --modalities audio --text "你好"
```

指定完整地址、用户和会话：

```bash
uv run python test/test_gpt_realtime_ws.py \
  --url "ws://127.0.0.1:10706/v1/realtime" \
  --model root_agent \
  --user-id default_user \
  --session-id realtime-demo \
  --text "请用三句话说明 TASI Agents 的能力。"
```

脚本会打印所有服务端事件，并在最后输出拼接后的 final text。
