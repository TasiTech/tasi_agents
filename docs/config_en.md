# Configuration Guide (`config.yaml`)

[Back to Home](../README_EN.md) | [English](config_en.md) | [中文](config.md)

TASI-AGENTS uses `config/config.yaml` as the base configuration for third-party platforms, backend models, RAG stores, and other runtime behavior.

This document explicitly explains the configuration segments mapped against the baseline schemas.

Configuration is loaded in this order:

1. Read the project `config/config.yaml` as the base configuration.
2. Resolve `<workspace.base_path>/config.yaml` from the base configuration.
3. If the workspace config exists, merge it over the base config. Nested dictionaries are merged recursively, while `llms` replaces the model registry as a whole.
4. Settings updates write to the workspace override config, not back to the project `config/` directory.

## 1. Workspace Root

```yaml
workspace:
  base_path: ./workspace  # Root folder used for per-user workspaces and runtime files

log:
  log_level: DEBUG        # DEBUG / INFO / WARNING / ERROR

database:
  type: sqlite            # sqlite or redis
  redis:                  # Required only when type=redis
    host: localhost
    port: 6379
    password: ""
    max_connections: 20
    db: 0
```

- `log_path` and the SQLite `db_path` no longer need explicit entries in `config.yaml`.
- By default, logs are written to `workspace.base_path/log/`, and the SQLite database is stored at `workspace.base_path/database.db`.
- If `workspace.base_path` is omitted, the app falls back to `./workspace` under the runtime root.
- To use Redis, set `database.type` to `redis` and provide the `database.redis` connection settings.

## 2. Audio Processing configurations (ASR/TTS)
*Handles stream connectivity targeting vendors like the Alibaba Speech Platform.*

```yaml
asr:
  type: ali
  url: wss://nls-gateway-cn-shanghai.aliyuncs.com/ws/v1  # Vendor designated processing WebSocket
  appkey: ******************                             # Acquired App key
  ak_id: ******************                              # Global AccessKey ID
  ak_secret: ******************                          # Global AccessKey Secret
  max_sentence_silence: 500                              # Split bounds (milliseconds) indicating sentence ends
  sample_rate: 16000
  channels: 1

tts:
  type: qwen-tts-realtime
  api_key: sk-********************
  base_url: wss://dashscope.aliyuncs.com/api-ws/v1/realtime
  model: qwen3-tts-instruct-flash-realtime
  mode: commit
  voice: Cherry             # Set voice character timbre profile
  cantonese_model: qwen3-tts-flash-realtime
  cantonese_voice: Kiki
  format: pcm
  volume: 70
  speech_rate: 1.0          # Playback tempo
  pitch_rate: 0
  sample_rate: 16000
```

## 3. Language Models Integrations (LLMs)
*Managed through `litellm`. Extend mapping instances arbitrarily corresponding towards external API capabilities.*

```yaml
llms:
  deepseek-chat:
    vendor: deepseek               # Distinguishing library adapter rules
    base_url: https://api.deepseek.com/v1     # Alter to local VLLM/Ollama overrides when needed
    api_key: **********************
    sequence_length: 128000
  gpt-5.4-mini:
    vendor: openai
    api_key: **********************
    sequence_length: 32768
```

## 4. Retrievals and Vectors Setup (Embedding & Knowledge Base)
*Involves chunks representation arrays conversions alongside querying logic rules.*

```yaml
embedding:
  model_name: Qwen/Qwen3-Embedding-0.6B
  params:
    base_url: http://127.0.0.1:30010/v1   # OpenAI-compatible embedding base URL
    api_key: ""                            # Leave empty when the service does not require auth.
    batch_size: 20
    timeout: 60

image:
  model_name: Qwen/Qwen3-VL-Embedding-2B
  params:
    endpoint: http://127.0.0.1:30014/v2/embed # vLLM multimodal embedding endpoint
    api_key: ""
    api_format: vllm_v2_embed
    embedding_dim: 2048

rerank:
  model_name: Qwen/Qwen3-Reranker-0.6B   # Model dedicated to relevancy score optimizations
  params:
    base_url: http://127.0.0.1:30011/v1
    api_key: ""
    timeout: 60
  
knowledge_base:
  server_url: http://127.0.0.1:10706/kb
  db:
    # Elastic_Search logic exists, presently defaulting via lightweight ChromaDB
    type: chroma
  retrieval:
    type: rt_hybrid   # Retrieval style (e.g. mix hybrid methods utilizing scalar and vector spaces)
    top_k: 3          # Maximum chunks number returned towards prompt augmentations
    threshold: 0.1    # Filter limits dropping invalid accuracy ratings
```

## 5. Document Loaders Configurations
*Processing strategies converting raw file scopes.*

```yaml
document:
  image_caption:
    enabled: true
    source: auto                         # auto: parser JSON first, then vision model; parser_json: JSON only; model: vision model only
    model_name: qwen3.6-27b
    params:
      base_url: https://dashscope.aliyuncs.com/compatible-mode/v1
      api_key: ""
      parser_json_max_chars: 1200
      prompt: ""
  parser:
    type: mineru                            # Optional mineru / paddleocr; defaults to mineru
    image_mode: parser                      # parser: standalone images use the selected parser JSON; simple: old markdown wrapper
    mineru:
      backend: vlm-http-client               # External parsing layout dependencies (ex: MinerU)
      server_url: http://127.0.0.1:30000     # Docker Compose API container can use http://mineru-openai-server:30000
    paddleocr:
      mode: server
      vl_rec_backend: vllm-server
      vl_rec_server_url: http://127.0.0.1:15555/v1
      vl_rec_model_name: PaddleOCR-VL-0.9B       # Local PaddleX predictor name; use a registered PaddleX model name.
      vl_rec_api_model_name: ""                  # Optional remote VLM model name sent to vLLM/compatible servers.
      vl_rec_api_key: ""                         # Optional auth key for the remote VLM server.
      vl_rec_max_concurrency: ""                 # Optional remote VLM request concurrency.
      device: ""                                  # Optional PaddleOCR device, such as cpu or gpu.
      pipeline_version: ""                        # Optional PaddleOCR pipeline version.
      vl_rec_model_dir: ""                        # Optional local VL recognition model directory.
      layout_detection_model_dir: ""              # Optional local layout detection model directory.
      require_local_models: false
      idle_timeout_seconds: 300
      cache_home: ""
      use_layout_detection: true
      use_doc_orientation_classify: false
      use_doc_unwarping: false
      use_chart_recognition: false
      use_seal_recognition: false
      use_ocr_for_image_block: false
      extra_args: []                         # vllm-server mode disables local auxiliary models by default; append PaddleOCR args here to override
  local_doc_store: d:\\doc_store\            # Path hosting physical incoming assets
  doc_store_mode: local
  chunk_mode: markdown                       # markdown / hybrid / recursive / fixed_size / sentence / paragraph / page / qa_pair / structure / semantic
  max_page_size: 100
  pic_width: 336
```

When `paddleocr.mode` or `vl_rec_backend` uses `vllm-server`, the parser sends `vl_rec_api_model_name` to the remote service and does not require `vl_rec_model_name` for the VLM API call. Local/native mode uses `vl_rec_model_name`. The `semantic` chunk mode is a lightweight local semantic grouping strategy, not an embedding-model clustering step.
