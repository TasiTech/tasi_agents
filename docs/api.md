# TASI-AGENTS API 接口文档

[返回首页](../README.md) | [English](api_en.md) | [中文](api.md)

本文档按当前 FastAPI 路由整理，接口来源为 `src/app.py` 中挂载的路由以及 `src/routers/*`、`src/api/sys_api/*` 的实现。

## 通用约定

- 默认服务地址：`http://127.0.0.1:10706`
- JSON 接口默认请求头：`Content-Type: application/json`
- 大多数 JSON 响应都包含：

```json
{
  "result_code": 0,
  "result_message": "Success"
}
```

- 校验失败会由 FastAPI 返回 HTTP `422`。
- 业务错误通常返回 HTTP `400`、`401`、`403`、`404` 或 `500`，错误详情在 `detail.result_code` 和 `detail.result_message` 中。
- `user_id` 在多数接口中用于隔离用户工作区、配置、文档、知识库和任务。

## 根接口

### `GET /`

健康/根路径检查。

请求参数：无。

请求示例：

```bash
curl http://127.0.0.1:10706/
```

响应示例：

```json
{
  "Hello": "我是它思智能机器人，欢迎使用我的服务！有什么我可以帮助您的吗？"
}
```

## Chat API

### `POST /chat/interact_chat`

交互式对话接口。该接口返回 `text/event-stream`，每一行都是一个 JSON 序列化后的 `AppResponseMessage`。

请求体字段：

| 字段 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `user_id` | `string` | 是 | 用户 ID。用于定位用户工作区、用户文档、知识库、历史记录和智能体配置。 |
| `session_id` | `string` | 是 | 会话 ID。相同 `session_id` 的请求会写入同一组历史记录。 |
| `response_type` | `string` | 是 | 响应类型。可选值：`text`、`audio`、`mixed`。 |
| `agent_name` | `string` | 否 | 默认 `auto`，从当前账号可用的智能体中为本轮选择。传入具体名称可直接指定智能体。 |
| `agent_args` | `object` | 否 | 运行时参数，会传给智能体实例。详见下方 `agent_args`。 |
| `reasoning_enabled` | `boolean \| null` | 否 | 请求级推理开关；同名 `agent_args.reasoning_enabled` 优先。省略或 `null` 时使用智能体配置。 |
| `message` | `object` | 否 | 当前用户输入。至少提供 `text`、`audio`、`image`/`images` 之一；纯事件场景可提供 `event`。 |
| `history` | `array<object>` | 否 | 传给智能体的上下文历史。可为空数组；格式详见下方 `history`。 |

`agent_name` 为 `auto` 时，`message.text` 可用 `@智能体名称` 指定本轮智能体，例如 `@weather 帮我查天气`。名称含空格时用 `@"Research Team"`。文字前缀与具体 `agent_name` 同时提供时，以 `agent_name` 为准。每轮可使用不同的智能体，并沿用相同的 `session_id`。`POST /chat/runs` 使用同样的选择规则。

`agent_args` 常用字段：

| 字段 | 类型 | 默认/行为 | 说明 |
| --- | --- | --- | --- |
| `language` | `string` | 未传时默认中文；`Auto` 表示不强制语言 | 回复语言。常用值：`Chinese`、`English`、`Cantonese`、`Auto`。 |
| `use_knowledge_base` | `boolean` | 未传时按是否有 `kb_id` 或智能体行为决定 | 是否启用知识库检索。设为 `false` 时，`kb_search` 工具会跳过知识库。 |
| `knowledge_base_only` | `boolean` | `RAGAgent` 默认 `true` | RAG 仅知识库回答模式。设为 `true` 时，`RAGAgent` 只根据检索到的知识库上下文回答；没有足够证据时按 `refusal_instruction` 拒答/说明无法回答。设为 `false` 时，知识库上下文作为主要依据，但可补充模型通用知识并在回答中说明。 |
| `kb_id` | `string` | 兼容单库配置 | 推荐改用 `kb_ids`。RAG 请求显式传入 `kb_id` 且不传 `kb_ids` 时，会覆盖智能体保存的多库选择。 |
| `kb_ids` | `array<string>` | 省略时继承配置 | `RAGAgent` 检索每个选中库并合并结果、引用；显式 `[]` 禁用 RAG 知识库检索。未配置时兼容 `kb_id`，最终回退到 `kb_<user_id>`。工具的固定库选择使用 `kb_search.kb_ids`。 |
| `doc_ids` | `array<string>` | `[]` | 限定知识库检索只查指定文档。空数组表示不限制文档。 |
| `top_k` | `number` | 通常为 `3` | 每个知识库的检索数量；RAG 和 `kb_search` 多库合并后的总数可能超过该值。 |
| `retrieval_type` | `string` | 继承智能体/知识库配置 | 支持 `rt_vector`、`rt_keyword`、`rt_hybrid`。`rt_fulltext` 是旧前端误用值，知识库客户端会兼容转换为 `rt_keyword`，新配置不要再使用。 |
| `retrieval_threshold` | `number` | 工具默认通常为 `0.1` | 检索相似度阈值。 |
| `max_iterations` / `max_iteration` | `number` | 智能体配置默认值 | Loop Agent 最大推理/工具调用轮数。 |
| `temperature` | `number` | 智能体配置默认值 | 模型采样温度，通常 `0` 到 `2`。 |
| `reasoning_enabled` | `boolean` | 继承智能体配置 | 所有类型均支持；`true` 请求推理并返回模型提供的 `intermediate_chunk` / `reasoning_content`，`false` 不返回推理片段。无需额外展示开关；实际能力取决于模型。 |
| `max_conversation_docs` | `number` | `10` | 从 `history` 中最多提取多少条 `session_context` 文档上下文。 |
| `max_conversation_images` | `number` | `6` | 从直接图片输入和会话历史附件中最多发送多少张图片给 LLM。 |
| `max_conversation_image_bytes` | `number` | `8388608` | 单张会话历史图片允许发送给 LLM 的最大字节数；超过会被跳过。 |
| `execution_mode` | `string` | 视工具而定 | 工具或定时任务运行模式，常见值如 `workspace`。 |
| `caller_agent_name` | `string` | 当前智能体名 | 子任务、定时任务或委派调用时用于记录调用来源。普通聊天可不传。 |
| `caller_session_id` | `string` | 当前 `session_id` | 子任务、定时任务或委派调用时用于记录来源会话。普通聊天可不传。 |

推理参数兼容 `enable_reasoning`、`thinking_enabled`、`enable_thinking`。同一参数层级优先使用 `reasoning_enabled`；新客户端应统一传该规范字段。

RAGAgent 仅知识库模式：

- 智能体配置使用 `agent_class: RAGAgent`。
- 设置 `knowledge_base_only: true` 后，检索不到足够知识库证据时不会使用模型通用知识编造答案，而是按 `refusal_instruction` 拒答或说明知识库信息不足。
- `kb_id`、`top_k`、`retrieval_type`、`retrieval_threshold`、`knowledge_base_only`、`refusal_instruction` 可写在智能体 YAML 中。若某次聊天需要限定指定文档，使用运行时 `agent_args.doc_ids`。
- `refusal_instruction` 用于控制知识库证据不足时的回复文案。

智能体 YAML 示例：

```yaml
agent_class: RAGAgent
name: product_rag
description: 只根据产品知识库回答问题。
instruction: |
  请使用私有产品知识库回答用户问题。
memory: false
knowledge_base_only: true
kb_ids: [product-docs, internal-faq]
reasoning_enabled: true
top_k: 5
retrieval_type: rt_hybrid
retrieval_threshold: 0.1
refusal_instruction: |
  知识库中没有足够信息回答这个问题。
```

运行时聊天请求示例：

```json
{
  "user_id": "default_user",
  "session_id": "session-rag-demo",
  "response_type": "text",
  "agent_name": "product_rag",
  "agent_args": {
    "knowledge_base_only": true,
    "doc_ids": [
      "doc_user_manual"
    ],
    "top_k": 5,
    "retrieval_type": "rt_hybrid",
    "retrieval_threshold": 0.1,
    "kb_ids": [
      "product-docs",
      "internal-faq"
    ],
    "reasoning_enabled": true
  },
  "message": {
    "text": "手册里关于更换电池是怎么说的？",
    "audio": null,
    "image": null,
    "images": null,
    "event": null
  },
  "history": []
}
```

`message` 格式：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `text` | `string \| null` | 文本输入。普通聊天最常用字段。 |
| `audio` | `string \| null` | Base64 编码的音频数据。服务端会去掉 WAV 头并交给 ASR。 |
| `image` | `string \| object \| null` | 单张图片输入。支持完整 data URL、HTTP(S) 图片 URL、纯 Base64 字符串，或 `{ "url": "..." }` / `{ "data": "...", "mime_type": "image/png" }` 对象。服务端会转换为 OpenAI-compatible `image_url` content part 并随当前用户消息发送给智能体/LLM。 |
| `images` | `array<string \| object> \| null` | 多张图片输入，元素格式同 `image`。同时传 `image` 和 `images` 时会合并。 |
| `event` | `string \| null` | 控制事件或客户端事件。普通文本聊天可不传。 |

图片输入说明：

- `image` / `images` 直接进入本轮对话的用户消息，模型实际能否理解图片取决于当前 `agent_name` 使用的 LLM 是否支持视觉输入。
- 通过前端会话上传按钮上传的图片会先走 `/doc/upload_doc`，再通过 `/doc/session_context_add` 写入当前会话历史。后续调用 `/chat/interact_chat` 并传入该会话 `history` 时，服务端会根据历史里的 `extra.attachments[].doc_id` 读取图片文件，转为 `data:image/...;base64,...`，作为会话视觉上下文随当前用户消息发送给 LLM。
- 普通文档仍以文本 `session_context` 注入系统上下文；图片附件不会只停留在文件名说明，而会作为视觉 content part 传给支持多模态的模型。

直接传图片示例：

```json
{
  "user_id": "default_user",
  "session_id": "session-image-demo",
  "response_type": "text",
  "agent_name": "root_agent",
  "message": {
    "text": "请描述这张图片里的主要内容。",
    "audio": null,
    "image": "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAA...",
    "images": null,
    "event": null
  },
  "history": []
}
```

`history` 支持两种记录格式：

1. OpenAI 风格消息。服务端会读取 `role` 和 `content`。

```json
{
  "role": "user",
  "content": "上一轮用户问题"
}
```

`role` 可为 `system`、`user`、`assistant`、`tool`。其中普通外部调用建议只传 `user` 和 `assistant` 历史。

2. TASI 历史记录风格。服务端会读取 `type` 和 `text`。

```json
{
  "type": "final_result",
  "text": "上一轮助手回答",
  "session_id": "session-20260622-demo",
  "agent_name": "root_agent",
  "time": "2026-06-22T09:30:00+08:00",
  "extra": {}
}
```

可被聊天上下文使用的 `type`：

| `type` | 转换后的角色 | 说明 |
| --- | --- | --- |
| `user_text` | `user` | 用户文本输入。 |
| `asr_text` | `user` | 语音识别后的用户输入。 |
| `final_result` | `assistant` | 助手最终回复。 |
| `session_context` | 不作为普通消息；会被提取为文档上下文 | 由 `/doc/session_context_add` 写入，用于把上传文档内容注入当前会话。 |

完整请求体示例：

```json
{
  "user_id": "hujuntao_123_outlook.com",
  "session_id": "session-20260622-demo",
  "response_type": "mixed",
  "agent_name": "root_agent",
  "agent_args": {
    "language": "Chinese",
    "use_knowledge_base": true,
    "kb_id": "product-docs",
    "doc_ids": ["doc_user_manual", "doc_release_notes"],
    "top_k": 5,
    "retrieval_type": "rt_hybrid",
    "retrieval_threshold": 0.1,
    "max_iterations": 8,
    "temperature": 0.7,
    "max_conversation_docs": 10,
    "max_conversation_images": 6,
    "max_conversation_image_bytes": 8388608,
    "execution_mode": "workspace",
    "caller_agent_name": "root_agent",
    "caller_session_id": "session-20260622-demo"
  },
  "message": {
    "text": "请根据知识库总结这两个文档的差异，并给出迁移建议。",
    "audio": null,
    "image": null,
    "images": null,
    "event": null
  },
  "history": [
    {
      "role": "user",
      "content": "上一轮我上传了产品手册和版本说明。"
    },
    {
      "role": "assistant",
      "content": "我已记录这两个文档，可以继续比较差异。"
    },
    {
      "type": "session_context",
      "text": "## Session Document Context\n\n### product-manual.pdf\n产品手册摘要...\n\n### release-notes.docx\n版本说明摘要...",
      "session_id": "session-20260622-demo",
      "agent_name": "root_agent",
      "source": "session_document_context",
      "extra": {
        "doc_ids": ["doc_user_manual", "doc_release_notes"],
        "attachments": [
          {
            "doc_id": "doc_user_manual",
            "filename": "product-manual.pdf",
            "kind": "document",
            "render_url": "http://127.0.0.1:10706/file/render?user_id=hujuntao_123_outlook.com&doc_id=doc_user_manual",
            "download_url": "http://127.0.0.1:10706/file/download?user_id=hujuntao_123_outlook.com&doc_id=doc_user_manual"
          }
        ]
      }
    },
    {
      "type": "user_text",
      "text": "先看兼容性风险。",
      "session_id": "session-20260622-demo",
      "agent_name": "root_agent",
      "time": "2026-06-22T09:30:00+08:00",
      "extra": {}
    },
    {
      "type": "final_result",
      "text": "主要风险集中在配置项变更、接口字段废弃和部署顺序。",
      "session_id": "session-20260622-demo",
      "agent_name": "root_agent",
      "time": "2026-06-22T09:31:00+08:00",
      "extra": {}
    }
  ]
}
```

最小文本请求示例：

```json
{
  "user_id": "default_user",
  "session_id": "session-1",
  "response_type": "text",
  "agent_name": "root_agent",
  "agent_args": {
    "language": "Chinese"
  },
  "message": {
    "text": "你好，请介绍一下你能做什么。",
    "audio": null,
    "image": null,
    "event": null
  },
  "history": []
}
```

流式响应示例：

```json
{
  "user_id": "hujuntao_123_outlook.com",
  "session_id": "session-20260622-demo",
  "agent_name": "root_agent",
  "chunk_message": {
    "chunk_type": "intermediate_chunk",
    "data_type": "tool_call",
    "content": "Executing tool: kb_search\nArguments:\n{\"query\":\"兼容性风险\",\"top_k\":5}",
    "time": "2026-06-22 09:32:10.123456",
    "agent_name": "root_agent",
    "emotion": null
  }
}
```

```json
{
  "user_id": "hujuntao_123_outlook.com",
  "session_id": "session-20260622-demo",
  "agent_name": "root_agent",
  "chunk_message": {
    "chunk_type": "final_chunk",
    "data_type": "text",
    "content": "以下是两个文档的主要差异和迁移建议...",
    "time": "2026-06-22 09:32:12.456789",
    "agent_name": "root_agent",
    "emotion": "neutral"
  }
}
```

响应块字段：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `chunk_message.chunk_type` | `string` | 常见值：`intermediate_chunk`、`final_chunk`。中间块通常用于工具调用轨迹、推理片段或过程输出；最终块是助手回复。 |
| `chunk_message.data_type` | `string` | 中间消息类型见下表；最终输出使用 `text`、`audio`、`event`、`citations`、`followup_questions` 等。 |
| `chunk_message.content` | `any` | 实际内容。文本为字符串；音频通常为 Base64 字符串；事件为事件名或事件载荷。 |
| `chunk_message.time` | `string` | 服务端生成时间字符串。 |
| `chunk_message.agent_name` | `string \| null` | 产生该块的智能体名称。 |
| `chunk_message.emotion` | `string \| null` | TTS/情绪输出可用字段，常见值如 `neutral`、`happy`、`sad` 等。 |


中间消息分类（`chunk_type: intermediate_chunk`）：

| `data_type` | `content` 类型 | 返回内容 |
| --- | --- | --- |
| `reasoning_content` | `string` | 开启推理后，模型提供的推理增量。 |
| `tool_call` | `string` | 工具执行前的名称和参数，格式为 `Executing tool: <name>\nArguments:\n...`；`skill` 类型工具不发送此轨迹。 |
| `tool_result` | `string` | 工具执行结果或错误，格式为 `Tool result:\n...`。 |
| `workflow_status` | `string` | `[workflow] <node_id> started/completed` 节点状态。 |
| `workflow_output` | `string` | 节点配置 `return_content: true` 且输出非空时返回的内容；对象会序列化为 JSON 文本。 |
| `realtime_function_call` | `object` | LiveModel 客户端函数调用，包含 `id`、`type: function` 和 `function: {name, arguments}`。 |

客户端按消息到达顺序追加思考、调用、结果及工作流过程；不要用工具结果覆盖调用条目，也不要按类型重新分组排序。连续推理增量可以合并成同一段；遇到其他类型后，下一段推理应追加为新条目。旧记录中的 `intermediate_chunk` / `text` 仍可兼容解析。`final_chunk` 也会承载流式正文增量，不表示连接已结束。

引用溯源与追加问题 chunk：

- Assistant 正文中的引用标识使用 `[^citation_id]` 格式，例如 `三星堆证明了中华文明起源的多元一体[^cite_1_93d182c9]`。
- `citation_id` 必须和后续 `citations` chunk 或历史消息 `extra.citations[].id` 一致。前端会把该标识渲染为引用上标，并对标识前对应的回复片段做下划线/高亮。
- `final_chunk` + `data_type: "citations"` 的 `content` 是 JSON 字符串：有来源时解析为引用数组；无来源时可以解析为下述状态对象。
- 无来源时可返回 `{ "citations": [], "citation_status": { "state": "unavailable", "message": "..." } }`。`disabled` 表示知识库检索关闭，`unavailable` 表示检索失败，`empty` 表示未命中相关内容；相同状态保存在历史消息 `extra.citation_status` 中。客户端应显示该说明，不要静默隐藏引用区域。
- `final_chunk` + `data_type: "followup_questions"` 的 `content` 是 JSON 字符串，解析后为 3 个追加问题字符串数组。
- `citations[].content` 是用于支撑回复的来源正文片段，格式为纯文本字符串。知识库引用通常是检索到的 chunk 文本；网页引用通常是页面正文摘要或命中的 snippet；会话文档/附件引用通常是解析后的文档片段或附件上下文说明。它不包含 `doc_id`、`chunk_id`、URL 等来源定位字段，这些字段放在 `metadata` 中。
- `citations` 中来源类字段优先保留在 `metadata` 中；顶层不重复保存 `title`、`doc_id`、`chunk_id`、`score`、`url`、`render_url`、`download_url` 等字段。前端或外部客户端读取标题/链接时应优先读 `metadata`，同时兼容旧记录中的顶层字段。

Assistant 消息 `extra` 字段：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `modelName` | `string` | 生成 assistant 回复时使用的模型名。 |
| `citations` | `array<object>` | assistant 回复可用或已使用的引用溯源条目。回复正文通过 `[^citation_id]` 引用。 |
| `citation_status` | `object` | 没有来源时的 `{state, message}` 说明；可选，状态为 `disabled`、`unavailable` 或 `empty`。 |
| `followup_questions` | `array<string>` | 回复完成后生成的 3 个追加问题。 |

`extra.citations[]` 字段：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `id` | `string` | 稳定引用 ID。回复正文中的 `[^cite_1_93d182c9]` 使用的就是该值。 |
| `index` | `number` | 展示顺序。前端通常渲染为 `[1]`、`[2]` 等。 |
| `type` | `string` | 来源类型：`kb_chunk`、`document`、`webpage`、`session_document`、`image_attachment` 等。 |
| `content` | `string` | 作为上下文使用的来源正文片段，格式为纯文本字符串。知识库来源通常是检索到的 chunk 文本；网页来源通常是页面正文摘要或命中的 snippet；会话文档/附件来源通常是解析后的文档片段或附件上下文说明。`content` 不放 `doc_id`、`chunk_id`、URL 等定位字段。 |
| `source_highlight` | `string` | 展开引用卡片时在来源侧高亮的片段。 |
| `used` | `boolean` | 最终 assistant 回复中是否出现了该引用的标识。 |
| `answer_highlight` | `string` | 该引用支撑的第一段回复内容。保留给只支持单片段的旧客户端。 |
| `answer_highlights` | `array<string>` | 该引用支撑的所有回复片段。客户端应优先使用该字段做精确多片段高亮。 |
| `metadata` | `object` | 来源元数据。来源身份和链接类字段保留在这里，避免和顶层重复，例如 `doc_name`、`filename`、`doc_id`、`chunk_id`、`score`、`position`、`url`、`render_url`、`download_url`。其中 `metadata.doc_id` 表示上传文档/知识库文档/会话附件的文档 ID；没有文档 ID 的网页来源可以不传。 |

当同一来源字段已经存在于 `metadata` 时，不要再在 citation 顶层重复保存。新记录应把 `title`、`doc_id`、`chunk_id`、`score`、`url`、`render_url`、`download_url` 等来源类字段放入 `metadata`；客户端可以继续兼容旧记录中可能存在的顶层字段。

引用来源链接：文档元数据可包含 `doc_id`（兼容旧 `kn_doc_id`）、`kb_id`、`source_path`、`render_url`、`download_url`；网页地址位于 `metadata.url`。相对 `/file/render?...`、`/file/download?...` 必须相对当前 API `baseUrl` 解析，不能相对前端页面域名解析，否则预览 iframe 可能加载对话页。网页的完整 HTTP(S) URL 保持不变。

RAGAgent 和 LoopAgent 会保存来源信息。历史恢复时应保留 `extra.citations` 与 `extra.citation_status`，不要用缺少引用的历史快照覆盖流式来源；多次 citations chunk 应按 `id` 合并。没有真实来源的旧回答不会自动补造引用。

`metadata` 常见字段：

| 字段 | 适用来源 | 说明 |
| --- | --- | --- |
| `doc_id` | `kb_chunk`、`session_document`、`image_attachment` | 上传文档、知识库文档或会话附件的文档 ID。前端打开文档预览、下载文件或定位 chunk 时优先使用该值；纯网页来源可以省略。 |
| `doc_name` / `filename` / `title` | 全部 | 来源展示标题。知识库和附件通常使用 `doc_name` 或 `filename`；网页通常使用 `title`。 |
| `doc_version` | `kb_chunk`、文档来源 | 文档版本号。通过 `/doc/upload_doc` 的 `data.doc_version` 写入文档属性；文档加入知识库时会同步写入对应 chunk metadata，可用于检索过滤。 |
| `kb_id` | 知识库来源 | 该片段所属知识库；多库检索时保留每条来源的库 ID。 |
| `retrieval_fallback` | FAISS 混合检索来源 | 向量阶段失败、关键词检索成功时为 `keyword`。 |
| `source_path` | `document`、本地文档 | 读取的源文件路径；本地文档预览由受用户工作区限制的文件接口提供。 |
| `chunk_id` | `kb_chunk` | 知识库 chunk ID，用于定位检索命中的片段。 |
| `position` | `kb_chunk`、文档来源 | 片段在源文档中的位置，例如 `[start, end]` 字符区间，或解析器返回的页码/段落位置结构。 |
| `score` / `_score` | `kb_chunk`、检索来源 | 检索相关性分数。 |
| `url` / `link` / `href` / `source_url` | `webpage` | 网页来源地址。 |
| `render_url` | `kb_chunk`, `document`, `session_document`、`image_attachment` | 可内联预览的文档或图片地址。 |
| `download_url` | `kb_chunk`, `document`, `session_document`、`image_attachment` | 文档或图片下载地址。 |
| `mime_type` / `kind` | 附件来源 | 附件类型和 MIME 类型；`kind: "image"` 表示图片附件。 |
| `chaptername` / `sectionname` | 知识库、文档来源 | 来源文档的章节或小节名。 |

前端高亮和上标渲染示例（简化版）：

```tsx
type Citation = {
  id: string;
  index?: number;
  answer_highlight?: string;
  answer_highlights?: string[];
  metadata?: Record<string, unknown>;
};

const markerRe = /\[\^([A-Za-z0-9_.:-]+)\]/g;

function escapeRegExp(value: string) {
  return value.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
}

function spanBeforeMarker(answer: string, markerIndex: number) {
  const before = answer.slice(0, markerIndex).trimEnd();
  const boundary = Math.max(
    before.lastIndexOf("。"),
    before.lastIndexOf("！"),
    before.lastIndexOf("？"),
    before.lastIndexOf("."),
    before.lastIndexOf("!"),
    before.lastIndexOf("?"),
    before.lastIndexOf("\n"),
  );
  return before.slice(boundary + 1).trim();
}

function collectAnswerSpans(answer: string, citations: Citation[]) {
  const spansById = new Map<string, string[]>();

  for (const citation of citations) {
    const spans = new Set<string>([
      ...(citation.answer_highlights ?? []),
      ...(citation.answer_highlight ? [citation.answer_highlight] : []),
    ]);

    const markerForCitation = new RegExp(`\\[\\^${escapeRegExp(citation.id)}\\]`, "g");
    for (const match of answer.matchAll(markerForCitation)) {
      const fallbackSpan = spanBeforeMarker(answer, match.index ?? 0);
      if (fallbackSpan) spans.add(fallbackSpan);
    }

    spansById.set(citation.id, [...spans].filter((span) => span.length >= 2));
  }

  return spansById;
}

function renderHighlightedText(
  text: string,
  spansById: Map<string, string[]>,
  onOpenCitation: (citationId: string) => void,
) {
  const nodes: React.ReactNode[] = [];
  let cursor = 0;

  while (cursor < text.length) {
    let next: { id: string; start: number; value: string } | null = null;

    for (const [id, spans] of spansById) {
      for (const span of spans) {
        const start = text.indexOf(span, cursor);
        if (start >= 0 && (!next || start < next.start || (start === next.start && span.length > next.value.length))) {
          next = { id, start, value: span };
        }
      }
    }

    if (!next) {
      nodes.push(text.slice(cursor));
      break;
    }

    nodes.push(text.slice(cursor, next.start));
    nodes.push(
      <button
        key={`${next.id}-${next.start}`}
        className="answer-citation-highlight"
        onClick={() => onOpenCitation(next.id)}
      >
        {next.value}
      </button>,
    );
    cursor = next.start + next.value.length;
  }

  return nodes;
}

export function renderAnswerWithCitations(
  answer: string,
  citations: Citation[],
  onOpenCitation: (citationId: string) => void,
) {
  const byId = new Map(citations.map((citation) => [citation.id, citation]));
  const spansById = collectAnswerSpans(answer, citations);
  const nodes: React.ReactNode[] = [];
  let cursor = 0;

  for (const match of answer.matchAll(markerRe)) {
    const markerStart = match.index ?? 0;
    const citationId = match[1];
    const citation = byId.get(citationId);

    nodes.push(...renderHighlightedText(answer.slice(cursor, markerStart), spansById, onOpenCitation));

    if (citation) {
      nodes.push(
        <sup key={`cite-${citationId}`}>
          <button className="citation-ref" onClick={() => onOpenCitation(citationId)}>
            [{citation.index ?? citations.indexOf(citation) + 1}]
          </button>
        </sup>,
      );
    }

    cursor = markerStart + match[0].length;
  }

  nodes.push(...renderHighlightedText(answer.slice(cursor), spansById, onOpenCitation));
  return nodes;
}
```

```css
.answer-citation-highlight {
  background: rgba(255, 218, 94, 0.38);
  border: 0;
  border-bottom: 1px solid #b7791f;
  cursor: pointer;
  padding: 0 1px;
}

.citation-ref {
  border: 0;
  color: #2563eb;
  cursor: pointer;
  font-size: 0.82em;
  vertical-align: super;
}
```

`citations` chunk 示例：

```json
{
  "user_id": "default_user",
  "session_id": "session-rag-demo",
  "agent_name": "rag",
  "chunk_message": {
    "chunk_type": "final_chunk",
    "data_type": "citations",
    "content": "[{\"id\":\"cite_1_93d182c9\",\"index\":1,\"type\":\"kb_chunk\",\"content\":\"三星堆遗址位于四川省广汉市...\",\"source_highlight\":\"三星堆的发现证明了长江与黄河一样都是中华文明的母体...\",\"used\":true,\"answer_highlight\":\"三星堆证明了中华文明起源的多元一体\",\"answer_highlights\":[\"三星堆证明了中华文明起源的多元一体\"],\"metadata\":{\"doc_id\":\"doc_sanxingdui_001\",\"doc_name\":\"三星堆讲解词.docx\",\"chunk_id\":\"000c6b1e-de76-4d92-b9e7-9639f42acb34\",\"score\":0.82,\"position\":[0,497]}}]",
    "time": "2026-06-22 09:32:12.789012",
    "agent_name": "rag"
  }
}
```

`followup_questions` chunk 示例：

```json
{
  "user_id": "default_user",
  "session_id": "session-rag-demo",
  "agent_name": "rag",
  "chunk_message": {
    "chunk_type": "final_chunk",
    "data_type": "followup_questions",
    "content": "[\"三星堆出土器物有哪些代表？\",\"三星堆和中原文明有什么联系？\",\"三星堆青铜器工艺有什么特点？\"]",
    "time": "2026-06-22 09:32:13.123456",
    "agent_name": "rag"
  }
}
```

### `WebSocket /chat/bi_streaming_chat`

双向流式语音/文本对话接口。客户端建立 WebSocket 后持续发送音频、文本或控制事件，服务端流式返回模型输出和控制事件。

请求消息示例：

```json
{
  "user_id": "default_user",
  "session_id": "session-1",
  "response_type": "mixed",
  "agent_name": "root_agent",
  "agent_args": {
    "language": "Chinese",
    "use_knowledge_base": true,
    "kb_id": "product-docs"
  },
  "message": {
    "text": "请用语音和文本回答这个问题。",
    "audio": null,
    "image": null,
    "event": null
  },
  "history": []
}
```

音频请求示例：

```json
{
  "user_id": "default_user",
  "session_id": "session-1",
  "response_type": "mixed",
  "agent_name": "root_agent",
  "agent_args": {
    "language": "Chinese"
  },
  "message": {
    "text": null,
    "audio": "UklGRiQAAABXQVZFZm10IBAAAAABAAEAgD4AAAB9AAACABAAZGF0YQAAAAA=",
    "image": null,
    "event": null
  },
  "history": []
}
```

响应消息示例：

```json
{
  "user_id": "default_user",
  "session_id": "session-1",
  "agent_name": "root_agent",
  "chunk_message": {
    "chunk_type": "final_chunk",
    "data_type": "text",
    "content": "这是文本响应。",
    "time": "2026-06-22 10:00:00.000000",
    "agent_name": "root_agent",
    "emotion": "neutral"
  }
}
```

### `WebSocket /chat/gpt_realtime`

OpenAI Realtime 兼容 WebSocket 接口的项目内部路径。协议、事件流和音频兼容细节与 `/v1/realtime` 相同。

Query 参数：

| 参数 | 类型 | 必填 | 默认值 | 说明 |
| --- | --- | --- | --- | --- |
| `model` | `string` | 否 | `loop_agent` | 映射到 TASI Agents 的 `agent_name`。 |
| `user_id` | `string` | 否 | `111111` | TASI 用户 ID。 |
| `session_id` | `string` | 否 | 自动生成 | TASI 会话 ID，同时作为 Realtime session id。 |

连接示例：

```text
ws://127.0.0.1:10706/chat/gpt_realtime?model=live_agent&user_id=default_user
```

详见 [GPT Realtime WebSocket API](gpt_realtime_api.md)。

### `WebSocket /v1/realtime`

OpenAI Realtime 风格的兼容入口。该路径便于 OpenAI Realtime 客户端或 tau2 voice 这类工具直接配置 base URL。

Query 参数：

| 参数 | 类型 | 必填 | 默认值 | 说明 |
| --- | --- | --- | --- | --- |
| `model` | `string` | 否 | `loop_agent` | 映射到 TASI Agents 的 `agent_name`，例如 `root_agent`、`rag_agent`、`live_agent`。 |
| `user_id` | `string` | 否 | `111111` | TASI 用户 ID。 |
| `session_id` | `string` | 否 | 自动生成 | TASI 会话 ID。 |

连接示例：

```text
ws://127.0.0.1:10706/v1/realtime?model=live_agent&user_id=default_user
```

最小测试：

```bash
uv run python test/test_gpt_realtime_ws.py --model live_agent --text "你好"
```

详细协议说明、server events、音频/VAD 行为和 tau2 voice 兼容说明见 [GPT Realtime WebSocket API](gpt_realtime_api.md)。

## Knowledge Base API

### `POST /kb/knowledge_create`

创建一个知识库记录。该接口只登记知识库 ID；文档内容需要通过 `/kb/knowledge_add` 加入索引。

请求体字段：

| 字段 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `user_id` | `string` | 是 | 用户 ID。 |
| `kb_id` | `string` | 是 | 知识库 ID。建议使用可读、稳定、无空格的标识。 |

请求示例：

```json
{
  "user_id": "default_user",
  "kb_id": "product-docs"
}
```

响应示例：

```json
{
  "result_code": 0,
  "result_message": "knowledge base product-docs created successfully"
}
```

### `GET /kb/knowledge_list`

获取指定用户的知识库列表。

Query 参数：

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `user_id` | `string` | 是 | 用户 ID。 |

请求示例：

```bash
curl "http://127.0.0.1:10706/kb/knowledge_list?user_id=default_user"
```

响应示例：

```json
{
  "result_code": 0,
  "result_message": "knowledge bases retrieved successfully",
  "kb_ids": ["product-docs", "internal-faq"]
}
```

### `GET /kb/knowledge_kb_docs`

获取知识库中已经建立索引的文档 ID 列表。

Query 参数：

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `user_id` | `string` | 是 | 用户 ID。 |
| `kb_id` | `string` | 是 | 知识库 ID。 |

请求示例：

```bash
curl "http://127.0.0.1:10706/kb/knowledge_kb_docs?user_id=default_user&kb_id=product-docs"
```

响应示例：

```json
{
  "result_code": 0,
  "result_message": "get docs of knowledge_base_id product-docs success, doc_ids ['doc_user_manual']",
  "doc_ids": ["doc_user_manual", "doc_release_notes"]
}
```

### `POST /kb/knowledge_add`

将已上传文档解析并加入知识库索引。该接口会为每个文档启动后台任务，并立即返回任务 ID。

通过 `/doc/upload_doc` 上传的图片文件也走同一个 `doc_ids` 流程。上传元数据会把常见图片标记为 `doc_type: "image"`；加入知识库后，是否能建立图片 chunk、图片说明或图片向量索引，取决于当前文档解析器和 `image` embedding 配置。
如果上传文档时传入了 `data.doc_version`，加入知识库时服务端会把该值写入对应 chunk 的 `metadata.doc_version`。

请求体字段：

| 字段 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `user_id` | `string` | 是 | 用户 ID。 |
| `kb_id` | `string` | 是 | 目标知识库 ID。 |
| `doc_ids` | `array<string>` | 是 | 已通过 `/doc/upload_doc` 上传得到的文档 ID。 |
| `start_ends` | `object` | 否 | 按文档指定解析页码/范围，形如 `{ "doc_id": [start, end] }`。未传时默认 `[0, 100000]`。 |

请求示例：

```json
{
  "user_id": "default_user",
  "kb_id": "product-docs",
  "doc_ids": ["doc_user_manual", "doc_release_notes"],
  "start_ends": {
    "doc_user_manual": [0, 100],
    "doc_release_notes": [0, 100000]
  }
}
```

响应示例：

```json
{
  "result_code": 0,
  "result_message": "doc tasks processed",
  "doc_tasks": [
    {
      "doc_id": "doc_user_manual",
      "task_id": "task_7f2a9c",
      "status": "processing",
      "message": "doc_id doc_user_manual start adding to knowledge base"
    },
    {
      "doc_id": "missing_doc",
      "task_id": "",
      "status": "failed",
      "message": "doc_id missing_doc not found for user_id default_user"
    }
  ]
}
```

### `POST /kb/knowledge_tasks_info`

查询知识库索引后台任务状态。

请求体字段：

| 字段 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `user_id` | `string` | 是 | 用户 ID。 |
| `task_ids` | `array<string>` | 是 | 任务 ID 列表。空数组时后端会尝试返回该用户全部任务状态。 |

请求示例：

```json
{
  "user_id": "default_user",
  "task_ids": ["task_7f2a9c"]
}
```

响应示例：

```json
{
  "result_code": 0,
  "result_message": "get tasks info success",
  "task_infos": [
    {
      "doc_id": "doc_user_manual",
      "task_id": "task_7f2a9c",
      "progress": 80,
      "progress_msg": "doc_id doc_user_manual process success, start adding to knowledge base"
    }
  ]
}
```

### `DELETE /kb/knowledge_delete_doc`

从指定知识库索引中删除某个文档。

Query 参数：

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `user_id` | `string` | 是 | 用户 ID。 |
| `kb_id` | `string` | 是 | 知识库 ID。 |
| `doc_id` | `string` | 是 | 要从索引中删除的文档 ID。 |

请求示例：

```bash
curl -X DELETE "http://127.0.0.1:10706/kb/knowledge_delete_doc?user_id=default_user&kb_id=product-docs&doc_id=doc_user_manual"
```

响应示例：

```json
{
  "result_code": 0,
  "result_message": "doc_id doc_user_manual of knowledge_base_id product-docs was removed"
}
```

### `DELETE /kb/knowledge_delete_chunk`

从指定知识库索引中删除单个 chunk。`chunk_id` 可从 `/kb/knowledge_snapshot` 返回结果或检索结果的 metadata 中获取。

请求体字段：

| 字段 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `user_id` | `string` | 是 | 用户 ID。 |
| `kb_id` | `string` | 是 | 知识库 ID。 |
| `chunk_id` | `string` | 是 | 要从索引中删除的 chunk ID。 |
| `doc_id` | `string` | 否 | 可选的文档 ID 校验。传入后，只有该 chunk 属于此文档时才会删除。 |

请求示例：

```json
{
  "user_id": "default_user",
  "kb_id": "product-docs",
  "doc_id": "doc_user_manual",
  "chunk_id": "chunk_7f2a9c"
}
```

响应示例：

```json
{
  "result_code": 0,
  "result_message": "chunk_id chunk_7f2a9c of knowledge_base_id product-docs was removed"
}
```

### `PUT /kb/knowledge_update_chunk`

更新知识库索引中单个 chunk 的文本内容。向量后端会基于修改后的内容重新生成文本 embedding，并保存新的 chunk 内容。

请求体字段：

| 字段 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `user_id` | `string` | 是 | 用户 ID。 |
| `kb_id` | `string` | 是 | 知识库 ID。 |
| `chunk_id` | `string` | 是 | 要更新的 chunk ID。 |
| `content` | `string` | 是 | 修改后的 chunk 文本内容。 |
| `doc_id` | `string` | 否 | 可选的文档 ID 校验。传入后，只有该 chunk 属于此文档时才会更新。 |

请求示例：

```json
{
  "user_id": "default_user",
  "kb_id": "product-docs",
  "doc_id": "doc_user_manual",
  "chunk_id": "chunk_7f2a9c",
  "content": "更新后的产品迁移说明。升级前请确认配置兼容性。"
}
```

响应示例：

```json
{
  "result_code": 0,
  "result_message": "chunk_id chunk_7f2a9c of knowledge_base_id product-docs was updated"
}
```

### `DELETE /kb/knowledge_delete_kb`

删除知识库记录和对应索引。

Query 参数：

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `user_id` | `string` | 是 | 用户 ID。 |
| `kb_id` | `string` | 是 | 要删除的知识库 ID。 |

请求示例：

```bash
curl -X DELETE "http://127.0.0.1:10706/kb/knowledge_delete_kb?user_id=default_user&kb_id=product-docs"
```

响应示例：

```json
{
  "result_code": 0,
  "result_message": "knowledge kb product-docs was deleted"
}
```

### `POST /kb/knowledge_retrieval`

对知识库执行文本检索。

请求体字段：

| 字段 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `user_id` | `string` | 是 | 用户 ID。 |
| `kb_id` | `string` | 否 | 知识库 ID。实际检索通常应传。 |
| `query` | `string` | 是 | 检索问题或关键词。不能为空。 |
| `top_k` | `number` | 否 | 返回条数。 |
| `doc_ids` | `array<string>` | 否 | 限定只检索指定文档。 |
| `retrieval_type` | `string` | 否 | 支持 `rt_vector`、`rt_keyword`、`rt_hybrid` 和 `rt_regex`。 |
| `retrieval_threshold` | `number` | 否 | 相似度阈值。正则表达式检索忽略该参数。 |
| `metadata` | `object` | 否 | 元数据过滤条件。当前支持 `doc_version` / `document_version` / `version` 作为文档版本号过滤条件。 |

请求示例：

```json
{
  "user_id": "default_user",
  "kb_id": "product-docs",
  "query": "迁移兼容性风险",
  "top_k": 5,
  "doc_ids": ["doc_user_manual"],
  "retrieval_type": "rt_hybrid",
  "retrieval_threshold": 0.1,
  "metadata": {
    "doc_version": "v1.0"
  }
}
```

响应示例：

```json
{
  "result_code": 0,
  "result_message": "knowledge retrieval success",
  "reference_list": [
    {
      "content": "升级前需要确认配置项兼容性和废弃字段。",
      "score": 0.86,
      "metadata": {
        "kb_id": "product-docs",
        "doc_id": "doc_user_manual",
        "filename": "product-manual.pdf",
        "doc_version": "v1.0",
        "page": 12
      }
    }
  ],
  "reference_len": 1
}
```

选择 [正则表达式检索](kb_retrieval.md) 时，请传入 `"retrieval_type": "rt_regex"` 和 JSON 字段 `"query": "INC-\\d{6}"`。正文按片段匹配，保留文档 ID 和版本过滤，按扫描顺序最多返回 `top_k` 条，命中分数统一为 1。表达式最长 512 个字符，Top K 取值为 1 至 100。表达式无效或匹配超时返回 HTTP 422。

多库检索说明：`kb_ids` / `kb_search.kb_ids` 属于智能体配置和运行时参数；单次 `POST /kb/knowledge_retrieval` 仍使用一个 `kb_id`，不接收 `kb_ids`。智能体负责逐库调用并合并。FAISS 混合模式下向量阶段失败时继续关键词检索，命中的来源标记 `metadata.retrieval_fallback: "keyword"`；纯向量模式仍返回失败。关键词扫描支持中文分词，且保留文档过滤和阈值约束。


### `POST /kb/knowledge_retrieval_picture`

对知识库执行图片检索。可以传图片 URL 或 Base64 图片数据。该接口检索支持图片向量的知识库内容，例如直接上传并入库的图片，或从文档中解析出的图片；实际效果取决于当前知识库后端和 `image` embedding 配置。

请求体字段：

| 字段 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `user_id` | `string` | 是 | 用户 ID。 |
| `kb_id` | `string` | 是 | 知识库 ID。 |
| `top_k` | `number` | 否 | 返回条数。 |
| `doc_ids` | `array<string>` | 否 | 限定只检索指定文档。 |
| `picture_url` | `string` | 条件必填 | 图片 URL。`picture_url` 和 `picture_data` 至少传一个。 |
| `picture_data` | `string` | 条件必填 | Base64 图片数据。支持完整 data URL，例如 `data:image/png;base64,...`，服务端会自动去掉前缀后解码。 |
| `retrieval_type` | `string` | 否 | 检索类型。 |
| `retrieval_threshold` | `number` | 否 | 检索阈值。 |
| `metadata` | `object` | 否 | 元数据过滤条件。当前支持 `doc_version` / `document_version` / `version` 作为文档版本号过滤条件。 |

请求示例：

```json
{
  "user_id": "default_user",
  "kb_id": "product-docs",
  "top_k": 3,
  "doc_ids": ["doc_user_manual"],
  "picture_url": "https://example.com/image.png",
  "picture_data": null,
  "retrieval_type": "rt_hybrid",
  "retrieval_threshold": 0.1,
  "metadata": {
    "doc_version": "v1.0"
  }
}
```

Base64 请求示例：

```json
{
  "user_id": "default_user",
  "kb_id": "product-docs",
  "top_k": 3,
  "doc_ids": [],
  "picture_url": null,
  "picture_data": "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAA...",
  "retrieval_type": "rt_hybrid",
  "retrieval_threshold": 0.1,
  "metadata": {
    "doc_version": "v1.0"
  }
}
```

响应示例：

```json
{
  "result_code": 0,
  "result_message": "knowledge retrieval success",
  "reference_list": [
    {
      "content": "matched-image-or-caption",
      "score": 0.78,
      "metadata": {
        "doc_id": "doc_user_manual",
        "doc_version": "v1.0",
        "image_path": "images/page-3.png"
      }
    }
  ],
  "reference_len": 24
}
```

### `POST /kb/knowledge_snapshot`

获取知识库底层索引快照，常用于调试。默认返回结构为 `{"data": [...]}`；ElasticSearch 后端还可能额外返回 `index`。`data[]` 条目使用接近 ES hit 的结构，正文在 `_source.kn_content`（或兼容字段 `_source.content`）中，来源字段在 `_source.metadata` 中。

请求体字段：

| 字段 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `user_id` | `string` | 是 | 用户 ID。 |
| `kb_id` | `string` | 是 | 知识库 ID。 |
| `doc_ids` | `array<string>` | 否 | 限定文档 ID。 |
| `fields` | `array<string>` | 否 | 希望返回的 metadata 字段。传入该字段时，接口返回 `array<object>`，每个对象只包含命中的 metadata 字段，不再包裹 `data`，也不返回正文。 |

默认请求示例：

```json
{
  "user_id": "default_user",
  "kb_id": "product-docs",
  "doc_ids": ["doc_user_manual"]
}
```

默认响应示例（不传 `fields`）：

```json
{
  "data": [
    {
      "_source": {
        "kn_content": "文档片段内容",
        "metadata": {
          "kb_id": "product-docs",
          "doc_id": "doc_user_manual",
          "doc_version": "v1.0",
          "chunk_id": "chunk_001",
          "filename": "user-manual.md"
        }
      }
    }
  ]
}
```

传入 `fields` 时的响应示例：

请求：

```json
{
  "user_id": "default_user",
  "kb_id": "product-docs",
  "doc_ids": ["doc_user_manual"],
  "fields": ["filename", "doc_id", "chunk_id"]
}
```

响应：

```json
[
  {
    "filename": "user-manual.md",
    "doc_id": "doc_user_manual",
    "chunk_id": "chunk_001"
  }
]
```

当前服务端按 `kb_id` 查询指定知识库，并用 `doc_ids` 过滤文档。旧版 `file`/`faiss` 本地索引仍兼容历史内部调用顺序，但外部 API 请求应始终使用上面的 JSON 字段名。

## Document API

### `POST /doc/upload_doc`

上传一个或多个文档，并在用户文档库中保存元数据。上传后返回 `doc_ids`，后续可加入知识库或会话上下文。

常见图片文件也通过该接口作为普通文件上传。服务端会记录 `doc_type: "image"`、`content_type`、大小、哈希和存储位置。

上传后的图片有两种常见用法：

- 当前会话视觉上下文：调用 `/doc/session_context_add` 传入返回的 `doc_id` 和附件元数据。后续 `/chat/interact_chat` 携带该会话 `history` 时，服务端会把图片文件转为 `image_url` content part 发送给智能体/LLM。
- 知识库图片检索：调用 `/kb/knowledge_add` 传入返回的 `doc_id` 建立知识库索引；要用图片搜图片或搜相似图片内容，调用 `/kb/knowledge_retrieval_picture`。实际效果取决于文档解析器和 `image` embedding 配置。

请求格式：`multipart/form-data`

| 字段 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `data` | `string` | 是 | JSON 字符串，包含 `user_id`，可选 `doc_version`。 |
| `files` | `file[]` | 是 | 一个或多个文件。 |

`data` 示例：

```json
{
  "user_id": "default_user",
  "doc_version": "v1.0"
}
```

请求示例：

```bash
curl -X POST "http://127.0.0.1:10706/doc/upload_doc" \
  -F 'data={"user_id":"default_user","doc_version":"v1.0"}' \
  -F "files=@product-manual.pdf" \
  -F "files=@release-notes.docx"
```

图片上传示例：

```bash
curl -X POST "http://127.0.0.1:10706/doc/upload_doc" \
  -F 'data={"user_id":"default_user","doc_version":"v1.0"}' \
  -F "files=@product-photo.png"
```

响应示例：

```json
{
  "result_code": 0,
  "result_message": "upload doc start",
  "doc_ids": ["doc_user_manual", "doc_release_notes"]
}
```

### `POST /doc/session_context_add`

将已上传文档解析为当前会话上下文。成功后会写入一条 `session_context` 历史记录，聊天时会被注入上下文。

对于普通文档，服务端会尽量抽取文本并放入系统上下文；对于图片附件，服务端会保留附件元数据，并在后续 `/chat/interact_chat` 的 `history` 中看到该记录时，根据 `attachments[].doc_id` 读取图片文件，转为 OpenAI-compatible `image_url` content part，随当前用户消息发送给智能体/LLM。模型是否能理解图片取决于当前 LLM 是否支持视觉输入。

请求体字段：

| 字段 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `user_id` | `string` | 是 | 用户 ID。 |
| `session_id` | `string` | 是 | 会话 ID。 |
| `doc_ids` | `array<string>` | 是 | 已上传文档 ID。 |
| `attachments` | `array<object>` | 否 | 前端附件元数据，可包含 `doc_id`、`filename`、`kind`、预览链接、下载链接等。图片附件建议设置 `kind: "image"`，以便聊天时作为视觉上下文传给 LLM。 |

请求示例：

```json
{
  "user_id": "default_user",
  "session_id": "session-1",
  "doc_ids": ["doc_user_manual"],
  "attachments": [
    {
      "doc_id": "doc_user_manual",
      "filename": "product-manual.pdf",
      "kind": "document",
      "render_url": "http://127.0.0.1:10706/file/render?user_id=default_user&doc_id=doc_user_manual",
      "download_url": "http://127.0.0.1:10706/file/download?user_id=default_user&doc_id=doc_user_manual"
    }
  ]
}
```

响应示例：

```json
{
  "result_code": 0,
  "result_message": "Session context updated",
  "docs": [
    {
      "doc_id": "doc_user_manual",
      "filename": "product-manual.pdf",
      "status": "ready",
      "char_count": 12834,
      "message": "added to session context"
    }
  ]
}
```

### `GET /doc/doc_list`

列出用户已上传文档及其元数据。

Query 参数：

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `user_id` | `string` | 是 | 用户 ID。 |

请求示例：

```bash
curl "http://127.0.0.1:10706/doc/doc_list?user_id=default_user"
```

响应示例：

```json
{
  "result_code": 0,
  "result_message": "document list retrieved successfully",
  "doc_infos": {
    "doc_user_manual": {
      "doc_name": "product-manual.pdf",
      "doc_store_mode": "local",
      "doc_location": "D:/workspace/tasi_agents/default_user/docs/product-manual.pdf",
      "doc_version": "v1.0",
      "size": 234567,
      "doc_hash": "a1b2c3d4",
      "user_id": "default_user",
      "doc_id": "doc_user_manual"
    }
  }
}
```

### `GET /doc/doc_info`

获取单个文档元数据。

Query 参数：

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `user_id` | `string` | 是 | 用户 ID。 |
| `doc_id` | `string` | 是 | 文档 ID。 |

请求示例：

```bash
curl "http://127.0.0.1:10706/doc/doc_info?user_id=default_user&doc_id=doc_user_manual"
```

响应示例：

```json
{
  "result_code": 0,
  "result_message": "document info retrieved successfully",
  "doc_info": {
    "doc_name": "product-manual.pdf",
    "doc_store_mode": "local",
    "doc_location": "D:/workspace/tasi_agents/default_user/docs/product-manual.pdf",
    "doc_version": "v1.0",
    "size": 234567,
    "doc_hash": "a1b2c3d4",
    "user_id": "default_user",
    "doc_id": "doc_user_manual"
  }
}
```

### `DELETE /doc/delete_doc`

删除文档记录及对应存储文件。注意：该接口删除上传文档本体，不等同于从某个知识库索引中移除；知识库索引移除请用 `/kb/knowledge_delete_doc`。

Query 参数：

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `user_id` | `string` | 是 | 用户 ID。 |
| `doc_id` | `string` | 是 | 文档 ID。 |

请求示例：

```bash
curl -X DELETE "http://127.0.0.1:10706/doc/delete_doc?user_id=default_user&doc_id=doc_user_manual"
```

响应示例：

```json
{
  "result_code": 0,
  "result_message": "Document doc_user_manual deleted successfully"
}
```

## File API

### `GET /file/download`

下载用户工作区文件或上传文档文件。

Query 参数：

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `user_id` | `string` | 是 | 用户 ID。 |
| `path` | `string` | 条件必填 | 工作区相对路径。`path` 和 `doc_id` 必须且只能提供一个。 |
| `doc_id` | `string` | 条件必填 | 上传文档 ID。 |

请求示例：

```bash
curl -L "http://127.0.0.1:10706/file/download?user_id=default_user&doc_id=doc_user_manual" -o product-manual.pdf
```

响应示例：返回文件流，响应头通常包含：

```http
HTTP/1.1 200 OK
content-type: application/pdf
content-disposition: attachment; filename="product-manual.pdf"
```

### `GET /file/render`

内联预览用户工作区文件或上传文档文件。支持文本、Markdown、JSON、图片、PDF、Office 转换预览等，具体取决于文件类型和运行环境。

Query 参数：

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `user_id` | `string` | 是 | 用户 ID。 |
| `path` | `string` | 条件必填 | 工作区相对路径。 |
| `doc_id` | `string` | 条件必填 | 上传文档 ID。 |

请求示例：

```bash
curl "http://127.0.0.1:10706/file/render?user_id=default_user&path=reports/summary.md"
```

响应示例：

```http
HTTP/1.1 200 OK
content-type: text/markdown; charset=utf-8
content-disposition: inline; filename="summary.md"

# Summary
...
```

### `GET /file/list`

列出用户工作区中可预览文件。

Query 参数：

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `user_id` | `string` | 是 | 用户 ID。 |
| `limit` | `number` | 否 | 返回数量，默认 `120`，最大 `500`。 |

请求示例：

```bash
curl "http://127.0.0.1:10706/file/list?user_id=default_user&limit=50"
```

响应示例：

```json
{
  "result_code": 0,
  "result_message": "Success",
  "files": [
    {
      "path": "reports/summary.md",
      "name": "summary.md",
      "size": 2048,
      "modified_time": "2026-06-22T09:00:00+08:00",
      "render_url": "http://127.0.0.1:10706/file/render?user_id=default_user&path=reports%2Fsummary.md",
      "download_url": "http://127.0.0.1:10706/file/download?user_id=default_user&path=reports%2Fsummary.md"
    }
  ]
}
```

### `POST /file/export_message_pdf`

将助手回复或 HTML 内容导出为 PDF 文件。

请求体字段：

| 字段 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `title` | `string` | 否 | PDF 标题，默认 `Assistant Reply`。 |
| `content` | `string` | 条件必填 | Markdown 或纯文本内容。`content` 与 `html` 至少一个非空。 |
| `html` | `string \| null` | 条件必填 | HTML 内容。传入后可用于更精细的排版。 |

请求示例：

```json
{
  "title": "Assistant Reply",
  "content": "# Markdown 内容",
  "html": null
}
```

响应示例：返回 PDF 文件流。

```http
HTTP/1.1 200 OK
content-type: application/pdf
content-disposition: attachment; filename="assistant-reply.pdf"
```

## Agent API

### `GET /agent/get_agents`

获取用户智能体配置列表。

Query 参数：`user_id` 必填。

请求示例：

```bash
curl "http://127.0.0.1:10706/agent/get_agents?user_id=default_user"
```

响应示例：

```json
{
  "result_code": 0,
  "result_message": "Success",
  "agents": {
    "root_agent": {
      "name": "root_agent",
      "agent_class": "LoopAgent",
      "description": "Root orchestration agent",
      "tools": ["kb_search"],
      "kb_id": "product-docs",
      "max_iterations": 15,
      "temperature": 0.7,
      "max_conversation_docs": 10
    }
  }
}
```

### `POST /agent/create_agents`

创建智能体配置。`agent_config` 会保存到用户智能体目录。

请求体字段：

| 字段 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `user_id` | `string` | 否 | 用户 ID。建议传入，用于保存到对应用户的智能体配置目录。 |
| `agent_name` | `string` | 是 | 智能体配置名。 |
| `agent_config` | `object` | 是 | 完整智能体配置。常见键包括 `name`、`agent_class`、`description`、`instruction`、`tools`、`workflow`、`kb_id`、`max_iterations`、`temperature`、`max_conversation_docs` 等。 |

`agent_config` 常用配置键：

| 配置键 | 类型 | 适用智能体 | 说明 |
| --- | --- | --- | --- |
| `name` | `string` | 全部 | YAML 中保存的智能体名。如果与 `agent_name` 不同，保存后的 YAML 文件名会跟随 `name`。 |
| `agent_class` | `string` | 全部 | 智能体实现类型。支持 `BaseAgent`、`LLMAgent`、`RAGAgent`、`LoopAgent`、`WorkflowAgent`、`LiveAgent`、`LiveModel`。 |
| `description` | `string` | 全部 | 智能体简短说明，用于 UI 和智能体选择。 |
| `instruction` | `string` | 全部 | 系统提示词或角色指令。 |
| `memory` | `boolean` | 全部 | 普通加载时是否启用记忆。部分运行时链路仍可能通过 `agent_args` 临时禁用 memory。 |
| `tools` | `array<string \| object>` | `BaseAgent`、`LoopAgent`、`LiveAgent` | 工具名或工具配置对象。`RAGAgent` 不使用 `tools`，因为知识库检索内置在智能体中。 |
| `workflow` | `object` | `WorkflowAgent` | 工作流定义，包含 `start`、`max_steps`、`nodes` 和可选 `output`/`answer`。配置格式见下方“WorkflowAgent 工作流配置”。 |
| `sub_agents` | `array<object>` | `BaseAgent`、`LoopAgent` | 子智能体定义。`LiveAgent` 会忽略 `sub_agents`，复杂任务通过 live task queue 委派。 |
| `max_iterations` / `max_iteration` | `number` | `LoopAgent` | 最大推理/工具调用轮数。 |
| `temperature` | `number` | LLM 类智能体 | 模型采样温度。 |
| `reasoning_enabled` | `boolean` | 全部智能体类型 | 持久化推理开关；开启后返回模型提供的推理片段。 |
| `max_conversation_docs` | `number` | 聊天智能体 | 最多注入多少条会话文档上下文。 |
| `kb_id` | `string` | `RAGAgent`、知识库工具 | 兼容旧单库配置；新配置推荐使用多库字段。 |
| `kb_ids` | `array<string>` | `RAGAgent` | 知识库多选；逐库检索后合并结果和引用。显式 `[]` 禁用知识库检索。 |
| `kb_search` | `object` | `LoopAgent` | 固定工具配置：`enabled`、`kb_ids`、`doc_ids`、`top_k`、`retrieval_type`、`retrieval_threshold`。旧 `kb_search.kb_id` 仍兼容；`kb_search.kb_ids: []` 使用默认用户知识库，禁用工具应设置 `enabled: false`。 |
| `top_k` | `number` | `RAGAgent`、知识库工具 | 每个知识库的检索数量。 |
| `retrieval_type` | `string` | `RAGAgent`、知识库工具 | 检索类型，例如 `rt_vector`、`rt_keyword`、`rt_hybrid`。 |
| `retrieval_threshold` | `number` | `RAGAgent`、知识库工具 | 检索相似度阈值。 |
| `knowledge_base_only` | `boolean` | `RAGAgent` | 持久化的仅知识库回答模式。设为 `true` 时，只根据检索到的知识库上下文回答；证据不足时使用 `refusal_instruction`。设为 `false` 时，知识库上下文作为主要依据，但可补充模型通用知识并说明。 |
| `refusal_instruction` | `string` | `RAGAgent` | `knowledge_base_only=true` 且检索证据不足时的拒答/说明策略。旧字段 `response_instruction` 会被规范化为该字段。 |
| `loop_agent_name` / `target_agent_name` | `string` | `LiveAgent` | 复杂任务排队时调用的后端 LoopAgent 名称。 |
| `llm_agent_name` / `target_agent_name` | `string` | `LiveModel` | realtime 前端小模型后面调用的后端 LLMAgent 名称。 |

注意：

- `/agent/create_agents` 保存的是持久化 `agent_config`；`/chat/interact_chat` 的 `agent_args` 可以对单次请求/会话做运行时覆盖。
- 对 `RAGAgent`，持久化多库选择使用 `kb_ids`；显式空数组表示不使用知识库。运行时 `agent_args.use_knowledge_base=false` 也可关闭检索。
- 对 `RAGAgent`，`doc_ids` 更适合作为运行时文档过滤参数。需要限定某次聊天只查指定文档时，在 `/chat/interact_chat.agent_args.doc_ids` 中传入。

请求示例：

```json
{
  "user_id": "default_user",
  "agent_name": "support_agent",
  "agent_config": {
    "name": "support_agent",
    "agent_class": "LoopAgent",
    "description": "售后支持智能体",
    "instruction": "你负责回答售后支持问题。",
    "tools": [
      "kb_search"
    ],
    "max_iterations": 10,
    "temperature": 0.5,
    "max_conversation_docs": 10,
    "reasoning_enabled": true,
    "kb_search": {
      "enabled": true,
      "kb_ids": [
        "support-kb",
        "product-docs"
      ],
      "doc_ids": [],
      "top_k": 3,
      "retrieval_type": "rt_hybrid",
      "retrieval_threshold": 0.1
    }
  }
}
```

RAGAgent 仅知识库模式创建示例：

```json
{
  "user_id": "default_user",
  "agent_name": "product_rag",
  "agent_config": {
    "name": "product_rag",
    "agent_class": "RAGAgent",
    "description": "只根据产品知识库回答问题。",
    "instruction": "请使用私有产品知识库回答产品问题。",
    "memory": false,
    "top_k": 5,
    "retrieval_type": "rt_hybrid",
    "retrieval_threshold": 0.1,
    "knowledge_base_only": true,
    "refusal_instruction": "知识库中没有足够信息回答这个问题。",
    "kb_ids": [
      "product-docs",
      "internal-faq"
    ],
    "reasoning_enabled": true
  }
}
```

WorkflowAgent 工作流创建示例：

```json
{
  "user_id": "default_user",
  "agent_name": "rag_workflow",
  "agent_config": {
    "name": "rag_workflow",
    "agent_class": "WorkflowAgent",
    "description": "先检索知识库，再根据检索结果回答。",
    "instruction": "你是一个可靠的工作流智能体。",
    "memory": true,
    "workflow": {
      "start": "start",
      "max_steps": 20,
      "nodes": {
        "start": {
          "type": "start",
          "next": "knowledge"
        },
        "knowledge": {
          "type": "kb_search",
          "query": "{{query}}",
          "kb_id": "product-docs",
          "top_k": 3,
          "retrieval_type": "rt_hybrid",
          "retrieval_threshold": 0.1,
          "output_key": "references",
          "next": "llm"
        },
        "llm": {
          "type": "llm",
          "stream": true,
          "instruction": "请根据知识库上下文回答。",
          "prompt": "问题：{{query}}\n\n知识库上下文：\n{{references.result}}",
          "output_key": "llm_result",
          "next": "answer"
        },
        "answer": {
          "type": "answer",
          "content": "{{llm_result}}"
        }
      }
    }
  }
}
```

WorkflowAgent 工作流配置：

| 字段 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `workflow.start` | `string` | 否 | 起始节点 ID。未传时使用 `nodes` 中的第一个节点。 |
| `workflow.max_steps` | `number` | 否 | 最大执行步数，默认 `20`，有效范围 `1-100`。 |
| `workflow.nodes` | `object \| array` | 是 | 节点集合。对象格式为 `{节点ID: 节点配置}`；数组格式会使用节点 `id`/`name` 或自动生成 ID。 |
| `workflow.output` / `workflow.answer` | `string \| object` | 否 | 没有 `answer` 节点停止时的最终输出模板。 |

节点公共字段：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `type` | `string` | 节点类型。运行时只读识别，不需要在节点编辑器里二次选择。 |
| `next` | `string` | 默认下一个节点 ID。`answer`、`human_input` 会停止执行，`if_else` 使用分支决定下一个节点。 |
| `output_key` | `string` | 输出变量别名。节点输出始终可用 `{{节点ID}}` 引用；配置 `output_key` 后还可用 `{{output_key}}` 引用，例如 `{{references.result}}`。 |
| `return_content` | `boolean` | 为 `true` 时，该节点输出会作为中间消息返回。 |
| `ui` | `object` | 仅供节点编辑器保存坐标等 UI 状态，运行时忽略。 |

支持的节点类型：

| `type` | 作用 | 关键配置 |
| --- | --- | --- |
| `start` / `input` | 生成初始输入对象 `{query, question}`。 | `next` |
| `llm` / `ai_chat` / `question_optimization` | 调用当前智能体 LLM。 | `instruction`/`system_prompt`、`prompt`/`input`/`query`、`stream`、`output_key`、`next` |
| `kb_search` / `knowledge_retrieval` | 检索知识库。 | `query`、`kb_id`、`doc_ids`、`doc_version`、`top_k`、`retrieval_type`、`retrieval_threshold`、`output_key`、`next` |
| `tool` / `mcp_call` | 调用可直接执行的工具。 | `tool`/`tool_name`、`args`/`inputs`、`output_key`、`next`。可选工具来自 `GET /agent/get_tools`，不包含 skills。 |
| `agent` / `app` / `sub_workflow` | 调用另一个智能体。 | `agent`/`agent_name`、`input`/`query`、`agent_args`、`output_key`、`next` |
| `if_else` / `router` / `condition` / `conditional_branch` | 条件分支。 | `condition.left`、`condition.op`、`condition.right`、`condition.then`、`condition.else`，或 `branches` + `else`/`default` |
| `template` / `template_transform` | 渲染模板文本。 | `template`/`content`、`output_key`、`next` |
| `variable_assigner` / `assign` / `set` | 批量设置变量。 | `assignments`/`variables`、`next` |
| `document_parse` / `document_extractor` / `doc_extractor` / `doc_parse` | 解析 PDF、DOCX、图片等文档。 | `path`/`doc_location`/`file_path`、`doc_name`/`filename`、`doc_id`、`doc_store_mode`、`start_page`、`end_page`、`output_key`、`next` |
| `answer` / `end` / `specified_reply` | 输出最终回复并停止。 | `content`/`answer`/`input` |
| `human_input` / `human` / `form` | 输出提示并暂停工作流。 | `prompt`/`content` |

模板变量使用 `{{变量名}}`。内置变量包括 `{{query}}`、`{{input}}`、`{{history}}`、`{{run_id}}`、`{{_previous_node}}`、`{{_previous_output}}`；支持点路径和数组下标，例如 `{{references.result}}`、`{{doc.chunks.0.content}}`。工作流通过 `intermediate_chunk` 返回节点 started/completed 事件，通过 `final_chunk` 返回流式模型输出或最终答案；每次运行状态会写入 `workspace/{user_id}/workflow_runs/{run_id}.json`。更完整的配置说明见 [工作流配置说明](workflow_config.md)。

响应示例：

```json
{
  "result_code": 0,
  "result_message": "Agent created successfully"
}
```

### `PUT /agent/update_agents`

更新智能体配置。请求体格式与 `/agent/create_agents` 相同。

请求示例：

```json
{
  "user_id": "default_user",
  "agent_name": "support_agent",
  "agent_config": {
    "name": "support_agent",
    "agent_class": "LoopAgent",
    "description": "售后支持智能体",
    "instruction": "优先基于知识库回答，无法确定时说明缺少依据。",
    "tools": ["kb_search"],
    "kb_id": "support-kb",
    "max_iterations": 12,
    "temperature": 0.3,
    "max_conversation_docs": 8
  }
}
```

响应示例：

```json
{
  "result_code": 0,
  "result_message": "Agent updated successfully"
}
```

### `DELETE /agent/delete_agents`

删除智能体配置。

请求体字段：`user_id` 可选但建议传；`agent_name` 必填。

请求示例：

```json
{
  "user_id": "default_user",
  "agent_name": "support_agent"
}
```

响应示例：

```json
{
  "result_code": 0,
  "result_message": "Agent deleted successfully"
}
```

### `GET /agent/get_agent_settings`

获取智能体运行设置和完整配置。所有类型的 `settings` 均包含 `reasoning_enabled`、`temperature`、`max_conversation_docs`；`LoopAgent` 还返回 `max_iterations`。

Query 参数：`user_id`、`agent_name` 必填。

请求示例：

```bash
curl "http://127.0.0.1:10706/agent/get_agent_settings?user_id=default_user&agent_name=root_agent"
```

响应示例：

```json
{
  "result_code": 0,
  "result_message": "Success",
  "agent_name": "root_agent",
  "settings": {
    "temperature": 0.7,
    "max_conversation_docs": 10,
    "max_iterations": 15,
    "reasoning_enabled": true
  },
  "agent_config": {
    "name": "root_agent",
    "agent_class": "LoopAgent",
    "tools": [
      "kb_search"
    ],
    "kb_id": "product-docs",
    "reasoning_enabled": true
  }
}
```

推理默认值按类型与保存配置解析：未显式配置时，LoopAgent/TaskAgent 为 `true`，其他类型为 `false`；TaskAgent 的内置默认配置显式设为 `false`。

### `PUT /agent/update_agent_settings`

更新智能体运行设置。支持字段：`max_iterations`/`max_iteration`、`temperature`、`max_conversation_docs`、`reasoning_enabled`。

约束：`max_iterations` 范围 `1-100`；`temperature` 范围 `0-2`；`max_conversation_docs` 范围 `0-50`；`max_iterations` 仅对 `LoopAgent` 生效。

请求示例：

```json
{
  "user_id": "default_user",
  "agent_name": "root_agent",
  "settings": {
    "max_iterations": 15,
    "temperature": 0.7,
    "max_conversation_docs": 10,
    "reasoning_enabled": true
  }
}
```

响应示例：

```json
{
  "result_code": 0,
  "result_message": "Agent settings updated successfully",
  "agent_name": "root_agent",
  "settings": {
    "temperature": 0.7,
    "max_conversation_docs": 10,
    "max_iterations": 15,
    "reasoning_enabled": true
  },
  "agent_config": {
    "name": "root_agent",
    "agent_class": "LoopAgent",
    "max_iterations": 15,
    "temperature": 0.7,
    "max_conversation_docs": 10,
    "reasoning_enabled": true
  }
}
```

`reasoning_enabled` 适用于所有智能体类型；传 `null` 删除保存的覆盖值，恢复类型默认行为。`kb_ids` 和 `kb_search` 不属于此精简 settings 接口，须通过 `/agent/create_agents` 或 `/agent/update_agents` 的完整 `agent_config` 保存。

### `GET /agent/get_mcps`

获取 MCP 配置。

Query 参数：`user_id` 必填。

请求示例：

```bash
curl "http://127.0.0.1:10706/agent/get_mcps?user_id=default_user"
```

响应示例：

```json
{
  "result_code": 0,
  "result_message": "Success",
  "mcp_configs": {
    "browser": {
      "command": "npx",
      "args": ["@modelcontextprotocol/server-playwright"],
      "enabled": true
    }
  }
}
```

### `GET /agent/get_tools`

获取当前用户可在工作流工具节点中直接执行的工具列表及参数 schema。该列表不包含 skills；skills 通过独立的 skill 机制使用，不作为工具节点的可选工具。

Query 参数：`user_id` 必填。

请求示例：

```bash
curl "http://127.0.0.1:10706/agent/get_tools?user_id=default_user"
```

响应示例：

```json
{
  "result_code": 0,
  "result_message": "Success",
  "tools": [
    {
      "name": "shell",
      "display_name": "shell",
      "description": "Execute PowerShell commands in foreground or background.",
      "parameters": {
        "type": "object",
        "properties": {
          "command": {
            "type": "string",
            "description": "The PowerShell command to execute."
          },
          "timeout": {
            "type": "integer",
            "default": 120
          },
          "run_in_background": {
            "type": "boolean",
            "default": false
          }
        },
        "required": ["command"]
      }
    }
  ]
}
```

### `PUT /agent/update_mcp_configs`

替换/更新 MCP 配置。

请求示例：

```json
{
  "user_id": "default_user",
  "mcp_configs": {
    "browser": {
      "command": "npx",
      "args": ["@modelcontextprotocol/server-playwright"],
      "enabled": true
    }
  }
}
```

响应示例：

```json
{
  "result_code": 0,
  "result_message": "Mcp updated successfully"
}
```

### `GET /agent/get_skills`

获取用户可用技能列表和详情。

Query 参数：`user_id` 必填。

请求示例：

```bash
curl "http://127.0.0.1:10706/agent/get_skills?user_id=default_user"
```

响应示例：

```json
{
  "result_code": 0,
  "result_message": "Success",
  "skills": ["solution-doc-generator"],
  "skill_details": {
    "solution-doc-generator": {
      "name": "solution-doc-generator",
      "description": "Generate consulting-style solution documents.",
      "skill_dir": "docs/solutions/solution-doc-generator"
    }
  }
}
```

### `DELETE /agent/delete_skills`

删除技能目录。

请求示例：

```json
{
  "user_id": "default_user",
  "skill_dir": "docs/solutions/solution-doc-generator"
}
```

响应示例：

```json
{
  "result_code": 0,
  "result_message": "Skill deleted successfully"
}
```

### `POST /agent/upload_skills`

上传技能压缩包。请求格式为 `multipart/form-data`。

| 字段 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `data` | `string` | 是 | JSON 字符串，包含 `user_id`。 |
| `files` | `file[]` | 是 | 技能压缩包文件。 |

`data` 示例：

```json
{
  "user_id": "default_user"
}
```

请求示例：

```bash
curl -X POST "http://127.0.0.1:10706/agent/upload_skills" \
  -F 'data={"user_id":"default_user"}' \
  -F "files=@solution-doc-generator.zip"
```

响应示例：

```json
{
  "result_code": 0,
  "result_message": "Skill archive uploaded successfully",
  "uploaded_skills": ["solution-doc-generator"],
  "upload_details": {
    "solution-doc-generator.zip": {
      "uploaded_skills": ["solution-doc-generator"],
      "errors": []
    }
  }
}
```

## LLM API

### `PUT /llm/update_llm_configs`

替换 `llms` 配置并刷新运行时配置。`llms` 以模型名为 key。

请求示例：

```json
{
  "user_id": "default_user",
  "llms": {
    "deepseek-chat": {
      "vendor": "deepseek",
      "base_url": "https://api.deepseek.com/v1",
      "api_key": "sk-..."
    }
  }
}
```

响应示例：

```json
{
  "result_code": 0,
  "result_message": "Llm settings updated successfully"
}
```

## User API

### `POST /user/register`

注册用户。首个用户可成为管理员；后续用户通常需要管理员预先添加手机号。

请求示例：

```json
{
  "username": "alice",
  "password": "StrongPassword123",
  "phone": "13800000000",
  "role": "user"
}
```

响应示例：

```json
{
  "result_code": 0,
  "result_message": "User registered successfully",
  "user_id": "alice",
  "username": "alice",
  "role": "user",
  "phone": "13800000000"
}
```

### `POST /user/login`

登录。`username` 可为用户名或手机号。

请求示例：

```json
{
  "username": "alice",
  "password": "StrongPassword123"
}
```

响应示例：

```json
{
  "result_code": 0,
  "result_message": "Login successful",
  "user_id": "alice",
  "username": "alice",
  "role": "user",
  "phone": "13800000000"
}
```

### `GET /user/profile`

获取用户资料。

Query 参数：`user_id` 可选；未传时返回默认/当前上下文用户行为取决于实现。

请求示例：

```bash
curl "http://127.0.0.1:10706/user/profile?user_id=alice"
```

响应示例：

```json
{
  "result_code": 0,
  "result_message": "Success",
  "user": {
    "user_id": "alice",
    "username": "alice",
    "role": "user",
    "phone": "13800000000",
    "created_at": "2026-06-22T09:00:00+00:00"
  }
}
```

### `PUT /user/profile`

更新用户名或密码。修改密码时必须提供当前密码。

请求示例：

```json
{
  "user_id": "alice",
  "username": "alice_new",
  "current_password": "StrongPassword123",
  "new_password": "NewStrongPassword456"
}
```

响应示例：

```json
{
  "result_code": 0,
  "result_message": "Profile updated successfully",
  "user": {
    "user_id": "alice",
    "username": "alice_new",
    "role": "user",
    "phone": "13800000000"
  }
}
```

### `POST /user/list`

管理员列出用户和允许注册的手机号。

请求示例：

```json
{
  "actor_user_id": "admin"
}
```

响应示例：

```json
{
  "result_code": 0,
  "result_message": "Success",
  "users": [
    {
      "user_id": "admin",
      "username": "admin",
      "role": "admin",
      "phone": "13900000000"
    }
  ],
  "allowed_phones": [
    {
      "phone": "13800000000",
      "created_by": "admin",
      "created_at": "2026-06-22T09:00:00+00:00"
    }
  ]
}
```

### `POST /user/phones`

管理员添加允许注册的手机号。

请求示例：

```json
{
  "actor_user_id": "admin",
  "phone": "13800000000"
}
```

响应示例：

```json
{
  "result_code": 0,
  "result_message": "Phone added successfully",
  "users": [],
  "allowed_phones": [
    {
      "phone": "13800000000",
      "created_by": "admin",
      "created_at": "2026-06-22T09:00:00+00:00"
    }
  ]
}
```

### `POST /user/reset_password`

管理员可重置其他账号的密码。请求体中的 `user_id` 是目标用户 ID，`new_password` 长度为 8 至 256 个字符，不能全部为空白。操作人由登录身份确定。修改自己的密码请使用 `PUT /user/profile` 并提供当前密码。

成功后返回 `result_code: 0`，不返回密码或登录凭据。目标用户的旧登录会话和网页对话发布链接失效。使用 Cookie 登录时须提交 `X-CSRF-Token` 请求头。

### `DELETE /user/delete`

管理员删除用户。不能删除自己或最后一个管理员。

请求示例：

```json
{
  "actor_user_id": "admin",
  "user_id": "alice"
}
```

响应示例：

```json
{
  "result_code": 0,
  "result_message": "User deleted successfully",
  "users": [],
  "allowed_phones": []
}
```

## History API

### `POST /history/append`

追加历史记录。`user_id` 实际必填。

Assistant 历史消息可能包含 `extra.citations` 和 `extra.followup_questions`；字段结构见 `/chat/interact_chat` 的“引用溯源与追加问题 chunk”说明。

请求示例：

```json
{
  "user_id": "default_user",
  "record_type": "user_text",
  "text": "你好",
  "session_id": "session-1",
  "agent_name": "root_agent",
  "source": "external_client",
  "extra": {
    "client": "mobile"
  }
}
```

响应示例：

```json
{
  "result_code": 0,
  "result_message": "history appended"
}
```

### `GET /history/records`

获取历史记录，`limit` 默认 `100`；传 `limit=0` 或空值时可按实现返回更多/全部记录。

Query 参数：`user_id` 必填，`session_id` 和 `limit` 可选。

请求示例：

```bash
curl "http://127.0.0.1:10706/history/records?user_id=default_user&session_id=session-1&limit=50"
```

响应示例：

```json
{
  "result_code": 0,
  "result_message": "history loaded",
  "records": [
    {
      "type": "user_text",
      "text": "你好",
      "session_id": "session-1",
      "agent_name": "root_agent",
      "source": "interactive_app",
      "time": "2026-06-22T09:00:00+08:00",
      "extra": {}
    },
    {
      "type": "final_result",
      "text": "你好，有什么可以帮你？",
      "session_id": "session-1",
      "agent_name": "root_agent",
      "source": "interactive_app",
      "time": "2026-06-22T09:00:05+08:00",
      "extra": {}
    }
  ]
}
```

### `GET /history/sessions`

获取用户历史会话 ID 列表。

Query 参数：`user_id` 必填。

请求示例：

```bash
curl "http://127.0.0.1:10706/history/sessions?user_id=default_user"
```

响应示例：

```json
{
  "result_code": 0,
  "result_message": "history sessions loaded",
  "sessions": ["session-1", "session-20260622-demo"]
}
```

### `DELETE /history/delete`

删除历史记录。`session_id` 为空时删除该用户全部历史。

请求示例：

```json
{
  "user_id": "default_user",
  "session_id": "session-1"
}
```

响应示例：

```json
{
  "result_code": 0,
  "result_message": "history deleted",
  "deleted_count": 12
}
```

## Scheduled Tasks API

### `GET /tasks/list`

获取计划任务列表。

Query 参数：`user_id` 必填。

请求示例：

```bash
curl "http://127.0.0.1:10706/tasks/list?user_id=default_user"
```

响应示例：

```json
{
  "result_code": 0,
  "result_message": "Success",
  "tasks": [
    {
      "id": "task_daily_summary",
      "name": "每日总结",
      "prompt": "生成今日工作总结",
      "agentName": "root_agent",
      "sessionId": "session-tasks",
      "deliver": true,
      "enabled": true,
      "deleteAfterRun": false,
      "executionMode": "workspace",
      "status": "pending",
      "isRunning": false,
      "nextRunAt": "2026-06-23T09:00:00+08:00",
      "lastRunAt": "",
      "lastResult": "",
      "lastError": "",
      "lastStatus": "",
      "runCount": 0,
      "createdAt": "2026-06-22T09:00:00+08:00",
      "updatedAt": "2026-06-22T09:00:00+08:00",
      "scheduleType": "daily",
      "scheduleHour": 9,
      "scheduleMinute": 0,
      "timezone": "Asia/Shanghai"
    }
  ]
}
```

### `GET /tasks/live_queue`

获取 live agent 后台队列中的任务卡列表。任务卡包含队列状态、用户请求、执行结果，以及 loop/task agent 写入的思考过程和中间结果。

Query 参数：

| 参数 | 类型 | 必填 | 默认值 | 说明 |
| --- | --- | --- | --- | --- |
| `user_id` | `string` | 是 | 无 | 用户 ID。 |
| `limit` | `number` | 否 | `50` | 最多返回任务数量。 |
| `session_id` | `string` | 否 | 空字符串 | 传入后只返回指定会话的队列任务。 |

请求示例：

```bash
curl "http://127.0.0.1:10706/tasks/live_queue?user_id=default_user&limit=20&session_id=session-1"
```

响应示例：

```json
{
  "result_code": 0,
  "result_message": "Success",
  "tasks": [
    {
      "id": "live_task_123",
      "user_id": "default_user",
      "session_id": "session-1",
      "status": "completed",
      "prompt": "查一下明天从北京到邢台的车票",
      "summary": "已完成车票查询",
      "result": "查询结果...",
      "trace": [
        {
          "type": "intermediate_chunk",
          "content": "正在分析出发地、目的地和日期..."
        }
      ]
    }
  ]
}
```

### `POST /tasks/create`

创建计划任务。

请求体字段：

| 字段 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `user_id` | `string` | 是 | 用户 ID。 |
| `name` | `string` | 是 | 任务名称。 |
| `prompt` | `string` | 是 | 任务执行时发送给智能体的提示词。 |
| `scheduleType` | `string` | 否 | `once`、`interval`、`daily`、`weekly`、`monthly`。默认 `daily`。 |
| `runAt` | `string` | 条件必填 | `once` 使用，ISO 时间字符串。 |
| `intervalMinutes` | `number` | 否 | `interval` 使用，间隔分钟数，最小按实现归一为 `1`。 |
| `scheduleHour` | `number` | 否 | `daily`/`weekly`/`monthly` 使用，`0-23`。 |
| `scheduleMinute` | `number` | 否 | `daily`/`weekly`/`monthly` 使用，`0-59`。 |
| `scheduleWeekdays` | `array<number>` | 否 | `weekly` 使用，取值 `0-6`。 |
| `scheduleMonthDays` | `array<number>` | 否 | `monthly` 使用，取值 `1-31`。 |
| `agentName` | `string` | 否 | 智能体名称，默认 `root_agent`。 |
| `sessionId` | `string` | 否 | 任务写入/使用的会话 ID。 |
| `timezone` | `string` | 否 | 时区，默认 `Asia/Shanghai`。 |
| `deliver` | `boolean` | 否 | 是否投递/写入执行结果。 |
| `enabled` | `boolean` | 否 | 创建后是否启用。 |
| `executionMode` | `string` | 否 | 执行模式，会写入 `agent_args.execution_mode`。 |

请求示例：

```json
{
  "user_id": "default_user",
  "name": "每日总结",
  "prompt": "生成今日工作总结",
  "scheduleType": "daily",
  "runAt": "",
  "intervalMinutes": 60,
  "scheduleHour": 9,
  "scheduleMinute": 0,
  "scheduleWeekdays": [],
  "scheduleMonthDays": [],
  "agentName": "root_agent",
  "sessionId": "",
  "timezone": "Asia/Shanghai",
  "deliver": true,
  "enabled": true,
  "executionMode": "workspace"
}
```

响应示例：

```json
{
  "result_code": 0,
  "result_message": "Task created successfully",
  "status": "",
  "task": {
    "id": "task_daily_summary",
    "name": "每日总结",
    "prompt": "生成今日工作总结",
    "agentName": "root_agent",
    "sessionId": "",
    "deliver": true,
    "enabled": true,
    "deleteAfterRun": false,
    "executionMode": "workspace",
    "status": "pending",
    "isRunning": false,
    "nextRunAt": "2026-06-23T09:00:00+08:00",
    "lastRunAt": "",
    "lastResult": "",
    "lastError": "",
    "lastStatus": "",
    "runCount": 0,
    "createdAt": "2026-06-22T09:00:00+08:00",
    "updatedAt": "2026-06-22T09:00:00+08:00",
    "scheduleType": "daily",
    "scheduleHour": 9,
    "scheduleMinute": 0,
    "timezone": "Asia/Shanghai"
  }
}
```

### `PUT /tasks/update`

更新计划任务。除 `user_id` 和 `id` 外，其他字段均可按需传入；未传字段保持原值。

请求示例：

```json
{
  "user_id": "default_user",
  "id": "task_daily_summary",
  "name": "每日总结 9:30",
  "scheduleType": "daily",
  "scheduleHour": 9,
  "scheduleMinute": 30,
  "enabled": true,
  "executionMode": "workspace"
}
```

响应示例：

```json
{
  "result_code": 0,
  "result_message": "Task updated successfully",
  "status": "",
  "task": {
    "id": "task_daily_summary",
    "name": "每日总结 9:30",
    "prompt": "生成今日工作总结",
    "agentName": "root_agent",
    "sessionId": "",
    "deliver": true,
    "enabled": true,
    "executionMode": "workspace",
    "status": "pending",
    "isRunning": false,
    "nextRunAt": "2026-06-23T09:30:00+08:00",
    "scheduleType": "daily",
    "scheduleHour": 9,
    "scheduleMinute": 30,
    "timezone": "Asia/Shanghai"
  }
}
```

### `DELETE /tasks/delete`

删除计划任务。

请求示例：

```json
{
  "user_id": "default_user",
  "id": "task_daily_summary"
}
```

响应示例：

```json
{
  "result_code": 0,
  "result_message": "Task deleted successfully"
}
```

### `POST /tasks/run_now`

立即执行计划任务。如果任务已在运行，`status` 可能返回 `already_running`；成功启动通常返回 `started`。

请求示例：

```json
{
  "user_id": "default_user",
  "id": "task_daily_summary"
}
```

响应示例：

```json
{
  "result_code": 0,
  "result_message": "Task started",
  "status": "started",
  "task": {
    "id": "task_daily_summary",
    "name": "每日总结",
    "status": "running",
    "isRunning": true,
    "runCount": 1,
    "lastRunAt": "2026-06-22T10:00:00+08:00",
    "lastResult": "",
    "lastError": ""
  }
}
```

## 其他 API 路由

### 会话执行与审计

- `GET /chat/approvals`
- `GET /chat/runs`
- `POST /chat/runs`
- `GET /chat/runs/{run_id}`
- `GET /chat/runs/{run_id}/events`
- `POST /chat/runs/{run_id}/messages`
- `POST /chat/runs/{run_id}/cancel`
- `POST /chat/run_requests/{request_id}/cancel`
- `POST /chat/approvals/{approval_id}/decision`
- `DELETE /chat/tool_grants`
- `GET /chat/runtime_settings`
- `PUT /chat/runtime_settings`
- `PATCH /chat/runtime_settings/concurrency`
- `GET /chat/task_monitor`
- `GET /chat/task_monitor/tool_stats`
- `GET /chat/task_monitor/{task_id}/audit`
- `POST /chat/task_monitor/{task_id}/cancel`
- `GET /chat/task_nodes`
- `GET /chat/usage`
- `GET /chat/usage/rankings`
- `PUT /chat/usage/quota`

### 对话发布

- `POST /chat/publication`
- `DELETE /chat/publication`
- `POST /chat/embed`

### 智能体版本与 MCP

- `POST /agent/generate_workflow`
- `GET /agent/prompts`
- `GET /agent/revisions/{kind}/{name}`
- `GET /agent/revisions/{kind}/{name}/{version}`
- `POST /agent/revisions/{kind}/{name}`
- `POST /agent/revisions/{kind}/{name}/publish`
- `POST /agent/revisions/agent/{name}/rollback`
- `GET /agent/oauth`
- `GET /agent/oauth/callback`
- `POST /agent/oauth/callback`
- `POST /agent/oauth/{name}/discover`
- `POST /agent/oauth/{name}/start`
- `DELETE /agent/oauth/{name}`

### 会话历史与项目

- `GET /history/session_summaries`
- `GET /history/branch_points`
- `POST /history/branch`
- `GET /history/projects`
- `POST /history/projects`
- `PUT /history/projects/{project_id}`
- `DELETE /history/projects/{project_id}`
- `POST /history/project_session`
- `GET /history/session_project`
- `PUT /history/session_project`

### 登录会话与用户画像

- `GET /user/session`
- `POST /user/session/refresh`
- `POST /user/logout`
- `GET /user/personalization`
- `PUT /user/personalization`
- `DELETE /user/personalization`
- `DELETE /user/personalization/learned`
- `DELETE /user/personalization/suggestions`

### 团队

- `GET /teams`
- `POST /teams`
- `GET /teams/{team}`
- `PUT /teams/{team}/members/{account}`
- `DELETE /teams/{team}/members/{account}`
- `POST /teams/{team}/shares`
- `DELETE /teams/{team}/shares/{item}`
- `POST /teams/{team}/shares/{item}/copy`

### 知识库调优

- `GET /kb/knowledge_tuning/baseline`
- `POST /kb/knowledge_tuning/baseline`
- `POST /kb/knowledge_tuning/compare`

### 执行沙箱

- `GET /sandbox/status`
- `PUT /sandbox/settings`
- `POST /sandbox/probe`
- `GET /sandbox/instances`
- `POST /sandbox/instances`
- `POST /sandbox/instances/{container_id}/{action}`
- `POST /sandbox/instances/{container_id}/save-image`
- `GET /sandbox/images`
- `POST /sandbox/images/upload`
- `POST /sandbox/images/delete`
- `GET /sandbox/images/{image_id}/export`
- `PUT /sandbox/vm/execution`
- `PUT /sandbox/vm/settings`
- `DELETE /sandbox/vm/settings`
- `POST /sandbox/vm/test`
- `GET /sandbox/vms`
- `POST /sandbox/vms/stop`
- `POST /sandbox/vms/cancel`
- `POST /sandbox/vms/save-image`
- `GET /sandbox/vm/images`
- `POST /sandbox/vm/images/upload`
- `POST /sandbox/vm/images/delete`
- `GET /sandbox/vm/images/{archive_id}/export`

### 沙箱产物

- `GET /file/sandbox_artifacts`
