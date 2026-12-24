# Workflow Configuration Guide

[Back to Home](../README_EN.md) | [English](workflow_config_en.md) | [中文](workflow_config.md) | [API Documentation](api_en.md)

Workflow configuration is used by `WorkflowAgent`. It is stored under `agent_config.workflow`, not as a separate resource. Use `/agent/create_agents` to create it, `/agent/update_agents` to update it, and `/chat/interact_chat` to run it. The WebUI Workflows page is a visual editor over the same Agent YAML format.

## Minimal Shape

```yaml
agent_class: WorkflowAgent
name: rag_workflow
description: Retrieve from a knowledge base, then answer.
instruction: |
  You are a reliable workflow agent.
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
      instruction: Answer from the knowledge-base context.
      prompt: |
        Question: {{query}}

        Knowledge context:
        {{references.result}}
      output_key: llm_result
      next: answer
    answer:
      type: answer
      content: "{{llm_result}}"
```

## Save and Run

Create or update a workflow agent:

```bash
curl -X POST "http://127.0.0.1:10706/agent/create_agents" \
  -H "Content-Type: application/json" \
  -d '{"user_id":"default_user","agent_name":"rag_workflow","agent_config":{"name":"rag_workflow","agent_class":"WorkflowAgent","instruction":"You are a workflow agent.","workflow":{"start":"answer","nodes":{"answer":{"type":"answer","content":"ok"}}}}}'
```

Run the workflow:

```bash
curl -X POST "http://127.0.0.1:10706/chat/interact_chat" \
  -H "Content-Type: application/json" \
  -d '{"user_id":"default_user","session_id":"workflow-demo","response_type":"text","agent_name":"rag_workflow","message":{"text":"Hello","audio":null,"image":null,"event":null},"history":[]}'
```

The visual editor lists existing workflow agents through `GET /agent/get_agents?user_id=<user_id>`, keeps only configs whose `agent_class` is `WorkflowAgent`, and deletes saved workflows through `DELETE /agent/delete_agents`.

## Execution Model

At runtime, `WorkflowAgent` creates a fresh `WorkflowRunner` for each `generate()` call. The runner parses the workflow, initializes runtime variables, and executes one node at a time until an `answer`/`human_input` node stops the run, the next node is empty, or `max_steps` is reached.

- Every step emits `intermediate_chunk` messages like `[workflow] <node_id> started` and `[workflow] <node_id> completed`.
- Streaming `llm` nodes emit model text as `final_chunk` while the node is running. The runner avoids sending a duplicate final answer when the streamed text already matches the final output.
- Each run is persisted to `workspace/{user_id}/workflow_runs/{run_id}.json` with `status`, `current_node`, `steps`, `variables`, timestamps, output previews, and any error.
- If no stop node provides a final answer, the runner uses `workflow.output`/`workflow.answer`; if that is absent, it returns the last node output.
- `human_input` currently stops with status `paused`; continuing the same run from new human input is reserved for a later extension.

## Top-Level Fields

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| `workflow.start` | `string` | no | Start node ID. If omitted, the first node in `nodes` is used. |
| `workflow.max_steps` | `number` | no | Maximum execution steps. Defaults to `20`; runtime clamps it to `1-100`. |
| `workflow.nodes` | `object \| array` | yes | Node collection. Object form, `node_id -> node_config`, is recommended. Array form uses each node's `id`/`name`, or generates `node_<index>`. |
| `workflow.output` / `workflow.answer` | `string \| object` | no | Final output template used when no `answer` node stops the run. |

## Common Node Fields

| Field | Type | Description |
| --- | --- | --- |
| `type` | `string` | Node type. It is structural metadata; node editors can display it as read-only. |
| `next` | `string` | Default next node ID. Branch nodes override this. |
| `output_key` | `string` | Alias for the current node output. |
| `return_content` | `boolean` | Emits this node output as an intermediate message when `true`. |
| `ui` | `object` | Editor-only UI state such as coordinates. Runtime ignores it. |

The WebUI editor always saves `nodes` as an object and stores editor-only coordinates in each node's `ui` field.

## Output Variables

After a node finishes, its output is saved into runtime variables.

| Syntax | Purpose |
| --- | --- |
| `{{node_id}}` | Reference a node's full output. |
| `{{node_id.field}}` | Reference a field from a node output object. |
| `{{output_key}}` | Reference the alias configured by `output_key`. |
| `{{output_key.field}}` | Reference a field through the alias. |
| `{{_previous_output}}` | Reference the previous node's output. |
| `{{_previous_node}}` | Reference the previous node ID. |
| `{{input}}` | Alias for the original user query. |
| `{{history}}` | Conversation history passed into the chat request. |
| `{{run_id}}` | Unique ID for this workflow execution. |

Example:

```yaml
knowledge:
  type: kb_search
  query: "{{query}}"
  output_key: references
  next: llm
llm:
  type: llm
  prompt: |
    User question: {{query}}
    Retrieved context: {{references.result}}
```

Template lookup supports dot paths and list indexes. For example, `{{doc.chunks.0.content}}` reads the first parsed document chunk's content. When a referenced value is an object or array, template rendering serializes it as JSON.

## Node Types

| `type` | Purpose | Key fields |
| --- | --- | --- |
| `start` / `input` | Produces `{query, question}` from the user input. | `next` |
| `llm` / `ai_chat` / `question_optimization` | Calls the current agent's LLM. | `instruction`/`system_prompt`, `prompt`/`input`/`query`, `stream`, `output_key`, `next` |
| `kb_search` / `knowledge_retrieval` | Retrieves from a knowledge base and returns `kb_id`, `query`, `reference_list`, and `result`. | `query`, `kb_id`, `doc_ids`, `doc_version`, `top_k`, `retrieval_type`, `retrieval_threshold`, `output_key`, `next` |
| `if_else` / `router` / `condition` / `conditional_branch` | Chooses the next node from a condition. | `condition.left`, `condition.op`, `condition.right`, `condition.then`, `condition.else`, or `branches` plus `else`/`default` |
| `tool` / `mcp_call` | Calls a directly executable tool. | `tool`/`tool_name`, `args`/`inputs`, `output_key`, `next` |
| `document_parse` / `document_extractor` / `doc_extractor` / `doc_parse` | Parses PDFs, DOCX files, images, and other supported documents. | `path`/`doc_location`/`file_path`, `doc_name`/`filename`, `doc_id`, `doc_store_mode`, `start_page`, `end_page`, `output_key`, `next` |
| `template` / `template_transform` | Renders template text. | `template`/`content`, `output_key`, `next` |
| `variable_assigner` / `assign` / `set` | Sets multiple variables. | `assignments`/`variables`, `next` |
| `agent` / `app` / `sub_workflow` | Calls another agent. | `agent`/`agent_name`, `input`/`query`, `agent_args`, `output_key`, `next` |
| `answer` / `end` / `specified_reply` | Emits the final answer and stops. | `content`/`answer`/`input` |
| `human_input` / `human` / `form` | Emits a prompt and pauses the workflow. | `prompt`/`content` |

## Tool Nodes

Use `GET /agent/get_tools?user_id=<user_id>` to list selectable tools and their parameter schema. Workflow tool selectors should not include skills, because a skill is not a directly executable result-producing tool.

Before calling a tool, the runtime renders templates in `args`/`inputs`, adds `user_id` and `session_id` when absent, and filters arguments to the target tool's `execute()` signature unless the tool accepts `**kwargs`.

Terminal/shell-style example:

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

Tool output is normalized to:

```json
{
  "success": true,
  "content": "tool output",
  "error": null
}
```

## Agent Nodes

Agent nodes call `AgentsManager(user_id).load_agent()` with `session_id` suffixed as `<parent_session_id>_<agent_name>`. They pass `agent_args` merged over the parent workflow args and disable the child agent's memory for that runtime call, so delegated work does not write to the child agent's long-term memory.

The node returns the concatenated text from child `final_chunk` messages. If no text final chunks are produced, it falls back to all emitted chunk content joined with newlines.

## Document Parse Nodes

`document_parse` calls the same `process_doc()` pipeline used by document ingestion. `path`, `doc_location`, and `file_path` are aliases; `doc_name`/`filename`, `doc_id`, `doc_store_mode`/`store_mode`, `start_page`, and `end_page` are optional. Page numbers are clamped to `0-100000`.

## Practical Notes

- `type` is decided when the node is created; editors should show it as read-only inside the node panel.
- `output_key` only creates an alias. It does not change the original node output.
- When testing whether KB retrieval found anything, check whether `{{references.result}}` is empty.
- Use `document_parse` for DOCX, PDF, images, and other binary or structured documents.
- Use `read_file` only for UTF-8 text files.
- Prefer ending every branch with an `answer` node. If no node stops the run, the last node output becomes the final response.
