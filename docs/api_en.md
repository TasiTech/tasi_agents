# TASI-AGENTS API Documentation

[Back to Home](../README_EN.md) | [English](api_en.md) | [中文](api.md)

This document follows the current FastAPI routes mounted in `src/app.py` and implemented under `src/routers/*` and `src/api/sys_api/*`.

## Conventions

- Default service URL: `http://127.0.0.1:10706`
- JSON APIs use `Content-Type: application/json`.
- Most JSON responses include:

```json
{
  "result_code": 0,
  "result_message": "Success"
}
```

- FastAPI validation failures return HTTP `422`.
- Business errors usually return HTTP `400`, `401`, `403`, `404`, or `500`, with `detail.result_code` and `detail.result_message`.
- `user_id` scopes workspaces, configs, documents, knowledge bases, history, and scheduled tasks.

## Root

### `GET /`

Root/health-style check. It can be used to confirm that the API service has started.

Request parameters: none.

Request example:

```bash
curl "http://127.0.0.1:10706/"
```

Response example:

```json
{
  "Hello": "我是它思智能机器人，欢迎使用我的服务！有什么我可以帮助您的吗？"
}
```

## Chat API

### `POST /chat/interact_chat`

Interactive chat endpoint. The response uses `text/event-stream`; each line is a JSON-serialized `AppResponseMessage`.

Request body fields:

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| `user_id` | `string` | yes | User ID. It scopes the workspace, documents, knowledge bases, history, and agent configs. |
| `session_id` | `string` | yes | Conversation session ID. Requests with the same `session_id` are written into the same history stream. |
| `response_type` | `string` | yes | Response type. Allowed values: `text`, `audio`, `mixed`. |
| `agent_name` | `string` | yes | Agent to load, such as `root_agent`, `rag_agent`, or a user-defined agent name. |
| `agent_args` | `object` | no | Runtime arguments passed to the agent instance. See `agent_args` below. |
| `reasoning_enabled` | `boolean \| null` | no | Request reasoning switch. The same key in `agent_args` takes precedence; omission or `null` uses the agent setting. |
| `message` | `object` | no | Current user input. Provide at least `text`, `audio`, or `image`/`images`; event-only calls can provide `event`. |
| `history` | `array<object>` | no | Context history passed to the agent. It can be an empty array. See `history` below. |

Common `agent_args` fields:

| Field | Type | Default/behavior | Description |
| --- | --- | --- | --- |
| `language` | `string` | Defaults to Chinese; `Auto` does not force a response language | Response language. Common values: `Chinese`, `English`, `Cantonese`, `Auto`. |
| `use_knowledge_base` | `boolean` | If omitted, behavior depends on `kb_id` and agent type | Whether knowledge-base retrieval is enabled. If `false`, the `kb_search` tool is skipped. |
| `knowledge_base_only` | `boolean` | `RAGAgent` defaults to `true` | RAG-only answer mode. When `true`, `RAGAgent` answers only from retrieved KB context and refuses/falls back to `refusal_instruction` when no sufficient evidence is retrieved. When `false`, retrieved KB context is primary but model knowledge may be used with clarification. |
| `kb_id` | `string` | Legacy single-KB setting | Prefer `kb_ids`. A RAG request that explicitly supplies `kb_id` without `kb_ids` overrides the saved multi-KB selection. |
| `kb_ids` | `array<string>` | Inherits agent settings when omitted | `RAGAgent` searches every selected KB and merges results/citations. Explicit `[]` disables RAG KB retrieval. Omission falls back to legacy `kb_id`, then `kb_<user_id>`. Configure fixed tool selection with `kb_search.kb_ids`. |
| `doc_ids` | `array<string>` | `[]` | Optional document filter for knowledge retrieval. Empty means no document filter. |
| `top_k` | `number` | Usually `3` | Retrieval limit per KB. Merged RAG or `kb_search` results may exceed this count. |
| `retrieval_type` | `string` | Inherits agent/KB settings | Supported: `rt_vector`, `rt_keyword`, `rt_hybrid`. The KB client maps the obsolete UI value `rt_fulltext` to `rt_keyword`; do not use it in new settings. |
| `retrieval_threshold` | `number` | Tool default is usually `0.1` | Similarity threshold for retrieval. |
| `max_iterations` / `max_iteration` | `number` | Agent config default | Maximum Loop Agent reasoning/tool iterations. |
| `temperature` | `number` | Agent config default | LLM sampling temperature, usually between `0` and `2`. |
| `reasoning_enabled` | `boolean` | Inherits agent settings | Every agent type supports this switch. `true` requests and emits available `intermediate_chunk` / `reasoning_content`; `false` suppresses reasoning chunks. No extra display flag is required; model support is needed. |
| `max_conversation_docs` | `number` | `10` | Maximum number of `session_context` history records to inject as document context. |
| `max_conversation_images` | `number` | `6` | Maximum number of images sent to the LLM from direct image input and session-history attachments. |
| `max_conversation_image_bytes` | `number` | `8388608` | Maximum byte size for each session-history image sent to the LLM; larger images are skipped. |
| `execution_mode` | `string` | Tool-specific | Tool or scheduled-task execution mode, commonly `workspace`. |
| `caller_agent_name` | `string` | Current agent name | Source agent for delegated, scheduled, or child calls. Regular chat calls can omit it. |
| `caller_session_id` | `string` | Current `session_id` | Source session for delegated, scheduled, or child calls. Regular chat calls can omit it. |

Reasoning aliases `enable_reasoning`, `thinking_enabled`, and `enable_thinking` remain supported. The canonical `reasoning_enabled` key takes precedence within the same argument scope; new clients should use it.

RAGAgent KB-only mode:

- Configure an agent with `agent_class: RAGAgent`.
- Set `knowledge_base_only: true` to prevent answers from using general model knowledge when retrieved KB context is missing or insufficient.
- Set `kb_id`, `top_k`, `retrieval_type`, `retrieval_threshold`, `knowledge_base_only`, and `refusal_instruction` in the agent YAML. Use runtime `agent_args.doc_ids` when a single chat request needs to limit retrieval to specific documents.
- Use `refusal_instruction` to control the response when no adequate KB evidence is retrieved.

Agent YAML example:

```yaml
agent_class: RAGAgent
name: product_rag
description: Answer only from the product knowledge base.
instruction: |
  Answer user questions using the private product knowledge base.
memory: false
knowledge_base_only: true
kb_ids: [product-docs, internal-faq]
reasoning_enabled: true
top_k: 5
retrieval_type: rt_hybrid
retrieval_threshold: 0.1
refusal_instruction: |
  The knowledge base does not contain enough information to answer this question.
```

Runtime chat example:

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
    "text": "What does the manual say about battery replacement?",
    "audio": null,
    "image": null,
    "images": null,
    "event": null
  },
  "history": []
}
```

`message` format:

| Field | Type | Description |
| --- | --- | --- |
| `text` | `string \| null` | Text input. This is the common field for normal chat. |
| `audio` | `string \| null` | Base64-encoded audio. The server strips a WAV header when present and sends the audio to ASR. |
| `image` | `string \| object \| null` | Single image input. Supports a full data URL, an HTTP(S) image URL, a raw Base64 string, or an object such as `{ "url": "..." }` / `{ "data": "...", "mime_type": "image/png" }`. The server converts it to an OpenAI-compatible `image_url` content part and sends it with the current user message to the agent/LLM. |
| `images` | `array<string \| object> \| null` | Multiple image inputs. Each item uses the same format as `image`. If both `image` and `images` are provided, they are merged. |
| `event` | `string \| null` | Control event or client event. Normal text chat can omit it. |

Image input notes:

- `image` / `images` are attached to the current user message. Whether the model can understand them depends on whether the LLM used by `agent_name` supports vision input.
- Images uploaded from the WebUI chat attachment button first go through `/doc/upload_doc`, then `/doc/session_context_add` writes attachment metadata into the current session history. On later `/chat/interact_chat` calls with that session `history`, the server reads image files from `extra.attachments[].doc_id`, converts them to `data:image/...;base64,...`, and sends them as visual context with the current user message.
- Normal documents are still injected as text `session_context` in the system prompt. Image attachments are no longer only filename notes; they are sent as visual content parts to multimodal-capable models.

Direct image request example:

```json
{
  "user_id": "default_user",
  "session_id": "session-image-demo",
  "response_type": "text",
  "agent_name": "root_agent",
  "message": {
    "text": "Describe the main content of this image.",
    "audio": null,
    "image": "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAA...",
    "images": null,
    "event": null
  },
  "history": []
}
```

`history` supports two record formats:

1. OpenAI-style messages. The server reads `role` and `content`.

```json
{
  "role": "user",
  "content": "Previous user question"
}
```

`role` can be `system`, `user`, `assistant`, or `tool`. External callers should usually send only `user` and `assistant` history.

2. TASI history records. The server reads `type` and `text`.

```json
{
  "type": "final_result",
  "text": "Previous assistant answer",
  "session_id": "session-20260622-demo",
  "agent_name": "root_agent",
  "time": "2026-06-22T09:30:00+08:00",
  "extra": {}
}
```

History `type` values used by chat context:

| `type` | Converted role | Description |
| --- | --- | --- |
| `user_text` | `user` | User text input. |
| `asr_text` | `user` | User input transcribed from speech. |
| `final_result` | `assistant` | Final assistant answer. |
| `session_context` | Not a normal chat message; extracted as document context | Written by `/doc/session_context_add`; injects uploaded document content into the current session. |

Complete request body example:

```json
{
  "user_id": "hujuntao_123_outlook.com",
  "session_id": "session-20260622-demo",
  "response_type": "mixed",
  "agent_name": "root_agent",
  "agent_args": {
    "language": "English",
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
    "text": "Compare these two documents from the knowledge base and provide migration advice.",
    "audio": null,
    "image": null,
    "images": null,
    "event": null
  },
  "history": [
    {
      "role": "user",
      "content": "I uploaded the product manual and release notes in the previous turn."
    },
    {
      "role": "assistant",
      "content": "I have the two documents in context and can compare them."
    },
    {
      "type": "session_context",
      "text": "## Session Document Context\n\n### product-manual.pdf\nProduct manual summary...\n\n### release-notes.docx\nRelease notes summary...",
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
      "text": "Start with compatibility risks.",
      "session_id": "session-20260622-demo",
      "agent_name": "root_agent",
      "time": "2026-06-22T09:30:00+08:00",
      "extra": {}
    },
    {
      "type": "final_result",
      "text": "The main risks are config changes, deprecated API fields, and deployment ordering.",
      "session_id": "session-20260622-demo",
      "agent_name": "root_agent",
      "time": "2026-06-22T09:31:00+08:00",
      "extra": {}
    }
  ]
}
```

Minimal text request example:

```json
{
  "user_id": "default_user",
  "session_id": "session-1",
  "response_type": "text",
  "agent_name": "root_agent",
  "agent_args": {
    "language": "English"
  },
  "message": {
    "text": "Hello, what can you help me with?",
    "audio": null,
    "image": null,
    "event": null
  },
  "history": []
}
```

Streaming response examples:

```json
{
  "user_id": "hujuntao_123_outlook.com",
  "session_id": "session-20260622-demo",
  "agent_name": "root_agent",
  "chunk_message": {
    "chunk_type": "intermediate_chunk",
    "data_type": "tool_call",
    "content": "Executing tool: kb_search\nArguments:\n{\"query\":\"compatibility risks\",\"top_k\":5}",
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
    "content": "Here are the main differences and migration recommendations...",
    "time": "2026-06-22 09:32:12.456789",
    "agent_name": "root_agent",
    "emotion": "neutral"
  }
}
```

Response chunk fields:

| Field | Type | Description |
| --- | --- | --- |
| `chunk_message.chunk_type` | `string` | Common values: `intermediate_chunk`, `final_chunk`. Intermediate chunks are usually tool traces, reasoning fragments, or process output; final chunks are assistant answers. |
| `chunk_message.data_type` | `string` | Intermediate types are listed below; final output uses `text`, `audio`, `event`, `citations`, `followup_questions`, etc. |
| `chunk_message.content` | `any` | Actual payload. Text is a string; audio is usually a Base64 string; events can be event names or event payloads. |
| `chunk_message.time` | `string` | Server-generated time string. |
| `chunk_message.agent_name` | `string \| null` | Agent that produced this chunk. |
| `chunk_message.emotion` | `string \| null` | Optional emotion for TTS/emotional output, such as `neutral`, `happy`, or `sad`. |


Intermediate message types (`chunk_type: intermediate_chunk`):

| `data_type` | `content` type | Payload |
| --- | --- | --- |
| `reasoning_content` | `string` | Model-provided reasoning delta when reasoning is enabled. |
| `tool_call` | `string` | Tool name and arguments before execution: `Executing tool: <name>\nArguments:\n...`. Tools of type `skill` do not emit this trace. |
| `tool_result` | `string` | Tool output or error: `Tool result:\n...`. |
| `workflow_status` | `string` | Node status: `[workflow] <node_id> started/completed`. |
| `workflow_output` | `string` | Nonempty node output when `return_content: true`; objects are serialized as JSON text. |
| `realtime_function_call` | `object` | LiveModel client function call with `id`, `type: function`, and `function: {name, arguments}`. |

Append process entries in arrival order. Do not overwrite calls with results or regroup the timeline by category. Consecutive reasoning deltas may be joined until another event type arrives. Continue tolerating legacy `intermediate_chunk` / `text` records. `final_chunk` also carries streamed answer deltas; it does not by itself end the response.

Citation provenance and follow-up question chunks:

- Assistant text uses citation markers in the `[^citation_id]` format, for example `Sanxingdui supports the multi-origin view of Chinese civilization[^cite_1_93d182c9]`.
- `citation_id` must match a later `citations` chunk or the persisted history message field `extra.citations[].id`. The WebUI renders the marker as a citation superscript and highlights/underlines the answer span immediately supported by that source.
- For `final_chunk` + `data_type: "citations"`, `content` is a JSON string containing a citation array when sources exist, or the status object below when no source is available.
- When no source exists, the payload may be `{ "citations": [], "citation_status": { "state": "unavailable", "message": "..." } }`. States mean KB retrieval is disabled, retrieval is unavailable, or no relevant content matched. The same status is persisted in `extra.citation_status`; display the message rather than silently hiding the source panel.
- `final_chunk` with `data_type: "followup_questions"` has `content` as a JSON string. After parsing, it is an array of 3 suggested follow-up question strings.
- `citations[].content` is the source text span that supports the answer. It is a plain-text string. KB citations usually contain the retrieved chunk text; webpage citations usually contain a page excerpt or matched snippet; session document/attachment citations usually contain parsed document text or attachment context. It does not contain `doc_id`, `chunk_id`, URLs, or other source-locator fields; those fields live in `metadata`.
- Source fields in `citations` are kept in `metadata` first. Top-level citation objects do not duplicate fields such as `title`, `doc_id`, `chunk_id`, `score`, `url`, `render_url`, or `download_url` when the same value exists in `metadata`. Clients should read display titles and links from `metadata` first, while still tolerating old records that may have those fields at the top level.

Assistant message `extra` fields:

| Field | Type | Description |
| --- | --- | --- |
| `modelName` | `string` | Model name used for the assistant answer, when available. |
| `citations` | `array<object>` | Available or used source entries, referenced by `[^citation_id]` in the answer. |
| `citation_status` | `object` | Optional `{state, message}` when no source is available. States: `disabled`, `unavailable`, `empty`. |
| `followup_questions` | `array<string>` | Three suggested follow-up questions generated after the answer. |

`extra.citations[]` fields:

| Field | Type | Description |
| --- | --- | --- |
| `id` | `string` | Stable citation identifier. This is the value used in answer markers such as `[^cite_1_93d182c9]`. |
| `index` | `number` | Display order. The WebUI usually renders this as `[1]`, `[2]`, etc. |
| `type` | `string` | Source type: `kb_chunk`, `document`, `webpage`, `session_document`, `image_attachment`, etc. |
| `content` | `string` | Source text span used as context. It is a plain-text string. KB sources usually contain the retrieved chunk text; webpage sources usually contain a page excerpt or matched snippet; session document/attachment sources usually contain parsed document text or attachment context. `content` does not contain locator fields such as `doc_id`, `chunk_id`, or URLs. |
| `source_highlight` | `string` | Source-side excerpt to highlight when the citation card is expanded. |
| `used` | `boolean` | Whether the final assistant answer contains this citation's marker. |
| `answer_highlight` | `string` | First answer span supported by this citation. Kept for backward-compatible single-span clients. |
| `answer_highlights` | `array<string>` | All answer spans supported by this citation. Use this for precise multi-span highlighting. |
| `metadata` | `object` | Source metadata. Source identity/link fields are kept here to avoid duplication, for example `doc_name`, `filename`, `doc_id`, `chunk_id`, `score`, `position`, `url`, `render_url`, or `download_url`. `metadata.doc_id` identifies the uploaded document, KB document, or session attachment when one exists; webpage-only sources may omit it. |

Do not duplicate source fields at the top level when they already exist in `metadata`. New records should keep fields such as `title`, `doc_id`, `chunk_id`, `score`, `url`, `render_url`, and `download_url` in `metadata`; clients can still tolerate older records that may have those fields at the top level.


Source links: document metadata can contain `doc_id` (also tolerate `kn_doc_id`), `kb_id`, `source_path`, `render_url`, and `download_url`. Webpage URLs are in `metadata.url`. Resolve relative `/file/render?...` and `/file/download?...` links against the configured API `baseUrl`, not the frontend origin; otherwise a preview iframe can load the chat SPA. Preserve absolute HTTP(S) webpage URLs. RAG and LoopAgent persist source metadata. Retain `extra.citations` and `extra.citation_status` when restoring history; incomplete history must not replace streamed references. Merge repeated citation chunks by `id`. Historic answers without real sources do not gain fabricated citations.

Common `metadata` fields:

| Field | Applies to | Description |
| --- | --- | --- |
| `doc_id` | `kb_chunk`, `session_document`, `image_attachment` | Uploaded document, KB document, or session attachment ID. Frontends should prefer this value when opening a document preview, downloading a file, or locating a chunk; webpage-only sources may omit it. |
| `doc_name` / `filename` / `title` | all | Display title for the source. KB and attachment sources usually use `doc_name` or `filename`; webpages usually use `title`. |
| `doc_version` | `kb_chunk`, document sources | Document version. It is saved from `/doc/upload_doc` `data.doc_version`; when the document is added to a KB, the value is copied into chunk metadata and can be used as a retrieval filter. |
| `kb_id` | KB sources | Knowledge base that supplied the passage; preserved for each multi-KB source. |
| `retrieval_fallback` | FAISS hybrid sources | `keyword` when vector retrieval failed and keyword retrieval produced the source. |
| `source_path` | `document`, local files | Original file path; local previews use the user-workspace-restricted file API. |
| `chunk_id` | `kb_chunk` | Knowledge-base chunk ID used to locate the retrieved span. |
| `position` | `kb_chunk`, document sources | Position of the span in the source document, such as a `[start, end]` character range or a parser-specific page/paragraph position object. |
| `score` / `_score` | `kb_chunk`, retrieval sources | Retrieval relevance score. |
| `url` / `link` / `href` / `source_url` | `webpage` | Source webpage URL. |
| `render_url` | `kb_chunk`, `document`, `session_document`, `image_attachment` | Inline preview URL for the document or image. |
| `download_url` | `kb_chunk`, `document`, `session_document`, `image_attachment` | Download URL for the document or image. |
| `mime_type` / `kind` | attachment sources | Attachment type and MIME type; `kind: "image"` means the attachment is an image. |
| `chaptername` / `sectionname` | KB and document sources | Chapter or section name in the source document. |

Frontend highlight and superscript rendering example (simplified):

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

`citations` chunk example:

```json
{
  "user_id": "default_user",
  "session_id": "session-rag-demo",
  "agent_name": "rag",
  "chunk_message": {
    "chunk_type": "final_chunk",
    "data_type": "citations",
    "content": "[{\"id\":\"cite_1_93d182c9\",\"index\":1,\"type\":\"kb_chunk\",\"content\":\"Sanxingdui is located in Guanghan, Sichuan...\",\"source_highlight\":\"The discovery of Sanxingdui proves that the Yangtze River and Yellow River are both cradles of Chinese civilization...\",\"used\":true,\"answer_highlight\":\"Sanxingdui supports the multi-origin view of Chinese civilization\",\"answer_highlights\":[\"Sanxingdui supports the multi-origin view of Chinese civilization\"],\"metadata\":{\"doc_id\":\"doc_sanxingdui_001\",\"doc_name\":\"sanxingdui-guide.docx\",\"chunk_id\":\"000c6b1e-de76-4d92-b9e7-9639f42acb34\",\"score\":0.82,\"position\":[0,497]}}]",
    "time": "2026-06-22 09:32:12.789012",
    "agent_name": "rag"
  }
}
```

`followup_questions` chunk example:

```json
{
  "user_id": "default_user",
  "session_id": "session-rag-demo",
  "agent_name": "rag",
  "chunk_message": {
    "chunk_type": "final_chunk",
    "data_type": "followup_questions",
    "content": "[\"What are Sanxingdui's representative artifacts?\",\"How is Sanxingdui connected to Central Plains civilization?\",\"What makes Sanxingdui bronze craftsmanship special?\"]",
    "time": "2026-06-22 09:32:13.123456",
    "agent_name": "rag"
  }
}
```

### `WebSocket /chat/bi_streaming_chat`

Bidirectional streaming audio/text chat. The client sends audio, text, or control events over WebSocket; the server streams generated output and events back.

Client text request example:

```json
{
  "user_id": "default_user",
  "session_id": "session-1",
  "response_type": "mixed",
  "agent_name": "root_agent",
  "agent_args": {
    "language": "English",
    "use_knowledge_base": true,
    "kb_id": "product-docs"
  },
  "message": {
    "text": "Summarize this knowledge base.",
    "audio": null,
    "image": null,
    "event": null
  },
  "history": []
}
```

Client audio request example:

```json
{
  "user_id": "default_user",
  "session_id": "session-1",
  "response_type": "audio",
  "agent_name": "root_agent",
  "agent_args": {
    "language": "English"
  },
  "message": {
    "text": null,
    "audio": "UklGRiQAAABXQVZFZm10IBAAAAABAAEA...",
    "image": null,
    "event": null
  },
  "history": []
}
```

Server message example:

```json
{
  "user_id": "default_user",
  "session_id": "session-1",
  "agent_name": "root_agent",
  "chunk_message": {
    "chunk_type": "final_chunk",
    "data_type": "text",
    "content": "The knowledge base mainly covers product usage and release notes.",
    "time": "2026-06-22 09:35:00.000000",
    "agent_name": "root_agent",
    "emotion": "neutral"
  }
}
```

### `WebSocket /chat/gpt_realtime`

Internal project path for the OpenAI Realtime-compatible WebSocket endpoint. It uses the same protocol, event flow, and audio compatibility behavior as `/v1/realtime`.

Query parameters:

| Parameter | Type | Required | Default | Description |
| --- | --- | --- | --- | --- |
| `model` | `string` | no | `loop_agent` | Maps to a TASI Agents `agent_name`. |
| `user_id` | `string` | no | `111111` | TASI user ID. |
| `session_id` | `string` | no | auto-generated | TASI session ID, also used as the Realtime session id. |

Connection example:

```text
ws://127.0.0.1:10706/chat/gpt_realtime?model=live_agent&user_id=default_user
```

See [GPT Realtime WebSocket API](gpt_realtime_api_en.md) for details.

### `WebSocket /v1/realtime`

OpenAI Realtime-style compatibility path. This path is convenient for OpenAI Realtime clients or tools such as tau2 voice that can configure a base URL.

Query parameters:

| Parameter | Type | Required | Default | Description |
| --- | --- | --- | --- | --- |
| `model` | `string` | no | `loop_agent` | Maps to a TASI Agents `agent_name`, such as `root_agent`, `rag_agent`, or `live_agent`. |
| `user_id` | `string` | no | `111111` | TASI user ID. |
| `session_id` | `string` | no | auto-generated | TASI session ID. |

Connection example:

```text
ws://127.0.0.1:10706/v1/realtime?model=live_agent&user_id=default_user
```

Minimal test:

```bash
uv run python test/test_gpt_realtime_ws.py --model live_agent --text "Hello"
```

For the full protocol, server events, audio/VAD behavior, and tau2 voice compatibility notes, see [GPT Realtime WebSocket API](gpt_realtime_api_en.md).

## Knowledge Base API

### `POST /kb/knowledge_create`

Create a knowledge base record. This endpoint registers the knowledge base ID only; uploaded documents are indexed later through `/kb/knowledge_add`.

Request body fields:

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| `user_id` | `string` | yes | User ID. |
| `kb_id` | `string` | yes | Knowledge base ID. Use a readable, stable identifier without spaces. |

Request example:

```json
{
  "user_id": "default_user",
  "kb_id": "product-docs"
}
```

Response example:

```json
{
  "result_code": 0,
  "result_message": "knowledge base product-docs created successfully"
}
```

### `GET /kb/knowledge_list`

List knowledge bases for a user.

Query parameters:

| Parameter | Type | Required | Description |
| --- | --- | --- | --- |
| `user_id` | `string` | yes | User ID. |

Request example:

```bash
curl "http://127.0.0.1:10706/kb/knowledge_list?user_id=default_user"
```

Response example:

```json
{
  "result_code": 0,
  "result_message": "knowledge bases retrieved successfully",
  "kb_ids": ["product-docs", "internal-faq"]
}
```

### `GET /kb/knowledge_kb_docs`

List indexed document IDs in a knowledge base.

Query parameters:

| Parameter | Type | Required | Description |
| --- | --- | --- | --- |
| `user_id` | `string` | yes | User ID. |
| `kb_id` | `string` | yes | Knowledge base ID. |

Request example:

```bash
curl "http://127.0.0.1:10706/kb/knowledge_kb_docs?user_id=default_user&kb_id=product-docs"
```

Response example:

```json
{
  "result_code": 0,
  "result_message": "get docs of knowledge_base_id product-docs success, doc_ids ['doc_user_manual']",
  "doc_ids": ["doc_user_manual", "doc_release_notes"]
}
```

### `POST /kb/knowledge_add`

Parse uploaded documents and add them to a knowledge base index. The endpoint starts background tasks for each document and returns task IDs immediately.

Image files uploaded through `/doc/upload_doc` use the same `doc_ids` flow. The upload metadata marks common image files as `doc_type: "image"`; when they are added to a KB, the active document parser and image embedding configuration determine whether image chunks/captions can be indexed for later picture retrieval.
If `data.doc_version` was provided during upload, the server copies it into each indexed chunk as `metadata.doc_version`.

Request body fields:

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| `user_id` | `string` | yes | User ID. |
| `kb_id` | `string` | yes | Target knowledge base ID. |
| `doc_ids` | `array<string>` | yes | Document IDs returned by `/doc/upload_doc`. |
| `start_ends` | `object` | no | Optional parsing range per document, shaped as `{ "doc_id": [start, end] }`. When omitted, the default range is `[0, 100000]`. |

Request example:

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

Response example:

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

Query knowledge indexing background task status.

Request body fields:

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| `user_id` | `string` | yes | User ID. |
| `task_ids` | `array<string>` | yes | Task IDs. If an empty array is passed, the backend tries to return all task status records for the user. |

Request example:

```json
{
  "user_id": "default_user",
  "task_ids": ["task_7f2a9c"]
}
```

Response example:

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

Remove a document from a specific knowledge base index.

Query parameters:

| Parameter | Type | Required | Description |
| --- | --- | --- | --- |
| `user_id` | `string` | yes | User ID. |
| `kb_id` | `string` | yes | Knowledge base ID. |
| `doc_id` | `string` | yes | Document ID to remove from the index. |

Request example:

```bash
curl -X DELETE "http://127.0.0.1:10706/kb/knowledge_delete_doc?user_id=default_user&kb_id=product-docs&doc_id=doc_user_manual"
```

Response example:

```json
{
  "result_code": 0,
  "result_message": "doc_id doc_user_manual of knowledge_base_id product-docs was removed"
}
```

### `DELETE /kb/knowledge_delete_chunk`

Remove a single chunk from a specific knowledge base index. Use `chunk_id` from `/kb/knowledge_snapshot` or retrieval result metadata.

Request body fields:

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| `user_id` | `string` | yes | User ID. |
| `kb_id` | `string` | yes | Knowledge base ID. |
| `chunk_id` | `string` | yes | Chunk ID to remove from the index. |
| `doc_id` | `string` | no | Optional document ID guard. If provided, the chunk is only deleted when it belongs to this document. |

Request example:

```json
{
  "user_id": "default_user",
  "kb_id": "product-docs",
  "doc_id": "doc_user_manual",
  "chunk_id": "chunk_7f2a9c"
}
```

Response example:

```json
{
  "result_code": 0,
  "result_message": "chunk_id chunk_7f2a9c of knowledge_base_id product-docs was removed"
}
```

### `PUT /kb/knowledge_update_chunk`

Update a single chunk's text content in a knowledge base index. Vector backends regenerate the text embedding before saving the updated chunk.

Request body fields:

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| `user_id` | `string` | yes | User ID. |
| `kb_id` | `string` | yes | Knowledge base ID. |
| `chunk_id` | `string` | yes | Chunk ID to update. |
| `content` | `string` | yes | New chunk text content. |
| `doc_id` | `string` | no | Optional document ID guard. If provided, the chunk is only updated when it belongs to this document. |

Request example:

```json
{
  "user_id": "default_user",
  "kb_id": "product-docs",
  "doc_id": "doc_user_manual",
  "chunk_id": "chunk_7f2a9c",
  "content": "Updated product migration guidance. Confirm configuration compatibility before upgrading."
}
```

Response example:

```json
{
  "result_code": 0,
  "result_message": "chunk_id chunk_7f2a9c of knowledge_base_id product-docs was updated"
}
```

### `DELETE /kb/knowledge_delete_kb`

Delete a knowledge base record and its index.

Query parameters:

| Parameter | Type | Required | Description |
| --- | --- | --- | --- |
| `user_id` | `string` | yes | User ID. |
| `kb_id` | `string` | yes | Knowledge base ID to delete. |

Request example:

```bash
curl -X DELETE "http://127.0.0.1:10706/kb/knowledge_delete_kb?user_id=default_user&kb_id=product-docs"
```

Response example:

```json
{
  "result_code": 0,
  "result_message": "knowledge kb product-docs was deleted"
}
```

### `POST /kb/knowledge_retrieval`

Run text retrieval against a knowledge base.

Request body fields:

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| `user_id` | `string` | yes | User ID. |
| `kb_id` | `string` | no | Knowledge base ID. In normal retrieval calls this should be provided. |
| `query` | `string` | yes | Retrieval question or keywords. Must not be empty. |
| `top_k` | `number` | no | Number of references to return. |
| `doc_ids` | `array<string>` | no | Limit retrieval to specific documents. |
| `retrieval_type` | `string` | no | Retrieval mode, such as `rt_vector`, `rt_keyword`, or `rt_hybrid`. |
| `retrieval_threshold` | `number` | no | Similarity threshold. |
| `metadata` | `object` | no | Metadata filter. `doc_version`, `document_version`, and `version` are supported aliases for document-version filtering. |

Request example:

```json
{
  "user_id": "default_user",
  "kb_id": "product-docs",
  "query": "migration compatibility risks",
  "top_k": 5,
  "doc_ids": ["doc_user_manual"],
  "retrieval_type": "rt_hybrid",
  "retrieval_threshold": 0.1,
  "metadata": {
    "doc_version": "v1.0"
  }
}
```

Response example:

```json
{
  "result_code": 0,
  "result_message": "knowledge retrieval success",
  "reference_list": [
    {
      "content": "Before upgrading, confirm configuration compatibility and deprecated fields.",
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

Multi-KB retrieval: `kb_ids` / `kb_search.kb_ids` are agent configuration/runtime fields. Each `POST /kb/knowledge_retrieval` request still accepts a single `kb_id`, not `kb_ids`; agents perform the per-KB calls and merge results. FAISS hybrid mode continues keyword retrieval when its vector stage fails, marking returned source metadata with `retrieval_fallback: "keyword"`. Pure vector mode still fails. Keyword scanning supports Chinese tokenization and retains document filters and score thresholds.


### `POST /kb/knowledge_retrieval_picture`

Run image retrieval against a knowledge base. Provide either an image URL or Base64 image data. This searches image-aware KB entries, such as images uploaded directly as documents or images extracted from indexed documents, when the active KB backend and `image` embedding settings support picture vectors.

Request body fields:

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| `user_id` | `string` | yes | User ID. |
| `kb_id` | `string` | yes | Knowledge base ID. |
| `top_k` | `number` | no | Number of references to return. |
| `doc_ids` | `array<string>` | no | Limit retrieval to specific documents. |
| `picture_url` | `string` | conditionally | Image URL. At least one of `picture_url` and `picture_data` is required. |
| `picture_data` | `string` | conditionally | Base64 image data. A full data URL such as `data:image/png;base64,...` is accepted; the server strips the prefix before decoding. |
| `retrieval_type` | `string` | no | Retrieval mode. |
| `retrieval_threshold` | `number` | no | Similarity threshold. |
| `metadata` | `object` | no | Metadata filter. `doc_version`, `document_version`, and `version` are supported aliases for document-version filtering. |

Request example:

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

Base64 request example:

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

Response example:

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

Return a snapshot of the underlying knowledge index, mainly for debugging. By default the response shape is `{"data": [...]}`; the ElasticSearch backend may also include `index`. Each `data[]` item uses an ES-like hit shape: text lives in `_source.kn_content` (or compatibility field `_source.content`), and source fields live in `_source.metadata`.

Request body fields:

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| `user_id` | `string` | yes | User ID. |
| `kb_id` | `string` | yes | Knowledge base ID. |
| `doc_ids` | `array<string>` | no | Optional document ID filter. |
| `fields` | `array<string>` | no | Metadata fields to include. When this is provided, the endpoint returns an `array<object>` where each object only contains matching metadata fields; the response is not wrapped in `data` and does not include chunk text. |

Default request example:

```json
{
  "user_id": "default_user",
  "kb_id": "product-docs",
  "doc_ids": ["doc_user_manual"]
}
```

Default response example, without `fields`:

```json
{
  "data": [
    {
      "_source": {
        "kn_content": "Document chunk content",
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

Response example when `fields` is provided:

Request:

```json
{
  "user_id": "default_user",
  "kb_id": "product-docs",
  "doc_ids": ["doc_user_manual"],
  "fields": ["filename", "doc_id", "chunk_id"]
}
```

Response:

```json
[
  {
    "filename": "user-manual.md",
    "doc_id": "doc_user_manual",
    "chunk_id": "chunk_001"
  }
]
```

The current server queries the specified KB with `kb_id` and filters documents with `doc_ids`. Older local `file`/`faiss` index implementations still tolerate the historical internal argument order, but external API requests should always use the JSON field names shown above.

## Document API

### `POST /doc/upload_doc`

Upload one or more documents and store their metadata in the user's document library. The returned `doc_ids` can later be added to a knowledge base or to session context.

Common image files can be uploaded here as ordinary files. The server records them with `doc_type: "image"` and stores their `content_type`, size, hash, and storage location.

Uploaded images have two common flows:

- Current-session visual context: call `/doc/session_context_add` with the returned `doc_id` and attachment metadata. On later `/chat/interact_chat` calls with that session `history`, the server converts the image file into an `image_url` content part and sends it to the agent/LLM.
- Knowledge-base image retrieval: call `/kb/knowledge_add` with the returned `doc_id` to index it into a knowledge base; to query by image similarity, call `/kb/knowledge_retrieval_picture`. Actual behavior depends on the active document parser and `image` embedding configuration.

Request format: `multipart/form-data`

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| `data` | `string` | yes | JSON string. Contains `user_id` and optional `doc_version`. |
| `files` | `file[]` | yes | One or more uploaded files. |

`data` example:

```json
{
  "user_id": "default_user",
  "doc_version": "v1.0"
}
```

Request example:

```bash
curl -X POST "http://127.0.0.1:10706/doc/upload_doc" \
  -F 'data={"user_id":"default_user","doc_version":"v1.0"}' \
  -F "files=@product-manual.pdf" \
  -F "files=@release-notes.docx"
```

Image upload example:

```bash
curl -X POST "http://127.0.0.1:10706/doc/upload_doc" \
  -F 'data={"user_id":"default_user","doc_version":"v1.0"}' \
  -F "files=@product-photo.png"
```

Response example:

```json
{
  "result_code": 0,
  "result_message": "upload doc start",
  "doc_ids": ["doc_user_manual", "doc_release_notes"]
}
```

### `POST /doc/session_context_add`

Parse uploaded documents into the current session context. On success, the server writes a `session_context` history record that will be injected into later chat context.

For normal documents, the server tries to extract text and inject it into the system context. For image attachments, the server keeps attachment metadata; when later `/chat/interact_chat` requests include this record in `history`, it reads image files through `attachments[].doc_id`, converts them to OpenAI-compatible `image_url` content parts, and sends them with the current user message to the agent/LLM. Image understanding still requires the selected LLM to support vision input.

Request body fields:

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| `user_id` | `string` | yes | User ID. |
| `session_id` | `string` | yes | Session ID. |
| `doc_ids` | `array<string>` | yes | Uploaded document IDs. |
| `attachments` | `array<object>` | no | Frontend attachment metadata, such as `doc_id`, `filename`, `kind`, preview URL, and download URL. For images, set `kind: "image"` so chat can pass them to the LLM as visual context. |

Request example:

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

Response example:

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

List uploaded documents and metadata for a user.

Query parameters:

| Parameter | Type | Required | Description |
| --- | --- | --- | --- |
| `user_id` | `string` | yes | User ID. |

Request example:

```bash
curl "http://127.0.0.1:10706/doc/doc_list?user_id=default_user"
```

Response example:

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

Get metadata for one uploaded document.

Query parameters:

| Parameter | Type | Required | Description |
| --- | --- | --- | --- |
| `user_id` | `string` | yes | User ID. |
| `doc_id` | `string` | yes | Document ID. |

Request example:

```bash
curl "http://127.0.0.1:10706/doc/doc_info?user_id=default_user&doc_id=doc_user_manual"
```

Response example:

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

Delete the uploaded document record and its stored file. This is different from removing a document from a knowledge base index; use `/kb/knowledge_delete_doc` for index removal.

Query parameters:

| Parameter | Type | Required | Description |
| --- | --- | --- | --- |
| `user_id` | `string` | yes | User ID. |
| `doc_id` | `string` | yes | Document ID. |

Request example:

```bash
curl -X DELETE "http://127.0.0.1:10706/doc/delete_doc?user_id=default_user&doc_id=doc_user_manual"
```

Response example:

```json
{
  "result_code": 0,
  "result_message": "Document doc_user_manual deleted successfully"
}
```

## File API

### `GET /file/download`

Download a user workspace file or an uploaded document file.

Query parameters:

| Parameter | Type | Required | Description |
| --- | --- | --- | --- |
| `user_id` | `string` | yes | User ID. |
| `path` | `string` | conditionally | Workspace-relative file path. Exactly one of `path` and `doc_id` must be provided. |
| `doc_id` | `string` | conditionally | Uploaded document ID. |

Request example:

```bash
curl -L "http://127.0.0.1:10706/file/download?user_id=default_user&doc_id=doc_user_manual" -o product-manual.pdf
```

Response example: returns a file stream with headers similar to:

```http
HTTP/1.1 200 OK
content-type: application/pdf
content-disposition: attachment; filename="product-manual.pdf"
```

### `GET /file/render`

Render a user workspace file or uploaded document inline. Supported previews include text, Markdown, JSON, images, PDF, and Office previews depending on file type and runtime environment.

Query parameters:

| Parameter | Type | Required | Description |
| --- | --- | --- | --- |
| `user_id` | `string` | yes | User ID. |
| `path` | `string` | conditionally | Workspace-relative file path. Exactly one of `path` and `doc_id` must be provided. |
| `doc_id` | `string` | conditionally | Uploaded document ID. |

Request example:

```bash
curl "http://127.0.0.1:10706/file/render?user_id=default_user&path=reports/summary.md"
```

Response example:

```http
HTTP/1.1 200 OK
content-type: text/markdown; charset=utf-8
content-disposition: inline; filename="summary.md"

# Summary
...
```

### `GET /file/list`

List renderable files from the user's workspace.

Query parameters:

| Parameter | Type | Required | Description |
| --- | --- | --- | --- |
| `user_id` | `string` | yes | User ID. |
| `limit` | `number` | no | Number of files to return. Defaults to `120` and is capped at `500`. |

Request example:

```bash
curl "http://127.0.0.1:10706/file/list?user_id=default_user&limit=50"
```

Response example:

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

Export assistant message content or HTML as a PDF file.

Request body fields:

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| `title` | `string` | no | PDF title. Defaults to `Assistant Reply`. |
| `content` | `string` | conditionally | Markdown or plain text content. At least one of `content` and `html` must be non-empty. |
| `html` | `string \| null` | conditionally | HTML content for finer layout control. |

Request example:

```json
{
  "title": "Assistant Reply",
  "content": "# Markdown content",
  "html": null
}
```

Response example: returns a PDF file stream.

```http
HTTP/1.1 200 OK
content-type: application/pdf
content-disposition: attachment; filename="assistant-reply.pdf"
```

## Agent API

### `GET /agent/get_agents`

List agent configurations for a user.

Query parameters:

| Parameter | Type | Required | Description |
| --- | --- | --- | --- |
| `user_id` | `string` | yes | User ID. |

Request example:

```bash
curl "http://127.0.0.1:10706/agent/get_agents?user_id=default_user"
```

Response example:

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

Create an agent configuration. `agent_config` is saved into the user's agent config directory.

Request body fields:

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| `user_id` | `string` | no | User ID. Recommended for user-scoped configuration. |
| `agent_name` | `string` | yes | Agent config name. |
| `agent_config` | `object` | yes | Full agent configuration. Common keys include `name`, `agent_class`, `description`, `instruction`, `tools`, `workflow`, `kb_id`, `max_iterations`, `temperature`, and `max_conversation_docs`. |

Common `agent_config` keys:

| Key | Type | Applies to | Description |
| --- | --- | --- | --- |
| `name` | `string` | all agents | Agent name stored in the YAML. If it differs from `agent_name`, the saved YAML filename follows `name`. |
| `agent_class` | `string` | all agents | Agent implementation. Supported values include `BaseAgent`, `LLMAgent`, `RAGAgent`, `LoopAgent`, `WorkflowAgent`, `LiveAgent`, and `LiveModel`. |
| `description` | `string` | all agents | Short human-readable description used by the UI and agent selection. |
| `instruction` | `string` | all agents | System instruction or role prompt for the agent. |
| `memory` | `boolean` | all agents | Whether this agent should use memory when loaded normally. Some runtime paths may still disable memory with `agent_args`. |
| `tools` | `array<string \| object>` | `BaseAgent`, `LoopAgent`, `LiveAgent` | Tool names or tool config objects. For `RAGAgent`, tools are ignored because retrieval is built into the agent. |
| `workflow` | `object` | `WorkflowAgent` | Workflow definition with `start`, `max_steps`, `nodes`, and optional `output`/`answer`. See "WorkflowAgent workflow configuration" below. |
| `sub_agents` | `array<object>` | `BaseAgent`, `LoopAgent` | Optional child-agent definitions. `LiveAgent` ignores `sub_agents`; it delegates through the live task queue. |
| `max_iterations` / `max_iteration` | `number` | `LoopAgent` | Maximum reasoning/tool-call iterations. |
| `temperature` | `number` | LLM agents | Sampling temperature. |
| `reasoning_enabled` | `boolean` | Every agent type | Persisted reasoning switch; emits model-provided reasoning when enabled. |
| `max_conversation_docs` | `number` | all chat agents | Maximum number of session document-context records to inject. |
| `kb_id` | `string` | `RAGAgent`, KB tools | Legacy single-KB setting. Prefer the multi-KB fields in new configurations. |
| `kb_ids` | `array<string>` | `RAGAgent` | Search every selected KB and merge references. Explicit `[]` disables KB retrieval. |
| `kb_search` | `object` | `LoopAgent` | Fixed tool settings: `enabled`, `kb_ids`, `doc_ids`, `top_k`, `retrieval_type`, `retrieval_threshold`. Legacy `kb_search.kb_id` is supported. Empty tool `kb_ids` uses the default user KB; set `enabled: false` to disable the tool. |
| `top_k` | `number` | `RAGAgent`, KB tools | Retrieval limit per knowledge base. |
| `retrieval_type` | `string` | `RAGAgent`, KB tools | Retrieval mode, such as `rt_vector`, `rt_keyword`, or `rt_hybrid`. |
| `retrieval_threshold` | `number` | `RAGAgent`, KB tools | Similarity threshold for retrieval. |
| `knowledge_base_only` | `boolean` | `RAGAgent` | Persistent RAG-only mode. When `true`, the agent answers only from retrieved KB context and uses `refusal_instruction` when evidence is insufficient. When `false`, retrieved KB context is primary, but general model knowledge may be used with clarification. |
| `refusal_instruction` | `string` | `RAGAgent` | Response text or policy used when `knowledge_base_only` is `true` and retrieval does not provide enough evidence. Legacy `response_instruction` is normalized to this field. |
| `loop_agent_name` / `target_agent_name` | `string` | `LiveAgent` | Backend LoopAgent name used for queued complex work. |
| `llm_agent_name` / `target_agent_name` | `string` | `LiveModel` | Backend LLMAgent name used for complex requests behind the realtime front model. |

Notes:

- `create_agents` persists `agent_config`; `/chat/interact_chat.agent_args` can override many runtime values for a single request/session.
- For `RAGAgent`, persist multi-KB selection in `kb_ids`; an explicit empty array disables KB retrieval. Runtime `agent_args.use_knowledge_base=false` also disables retrieval.
- For `RAGAgent`, `doc_ids` is treated as a runtime document filter. Pass it in `/chat/interact_chat.agent_args` when needed rather than relying on `create_agents` persistence.

Request example:

```json
{
  "user_id": "default_user",
  "agent_name": "support_agent",
  "agent_config": {
    "name": "support_agent",
    "agent_class": "LoopAgent",
    "description": "After-sales support agent",
    "instruction": "Answer after-sales support questions.",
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

RAGAgent KB-only create example:

```json
{
  "user_id": "default_user",
  "agent_name": "product_rag",
  "agent_config": {
    "name": "product_rag",
    "agent_class": "RAGAgent",
    "description": "Answer only from the product knowledge base.",
    "instruction": "Answer product questions using the private knowledge base.",
    "memory": false,
    "top_k": 5,
    "retrieval_type": "rt_hybrid",
    "retrieval_threshold": 0.1,
    "knowledge_base_only": true,
    "refusal_instruction": "The knowledge base does not contain enough information to answer this question.",
    "kb_ids": [
      "product-docs",
      "internal-faq"
    ],
    "reasoning_enabled": true
  }
}
```

WorkflowAgent create example:

```json
{
  "user_id": "default_user",
  "agent_name": "rag_workflow",
  "agent_config": {
    "name": "rag_workflow",
    "agent_class": "WorkflowAgent",
    "description": "Retrieve from a knowledge base, then answer from the retrieved context.",
    "instruction": "You are a reliable workflow agent.",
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
          "instruction": "Answer from the knowledge-base context.",
          "prompt": "Question: {{query}}\n\nKnowledge context:\n{{references.result}}",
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

WorkflowAgent workflow configuration:

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| `workflow.start` | `string` | no | Start node ID. If omitted, the first node in `nodes` is used. |
| `workflow.max_steps` | `number` | no | Maximum execution steps. Defaults to `20`; valid range is `1-100`. |
| `workflow.nodes` | `object \| array` | yes | Node collection. Object form is `{node_id: node_config}`. Array form uses each node's `id`/`name` or generates an ID. |
| `workflow.output` / `workflow.answer` | `string \| object` | no | Final output template used when no `answer` node stops the run. |

Common node fields:

| Field | Type | Description |
| --- | --- | --- |
| `type` | `string` | Node type. It is treated as runtime metadata and can be shown read-only in node editors. |
| `next` | `string` | Default next node ID. `answer` and `human_input` stop execution; `if_else` chooses the next node from its branch config. |
| `output_key` | `string` | Output variable alias. A node output is always available as `{{node_id}}`; with `output_key`, it is also available as `{{output_key}}`, for example `{{references.result}}`. |
| `return_content` | `boolean` | When `true`, this node output is also emitted as an intermediate message. |
| `ui` | `object` | Editor-only UI state such as coordinates. The runtime ignores it. |

Supported node types:

| `type` | Purpose | Key configuration |
| --- | --- | --- |
| `start` / `input` | Produces the initial input object `{query, question}`. | `next` |
| `llm` / `ai_chat` / `question_optimization` | Calls the current agent's LLM. | `instruction`/`system_prompt`, `prompt`/`input`/`query`, `stream`, `output_key`, `next` |
| `kb_search` / `knowledge_retrieval` | Retrieves from a knowledge base. | `query`, `kb_id`, `doc_ids`, `doc_version`, `top_k`, `retrieval_type`, `retrieval_threshold`, `output_key`, `next` |
| `tool` / `mcp_call` | Calls a directly executable tool. | `tool`/`tool_name`, `args`/`inputs`, `output_key`, `next`. Selectable tools come from `GET /agent/get_tools`; skills are excluded. |
| `agent` / `app` / `sub_workflow` | Calls another agent. | `agent`/`agent_name`, `input`/`query`, `agent_args`, `output_key`, `next` |
| `if_else` / `router` / `condition` / `conditional_branch` | Conditional branching. | `condition.left`, `condition.op`, `condition.right`, `condition.then`, `condition.else`, or `branches` plus `else`/`default` |
| `template` / `template_transform` | Renders template text. | `template`/`content`, `output_key`, `next` |
| `variable_assigner` / `assign` / `set` | Sets multiple variables. | `assignments`/`variables`, `next` |
| `document_parse` / `document_extractor` / `doc_extractor` / `doc_parse` | Parses PDFs, DOCX files, images, and other supported documents. | `path`/`doc_location`/`file_path`, `doc_name`/`filename`, `doc_id`, `doc_store_mode`, `start_page`, `end_page`, `output_key`, `next` |
| `answer` / `end` / `specified_reply` | Emits the final answer and stops. | `content`/`answer`/`input` |
| `human_input` / `human` / `form` | Emits a prompt and pauses the workflow. | `prompt`/`content` |

Templates use `{{variable}}`. Built-in variables include `{{query}}`, `{{input}}`, `{{history}}`, `{{run_id}}`, `{{_previous_node}}`, and `{{_previous_output}}`; dot paths and list indexes are supported, such as `{{references.result}}` and `{{doc.chunks.0.content}}`. Workflows emit node started/completed events through `intermediate_chunk`, return streamed model text or final answers through `final_chunk`, and persist each run under `workspace/{user_id}/workflow_runs/{run_id}.json`. For the full configuration guide, see [Workflow Configuration Guide](workflow_config_en.md).

Response example:

```json
{
  "result_code": 0,
  "result_message": "Agent created successfully"
}
```

### `PUT /agent/update_agents`

Update an agent configuration. The request shape is the same as `/agent/create_agents`.

Request example:

```json
{
  "user_id": "default_user",
  "agent_name": "support_agent",
  "agent_config": {
    "name": "support_agent",
    "agent_class": "LoopAgent",
    "description": "After-sales support agent",
    "instruction": "Prefer knowledge-base answers and state when evidence is missing.",
    "tools": ["kb_search"],
    "kb_id": "support-kb",
    "max_iterations": 12,
    "temperature": 0.3,
    "max_conversation_docs": 8
  }
}
```

Response example:

```json
{
  "result_code": 0,
  "result_message": "Agent updated successfully"
}
```

### `DELETE /agent/delete_agents`

Delete an agent configuration.

Request body fields:

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| `user_id` | `string` | no | User ID. Recommended for user-scoped configuration. |
| `agent_name` | `string` | yes | Agent name to delete. |

Request example:

```json
{
  "user_id": "default_user",
  "agent_name": "support_agent"
}
```

Response example:

```json
{
  "result_code": 0,
  "result_message": "Agent deleted successfully"
}
```

### `GET /agent/get_agent_settings`

Get agent runtime settings and the full agent configuration. Every type returns `reasoning_enabled`, `temperature`, and `max_conversation_docs`; `LoopAgent` also returns `max_iterations`.

Query parameters:

| Parameter | Type | Required | Description |
| --- | --- | --- | --- |
| `user_id` | `string` | yes | User ID. |
| `agent_name` | `string` | yes | Agent name. |

Request example:

```bash
curl "http://127.0.0.1:10706/agent/get_agent_settings?user_id=default_user&agent_name=root_agent"
```

Response example:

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

Reasoning defaults are resolved from the saved configuration and type. Without an explicit setting, LoopAgent/TaskAgent resolve to `true` and other types to `false`; the built-in TaskAgent default configuration explicitly sets it to `false`.

### `PUT /agent/update_agent_settings`

Update runtime settings for an agent.

Supported fields:

| Field | Type | Range | Description |
| --- | --- | --- | --- |
| `max_iterations` / `max_iteration` | `number` | `1-100` | Maximum Loop Agent reasoning/tool iterations. Only applies to `LoopAgent`. |
| `temperature` | `number` | `0-2` | LLM sampling temperature. |
| `max_conversation_docs` | `number` | `0-50` | Maximum number of session-context document records injected into chat context. |
| `reasoning_enabled` | `boolean \| null` | `true` / `false` / `null` | Reasoning switch for every agent type. `null` removes the saved override. |

Request example:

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

Response example:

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

`reasoning_enabled` applies to every agent type; `null` removes the persisted override and restores type defaults. `kb_ids` and `kb_search` are not accepted by this compact settings endpoint; save them through full `agent_config` in `/agent/create_agents` or `/agent/update_agents`.

### `GET /agent/get_mcps`

Get MCP configuration for a user.

Query parameters:

| Parameter | Type | Required | Description |
| --- | --- | --- | --- |
| `user_id` | `string` | yes | User ID. |

Request example:

```bash
curl "http://127.0.0.1:10706/agent/get_mcps?user_id=default_user"
```

Response example:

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

List directly executable tools available to the current user for workflow tool nodes, including each tool's parameter schema. This list excludes skills; skills are used through the separate skill mechanism and are not selectable workflow tools.

Query parameters:

| Parameter | Type | Required | Description |
| --- | --- | --- | --- |
| `user_id` | `string` | yes | User ID. |

Request example:

```bash
curl "http://127.0.0.1:10706/agent/get_tools?user_id=default_user"
```

Response example:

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

Replace or update MCP configuration.

Request body fields:

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| `user_id` | `string` | no | User ID. Recommended for user-scoped configuration. |
| `mcp_configs` | `object` | yes | MCP server configuration object keyed by MCP name. |

Request example:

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

Response example:

```json
{
  "result_code": 0,
  "result_message": "Mcp updated successfully"
}
```

### `GET /agent/get_skills`

List available skills and skill details for a user.

Query parameters:

| Parameter | Type | Required | Description |
| --- | --- | --- | --- |
| `user_id` | `string` | yes | User ID. |

Request example:

```bash
curl "http://127.0.0.1:10706/agent/get_skills?user_id=default_user"
```

Response example:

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

Delete a skill directory.

Request body fields:

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| `user_id` | `string` | no | User ID. Recommended for user-scoped skill directories. |
| `skill_dir` | `string` | yes | Skill directory path relative to the user's skills root. |

Request example:

```json
{
  "user_id": "default_user",
  "skill_dir": "docs/solutions/solution-doc-generator"
}
```

Response example:

```json
{
  "result_code": 0,
  "result_message": "Skill deleted successfully"
}
```

### `POST /agent/upload_skills`

Upload one or more skill archives. Request format is `multipart/form-data`.

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| `data` | `string` | yes | JSON string containing `user_id`. |
| `files` | `file[]` | yes | Skill archive files. |

`data` example:

```json
{
  "user_id": "default_user"
}
```

Request example:

```bash
curl -X POST "http://127.0.0.1:10706/agent/upload_skills" \
  -F 'data={"user_id":"default_user"}' \
  -F "files=@solution-doc-generator.zip"
```

Response example:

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

Replace the `llms` configuration and refresh runtime config. `llms` uses model names as keys.

Request body fields:

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| `user_id` | `string` | no | Compatibility parameter. |
| `llms` | `object` | yes | LLM config object keyed by model name. Typical fields per model include `vendor`, `base_url`, `api_key`, and other provider-specific options. |

Request example:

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

Response example:

```json
{
  "result_code": 0,
  "result_message": "Llm settings updated successfully"
}
```

## User API

### `POST /user/register`

Register a user. The first user may become an administrator; later users usually require a phone number pre-approved by an administrator.

Request body fields:

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| `username` | `string` | yes | Login username. |
| `password` | `string` | yes | Login password. |
| `phone` | `string` | no | Phone number. May be required by deployment policy. |
| `role` | `string` | no | Requested role, such as `user` or `admin`. Actual behavior depends on server rules. |

Request example:

```json
{
  "username": "alice",
  "password": "StrongPassword123",
  "phone": "13800000000",
  "role": "user"
}
```

Response example:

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

Log in with username or phone.

Request body fields:

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| `username` | `string` | yes | Username or phone number. |
| `password` | `string` | yes | Password. |

Request example:

```json
{
  "username": "alice",
  "password": "StrongPassword123"
}
```

Response example:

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

Get a user profile.

Query parameters:

| Parameter | Type | Required | Description |
| --- | --- | --- | --- |
| `user_id` | `string` | no | User ID. If omitted, default/current-context behavior depends on implementation. |

Request example:

```bash
curl "http://127.0.0.1:10706/user/profile?user_id=alice"
```

Response example:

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

Update username or password. Password changes require the current password.

Request body fields:

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| `user_id` | `string` | yes | User ID to update. |
| `username` | `string` | no | New username. |
| `current_password` | `string` | conditionally | Required when changing password. |
| `new_password` | `string` | no | New password. |

Request example:

```json
{
  "user_id": "alice",
  "username": "alice_new",
  "current_password": "StrongPassword123",
  "new_password": "NewStrongPassword456"
}
```

Response example:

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

Admin-only endpoint that lists users and allowed phone numbers.

Request body fields:

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| `actor_user_id` | `string` | yes | Administrator user ID performing the action. |

Request example:

```json
{
  "actor_user_id": "admin"
}
```

Response example:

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

Admin-only endpoint that adds an allowed phone number for registration.

Request body fields:

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| `actor_user_id` | `string` | yes | Administrator user ID performing the action. |
| `phone` | `string` | yes | Phone number to allow. |

Request example:

```json
{
  "actor_user_id": "admin",
  "phone": "13800000000"
}
```

Response example:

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

Administrators can reset another account's password. Send the target `user_id` and a nonblank `new_password` of 8 to 256 characters in the JSON body. The service identifies the administrator from the authenticated session. To change your own password, use `PUT /user/profile` with your current password.

Success returns `result_code: 0` without credentials. The target user's existing sessions and published web chat links become invalid. Cookie authentication requires the `X-CSRF-Token` header.

### `DELETE /user/delete`

Admin-only endpoint that deletes a user. The server prevents deleting yourself or deleting the last administrator.

Request body fields:

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| `actor_user_id` | `string` | yes | Administrator user ID performing the action. |
| `user_id` | `string` | yes | User ID to delete. |

Request example:

```json
{
  "actor_user_id": "admin",
  "user_id": "alice"
}
```

Response example:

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

Append a history record. `user_id` is effectively required even if the model accepts an optional value.

Request body fields:

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| `user_id` | `string` | yes | User ID. |
| `record_type` | `string` | yes | Record type, such as `user_text`, `asr_text`, `final_result`, or `session_context`. |
| `text` | `string` | yes | History content. |
| `session_id` | `string` | no | Session ID. |
| `agent_name` | `string` | no | Agent name. |
| `source` | `string` | no | Record source, such as `interactive_app` or `external_client`. |
| `extra` | `object` | no | Additional metadata. |

Assistant history records may include `extra.citations` and `extra.followup_questions`; their schema is defined under `/chat/interact_chat` in "Citation provenance and follow-up question chunks".

Request example:

```json
{
  "user_id": "default_user",
  "record_type": "user_text",
  "text": "Hello",
  "session_id": "session-1",
  "agent_name": "root_agent",
  "source": "external_client",
  "extra": {
    "client": "mobile"
  }
}
```

Response example:

```json
{
  "result_code": 0,
  "result_message": "history appended"
}
```

### `GET /history/records`

Load history records. `limit` defaults to `100`; passing `limit=0` or an empty value may return more or all records depending on implementation.

Query parameters:

| Parameter | Type | Required | Description |
| --- | --- | --- | --- |
| `user_id` | `string` | yes | User ID. |
| `session_id` | `string` | no | Filter by session ID. |
| `limit` | `number` | no | Maximum number of records to return. Defaults to `100`. |

Request example:

```bash
curl "http://127.0.0.1:10706/history/records?user_id=default_user&session_id=session-1&limit=50"
```

Response example:

```json
{
  "result_code": 0,
  "result_message": "history loaded",
  "records": [
    {
      "type": "user_text",
      "text": "Hello",
      "session_id": "session-1",
      "agent_name": "root_agent",
      "source": "interactive_app",
      "time": "2026-06-22T09:00:00+08:00",
      "extra": {}
    },
    {
      "type": "final_result",
      "text": "Hello, how can I help?",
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

List history session IDs for a user.

Query parameters:

| Parameter | Type | Required | Description |
| --- | --- | --- | --- |
| `user_id` | `string` | yes | User ID. |

Request example:

```bash
curl "http://127.0.0.1:10706/history/sessions?user_id=default_user"
```

Response example:

```json
{
  "result_code": 0,
  "result_message": "history sessions loaded",
  "sessions": ["session-1", "session-20260622-demo"]
}
```

### `DELETE /history/delete`

Delete history records. If `session_id` is empty or omitted, all history for the user is deleted.

Request body fields:

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| `user_id` | `string` | yes | User ID. |
| `session_id` | `string` | no | Session ID to delete. Empty means delete all records for this user. |

Request example:

```json
{
  "user_id": "default_user",
  "session_id": "session-1"
}
```

Response example:

```json
{
  "result_code": 0,
  "result_message": "history deleted",
  "deleted_count": 12
}
```

## Scheduled Tasks API

### `GET /tasks/list`

List scheduled tasks for a user.

Query parameters:

| Parameter | Type | Required | Description |
| --- | --- | --- | --- |
| `user_id` | `string` | yes | User ID. |

Request example:

```bash
curl "http://127.0.0.1:10706/tasks/list?user_id=default_user"
```

Response example:

```json
{
  "result_code": 0,
  "result_message": "Success",
  "tasks": [
    {
      "id": "task_daily_summary",
      "name": "Daily summary",
      "prompt": "Create today's work summary",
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

List task cards in the live agent background queue. Task cards include queue status, user request text, execution result, and intermediate thinking/progress records written by loop/task agents.

Query parameters:

| Parameter | Type | Required | Default | Description |
| --- | --- | --- | --- | --- |
| `user_id` | `string` | yes | none | User ID. |
| `limit` | `number` | no | `50` | Maximum number of tasks to return. |
| `session_id` | `string` | no | empty string | When set, only tasks for that session are returned. |

Request example:

```bash
curl "http://127.0.0.1:10706/tasks/live_queue?user_id=default_user&limit=20&session_id=session-1"
```

Response example:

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
      "prompt": "Find train tickets from Beijing to Xingtai tomorrow",
      "summary": "Ticket search completed",
      "result": "Search result...",
      "trace": [
        {
          "type": "intermediate_chunk",
          "content": "Analyzing origin, destination, and date..."
        }
      ]
    }
  ]
}
```

### `POST /tasks/create`

Create a scheduled task.

Request body fields:

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| `user_id` | `string` | yes | User ID. |
| `name` | `string` | yes | Task name. |
| `prompt` | `string` | yes | Prompt sent to the agent when the task runs. |
| `scheduleType` | `string` | no | One of `once`, `interval`, `daily`, `weekly`, or `monthly`. Defaults to `daily`. |
| `runAt` | `string` | conditionally | ISO datetime string used by `once` tasks. |
| `intervalMinutes` | `number` | no | Interval minutes for `interval` tasks. The implementation normalizes the minimum to `1`. |
| `scheduleHour` | `number` | no | Hour for `daily`, `weekly`, and `monthly` tasks, `0-23`. |
| `scheduleMinute` | `number` | no | Minute for `daily`, `weekly`, and `monthly` tasks, `0-59`. |
| `scheduleWeekdays` | `array<number>` | no | Weekday values for `weekly` tasks, `0-6`. |
| `scheduleMonthDays` | `array<number>` | no | Month-day values for `monthly` tasks, `1-31`. |
| `agentName` | `string` | no | Agent name. Defaults to `root_agent`. |
| `sessionId` | `string` | no | Session ID used or written by the task. |
| `timezone` | `string` | no | Timezone. Defaults to `Asia/Shanghai`. |
| `deliver` | `boolean` | no | Whether to deliver or write execution results. |
| `enabled` | `boolean` | no | Whether the task is enabled after creation. |
| `executionMode` | `string` | no | Execution mode written into `agent_args.execution_mode`. |

Schedule behavior:

| `scheduleType` | Required timing fields | Description |
| --- | --- | --- |
| `once` | `runAt` | Runs once at an ISO datetime. |
| `interval` | `intervalMinutes` | Runs every N minutes. |
| `daily` | `scheduleHour`, `scheduleMinute` | Runs once per day. |
| `weekly` | `scheduleWeekdays`, `scheduleHour`, `scheduleMinute` | Runs on selected weekdays. |
| `monthly` | `scheduleMonthDays`, `scheduleHour`, `scheduleMinute` | Runs on selected month days. |

Request example:

```json
{
  "user_id": "default_user",
  "name": "Daily summary",
  "prompt": "Create today's work summary",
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

Response example:

```json
{
  "result_code": 0,
  "result_message": "Task created successfully",
  "status": "",
  "task": {
    "id": "task_daily_summary",
    "name": "Daily summary",
    "prompt": "Create today's work summary",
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

Update a scheduled task. Besides `user_id` and `id`, pass only the fields that should change; omitted fields keep their previous values.

Request body fields:

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| `user_id` | `string` | no | User ID. Recommended for user-scoped task storage. |
| `id` | `string` | yes | Task ID. |
| `name` | `string` | no | New task name. |
| `prompt` | `string` | no | New prompt. |
| `scheduleType` | `string` | no | New schedule type. |
| `runAt` | `string` | no | New one-time run datetime. |
| `intervalMinutes` | `number` | no | New interval minutes. |
| `scheduleHour` | `number` | no | New schedule hour. |
| `scheduleMinute` | `number` | no | New schedule minute. |
| `scheduleWeekdays` | `array<number>` | no | New weekday list. |
| `scheduleMonthDays` | `array<number>` | no | New month-day list. |
| `agentName` | `string` | no | New agent name. |
| `sessionId` | `string` | no | New session ID. |
| `timezone` | `string` | no | New timezone. |
| `deliver` | `boolean` | no | New delivery setting. |
| `enabled` | `boolean` | no | Enable or disable the task. |
| `executionMode` | `string` | no | New execution mode. |

Request example:

```json
{
  "user_id": "default_user",
  "id": "task_daily_summary",
  "name": "Daily summary 9:30",
  "scheduleType": "daily",
  "scheduleHour": 9,
  "scheduleMinute": 30,
  "enabled": true,
  "executionMode": "workspace"
}
```

Response example:

```json
{
  "result_code": 0,
  "result_message": "Task updated successfully",
  "status": "",
  "task": {
    "id": "task_daily_summary",
    "name": "Daily summary 9:30",
    "prompt": "Create today's work summary",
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

Delete a scheduled task.

Request body fields:

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| `user_id` | `string` | no | User ID. Recommended for user-scoped task storage. |
| `id` | `string` | yes | Task ID. |

Request example:

```json
{
  "user_id": "default_user",
  "id": "task_daily_summary"
}
```

Response example:

```json
{
  "result_code": 0,
  "result_message": "Task deleted successfully"
}
```

### `POST /tasks/run_now`

Run a scheduled task immediately. If the task is already running, `status` may be `already_running`; a successful start usually returns `started`.

Request body fields:

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| `user_id` | `string` | no | User ID. Recommended for user-scoped task storage. |
| `id` | `string` | yes | Task ID. |

Request example:

```json
{
  "user_id": "default_user",
  "id": "task_daily_summary"
}
```

Response example:

```json
{
  "result_code": 0,
  "result_message": "Task started",
  "status": "started",
  "task": {
    "id": "task_daily_summary",
    "name": "Daily summary",
    "status": "running",
    "isRunning": true,
    "runCount": 1,
    "lastRunAt": "2026-06-22T10:00:00+08:00",
    "lastResult": "",
    "lastError": ""
  }
}
```

## Additional API routes

### Chat execution and audit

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

### Chat publication

- `POST /chat/publication`
- `DELETE /chat/publication`
- `POST /chat/embed`

### Agent revisions and MCP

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

### Conversation history and projects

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

### Login sessions and personalization

- `GET /user/session`
- `POST /user/session/refresh`
- `POST /user/logout`
- `GET /user/personalization`
- `PUT /user/personalization`
- `DELETE /user/personalization`
- `DELETE /user/personalization/learned`
- `DELETE /user/personalization/suggestions`

### Teams

- `GET /teams`
- `POST /teams`
- `GET /teams/{team}`
- `PUT /teams/{team}/members/{account}`
- `DELETE /teams/{team}/members/{account}`
- `POST /teams/{team}/shares`
- `DELETE /teams/{team}/shares/{item}`
- `POST /teams/{team}/shares/{item}/copy`

### Knowledge base tuning

- `GET /kb/knowledge_tuning/baseline`
- `POST /kb/knowledge_tuning/baseline`
- `POST /kb/knowledge_tuning/compare`

### Execution sandbox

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

### Sandbox artifacts

- `GET /file/sandbox_artifacts`
