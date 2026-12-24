# 架构设计文档

[返回首页](../README.md) | [English](architecture_en.md) | [中文](architecture.md)

本文档描述 TASI Agents 的运行边界、核心时序和模块类关系。项目概览和启动步骤见 [README](../README.md)。

## 1. 总体设计

TASI Agents 是一个可在服务器和内网部署的多用户智能体平台。FastAPI 提供服务入口，`InteractiveApp` 和 `BiStreamingApp` 封装应用层会话，`AgentsManager` 加载用户工作区的智能体配置。工具、知识库、音频和会话存储由各自模块管理。

核心设计原则：

- **按用户隔离**：`workspace/{user_id}` 下保存 agents、docs、kbs、history、mem、tools、skills、mcps 等运行资源。
- **配置驱动**：模型、知识库、音频、Agent、工作流节点、工具等主要能力均由 YAML 或 `config.yaml` 驱动。
- **应用层收口**：REST、SSE、WebSocket、CLI 入口最终复用 `src/apps` 和 `src/agent`。
- **能力可替换**：知识库 DB、embedding/rerank、LLM provider、ASR/TTS provider、Tools/MCP/Skills 均有工厂或管理器抽象。

## 2. 运行架构

`src/app.py` 创建 FastAPI 应用并注册 `/chat`、`/doc`、`/kb`、`/agent`、`/history`、`/tasks`、`/settings`、`/user` 等路由。Chat 路由进入应用层；系统管理类路由进入 `src/api/sys_api`；Agent 运行时再连接模型、工具、知识库、记忆和会话存储。

WebUI 的普通聊天通过 `src/agent/runtime` 创建后台 Run，审批、取消和事件续接在平台侧处理。受管部署中，`src/agent/vm/routing.py` 将无工具 LLM 和只读 RAG 留在 API 侧，并把 Loop、Live 和 Workflow 类型的工具任务交给执行后端。`src/agent/vm` 的控制器在用户隔离环境中运行工具型智能体，平台代理模型调用和授权检索。下图和后续类图展开各业务模块的调用关系，部署拓扑见 [README 架构图](../README.md#架构)。

```mermaid
flowchart TB
    subgraph Client["客户端 / 接入层"]
        WebUI["React WebUI<br/>src/webui"]
        CLI["CLI<br/>src/cli"]
        ThirdParty["第三方系统<br/>REST / WebSocket"]
    end

    subgraph FastAPI["FastAPI 服务<br/>src/app.py"]
        Routers["routers<br/>/chat /doc /kb /agent /history /tasks /settings /user"]
        ChatAPI["chat_api<br/>interact_chat / bi_streaming_chat"]
        SysAPI["sys_api<br/>doc_api / kb_api / agent_api / history_api / tasks_api"]
        Lifespan["lifespan<br/>reload config / default admin / cron / live queue"]
    end

    subgraph Apps["应用层<br/>src/apps"]
        Interactive["InteractiveApp<br/>单请求流式对话"]
        BiStreaming["BiStreamingApp<br/>双向语音流"]
    end

    subgraph AgentRuntime["Agent 运行时<br/>src/agent"]
        AgentsManager["AgentsManager<br/>加载用户 Agent 配置"]
        BaseAgent["BaseAgent"]
        LoopAgent["LoopAgent"]
        RAGAgent["RAGAgent"]
        LLMAgent["LLMAgent"]
        WorkflowAgent["WorkflowAgent"]
        WorkflowRuntime["WorkflowRuntime<br/>Parser / Runner / Executor / Nodes"]
        LiveAgent["LiveAgent"]
        LiveModel["LiveModel"]
        LiveQueue["LiveAgentQueue<br/>后台 worker 池"]
        LLMProvider["LLM Providers<br/>OpenAI / DeepSeek / Qwen / vLLM / Codex"]
        Memory["Memory<br/>File / Faiss"]
        Cron["CronService"]
    end

    subgraph Capabilities["能力层"]
        Tools["ToolsManager<br/>内置工具 / 用户工具"]
        Skills["SkillsManager + SkillTool"]
        MCP["McpManager + McpTool"]
        KBTool["KBSearchTool"]
        LiveQueueTool["LiveTaskQueueTool<br/>live_task_queue"]
        Audio["AudioClientFactory<br/>ASR / TTS"]
        DocProcessor["DocProcessor<br/>Parser + MarkdownChunker"]
        KnowledgeDB["KnowledgeDBFactory<br/>ElasticSearch / Chroma / Faiss / File"]
    end

    subgraph Storage["数据与配置"]
        Config["config/config.yaml"]
        Workspace["workspace/{user_id}<br/>agents docs kbs history mem tools skills mcps"]
        SessionStore["session_store JSON<br/>结构化会话"]
        WorkflowRuns["workflow_runs/{run_id}.json<br/>工作流运行状态"]
        LiveTasks["live_tasks/{task_id}/state.json<br/>LiveAgent 队列任务"]
        HistoryJsonl["history.jsonl<br/>兼容历史"]
        MetadataDB["database_client<br/>Redis 或 SQLite 兼容接口"]
        S3["S3Conn / local files"]
    end

    WebUI --> Routers
    CLI --> ChatAPI
    ThirdParty --> Routers
    Lifespan --> Cron
    Lifespan --> LiveQueue
    Routers --> ChatAPI
    Routers --> SysAPI
    ChatAPI --> Interactive
    ChatAPI --> BiStreaming
    Interactive --> AgentsManager
    BiStreaming --> AgentsManager
    BiStreaming --> Audio
    Interactive --> Audio
    AgentsManager --> BaseAgent
    BaseAgent --> LLMAgent
    BaseAgent --> RAGAgent
    BaseAgent --> LoopAgent
    BaseAgent --> WorkflowAgent
    BaseAgent --> LiveAgent
    BaseAgent --> LiveModel
    WorkflowAgent --> WorkflowRuntime
    WorkflowRuntime --> Tools
    WorkflowRuntime --> KnowledgeDB
    WorkflowRuntime --> DocProcessor
    WorkflowRuntime --> AgentsManager
    WorkflowRuntime --> SessionStore
    WorkflowRuntime --> WorkflowRuns
    BaseAgent --> LLMProvider
    BaseAgent --> Memory
    LoopAgent --> Tools
    LiveAgent --> Tools
    Tools --> LiveQueueTool
    LiveQueueTool --> LiveQueue
    LiveQueue --> AgentsManager
    LiveQueue --> SessionStore
    LiveQueue --> LiveTasks
    LiveModel --> LLMProvider
    Tools --> Skills
    Tools --> MCP
    Tools --> KBTool
    KBTool --> KnowledgeDB
    SysAPI --> DocProcessor
    SysAPI --> KnowledgeDB
    SysAPI --> SessionStore
    SysAPI --> HistoryJsonl
    DocProcessor --> KnowledgeDB
    Config --> Routers
    Config --> AgentsManager
    Config --> KnowledgeDB
    Config --> Audio
    Workspace --> AgentsManager
    Workspace --> Tools
    Workspace --> KnowledgeDB
    SessionStore --> Workspace
    WorkflowRuns --> Workspace
    LiveTasks --> Workspace
    HistoryJsonl --> Workspace
    MetadataDB --> SysAPI
    S3 --> DocProcessor
```

## 3. 关键模块职责

| 模块 | 路径 | 职责 |
| --- | --- | --- |
| 服务入口 | `src/app.py`, `src/routers` | FastAPI 生命周期、路由注册、REST/WebSocket 前缀绑定 |
| API 业务层 | `src/api` | 请求/响应模型和系统管理、文档、知识库、历史、任务等业务函数 |
| 应用层 | `src/apps` | 将请求封装为对话应用，维护 ASR/TTS、Agent、队列和响应流 |
| Agent 运行时 | `src/agent` | Agent 基类、LLM/RAG/Loop/Live Agent、记忆、工具调用、任务队列 |
| 后台运行服务 | `src/agent/runtime` | Run 生命周期、事件续接、审批、按需工具发现和用量计量 |
| 隔离执行 | `src/agent/vm` | 准入路由、执行控制器、用户隔离工作进程、受管镜像及文件传输 |
| 工作流运行时 | `src/agent/workflow_agent.py`, `src/agent/workflow` | `WorkflowAgent` 外壳，以及 parser、runner、executor、运行上下文、节点实现、流式事件和运行状态落盘 |
| LiveAgent 队列运行时 | `src/agent/live_agent.py`, `src/agent/live_agent_queue.py`, `src/agent/tools/live_task_queue_tool.py` | 前台 LiveAgent 分流策略、自动注入 `live_task_queue` 工具、后台任务状态落盘、worker 执行、轨迹和结果收集 |
| 工具系统 | `src/agent/tools` | 内置工具、用户工具、Skills、MCP 工具聚合和 schema 转换 |
| 文档处理 | `src/doc_processor` | 按文件类型解析为 Markdown、图片资源和 chunk metadata |
| 知识库 | `src/knowledge_base` | 知识库 DB 工厂、检索、embedding、image embedding、rerank |
| 音频 | `src/audio` | ASR/TTS 基类、客户端、连接生命周期和 provider 切换 |
| 公共设施 | `src/common` | 配置、日志、数据库/S3、历史、会话、消息模型 |
| WebUI | `src/webui` | React 管理台、会话页、历史页、知识库页、Agent、Workflows、Settings 等 |

### 3.1 Agent 与工作流架构说明

**BaseAgent 基础智能体**：采用统一的 `BaseAgent` 抽象承载所有 Agent 的公共运行能力，包括用户与会话标识、模型配置解析、LLM provider 调用、响应语言控制、情绪标记、会话文档上下文、结构化会话落盘和可选长期记忆。该基础层不直接定义复杂业务流程，而是为上层 `LLMAgent`、`RAGAgent`、`LoopAgent`、`WorkflowAgent`、`LiveAgent`、`LiveModel` 提供一致的模型调用与审计边界，确保不同智能体生成的回复、工具调用、引用、用量和历史记录能够落在同一套会话体系中。

**LLMAgent 直接问答智能体**：采用轻量级单模型流式生成架构，关闭知识库与工具调用链路，仅基于当前系统提示、用户输入和传入历史构造 messages 并调用配置的 LLM provider。该智能体适合通用问答、改写、总结、翻译和简单创作等无需外部检索或动作执行的场景；其输出通过 `final_chunk` 流式返回，并在完成后写入结构化会话和可选记忆，从而保留可回放的对话记录。

**RAGAgent 知识库问答智能体**：采用“一次检索 + 一次生成”的知识增强架构，先通过 `KnowledgeBaseClient` 访问配置的知识库服务，按 `kb_id`、`doc_ids`、`top_k`、`retrieval_type`、`retrieval_threshold` 获取引用片段，再把知识库上下文、会话附件来源和引用规则注入 LLM 提示。该智能体适合内部制度、文档资料、产品手册和政策问答等需要来源依据的场景；在 `knowledge_base_only` 模式下，若未检索到足够内容，会按拒答策略响应，避免把模型通用知识伪装成内部资料来源。

**LoopAgent 工具循环智能体**：采用 ReAct 风格的多轮工具调用架构，将工具 schema 暴露给 LLM，由模型在每轮生成中决定是否调用 `ToolsManager` 装配的内置工具、用户工具、MCP 工具或知识库搜索工具。运行时会解析 tool calls、执行工具、记录工具请求和结果、合并引用来源，并在 `max_iterations` 限制内持续把工具结果回填给模型。该智能体适合多步骤分析、文件处理、代码辅助、外部系统调用和需要中间轨迹审计的复杂任务；每一次工具调用都进入 `session_store`，便于事后追溯。

**TaskAgent 委托任务智能体**：采用受限的 `LoopAgent` 子类架构，面向 `spawn_tool` 或父 Agent 派发的子任务。它使用更聚焦的 task prompt，默认要求“只返回父 Agent 可用的结果”，并通过较低迭代上限控制执行范围。该智能体适合把复杂任务拆成可并行或可隔离的小步骤，减少父 Agent 上下文膨胀，同时保留子任务失败原因和部分结果。

**WorkflowAgent 低代码工作流智能体**：采用配置驱动的节点编排架构，`WorkflowAgent` 只作为 Agent 外壳，实际执行由 `WorkflowParser`、`WorkflowRunner`、`WorkflowNodeExecutor`、`WorkflowRuntimeContext` 和各类 `WorkflowNode` 完成。工作流保存在 Agent YAML 的 `workflow` 字段中，支持 `start`、`llm`、`kb_search`、`tool`、`agent`、`if_else`、`document_parse`、`template`、`variable_assigner`、`answer`、`human_input` 等节点类型。该智能体适合把稳定流程沉淀为可视化、可配置、可复用的业务编排；每次运行会生成 `run_id`，并把步骤、变量、状态和输出预览写入 `workspace/{user_id}/workflow_runs/{run_id}.json`。

**LiveAgent 前台分流智能体**：采用低延迟前台响应与后台队列解耦架构，继承 `LoopAgent` 的工具循环，但始终注入 `live_task_queue` 工具，并在系统提示中要求简单请求直接回答、复杂请求排入后台。前台 Agent 在创建队列任务后只返回简短确认，后台 `LiveAgentQueue` worker 再调用 `loop_agent_name` 指定的后端 Agent 处理复杂工作。该智能体适合语音或实时交互场景，让用户先得到即时反馈，同时把耗时的多步骤任务留给后台执行，并通过 `/tasks/live_queue` 查看状态、轨迹和结果。

**LiveModel 实时模型智能体**：采用 realtime 场景下的客户端工具协作架构，继承 `LLMAgent`，但不执行服务端工具；它把客户端传入的 function tools 暴露给模型，由模型发出 function call，再等待客户端回传 `function_call_output` 后继续生成。该智能体适合 OpenAI Realtime 兼容协议下的低延迟语音模型会话，与 `LiveAgent` 的后台队列机制不同：`LiveModel` 的工具在客户端执行，`LiveAgent` 的复杂任务在服务端队列执行。

**低代码工作流运行形态**：采用显式节点、变量模板和有界步进执行模型。每个节点输出都会保存到运行时变量，可通过 `{{node_id}}`、`{{output_key}}`、点路径和列表下标引用；`return_content` 可把中间结果返回前端；`answer` 负责终止并输出最终答案，`human_input` 当前会以 `paused` 状态停止。该工作流形态适合申请材料处理、资料检索、内容生成、结构化报告、人工确认等可拆解流程，并把关键 AI 辅助步骤保留在运行状态、会话历史、工具结果和引用来源中，便于人工复核。

**LiveAgent 后台队列工作流形态**：采用“前台判定、队列落盘、后台执行、前端查询”的异步工作流。`live_task_queue` 会创建 `live_tasks/{task_id}/state.json`，记录任务、父会话、后台会话、目标 Agent、历史、参数和状态；worker 执行时把中间 trace、最终 result 或 error 持续写回状态文件。该形态适合实时接入场景下的耗时任务，既避免阻塞语音/聊天前台，又保留工作人员查看、复核和接管的空间。

### 3.2 Agent 架构图总览

#### BaseAgent 基础架构

```mermaid
flowchart LR
    Config["Agent YAML + runtime args"] --> Base["BaseAgent"]
    User["user_id / session_id"] --> Base
    Base --> ModelCfg["resolve_model_configs_for_agent"]
    ModelCfg --> Provider["LLM Provider"]
    Base --> Prompt["system prompt + history + session docs"]
    Prompt --> Provider
    Provider --> Chunks["ChunkMessage stream"]
    Chunks --> Session["session_store / history"]
    Chunks --> Memory["optional memory"]
```

#### LLMAgent 架构

```mermaid
flowchart LR
    Request["query + history"] --> LLM["LLMAgent"]
    LLM --> Guard["disable KB and tools"]
    Guard --> Messages["build messages from instruction/history"]
    Messages --> Provider["LLM Provider"]
    Provider --> Stream["final_chunk text stream"]
    Stream --> Persist["assistant message + optional memory"]
    Persist --> Client["WebUI / API client"]
```

#### RAGAgent 架构

```mermaid
flowchart LR
    Request["query + history"] --> RAG["RAGAgent"]
    RAG --> Retrieve["KnowledgeBaseClient.retrieve"]
    Retrieve --> KB["Knowledge DB<br/>vector / keyword / hybrid"]
    KB --> Refs["reference_list"]
    History["session_context citations"] --> Cite["citation merge"]
    Refs --> Cite
    Cite --> Prompt["KB context + citation rules"]
    Prompt --> Provider["LLM Provider"]
    Provider --> Answer["final_chunk answer + citations"]
    Answer --> Session["session_store / memory"]
```

#### LoopAgent 架构

```mermaid
flowchart LR
    Request["query + history"] --> Loop["LoopAgent"]
    Loop --> Tools["ToolsManager schemas"]
    Tools --> LLM["LLM Provider with tool_choice=auto"]
    LLM --> Decision{"tool call?"}
    Decision -- yes --> Exec["execute tool / MCP / KB / spawn / cron"]
    Exec --> Trace["persist tool call + result"]
    Trace --> LLM
    Decision -- no --> Final["final_chunk answer"]
    Final --> Citations["citation normalization"]
    Citations --> Session["session_store / optional memory"]
```

#### TaskAgent 架构

```mermaid
flowchart LR
    Parent["Parent agent / spawn_tool"] --> Task["TaskAgent"]
    Task --> Prompt["focused subtask prompt"]
    Prompt --> Loop["bounded LoopAgent execution"]
    Loop --> Tools["optional tools"]
    Tools --> Result["concise subtask result"]
    Result --> Parent
    Result --> Session["task trace / partial blocker"]
```

#### WorkflowAgent 架构

```mermaid
flowchart LR
    YAML["agent_config.workflow"] --> Agent["WorkflowAgent"]
    Agent --> Parser["WorkflowParser"]
    Parser --> Runner["WorkflowRunner"]
    Runner --> Context["WorkflowRuntimeContext<br/>variables + run_id"]
    Runner --> Executor["WorkflowNodeExecutor"]
    Executor --> Nodes["WorkflowNodes<br/>llm / kb / tool / agent / doc / router"]
    Nodes --> Context
    Context --> State["workflow_runs/{run_id}.json"]
    Nodes --> Output["intermediate_chunk / final_chunk"]
    Output --> Client["WebUI / API client"]
```

#### LiveAgent 架构

```mermaid
flowchart LR
    User["live chat / voice turn"] --> Live["LiveAgent"]
    Live --> Policy["queue policy + live_task_queue tool"]
    Policy --> LLM["LLM Provider"]
    LLM --> Route{"simple or complex?"}
    Route -- simple --> Direct["direct final_chunk"]
    Route -- complex --> QueueTool["LiveTaskQueueTool"]
    QueueTool --> Queue["LiveAgentQueue"]
    Queue --> State["live_tasks/{task_id}/state.json"]
    Queue --> Worker["live-agent-worker"]
    Worker --> Backend["backend LoopAgent"]
    Backend --> State
    State --> TasksAPI["GET /tasks/live_queue"]
```

#### LiveModel 架构

```mermaid
flowchart LR
    Realtime["Realtime client"] --> LiveModel["LiveModel"]
    Realtime --> ClientTools["client-provided function tools"]
    ClientTools --> LiveModel
    LiveModel --> Provider["Realtime/backend LLM Provider"]
    Provider --> Call{"function call?"}
    Call -- yes --> ClientExec["client executes tool"]
    ClientExec --> Output["function_call_output"]
    Output --> LiveModel
    Call -- no --> AudioText["text/audio response events"]
    AudioText --> Realtime
```

## 4. 核心时序图

### 4.1 文档上传到形成知识库

当前实现把“上传文档”和“加入知识库”拆成两个阶段：

1. `/doc/upload_doc` 保存原始文件，并把 `doc_id`、文件位置、hash、store mode 等写入 `documents_{user_id}`。
2. `/kb/knowledge_add` 根据 `doc_id` 读取元数据，启动后台线程解析文档、切 chunk、向知识库写入索引，并把进度写入 `task_{user_id}`。

```mermaid
sequenceDiagram
    autonumber
    actor User as 用户 / WebUI
    participant DocAPI as /doc/upload_doc<br/>doc_api.upload_doc
    participant Store as 本地 docs 或 S3
    participant Meta as database_client<br/>documents_{user_id}
    participant KBAPI as /kb/knowledge_add<br/>kb_api.knowledge_add
    participant Task as task_{user_id}<br/>进度状态
    participant Worker as doc_process_worker<br/>后台线程
    participant Processor as DocProcessor
    participant Parser as Parser<br/>Image/Text/Office/MinerU
    participant Chunker as MarkdownChunker
    participant DBFactory as KnowledgeDBFactory
    participant KBDB as BaseDB 实现<br/>ES/Chroma/Faiss/File
    participant Embed as Embedding/Reranker

    User->>DocAPI: 上传 files + {"user_id"}
    DocAPI->>Store: 保存原始文件
    DocAPI->>Meta: 写入 doc_id、文件名、位置、hash、store_mode
    DocAPI-->>User: 返回 doc_ids
    User->>KBAPI: knowledge_add(user_id, kb_id, doc_ids, start_ends?)
    KBAPI->>Meta: 读取 doc_info
    KBAPI->>Task: 初始化 task_id/progress
    KBAPI->>Worker: 启动后台线程
    KBAPI-->>User: 返回 doc_tasks(status=processing)
    Worker->>Processor: process_doc(doc_id, doc_name, store_mode, location)
    Processor->>Store: 读取本地文件或从 S3 拉取
    Processor->>Parser: 按文件类型解析为 Markdown + images
    Parser-->>Processor: markdown_path, images_dir
    Processor->>Chunker: 按 Markdown 标题和文本规则切 chunk
    Chunker-->>Processor: chunks + header/position metadata
    Processor-->>Worker: Document(content, metadata)[]
    Worker->>Task: progress=80%, 开始写入知识库
    Worker->>DBFactory: 根据 config 创建/复用知识库 DB
    DBFactory-->>Worker: BaseDB 实例
    Worker->>KBDB: add_texts(kb_id, doc_id, chunks)
    KBDB->>Embed: 生成文本/图片向量，可选 rerank 配置
    KBDB-->>Task: 回调写入索引进度
    KBDB-->>Worker: 写入完成
    User->>KBAPI: knowledge_tasks_info(task_ids)
    KBAPI->>Task: 读取进度
    KBAPI-->>User: 返回 progress/progress_msg
```

### 4.2 向量化处理与索引构建设计

知识库入库阶段的核心目标是把 `DocProcessor` 输出的结构化 chunk 转换为可检索的索引记录。当前实现由 `BaseDB.add_texts()` 约定入口，各后端负责具体索引形态：`ElasticSearchDB` 写入 dense vector mapping 与文本字段，`ChromaDB` 写入 text/image/filename collection，`FaissDB` 持久化 JSON 状态并重建本地 FAISS 索引，`FileDB` 在无 embedding 配置时作为降级检索后端。

```mermaid
flowchart TB
    Worker["doc_process_worker<br/>后台入库任务"] --> Chunks["Document[]<br/>content + metadata"]
    Chunks --> DBFactory["KnowledgeDBFactory<br/>按 config.knowledge_base.type 选择后端"]
    DBFactory --> BaseDB["BaseDB.add_texts(kb_id, doc_id, chunks)"]

    BaseDB --> Batch["split_batch<br/>按 embedding.params.batch_size 分批"]
    Batch --> TextEmbed["OpenAICompatibleEmbedding.embed_documents<br/>chunk content -> content_vector"]
    Batch --> FileNameEmbed["filename -> file_name_vector<br/>用于按文件名召回"]
    Batch --> ImageCheck{"metadata.images<br/>且 image embedding 可用?"}
    ImageCheck -- yes --> ImageLoad["本地/S3 读取图片 bytes"]
    ImageLoad --> ImageEmbed["OpenAICompatibleImageEmbedding.embed_images<br/>image -> picture_vector"]
    ImageCheck -- no --> SkipImage["跳过图片向量"]

    TextEmbed --> Record["索引记录<br/>record_id / chunk_id / doc_id / kb_id / metadata"]
    FileNameEmbed --> Record
    ImageEmbed --> ImageRecord["图片索引记录<br/>parent_record_id + image metadata"]

    Record --> Backend{"知识库后端"}
    ImageRecord --> Backend
    Backend --> ES["ElasticSearch<br/>dense_vector + keyword/match 字段"]
    Backend --> Chroma["Chroma<br/>text / filename / image collections"]
    Backend --> Faiss["Faiss<br/>state.json + text/filename/image index files"]
    Backend --> File["File<br/>无向量配置时的轻量降级"]

    ES --> Progress["callback 更新 task_{user_id}<br/>80%-100% 入库进度"]
    Chroma --> Progress
    Faiss --> Progress
    File --> Progress
```

设计要点：

- **统一入口**：`doc_process_worker` 只关心 chunk 抽取和 `knowledge_db.add_texts()` 调用，向量化、索引字段、持久化格式由具体 `BaseDB` 子类封装。
- **文本向量**：每个 chunk 的 `content` 通过 `OpenAICompatibleEmbedding.embed_documents()` 生成 `content_vector`，维度从配置中的 `dimensions` / `dimension` / `embedding_dim` 读取；缺省时可探测一次 query embedding 长度。
- **文件名向量**：入库时额外对短文件名生成 `file_name_vector`，使“按文档名称找资料”不完全依赖正文命中。
- **图片向量**：`DocProcessor` 会把 chunk 内图片引用写入 metadata；当 `doc_processor.index_images` 开启且 image embedding 已配置时，后端从本地或 S3 读取图片并生成 `picture_vector`，支持 `/kb/knowledge_retrieval_picture`。
- **后端差异**：ElasticSearch 通过 `dense_vector` mapping 构建向量索引并保留文本 match 查询；Chroma 分 collection 保存正文、文件名和图片向量；Faiss 保存结构化记录后重建 `text`、`filename`、`image` 三类本地索引；无 embedding 配置时 `KnowledgeDBFactory` 会把非 `file` 后端降级为 `FileDB`。
- **进度与一致性**：解析阶段占任务进度的前 80%，索引阶段通过 `add_texts()` callback 映射到 80%-100%；删除或更新 chunk/doc/kb 时，对应后端负责清理记录并重建或删除索引。

检索侧复用同一组索引结构：

```mermaid
flowchart LR
    Query["用户 query / 图片 query"] --> RetrievalType{"retrieval_type"}
    RetrievalType -- vector --> QueryEmbed["生成 query embedding"]
    RetrievalType -- keyword --> Keyword["关键词 / match 查询"]
    RetrievalType -- hybrid --> Both["向量召回 + 关键词召回"]
    Both --> QueryEmbed
    Both --> Keyword
    QueryEmbed --> VectorIndex["content_vector / file_name_vector / picture_vector 索引"]
    Keyword --> TextIndex["content + filename + 章节元数据"]
    VectorIndex --> Candidates["候选 Chunk"]
    TextIndex --> Candidates
    Candidates --> Filter["doc_ids / metadata / 有效期过滤"]
    Filter --> Dedupe["chunk_id 去重"]
    Dedupe --> Rerank["可选 OpenAICompatibleReranker"]
    Rerank --> TopK["top_k + retrieval_threshold"]
    TopK --> Reference["reference_list + reference_len"]
```

### 4.3 会话文档上下文注入

`/doc/session_context_add` 不会写入知识库，而是把已上传文档解析为当前会话的 `session_context` 历史记录，供本次对话上下文使用。

```mermaid
sequenceDiagram
    autonumber
    actor User as 用户 / WebUI
    participant API as /doc/session_context_add
    participant SessionDocs as common.session_documents
    participant Meta as database_client<br/>documents_{user_id}
    participant Parser as PDF/Text/Office/Image 提取
    participant History as history.append_history_record
    participant Session as session_store

    User->>API: user_id, session_id, doc_ids, attachments
    API->>SessionDocs: add_docs_to_session_context
    SessionDocs->>Meta: 读取 doc_info
    SessionDocs->>Parser: 抽取文本或生成附件说明
    Parser-->>SessionDocs: 文档上下文 Markdown
    SessionDocs->>History: 写入 type=session_context
    History->>Session: 同步写入结构化会话
    History-->>SessionDocs: history.jsonl 兼容写入
    SessionDocs-->>API: docs(status, char_count, message)
    API-->>User: SessionContextAddResponse
```

### 4.4 RAG/工具对话流

```mermaid
sequenceDiagram
    autonumber
    actor User as 用户 / WebUI
    participant ChatAPI as /chat/interact_chat
    participant App as InteractiveApp
    participant AM as AgentsManager
    participant Agent as LoopAgent / RAGAgent / LLMAgent
    participant Session as session_store + history
    participant LLM as LLM Provider
    participant Tools as ToolsManager
    participant KB as KBSearchTool / KnowledgeDB

    User->>ChatAPI: AppRequestMessage(session_id, agent_name, message, history)
    ChatAPI->>App: 创建 InteractiveApp
    App->>Session: update_session_metadata
    App->>AM: load_agent(agent_name, user_id, session_id, args)
    AM-->>App: Agent 实例
    App->>Agent: generate(query, history)
    Agent->>Session: 写入用户消息、system prompt 历史
    Agent->>LLM: 发送 messages + tool schema
    alt 模型决定调用知识库
        LLM-->>Agent: tool_call(kb_search_tool)
        Agent->>Tools: 匹配工具
        Tools->>KB: retrieve(user_id, kb_id, query, top_k)
        KB-->>Agent: reference_list
        Agent->>Session: append_session_tool_result
        Agent->>LLM: 带检索结果继续生成
    else 模型直接回答
        LLM-->>Agent: 文本 chunk
    end
    Agent-->>App: ChunkMessage 流
    App->>Session: 写入 assistant/final_result
    App-->>ChatAPI: SSE text/event-stream
    ChatAPI-->>User: 流式展示
```

### 4.5 工作流智能体保存与执行

工作流是普通 Agent 配置，`agent_class` 为 `WorkflowAgent`。WebUI 工作流页面从 `/agent/get_agents` 过滤这类配置，把可视化图保存回 Agent API，执行时复用 `/chat/interact_chat`。

```mermaid
sequenceDiagram
    autonumber
    actor User as 用户 / WebUI Workflows
    participant AgentAPI as /agent APIs<br/>agent_api
    participant AM as AgentsManager
    participant Workspace as workspace/{user_id}/agents
    participant ChatAPI as /chat/interact_chat
    participant App as InteractiveApp
    participant WFAgent as WorkflowAgent
    participant Parser as WorkflowParser
    participant Runner as WorkflowRunner
    participant Executor as WorkflowNodeExecutor
    participant Context as WorkflowRuntimeContext
    participant Nodes as WorkflowNode<br/>llm/kb/tool/agent/doc/router
    participant RunState as workflow_runs/{run_id}.json

    User->>AgentAPI: get_agents(user_id)
    AgentAPI->>AM: load_all_agents_configs()
    AM->>Workspace: 读取 YAML 配置
    AgentAPI-->>User: 返回包含 WorkflowAgent 的配置
    User->>AgentAPI: create/update agent_config.workflow
    AgentAPI->>AM: save_agent(agent_config, agent_name)
    AM->>Workspace: 写入 WorkflowAgent YAML
    User->>ChatAPI: interact_chat(agent_name, message, agent_args?)
    ChatAPI->>App: 创建 InteractiveApp
    App->>AM: load_agent(agent_name, user_id, session_id, args)
    AM-->>App: WorkflowAgent 实例
    App->>WFAgent: generate(query, history)
    WFAgent->>Parser: 解析 workflow start/max_steps/nodes/output
    WFAgent->>Runner: 执行归一化后的定义
    Runner->>Context: 初始化 query/input/history/run_id 变量
    Context->>RunState: 持久化 status=running
    loop 最多 max_steps 步
        Runner->>Executor: execute(current_node)
        Executor->>Nodes: 按 type 别名实例化节点
        Nodes-->>Executor: NodeResult(output,next,stop,streamed_final_output)
        Executor->>Context: 保存 node_id 和 output_key 变量
        Context->>RunState: 持久化 step 状态和 output preview
        Runner-->>App: intermediate_chunk [workflow] node started/completed
    end
    Runner-->>App: final_chunk answer 或 last/output template
    Context->>RunState: 持久化 completed/paused/failed
    App-->>ChatAPI: SSE stream
    ChatAPI-->>User: 工作流进度和最终输出
```

### 4.6 LiveAgent 前台分流与后台队列

`LiveAgent` 是面向实时聊天和语音场景的低延迟前台智能体。它继承 `LoopAgent` 的工具循环，但 `from_config()` 会始终注入 `live_task_queue` 工具，并在系统提示中追加队列策略：简单对话直接回答，复杂的多步骤、工具、文档、实时信息类请求排入后台，由后端智能体继续处理。内置配置默认通过 `loop_agent_name` 把后台任务交给 `loop_agent`。

队列调度本身在当前进程内运行，但任务状态会持久化到 `workspace/{user_id}/live_tasks/{task_id}/state.json`，因此任务可以被查询，并在服务启动后重新放回队列。FastAPI lifespan 会通过 `live_agent_queue.start()` 启动 worker 池。

```mermaid
sequenceDiagram
    autonumber
    actor User as 用户 / WebUI 或语音
    participant ChatAPI as /chat/interact_chat<br/>或 BiStreamingApp 单轮
    participant App as InteractiveApp / BiStreamingApp
    participant AM as AgentsManager
    participant Live as LiveAgent
    participant LLM as LLM Provider
    participant Tool as LiveTaskQueueTool<br/>live_task_queue
    participant Queue as LiveAgentQueue
    participant State as live_tasks/{task_id}/state.json
    participant Session as session_store
    participant Worker as live-agent-worker
    participant Backend as 后台 LoopAgent<br/>loop_agent_name
    participant TasksAPI as /tasks/live_queue

    User->>ChatAPI: 向 live_agent 发送消息
    ChatAPI->>App: 创建或复用应用会话
    App->>AM: load_agent(live_agent, user_id, session_id, args)
    AM->>Live: from_config 注入 live_task_queue
    App->>Live: generate(query, history)
    Live->>LLM: messages + 队列策略 + live_task_queue schema
    alt 简单请求
        LLM-->>Live: 直接文本
        Live-->>App: final_chunk
        App-->>User: 立即回答
    else 复杂请求
        LLM-->>Live: tool_call(live_task_queue)
        Live->>Tool: execute(task, name, user_id, session_id, agent_name, agent_args, history)
        Tool->>Queue: enqueue(...)
        Queue->>State: 写入 status=queued、任务元数据、history、agent_args
        Queue->>Session: 创建 live_task 会话 metadata
        Tool-->>Live: ToolResult(task summary JSON)
        Live-->>App: 简短确认 final_chunk
        App-->>User: 告知任务已开始
        Queue->>Worker: 分发队列任务
        Worker->>State: 更新 status=running
        Worker->>AM: load_agent(agent_name, task_session_id, agent_args)
        AM-->>Worker: 后台智能体
        Worker->>Backend: generate(task, history)
        Backend-->>Worker: intermediate trace + final chunks
        Worker->>State: 追加 trace 并写入最终 result
        Worker->>State: 更新 status=completed 或 failed
    end
    User->>TasksAPI: list_live_queue(user_id, session_id?)
    TasksAPI->>Queue: list_tasks()
    Queue->>State: 读取持久化任务状态
    TasksAPI-->>User: 返回 queued/running/completed/failed 任务及 trace/result
```

重要运行细节：

- `LiveAgent` 默认 `max_iterations=3`，会抑制工具迭代文本，关闭本次 LLM 调用的 reasoning，并在 `live_task_queue` 成功后停止前台循环。
- `LoopAgent._execute_tool()` 会在调用 `live_task_queue` 前自动补齐 `user_id`、`session_id`、目标 `agent_name`、过滤后的 `agent_args` 和当前聊天历史。
- `LiveTaskQueueTool` 会拒绝 `agent_args.live_queue_depth >= 1` 的嵌套排队请求。
- 队列 worker 会创建独立任务会话，metadata 包含 `session_type=live_task`、`live_task_id`、`parent_session_id` 和后台 `agent_name`。
- worker 会把中间文本/推理 chunk 记录为任务 `trace`，把文本型 `final_chunk` 拼接为 `result`，抑制裸工具参数 JSON，并在失败状态中记录错误和 traceback。
- 删除会话历史时会通过 `delete_live_tasks_for_session()` 级联删除匹配的 live task 状态和任务会话。

### 4.7 双向语音会话流

```mermaid
sequenceDiagram
    autonumber
    actor User as 用户 / WebUI
    participant WS as /chat/bi_streaming_chat
    participant App as BiStreamingApp
    participant ASR as BaseASRClient
    participant Agent as Agent
    participant TTS as BaseTTSClient

    User->>WS: 建立 WebSocket
    WS->>App: BiStreamingApp.run()
    User->>App: 发送音频 chunk / audio_end
    App->>ASR: recognize_stream / commit_audio
    ASR-->>App: ASR 文本
    App->>Agent: generate(query, history)
    Agent-->>App: 文本/推理 chunk
    App->>TTS: 按句子合成语音
    TTS-->>App: PCM/audio chunk
    App-->>User: 文本 chunk + 音频 chunk
```

## 5. 模块 UML 类图

### 5.1 Agent 模块

```mermaid
classDiagram
    class AgentsManager {
        +load_agent_config(agent_name)
        +load_all_agents_configs()
        +load_agent(agent_name, user_id, session_id, args)
        +create_agent(agent_config, user_id, session_id, args)
    }

    class BaseAgent {
        <<abstract>>
        +user_id
        +session_id
        +name
        +tools
        +sub_agents
        +generate(query, history)
        +from_config(config, user_id, session_id, args)
    }

    class LLMAgent {
        +generate(query, history)
    }
    class RAGAgent {
        +generate(query, history)
    }
    class LoopAgent {
        +generate(query, history)
        +decide_termination(query, history_messages)
        +make_summary(query, system_instruction, history_messages)
    }
    class LiveAgent {
        +generate(query, history)
    }
    class LiveModel {
        +set_realtime_tools(tools, tool_choice)
        +add_function_call_output(call_id, output)
        +generate(query, history)
    }
    class WorkflowAgent {
        +workflow
        +generate(query, history)
        +from_config(config, user_id, session_id, args)
    }
    class TaskAgent
    class Memory
    class BaseLLMProvider
    class OpenAIProvider
    class DeepSeekProvider
    class QwenProvider
    class VLLMProvider
    class CodexProvider

    AgentsManager ..> BaseAgent : instantiate
    BaseAgent <|-- LLMAgent
    BaseAgent <|-- RAGAgent
    BaseAgent <|-- LoopAgent
    BaseAgent <|-- WorkflowAgent
    BaseAgent <|-- LiveAgent
    BaseAgent <|-- LiveModel
    LoopAgent <|-- TaskAgent
    BaseAgent o-- Memory
    BaseAgent ..> BaseLLMProvider
    BaseLLMProvider <|-- OpenAIProvider
    OpenAIProvider <|-- DeepSeekProvider
    OpenAIProvider <|-- QwenProvider
    OpenAIProvider <|-- VLLMProvider
    OpenAIProvider <|-- CodexProvider
```

### 5.2 工作流运行时模块

```mermaid
classDiagram
    class WorkflowAgent {
        +workflow
        +generate(query, history)
    }
    class WorkflowParser {
        +parse(workflow, args)
        +normalize_nodes(workflow)
        +coerce_positive_int(value, fallback, minimum, maximum)
    }
    class WorkflowDefinition {
        +raw
        +start_node
        +max_steps
        +nodes
        +output_template
    }
    class WorkflowRunner {
        +max_steps
        +run(query, history)
    }
    class WorkflowNodeExecutor {
        +create_node(node_id, config)
        +execute(node_id, config, context)
    }
    class WorkflowRuntimeContext {
        +variables
        +render_template(value)
        +lookup_value(expression)
        +store_output(node_id, node, output)
        +persist_workflow_state(state)
        +emit_step(node_id, status, detail)
    }
    class WorkflowNode {
        <<abstract>>
        +node_types
        +run(context)
        +execute(context)
        +default_next()
    }
    class NodeResult {
        +output
        +next_node
        +should_stop
        +streamed_final_output
    }
    class StartNode
    class LlmNode
    class KnowledgeSearchNode
    class ToolNode
    class AgentNode
    class DocumentParseNode
    class RouterNode
    class TemplateNode
    class VariableAssignerNode
    class AnswerNode
    class HumanInputNode

    WorkflowAgent o-- WorkflowRunner
    WorkflowRunner o-- WorkflowParser
    WorkflowParser ..> WorkflowDefinition
    WorkflowRunner o-- WorkflowNodeExecutor
    WorkflowRunner ..> WorkflowRuntimeContext
    WorkflowNodeExecutor ..> WorkflowNode
    WorkflowNodeExecutor ..> NodeResult
    WorkflowRuntimeContext ..> NodeResult
    WorkflowNode <|-- StartNode
    WorkflowNode <|-- LlmNode
    WorkflowNode <|-- KnowledgeSearchNode
    WorkflowNode <|-- ToolNode
    WorkflowNode <|-- AgentNode
    WorkflowNode <|-- DocumentParseNode
    WorkflowNode <|-- RouterNode
    WorkflowNode <|-- TemplateNode
    WorkflowNode <|-- VariableAssignerNode
    WorkflowNode <|-- AnswerNode
    WorkflowNode <|-- HumanInputNode
```

### 5.3 LiveAgent 队列模块

```mermaid
classDiagram
    class LiveAgent {
        +from_config(config, user_id, session_id, args)
        +generate(query, history)
        -_with_live_task_queue_tool(config)
        -_get_context(query, use_emotion, language)
        -_call_llm(messages, stream, with_tools, response_format)
    }
    class LoopAgent {
        +generate(query, history)
        -_execute_tool(tool_call)
    }
    class LiveTaskQueueTool {
        +name = "live_task_queue"
        +parameters
        +execute(task, name, user_id, session_id, agent_name, agent_args, history)
    }
    class LiveAgentQueue {
        +start()
        +enqueue(user_id, session_id, task, name, agent_name, agent_args, history)
        +list_tasks(user_id, limit, session_id)
        +get_task(user_id, task_id)
        -_worker_loop()
        -_run_task(user_id, task_id)
        -_public_task(state)
    }
    class AgentsManager {
        +load_agent(agent_name, user_id, session_id, args)
    }
    class SessionStore {
        +update_session_metadata()
        +delete_session_record()
    }
    class LiveModel {
        +set_realtime_tools(tools, tool_choice)
        +add_function_call_output(call_id, output)
        +generate(query, history)
    }
    class LLMAgent

    LoopAgent <|-- LiveAgent
    LLMAgent <|-- LiveModel
    LiveAgent ..> LiveTaskQueueTool : 自动注入工具
    LoopAgent ..> LiveTaskQueueTool : 执行工具调用
    LiveTaskQueueTool ..> LiveAgentQueue : enqueue
    LiveAgentQueue ..> AgentsManager : 加载后台智能体
    LiveAgentQueue ..> SessionStore : 任务会话 metadata
    LiveAgentQueue ..> LoopAgent : worker 执行目标智能体
```

`LiveModel` 相关但职责不同：它是面向 realtime 的 `LLMAgent`，会把客户端提供的 function tools 暴露给模型。工具由 realtime 客户端执行，不走服务端 `ToolsManager`；`LiveAgent` 则通过服务端 `live_task_queue` 工具把复杂工作延后到后台队列。

### 5.4 应用层与消息模型

```mermaid
classDiagram
    class AppFactory {
        +load_app(app_type, req)
    }
    class BaseApp {
        <<abstract>>
        +_get_asr_client()
        +_get_tts_client()
        +run()
        +stop()
        +close()
    }
    class InteractiveApp {
        +run()
        +listen()
        +on_asr_message(message)
        +on_tts_message(message)
    }
    class BiStreamingApp {
        +run()
        +handle_message()
        +on_asr_message(message)
        +on_tts_message(message)
    }
    class AppRequestMessage {
        +user_id
        +session_id
        +agent_name
        +response_type
        +message
        +history
    }
    class AppResponseMessage {
        +user_id
        +session_id
        +agent_name
        +chunk_message
    }
    class Message {
        +text
        +audio
        +image
    }
    class ChunkMessage {
        +chunk_type
        +data_type
        +content
        +agent_name
    }

    AppFactory ..> InteractiveApp
    AppFactory ..> BiStreamingApp
    BaseApp <|-- InteractiveApp
    BaseApp <|-- BiStreamingApp
    InteractiveApp ..> AppRequestMessage
    InteractiveApp ..> AppResponseMessage
    BiStreamingApp ..> AppRequestMessage
    BiStreamingApp ..> AppResponseMessage
    AppRequestMessage o-- Message
    AppResponseMessage o-- ChunkMessage
```

### 5.5 工具、Skills 与 MCP 模块

```mermaid
classDiagram
    class ToolsManager {
        +get_instance(user_id, refresh)
        +get_tools(tool_names)
        +save_tool(tool_name, tool_content)
        +delete_tool(tool_name)
        +upload_skill_archive(archive_name, archive_bytes)
        +update_mcp_config(mcp_config)
    }
    class BaseTool {
        <<abstract>>
        +name
        +description
        +parameters
        +execute()
        +to_openai_schema()
        +to_anthropic_schema()
    }
    class ToolResult {
        +success
        +content
        +error
    }
    class SkillsManager
    class SkillTool
    class McpManager
    class McpClient
    class McpTool
    class KBSearchTool
    class CodeTool
    class ShellTool
    class SpawnTool
    class CronTool
    class LiveTaskQueueTool
    class ReadFileTool
    class WriteFileTool
    class EditFileTool
    class ListDirTool

    ToolsManager o-- BaseTool
    ToolsManager o-- SkillsManager
    ToolsManager o-- McpManager
    BaseTool <|-- SkillTool
    BaseTool <|-- McpTool
    BaseTool <|-- KBSearchTool
    BaseTool <|-- CodeTool
    BaseTool <|-- ShellTool
    BaseTool <|-- SpawnTool
    BaseTool <|-- CronTool
    BaseTool <|-- LiveTaskQueueTool
    BaseTool <|-- ReadFileTool
    BaseTool <|-- WriteFileTool
    BaseTool <|-- EditFileTool
    BaseTool <|-- ListDirTool
    BaseTool ..> ToolResult
    SkillsManager ..> SkillTool
    McpManager o-- McpClient
    McpManager ..> McpTool
    McpTool o-- McpClient
```

### 5.6 文档处理与知识库模块

```mermaid
classDiagram
    class DocProcessor {
        +get_chunks()
        -_read_doc_to_local()
        -_upload_doc_to_s3(md_path, images_dir)
        -_form_meta_data(chunk, md_path, images, images_dir)
    }
    class Document {
        +content
        +metadata
    }
    class ImageParser
    class TextParser
    class OfficeParser
    class MinerUParser
    class MarkdownChunker
    class MarkdownHeaderTextSplitter
    class RecursiveCharacterTextSplitter

    class KnowledgeDBFactory {
        +create_knowledge_db(knowledge_db_type, kwargs)
    }
    class BaseDB {
        <<abstract>>
        +add_texts(kb_id, doc_id, chunks, callback)
        +search(query, k, kwargs)
        +delete(ids, kwargs)
        +get_all_doc_ids(kb_id)
        -_init_embedding()
        -_init_image_embedding()
        -_init_reranker()
    }
    class ElasticSearchDB
    class ChromaDB
    class FaissDB
    class FileDB
    class OpenAICompatibleEmbedding
    class OpenAICompatibleImageEmbedding
    class OpenAICompatibleReranker
    class KnowledgeBaseClient

    DocProcessor ..> ImageParser
    DocProcessor ..> TextParser
    DocProcessor ..> OfficeParser
    DocProcessor ..> MinerUParser
    DocProcessor o-- MarkdownChunker
    MarkdownChunker ..> MarkdownHeaderTextSplitter
    MarkdownChunker ..> RecursiveCharacterTextSplitter
    DocProcessor ..> Document
    KnowledgeDBFactory ..> BaseDB
    BaseDB <|-- ElasticSearchDB
    BaseDB <|-- ChromaDB
    BaseDB <|-- FaissDB
    BaseDB <|-- FileDB
    BaseDB o-- OpenAICompatibleEmbedding
    BaseDB o-- OpenAICompatibleImageEmbedding
    BaseDB o-- OpenAICompatibleReranker
    KnowledgeBaseClient ..> BaseDB : HTTP API client
```

### 5.7 音频模块

```mermaid
classDiagram
    class AudioClientFactory {
        +load_asr_client(callback, overrides)
        +release_asr_client(client)
        +load_tts_client(callback, overrides)
        +release_tts_client(client)
        +shutdown_all()
    }
    class BaseASRClient {
        <<abstract>>
        +open()
        +start()
        +stop()
        +close()
        +recognize_stream(audio_data)
        +commit_audio(force)
        +recognize(audio_data)
    }
    class BaseTTSClient {
        <<abstract>>
        +open()
        +start()
        +stop()
        +close()
        +synthesize_stream(tts_messages)
        +synthesize(tts_messages)
    }
    class AliQwenAsrClient
    class AliQwenStreamAsrClient
    class OpenAIAsrClient
    class AliQwenTtsClient
    class AliQwenStreamTtsClient
    class OpenAITtsClient
    class AsrOutputMessage
    class TtsInputMessage
    class TtsOutputMessage

    AudioClientFactory ..> BaseASRClient
    AudioClientFactory ..> BaseTTSClient
    BaseASRClient <|-- AliQwenAsrClient
    BaseASRClient <|-- AliQwenStreamAsrClient
    BaseASRClient <|-- OpenAIAsrClient
    BaseTTSClient <|-- AliQwenTtsClient
    BaseTTSClient <|-- AliQwenStreamTtsClient
    BaseTTSClient <|-- OpenAITtsClient
    BaseASRClient ..> AsrOutputMessage
    BaseTTSClient ..> TtsInputMessage
    BaseTTSClient ..> TtsOutputMessage
```

### 5.8 公共存储、历史与会话模块

```mermaid
classDiagram
    class SQLiteClient {
        +hset()
        +hget()
        +hgetall()
        +hdel()
        +sadd()
        +smembers()
        +srem()
    }
    class RedisClient {
        +hset()
        +hget()
        +hgetall()
        +hdel()
        +sadd()
        +smembers()
        +srem()
    }
    class S3Conn {
        +put(bucket, key, data)
        +get(bucket, key)
        +get_obj(path)
        +obj_exist(bucket, key)
        +rm(bucket, key)
    }
    class SessionContextDoc {
        +doc_id
        +filename
        +status
        +char_count
        +message
    }
    class SessionContextAddResponse {
        +docs
    }
    class HistoryAPI {
        +append_history_api()
        +get_history_api()
        +get_history_sessions_api()
        +delete_history_api()
    }
    class session_store {
        +append_session_message()
        +append_session_tool_calls()
        +append_session_tool_result()
        +append_history_record_to_session()
        +history_records_from_session()
        +list_session_ids()
        +delete_session_record()
    }
    class history {
        +append_history_record()
        +load_history_records()
        +list_history_sessions()
        +delete_history_records()
    }

    HistoryAPI ..> history
    history ..> session_store
    SessionContextAddResponse o-- SessionContextDoc
    history ..> SQLiteClient
    history ..> RedisClient
    session_store ..> S3Conn
```

## 6. 接口与数据流说明

### 6.1 文档相关接口

| 接口 | 作用 | 主要数据落点 |
| --- | --- | --- |
| `POST /doc/upload_doc` | 上传原始文件，生成 `doc_id` | `workspace/{user_id}/docs` 或 S3；`documents_{user_id}` |
| `POST /doc/session_context_add` | 把文档内容加入当前会话上下文 | `session_store`、`history.jsonl` |
| `POST /kb/knowledge_add` | 异步解析文档并写入知识库 | `task_{user_id}`、知识库 DB |
| `POST /kb/knowledge_tasks_info` | 查询文档入库任务进度 | `task_{user_id}` |
| `POST /kb/knowledge_retrieval` | 文本检索知识库 | 知识库 DB |
| `POST /kb/knowledge_retrieval_picture` | 图片检索知识库 | 知识库 DB + image embedding |

### 6.2 会话与历史

- `session_store` 是结构化会话记录，包含 messages、events、metadata、usage 等。
- `history.py` 兼容历史 JSONL，并在默认路径下同时调用 `append_history_record_to_session()`。
- WebUI 历史页通过 `/history/sessions` 和 `/history/records` 浏览会话；聊天页打开历史会话后再加载历史内容。

### 6.3 Agent 配置加载

1. `AgentsManager` 初始化时按 `user_id` 同步内置 agents 到用户 workspace。
2. 运行时只从用户 workspace 查找 Agent 配置。
3. 用户同名配置可覆盖内置默认值。
4. `agent_class` 决定实例化 `LLMAgent`、`RAGAgent`、`LoopAgent`、`WorkflowAgent`、`LiveAgent` 等类型。

### 6.4 工作流数据流

- 工作流保存为普通 Agent YAML 配置，位于 `workspace/{user_id}/agents`；工作流图是 `WorkflowAgent` 配置里的 `workflow` 对象。
- `src/webui/src/pages/WorkflowsPage.tsx` 只列出 `agent_class` 为 `WorkflowAgent` 的 Agent 配置，可视化编辑图结构，把节点坐标写入每个节点的 `ui` 字段，并通过 `/agent/create_agents` 或 `/agent/update_agents` 保存。
- `WorkflowParser` 接受对象或数组形式的 `nodes`，使用 `workflow.start` 或第一个节点作为入口，并把 `max_steps` 限制在 `1-100`。
- `WorkflowRuntimeContext` 初始化 `query`、`input`、`history`、`run_id`，每个节点输出都会按节点 ID 和可选 `output_key` 保存变量，模板支持 `{{variable}}`、点路径和列表下标。
- `WorkflowRunner` 把每次执行状态持久化到 `workspace/{user_id}/workflow_runs/{run_id}.json`，内容包括状态、当前节点、步骤历史、变量、输出预览、错误和时间戳。
- 运行时使用 `intermediate_chunk` 返回 `[workflow] <node> started/completed` 事件，使用 `final_chunk` 返回流式 LLM 输出或最终答案。

### 6.5 LiveAgent 数据流

- 内置 `resource/agents/live_agent.yaml` 配置 `agent_class: LiveAgent`、`loop_agent_name: loop_agent`，关闭 thinking/reasoning，并要求前台智能体简单请求直接回答、复杂工作排入队列。
- `LiveAgent.from_config()` 会始终注入 `live_task_queue` 工具并忽略 `sub_agents`；委托由队列完成，而不是进程内子智能体完成。
- `live_task_queue` 会在 `workspace/{user_id}/live_tasks/{task_id}/state.json` 创建任务状态，创建结构化任务会话，并把 `(user_id, task_id)` 放入当前进程的 worker 队列。
- worker 使用独立 `session_id` 加载目标后台智能体，通常是 `loop_agent`，并把 `agent_args.live_queue_depth` 加一以防止嵌套排队。
- 任务状态从 `queued` 到 `running`，最终进入 `completed` 或 `failed`；公开任务数据包含 `task_id`、`name`、`task`、`status`、后台 `agent_name`、任务/父会话、时间戳、`result`、`error` 和过滤后的 `trace`。
- WebUI 或其他客户端通过 `GET /tasks/live_queue?user_id=<user_id>&session_id=<可选父会话>` 读取 LiveAgent 队列状态。

## 7. 扩展点

- 新增 Agent：添加 YAML 配置，并确保 `name`、`agent_class`、`instruction` 等字段完整。
- 新增工具：继承 `BaseTool`，实现 `name`、`description`、`parameters`、`execute()`。
- 新增 Skill：上传符合规范的 Skill 包，由 `SkillsManager` 转换为 `SkillTool`。
- 新增 MCP：配置 MCP server，由 `McpManager` 暴露为 `McpTool`。
- 新增知识库后端：实现 `BaseDB` 子类，并注册到 `KnowledgeDBFactory.KnowledgeDBDict`。
- 新增音频 provider：实现 `BaseASRClient` 或 `BaseTTSClient` 子类，并在 `AudioClientFactory` 中接入。
