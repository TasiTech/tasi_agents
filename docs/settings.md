# 设置页面配置说明

[返回首页](../README.md) | [English](settings_en.md) | [中文](settings.md)

本文档说明 WebUI「设置」页面中各个页签对应的配置项、保存位置和常见注意事项。底层 `config.yaml` 的完整字段说明见 [配置说明](config.md)。

---

## 1. 保存范围与权限

设置页涉及以下运行配置：

```text
workspace, log, database, asr, tts, llms, default_llm, memory, cron,
knowledge_base, document, channels, theme, webui, embedding, rerank,
image, live_models, default_live_model, brand
```

保存规则：

- 管理员可以看到并修改「服务」「模型」「知识库」「文档解析」「用户列表」等共享配置。
- 普通用户只看到「个人信息」「通道」「主题」「品牌」。
- 「通道」和「主题」按用户保存。其他共享设置由管理员维护。
- 「个人信息」和「用户列表」使用用户管理接口，不写入 `config.yaml`。
- 密钥输入框只接收新值。留空保存会保留已有凭证，点击「清除」可显式删除。

项目 `config/config.yaml` 提供基础配置。配置加载顺序见 [配置说明](config.md)。

`.env` 提供部署默认值。服务启动、登录与访问、定时任务默认值和模型连接选项可通过部署与服务端配置管理。Office 预览位于「文档解析」。密码、令牌、密钥和可包含凭据的请求对象只显示配置状态。

各设置表单右上角提供保存按钮。启动设置与数据库连接在重启后生效。更改部署项目名称前，先用正常停服入口停止旧项目。「用户列表 → 初始管理员」用于新数据库首次初始化，已有用户从「用户列表」管理。

---

## 2. 页签总览

| 页签 | 主要写入位置 | 说明 |
| --- | --- | --- |
| 个人信息 | 用户资料接口 | 修改用户名、密码；手机号只读。 |
| 服务 | `workspace`、`log`、`database`、`memory`、`webui` | 运行目录、日志、数据库、记忆和 WebUI 连接默认值。 |
| 模型 / 大模型 | `llms`、`default_llm` | 配置普通 LLM 模型注册表和默认模型。 |
| 模型 / Live 模型 | `live_models`、`default_live_model` | 配置实时/Live 模型注册表和默认 Live 模型。 |
| 模型 / ASR | `asr` | 语音识别服务类型、地址、模型和音频参数。 |
| 模型 / TTS | `tts` | 语音合成服务类型、地址、模型、音色和音频参数。 |
| 模型 / 文本 Embedding | `embedding` | 文本向量模型、服务地址、批量和超时。 |
| 模型 / Rerank | `rerank` | 重排模型、服务地址和超时。 |
| 模型 / 图片 Embedding | `image` | 图片向量模型、服务地址、API 格式和维度。 |
| 模型 / 图片 Caption | `document.image_caption` | 图片说明生成策略和视觉模型参数。 |
| 通道 | `channels` | 邮箱、微信通道；带 `user_id` 时为用户级配置。 |
| 知识库 | `knowledge_base` | 知识库服务、向量库类型和检索参数。 |
| 文档解析 | `document` | 解析器、PaddleOCR/MinerU 参数、分块方式和图片宽度。 |
| 主题 | `theme` | 主题模式、强调色、密度；带 `user_id` 时为用户级配置。 |
| 品牌 | `brand` | WebUI 品牌名称、Logo 文本/图片和副标题。 |
| 用户列表 | 用户管理接口 | 管理员添加手机号、删除用户；不写入 `config.yaml`。 |

---

## 3. 服务页签

「服务」页签保存以下字段：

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

注意：

- `workspace.base_path` 会影响用户工作区、日志、数据库等运行文件的位置。
- 切换 `database.type` 为 `redis` 时，需要同时填写 Redis 连接参数。
- `webui.host`、`webui.port`、`webui.user_id` 用于保存 WebUI 的默认连接信息。

---

## 4. 模型页签

### 4.1 大模型和 Live 模型

大模型保存到 `llms` 与 `default_llm`：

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

Live 模型保存到 `live_models` 与 `default_live_model`，字段结构与 `llms` 相同。

各模型的「生成参数」可设置温度、Top P、最大输出 Token 数、频率惩罚和存在惩罚。只填写模型支持的参数。页面设置保存在模型的 `generation` 下，留空沿用模型默认配置。最大输出 Token 数对应 `max_completion_tokens`。

页面内置的普通 LLM 厂商选项包括 `openai`、`deepseek`、`qwen`、`vllm`、`kimi`、`moonshot`、`zhipu`、`stepfun`、`doubao`、`siliconflow`。切换厂商时，页面会自动填入一组示例模型名和服务地址，保存前仍需按实际环境确认。

### 4.2 ASR 和 TTS

ASR 保存到 `asr`：

```yaml
asr:
  type: openai-asr
  base_url: http://127.0.0.1:30012/v1/audio/transcriptions
  api_key: ""
  model: Qwen/Qwen3-ASR-0.6B
  audio_format: pcm
  sample_rate: 16000
```

TTS 保存到 `tts`：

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

### 4.3 Embedding、Rerank、图片 Embedding

文本 Embedding 保存到 `embedding`：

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

Rerank 保存到 `rerank`，字段类似：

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

图片 Embedding 保存到 `image`：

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

页面会根据 URL 自动拆分 `base_url` 和 `endpoint`：如果填写的 URL 以 `/embeddings`、`/rerank`、`/reranks`、`/v2/embed`、`/multimodal-embedding` 或 `/chat/completions` 等接口路径结尾，则保存到 `endpoint`；否则保存为 `base_url`。

如果出现 `The decoder prompt (length 1278) is longer than the maximum model length of 1024`，表示单条模型输入超过了服务端上下文上限，长度单位为 token。报错中的 `endpoint` 和 `model` 可用于定位对应的 Embedding、Rerank、图片 Embedding 或 Caption 服务。

- 若模型和设备资源支持更长输入，在对应 vLLM 服务的启动命令中调整 `--max-model-len`（例如 `--max-model-len 4096`），然后重启该服务。该参数属于服务端启动配置，在客户端 `params` 中添加 `max_model_len` 无法调整服务端上限。
- 若需保留较小的上限，文本应缩短或切成更小的块；重排时还需计入 query 和模板的 token。图片输入还包含视觉 token，可尝试降低分辨率或减少图片数量。
- `dimensions: 1024` / `embedding_dim: 1024` 表示向量维度，与上下文长度不同。减小批量大小也无法解决单条输入超限。

客户端会直接返回这类 HTTP 400 错误并附上处理建议；限流、超时和服务端临时错误仍会重试。详见 [vLLM 上下文长度配置](https://docs.vllm.ai/en/stable/cli/serve/#--max-model-len)。

### 4.4 图片 Caption

图片 Caption 保存到 `document.image_caption`：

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

`source` 含义：

- `auto`：优先使用解析器 JSON，失败后回退到视觉模型。
- `parser_json`：只从解析器 JSON 生成说明。
- `model`：跳过解析器，直接使用视觉模型生成说明。

---

## 5. 通道页签

通道配置保存到 `channels`。当请求带 `user_id` 时，这部分是用户级配置。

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

## 6. 知识库页签

知识库配置保存到 `knowledge_base`：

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

不同数据库类型需要的字段：

- `file`：通常不需要额外参数。
- `faiss`、`chroma`：可配置 `persist_directory`。
- `chroma`：可配置 `url` 指向 Chroma 服务。
- `elastic_search`：可配置 `url`、`key` 或 `username/password`。

---

## 7. 文档解析页签

文档解析配置保存到 `document`。

MinerU 示例：

```yaml
document:
  parser:
    type: mineru
    mineru:
      backend: vlm-http-client    # pipeline / vlm-http-client
      server_url: http://127.0.0.1:30000
  doc_store_mode: local
  chunk_mode: markdown
  chunk_size: 500              # 字符数，包含追加的图片说明
  chunk_overlap: 50            # 相邻块的重叠字符数，必须小于 chunk_size
  engine_file_size: 1073741824
  engine_page_size: 9999
  max_page_size: 100
  marker_engine_bs: 4
  pic_width: 336
```

PaddleOCR server 模式示例：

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

PaddleOCR local 模式示例：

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

支持的分块模式：

```text
markdown, hybrid, recursive, fixed_size, sentence, paragraph, page,
qa_pair, structure, semantic
```

可在 `config/config.yaml` 的 `document` 中设置 `chunk_size` 和 `chunk_overlap`，默认分别为 500 和 50。追加图片说明后若文本仍超长，会再次分块并保留全部内容。对于只有 1024 tokens 上下文的文本 Embedding 服务，可先尝试 `chunk_size: 300`、`chunk_overlap: 30`，再重新解析并入库。这里按字符计数，不保证与模型 token 数相同；若仍超限，需继续减小或调整服务端上下文上限。

注意：

- PaddleOCR server 模式使用 `vl_rec_api_model_name`；local 模式使用 `vl_rec_model_name`。
- `extra_args` 在设置页中以字符串保存，可填入追加给 PaddleOCR 的命令行参数。
- `semantic` 分块是轻量本地语义聚合策略，不是基于 embedding 模型的聚类。

---

## 8. 主题页签

主题配置保存到 `theme`。当请求带 `user_id` 时，这部分是用户级配置。

```yaml
theme:
  mode: light              # light / dark / system
  accent_color: "#2266d6"
  density: comfortable     # comfortable / compact
```

---

## 9. 用户相关页签

「个人信息」页签通过用户接口修改：

- `username`：用户名。
- `currentPassword`：当前密码。
- `newPassword`：新密码。
- `confirmPassword`：前端校验用确认密码。

「用户列表」只对管理员可见，用于：

- 添加允许登录的手机号。
- 删除已有用户。

这两部分不写入 `config.yaml`，而是由用户管理 API 和后端用户存储维护。
