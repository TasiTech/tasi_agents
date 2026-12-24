---
name: workflow-designer
description: Design or revise WorkflowAgent workflows from user intent, using valid node JSON, template variables, tools, skills, and knowledge bases.
allowed_tools:
  - workflow_resource_catalog
  - workflow_submit_design
---

# Workflow Designer

Use this skill to create or edit a `WorkflowAgent` configuration from a user's natural-language description.

Always follow this process:

1. Call `workflow_resource_catalog` before choosing tools, skills, or knowledge bases.
2. Review the current workflow if one is provided.
3. Produce a complete `WorkflowAgent` config, not a partial patch.
4. Call `workflow_submit_design` with the final config.
5. If validation fails, fix the workflow and call `workflow_submit_design` again.

The final `agent_config` must have:

- `agent_class: "WorkflowAgent"`
- `name`
- `description`
- `instruction`
- `memory`
- `workflow`

The `workflow` object must have:

- `start`: id of an existing node
- `max_steps`: integer from 1 to 100
- `nodes`: object keyed by node id

Supported node patterns:

- `start`: entry node, usually `{ "type": "start", "next": "next_node" }`
- `kb_search`: search a knowledge base with `query`, `kb_id`, `top_k`, `retrieval_type`, `retrieval_threshold`, `output_key`, `next`
- `llm`: call the model with `instruction`, `prompt`, `stream`, `output_key`, `next`
- `tool`: call a selected tool with `tool`, `args`, `output_key`, `next`
- `agent`: create an inline LoopAgent node with `agent`, `input`, `instruction`, `max_iterations`, `skills`, `tools`, `kb_id`, `output_key`, `next`
- `template`: render text with `template`, `output_key`, `next`
- `variable_assigner`: set a direct `value` or key-value `assignments`, then `output_key`, `next`
- `if_else`: route with `condition.left`, `condition.op`, `condition.right`, `condition.then`, `condition.else`
- `document_parse`: parse a document using `path`, `output_key`, `next`
- `human_input`: pause for user input with `prompt`, `output_key`
- `answer`: final response with `content`

Template variables use double braces:

- `{{query}}`: original user input
- `{{_previous_output}}`: output from the previous executed node
- `{{references.result}}`: common knowledge-search output
- `{{llm_result}}`: common LLM output
- `{{tool_result.content}}`: common tool output

Prefer simple, readable workflows. Use only available tools, skills, and knowledge bases unless the user explicitly asks for a placeholder.

Do not put `conditions` or `default_next` on an `llm` node. Conditional routing must use a separate `if_else` node.
