# 配置说明文档 (`config.yaml`)

[返回首页](../README.md) | [English](config_en.md) | [中文](config.md)

TASI-AGENTS 利用独立维护的 `config.yaml` 统筹着系统连接底层大模型驱动（LLMs）、外部流式能力供应商（语音合成TTS等），以及用于增强生成的检索及转换配置（结构拆分、RAG设置等）。项目已内置 `config/config.yaml` 作为基础配置。

本文档详细拆解各项配置节点的含义及可选规则：

配置加载顺序为：

1. 先读取项目 `config/config.yaml` 作为基础配置。
2. 再根据基础配置中的 `workspace.base_path` 查找 `<workspace.base_path>/config.yaml`。
3. 如果 workspace 配置存在，则覆盖基础配置中的同名配置项；嵌套字典会递归合并，`llms` 作为模型注册表会整体替换。
4. 通过设置接口保存配置时，写入的是 workspace 下的覆盖配置文件，不会回写项目 `config/` 目录。

## 1. 工作空间目录 (Workspace)

```yaml
workspace:
  base_path: ./workspace  # Agent 工作空间根目录，可按需改到其他磁盘或目录

log:
  log_level: DEBUG        # 日志级别，支持 DEBUG / INFO / WARNING / ERROR

database:
  type: sqlite            # 可选 sqlite / redis
  redis:                  # 仅当 type=redis 时需要配置
    host: localhost
    port: 6379
    password: ""
    max_connections: 20
    db: 0
```

- `log_path` 与 SQLite 的 `db_path` 不再需要显式写入 `config.yaml`。
- 系统默认将日志写入 `workspace.base_path/log/`，并将 SQLite 数据库写入 `workspace.base_path/database.db`。
- 如果未配置 `workspace.base_path`，系统会自动使用运行目录下的 `workspace/`。
- 如需切换到 Redis，只需将 `database.type` 改为 `redis`，并填写 `database.redis` 连接参数。

## 2. 音频能力云端对接参数 (ASR/TTS)
*用于接入诸如阿里云等实时在线流式音频双工平台。*

```yaml
asr:
  type: qwen-asr-realtime
  url: wss://nls-gateway-cn-shanghai.aliyuncs.com/ws/v1  # 平台指定的 WebSockets 端点
  appkey: ******************                             # 云服务授权的 App 凭鉴
  ak_id: ******************                              # 全局账户级别 AccessKey ID
  ak_secret: ******************                          # 全局账户级别 AccessKey Secret
  max_sentence_silence: 500                              # 指示多长的静音时间段（毫秒）被看断作一句切分
  sample_rate: 16000
  channels: 1

tts:
  type: qwen-tts-realtime
  api_key: sk-********************
  base_url: wss://dashscope.aliyuncs.com/api-ws/v1/realtime
  model: qwen3-tts-instruct-flash-realtime
  mode: commit
  format: pcm
  voice: Cherry
  cantonese_model: qwen3-tts-flash-realtime
  cantonese_voice: Kiki
  volume: 70
  speech_rate: 1.0
  pitch_rate: 0
  sample_rate: 16000
```

## 3. 大语言模型资源节点 (LLMs)
*本系统全权由底层的 `litellm` 代理路由对接。您可以增加同属架构下任意兼容列表的大模型，灵活分配推理任务。*

```yaml
llms:
  deepseek-chat:
    vendor: deepseek               # 判定适配库走用的解析逻辑范式
    base_url: https://api.deepseek.com/v1     # 主地址代理(支持本地 Ollama 环境替换转发)
    api_key: **********************
    sequence_length: 128000
  gpt-5.4-mini:
    vendor: openai
    api_key: **********************
    sequence_length: 32768
```

## 4. 检索基座与向量模型 (Embedding & Knowledge Base)
*决定文本与图片的嵌入处理模式以及最终查询的匹配机制与阈值。*

```yaml
embedding:
  model_name: Qwen/Qwen3-Embedding-0.6B
  params:
    base_url: http://127.0.0.1:30010/v1   # OpenAI-compatible embedding base URL
    api_key: ""                            # 如服务不需要鉴权可留空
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
  model_name: Qwen/Qwen3-Reranker-0.6B   # 对应负责进一步重新计算分值（重排序）的模型
  params:
    base_url: http://127.0.0.1:30011/v1
    api_key: ""
    timeout: 60
  
knowledge_base:
  server_url: http://127.0.0.1:10706/kb
  db:
    # 允许指定基于 Elastic_Search 或者当前默认极轻量的向量数据库（Chroma）
    type: chroma
  retrieval:
    type: rt_hybrid   # 搜索匹配策略，默认 hybrid 结合关键字和标量向量搜索特点
    top_k: 3          # 限定 RAG 上文组合最多召回的前几个块数量
    threshold: 0.1    # 限定放弃较低评分配比的分块段落防污染
```

## 5. 存储及文档转化管理参数 (Document Loaders)
*如何存储源上传文件及在进行长文本切片时维持哪种规范。*

```yaml
document:
  parser:
    type: mineru                            # 可选 mineru / paddleocr；未设置时默认 mineru
    image_mode: parser                      # parser: 单图使用当前 parser 的 JSON；simple: 旧 markdown 包装
    mineru:
      backend: vlm-http-client               # 外部独立搭载解析排版的服务器（如 MinerU 框架）
      server_url: http://127.0.0.1:30000     # Docker Compose 内 API 容器可用 http://mineru-openai-server:30000
    paddleocr:
      mode: server
      vl_rec_backend: vllm-server
      vl_rec_server_url: http://127.0.0.1:15555/v1
      vl_rec_model_name: PaddleOCR-VL-0.9B
      vl_rec_api_model_name: ""              # 远端 VLM 服务模型名，vllm-server 模式发送给服务端
      vl_rec_api_key: ""
      vl_rec_max_concurrency: ""
      device: ""
      pipeline_version: ""
      vl_rec_model_dir: ""
      layout_detection_model_dir: ""
      require_local_models: false
      idle_timeout_seconds: 300
      cache_home: ""
      use_layout_detection: true
      use_doc_orientation_classify: false
      use_doc_unwarping: false
      use_chart_recognition: false
      use_seal_recognition: false
      use_ocr_for_image_block: false
      extra_args: []                         # vllm-server 模式会默认关闭本地辅助模型；这里可追加 PaddleOCR 参数覆盖
  local_doc_store: d:\\doc_store\            # 指定源文件在系统落盘后停放的物理路径
  doc_store_mode: local
  chunk_mode: markdown                       # markdown / hybrid / recursive / fixed_size / sentence / paragraph / page / qa_pair / structure / semantic
  max_page_size: 100
  pic_width: 336
```

`paddleocr.mode` 或 `vl_rec_backend` 为 `vllm-server` 时，解析器向远端服务发送 `vl_rec_api_model_name`，本地/原生模式使用 `vl_rec_model_name`。`semantic` 分块是轻量本地语义聚合策略，不是基于 embedding 模型的聚类。
