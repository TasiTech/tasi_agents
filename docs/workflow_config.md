# 工作流配置说明

[返回首页](../README.md) | [English](workflow_config_en.md) | [中文](workflow_config.md) | [API 接口文档](api.md)

工作流配置用于 `WorkflowAgent`。它不是单独的资源类型，而是保存在智能体配置的 `agent_config.workflow` 字段里，通过 `/agent/create_agents` 创建、通过 `/agent/update_agents` 更新，通过 `/chat/interact_chat` 执行。WebUI 的工作流页面是同一份 Agent YAML 格式上的可视化编辑器。

## 最小结构

```yaml
agent_class: WorkflowAgent
name: rag_workflow
description: 先检索知识库，再回答问题。
instruction: |
  你是一个可靠的工作流智能体。
memory: true
workflow:
  start: start
  max_steps: 20
  nodes:
    start:
      type: start
      next: knowledge
    knowledge:
      type: kb_search
      query: "{{query}}"
      kb_id: product-docs
      top_k: 3
      retrieval_type: rt_hybrid
      retrieval_threshold: 0.1
      output_key: references
      next: llm
    llm:
      type: llm
      stream: true
      instruction: 请根据知识库上下文回答。
      prompt: |
        问题：{{query}}

        知识库上下文：
        {{references.result}}
      output_key: llm_result
      next: answer
    answer:
      type: answer
      content: "{{llm_result}}"
```

## 保存和执行

创建或更新工作流智能体：

```bash
curl -X POST "http://127.0.0.1:10706/agent/create_agents" \
  -H "Content-Type: application/json" \
  -d '{"user_id":"default_user","agent_name":"rag_workflow","agent_config":{"name":"rag_workflow","agent_class":"WorkflowAgent","instruction":"你是一个工作流智能体。","workflow":{"start":"answer","nodes":{"answer":{"type":"answer","content":"ok"}}}}}'
```

执行工作流：

```bash
curl -X POST "http://127.0.0.1:10706/chat/interact_chat" \
  -H "Content-Type: application/json" \
  -d '{"user_id":"default_user","session_id":"workflow-demo","response_type":"text","agent_name":"rag_workflow","message":{"text":"你好","audio":null,"image":null,"event":null},"history":[]}'
```

可视化编辑器通过 `GET /agent/get_agents?user_id=<user_id>` 列出已有工作流智能体，只保留 `agent_class` 为 `WorkflowAgent` 的配置，并通过 `DELETE /agent/delete_agents` 删除已保存的工作流。

## 执行模型

运行时，`WorkflowAgent` 每次 `generate()` 都会创建新的 `WorkflowRunner`。Runner 会解析工作流、初始化运行变量，然后逐个执行节点，直到 `answer`/`human_input` 节点停止、下一个节点为空，或达到 `max_steps`。

- 每一步都会发出 `intermediate_chunk`，内容类似 `[workflow] <node_id> started` 和 `[workflow] <node_id> completed`。
- 流式 `llm` 节点会在节点运行时直接以 `final_chunk` 输出模型文本；如果流式文本已经等于最终输出，Runner 不会再重复发送一次最终答案。
- 每次运行都会持久化到 `workspace/{user_id}/workflow_runs/{run_id}.json`，包含 `status`、`current_node`、`steps`、`variables`、时间戳、输出预览和错误信息。
- 如果没有停止节点给出最终答案，Runner 会优先使用 `workflow.output`/`workflow.answer`；若未配置，则返回最后一个节点输出。
- `human_input` 当前会以 `paused` 状态停止；基于新人工输入继续同一次运行是后续扩展点。

## 顶层字段

| 字段 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `workflow.start` | `string` | 否 | 起始节点 ID。未配置时使用 `nodes` 中第一个节点。 |
| `workflow.max_steps` | `number` | 否 | 最大执行步数，默认 `20`，运行时会限制在 `1-100`。 |
| `workflow.nodes` | `object \| array` | 是 | 节点集合。推荐对象格式：`节点ID -> 节点配置`。数组格式会使用每个节点的 `id`/`name`，或生成 `node_<index>`。 |
| `workflow.output` / `workflow.answer` | `string \| object` | 否 | 没有 `answer` 节点停止时，用该模板生成最终输出。 |

`nodes` 推荐写成对象，这样节点 ID 稳定，变量引用也更清楚：

```yaml
nodes:
  search:
    type: kb_search
    output_key: references
    next: answer
  answer:
    type: answer
    content: "{{references.result}}"
```

## 节点公共字段

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `type` | `string` | 节点类型。节点编辑器可以只读展示，不需要用户在节点内部再次选择类型。 |
| `next` | `string` | 默认下一个节点 ID。分支节点会覆盖这个逻辑。 |
| `output_key` | `string` | 给当前节点输出起一个变量别名，方便后续节点引用。 |
| `return_content` | `boolean` | 为 `true` 时，把该节点输出作为中间消息返回给前端。 |
| `ui` | `object` | 前端编辑器状态，例如节点坐标。运行时忽略。 |

WebUI 编辑器始终把 `nodes` 保存为对象，并把只供编辑器使用的节点坐标保存在每个节点的 `ui` 字段。

## 输出变量

每个节点执行完成后，输出会被保存到运行时变量里：

| 引用方式 | 作用 |
| --- | --- |
| `{{节点ID}}` | 引用某个节点的完整输出。 |
| `{{节点ID.字段}}` | 引用节点输出对象里的字段。 |
| `{{output_key}}` | 引用节点配置中 `output_key` 指定的别名。 |
| `{{output_key.字段}}` | 引用别名输出对象里的字段，常用于结构化输出。 |
| `{{_previous_output}}` | 引用上一个节点的完整输出。 |
| `{{_previous_node}}` | 引用上一个节点 ID。 |
| `{{input}}` | 原始用户输入的别名。 |
| `{{history}}` | 聊天请求传入的会话历史。 |
| `{{run_id}}` | 当前工作流执行的唯一 ID。 |

示例：

```yaml
knowledge:
  type: kb_search
  query: "{{query}}"
  output_key: references
  next: llm
llm:
  type: llm
  prompt: |
    用户问题：{{query}}
    检索结果：{{references.result}}
```

模板查找支持点路径和列表下标。例如 `{{doc.chunks.0.content}}` 会读取文档解析结果中第一个 chunk 的内容。引用值是对象或数组时，模板渲染会把它序列化为 JSON。

`kb_search` 的输出是对象，常用字段包括：

```json
{
  "kb_id": "product-docs",
  "query": "用户问题",
  "reference_list": [],
  "result": "格式化后的引用文本"
}
```

所以 `{{references.result}}` 会拿到格式化后的知识库文本，而 `{{references.reference_list}}` 会拿到原始引用列表。

## 节点类型

当前运行时按 `type` 的别名选择节点实现：

| `type` | 作用 | 关键字段 |
| --- | --- | --- |
| `start` / `input` | 生成 `{query, question}` 初始输入。 | `next` |
| `llm` / `ai_chat` / `question_optimization` | 调用当前智能体的 LLM。 | `instruction`/`system_prompt`、`prompt`/`input`/`query`、`stream`、`output_key`、`next` |
| `kb_search` / `knowledge_retrieval` | 检索知识库，返回 `kb_id`、`query`、`reference_list`、`result`。 | `query`、`kb_id`、`doc_ids`、`doc_version`、`top_k`、`retrieval_type`、`retrieval_threshold`、`output_key`、`next` |
| `if_else` / `router` / `condition` / `conditional_branch` | 根据条件选择下一个节点。 | `condition`，或 `branches` 加 `else`/`default` |
| `tool` / `mcp_call` | 调用可直接执行的工具。 | `tool`/`tool_name`、`args`/`inputs`、`output_key`、`next` |
| `document_parse` / `document_extractor` / `doc_extractor` / `doc_parse` | 解析 PDF、DOCX、图片等文档。 | `path`/`doc_location`/`file_path`、`doc_name`/`filename`、`doc_id`、`doc_store_mode`、`start_page`、`end_page` |
| `template` / `template_transform` | 渲染模板文本。 | `template`/`content`、`output_key`、`next` |
| `variable_assigner` / `assign` / `set` | 批量设置变量。 | `assignments`/`variables`、`next` |
| `agent` / `app` / `sub_workflow` | 调用另一个智能体。 | `agent`/`agent_name`、`input`/`query`、`agent_args`、`output_key`、`next` |
| `answer` / `end` / `specified_reply` | 输出最终答案并停止。 | `content`/`answer`/`input` |
| `human_input` / `human` / `form` | 输出提示并暂停。 | `prompt`/`content` |

### `start`

生成初始输入对象：

```json
{"query": "用户输入", "question": "用户输入"}
```

常用配置：

```yaml
start:
  type: start
  next: next_node
```

### `llm`

调用当前 `WorkflowAgent` 的 LLM。

| 字段 | 说明 |
| --- | --- |
| `instruction` / `system_prompt` | 当前 LLM 节点的系统提示。未配置时使用智能体 `instruction`。 |
| `prompt` / `input` / `query` | 用户提示模板。默认 `{{query}}`。 |
| `stream` / `streaming` / `stream_output` | 是否流式输出，默认 `true`。 |

```yaml
llm:
  type: llm
  stream: false
  instruction: 请把内容整理成三条要点。
  prompt: "{{draft}}"
  output_key: summary
  next: answer
```

### `kb_search`

检索知识库，并输出 `kb_id`、`query`、`reference_list`、`result`。

| 字段 | 说明 |
| --- | --- |
| `query` / `input` | 检索问题。默认使用用户输入。 |
| `kb_id` | 知识库 ID。未配置时从运行时参数取 `kb_id`，再回退到 `kb_<user_id>`。 |
| `doc_ids` | 可选文档过滤列表。 |
| `top_k` | 返回条数，默认取系统检索配置或 `3`。 |
| `retrieval_type` | 检索类型，例如 `rt_vector`、`rt_keyword`、`rt_hybrid`。 |
| `retrieval_threshold` | 相似度阈值。 |

### `if_else`

根据条件决定下一个节点。

```yaml
route:
  type: if_else
  condition:
    left: "{{references.result}}"
    op: ne
    right: ""
    then: llm
    else: no_result
```

支持的 `op`：

| 类型 | 可用值 |
| --- | --- |
| 真值判断 | `truthy`、`exists`、`not_empty`、`present` |
| 假值判断 | `falsy`、`empty` |
| 字符串比较 | `eq`、`equals`、`==`、`ne`、`!=`、`not_equals` |
| 包含判断 | `contains`、`not_contains` |
| 数字比较 | `gt`、`gte`、`lt`、`lte`、`>`、`>=`、`<`、`<=` |

多分支写法：

```yaml
route:
  type: if_else
  branches:
    - condition:
        left: "{{score}}"
        op: gte
        right: 80
      next: good
    - condition:
        left: "{{score}}"
        op: gte
        right: 60
      next: normal
  else: bad
```

### `tool`

调用可直接执行的工具。工具列表来自：

```bash
curl "http://127.0.0.1:10706/agent/get_tools?user_id=default_user"
```

该接口返回每个工具的 `parameters` schema，前端工具节点可以按 schema 渲染对应配置界面。skills 不会出现在这个列表里，因为 skill 不是单独执行并直接获取结果的工具。

调用工具前，运行时会先渲染 `args`/`inputs` 中的模板；缺少 `user_id` 或 `session_id` 时会自动补上；如果目标工具的 `execute()` 不接收 `**kwargs`，还会按函数签名过滤参数。

Terminal/shell 类工具示例：

```yaml
run_command:
  type: tool
  tool: shell
  args:
    command: "Get-ChildItem"
    timeout: 120
    run_in_background: false
  output_key: command_result
  next: answer
answer:
  type: answer
  content: "{{command_result.content}}"
```

工具节点输出统一包装为：

```json
{
  "success": true,
  "content": "工具返回内容",
  "error": null
}
```

### `document_parse`

解析 PDF、DOCX、图片等文档，适合处理二进制或复杂格式文件。

```yaml
parse_doc:
  type: document_parse
  path: D:\docs\manual.docx
  output_key: doc
  next: answer
answer:
  type: answer
  content: "{{doc.content}}"
```

输出字段包括 `doc_id`、`doc_name`、`doc_location`、`chunks`、`content`、`progress`。

`document_parse` 使用与文档入库相同的 `process_doc()` 解析流程。`path`、`doc_location`、`file_path` 是同义字段；`doc_name`/`filename`、`doc_id`、`doc_store_mode`/`store_mode`、`start_page`、`end_page` 可选。页码会被限制在 `0-100000`。

不要用 `read_file` 工具读取 DOCX/PDF/图片等二进制文件；`read_file` 只适合 UTF-8 文本文件。读取二进制文件时应使用 `document_parse` 节点。

### `template`

渲染模板文本，常用于整理中间变量。

```yaml
draft:
  type: template
  template: |
    问题：{{query}}
    检索：{{references.result}}
  output_key: prompt_text
  next: llm
```

### `variable_assigner`

批量设置变量。

```yaml
set_vars:
  type: variable_assigner
  assignments:
    category: "售后"
    original_question: "{{query}}"
  next: next_node
```

后续可通过 `{{category}}`、`{{original_question}}` 引用。

### `agent`

调用另一个智能体，常用于把子任务交给已有 agent。

```yaml
delegate:
  type: agent
  agent: support_agent
  input: "{{query}}"
  agent_args:
    kb_id: support-kb
  output_key: support_answer
  next: answer
```

`agent` 节点会调用 `AgentsManager(user_id).load_agent()`，子智能体的 `session_id` 会使用 `<父 session_id>_<agent_name>`。运行参数为父工作流参数叠加 `agent_args`，并会在本次调用里关闭子智能体记忆，避免委托任务写入子智能体长期记忆。

节点返回子智能体 `final_chunk` 文本的拼接结果；如果没有文本型最终 chunk，则退回到把所有 chunk 内容按行拼接。

### `answer`

输出最终回复并停止工作流。

```yaml
answer:
  type: answer
  content: "{{llm_result}}"
```

### `human_input`

输出提示并暂停工作流。当前实现会把状态记为 `paused`，用于后续扩展人工输入续跑。

```yaml
confirm:
  type: human_input
  prompt: "请确认是否继续。"
```

## 常见配置建议

- `type` 是节点的结构属性，创建节点时确定即可；节点内部编辑面板只读展示更合理。
- `output_key` 只负责“给输出取别名”，不改变节点输出本身。
- 条件节点判断检索是否为空时，优先判断 `{{references.result}}` 是否为空字符串。
- 工具节点只选择 `GET /agent/get_tools` 返回的工具；不要把 skill 放进工具下拉框。
- 复杂文档用 `document_parse`；普通 UTF-8 文本文件才用 `read_file`。
- 每条路径最好最终连到 `answer`，否则运行时会把最后一个节点输出作为最终回复。
