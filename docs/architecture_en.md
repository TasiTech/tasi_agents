# Architecture Design

[Back to Home](../README_EN.md) | [English](architecture_en.md) | [中文](architecture.md)

This document describes the runtime boundaries, core sequences, and class relationships in TASI Agents. See the [README](../README_EN.md) for an overview and startup steps.

## 1. Design Overview

TASI Agents is a multi-user agent platform for server and private-network deployments. FastAPI is the service entry point. `InteractiveApp` and `BiStreamingApp` wrap application sessions, and `AgentsManager` loads agent definitions from the user's workspace. Dedicated modules manage tools, knowledge bases, audio, and session storage.

Core principles:

- **Per-user isolation**: `workspace/{user_id}` stores agents, docs, kbs, history, mem, tools, skills, mcps, and other runtime resources.
- **Config-driven runtime**: Models, knowledge bases, audio, Agents, workflow nodes, and tools are primarily driven by YAML files or `config.yaml`.
- **Shared application layer**: REST, SSE, WebSocket, and CLI entries converge on `src/apps` and `src/agent`.
- **Replaceable capabilities**: Knowledge DBs, embedding/rerank, LLM providers, ASR/TTS providers, Tools/MCP/Skills all have factory or manager abstractions.

## 2. Runtime Architecture

`src/app.py` creates the FastAPI application and registers `/chat`, `/doc`, `/kb`, `/agent`, `/history`, `/tasks`, `/settings`, `/user`, and other routers. Chat routes enter the app layer; system-management routes enter `src/api/sys_api`; the Agent runtime connects to models, tools, knowledge bases, memory, and session storage.

WebUI chat creates background runs through `src/agent/runtime`, which manages approvals, cancellation, and event replay on the platform. In managed deployments, `src/agent/vm/routing.py` keeps tool-free LLM chat and read-only RAG on the API side and sends Loop, Live, and Workflow tool tasks to the execution backend. The controller in `src/agent/vm` runs tool-enabled agents in per-user isolation with platform-mediated model calls and authorized retrieval. The diagram below and later class diagrams describe the application components. See the [README architecture diagram](../README_EN.md#architecture) for the deployment layout.

```mermaid
flowchart TB
    subgraph Client["Client / Access Layer"]
        WebUI["React WebUI<br/>src/webui"]
        CLI["CLI<br/>src/cli"]
        ThirdParty["External Systems<br/>REST / WebSocket"]
    end

    subgraph FastAPI["FastAPI Service<br/>src/app.py"]
        Routers["routers<br/>/chat /doc /kb /agent /history /tasks /settings /user"]
        ChatAPI["chat_api<br/>interact_chat / bi_streaming_chat"]
        SysAPI["sys_api<br/>doc_api / kb_api / agent_api / history_api / tasks_api"]
        Lifespan["lifespan<br/>reload config / default admin / cron / live queue"]
    end

    subgraph Apps["Application Layer<br/>src/apps"]
        Interactive["InteractiveApp<br/>single-request streaming chat"]
        BiStreaming["BiStreamingApp<br/>full-duplex voice streaming"]
    end

    subgraph AgentRuntime["Agent Runtime<br/>src/agent"]
        AgentsManager["AgentsManager<br/>loads user Agent configs"]
        BaseAgent["BaseAgent"]
        LoopAgent["LoopAgent"]
        RAGAgent["RAGAgent"]
        LLMAgent["LLMAgent"]
        WorkflowAgent["WorkflowAgent"]
        WorkflowRuntime["WorkflowRuntime<br/>Parser / Runner / Executor / Nodes"]
        LiveAgent["LiveAgent"]
        LiveModel["LiveModel"]
        LiveQueue["LiveAgentQueue<br/>background worker pool"]
        LLMProvider["LLM Providers<br/>OpenAI / DeepSeek / Qwen / vLLM / Codex"]
        Memory["Memory<br/>File / Faiss"]
        Cron["CronService"]
    end

    subgraph Capabilities["Capabilities"]
        Tools["ToolsManager<br/>built-in tools / user tools"]
        Skills["SkillsManager + SkillTool"]
        MCP["McpManager + McpTool"]
        KBTool["KBSearchTool"]
        LiveQueueTool["LiveTaskQueueTool<br/>live_task_queue"]
        Audio["AudioClientFactory<br/>ASR / TTS"]
        DocProcessor["DocProcessor<br/>Parser + MarkdownChunker"]
        KnowledgeDB["KnowledgeDBFactory<br/>ElasticSearch / Chroma / Faiss / File"]
    end

    subgraph Storage["Data and Config"]
        Config["config/config.yaml"]
        Workspace["workspace/{user_id}<br/>agents docs kbs history mem tools skills mcps"]
        SessionStore["session_store JSON<br/>structured sessions"]
        WorkflowRuns["workflow_runs/{run_id}.json<br/>workflow run state"]
        LiveTasks["live_tasks/{task_id}/state.json<br/>queued live work"]
        HistoryJsonl["history.jsonl<br/>compatibility history"]
        MetadataDB["database_client<br/>Redis or SQLite-compatible API"]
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

## 3. Key Module Responsibilities

| Module | Path | Responsibility |
| --- | --- | --- |
| Service entry | `src/app.py`, `src/routers` | FastAPI lifespan, route registration, REST/WebSocket prefixes |
| API business layer | `src/api` | Request/response models and system, document, KB, history, task handlers |
| Application layer | `src/apps` | Wraps requests as chat apps and maintains ASR/TTS, Agent, queues, response streams |
| Agent runtime | `src/agent` | Agent base classes, LLM/RAG/Loop/Live Agents, memory, tools, task queue |
| Background run service | `src/agent/runtime` | Run lifecycle, event replay, approvals, on-demand tool discovery, and usage accounting |
| Isolated execution | `src/agent/vm` | Admission routing, controller, per-user workers, managed images, and file transfer |
| Workflow runtime | `src/agent/workflow_agent.py`, `src/agent/workflow` | `WorkflowAgent` shell plus parser, runner, executor, runtime context, node implementations, stream events, and persisted run state |
| LiveAgent queue runtime | `src/agent/live_agent.py`, `src/agent/live_agent_queue.py`, `src/agent/tools/live_task_queue_tool.py` | Front-door LiveAgent policy, automatic `live_task_queue` tool injection, persisted background task queue, worker execution, trace/result collection |
| Tool system | `src/agent/tools` | Built-in tools, user tools, Skills, MCP tools, schema conversion |
| Document processing | `src/doc_processor` | Parses files into Markdown, image resources, and chunk metadata |
| Knowledge base | `src/knowledge_base` | Knowledge DB factory, retrieval, embedding, image embedding, rerank |
| Audio | `src/audio` | ASR/TTS base classes, clients, lifecycle, provider switching |
| Common infrastructure | `src/common` | Config, logging, database/S3, history, sessions, message models |
| WebUI | `src/webui` | React admin console, chat, history, KB, Agent, Workflows, Settings pages |

### 3.1 Agent and Workflow Architecture Notes

**BaseAgent** uses a shared agent abstraction for common runtime capabilities: user/session identity, model config resolution, LLM provider calls, response-language control, emotion markers, conversation document context, structured session persistence, and optional long-term memory. This layer does not define a complex business flow by itself; it gives `LLMAgent`, `RAGAgent`, `LoopAgent`, `WorkflowAgent`, `LiveAgent`, and `LiveModel` the same model-call and audit boundaries so responses, tool calls, citations, usage, and history can land in the same session system.

**LLMAgent** uses a lightweight single-model streaming architecture. It disables knowledge-base and tool-call paths, builds messages from the system instruction, user input, and provided history, then calls the configured LLM provider directly. This agent fits general Q&A, rewriting, summarization, translation, and small creative tasks that do not need retrieval or external actions. Its text is returned through `final_chunk` and, after completion, persisted to structured session history and optional memory.

**RAGAgent** uses a "retrieve once, then generate once" knowledge-augmented architecture. It first calls `KnowledgeBaseClient` with `kb_id`, `doc_ids`, `top_k`, `retrieval_type`, and `retrieval_threshold`, then injects retrieved context, session attachment sources, and citation rules into the LLM prompt. This agent fits internal policies, document archives, product manuals, and source-grounded Q&A. In `knowledge_base_only` mode, when retrieved context is insufficient, it follows a refusal policy instead of presenting general model knowledge as internal source material.

**LoopAgent** uses a ReAct-style iterative tool-loop architecture. It exposes tool schemas from `ToolsManager` to the LLM, lets the model decide when to call built-in tools, user tools, MCP tools, or KB search, then parses tool calls, executes tools, records tool requests and results, merges citations, and feeds tool output back to the model within `max_iterations`. This agent fits multi-step analysis, file operations, code assistance, external-system actions, and complex tasks that need inspectable intermediate traces. Each tool call is persisted into `session_store` for later review.

**TaskAgent** uses a constrained `LoopAgent` subclass for delegated subtasks, usually created by `spawn_tool` or another parent agent. It applies a focused task prompt, defaults to returning only the useful result for the parent, and uses a lower iteration budget to keep scope contained. This agent fits splitting large work into isolated or parallel subtasks while preserving blockers and partial results.

**WorkflowAgent** uses a config-driven node orchestration architecture. `WorkflowAgent` is the Agent shell; execution is handled by `WorkflowParser`, `WorkflowRunner`, `WorkflowNodeExecutor`, `WorkflowRuntimeContext`, and concrete `WorkflowNode` classes. The workflow lives inside the Agent YAML `workflow` field and supports nodes such as `start`, `llm`, `kb_search`, `tool`, `agent`, `if_else`, `document_parse`, `template`, `variable_assigner`, `answer`, and `human_input`. This agent fits stable business flows that should become visual, configurable, and reusable. Each run receives a `run_id` and persists steps, variables, status, and output previews under `workspace/{user_id}/workflow_runs/{run_id}.json`.

**LiveAgent** uses a low-latency front-door plus background-queue architecture. It inherits the `LoopAgent` tool loop, always injects the `live_task_queue` tool, and adds a system policy that answers simple conversational turns directly while queueing complex multi-step/tool/document/current-information work for a backend agent. After creating a queued task, the foreground agent returns only a short acknowledgement; `LiveAgentQueue` workers then call the backend Agent named by `loop_agent_name`. This agent fits voice and live-chat scenarios where the user should receive immediate feedback while longer work continues in the background and remains visible through `/tasks/live_queue`.

**LiveModel** uses a realtime client-tool collaboration architecture. It inherits `LLMAgent`, but it does not execute server-side tools. Instead, client-provided function tools are exposed to the model; the model emits function calls, waits for client-provided `function_call_output`, and then continues generation. This is different from `LiveAgent`: `LiveModel` tools run on the realtime client, while `LiveAgent` queues complex work on the server.

**Low-code workflow runtime** uses explicit nodes, variable templates, and bounded step execution. Every node output is stored as a runtime variable and can be referenced through `{{node_id}}`, `{{output_key}}`, dot paths, and list indexes. `return_content` can expose intermediate output to the frontend; `answer` terminates with a final response; `human_input` currently pauses the run. This workflow shape fits application-form handling, internal information retrieval, content generation, structured reports, and human confirmation flows, while preserving key AI-assisted steps in run state, session history, tool results, and citation sources for human review.

**LiveAgent background queue workflow** uses a "front-door decision, persisted queue, worker execution, frontend query" asynchronous pattern. `live_task_queue` creates `live_tasks/{task_id}/state.json` with task text, parent session, task session, target Agent, history, arguments, and status. The worker appends intermediate trace, final result, or error back to the state file. This pattern fits long-running work in live interfaces: it avoids blocking the foreground chat or voice turn while leaving room for staff to inspect, verify, and take over.

### 3.2 Agent Architecture Diagrams

#### BaseAgent Architecture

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

#### LLMAgent Architecture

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

#### RAGAgent Architecture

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

#### LoopAgent Architecture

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

#### TaskAgent Architecture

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

#### WorkflowAgent Architecture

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

#### LiveAgent Architecture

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

#### LiveModel Architecture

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

## 4. Core Sequences

### 4.1 Document Upload to Knowledge Base Index

The implementation separates "upload document" from "add document to knowledge base":

1. `/doc/upload_doc` stores the raw file and writes `doc_id`, file location, hash, store mode, and metadata into `documents_{user_id}`.
2. `/kb/knowledge_add` reads metadata by `doc_id`, starts a background worker to parse, chunk, and index the document, and writes progress into `task_{user_id}`.

```mermaid
sequenceDiagram
    autonumber
    actor User as User / WebUI
    participant DocAPI as /doc/upload_doc<br/>doc_api.upload_doc
    participant Store as Local docs or S3
    participant Meta as database_client<br/>documents_{user_id}
    participant KBAPI as /kb/knowledge_add<br/>kb_api.knowledge_add
    participant Task as task_{user_id}<br/>progress state
    participant Worker as doc_process_worker<br/>background thread
    participant Processor as DocProcessor
    participant Parser as Parser<br/>Image/Text/Office/MinerU
    participant Chunker as MarkdownChunker
    participant DBFactory as KnowledgeDBFactory
    participant KBDB as BaseDB implementation<br/>ES/Chroma/Faiss/File
    participant Embed as Embedding/Reranker

    User->>DocAPI: upload files + {"user_id"}
    DocAPI->>Store: save raw file
    DocAPI->>Meta: write doc_id, filename, location, hash, store_mode
    DocAPI-->>User: return doc_ids
    User->>KBAPI: knowledge_add(user_id, kb_id, doc_ids, start_ends?)
    KBAPI->>Meta: read doc_info
    KBAPI->>Task: initialize task_id/progress
    KBAPI->>Worker: start background thread
    KBAPI-->>User: return doc_tasks(status=processing)
    Worker->>Processor: process_doc(doc_id, doc_name, store_mode, location)
    Processor->>Store: read local file or fetch from S3
    Processor->>Parser: parse by file type into Markdown + images
    Parser-->>Processor: markdown_path, images_dir
    Processor->>Chunker: split Markdown by headings and text rules
    Chunker-->>Processor: chunks + header/position metadata
    Processor-->>Worker: Document(content, metadata)[]
    Worker->>Task: progress=80%, start indexing
    Worker->>DBFactory: create/reuse KB DB from config
    DBFactory-->>Worker: BaseDB instance
    Worker->>KBDB: add_texts(kb_id, doc_id, chunks)
    KBDB->>Embed: generate text/image vectors, optional rerank config
    KBDB-->>Task: callback writes index progress
    KBDB-->>Worker: indexing complete
    User->>KBAPI: knowledge_tasks_info(task_ids)
    KBAPI->>Task: read progress
    KBAPI-->>User: return progress/progress_msg
```

### 4.2 Vectorization and Index-Building Design

The indexing phase turns structured chunks emitted by `DocProcessor` into retrievable index records. `BaseDB.add_texts()` is the shared entry point, while each backend owns its physical index shape: `ElasticSearchDB` writes dense-vector mappings plus text fields, `ChromaDB` writes text/image/filename collections, `FaissDB` persists JSON state and rebuilds local FAISS indexes, and `FileDB` is the fallback retrieval backend when embedding is not configured.

```mermaid
flowchart TB
    Worker["doc_process_worker<br/>background indexing task"] --> Chunks["Document[]<br/>content + metadata"]
    Chunks --> DBFactory["KnowledgeDBFactory<br/>select backend from config.knowledge_base.type"]
    DBFactory --> BaseDB["BaseDB.add_texts(kb_id, doc_id, chunks)"]

    BaseDB --> Batch["split_batch<br/>by embedding.params.batch_size"]
    Batch --> TextEmbed["OpenAICompatibleEmbedding.embed_documents<br/>chunk content -> content_vector"]
    Batch --> FileNameEmbed["filename -> file_name_vector<br/>recall by document name"]
    Batch --> ImageCheck{"metadata.images<br/>and image embedding available?"}
    ImageCheck -- yes --> ImageLoad["load image bytes<br/>from local files or S3"]
    ImageLoad --> ImageEmbed["OpenAICompatibleImageEmbedding.embed_images<br/>image -> picture_vector"]
    ImageCheck -- no --> SkipImage["skip image vectors"]

    TextEmbed --> Record["index record<br/>record_id / chunk_id / doc_id / kb_id / metadata"]
    FileNameEmbed --> Record
    ImageEmbed --> ImageRecord["image index record<br/>parent_record_id + image metadata"]

    Record --> Backend{"knowledge DB backend"}
    ImageRecord --> Backend
    Backend --> ES["Elasticsearch<br/>dense_vector + keyword/match fields"]
    Backend --> Chroma["Chroma<br/>text / filename / image collections"]
    Backend --> Faiss["Faiss<br/>state.json + text/filename/image index files"]
    Backend --> File["File<br/>lightweight fallback without embeddings"]

    ES --> Progress["callback updates task_{user_id}<br/>80%-100% indexing progress"]
    Chroma --> Progress
    Faiss --> Progress
    File --> Progress
```

Design notes:

- **Shared entry point**: `doc_process_worker` only handles chunk extraction and `knowledge_db.add_texts()`; vectorization, index fields, and persistence formats are encapsulated in concrete `BaseDB` subclasses.
- **Text vectors**: Each chunk `content` is embedded through `OpenAICompatibleEmbedding.embed_documents()` into `content_vector`. Vector dimensions come from `dimensions`, `dimension`, or `embedding_dim`, and can be probed once from a query embedding when omitted.
- **Filename vectors**: The shortened filename is embedded into `file_name_vector` so questions that name a document can be recalled even when the body text does not match strongly.
- **Image vectors**: `DocProcessor` stores chunk image references in metadata. When `doc_processor.index_images` is enabled and image embedding is configured, the backend loads images from local storage or S3 and writes `picture_vector`, which powers `/kb/knowledge_retrieval_picture`.
- **Backend differences**: Elasticsearch builds vector indexes through `dense_vector` mappings and keeps text match queries; Chroma stores body, filename, and image vectors in separate collections; Faiss saves structured records and rebuilds local `text`, `filename`, and `image` indexes; when no embedding config exists, `KnowledgeDBFactory` downgrades non-`file` backends to `FileDB`.
- **Progress and consistency**: Parsing consumes the first 80% of task progress, and `add_texts()` callbacks map indexing progress to 80%-100%. Delete and update operations are responsible for removing records and rebuilding or deleting indexes in the selected backend.

Retrieval reuses the same index structures:

```mermaid
flowchart LR
    Query["user query / picture query"] --> RetrievalType{"retrieval_type"}
    RetrievalType -- vector --> QueryEmbed["generate query embedding"]
    RetrievalType -- keyword --> Keyword["keyword / match query"]
    RetrievalType -- hybrid --> Both["vector recall + keyword recall"]
    Both --> QueryEmbed
    Both --> Keyword
    QueryEmbed --> VectorIndex["content_vector / file_name_vector / picture_vector indexes"]
    Keyword --> TextIndex["content + filename + section metadata"]
    VectorIndex --> Candidates["candidate Chunks"]
    TextIndex --> Candidates
    Candidates --> Filter["doc_ids / metadata / validity filter"]
    Filter --> Dedupe["dedupe by chunk_id"]
    Dedupe --> Rerank["optional OpenAICompatibleReranker"]
    Rerank --> TopK["top_k + retrieval_threshold"]
    TopK --> Reference["reference_list + reference_len"]
```

### 4.3 Session Document Context Injection

`/doc/session_context_add` does not index documents into a knowledge base. It parses uploaded documents into a `session_context` history record for the current conversation.

```mermaid
sequenceDiagram
    autonumber
    actor User as User / WebUI
    participant API as /doc/session_context_add
    participant SessionDocs as common.session_documents
    participant Meta as database_client<br/>documents_{user_id}
    participant Parser as PDF/Text/Office/Image extraction
    participant History as history.append_history_record
    participant Session as session_store

    User->>API: user_id, session_id, doc_ids, attachments
    API->>SessionDocs: add_docs_to_session_context
    SessionDocs->>Meta: read doc_info
    SessionDocs->>Parser: extract text or attachment note
    Parser-->>SessionDocs: document-context Markdown
    SessionDocs->>History: write type=session_context
    History->>Session: mirror into structured session
    History-->>SessionDocs: compatibility history.jsonl write
    SessionDocs-->>API: docs(status, char_count, message)
    API-->>User: SessionContextAddResponse
```

### 4.4 RAG/Tool Chat Flow

```mermaid
sequenceDiagram
    autonumber
    actor User as User / WebUI
    participant ChatAPI as /chat/interact_chat
    participant App as InteractiveApp
    participant AM as AgentsManager
    participant Agent as LoopAgent / RAGAgent / LLMAgent
    participant Session as session_store + history
    participant LLM as LLM Provider
    participant Tools as ToolsManager
    participant KB as KBSearchTool / KnowledgeDB

    User->>ChatAPI: AppRequestMessage(session_id, agent_name, message, history)
    ChatAPI->>App: create InteractiveApp
    App->>Session: update_session_metadata
    App->>AM: load_agent(agent_name, user_id, session_id, args)
    AM-->>App: Agent instance
    App->>Agent: generate(query, history)
    Agent->>Session: write user message and system prompt history
    Agent->>LLM: send messages + tool schema
    alt model chooses knowledge retrieval
        LLM-->>Agent: tool_call(kb_search_tool)
        Agent->>Tools: match tool
        Tools->>KB: retrieve(user_id, kb_id, query, top_k)
        KB-->>Agent: reference_list
        Agent->>Session: append_session_tool_result
        Agent->>LLM: continue generation with retrieved context
    else model answers directly
        LLM-->>Agent: text chunk
    end
    Agent-->>App: ChunkMessage stream
    App->>Session: write assistant/final_result
    App-->>ChatAPI: SSE text/event-stream
    ChatAPI-->>User: stream display
```

### 4.5 Workflow Agent Save and Run

Workflows are normal Agent configs whose `agent_class` is `WorkflowAgent`. The WebUI Workflows page filters those configs from `/agent/get_agents`, saves the visual graph back through the Agent API, and execution reuses `/chat/interact_chat`.

```mermaid
sequenceDiagram
    autonumber
    actor User as User / WebUI Workflows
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
    AM->>Workspace: read YAML configs
    AgentAPI-->>User: configs, including WorkflowAgent entries
    User->>AgentAPI: create/update agent_config.workflow
    AgentAPI->>AM: save_agent(agent_config, agent_name)
    AM->>Workspace: write WorkflowAgent YAML
    User->>ChatAPI: interact_chat(agent_name, message, agent_args?)
    ChatAPI->>App: create InteractiveApp
    App->>AM: load_agent(agent_name, user_id, session_id, args)
    AM-->>App: WorkflowAgent instance
    App->>WFAgent: generate(query, history)
    WFAgent->>Parser: parse workflow start/max_steps/nodes/output
    WFAgent->>Runner: run parsed definition
    Runner->>Context: initialize variables query/input/history/run_id
    Context->>RunState: persist status=running
    loop up to max_steps
        Runner->>Executor: execute(current_node)
        Executor->>Nodes: instantiate by type aliases
        Nodes-->>Executor: NodeResult(output,next,stop,streamed_final_output)
        Executor->>Context: store node_id and output_key variables
        Context->>RunState: persist step status/output preview
        Runner-->>App: intermediate_chunk [workflow] node started/completed
    end
    Runner-->>App: final_chunk answer or last/output template
    Context->>RunState: persist completed/paused/failed
    App-->>ChatAPI: SSE stream
    ChatAPI-->>User: workflow progress and final output
```

### 4.6 LiveAgent Front Door and Background Queue

`LiveAgent` is a low-latency front-door agent for live chat and voice scenarios. It inherits the `LoopAgent` tool loop, but `from_config()` always injects the `live_task_queue` tool and the system prompt adds a queueing policy: answer simple conversational turns directly, and queue complex multi-step/tool/document/current-information work for a backend agent. The default built-in config sends queued work to `loop_agent` through `loop_agent_name`.

The queue is process-local for scheduling, but task state is persisted under `workspace/{user_id}/live_tasks/{task_id}/state.json`, so queued tasks can be listed and requeued after startup. FastAPI lifespan starts the worker pool through `live_agent_queue.start()`.

```mermaid
sequenceDiagram
    autonumber
    actor User as User / WebUI or Voice
    participant ChatAPI as /chat/interact_chat<br/>or BiStreamingApp turn
    participant App as InteractiveApp / BiStreamingApp
    participant AM as AgentsManager
    participant Live as LiveAgent
    participant LLM as LLM Provider
    participant Tool as LiveTaskQueueTool<br/>live_task_queue
    participant Queue as LiveAgentQueue
    participant State as live_tasks/{task_id}/state.json
    participant Session as session_store
    participant Worker as live-agent-worker
    participant Backend as backend LoopAgent<br/>loop_agent_name
    participant TasksAPI as /tasks/live_queue

    User->>ChatAPI: message for live_agent
    ChatAPI->>App: create or reuse app session
    App->>AM: load_agent(live_agent, user_id, session_id, args)
    AM->>Live: from_config injects live_task_queue
    App->>Live: generate(query, history)
    Live->>LLM: messages + queue policy + live_task_queue schema
    alt simple request
        LLM-->>Live: direct text
        Live-->>App: final_chunk
        App-->>User: immediate answer
    else complex request
        LLM-->>Live: tool_call(live_task_queue)
        Live->>Tool: execute(task, name, user_id, session_id, agent_name, agent_args, history)
        Tool->>Queue: enqueue(...)
        Queue->>State: write status=queued, task metadata, history, agent_args
        Queue->>Session: create live_task session metadata
        Tool-->>Live: ToolResult(task summary JSON)
        Live-->>App: brief acknowledgement final_chunk
        App-->>User: task accepted
        Queue->>Worker: dispatch queued task
        Worker->>State: update status=running
        Worker->>AM: load_agent(agent_name, task_session_id, agent_args)
        AM-->>Worker: backend agent
        Worker->>Backend: generate(task, history)
        Backend-->>Worker: intermediate trace + final chunks
        Worker->>State: append trace entries and final result
        Worker->>State: update status=completed or failed
    end
    User->>TasksAPI: list_live_queue(user_id, session_id?)
    TasksAPI->>Queue: list_tasks()
    Queue->>State: read persisted task states
    TasksAPI-->>User: queued/running/completed/failed tasks with trace/result
```

Important runtime details:

- `LiveAgent` defaults to `max_iterations=3`, suppresses tool-iteration text, disables reasoning for its LLM call, and stops the foreground loop after a successful `live_task_queue` call.
- `LoopAgent._execute_tool()` fills `user_id`, `session_id`, target `agent_name`, filtered `agent_args`, and the current chat history before invoking `live_task_queue`.
- `LiveTaskQueueTool` rejects nested queue creation when `agent_args.live_queue_depth >= 1`.
- Queue workers create a separate task session whose metadata includes `session_type=live_task`, `live_task_id`, `parent_session_id`, and backend `agent_name`.
- Worker output collection stores intermediate text/reasoning chunks as task `trace`, joins text `final_chunk` content as `result`, suppresses raw tool-argument JSON, and records errors with traceback in failed task state.
- Deleting conversation history cascades through `delete_live_tasks_for_session()` to remove matching live task state and live-task sessions.

### 4.7 Full-Duplex Voice Session

```mermaid
sequenceDiagram
    autonumber
    actor User as User / WebUI
    participant WS as /chat/bi_streaming_chat
    participant App as BiStreamingApp
    participant ASR as BaseASRClient
    participant Agent as Agent
    participant TTS as BaseTTSClient

    User->>WS: open WebSocket
    WS->>App: BiStreamingApp.run()
    User->>App: send audio chunk / audio_end
    App->>ASR: recognize_stream / commit_audio
    ASR-->>App: ASR text
    App->>Agent: generate(query, history)
    Agent-->>App: text/reasoning chunk
    App->>TTS: synthesize by sentence
    TTS-->>App: PCM/audio chunk
    App-->>User: text chunk + audio chunk
```

## 5. Module UML Class Diagrams

### 5.1 Agent Module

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

### 5.2 Workflow Runtime Module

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

### 5.3 LiveAgent Queue Module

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
    LiveAgent ..> LiveTaskQueueTool : auto-injected tool
    LoopAgent ..> LiveTaskQueueTool : executes tool call
    LiveTaskQueueTool ..> LiveAgentQueue : enqueue
    LiveAgentQueue ..> AgentsManager : loads backend agent
    LiveAgentQueue ..> SessionStore : task session metadata
    LiveAgentQueue ..> LoopAgent : worker runs target agent
```

`LiveModel` is related but separate: it is a realtime-oriented `LLMAgent` that exposes client-provided function tools to the model. Those tools are executed by the realtime client, not by server-side `ToolsManager`; `LiveAgent` instead uses the server-side `live_task_queue` tool to defer complex work.

### 5.4 Application Layer and Message Models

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

### 5.5 Tools, Skills, and MCP Module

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

### 5.6 Document Processing and Knowledge Base Module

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

### 5.7 Audio Module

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

### 5.8 Common Storage, History, and Session Module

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

## 6. Interface and Data-Flow Notes

### 6.1 Document-Related APIs

| API | Purpose | Main data target |
| --- | --- | --- |
| `POST /doc/upload_doc` | Upload raw files and generate `doc_id` | `workspace/{user_id}/docs` or S3; `documents_{user_id}` |
| `POST /doc/session_context_add` | Add document content to the current session context | `session_store`, `history.jsonl` |
| `POST /kb/knowledge_add` | Parse documents asynchronously and index them into a KB | `task_{user_id}`, knowledge DB |
| `POST /kb/knowledge_tasks_info` | Query document-indexing task progress | `task_{user_id}` |
| `POST /kb/knowledge_retrieval` | Text retrieval against a knowledge base | knowledge DB |
| `POST /kb/knowledge_retrieval_picture` | Picture retrieval against a knowledge base | knowledge DB + image embedding |

### 6.2 Sessions and History

- `session_store` is the structured session record with messages, events, metadata, usage, and related fields.
- `history.py` keeps JSONL compatibility and, by default, mirrors writes into `append_history_record_to_session()`.
- The WebUI History page browses sessions via `/history/sessions` and `/history/records`; the Chat page loads history only when a historical session is opened.

### 6.3 Agent Config Loading

1. `AgentsManager` syncs built-in agents into the user workspace for each `user_id`.
2. Runtime loading reads Agent configs from the user workspace.
3. User configs with the same name can override built-in defaults.
4. `agent_class` determines whether `LLMAgent`, `RAGAgent`, `LoopAgent`, `WorkflowAgent`, `LiveAgent`, or another registered class is instantiated.

### 6.4 Workflow Data Flow

- Workflows are stored as ordinary Agent YAML configs under `workspace/{user_id}/agents`; the workflow graph is the `workflow` object inside a `WorkflowAgent` config.
- `src/webui/src/pages/WorkflowsPage.tsx` lists only Agent configs whose `agent_class` is `WorkflowAgent`, edits a visual graph, writes node coordinates into each node's `ui` field, and saves through `/agent/create_agents` or `/agent/update_agents`.
- `WorkflowParser` accepts `nodes` as an object or array, chooses `workflow.start` or the first node as the entry point, and clamps `max_steps` to `1-100`.
- `WorkflowRuntimeContext` initializes `query`, `input`, `history`, and `run_id`, stores every node output under both the node ID and optional `output_key`, and supports `{{variable}}`, dot paths, and list indexes in templates.
- `WorkflowRunner` persists each run to `workspace/{user_id}/workflow_runs/{run_id}.json` with status, current node, step history, variables, output preview, error, and timestamps.
- Runtime chunking uses `intermediate_chunk` for `[workflow] <node> started/completed` events and `final_chunk` for streamed LLM output or the final answer.

### 6.5 LiveAgent Data Flow

- Built-in `resource/agents/live_agent.yaml` configures `agent_class: LiveAgent`, `loop_agent_name: loop_agent`, disables thinking/reasoning, and instructs the foreground agent to answer simple turns directly while queueing complex work.
- `LiveAgent.from_config()` always injects the `live_task_queue` tool and ignores `sub_agents`; queued delegation is handled by the queue rather than in-process child agents.
- `live_task_queue` creates task state in `workspace/{user_id}/live_tasks/{task_id}/state.json`, creates a structured task session, and enqueues `(user_id, task_id)` for the process-local worker pool.
- The worker loads the target backend agent, usually `loop_agent`, with a separate `session_id` and `agent_args.live_queue_depth` incremented to prevent nested queue creation.
- Task state progresses through `queued`, `running`, and terminal `completed`/`failed`; public task payloads expose `task_id`, `name`, `task`, `status`, backend `agent_name`, task/parent sessions, timestamps, `result`, `error`, and filtered `trace`.
- WebUI or other clients read live queue state through `GET /tasks/live_queue?user_id=<user_id>&session_id=<optional parent session>`.

## 7. Extension Points

- Add an Agent: create a YAML config and provide `name`, `agent_class`, `instruction`, and related fields.
- Add a tool: inherit `BaseTool` and implement `name`, `description`, `parameters`, and `execute()`.
- Add a Skill: upload a valid Skill package; `SkillsManager` exposes it as a `SkillTool`.
- Add MCP: configure an MCP server; `McpManager` exposes it as `McpTool`.
- Add a knowledge DB backend: implement a `BaseDB` subclass and register it in `KnowledgeDBFactory.KnowledgeDBDict`.
- Add an audio provider: implement a `BaseASRClient` or `BaseTTSClient` subclass and connect it in `AudioClientFactory`.
