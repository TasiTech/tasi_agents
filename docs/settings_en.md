# Settings Page Configuration Guide

[Back to Home](../README_EN.md) | [English](settings_en.md) | [中文](settings.md)

This guide explains how the WebUI Settings page maps UI fields to runtime configuration. For the complete low-level `config.yaml` reference, see [Configuration Guide](config_en.md).

---

## 1. Save Scope and Permissions

The Settings page covers these runtime configuration sections.

```text
workspace, log, database, asr, tts, llms, default_llm, memory, cron,
knowledge_base, document, channels, theme, webui, embedding, rerank,
image, live_models, default_live_model, brand
```

Save rules:

- Admin users can see and edit shared configuration tabs such as Service, Models, Knowledge Base, Document Parsing, and Users.
- Regular users only see Profile, Channels, Theme, and Brand.
- Channels and Theme are saved per user. Admins manage shared settings.
- Profile and Users use user-management APIs and do not write to `config.yaml`.
- Credential fields accept new values. Leave a field empty to keep its stored value, or select **Clear** to remove it.

The project `config/config.yaml` provides base settings. See the [Configuration Guide](config_en.md) for the load order.

`.env` provides deployment defaults. Manage service startup, sign-in and access, schedule defaults, and model connection options through deployment and server configuration. Office preview is under Document Parsing. Secrets and request objects that can contain credentials show their configured status.

Save each form with the button in its top right corner. Service startup preferences and database connection changes apply at restart. Stop the existing deployment before applying a different deployment name. The initial administrator form in Users applies when initializing a new database.

---

## 2. Tab Overview

| Tab | Main config path | Purpose |
| --- | --- | --- |
| Profile | User profile API | Change username/password; phone is read-only. |
| Service | `workspace`, `log`, `database`, `memory`, `webui` | Runtime paths, logging, database, memory, and WebUI connection defaults. |
| Models / LLM | `llms`, `default_llm` | Normal LLM registry and default model. |
| Models / Live Models | `live_models`, `default_live_model` | Realtime/Live model registry and default Live model. |
| Models / ASR | `asr` | Speech recognition service, model, and audio settings. |
| Models / TTS | `tts` | Speech synthesis service, model, voice, and audio settings. |
| Models / Text Embedding | `embedding` | Text embedding model, URL, batching, and timeout. |
| Models / Rerank | `rerank` | Rerank model, URL, and timeout. |
| Models / Image Embedding | `image` | Image embedding model, URL, API format, and dimensions. |
| Models / Image Caption | `document.image_caption` | Image caption source strategy and vision-model settings. |
| Channels | `channels` | Email and WeChat channels; user-level when `user_id` is provided. |
| Knowledge Base | `knowledge_base` | KB service, vector database, and retrieval settings. |
| Document Parsing | `document` | Parser, PaddleOCR/MinerU settings, chunking, and image width. |
| Theme | `theme` | Theme mode, accent color, and density; user-level when `user_id` is provided. |
| Brand | `brand` | WebUI brand name, logo text/image, and subtitles. |
| Users | User management API | Admin-only phone allowlist and user deletion; does not write to `config.yaml`. |

---

## 3. Service Tab

The Service tab saves:

```yaml
workspace:
  base_path: ./workspace

log:
  log_level: DEBUG

database:
  type: sqlite            # sqlite / redis
  redis:
    host: localhost
    port: 6379
    db: 0
    password: ""

memory:
  backend: file
  top_k: 5

webui:
  host: 127.0.0.1
  port: 8501
  user_id: default_user
```

Notes:

- `workspace.base_path` affects user workspaces, logs, database files, and other runtime files.
- When switching `database.type` to `redis`, fill in the Redis connection settings.
- `webui.host`, `webui.port`, and `webui.user_id` store WebUI default connection values.

---

## 4. Models Tab

### 4.1 LLM and Live Models

LLM settings are saved to `llms` and `default_llm`:

```yaml
default_llm: qwen-plus
llms:
  qwen-plus:
    provider: qwen
    vendor: qwen
    base_url: https://dashscope.aliyuncs.com/compatible-mode/v1
    api_key: sk-...
    supports_response_format: true
    retry_without_response_format_on_timeout: false
```

Live models are saved to `live_models` and `default_live_model` with the same field shape.

Under **Generation parameters**, set temperature, Top P, maximum output tokens, frequency penalty, and presence penalty for each model. Fill in only the parameters the model supports. Values are stored under the model's `generation` mapping. Blank fields use the model's default configuration. Maximum output tokens maps to `max_completion_tokens`.

Built-in LLM provider choices include `openai`, `deepseek`, `qwen`, `vllm`, `kimi`, `moonshot`, `zhipu`, `stepfun`, `doubao`, and `siliconflow`. Changing a provider applies an example model name and URL; verify them before saving.

### 4.2 ASR and TTS

ASR is saved to `asr`:

```yaml
asr:
  type: openai-asr
  base_url: http://127.0.0.1:30012/v1/audio/transcriptions
  api_key: ""
  model: Qwen/Qwen3-ASR-0.6B
  audio_format: pcm
  sample_rate: 16000
```

TTS is saved to `tts`:

```yaml
tts:
  type: openai-tts
  base_url: http://127.0.0.1:30013/v1/audio/speech
  api_key: ""
  model: Qwen/Qwen3-TTS-12Hz-0.6B-Base
  voice: Cherry
  format: pcm
  aformat: pcm
  sample_rate: 16000
  channels: 1
  volume: 70
  speech_rate: 1
  pitch_rate: 0
```

### 4.3 Embedding, Rerank, and Image Embedding

Text embedding is saved to `embedding`:

```yaml
embedding:
  provider: vllm
  vendor: vllm
  model_name: Qwen/Qwen3-Embedding-0.6B
  params:
    provider: vllm
    vendor: vllm
    base_url: http://127.0.0.1:30010/v1
    endpoint: ""
    api_key: ""
    timeout: 60
    batch_size: 50
    dimensions: 0
```

Rerank is saved to `rerank`:

```yaml
rerank:
  provider: vllm
  vendor: vllm
  model_name: Qwen/Qwen3-Reranker-0.6B
  params:
    base_url: http://127.0.0.1:30011/v1
    endpoint: ""
    api_key: ""
    timeout: 60
```

Image embedding is saved to `image`:

```yaml
image:
  provider: vllm
  vendor: vllm
  model_name: Qwen/Qwen3-VL-Embedding-2B
  params:
    endpoint: http://127.0.0.1:30014/v2/embed
    api_key: ""
    api_format: vllm_v2_embed
    embedding_dim: 2048
    dimension: 0
    timeout: 60
```

The page splits URLs into `base_url` and `endpoint`: URLs ending in API suffixes such as `/embeddings`, `/rerank`, `/reranks`, `/v2/embed`, `/multimodal-embedding`, or `/chat/completions` are saved as `endpoint`; other URLs are saved as `base_url`.

An error such as `The decoder prompt (length 1278) is longer than the maximum model length of 1024` means an individual model input exceeds the server's context limit, measured in tokens. Use the reported `endpoint` and `model` to identify the failing Embedding, Rerank, Image Embedding, or Caption service.

- If the model and device resources support longer inputs, adjust `--max-model-len` in that vLLM service's startup command (for example, `--max-model-len 4096`), then restart the service. This is a server startup setting; adding `max_model_len` to client `params` cannot change the server limit.
- To keep a smaller limit, shorten text or split it into smaller chunks. Reranking also needs room for the query and template tokens. Images add visual tokens; try reducing image resolution or image count.
- `dimensions: 1024` / `embedding_dim: 1024` specifies vector dimensions, which are separate from context length. Reducing batch size cannot fix an individual input that is too long.

The client returns these HTTP 400 errors immediately with corrective guidance. Rate limits, timeouts, and temporary server errors are still retried. See the [vLLM context length configuration](https://docs.vllm.ai/en/stable/cli/serve/#--max-model-len).

### 4.4 Image Caption

Image caption settings are saved to `document.image_caption`:

```yaml
document:
  image_caption:
    enabled: true
    source: auto              # auto / parser_json / model
    provider: qwen
    vendor: qwen
    model_name: qwen-vl-plus
    params:
      base_url: https://dashscope.aliyuncs.com/compatible-mode/v1
      endpoint: ""
      api_key: ""
      timeout: 60
      temperature: 0.1
      max_tokens: 512
      enable_thinking: false
      parser_json_max_chars: 1200
      prompt: ""
```

`source` values:

- `auto`: use parser JSON first, then fall back to the vision model.
- `parser_json`: generate captions only from parser JSON.
- `model`: skip the parser and caption directly with the vision model.

---

## 5. Channels Tab

Channels are saved to `channels`. With `user_id`, these are user-level settings.

```yaml
channels:
  email:
    enabled: false
    host: smtp.example.com
    port: 465
    username: user@example.com
    password: ""
    from: user@example.com
    to: receiver@example.com
    use_tls: true
  wechat:
    enabled: false
    plugin_name: clawbot
    bind_url: https://ilinkai.weixin.qq.com
    base_url: https://ilinkai.weixin.qq.com
    bot_token: ""
    bot_id: ""
    session_id: ""
```

---

## 6. Knowledge Base Tab

Knowledge-base settings are saved to `knowledge_base`:

```yaml
knowledge_base:
  server_url: http://127.0.0.1:10706/kb
  db:
    type: file               # file / faiss / chroma / elastic_search
    persist_directory: ""
    url: ""
    key: ""
    username: ""
    password: ""
  retrieval:
    type: rt_hybrid          # rt_hybrid / rt_vector / rt_keyword
    top_k: 3
    threshold: 0.1
```

Database-specific fields:

- `file`: usually no extra settings.
- `faiss`, `chroma`: can use `persist_directory`.
- `chroma`: can use `url` for a Chroma service.
- `elastic_search`: can use `url`, `key`, or `username/password`.

---

## 7. Document Parsing Tab

Document parsing settings are saved to `document`.

MinerU example:

```yaml
document:
  parser:
    type: mineru
    mineru:
      backend: vlm-http-client    # pipeline / vlm-http-client
      server_url: http://127.0.0.1:30000
  doc_store_mode: local
  chunk_mode: markdown
  chunk_size: 500              # Characters, including appended image captions
  chunk_overlap: 50            # Overlap in characters; must be less than chunk_size
  engine_file_size: 1073741824
  engine_page_size: 9999
  max_page_size: 100
  marker_engine_bs: 4
  pic_width: 336
```

PaddleOCR server-mode example:

```yaml
document:
  parser:
    type: paddleocr
    paddleocr:
      mode: server
      vl_rec_backend: vllm-server
      vl_rec_server_url: http://127.0.0.1:15555/v1
      vl_rec_api_model_name: PaddleOCR-VL-0.9B
      vl_rec_api_key: ""
      vl_rec_max_concurrency: ""
      extra_args: ""
      use_layout_detection: true
      use_doc_orientation_classify: false
      use_doc_unwarping: false
      use_chart_recognition: false
      use_seal_recognition: false
      use_ocr_for_image_block: false
```

PaddleOCR local-mode example:

```yaml
document:
  parser:
    type: paddleocr
    paddleocr:
      mode: local
      vl_rec_model_name: PaddleOCR-VL-0.9B
      device: gpu
      pipeline_version: ""
      vl_rec_model_dir: ""
      layout_detection_model_dir: ""
      require_local_models: false
      idle_timeout_seconds: 300
```

Supported chunk modes:

```text
markdown, hybrid, recursive, fixed_size, sentence, paragraph, page,
qa_pair, structure, semantic
```

Set `document.chunk_size` and `document.chunk_overlap` in `config/config.yaml`; the defaults are 500 and 50. Text that remains too long after image captions are appended is split again, preserving all content. For a text Embedding service limited to 1024 context tokens, try `chunk_size: 300` and `chunk_overlap: 30`, then parse and index the document again. These settings count characters, which can differ from model tokens; reduce the size further or adjust the server context limit if needed.

Notes:

- PaddleOCR server mode uses `vl_rec_api_model_name`; local mode uses `vl_rec_model_name`.
- `extra_args` is saved as a string from the Settings page and can contain additional PaddleOCR CLI arguments.
- `semantic` chunking is a lightweight local semantic grouping strategy, not embedding-model clustering.

---

## 8. Theme Tab

Theme settings are saved to `theme`. With `user_id`, these are user-level settings.

```yaml
theme:
  mode: light              # light / dark / system
  accent_color: "#2266d6"
  density: comfortable     # comfortable / compact
```

---

## 9. User Tabs

The Profile tab updates through user APIs:

- `username`: display username.
- `currentPassword`: current password.
- `newPassword`: new password.
- `confirmPassword`: frontend-only password confirmation.

The Users tab is admin-only and supports:

- Adding allowed phone numbers.
- Deleting existing users.

These sections are maintained by user-management APIs and backend user storage, not by `config.yaml`.
