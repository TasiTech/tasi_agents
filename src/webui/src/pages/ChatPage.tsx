import { useCallback, useEffect, useMemo, useRef, useState, type ClipboardEvent, type SetStateAction } from "react";
import { Alert, Modal, Select } from "antd";
import { ApiClient, type ConversationProject } from "../api/client";
import type { AppResponseMessage, HistoryRecord, TranslateFn } from "../types";
import {
  chatActionError, chatRestriction, preferredQaAgent, sendFailureMessage, toolFailure, toolRestrictionMessage,
  type ChatAvailability, type ToolRestriction,
} from "../utils/chatAvailability";
import {
  appendReplyChunk, emptyReply, isAsrChunk, isReasoningDataType, isToolFailureText,
  mergeStreamingToolEvents, replyParts, stringifyToolValue, toolEventsFromIntermediateChunk,
  toolTraceElapsedSeconds, type RecoveredRun, type UiToolEvent,
} from "../utils/replyTimeline";
import { extractArtifactLinks, fileLinkName } from "../utils/artifacts";
import { generatedFileFromUrl, generatedFilesInText, normalizeGeneratedLinks, type GeneratedFile } from "../utils/generatedFiles";
import BackgroundRunPanel from "../components/BackgroundRunPanel";
import GeneratedFilesDrawer, { GeneratedFileCards } from "../components/GeneratedFiles";
import LiveTaskPanel from "../components/LiveTaskPanel";
import AgentMentionInput from "../components/AgentMentionInput";
import ChatComposerAttachments, { type ComposerAttachment } from "../components/ChatComposerAttachments";
import { AUTO_AGENT, readAgentMention } from "../utils/agentMention";
import { FilePreviewDialog } from "../components/FilePreview";
import { fileFromRenderUrl, filePreviewKind, type PreviewFile } from "../utils/filePreview";
import { normalizeMarkdownForRender, renderMarkdownToHtml } from "../utils/markdown";
import { cleanAssistantTimeline, stripAssistantToolMarkup } from "../utils/toolMarkup";
import { buildCitationView, citationExcerpt, replaceCitationMarkers, type CitationSource } from "../utils/chatCitations";
import {
  PcmPlayer,
  base64ToBytes,
  bytesToBase64,
  concatBytes,
  downsampleTo16k,
  int16ToBytes,
  pcm16ToWavBlob,
} from "../utils/audio";

interface ChatPageProps {
  api: ApiClient;
  userId: string;
  active?: boolean;
  openedSession?: { id: string; nonce: number; records?: HistoryRecord[]; fresh?: boolean } | null;
  projects: ConversationProject[];
  openAgent?: { name: string; nonce: number } | null;
  tr: TranslateFn;
}

interface UiMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  reasoningContent?: string;
  toolEvents?: UiToolEvent[];
  extra?: Record<string, unknown>;
}

interface ChatAttachment {
  doc_id: string;
  filename: string;
  kind: "image" | "document";
  size_bytes?: number;
  mime_type?: string;
  render_url?: string;
  download_url?: string;
}

interface CitationStatus {
  state: string;
  message: string;
}

type FollowupQuestion = string;

interface MicCaptureContext {
  stream: MediaStream;
  context: AudioContext;
  source: MediaStreamAudioSourceNode;
  processor: ScriptProcessorNode;
  chunks: Int16Array[];
}

interface RealtimeMicContext {
  stream: MediaStream;
  context: AudioContext;
  source: MediaStreamAudioSourceNode;
  processor: ScriptProcessorNode;
  flush: () => void;
}

interface PdfSavePickerOptions {
  suggestedName?: string;
  types?: Array<{
    description?: string;
    accept: Record<string, string[]>;
  }>;
}

interface PdfWritableFileStream {
  write(data: Blob): Promise<void>;
  close(): Promise<void>;
}

interface PdfFileHandle {
  createWritable(): Promise<PdfWritableFileStream>;
}

interface WindowWithPdfSavePicker extends Window {
  showSaveFilePicker?: (options?: PdfSavePickerOptions) => Promise<PdfFileHandle>;
}

const DEFAULT_SESSION = "session";
const SESSION_PREFIX = "session";
const CHAT_AGENT_REFRESH_INTERVAL_MS = 10000;

function uuid(): string {
  return `${Date.now()}_${Math.random().toString(36).slice(2, 10)}`;
}

function createSessionUuid(): string {
  if (typeof crypto !== "undefined" && typeof crypto.randomUUID === "function") {
    return `${SESSION_PREFIX}_${crypto.randomUUID()}`;
  }
  return `${SESSION_PREFIX}_${uuid()}`;
}

function recordOf(value: unknown): Record<string, unknown> {
  return value && typeof value === "object" && !Array.isArray(value) ? (value as Record<string, unknown>) : {};
}

function agentClassOf(config?: Record<string, unknown>): string {
  return String(config?.agent_class || config?.class || "");
}

function isHiddenChatAgent(config?: Record<string, unknown>): boolean {
  return Boolean(config?.hidden_from_chat || config?.internal);
}

function historyAgentName(records: HistoryRecord[]): string {
  const nameOf = (record: HistoryRecord): string => {
    const name = String(record.agent_name || "").trim();
    return [AUTO_AGENT, "asr", "tts", "tool", "system"].includes(name.toLowerCase()) ? "" : name;
  };
  const isUser = (record: HistoryRecord) => record.role === "user" || ["user_text", "asr_text"].includes(record.type);
  let latestUser = -1;
  for (let index = records.length - 1; index >= 0; index -= 1) {
    if (isUser(records[index])) {
      latestUser = index;
      const name = nameOf(records[index]);
      if (name) return name;
      break;
    }
  }
  for (let index = records.length - 1; index >= Math.max(0, latestUser); index -= 1) {
    const record = records[index];
    if (record.type !== "final_result" && record.role !== "assistant") continue;
    if (record.type === "assistant_tool_calls" || record.tool_calls?.length || record.chunk_type === "intermediate_chunk") continue;
    const name = nameOf(record);
    if (name) return name;
  }
  return "";
}

function resolveHistoryAgent(name: string, configs: Record<string, Record<string, unknown>>): string {
  if (Object.prototype.hasOwnProperty.call(configs, name)) return name;
  return Object.keys(configs).find((key) => String(configs[key].name || "") === name) || name;
}

function numberFromConfig(value: unknown, fallback: number): number {
  const next = Number(value);
  return Number.isFinite(next) ? next : fallback;
}

function clampNumber(value: number, fallback: number, min: number, max: number): number {
  if (!Number.isFinite(value)) {
    return fallback;
  }
  return Math.max(min, Math.min(max, value));
}

function oneLineToolText(value: string, limit = 110): string {
  const text = value.replace(/\s+/g, " ").trim();
  if (text.length <= limit) {
    return text;
  }
  return `${text.slice(0, Math.max(0, limit - 1)).trimEnd()}…`;
}

function toolCallName(toolCall: Record<string, unknown>): string {
  const fn = recordOf(toolCall.function);
  return String(fn.name || toolCall.name || "tool");
}

function toolCallArgs(toolCall: Record<string, unknown>): unknown {
  const fn = recordOf(toolCall.function);
  return fn.arguments ?? toolCall.arguments ?? {};
}

function toolEventFromToolCall(toolCall: Record<string, unknown>, fallbackTime?: string, index = 0): UiToolEvent {
  const id = String(toolCall.id || toolCall.tool_call_id || `tool_call_${fallbackTime || ""}_${index}_${uuid()}`);
  return {
    id,
    toolName: toolCallName(toolCall),
    dataType: "tool_call",
    args: toolCallArgs(toolCall),
    status: "running",
    ok: true,
    content: "",
    createdAt: fallbackTime,
  };
}

function ProcessItem({ title, preview, children, failed = false }: { title?: string; preview: string; children: React.ReactNode; failed?: boolean }): JSX.Element {
  return (
    <details className={`message-tool-card message-process-item ${failed ? "fail" : "ok"}`}>
      <summary className={`message-tool-summary message-process-summary${title ? "" : " without-title"}`}>
        {title && <span className="message-tool-status">{title}</span>}
        <span className="message-tool-name">{oneLineToolText(preview)}</span>
        <span className="message-tool-chevron" aria-hidden="true">
          <svg viewBox="0 0 24 24"><path d="m9 6 6 6-6 6" /></svg>
        </span>
      </summary>
      <div className="message-tool-detail">{children}</div>
    </details>
  );
}

interface MessageDisplayProps {
  tr: TranslateFn;
  baseUrl: string;
  userId: string;
  onPreviewFile?: (file: GeneratedFile) => void;
}

function ToolTraceBlock({ events: timeline, active, tr, baseUrl, userId, onPreviewFile }: MessageDisplayProps & {
  events: UiToolEvent[];
  active?: boolean;
}): JSX.Element | null {
  if (!timeline.length) return null;
  const elapsed = toolTraceElapsedSeconds(timeline);
  const minutes = Math.floor(elapsed / 60);
  const seconds = elapsed % 60;
  const duration = minutes
    ? tr(`${minutes}m ${seconds}s`, `${minutes} 分 ${seconds} 秒`)
    : tr(`${seconds}s`, `${seconds} 秒`);
  const summary = active ? tr("Working", "处理中")
    : elapsed ? tr(`Took ${duration}`, `用时 ${duration}`) : tr("Activity", "处理过程");
  const downloads = Array.from(new Set(timeline
    .filter(event => event.dataType === "tool_result")
    .flatMap(event => extractArtifactLinks(event.content || "", { baseUrl, userId }).downloadUrls)))
    .filter(url => !onPreviewFile || !generatedFileFromUrl(url, baseUrl, userId));
  const labels: Record<string, string> = {
    reasoning_content: tr("Thoughts", "思考内容"),
    tool_call: tr("Tool call", "工具调用"),
    tool_result: tr("Tool result", "工具结果"),
    workflow_status: tr("Workflow status", "工作流状态"),
    workflow_output: tr("Workflow output", "工作流输出"),
    realtime_function_call: tr("Realtime function call", "实时函数调用"),
  };
  return (
    <section className="message-tool-trace">
      <details className="message-tool-group">
        <summary className="message-tool-group-summary" aria-label={tr(`Execution activity · ${summary}`, `任务过程 · ${summary}`)}>
          <span>{summary}</span>
          <span className="message-tool-chevron" aria-hidden="true">
            <svg viewBox="0 0 24 24"><path d="m9 6 6 6-6 6" /></svg>
          </span>
        </summary>
        <div className="message-tool-trace-list">
          {timeline.map((event) => {
            const dataType = isReasoningDataType(event.dataType) ? "reasoning_content" : event.dataType || (event.args !== undefined ? "tool_call" : "tool_result");
            const isCall = dataType === "tool_call";
            const text = isCall ? stringifyToolValue(event.args) || event.content || "{}" : event.content || tr("No output", "无输出");
            const title = labels[dataType] || tr("Process output", "过程输出");
            const preview = [dataType === "reasoning_content" ? "" : event.toolName, text].filter(Boolean).join(" · ");
            return (
              <ProcessItem key={event.id} title={title} preview={preview} failed={!event.ok}>
                {event.toolName && dataType !== "reasoning_content" && <div className="message-tool-section-label">{event.toolName}</div>}
                <pre className="process-content" tabIndex={0} aria-label={title}>{text}</pre>
              </ProcessItem>
            );
          })}
        </div>
      </details>
      {downloads.length > 0 && <div className="artifact-actions">
        {downloads.map((url) => (
          <a key={url} href={url} target="_blank" rel="noreferrer">{fileLinkName(url, baseUrl, tr("Generated file", "生成文件"))}</a>
        ))}
      </div>}
    </section>
  );
}

export function MessageTimeline({ content, events = [], reasoningContent, citations, citationScope = "", streaming, ...display }: MessageDisplayProps & {
  content: string;
  events?: UiToolEvent[];
  reasoningContent?: string;
  citations?: CitationSource[];
  citationScope?: string;
  streaming?: boolean;
}): JSX.Element {
  if (reasoningContent?.trim() && !events.some((event) => isReasoningDataType(event.dataType))) {
    events = [{ id: "legacy_reasoning", dataType: "reasoning_content", toolName: "", content: reasoningContent, status: "completed", ok: true }, ...events];
  }
  const timeline = citations ? cleanAssistantTimeline(content, events) : { content, events };
  const files = display.onPreviewFile ? generatedFilesInText(
    [timeline.content, ...events.filter((event) => event.dataType === "tool_result").map((event) => event.content)].join("\n"),
    display.baseUrl, display.userId,
  ) : [];
  const citationView = citations && buildCitationView(timeline.content, citations, citationScope);
  const parts = replyParts(timeline.content, timeline.events);
  return <>{parts.map((part, index) => {
    if ("events" in part) return (
      <ToolTraceBlock key={part.events[0].id} events={part.events} active={streaming && index === parts.length - 1} {...display} />
    );
    const text = normalizeGeneratedLinks(part.text, display.baseUrl, display.userId, Boolean(files.length));
    return text.trim() ? (
      <div key={`reply_${index}`} className="markdown-content"
        onClick={(event) => {
          if (!(event.target instanceof Element)) return;
          const link = event.target.closest<HTMLAnchorElement>("[data-citation-target]");
          const target = link && document.getElementById(link.dataset.citationTarget || "");
          const details = target?.closest("details");
          if (!details || !target) return;
          event.preventDefault();
          details.open = true;
          target.focus({ preventScroll: true });
          target.scrollIntoView({ block: "nearest" });
        }}
        dangerouslySetInnerHTML={{ __html: renderMessageMarkdown(text, citationView, display.tr) }} />
    ) : null;
  })}{display.onPreviewFile && <GeneratedFileCards files={files} {...display} onPreview={display.onPreviewFile} />}</>;
}

export function toUiMessages(records: HistoryRecord[]): UiMessage[] {
  const messages: UiMessage[] = [];
  let pending: UiToolEvent[] = [];
  let prefix = "";
  let replyOffset = 0;
  let pendingCitations: CitationSource[] = [];
  let turnStart = 0;
  let rawCalls = false;
  let rawResults = false;
  let rawReasoning = false;
  const isUser = (record: HistoryRecord) => record.role === "user" || ["user_text", "asr_text"].includes(record.type);
  const isIntermediate = (record: HistoryRecord) => record.type === "intermediate_chunk" || record.chunk_type === "intermediate_chunk" || record.data_type === "intermediate_chunk";
  const setTurnFlags = (index: number) => {
    const end = records.findIndex((record, next) => next > index && isUser(record));
    const turn = records.slice(index, end < 0 ? records.length : end).filter(isIntermediate);
    rawCalls = turn.some((record) => record.data_type === "tool_call" || /^Executing tool:/i.test(record.text || ""));
    rawResults = turn.some((record) => record.data_type === "tool_result" || /^Tool result:/i.test(record.text || ""));
    rawReasoning = turn.some((record) => isReasoningDataType(record.data_type));
  };
  const append = (events: UiToolEvent[]) => { pending = mergeStreamingToolEvents(pending, events, replyOffset); };
  const reset = () => {
    pending = [];
    prefix = "";
    replyOffset = 0;
    pendingCitations = [];
  };
  const flush = () => {
    if (!pending.length && !pendingCitations.length && !prefix) return;
    const last = messages[messages.length - 1];
    if (messages.length > turnStart && last?.role === "assistant") {
      const offset = Array.from(last.content).length;
      last.toolEvents = [...(last.toolEvents || []), ...pending.map((item) => ({ ...item, replyOffset: offset + (item.replyOffset || 0) }))];
      last.content += prefix;
      if (pendingCitations.length) last.extra = { ...last.extra, citations: mergeCitationSources(citationsFromExtra(last.extra), pendingCitations) };
    } else {
      messages.push({ id: uuid(), role: "assistant", content: prefix, toolEvents: pending, extra: pendingCitations.length ? { citations: pendingCitations } : undefined });
    }
    reset();
  };
  setTurnFlags(0);
  for (const [index, record] of records.entries()) {
    const text = String(record.text ?? "");
    const type = String(record.type || "");
    const dataType = String(record.data_type || "");
    const role = String(record.role || "").toLowerCase();
    if (role === "system" || type === "system_prompt" || dataType === "system_prompt") continue;
    if (isUser(record)) {
      flush();
      messages.push({ id: uuid(), role: "user", content: text.trim(), extra: record.extra });
      turnStart = messages.length;
      setTurnFlags(index);
      continue;
    }
    if (dataType === "citations" || type === "citations") {
      pendingCitations = mergeCitationSources(pendingCitations, parseCitationChunk(text));
      continue;
    }
    if (isIntermediate(record)) {
      const offset = record.extra?.reply_offset;
      if (typeof offset === "number" && Number.isSafeInteger(offset) && offset >= replyOffset) replyOffset = offset;
      append(toolEventsFromIntermediateChunk(text, dataType || "text", record.time));
      continue;
    }
    if (type === "assistant_tool_calls" || (role === "assistant" && record.tool_calls?.length)) {
      if (!rawReasoning && record.reasoning_content) append(toolEventsFromIntermediateChunk(record.reasoning_content, "reasoning_content", record.time));
      // Local LoopAgent stores each pre-tool reply on the assistant tool-call
      // record. A sandbox stores one combined answer with offsets on its events.
      if (text && !(record.extra?.suppress_reply ?? (record.source === "LiveAgent"))) {
        prefix += text;
        replyOffset += Array.from(text).length;
      }
      if (!rawCalls) append((record.tool_calls || []).map((call, callIndex) => toolEventFromToolCall(call, record.time, callIndex)));
      continue;
    }
    if (role === "tool" || type === "tool_result") {
      if (!rawResults) {
        const call = [...pending].reverse().find((event) => event.dataType === "tool_call" && (!record.tool_call_id || event.id === record.tool_call_id));
        append([{ id: `result_${record.tool_call_id || index}`, dataType: "tool_result", toolName: record.name || call?.toolName || "tool", content: text, status: record.success === false ? "failed" : "completed", ok: record.success !== false && !isToolFailureText(text), completedAt: record.time }]);
      }
      continue;
    }
    if (role === "assistant" || type === "final_result") {
      const restoredCitations = mergeCitationSources(citationsFromExtra(record.extra), pendingCitations);
      const extra = restoredCitations.length ? { ...record.extra, citations: restoredCitations } : record.extra;
      const saved = record.extra?.processEvents;
      const savedEvents = Array.isArray(saved) ? saved.filter((event): event is UiToolEvent => Boolean(event) && typeof event === "object" && typeof event.id === "string" && typeof event.content === "string") : [];
      if (!text.trim() && !prefix && !pending.length && !savedEvents.length && !record.reasoning_content && !restoredCitations.length) continue;
      if (!rawReasoning && !savedEvents.length && record.reasoning_content && pending.length && record.source !== "vm") {
        append(toolEventsFromIntermediateChunk(record.reasoning_content, "reasoning_content", record.time));
      }
      const timeline = savedEvents.length ? savedEvents : pending;
      messages.push({ id: uuid(), role: "assistant", content: prefix + text, toolEvents: timeline, reasoningContent: timeline.some((event) => isReasoningDataType(event.dataType)) ? undefined : record.reasoning_content, extra });
      reset();
      continue;
    }
    if (role === "event" || type === "session_context" || !text.trim() || isToolFailureText(text)) continue;
    messages.push({ id: uuid(), role: "assistant", content: text.trim(), extra: record.extra });
  }
  flush();
  return messages;
}

export function recoveredHistoryIndex(records: HistoryRecord[], historyStartedAt: string | undefined, created: number): number {
  const first = records.findIndex(({ time }) => {
    if (!time) return false;
    // Session history clock values have no timezone. Compare them in the
    // server's clock so the user's browser timezone cannot move the boundary.
    if (historyStartedAt && !/(?:Z|[+-]\d\d:\d\d)$/i.test(time)) return time >= historyStartedAt;
    return Date.parse(time) >= Math.floor(created * 1000);
  });
  return first < 0 ? records.length : first;
}

export function mergeRecoveredTurns(history: UiMessage[], run: RecoveredRun): UiMessage[] {
  const turns: UiMessage[][] = [[]];
  for (const message of history) {
    const turn = turns[turns.length - 1];
    if (message.role === "user" && turn.length) turns.push([message]);
    else turn.push(message);
  }
  return Array.from({ length: Math.max(turns.length, run.turns.length) }, (_, index) => {
    const saved = turns[index] || [];
    const live = run.turns[index];
    if (!live) return saved;
    const key = `${run.id}-${index}`;
    const user = saved.find(message => message.role === "user");
    const input: UiMessage[] = user ? [user] : live.input ? [{ id: `${key}-input`, role: "user", content: live.input }] : [];
    const assistants = saved.filter(message => message.role === "assistant");
    const last = assistants[assistants.length - 1];
    const { content, events, reasoning } = live.reply;
    const savedEventCount = assistants.reduce((sum, message) => sum + (message.toolEvents?.length || 0), 0);
    // While the event connection catches up, keep the more complete saved view.
    if ((!content && !events.length) || savedEventCount > events.length ||
      assistants.reduce((sum, message) => sum + message.content.length, 0) > content.length) {
      return [...input, ...assistants];
    }
    const extra = { ...last?.extra };
    if (live.citations !== undefined) {
      extra.citations = mergeCitationSources(citationsFromExtra(extra), parseCitationChunk(live.citations));
      extra.citation_status = parseCitationStatus(live.citations) ?? extra.citation_status;
    }
    if (live.followupQuestions) extra.followup_questions = parseFollowupQuestionsChunk(live.followupQuestions);
    return [...input, { id: key, role: "assistant" as const, content, toolEvents: events, reasoningContent: reasoning, extra }];
  }).flat();
}

function normalizedHistoryText(value: string): string {
  return value.replace(/\s+/g, " ").trim();
}

export function shouldUseAssistantFallback(nextRecords: HistoryRecord[], fallbackRecords: HistoryRecord[]): boolean {
  if (!fallbackRecords.length) return false;
  const nextMessages = toUiMessages(nextRecords);
  const fallbackMessages = toUiMessages(fallbackRecords);
  const latest = (messages: UiMessage[]) => [...messages].reverse().find(message => message.role === "assistant");
  const local = latest(fallbackMessages);
  const remote = latest(nextMessages);
  if (local?.content && normalizedHistoryText(remote?.content || "") !== normalizedHistoryText(local.content)) return true;
  // Older servers can return the full answer without the points where the
  // stream paused for tools. Keep the live order in that case.
  const boundaries = (message?: UiMessage) => new Set(message?.toolEvents?.map(event => event.replyOffset || 0));
  const savedOffsets = boundaries(remote);
  if ([...boundaries(local)].some(offset => offset > 0 && !savedOffsets.has(offset))) return true;
  const processCount = (messages: UiMessage[]) => messages.reduce((count, message) => count + (message.toolEvents?.length || 0), 0);
  const citationIds = (messages: UiMessage[]) => new Set(messages.flatMap(message =>
    buildCitationView(message.content, citationsFromExtra(message.extra), message.id)
      .groups.flatMap(group => group.references.map(reference => reference.citation.id))));
  const nextCitationIds = citationIds(nextMessages);
  const missingCitations = [...citationIds(fallbackMessages)].some((id) => !nextCitationIds.has(id));
  const statusCount = (messages: UiMessage[]) => messages.filter((message) => Boolean(message.extra?.citation_status)).length;
  return nextMessages.length < fallbackMessages.length || processCount(nextMessages) < processCount(fallbackMessages) || missingCitations || statusCount(nextMessages) < statusCount(fallbackMessages);
}

function uiMessagesToHistoryRecords(messages: UiMessage[], userId: string, sessionId: string, agentName: string): HistoryRecord[] {
  const now = new Date().toISOString();
  return messages.map((message, index) => ({
    time: now,
    type: message.role === "user" ? "user_text" : "final_result",
    text: message.content,
    role: message.role,
    reasoning_content: message.reasoningContent,
    user_id: userId,
    session_id: sessionId,
    agent_name: agentName,
    source: "webui_snapshot",
    extra: { ...(message.extra || {}), processEvents: message.toolEvents || [], snapshotIndex: index },
  }));
}

function streamedTurnRecords(
  identity: Pick<HistoryRecord, "user_id" | "session_id" | "agent_name">, text: string, reply: typeof emptyReply,
  extra: Record<string, unknown> | undefined, source: string, userExtra?: Record<string, unknown>,
): HistoryRecord[] {
  const base = { ...identity, time: new Date().toISOString(), source };
  const records: HistoryRecord[] = [];
  if (text.trim()) records.push({ ...base, type: "user_text", role: "user", text, extra: userExtra });
  if (reply.content.trim() || reply.events.length) records.push({
    ...base, type: "final_result", role: "assistant", text: reply.content, reasoning_content: reply.reasoning,
    extra: { ...extra, processEvents: reply.events },
  });
  return records;
}

function extractRenderUrls(text: string, baseUrl = "", userId = "", extra?: Record<string, unknown>): string[] {
  return extractArtifactLinks(text, { baseUrl, userId, extra }).renderUrls;
}

function isApiSuccess(value: { result_code?: number }): boolean {
  return value.result_code === 0;
}

function formatBytes(bytes?: number): string {
  if (!bytes || bytes <= 0) {
    return "";
  }
  const units = ["B", "KB", "MB", "GB"];
  let value = bytes;
  let unitIndex = 0;
  while (value >= 1024 && unitIndex < units.length - 1) {
    value /= 1024;
    unitIndex += 1;
  }
  return `${value >= 10 || unitIndex === 0 ? value.toFixed(0) : value.toFixed(1)} ${units[unitIndex]}`;
}

function isImageFile(file: Pick<File, "name" | "type">): boolean {
  return file.type.startsWith("image/") || /\.(png|jpe?g|gif|webp|svg|bmp)$/i.test(file.name);
}

const clipboardImageExtensions = new Map([
  ["image/png", "png"], ["image/jpeg", "jpg"], ["image/webp", "webp"], ["image/gif", "gif"],
]);

function clipboardImages(clipboard: DataTransfer, name: string): File[] {
  const prepare = (entries: Array<{ file: File | null; type: string }>) => entries.flatMap(({ file, type }) => {
    const extension = clipboardImageExtensions.get(type);
    return file && file.size > 0 && extension
      ? [new File([file], `${name}-${uuid()}.${extension}`, { type })]
      : [];
  });
  const items = Array.from(clipboard.items).filter(item => item.kind === "file" && clipboardImageExtensions.has(item.type));
  const images = prepare(items.map(item => ({ file: item.getAsFile(), type: item.type })));
  return images.length ? images : prepare(Array.from(clipboard.files, file => ({ file, type: file.type })));
}

function isImagePreview(preview: { title: string; renderUrl: string; kind?: "image" | "document"; mimeType?: string }): boolean {
  if (preview.kind === "image") {
    return true;
  }
  if (preview.mimeType?.startsWith("image/")) {
    return true;
  }
  return /\.(png|jpe?g|gif|webp|svg|bmp)(?:$|[?#])/i.test(preview.title) || /\.(png|jpe?g|gif|webp|svg|bmp)(?:$|[?#])/i.test(preview.renderUrl);
}

function attachmentsFromExtra(extra?: Record<string, unknown>): ChatAttachment[] {
  const attachments = extra && Array.isArray(extra.attachments) ? extra.attachments : [];
  return attachments
    .filter((item): item is Record<string, unknown> => Boolean(item) && typeof item === "object")
    .map((item): ChatAttachment => {
      const kind: ChatAttachment["kind"] = item.kind === "image" ? "image" : "document";
      return {
        doc_id: String(item.doc_id || ""),
        filename: String(item.filename || item.name || "attachment"),
        kind,
        size_bytes: typeof item.size_bytes === "number" ? item.size_bytes : undefined,
        mime_type: typeof item.mime_type === "string" ? item.mime_type : undefined,
        render_url: typeof item.render_url === "string" ? item.render_url : undefined,
        download_url: typeof item.download_url === "string" ? item.download_url : undefined,
      };
    })
    .filter((item) => item.doc_id || item.render_url || item.download_url);
}

function citationsFromExtra(extra?: Record<string, unknown>): CitationSource[] {
  const raw = extra?.citations ?? extra?.sources;
  const citations = Array.isArray(raw) ? raw : [];
  return citations
    .filter((item): item is Record<string, unknown> => Boolean(item) && typeof item === "object")
    .map((item, index): CitationSource => ({
      id: String(item.id || `cite_${index + 1}`),
      index: typeof item.index === "number" ? item.index : index + 1,
      type: typeof item.type === "string" ? item.type : undefined,
      title: typeof item.title === "string" ? item.title : undefined,
      source_name: typeof item.source_name === "string" ? item.source_name : undefined,
      content: typeof item.content === "string" ? item.content : undefined,
      source_highlight: typeof item.source_highlight === "string" ? item.source_highlight : undefined,
      answer_highlight: typeof item.answer_highlight === "string" ? item.answer_highlight : undefined,
      answer_highlights: Array.isArray(item.answer_highlights) ? item.answer_highlights.map(String).filter(Boolean) : undefined,
      used: Boolean(item.used),
      url: typeof item.url === "string" ? item.url : undefined,
      render_url: typeof item.render_url === "string" ? item.render_url : undefined,
      download_url: typeof item.download_url === "string" ? item.download_url : undefined,
      doc_id: typeof item.doc_id === "string" ? item.doc_id : undefined,
      metadata: item.metadata && typeof item.metadata === "object" ? (item.metadata as Record<string, unknown>) : undefined,
    }))
    .filter((item) => item.id);
}

function parseCitationChunk(content: unknown): CitationSource[] {
  try {
    const parsed = typeof content === "string" ? JSON.parse(content) : content;
    return Array.isArray(parsed) ? citationsFromExtra({ citations: parsed }) : citationsFromExtra(recordOf(parsed));
  } catch {
    return [];
  }
}

function parseCitationStatus(content: unknown): CitationStatus | undefined {
  try {
    const parsed = typeof content === "string" ? JSON.parse(content) : content;
    const status = recordOf(recordOf(parsed).citation_status);
    return typeof status.message === "string" ? { state: String(status.state || "unavailable"), message: status.message } : undefined;
  } catch {
    return undefined;
  }
}

function mergeCitationSources(current: CitationSource[], incoming: CitationSource[]): CitationSource[] {
  const merged = [...current];
  for (const citation of incoming) {
    const index = merged.findIndex((item) => item.id === citation.id);
    if (index < 0) merged.push(citation);
    else merged[index] = { ...merged[index], ...Object.fromEntries(Object.entries(citation).filter(([, value]) => value !== undefined)), metadata: { ...merged[index].metadata, ...citation.metadata } };
  }
  return merged;
}

function followupQuestionsFromExtra(extra?: Record<string, unknown>): FollowupQuestion[] {
  const raw = extra?.followup_questions ?? extra?.followupQuestions;
  if (!Array.isArray(raw)) {
    return [];
  }
  const questions: string[] = [];
  for (const item of raw) {
    const question = String(item || "").trim();
    if (question && !questions.includes(question)) {
      questions.push(question);
    }
    if (questions.length >= 3) {
      break;
    }
  }
  return questions;
}

function parseFollowupQuestionsChunk(content: string): FollowupQuestion[] {
  try {
    const parsed = JSON.parse(content);
    return followupQuestionsFromExtra({ followup_questions: parsed as unknown[] });
  } catch {
    return content
      .split(/\r?\n/)
      .map((line) => line.replace(/^\s*(?:[-*]|\d+[.)、])\s*/, "").trim())
      .filter(Boolean)
      .slice(0, 3);
  }
}

function buildAssistantExtra(citations: CitationSource[], followupQuestions: FollowupQuestion[], citationStatus?: CitationStatus): Record<string, unknown> | undefined {
  const extra: Record<string, unknown> = {};
  if (citationStatus) extra.citation_status = citationStatus;
  if (citations.length) {
    extra.citations = citations as unknown as Array<Record<string, unknown>>;
  }
  if (followupQuestions.length) {
    extra.followup_questions = followupQuestions;
  }
  return Object.keys(extra).length ? extra : undefined;
}

function escapeHtmlLiteral(text: string): string {
  return text
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

function escapeRegExpLiteral(text: string): string {
  return text.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
}

function stripTrailingCitationMarkers(text: string): string {
  return text.replace(/(?:\s*\[\^?[A-Za-z0-9_.:-]+\]\s*)+$/g, "").trimEnd();
}

function sentenceRangeBeforeMarker(content: string, markerIndex: number): { start: number; end: number } | null {
  const before = stripTrailingCitationMarkers(content.slice(0, markerIndex));
  const end = before.length;
  if (end <= 0) {
    return null;
  }
  const boundaryMatches = [...before.matchAll(/[\u3002\uff01\uff1f.!?\n]/g)].filter((item) => (item.index ?? 0) + item[0].length < end);
  const lastBoundary = boundaryMatches.length ? (boundaryMatches[boundaryMatches.length - 1].index ?? -1) + 1 : -1;
  let start = lastBoundary >= 0 ? lastBoundary : Math.max(0, end - 180);
  while (start < end && /\s/.test(content[start] || "")) {
    start += 1;
  }
  return end - start >= 2 ? { start, end } : null;
}

function collectAnswerHighlightsPrecise(content: string, citation: CitationSource): string[] {
  const highlights = [...(citation.answer_highlights || [])];
  if (citation.answer_highlight) {
    highlights.push(citation.answer_highlight);
  }
  const markerRe = new RegExp(`\\[\\^?${escapeRegExpLiteral(citation.id)}\\]`, "g");
  let match: RegExpExecArray | null;
  while ((match = markerRe.exec(content)) !== null) {
    const range = sentenceRangeBeforeMarker(content, match.index);
    const highlight = range ? content.slice(range.start, range.end).replace(/\s+/g, " ").trim() : "";
    if (highlight) {
      highlights.push(highlight);
    }
  }
  return [...new Set(highlights)].filter((item) => item.length >= 6);
}

function renderMessageMarkdown(content: string, view: ReturnType<typeof buildCitationView> | undefined, tr: TranslateFn): string {
  const html = renderMarkdownToHtml(normalizeMarkdownForRender(content));
  if (!view) return html;
  return replaceCitationMarkers(html, (id, raw) => {
    const reference = view.references.get(id);
    if (!reference) return raw.startsWith("[^") && /^(?:cite|session|doc|file|web)_/.test(id)
      ? `<span class="citation-ref unresolved" title="${escapeHtmlLiteral(tr("Source not matched", "来源未匹配"))}">[?]</span>` : raw;
    const target = escapeHtmlLiteral(reference.target);
    return `<a class="citation-ref used" href="#${target}" data-citation-target="${target}">[${reference.number}]</a>`;
  });
}

function textWithHighlight(text: string, highlight?: string) {
  const raw = String(text || "");
  const target = String(highlight || "").trim();
  if (!target) {
    return raw;
  }
  const index = raw.indexOf(target);
  if (index < 0) {
    return raw;
  }
  return (
    <>
      {raw.slice(0, index)}
      <mark>{target}</mark>
      {raw.slice(index + target.length)}
    </>
  );
}

function appendTextFragment(url: string, text?: string): string {
  const trimmed = String(url || "").trim();
  const fragment = String(text || "").trim().slice(0, 120);
  if (!trimmed || !fragment || !/^https?:\/\//i.test(trimmed)) {
    return trimmed;
  }
  return `${trimmed}${trimmed.includes("#") ? "" : "#:~:text="}${encodeURIComponent(fragment)}`;
}

function citationMetadataText(citation: CitationSource, ...keys: string[]): string {
  const metadata = citation.metadata || {};
  for (const key of keys) {
    const value = metadata[key];
    if (value !== undefined && value !== null && String(value).trim()) {
      return String(value).trim();
    }
  }
  return "";
}

function citationDisplayTitle(citation: CitationSource): string {
  return (
    citation.source_name ||
    citation.title ||
    citationMetadataText(citation, "doc_name", "filename", "title", "name", "url", "link", "href", "source_url") ||
    citation.id
  );
}

function citationDocumentQuery(citation: CitationSource, userId: string): string {
  const docId = citation.doc_id || citationMetadataText(citation, "doc_id", "docId", "kn_doc_id");
  const path = citationMetadataText(citation, "source_path", "path");
  if (!userId || (!docId && (!path || citation.type !== "document"))) return "";
  return new URLSearchParams({ user_id: userId, ...(docId ? { doc_id: docId } : { path }) }).toString();
}

function resolveCitationUrl(value: string, baseUrl = ""): string {
  const url = value.trim();
  if (!url) return "";
  if (/^https?:\/\//i.test(url)) return url;
  if (/^[a-z][a-z0-9+.-]*:/i.test(url) || url.startsWith("//")) return "";
  return baseUrl ? `${baseUrl.replace(/\/$/, "")}/${url.replace(/^\/+/, "")}` : url;
}

function citationRenderUrl(citation: CitationSource, userId = "", baseUrl = ""): string {
  const explicit = citation.render_url || citationMetadataText(citation, "render_url", "renderUrl");
  const query = citationDocumentQuery(citation, userId);
  return resolveCitationUrl(explicit || (query ? `/file/render?${query}` : ""), baseUrl);
}

function citationOpenUrl(citation: CitationSource, userId = "", baseUrl = ""): string {
  const explicit = citation.url || citationMetadataText(citation, "url", "link", "href", "source_url");
  return resolveCitationUrl(explicit, baseUrl) || citationRenderUrl(citation, userId, baseUrl);
}

function citationDownloadUrl(citation: CitationSource, userId = "", baseUrl = ""): string {
  const explicit = citation.download_url || citationMetadataText(citation, "download_url", "downloadUrl");
  const query = citationDocumentQuery(citation, userId);
  return resolveCitationUrl(explicit || (query ? `/file/download?${query}` : ""), baseUrl);
}


function citationTypeLabel(type: string, tr: TranslateFn): string {
  const labels: Record<string, string> = {
    kb_chunk: tr("Knowledge base document", "知识库文档"),
    document: tr("Document", "文档"),
    session_document: tr("Session document", "会话文档"),
    image_attachment: tr("Image", "图片"),
    webpage: tr("Webpage", "网页"),
  };
  return labels[type] || tr("Source", "来源");
}

export function CitationList({ citations, content, scope, tr, userId = "", baseUrl = "", citationStatus }: { citations: CitationSource[]; content: string; scope: string; tr: TranslateFn; userId?: string; baseUrl?: string; citationStatus?: CitationStatus }) {
  const { groups } = buildCitationView(content, citations, scope);
  if (!groups.length) {
    return citationStatus ? (
      <section className="citation-list">
        <div className="citation-list-title">{tr("Source references", "引用溯源")}</div>
        <p className="citation-empty-status" role="status">{citationStatus.message}</p>
      </section>
    ) : null;
  }
  return (
    <div className="citation-list">
      <div className="citation-list-title">{tr("Source references", "引用溯源")}</div>
      {groups.map(({ number: label, references }) => {
        const citation = references[0].citation;
        const title = citationDisplayTitle(citation);
        const openUrl = appendTextFragment(citationOpenUrl(citation, userId, baseUrl),
          citation.type === "webpage" ? citationExcerpt(citation) : undefined);
        const downloadUrl = citationDownloadUrl(citation, userId, baseUrl);
        const renderUrl = citationRenderUrl(citation, userId, baseUrl);
        return (
          <details key={references[0].target} className="citation-card used">
            <summary>
              <span>[{label}]</span>
              <strong>{title}</strong>
              {citation.type && <em>{citationTypeLabel(citation.type, tr)}</em>}
            </summary>
            {references.map(({ citation: source, target }) => {
              const answerHighlights = collectAnswerHighlightsPrecise(content, source);
              const excerpt = citationExcerpt(source);
              const line = source.metadata?.start_line;
              return <div className="citation-passage" key={target} id={target} tabIndex={-1}>
                {answerHighlights.length > 0 && (
                  <div className="citation-answer">
                    <span>{tr("Answer span", "回复片段")}</span>
                    {answerHighlights.map(highlight => <p key={highlight}>{highlight}</p>)}
                  </div>
                )}
                {excerpt && <blockquote>
                  <small>{typeof line === "number" && line > 0
                    ? tr(`Source excerpt from line ${line}`, `原文片段 · 第 ${line} 行起`)
                    : tr("Source excerpt", "原文片段")}</small>
                  {textWithHighlight(excerpt, source.source_highlight)}
                </blockquote>}
              </div>;
            })}
            <div className="citation-actions">
              {openUrl && (
                <a href={openUrl} target="_blank" rel="noreferrer">
                  {tr("Open Source", "打开来源")}
                </a>
              )}
              {downloadUrl && (
                <a href={downloadUrl} target="_blank" rel="noreferrer">
                  {tr("Download", "下载")}
                </a>
              )}
            </div>
            {renderUrl && (
              <iframe
                className="citation-frame"
                src={renderUrl}
                title={`${tr("Source Preview", "来源预览")} ${label}`}
                loading="lazy"
              />
            )}
          </details>
        );
      })}
    </div>
  );
}

function FollowupQuestions({
  questions,
  disabled,
  onSelect,
  tr,
}: {
  questions: FollowupQuestion[];
  disabled?: boolean;
  onSelect: (question: string) => void;
  tr: TranslateFn;
}) {
  if (!questions.length) {
    return null;
  }
  return (
    <div className="followup-question-list">
      <div className="followup-question-title">{tr("Follow-up Questions", "追加问题")}</div>
      <div className="followup-question-actions">
        {questions.slice(0, 3).map((question) => (
          <button key={question} type="button" disabled={disabled} onClick={() => onSelect(question)}>
            {question}
          </button>
        ))}
      </div>
    </div>
  );
}

function isAbortLikeError(error: unknown): boolean {
  if (!(error instanceof Error)) {
    return false;
  }
  return error.name === "AbortError" || /aborted|abort|session stopped by user|operation was aborted/i.test(error.message);
}


function findWavDataOffset(bytes: Uint8Array): number {
  if (bytes.length < 44) {
    return 0;
  }
  const riff = String.fromCharCode(...bytes.subarray(0, 4));
  const wave = String.fromCharCode(...bytes.subarray(8, 12));
  if (riff !== "RIFF" || wave !== "WAVE") {
    return 0;
  }

  for (let index = 12; index + 8 <= bytes.length; ) {
    const chunkId = String.fromCharCode(...bytes.subarray(index, index + 4));
    const chunkSize =
      bytes[index + 4] |
      (bytes[index + 5] << 8) |
      (bytes[index + 6] << 16) |
      (bytes[index + 7] << 24);
    const normalizedChunkSize = chunkSize >>> 0;
    const dataStart = index + 8;
    if (chunkId === "data") {
      return dataStart;
    }
    index = dataStart + normalizedChunkSize;
    if (index % 2 === 1) {
      index += 1;
    }
  }

  return 44;
}

async function blobToAsrPcmBytes(blob: Blob): Promise<Uint8Array> {
  const bytes = new Uint8Array(await blob.arrayBuffer());
  const wavDataOffset = findWavDataOffset(bytes);
  return wavDataOffset > 0 ? bytes.slice(wavDataOffset) : bytes;
}

async function copyTextToClipboard(text: string): Promise<void> {
  if (navigator.clipboard?.writeText) {
    await navigator.clipboard.writeText(text);
    return;
  }

  const textarea = document.createElement("textarea");
  textarea.value = text;
  textarea.setAttribute("readonly", "true");
  textarea.style.position = "fixed";
  textarea.style.opacity = "0";
  textarea.style.pointerEvents = "none";
  document.body.appendChild(textarea);
  textarea.focus();
  textarea.select();
  const ok = document.execCommand("copy");
  document.body.removeChild(textarea);
  if (!ok) {
    throw new Error("Copy failed");
  }
}

function assistantExportTitle(content: string): string {
  const lines = normalizeMarkdownForRender(content).split("\n");
  const heading = lines.find((line) => /^#{1,3}\s+\S/.test(line.trim()))?.replace(/^#{1,6}\s+/, "").trim();
  if (heading) {
    return heading.slice(0, 80);
  }
  const firstText = lines.find((line) => line.trim() && !/^```/.test(line.trim()))?.trim() || "Assistant Reply";
  return firstText.replace(/\[([^\]]+)\]\((https?:\/\/[^\s)]+)\)/g, "$1").slice(0, 80);
}

function ensurePdfFilename(filename: string): string {
  const normalized = filename.trim() || "assistant-reply.pdf";
  return /\.pdf$/i.test(normalized) ? normalized : `${normalized}.pdf`;
}

function isAbortError(error: unknown): boolean {
  return error instanceof DOMException && error.name === "AbortError";
}

async function choosePdfSaveHandle(filename: string): Promise<PdfFileHandle | null | "cancelled"> {
  const picker = (window as WindowWithPdfSavePicker).showSaveFilePicker;
  if (!picker) {
    return null;
  }

  try {
    return await picker({
      suggestedName: ensurePdfFilename(filename),
      types: [
        {
          description: "PDF",
          accept: {
            "application/pdf": [".pdf"],
          },
        },
      ],
    });
  } catch (error) {
    if (isAbortError(error)) {
      return "cancelled";
    }
    throw error;
  }
}

async function saveBlobToFileHandle(handle: PdfFileHandle, blob: Blob): Promise<void> {
  const writable = await handle.createWritable();
  try {
    await writable.write(blob);
  } finally {
    await writable.close();
  }
}

function downloadBlobAs(blob: Blob, filename: string): void {
  const url = URL.createObjectURL(blob);
  const anchor = document.createElement("a");
  anchor.href = url;
  anchor.download = filename;
  anchor.style.display = "none";
  document.body.appendChild(anchor);
  anchor.click();
  document.body.removeChild(anchor);
  window.setTimeout(() => URL.revokeObjectURL(url), 1000);
}

function downloadBlob(blob: Blob, filename: string): void {
  downloadBlobAs(blob, ensurePdfFilename(filename));
}

function SendIcon(): JSX.Element {
  return (
    <svg viewBox="0 0 24 24" aria-hidden="true">
      <path d="M4 12L20 4L16 20L12 14L4 12Z" />
      <path d="M12 14L20 4" />
    </svg>
  );
}

function StopIcon(): JSX.Element {
  return <svg viewBox="0 0 24 24" aria-hidden="true"><rect x="6" y="6" width="12" height="12" rx="2" /></svg>;
}

function PaperclipIcon(): JSX.Element {
  return (
    <svg viewBox="0 0 24 24" aria-hidden="true">
      <path d="m19 11.5-7.1 7.1a4.5 4.5 0 0 1-6.4-6.4l7-7a3 3 0 0 1 4.2 4.2l-7 7a1.5 1.5 0 0 1-2.1-2.1l6-6" />
    </svg>
  );
}

function ImageIcon(): JSX.Element {
  return (
    <svg viewBox="0 0 24 24" aria-hidden="true">
      <rect x="4" y="5" width="16" height="14" rx="2.5" />
      <path d="M7 15L10 12L12.4 14.4L14.5 12L18 15.5" />
      <path d="M8.5 8.5H8.51" />
    </svg>
  );
}

function MicIcon(): JSX.Element {
  return (
    <svg viewBox="0 0 24 24" aria-hidden="true">
      <rect x="9" y="4" width="6" height="10" rx="3" />
      <path d="M6 11a6 6 0 0 0 12 0m-6 6v3m-3 0h6" />
    </svg>
  );
}

function PhoneIcon(): JSX.Element {
  return (
    <svg viewBox="0 0 24 24" aria-hidden="true">
      <path d="M13.7 15.3a12 12 0 0 1-5-5l1.7-1.7a1 1 0 0 0 .2-1.1L9.1 4.6A1 1 0 0 0 8.2 4H5.5A1.5 1.5 0 0 0 4 5.6 16 16 0 0 0 18.4 20a1.5 1.5 0 0 0 1.6-1.5v-2.7a1 1 0 0 0-.6-.9l-2.9-1.5a1 1 0 0 0-1.1.2l-1.7 1.7Z" />
    </svg>
  );
}

const EMPTY_MESSAGES: UiMessage[] = [];
const EMPTY_ATTACHMENTS: ComposerAttachment[] = [];
const EMPTY_CITATIONS: CitationSource[] = [];
const EMPTY_FOLLOWUPS: FollowupQuestion[] = [];
const DEFAULT_CHAT_AGENT = "loop_agent";

function agentPreferenceKey(userId: string, session: string): string {
  return `tasi:chat-agent:${JSON.stringify([userId, session])}`;
}

function useSessionValue<T>(session: string, initial: T) {
  const [values, setValues] = useState(() => new Map<string, T>());
  const setForSession = useCallback((id: string, update: SetStateAction<T>) => {
    setValues(previous => {
      const current = previous.get(id) ?? initial;
      const next = typeof update === "function" ? (update as (value: T) => T)(current) : update;
      if (Object.is(current, next)) return previous;
      const changed = new Map(previous);
      if (Object.is(initial, next)) changed.delete(id);
      else changed.set(id, next);
      return changed;
    });
  }, [initial]);
  const setValue = useCallback((update: SetStateAction<T>) => setForSession(session, update), [session, setForSession]);
  return [values.get(session) ?? initial, setValue, setForSession] as const;
}

export default function ChatPage({ api, userId, active = true, openedSession, openAgent, projects, tr }: ChatPageProps): JSX.Element {
  const [generatedFilesPanel, setGeneratedFilesPanel] = useState<{ scope: string; file?: GeneratedFile }>();
  const [attachmentPreview, setAttachmentPreview] = useState<{ scope: string; file: PreviewFile }>();
  const [agentConfigs, setAgentConfigs] = useState<Record<string, Record<string, unknown>>>({});
  const [availability, setAvailability] = useState<ChatAvailability>();
  const [agentsLoaded, setAgentsLoaded] = useState(false);
  const [chatLanguage, setChatLanguage] = useState<"Chinese" | "English" | "Cantonese" | "Auto">("Auto");
  const [ragTopK, setRagTopK] = useState(3);
  const [ragRetrievalType, setRagRetrievalType] = useState("rt_hybrid");
  const [ragRetrievalThreshold, setRagRetrievalThreshold] = useState(0.1);

  const [selectedSession, setSelectedSession] = useState(() => {
    try { return window.sessionStorage.getItem(`tasi:chat-session:${userId}`) || createSessionUuid(); }
    catch { return createSessionUuid(); }
  });
  const [extraSessions, setExtraSessions] = useState<string[]>([]);
  const [sessionProject, setSessionProject] = useState<{ session: string; projectId: string | null }>();
  const [projectSaving, setProjectSaving] = useState(false);
  const [newSessionProject, setNewSessionProject] = useState<string>();
  const [newSessionBusy, setNewSessionBusy] = useState(false);
  const [newSessionError, setNewSessionError] = useState("");
  const currentProject = sessionProject?.session === selectedSession
    ? projects.find((item) => item.id === sessionProject.projectId) : undefined;

  useEffect(() => {
    if (!active || projectSaving) return;
    let live = true;
    void api.getSessionProject(selectedSession).then(({ project_id }) => {
      if (live) setSessionProject({ session: selectedSession, projectId: project_id });
    }).catch(() => {
      if (live) setSessionProject((previous) => previous?.session === selectedSession
        ? previous : { session: selectedSession, projectId: null });
    });
    return () => { live = false; };
  }, [active, api, projectSaving, selectedSession, userId]);

  const [records, setRecords] = useState<HistoryRecord[]>([]);
  const [optimisticMessages, setOptimisticMessages] = useSessionValue(selectedSession, EMPTY_MESSAGES);
  const [prompt, setPrompt] = useSessionValue(selectedSession, "");
  const [pendingAttachments, setPendingAttachments] = useSessionValue(selectedSession, EMPTY_ATTACHMENTS);
  const hasPendingAttachments = pendingAttachments.length > 0;
  const preferenceKey = agentPreferenceKey(userId, selectedSession);
  const storedAgent = useMemo(() => {
    try { return window.sessionStorage.getItem(preferenceKey) || DEFAULT_CHAT_AGENT; }
    catch { return DEFAULT_CHAT_AGENT; }
  }, [preferenceKey]);
  const [chosenAgent, , setAgentForSession] = useSessionValue<string | undefined>(preferenceKey, undefined);
  const saveAgentSelection = useCallback((session: string, agent: string) => {
    const key = agentPreferenceKey(userId, session);
    setAgentForSession(key, agent);
    try { window.sessionStorage.setItem(key, agent); } catch { /* Selection is still kept for this page. */ }
  }, [setAgentForSession, userId]);
  const preferredAgent = chosenAgent ?? storedAgent;
  const hasPreferredAgent = Object.prototype.hasOwnProperty.call(agentConfigs, preferredAgent);
  const sessionAgent = !agentsLoaded || preferredAgent === AUTO_AGENT || hasPreferredAgent ? preferredAgent
    : Object.prototype.hasOwnProperty.call(agentConfigs, DEFAULT_CHAT_AGENT) ? DEFAULT_CHAT_AGENT : AUTO_AGENT;
  const { agent: selectedAgent, text: promptText, end: mentionEnd } = readAgentMention(prompt, sessionAgent);
  const [sendRestriction, setSendRestriction] = useSessionValue<ToolRestriction | undefined>(selectedSession, undefined);

  const [voiceResponse, setVoiceResponse] = useState(false);
  const [streamingReply, setStreamingReply] = useSessionValue(selectedSession, emptyReply);
  const { content: streamingAssistant, reasoning: streamingReasoning, events: streamingToolEvents } = streamingReply;
  const [streamingCitations, setStreamingCitations] = useSessionValue(selectedSession, EMPTY_CITATIONS);
  const [streamingCitationStatus, setStreamingCitationStatus] = useSessionValue<CitationStatus | undefined>(selectedSession, undefined);
  const [streamingFollowupQuestions, setStreamingFollowupQuestions] = useSessionValue(selectedSession, EMPTY_FOLLOWUPS);

  const [isSending, setIsSending] = useSessionValue(selectedSession, false);
  const [recoveredRun, setRecoveredRun] = useSessionValue<RecoveredRun | undefined>(selectedSession, undefined);
  const [backgroundBusy, setBackgroundBusy] = useSessionValue(selectedSession, false);
  const [isStopping, setIsStopping] = useSessionValue(selectedSession, false);
  const [isAddingFollowup, setIsAddingFollowup] = useSessionValue(selectedSession, false);
  const [isAudioPlaying, setIsAudioPlaying] = useState(false);
  const [isUploadingAttachment, setIsUploadingAttachment] = useSessionValue(selectedSession, false);
  const [historyLoading, setHistoryLoading] = useState(true);
  const [error, setError] = useSessionValue(selectedSession, "");
  const [, setNotice] = useSessionValue(selectedSession, "");
  const [copiedMessageId, setCopiedMessageId] = useState("");
  const [exportingMessageId, setExportingMessageId] = useState("");
  const [isRecording, setIsRecording] = useState(false);
  const recorderRef = useRef<MicCaptureContext | null>(null);
  const [voiceBlob, setVoiceBlob] = useSessionValue<Blob | null>(selectedSession, null);
  const [voiceReadySeconds, setVoiceReadySeconds] = useSessionValue(selectedSession, 0);

  const [callActive, setCallActive] = useState(false);
  const [callConnecting, setCallConnecting] = useState(false);
  const [biStatus, setBiStatus] = useState("Ready");
  const [biMessages, setBiMessages] = useState<UiMessage[]>([]);
  const [callPrompt, setCallPrompt] = useState("");
  const [useEmotion, setUseEmotion] = useState(false);

  const wsRef = useRef<WebSocket | null>(null);
  const callAgentRef = useRef(AUTO_AGENT);
  const realtimeMicRef = useRef<RealtimeMicContext | null>(null);
  const playerRef = useRef<PcmPlayer>(new PcmPlayer());
  const sessionRequests = useRef(new Map<string, { controller: AbortController; previousUserMessages: number }>());
  const followupRequests = useRef(new Map<string, { draft: string; id: string; sending: boolean }>());
  const activeAudioRef = useRef<HTMLAudioElement | null>(null);
  const activeAudioUrlRef = useRef("");
  const audioPlayingTimerRef = useRef<number | null>(null);
  const messagesPaneRef = useRef<HTMLElement | null>(null);
  const followLatest = useRef(true);
  const historyLoadSeqRef = useRef(0);
  const selectedSessionRef = useRef(selectedSession);
  const openedSessionIdRef = useRef("");
  const handledAgentOpenRef = useRef<number>();
  const agentLoadSeqRef = useRef(0);
  const agentConfigsRef = useRef<Record<string, Record<string, unknown>>>({});
  const documentInputRef = useRef<HTMLInputElement | null>(null);
  const imageInputRef = useRef<HTMLInputElement | null>(null);
  const promptTextareaRef = useRef<HTMLTextAreaElement | null>(null);
  const voicePressActiveRef = useRef(false);
  const activeUserIdRef = useRef(userId);
  const biCurrentAssistantRef = useRef(emptyReply);
  const biFinalLoggedRef = useRef(true);
  const biAssistantMsgIdRef = useRef<string | null>(null);

  const historyMessages = useMemo(() => toUiMessages(records), [records]);
  const replay = isSending ? undefined : recoveredRun;
  const replayCreated = replay?.created;
  const replayStart = replay?.historyStartedAt;
  const replayHistory = useMemo(() => {
    if (replayCreated === undefined) return undefined;
    const index = recoveredHistoryIndex(records, replayStart, replayCreated);
    return { previous: toUiMessages(records.slice(0, index)), current: toUiMessages(records.slice(index)) };
  }, [records, replayCreated, replayStart]);
  const visibleMessages = useMemo(() => {
    if (callActive) return [...historyMessages, ...biMessages];
    if (replay && replayHistory) {
      return [...replayHistory.previous, ...mergeRecoveredTurns(replayHistory.current, replay)];
    }
    const pending = sessionRequests.current.get(selectedSession);
    const savedUsers = historyMessages.filter(message => message.role === "user");
    const saved = pending && savedUsers.length > pending.previousUserMessages ? savedUsers.at(-1) : undefined;
    return [...historyMessages, ...optimisticMessages.filter(message =>
      !saved || message.role !== "user" || message.content !== saved.content)];
  }, [biMessages, callActive, historyMessages, isSending, optimisticMessages, selectedSession, replay, replayHistory]);
  const runBusy = isSending || backgroundBusy || isAudioPlaying || isStopping;
  const canAppendToRun = isSending || backgroundBusy;
  const requestAgent = canAppendToRun && !mentionEnd ? AUTO_AGENT : selectedAgent;
  const attachmentUnavailable = runBusy || callActive || isRecording;

  useEffect(() => {
    try { window.sessionStorage.setItem(`tasi:chat-session:${userId}`, selectedSession); } catch { /* Storage may be unavailable. */ }
  }, [userId, selectedSession]);

  useEffect(() => {
    setGeneratedFilesPanel(undefined);
  }, [active, selectedSession, userId]);

  useEffect(() => {
    const requests = sessionRequests.current;
    const followups = followupRequests.current;
    return () => {
      for (const { controller } of requests.values()) controller.abort();
      requests.clear();
      followups.clear();
    };
  }, [userId]);
  const showWaitingIndicator = isSending && !streamingAssistant.trim() && !streamingReasoning.trim() && streamingToolEvents.length === 0;
  const hasStreamingAssistantBubble =
    isSending || Boolean(streamingAssistant.trim()) || Boolean(streamingReasoning.trim()) || streamingToolEvents.length > 0;
  const selectedAgentConfig = agentConfigs[selectedAgent] || {};
  const selectedAgentClass = String(selectedAgentConfig.agent_class || "");
  const isLiveAgent = selectedAgentClass === "LiveAgent";
  const previousAgent = useMemo(() => historyAgentName(records), [records]);
  const showLiveAgent = isLiveAgent ||
    agentClassOf(agentConfigs[resolveHistoryAgent(previousAgent, agentConfigs)]) === "LiveAgent";
  const restricted = availability && availability.tool_status !== "ready";
  const blocked = chatRestriction(availability, requestAgent);
  const qaAgent = useMemo(() => preferredQaAgent(availability, agentConfigs, previousAgent),
    [availability, agentConfigs, previousAgent]);
  const agentOptions = useMemo(() => Object.keys(agentConfigs).sort()
    .map(name => ({ name, description: String(agentConfigs[name].description || "") })), [agentConfigs]);
  const invalidMention = selectedAgent !== AUTO_AGENT && agentsLoaded
    && !Object.prototype.hasOwnProperty.call(agentConfigs, selectedAgent);
  const agentPickerValue = callActive || callConnecting ? callAgentRef.current : invalidMention ? sessionAgent : selectedAgent;
  const sendingDisabled = !!blocked || (!!restricted && historyLoading)
    || (requestAgent !== AUTO_AGENT && !agentsLoaded) || invalidMention;
  const restriction = blocked || sendRestriction;
  const restrictionHint = restriction && toolRestrictionMessage(restriction, tr, qaAgent !== selectedAgent ? qaAgent : undefined);
  const conversationTrace = useMemo(() => [
    ...visibleMessages.flatMap((message) => message.toolEvents || []),
    ...streamingToolEvents,
  ].filter((event) => !isReasoningDataType(event.dataType)), [visibleMessages, streamingToolEvents]);
  const isRagAgent = selectedAgentClass === "RAGAgent";
  const ragSessionAgentArgs = useMemo<Record<string, unknown>>(
    () =>
      isRagAgent
        ? {
            top_k: Math.floor(clampNumber(ragTopK, 3, 1, 20)),
            retrieval_type: ragRetrievalType,
            retrieval_threshold: clampNumber(ragRetrievalThreshold, 0.1, 0, 1),
          }
        : {},
    [isRagAgent, ragRetrievalThreshold, ragRetrievalType, ragTopK],
  );

  const startBlankSession = useCallback((sessionListMode: "append" | "replace" = "append", sessionId = createSessionUuid(), agent?: string): string => {
    historyLoadSeqRef.current += 1;
    openedSessionIdRef.current = "";
    selectedSessionRef.current = sessionId;
    setExtraSessions((prev) => (sessionListMode === "replace" ? [sessionId] : prev.includes(sessionId) ? prev : [...prev, sessionId]));
    setSelectedSession(sessionId);
    setRecords([]);
    setHistoryLoading(false);
    setBiMessages([]);
    if (agent) saveAgentSelection(sessionId, agent);
    setCallPrompt("");
    return sessionId;
  }, [saveAgentSelection]);

  const refreshAgents = useCallback(async () => {
    const seq = ++agentLoadSeqRef.current;
    try {
      const result = await api.getAgents(userId);
      if (seq !== agentLoadSeqRef.current || userId !== activeUserIdRef.current) return;
      if (!isApiSuccess(result)) {
        throw new Error(result.result_message || "Failed to load agents");
      }
      const visibleAgents = Object.fromEntries(
        Object.entries(result.agents || {}).filter(([name, config]) => name.toLowerCase() !== AUTO_AGENT && !isHiddenChatAgent(config)),
      );
      agentConfigsRef.current = visibleAgents;
      setAgentConfigs(visibleAgents);
      setAvailability(result.chat_availability);
      setAgentsLoaded(true);
    } catch {
      if (seq !== agentLoadSeqRef.current || userId !== activeUserIdRef.current) return;
      const hasAgents = Object.keys(agentConfigsRef.current).length > 0;
      if (hasAgents) return;
      setAgentsLoaded(true);
    }
  }, [api, userId]);

  const refreshSessions = useCallback(async () => {
    try {
      const result = await api.getHistorySessions(userId);
      if (selectedSessionRef.current !== selectedSession || activeUserIdRef.current !== userId) return;
      const backendSessions = isApiSuccess(result) ? result.sessions || [] : [];
      const openedSessionId = openedSessionIdRef.current.trim();
      const merged = [...new Set([openedSessionId, selectedSession, ...extraSessions, DEFAULT_SESSION, ...backendSessions])].filter(Boolean);
      setSelectedSession((prev) => {
        const nextSession = openedSessionId || (merged.includes(prev) ? prev : merged[0]);
        selectedSessionRef.current = nextSession;
        return nextSession;
      });
    } catch {
      if (selectedSessionRef.current !== selectedSession || activeUserIdRef.current !== userId) return;
      const openedSessionId = openedSessionIdRef.current.trim();
      const merged = [...new Set([openedSessionId, selectedSession, ...extraSessions, DEFAULT_SESSION])].filter(Boolean);
      setSelectedSession((prev) => {
        const nextSession = openedSessionId || (merged.includes(prev) ? prev : merged[0]);
        selectedSessionRef.current = nextSession;
        return nextSession;
      });
    }
  }, [api, extraSessions, selectedSession, userId]);

  const loadHistoryForSession = useCallback(async (sessionId: string, fallbackRecords: HistoryRecord[] = []) => {
    // A previous session's voice cleanup can request history after the switch.
    // It must not invalidate the current session's pending history load.
    if (selectedSessionRef.current !== sessionId || activeUserIdRef.current !== userId) return false;
    const loadSeq = historyLoadSeqRef.current + 1;
    historyLoadSeqRef.current = loadSeq;
    setHistoryLoading(true);
    try {
      const result = await api.getHistory(userId, sessionId, 0);
      if (historyLoadSeqRef.current !== loadSeq) {
        return false;
      }
      if (selectedSessionRef.current !== sessionId) {
        return false;
      }
      if (!isApiSuccess(result)) {
        throw new Error(result.result_message || "Failed to load history");
      }
      const nextRecords = result.records || [];
      const shouldUseFallback = shouldUseAssistantFallback(nextRecords, fallbackRecords);
      setRecords(shouldUseFallback ? fallbackRecords : nextRecords.length > 0 || fallbackRecords.length === 0 ? nextRecords : fallbackRecords);
      return true;
    } catch {
      if (historyLoadSeqRef.current !== loadSeq) {
        return false;
      }
      if (selectedSessionRef.current !== sessionId) {
        return false;
      }
      // An automatic refresh must not erase messages that are already visible.
      if (fallbackRecords.length) setRecords(fallbackRecords);
      return false;
    } finally {
      if (historyLoadSeqRef.current === loadSeq && selectedSessionRef.current === sessionId) {
        setHistoryLoading(false);
      }
    }
  }, [api, userId]);

  const refreshHistory = useCallback(() => loadHistoryForSession(selectedSession), [loadHistoryForSession, selectedSession]);

  useEffect(() => {
    if (!active) {
      return;
    }
    void refreshAgents();
    const intervalId = window.setInterval(() => {
      void refreshAgents();
    }, CHAT_AGENT_REFRESH_INTERVAL_MS);
    const handleVisibilityChange = (): void => {
      if (!document.hidden) {
        void refreshAgents();
      }
    };
    window.addEventListener("focus", refreshAgents);
    document.addEventListener("visibilitychange", handleVisibilityChange);
    return () => {
      window.clearInterval(intervalId);
      window.removeEventListener("focus", refreshAgents);
      document.removeEventListener("visibilitychange", handleVisibilityChange);
    };
  }, [active, refreshAgents]);

  useEffect(() => {
    void refreshSessions();
  }, [refreshSessions]);

  useEffect(() => {
    let disposed = false;
    let retry: ReturnType<typeof setTimeout>;
    const load = async (): Promise<void> => {
      if (!await refreshHistory() && !disposed && selectedSessionRef.current === selectedSession) {
        retry = setTimeout(() => void load(), 5000);
      }
    };
    void load();
    return () => { disposed = true; clearTimeout(retry); };
  }, [refreshHistory, selectedSession]);

  useEffect(() => {
    selectedSessionRef.current = selectedSession;
  }, [selectedSession]);

  useEffect(() => {
    if (!isRagAgent) {
      return;
    }
    const retrievalConfig = recordOf(selectedAgentConfig.retrieval);
    setRagTopK(
      Math.floor(
        clampNumber(numberFromConfig(selectedAgentConfig.top_k ?? retrievalConfig.top_k, 3), 3, 1, 20),
      ),
    );
    setRagRetrievalType(
      String(
        selectedAgentConfig.retrieval_type ??
          retrievalConfig.retrieval_type ??
          retrievalConfig.type ??
          "rt_hybrid",
      ),
    );
    setRagRetrievalThreshold(
      clampNumber(
        numberFromConfig(
          selectedAgentConfig.retrieval_threshold ?? retrievalConfig.retrieval_threshold ?? retrievalConfig.threshold,
          0.1,
        ),
        0.1,
        0,
        1,
      ),
    );
  }, [isRagAgent, selectedAgentConfig]);

  useEffect(() => {
    if (activeUserIdRef.current === userId) {
      return;
    }
    activeUserIdRef.current = userId;
    setAgentsLoaded(false);
    setAvailability(undefined);
    agentConfigsRef.current = {};
    setAgentConfigs({});
    startBlankSession("replace");
  }, [startBlankSession, userId]);

  useEffect(() => {
    followLatest.current = true;
    const pane = messagesPaneRef.current;
    if (pane) pane.scrollTop = pane.scrollHeight;
  }, [selectedSession, userId]);

  useEffect(() => {
    const pane = messagesPaneRef.current;
    if (active && pane && followLatest.current) pane.scrollTop = pane.scrollHeight;
  }, [active, isSending, streamingAssistant, streamingReasoning, streamingToolEvents, visibleMessages]);

  useEffect(() => {
    if (!copiedMessageId) {
      return;
    }
    const timeoutId = window.setTimeout(() => setCopiedMessageId(""), 1600);
    return () => window.clearTimeout(timeoutId);
  }, [copiedMessageId]);

  useEffect(() => {
    const sessionId = openedSession?.id.trim();
    if (!sessionId) {
      return;
    }
    if (openedSession?.fresh) {
      startBlankSession("append", sessionId);
      return;
    }
    const snapshotRecords = openedSession?.records || [];
    openedSessionIdRef.current = sessionId;
    selectedSessionRef.current = sessionId;
    setExtraSessions((prev) => (prev.includes(sessionId) ? prev : [...prev, sessionId]));
    setSelectedSession(sessionId);
    setRecords(snapshotRecords);
    setBiMessages([]);
    void loadHistoryForSession(sessionId, snapshotRecords);
  }, [loadHistoryForSession, openedSession, startBlankSession]);

  const stopOneShotRecorder = useCallback(async (): Promise<Blob | null> => {
    const ctx = recorderRef.current;
    if (!ctx) {
      return null;
    }
    recorderRef.current = null;

    ctx.processor.disconnect();
    ctx.source.disconnect();
    ctx.stream.getTracks().forEach((track) => track.stop());
    await ctx.context.close();

    const chunkBytes = ctx.chunks.map((item) => int16ToBytes(item));
    const pcm = concatBytes(chunkBytes);
    if (pcm.length <= 0) {
      setVoiceBlob(null);
      setVoiceReadySeconds(0);
      setIsRecording(false);
      return null;
    }
    const wav = pcm16ToWavBlob(pcm);
    const seconds = Math.max(1, Math.round(pcm.length / 2 / 16000));
    setVoiceBlob(wav);
    setVoiceReadySeconds(seconds);
    setIsRecording(false);
    return wav;
  }, [setVoiceBlob, setVoiceReadySeconds]);

  const openDocumentPicker = useCallback(() => {
    if (attachmentUnavailable) {
      return;
    }
    if (documentInputRef.current) {
      documentInputRef.current.value = "";
      documentInputRef.current.click();
    }
  }, [attachmentUnavailable]);

  const openImagePicker = useCallback(() => {
    if (attachmentUnavailable) {
      return;
    }
    if (imageInputRef.current) {
      imageInputRef.current.value = "";
      imageInputRef.current.click();
    }
  }, [attachmentUnavailable]);

  const addDraftAttachments = (files: File[]): void => {
    if (!files.length || attachmentUnavailable) return;
    if (pendingAttachments.length + files.length > 64) {
      setError(tr("You can send up to 64 attachments at a time.", "一次最多发送 64 个附件。"));
      return;
    }
    setError("");
    const additions: ComposerAttachment[] = files.map(file => ({
      id: uuid(), file, kind: isImageFile(file) ? "image" : "document",
    }));
    setPendingAttachments(previous => [...previous, ...additions]);
  };

  const pasteChatImages = (event: ClipboardEvent<HTMLTextAreaElement>): void => {
    const images = clipboardImages(event.clipboardData, tr("screenshot", "截图"));
    if (!images.length) return;
    if (!event.clipboardData.getData("text/plain")) event.preventDefault();
    if (attachmentUnavailable) {
      setError(tr("Wait for the current reply or upload to finish before adding an image.", "请等当前回复或上传完成后再添加图片。"));
      return;
    }
    addDraftAttachments(images);
  };

  const startOneShotRecorder = useCallback(async () => {
    setError("");
    setNotice("");
    if (isRecording || isSending || isUploadingAttachment) {
      return;
    }
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true, video: false });
      if (!voicePressActiveRef.current || selectedSessionRef.current !== selectedSession) {
        stream.getTracks().forEach((track) => track.stop());
        return;
      }

      const context = new AudioContext();
      if (context.state === "suspended") {
        await context.resume();
      }
      const source = context.createMediaStreamSource(stream);
      const processor = context.createScriptProcessor(4096, 1, 1);

      const chunks: Int16Array[] = [];
      processor.onaudioprocess = (event: AudioProcessingEvent) => {
        const input = event.inputBuffer.getChannelData(0);
        const output = event.outputBuffer.getChannelData(0);
        output.fill(0);
        const sampled = downsampleTo16k(input, context.sampleRate);
        chunks.push(sampled);
      };

      source.connect(processor);
      processor.connect(context.destination);

      if (!voicePressActiveRef.current || selectedSessionRef.current !== selectedSession) {
        processor.disconnect();
        source.disconnect();
        stream.getTracks().forEach((track) => track.stop());
        await context.close();
        return;
      }

      const audioTrack = stream.getAudioTracks()[0];
      const settings = audioTrack?.getSettings?.() || {};
      setNotice(
        `麦克风已开始: ${settings.sampleRate ? `${settings.sampleRate}Hz` : "unknown Hz"}, ${audioTrack?.readyState || "unknown"}, enabled=${audioTrack?.enabled !== false}`,
      );
      recorderRef.current = { stream, context, source, processor, chunks };
      setVoiceBlob(null);
      setVoiceReadySeconds(0);
      setIsRecording(true);
    } catch (e) {
      voicePressActiveRef.current = false;
      setError(tr("Cannot access the microphone. Check your browser permissions.", "无法使用麦克风，请检查浏览器权限。"));
    }
  }, [isRecording, isSending, isUploadingAttachment, selectedSession, setError, setNotice, setVoiceBlob, setVoiceReadySeconds, tr]);

  const clearAudioPlayingTimer = useCallback(() => {
    if (audioPlayingTimerRef.current !== null) {
      window.clearTimeout(audioPlayingTimerRef.current);
      audioPlayingTimerRef.current = null;
    }
  }, []);

  const stopActiveAudioPlayback = useCallback(() => {
    clearAudioPlayingTimer();
    playerRef.current.stop();
    const audio = activeAudioRef.current;
    if (audio) {
      activeAudioRef.current = null;
      try {
        audio.pause();
        audio.currentTime = 0;
        audio.src = "";
      } catch {
        // Ignore browser audio teardown errors.
      }
    }
    if (activeAudioUrlRef.current) {
      URL.revokeObjectURL(activeAudioUrlRef.current);
      activeAudioUrlRef.current = "";
    }
    setIsAudioPlaying(false);
  }, [clearAudioPlayingTimer]);

  const enqueueStreamingPcmAudio = useCallback(
    (pcmBytes: Uint8Array): boolean => {
      if (!pcmBytes.length) {
        return false;
      }
      const remainingSeconds = playerRef.current.enqueuePcm16(pcmBytes, 16000);
      if (remainingSeconds > 0) {
        clearAudioPlayingTimer();
        setIsAudioPlaying(true);
        return true;
      }
      return false;
    },
    [clearAudioPlayingTimer],
  );

  const scheduleStreamingAudioEnd = useCallback(() => {
    clearAudioPlayingTimer();
    const remainingMs = Math.ceil(playerRef.current.getRemainingSeconds() * 1000);
    if (remainingMs <= 0) {
      setIsAudioPlaying(false);
      return;
    }
    audioPlayingTimerRef.current = window.setTimeout(() => {
      audioPlayingTimerRef.current = null;
      setIsAudioPlaying(false);
    }, remainingMs + 250);
  }, [clearAudioPlayingTimer]);

  const stopCurrentResponse = useCallback(async () => {
    if (!runBusy || isStopping) {
      return;
    }
    setIsStopping(true);
    setError("");
    setNotice("");
    const cancellation = api.cancelActiveRun(userId, selectedSession);
    sessionRequests.current.get(selectedSession)?.controller.abort();
    stopActiveAudioPlayback();
    try {
      await Promise.all([cancellation, stopOneShotRecorder()]);
    } catch (err) {
      setError(chatActionError(err, tr,
        tr("Could not confirm that the task stopped. Check its status.", "未能确认任务是否已停止，请检查任务状态。")));
    } finally {
      setIsStopping(false);
    }
  }, [api, userId, selectedSession, isStopping, runBusy, setIsStopping, setError, setNotice, stopActiveAudioPlayback, stopOneShotRecorder, tr]);

  const appendToCurrentRun = useCallback(async () => {
    if (!canAppendToRun || !promptText || sendingDisabled || isStopping || isUploadingAttachment || hasPendingAttachments) return;
    const previous = followupRequests.current.get(selectedSession);
    if (previous?.sending) return;
    const submission = { draft: prompt, id: previous?.draft === prompt ? previous.id : uuid(), sending: true };
    followupRequests.current.set(selectedSession, submission);
    setError("");
    setIsAddingFollowup(true);
    try {
      await api.addRunMessage(userId, selectedSession, promptText, requestAgent, submission.id);
      setPrompt(draft => draft === prompt ? "" : draft);
      followupRequests.current.delete(selectedSession);
    } catch (error) {
      setError(/cannot be changed/.test(String(error))
        ? tr("Use the active agent for live input. Your draft is saved.", "追加消息由当前智能体处理，草稿已保留。")
        : /HTTP 409/.test(String(error))
        ? tr("The task is no longer accepting input. Your draft is ready to send.", "当前任务已结束，草稿已保留。")
        : chatActionError(error, tr, tr("Could not add the follow-up. Your draft is saved.", "未能追加追问，草稿已保留。")));
    } finally {
      submission.sending = false;
      setIsAddingFollowup(false);
    }
  }, [api, canAppendToRun, hasPendingAttachments, isStopping, isUploadingAttachment, prompt, promptText, requestAgent,
    selectedSession, sendingDisabled, setError, setIsAddingFollowup, setPrompt, tr, userId]);

  const selectFollowupQuestion = useCallback((question: string) => {
    const nextPrompt = question.trim();
    if (!nextPrompt) {
      return;
    }
    setPrompt(nextPrompt);
    window.setTimeout(() => {
      promptTextareaRef.current?.focus();
      const length = promptTextareaRef.current?.value.length ?? 0;
      promptTextareaRef.current?.setSelectionRange(length, length);
    }, 0);
  }, [setPrompt]);

  const sendTextMessage = useCallback(async (queueLiveTask = false) => {
    if ((!promptText && !hasPendingAttachments) || runBusy || sendingDisabled || isRecording ||
        sessionRequests.current.has(selectedSession)) {
      return;
    }
    const text = promptText || tr("Please review the attached files.", "请查看我上传的附件。");

    setSendRestriction(undefined);
    setError("");
    setNotice("");
    setIsSending(true);
    setStreamingReply(emptyReply);
    setStreamingCitations(EMPTY_CITATIONS);
    setStreamingCitationStatus(undefined);
    setStreamingFollowupQuestions(EMPTY_FOLLOWUPS);
    stopActiveAudioPlayback();
    if (!hasPendingAttachments) setPrompt("");
    const visibleSnapshot = visibleMessages;
    const optimisticUserId = uuid();
    let submissionStarted = false;
    let draftAttachments = pendingAttachments;
    let turnUserExtra: Record<string, unknown> | undefined;
    const controller = new AbortController();
    sessionRequests.current.set(selectedSession, {
      controller, previousUserMessages: historyMessages.filter(message => message.role === "user").length,
    });
    let reply = emptyReply;
    let assistantCitations: CitationSource[] = [];
    let assistantCitationStatus: CitationStatus | undefined;
    let assistantFollowupQuestions: FollowupQuestion[] = [];
    let audioChunkCount = 0;
    let turnText = text;
    let turnAgent = selectedAgent;
    const earlierTurns = uiMessagesToHistoryRecords(visibleSnapshot, userId, selectedSession, selectedAgent);
    const turnRecords = (source: string) => streamedTurnRecords({ user_id: userId, session_id: selectedSession,
      agent_name: turnAgent }, turnText, reply,
    buildAssistantExtra(assistantCitations, assistantFollowupQuestions, assistantCitationStatus), source, turnUserExtra);
    const restoreDraft = () => {
      setOptimisticMessages(previous => previous.filter(message => message.id !== optimisticUserId));
      setPrompt(current => current || prompt);
      setPendingAttachments(current => current.length ? current : draftAttachments);
    };

    try {
      const remaining = draftAttachments.filter(item => !item.docId);
      if (remaining.length) {
        setIsUploadingAttachment(true);
        const uploaded = await api.uploadDocs(userId, remaining.map(item => item.file), "", controller.signal);
        const docIds = uploaded.doc_ids ?? [];
        if (!isApiSuccess(uploaded) || docIds.length !== remaining.length || docIds.some(id => !id)) {
          throw new Error("Could not upload the attachments");
        }
        const uploadedIds = new Map(remaining.map((item, index) => [item.id, docIds[index]]));
        draftAttachments = draftAttachments.map(item => ({ ...item, docId: item.docId || uploadedIds.get(item.id) }));
        setPendingAttachments(draftAttachments);
        setIsUploadingAttachment(false);
      }
      const historyResult = await api.getHistory(userId, selectedSession, 100);
      if (!isApiSuccess(historyResult)) throw new Error("Could not load conversation");
      const history = (historyResult.records || []) as unknown as Array<Record<string, unknown>>;
      if (controller.signal.aborted) return;

      const attachments = draftAttachments.flatMap(({ file, kind, docId }) => docId ? [{
        doc_id: docId, filename: file.name, kind, size_bytes: file.size, mime_type: file.type,
      }] : []);
      turnUserExtra = attachments.length ? { attachments } : undefined;
      if (hasPendingAttachments) setPrompt(current => current === prompt ? "" : current);
      setPendingAttachments(EMPTY_ATTACHMENTS);
      setOptimisticMessages(previous => [...previous, {
        id: optimisticUserId, role: "user", content: text, extra: turnUserExtra,
      }]);
      submissionStarted = true;
      await api.streamChat(
        {
          user_id: userId,
          session_id: selectedSession,
          agent_name: selectedAgent,
          text,
          attachmentIds: attachments.map(item => item.doc_id),
          queueLiveTask,
          history,
          language: chatLanguage,
          agentArgs: ragSessionAgentArgs,
          response_type: voiceResponse ? "mixed" : "text",
        },
        (response: AppResponseMessage) => {
          if (controller.signal.aborted) {
            return;
          }
          const chunk = response.chunk_message;
          const content = String(chunk.content ?? "");
          if (!content) {
            return;
          }

          if (chunk.data_type === "followup_turn") {
            earlierTurns.push(...turnRecords("webui_fallback"));
            turnText = content;
            turnUserExtra = undefined;
            turnAgent = response.agent_name;
            reply = emptyReply;
            assistantCitations = [];
            assistantCitationStatus = undefined;
            assistantFollowupQuestions = [];
            setStreamingReply(emptyReply);
            setStreamingCitations(EMPTY_CITATIONS);
            setStreamingCitationStatus(undefined);
            setStreamingFollowupQuestions(EMPTY_FOLLOWUPS);
            setOptimisticMessages(EMPTY_MESSAGES);
            void loadHistoryForSession(selectedSession, [...earlierTurns, ...turnRecords("webui_fallback")]);
            return;
          }
          if (!isAsrChunk(response)) turnAgent = response.agent_name;

          if (chunk.data_type === "event" && content === "VOICE_REPLY_UNAVAILABLE") {
            setError(tr("The text reply is ready, but voice playback is unavailable.", "文字回复已完成，语音播报暂不可用。"));
            return;
          }

          if (chunk.chunk_type === "final_chunk" && chunk.data_type === "citations") {
            assistantCitations = mergeCitationSources(assistantCitations, parseCitationChunk(chunk.content));
            assistantCitationStatus = parseCitationStatus(chunk.content);
            setStreamingCitationStatus(assistantCitationStatus);
            setStreamingCitations(assistantCitations);
            return;
          }

          if (chunk.chunk_type === "final_chunk" && chunk.data_type === "followup_questions") {
            assistantFollowupQuestions = parseFollowupQuestionsChunk(content);
            setStreamingFollowupQuestions(assistantFollowupQuestions);
            return;
          }

          const next = appendReplyChunk(reply, response);
          if (next !== reply) {
            reply = next;
            setStreamingReply(reply);
          }

          if (chunk.chunk_type === "final_chunk" && chunk.data_type === "audio" && selectedSessionRef.current === selectedSession) {
            try {
              if (enqueueStreamingPcmAudio(base64ToBytes(content))) {
                audioChunkCount += 1;
              }
            } catch {
              // ignore invalid audio chunk
            }
          }
        },
        controller.signal,
      );

      if (audioChunkCount > 0 && selectedSessionRef.current === selectedSession) {
        scheduleStreamingAudioEnd();
      } else if (voiceResponse) {
        setNotice(tr("Text reply completed, but no voice audio was returned. Check TTS settings.", "文字回复已完成，但没有收到语音音频。请检查 TTS 配置。"));
      }

      await refreshSessions();
      await loadHistoryForSession(selectedSession, [...earlierTurns, ...turnRecords("webui_fallback")]);
      setOptimisticMessages(EMPTY_MESSAGES);
    } catch (e) {
      if (isAbortLikeError(e) || controller.signal.aborted) {
        setNotice("");
        if (!submissionStarted) return;
        await refreshSessions();
        await loadHistoryForSession(selectedSession, [...earlierTurns, ...turnRecords("webui_interrupted")]);
        setOptimisticMessages(EMPTY_MESSAGES);
      } else if (!submissionStarted || /^Error: HTTP (400|401|403|413|422|429):/.test(String(e)) && !reply.content && !reply.events.length) {
        restoreDraft();
        setError(chatActionError(e, tr, tr("Message not sent. Your draft is saved. Please try again.",
          "消息未发送，已保留草稿，请稍后重试。")));
      } else if (/^Error: HTTP 409:/.test(String(e)) && !reply.content && !reply.events.length) {
        restoreDraft();
        setError(tr("The previous run is still stopping. Your message is ready to resend.", "上一轮任务正在停止，待发送的消息已保留。"));
      } else if (draftAttachments.length && /^Error: Run stopped: Could not attach files to this conversation$/.test(String(e))) {
        draftAttachments = draftAttachments.map(item => ({ ...item, docId: undefined }));
        restoreDraft();
        setError(tr("Could not attach the files. Your draft is saved.", "附件添加失败，已保留草稿。"));
      } else {
        if (reply.content.trim() || reply.events.length) {
          setOptimisticMessages((previous) => [...previous, { id: uuid(), role: "assistant", content: reply.content, reasoningContent: reply.reasoning, toolEvents: reply.events, extra: buildAssistantExtra(assistantCitations, assistantFollowupQuestions, assistantCitationStatus) }]);
        }
        const reason = toolFailure(e);
        if (reason) {
          setSendRestriction(reason);
          if (!reply.content.trim() && !reply.events.length) {
            restoreDraft();
          }
        } else setError(sendFailureMessage(e, tr));
      }
    } finally {
      if (sessionRequests.current.get(selectedSession)?.controller !== controller) return;
      sessionRequests.current.delete(selectedSession);
      setIsSending(false);
      setIsUploadingAttachment(false);
      setStreamingReply(emptyReply);
      setStreamingCitations(EMPTY_CITATIONS);
      setStreamingCitationStatus(undefined);
      setStreamingFollowupQuestions(EMPTY_FOLLOWUPS);
    }
  }, [api, chatLanguage, enqueueStreamingPcmAudio, hasPendingAttachments, historyMessages, isRecording, loadHistoryForSession,
    pendingAttachments, prompt, promptText, ragSessionAgentArgs,
    refreshSessions, runBusy, scheduleStreamingAudioEnd, selectedAgent, selectedSession, sendingDisabled, setError, setIsSending,
    setIsUploadingAttachment, setNotice, setOptimisticMessages, setPendingAttachments, setPrompt, setSendRestriction, setStreamingCitationStatus, setStreamingCitations,
    setStreamingFollowupQuestions, setStreamingReply, stopActiveAudioPlayback, tr, userId, visibleMessages, voiceResponse]);

  const sendVoiceBlobMessage = useCallback(async (blob: Blob) => {
    if (!blob || runBusy || sendingDisabled || sessionRequests.current.has(selectedSession)) {
      return;
    }

    setSendRestriction(undefined);
    setError("");
    setNotice("");
    setIsSending(true);
    setStreamingReply(emptyReply);
    setStreamingCitations(EMPTY_CITATIONS);
    setStreamingCitationStatus(undefined);
    setStreamingFollowupQuestions(EMPTY_FOLLOWUPS);
    stopActiveAudioPlayback();
    const visibleSnapshot = visibleMessages;
    const controller = new AbortController();
    sessionRequests.current.set(selectedSession, {
      controller, previousUserMessages: historyMessages.filter(message => message.role === "user").length,
    });
    let asrText = "";
    let asrMessageId = "";
    let reply = emptyReply;
    let assistantCitations: CitationSource[] = [];
    let assistantCitationStatus: CitationStatus | undefined;
    let assistantFollowupQuestions: FollowupQuestion[] = [];
    let audioChunkCount = 0;
    let followupText = "";
    let turnAgent = selectedAgent;
    const earlierTurns = uiMessagesToHistoryRecords(visibleSnapshot, userId, selectedSession, selectedAgent);
    const turnRecords = (source: string) => streamedTurnRecords({ user_id: userId, session_id: selectedSession,
      agent_name: turnAgent }, followupText || asrText, reply,
    buildAssistantExtra(assistantCitations, assistantFollowupQuestions, assistantCitationStatus), source);

    try {
      const raw = await blobToAsrPcmBytes(blob);
      const audioB64 = bytesToBase64(raw);
      const historyResult = await api.getHistory(userId, selectedSession, 100);
      const history = (historyResult.records || []) as unknown as Array<Record<string, unknown>>;

      await api.streamChat(
        {
          user_id: userId,
          session_id: selectedSession,
          agent_name: selectedAgent,
          audio: audioB64,
          history,
          language: chatLanguage,
          agentArgs: ragSessionAgentArgs,
          response_type: voiceResponse ? "mixed" : "text",
        },
        (response: AppResponseMessage) => {
          if (controller.signal.aborted) {
            return;
          }
          const chunk = response.chunk_message;
          const content = String(chunk.content ?? "");
          if (!content) {
            return;
          }

          if (chunk.data_type === "followup_turn") {
            earlierTurns.push(...turnRecords("webui_fallback"));
            followupText = content;
            turnAgent = response.agent_name;
            reply = emptyReply;
            assistantCitations = [];
            assistantCitationStatus = undefined;
            assistantFollowupQuestions = [];
            setStreamingReply(emptyReply);
            setStreamingCitations(EMPTY_CITATIONS);
            setStreamingCitationStatus(undefined);
            setStreamingFollowupQuestions(EMPTY_FOLLOWUPS);
            setOptimisticMessages(EMPTY_MESSAGES);
            void loadHistoryForSession(selectedSession, [...earlierTurns, ...turnRecords("webui_fallback")]);
            return;
          }
          if (!isAsrChunk(response)) turnAgent = response.agent_name;

          if (chunk.data_type === "event" && content === "VOICE_REPLY_UNAVAILABLE") {
            setError(tr("The text reply is ready, but voice playback is unavailable.", "文字回复已完成，语音播报暂不可用。"));
            return;
          }

          if (chunk.chunk_type === "final_chunk" && chunk.data_type === "citations") {
            assistantCitations = mergeCitationSources(assistantCitations, parseCitationChunk(chunk.content));
            assistantCitationStatus = parseCitationStatus(chunk.content);
            setStreamingCitationStatus(assistantCitationStatus);
            setStreamingCitations(assistantCitations);
            return;
          }

          if (chunk.chunk_type === "final_chunk" && chunk.data_type === "followup_questions") {
            assistantFollowupQuestions = parseFollowupQuestionsChunk(content);
            setStreamingFollowupQuestions(assistantFollowupQuestions);
            return;
          }

          if (isAsrChunk(response) && chunk.data_type === "text") {
            const nextAsrText = content.trim();
            if (!nextAsrText) {
              return;
            }
            asrText = nextAsrText;
            if (!asrMessageId) {
              asrMessageId = uuid();
              setOptimisticMessages((prev) => [...prev, { id: asrMessageId, role: "user", content: nextAsrText }]);
            } else {
              setOptimisticMessages((prev) => prev.map((message) => (message.id === asrMessageId ? { ...message, content: nextAsrText } : message)));
            }
            return;
          }

          const next = appendReplyChunk(reply, response);
          if (next !== reply) {
            reply = next;
            setStreamingReply(reply);
          }

          if (chunk.chunk_type === "final_chunk" && chunk.data_type === "audio" && selectedSessionRef.current === selectedSession) {
            try {
              if (enqueueStreamingPcmAudio(base64ToBytes(content))) {
                audioChunkCount += 1;
              }
            } catch {
              // ignore invalid chunk
            }
          }
        },
        controller.signal,
      );

      if (!asrText.trim()) {
        setNotice(tr("No ASR text was returned. Please check ASR settings or try recording again.", "没有收到 ASR 识别结果，请检查 ASR 配置或重新录音。"));
      }

      if (audioChunkCount > 0 && selectedSessionRef.current === selectedSession) {
        scheduleStreamingAudioEnd();
      } else if (voiceResponse) {
        setNotice(tr("Text reply completed, but no voice audio was returned. Check TTS settings.", "文字回复已完成，但没有收到语音音频。请检查 TTS 配置。"));
      }

      setVoiceBlob(null);
      setVoiceReadySeconds(0);
      if (!promptText) setPrompt(current => current === prompt ? "" : current);
      await refreshSessions();
      await loadHistoryForSession(selectedSession, [...earlierTurns, ...turnRecords("webui_fallback")]);
      setOptimisticMessages(EMPTY_MESSAGES);
    } catch (e) {
      if (isAbortLikeError(e) || controller.signal.aborted) {
        setNotice("");
        await refreshSessions();
        await loadHistoryForSession(selectedSession, [...earlierTurns, ...turnRecords("webui_interrupted")]);
        setOptimisticMessages(EMPTY_MESSAGES);
      } else {
        if (reply.content.trim() || reply.events.length) {
          setOptimisticMessages((previous) => [...previous, { id: uuid(), role: "assistant", content: reply.content, reasoningContent: reply.reasoning, toolEvents: reply.events, extra: buildAssistantExtra(assistantCitations, assistantFollowupQuestions, assistantCitationStatus) }]);
        }
        const reason = toolFailure(e);
        if (reason) setSendRestriction(reason);
        else setError(sendFailureMessage(e, tr, true));
      }
    } finally {
      if (sessionRequests.current.get(selectedSession)?.controller !== controller) return;
      sessionRequests.current.delete(selectedSession);
      setIsSending(false);
      setStreamingReply(emptyReply);
      setStreamingCitations(EMPTY_CITATIONS);
      setStreamingCitationStatus(undefined);
      setStreamingFollowupQuestions(EMPTY_FOLLOWUPS);
    }
  }, [api, chatLanguage, enqueueStreamingPcmAudio, historyMessages, loadHistoryForSession, prompt, promptText, ragSessionAgentArgs, refreshSessions,
    runBusy, scheduleStreamingAudioEnd, selectedAgent, selectedSession, sendingDisabled, setError, setIsSending, setNotice,
    setOptimisticMessages, setPrompt, setSendRestriction, setStreamingCitationStatus, setStreamingCitations, setStreamingFollowupQuestions,
    setStreamingReply, setVoiceBlob, setVoiceReadySeconds, stopActiveAudioPlayback, tr, userId, visibleMessages, voiceResponse]);

  const sendVoiceMessage = useCallback(async () => {
    if (!voiceBlob || runBusy) {
      return;
    }
    await sendVoiceBlobMessage(voiceBlob);
  }, [runBusy, sendVoiceBlobMessage, voiceBlob]);

  const stopAndSendVoiceRecording = useCallback(async () => {
    const recorded = await stopOneShotRecorder();
    if (!recorded) {
      setNotice(tr("Recording was too short.", "录音时间太短。"));
      return;
    }
    await sendVoiceBlobMessage(recorded);
  }, [sendVoiceBlobMessage, stopOneShotRecorder, tr]);

  const beginVoicePress = useCallback(() => {
    if (isSending || isUploadingAttachment || isRecording) {
      return;
    }
    voicePressActiveRef.current = true;
    void startOneShotRecorder();
  }, [isRecording, isSending, isUploadingAttachment, startOneShotRecorder]);

  const endVoicePress = useCallback(async () => {
    if (!voicePressActiveRef.current && !recorderRef.current) {
      return;
    }
    voicePressActiveRef.current = false;
    await stopAndSendVoiceRecording();
  }, [stopAndSendVoiceRecording]);

  const cleanupRealtimeMic = useCallback(async () => {
    const ctx = realtimeMicRef.current;
    if (!ctx) {
      return;
    }
    realtimeMicRef.current = null;
    ctx.processor.disconnect();
    ctx.source.disconnect();
    ctx.stream.getTracks().forEach((track) => track.stop());
    await ctx.context.close();
  }, []);

  const flushBiAssistant = useCallback(async () => {
    const text = biCurrentAssistantRef.current.content.trim();
    if (!text || biFinalLoggedRef.current) {
      return;
    }
    biFinalLoggedRef.current = true;
  }, []);

  const stopVoiceCall = useCallback(async () => {
    await flushBiAssistant();
    const ws = wsRef.current;
    wsRef.current = null;
    const mic = realtimeMicRef.current;
    if (mic && ws && ws.readyState === WebSocket.OPEN) {
      mic.flush();
    }
    if (ws && ws.readyState <= WebSocket.OPEN) {
      ws.close();
    }
    await cleanupRealtimeMic();
    playerRef.current.stop();
    setCallConnecting(false);
    setCallActive(false);
    setBiStatus("Ready");
    biCurrentAssistantRef.current = emptyReply;
    biAssistantMsgIdRef.current = null;
    biFinalLoggedRef.current = true;
    await refreshHistory();
  }, [cleanupRealtimeMic, flushBiAssistant, refreshHistory]);

  const startRealtimeMic = useCallback(
    async (ws: WebSocket) => {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true, video: false });
      const context = new AudioContext();
      if (context.state === "suspended") {
        await context.resume();
      }
      const source = context.createMediaStreamSource(stream);
      const processor = context.createScriptProcessor(4096, 1, 1);

      let uploadBuffer: number[] = [];
      const chunkSize = 10240;

      const buildPayload = (message: { audio?: string; event?: string }) => ({
        user_id: userId,
        session_id: selectedSession,
        response_type: "mixed" as const,
        agent_name: selectedAgent,
        agent_args: {
          ...ragSessionAgentArgs,
          language: chatLanguage === "Auto" ? "Chinese" : chatLanguage,
          use_emotion: useEmotion,
        },
        message,
        history: [],
      });

      const sendAudioChunk = (chunk: Uint8Array) => {
        if (ws.readyState !== WebSocket.OPEN || chunk.length === 0) {
          return;
        }
        ws.send(JSON.stringify(buildPayload({ audio: bytesToBase64(chunk) })));
      };

      const flush = () => {
        if (uploadBuffer.length > 0) {
          const chunk = new Uint8Array(uploadBuffer);
          uploadBuffer = [];
          sendAudioChunk(chunk);
        }
        if (ws.readyState === WebSocket.OPEN) {
          ws.send(JSON.stringify(buildPayload({ event: "audio_end" })));
        }
      };

      processor.onaudioprocess = (event: AudioProcessingEvent) => {
        if (ws.readyState !== WebSocket.OPEN) {
          return;
        }
        const input = event.inputBuffer.getChannelData(0);
        event.outputBuffer.getChannelData(0).fill(0);
        const sampled = downsampleTo16k(input, context.sampleRate);
        const bytes = int16ToBytes(sampled);
        uploadBuffer.push(...bytes);

        while (uploadBuffer.length >= chunkSize) {
          const chunk = new Uint8Array(uploadBuffer.slice(0, chunkSize));
          uploadBuffer = uploadBuffer.slice(chunkSize);
          sendAudioChunk(chunk);
        }
      };

      source.connect(processor);
      processor.connect(context.destination);
      realtimeMicRef.current = { stream, context, source, processor, flush };
    },
    [chatLanguage, ragSessionAgentArgs, selectedAgent, selectedSession, useEmotion, userId],
  );

  const startVoiceCall = useCallback(async () => {
    setError("");
    setNotice("");
    if (callActive || callConnecting) {
      return;
    }

    try {
      setCallConnecting(true);
      callAgentRef.current = selectedAgent;
      setBiMessages([]);
      biCurrentAssistantRef.current = emptyReply;
      biAssistantMsgIdRef.current = null;
      biFinalLoggedRef.current = true;

      const historyResult = await api.getHistory(userId, selectedSession, 100);
      const history = historyResult.records || [];

      const ws = new WebSocket(api.wsBiUrl());
      wsRef.current = ws;
      setBiStatus("Connecting...");

      ws.onopen = async () => {
        setBiStatus("Connected");
        setCallConnecting(false);
        setCallActive(true);

        ws.send(
          JSON.stringify({
            user_id: userId,
            session_id: selectedSession,
            response_type: "mixed",
            agent_name: selectedAgent,
            agent_args: {
              ...ragSessionAgentArgs,
              language: chatLanguage === "Auto" ? "Chinese" : chatLanguage,
              use_emotion: useEmotion,
            },
            message: null,
            history,
          }),
        );

        try {
          await startRealtimeMic(ws);
        } catch (micError) {
          setError(tr("Cannot start the microphone. Check your browser permissions.", "麦克风无法启动，请检查浏览器权限。"));
          await stopVoiceCall();
        }
      };

      ws.onmessage = (event: MessageEvent<string>) => {
        let response: AppResponseMessage | null = null;
        try {
          response = JSON.parse(event.data) as AppResponseMessage;
        } catch {
          return;
        }
        if (!response) {
          return;
        }

        const chunk = response.chunk_message;
        const content = String(chunk.content ?? "");
        if (!content) {
          return;
        }

        if (chunk.chunk_type === "final_chunk" && chunk.data_type === "event") {
          if (content === "STOP_PLAY") {
            playerRef.current.stop();
          } else if (content === "VOICE_TOOL_TURN_FAILED") {
            setError(tr("The voice request could not run. Please try again.", "本轮语音任务执行失败，请重试。"));
          }
          return;
        }

        if (isAsrChunk(response) && chunk.chunk_type === "final_chunk" && chunk.data_type === "text") {
          playerRef.current.stop();
          void flushBiAssistant();
          setBiMessages((prev) => [...prev, { id: uuid(), role: "user", content }]);

          biCurrentAssistantRef.current = emptyReply;
          biAssistantMsgIdRef.current = null;
          biFinalLoggedRef.current = false;
          return;
        }

        const reply = appendReplyChunk(biCurrentAssistantRef.current, response);
        if (reply !== biCurrentAssistantRef.current) {
          const id = biAssistantMsgIdRef.current || uuid();
          const message: UiMessage = { id, role: "assistant", content: reply.content, toolEvents: reply.events };
          if (!biAssistantMsgIdRef.current) {
            biAssistantMsgIdRef.current = id;
            biFinalLoggedRef.current = false;
            setBiMessages(previous => [...previous, message]);
          } else {
            setBiMessages(previous => previous.map(item => item.id === id ? message : item));
          }
          biCurrentAssistantRef.current = reply;
          return;
        }

        if (chunk.chunk_type === "final_chunk" && chunk.data_type === "audio") {
          try {
            const bytes = base64ToBytes(content);
            playerRef.current.enqueuePcm16(bytes, 16000);
          } catch {
            // ignore invalid audio
          }
        }
      };

      ws.onerror = () => {
        setError("语音通话连接异常");
        setCallConnecting(false);
      };

      ws.onclose = (event) => {
        if (event.code === 4403) {
          setError(tr("Tool-enabled voice calls are unavailable. Please check your access or try again later.", "工具型智能体的语音通话暂不可用，请检查权限或稍后重试。"));
        }
        setCallConnecting(false);
        setCallActive(false);
        setBiStatus("Disconnected");
        void (async () => {
          await flushBiAssistant();
          await cleanupRealtimeMic();
          await refreshHistory();
        })();
      };
    } catch (e) {
      setError(tr("Unable to start the voice call. Please try again.", "无法启动语音通话，请重试。"));
      setCallConnecting(false);
      await stopVoiceCall();
    }
  }, [api, callActive, callConnecting, chatLanguage, cleanupRealtimeMic, flushBiAssistant, ragSessionAgentArgs, refreshHistory, selectedAgent, selectedSession, startRealtimeMic, stopVoiceCall, useEmotion, userId]);

  const sendCallText = useCallback(async () => {
    const text = callPrompt.trim();
    const target = readAgentMention(callPrompt);
    const ws = wsRef.current;
    if (!ws || ws.readyState !== WebSocket.OPEN || !target.text) {
      return;
    }
    const restriction = chatRestriction(availability, target.end ? target.agent : callAgentRef.current);
    if (restriction) {
      setError(toolRestrictionMessage(restriction, tr));
      return;
    }

    await flushBiAssistant();

    setBiMessages((prev) => [...prev, { id: uuid(), role: "user", content: target.text }]);
    setCallPrompt("");

    biCurrentAssistantRef.current = emptyReply;
    biAssistantMsgIdRef.current = null;
    biFinalLoggedRef.current = false;

    ws.send(
      JSON.stringify({
        user_id: userId,
        session_id: selectedSession,
        response_type: "mixed",
        agent_name: callAgentRef.current,
        agent_args: {
          ...ragSessionAgentArgs,
          language: chatLanguage === "Auto" ? "Chinese" : chatLanguage,
          use_emotion: useEmotion,
        },
        message: {
          text,
        },
        history: [],
      }),
    );
  }, [availability, callPrompt, chatLanguage, flushBiAssistant, ragSessionAgentArgs, selectedSession, setError, tr, useEmotion, userId]);

  useEffect(() => {
    return () => {
      voicePressActiveRef.current = false;
      stopActiveAudioPlayback();
      void stopOneShotRecorder();
      void stopVoiceCall();
      void playerRef.current.close();
    };
  }, [stopActiveAudioPlayback, stopOneShotRecorder, stopVoiceCall]);

  const createSession = async (projectId: string): Promise<void> => {
    setNewSessionBusy(true);
    setNewSessionError("");
    try {
      const sessionId = projectId ? (await api.createProjectSession(projectId)).session_id : undefined;
      const opened = startBlankSession("append", sessionId);
      setSessionProject({ session: opened, projectId: projectId || null });
      setNewSessionProject(undefined);
      setNotice(tr("New conversation started", "已创建新会话"));
    } catch (e) {
      setNewSessionError(chatActionError(e, tr, tr("Could not start a conversation. Please try again.", "会话创建失败，请重试。")));
    } finally {
      setNewSessionBusy(false);
    }
  };

  const changeSessionProject = async (projectId: string): Promise<void> => {
    if (projectSaving) return;
    setProjectSaving(true);
    setError("");
    try {
      const moved = await api.moveSessionToProject(selectedSession, projectId || null, true);
      if (selectedSessionRef.current === selectedSession && activeUserIdRef.current === userId) {
        setSessionProject({ session: selectedSession, projectId: moved.project_id });
      }
    } catch (err) {
      if (selectedSessionRef.current === selectedSession && activeUserIdRef.current === userId) {
        setError(chatActionError(err, tr, tr("Could not update the conversation project.", "无法更新会话所属项目。")));
      }
    } finally {
      setProjectSaving(false);
    }
  };

  useEffect(() => {
    if (!openAgent?.name || handledAgentOpenRef.current === openAgent.nonce) return;
    handledAgentOpenRef.current = openAgent.nonce;
    const name = openAgent.name;
    void (async () => {
      stopActiveAudioPlayback();
      await stopOneShotRecorder();
      if (wsRef.current) await stopVoiceCall();
      startBlankSession("append", undefined, name);
    })();
  }, [openAgent, startBlankSession, stopActiveAudioPlayback, stopOneShotRecorder, stopVoiceCall]);

  const clearCurrentSession = async (): Promise<void> => {
    try {
      await api.deleteHistory(userId, selectedSession, true);
      if (selectedSessionRef.current === selectedSession) {
        setRecords([]);
        setBiMessages([]);
      }
      await refreshHistory();
      setOptimisticMessages(EMPTY_MESSAGES);
      setNotice(`已清空会话: ${selectedSession}`);
    } catch (e) {
      setError(chatActionError(e, tr, tr("Could not clear the conversation. Please try again.", "清空会话失败，请重试。")));
    }
  };

  const copyMessage = useCallback(
    async (message: UiMessage) => {
      try {
        await copyTextToClipboard(message.role === "assistant" ? stripAssistantToolMarkup(message.content) : message.content);
        setCopiedMessageId(message.id);
      } catch (e) {
        setError(tr("Copy failed. Check clipboard permissions.", "复制失败，请检查剪贴板权限。"));
      }
    },
    [tr],
  );

  const exportMessagePdf = useCallback(
    async (message: UiMessage) => {
      if (message.role !== "assistant" || exportingMessageId) {
        return;
      }
      setExportingMessageId(message.id);
      try {
        const normalized = normalizeMarkdownForRender(stripAssistantToolMarkup(message.content));
        const title = assistantExportTitle(normalized);
        const saveHandle = await choosePdfSaveHandle(`${title}.pdf`);
        if (saveHandle === "cancelled") {
          setNotice(tr("Export cancelled", "已取消导出"));
          return;
        }
        const { blob, filename } = await api.exportMessagePdf({
          title,
          content: normalized,
          html: renderMarkdownToHtml(normalized),
        });
        if (saveHandle) {
          await saveBlobToFileHandle(saveHandle, blob);
        } else {
          downloadBlob(blob, filename);
        }
        setNotice(tr("PDF exported", "PDF 已导出"));
      } catch (e) {
        setError(chatActionError(e, tr, tr("PDF export failed. Please try again.", "PDF 导出失败，请重试。")));
      } finally {
        setExportingMessageId("");
      }
    },
    [api, exportingMessageId, tr],
  );

  const openedHistorySessionActive = openedSessionIdRef.current.trim() === selectedSession;
  const generatedFilesScope = JSON.stringify([userId, selectedSession]);
  const generatedFilesOpen = active && generatedFilesPanel?.scope === generatedFilesScope;
  const openGeneratedFiles = (file?: GeneratedFile) => setGeneratedFilesPanel({ scope: generatedFilesScope, file });
  const openFilePreview = (file: PreviewFile) => setAttachmentPreview({ scope: generatedFilesScope, file });
  const emptyStateTitle = historyLoading
    ? tr("Loading session", "正在打开会话")
    : openedHistorySessionActive
      ? tr("No displayable messages in this session", "当前历史会话暂无可显示消息")
      : tr("Start a new conversation", "开始新会话");
  const emptyStateDescription = historyLoading
    ? tr("Loading history records for this session.", "正在加载当前会话的历史记录。")
    : openedHistorySessionActive
      ? tr("This session opened successfully, but no user or assistant messages were returned.", "已打开该历史会话，但后端没有返回用户或助手消息。")
      : tr("Ask a question, describe a task, or record a voice message.", "可以输入问题、描述任务，或使用录音开始交流。");

  return (
    <div className="chat-workspace">
      <div className="chat-session-bar">
        <div className="chat-session-selectors">
          <label className="chat-agent-picker">
            {tr("Agent", "智能体")}
            <select value={agentPickerValue} disabled={canAppendToRun || callActive || callConnecting}
              onChange={(event) => {
                saveAgentSelection(selectedSession, event.currentTarget.value);
                if (mentionEnd) setPrompt(prompt.slice(mentionEnd).trimStart());
                setSendRestriction(undefined);
                setError("");
              }}>
              <option value={AUTO_AGENT}>{tr("Auto", "Auto（自动选择）")}</option>
              {agentPickerValue !== AUTO_AGENT && !Object.prototype.hasOwnProperty.call(agentConfigs, agentPickerValue)
                && <option value={agentPickerValue}>{agentPickerValue}</option>}
              {agentOptions.map(({ name }) => <option key={name} value={name}>{name}</option>)}
            </select>
          </label>
          <label className="chat-project-select">
            {tr("Project", "项目")}
            <select aria-label={tr("Conversation project", "会话项目")} value={currentProject?.id || ""}
              disabled={projectSaving || sessionProject?.session !== selectedSession || projects.length === 0}
              onChange={(event) => void changeSessionProject(event.target.value)}>
              <option value="">{tr("No project", "无项目")}</option>
              {projects.map(({ id, name }) => <option key={id} value={id}>{name}</option>)}
            </select>
          </label>
        </div>
        <label>
          {tr("Response Language", "回复语言")}
          <select value={chatLanguage} onChange={(e) => setChatLanguage(e.target.value as "Chinese" | "English" | "Cantonese" | "Auto")}>
            <option value="Chinese">Chinese</option>
            <option value="English">English</option>
            <option value="Cantonese">Cantonese</option>
            <option value="Auto">Auto</option>
          </select>
        </label>
        {isRagAgent && (
          <>
            <label>
              {tr("Top K per KB", "每库检索数量")}
              <input type="number" min={1} max={20} value={ragTopK} onChange={(e) => setRagTopK(Number(e.target.value || 3))} />
            </label>
            <label>
              {tr("Retrieval Type", "检索类型")}
              <select value={ragRetrievalType} onChange={(e) => setRagRetrievalType(e.target.value)}>
                <option value="rt_hybrid">rt_hybrid</option>
                <option value="rt_vector">rt_vector</option>
                <option value="rt_keyword">rt_keyword</option>
              </select>
            </label>
            <label>
              {tr("Threshold", "阈值")}
              <input
                type="number"
                min={0}
                max={1}
                step={0.01}
                value={ragRetrievalThreshold}
                onChange={(e) => setRagRetrievalThreshold(Number(e.target.value || 0))}
              />
            </label>
          </>
        )}
        <button disabled={newSessionBusy} onClick={() => {
          if (projects.length === 0) void createSession("");
          else {
            setNewSessionError("");
            setNewSessionProject(currentProject?.id || "");
          }
        }}>{tr("New Session", "新会话")}</button>
        <button type="button" onClick={() => openGeneratedFiles()}>{tr("Generated files", "生成文件")}</button>
        <button className="btn-danger" disabled={runBusy} onClick={() => void clearCurrentSession()}>{tr("Clear", "清空")}</button>
      </div>
      <GeneratedFilesDrawer key={generatedFilesScope} api={api} userId={userId} sessionId={selectedSession} tr={tr}
        open={generatedFilesOpen} file={generatedFilesOpen ? generatedFilesPanel.file : undefined}
        onSelect={openGeneratedFiles} onClose={() => setGeneratedFilesPanel(undefined)}
        refreshKey={`${runBusy}:${records.length}`} />
      <FilePreviewDialog api={api} userId={userId} tr={tr}
        file={active && attachmentPreview?.scope === generatedFilesScope ? attachmentPreview.file : undefined}
        onClose={() => setAttachmentPreview(undefined)} />
      <Modal open={active && newSessionProject !== undefined} destroyOnHidden title={tr("New conversation", "新建会话")}
        onCancel={() => { if (!newSessionBusy) setNewSessionProject(undefined); }}
        onOk={() => void createSession(newSessionProject || "")} okText={tr("Create", "创建")} confirmLoading={newSessionBusy}>
        {newSessionError && <Alert type="error" message={newSessionError} />}
        <Select aria-label={tr("Project", "项目")} value={newSessionProject} onChange={setNewSessionProject}
          style={{ width: "100%" }} options={[{ value: "", label: tr("No project", "无项目") },
            ...projects.map(({ id, name }) => ({ value: id, label: name }))]} />
      </Modal>
      <BackgroundRunPanel key={JSON.stringify([userId, selectedSession])} api={api} userId={userId} sessionId={selectedSession}
        active={active} streamingInMain={isSending} onBusy={setBackgroundBusy} onComplete={refreshHistory} onReplay={setRecoveredRun} tr={tr} />
      <LiveTaskPanel key={JSON.stringify([userId, selectedSession])} api={api} userId={userId} sessionId={selectedSession}
        active={active} liveAgent={showLiveAgent} sending={isSending} tr={tr} conversationTraceCount={conversationTrace.length}
        onPreviewFile={openGeneratedFiles}
        conversationTrace={<ToolTraceBlock events={conversationTrace} tr={tr} baseUrl={api.baseUrl} userId={userId} />}>
        <section className="chat-messages-pane chat-panel" ref={messagesPaneRef} onScroll={(event) => {
          const pane = event.currentTarget;
          followLatest.current = pane.scrollHeight - pane.scrollTop - pane.clientHeight <= 48;
        }}>
          <div className="message-list">
            {visibleMessages.map((message) => {
              const readableContent = message.role === "assistant" ? stripAssistantToolMarkup(message.content) : message.content;
              const links = extractArtifactLinks(readableContent, { baseUrl: api.baseUrl, userId, extra: message.extra });
              if (message.role === "assistant") {
                links.renderUrls = links.renderUrls.filter((url) => !generatedFileFromUrl(url, api.baseUrl, userId));
                links.downloadUrls = links.downloadUrls.filter((url) => !generatedFileFromUrl(url, api.baseUrl, userId));
              }
              const attachments = attachmentsFromExtra(message.extra);
              const citations = citationsFromExtra(message.extra);
              const followupQuestions = followupQuestionsFromExtra(message.extra);
              const previewLinks = new Map<string, PreviewFile>();
              const inlineRenderUrls = links.renderUrls.filter((url) => {
                const attachment = attachments.find((item) => item.render_url === url);
                const file = fileFromRenderUrl(api.baseUrl, userId, url, attachment?.filename);
                if (!file || !["office", "model", "code", "markdown", "audio"].includes(filePreviewKind(file.filename) || "")) return true;
                previewLinks.set(url, file);
                return false;
              });
              const hasArtifactPreview = inlineRenderUrls.length > 0;
              return (
                <article key={message.id} className={`message-row ${message.role} ${hasArtifactPreview ? "with-artifacts" : ""}`}>
                  <div className="message-role-card">{message.role === "user" ? tr("You", "你") : "AI"}</div>
                  <div className={`message ${message.role} ${hasArtifactPreview ? "with-artifacts" : ""}`}>
                    {attachments.length > 0 && (
                      <div className="message-attachment-list">
                        {attachments.map((attachment, index) => {
                          const attachmentHref =
                            attachment.render_url ||
                            (attachment.doc_id ? api.fileRenderUrl(userId, { docId: attachment.doc_id }) : "") ||
                            attachment.download_url ||
                            "#";
                          return (
                            <a
                              key={attachment.doc_id || `${attachment.filename}-${index}`}
                              className={`message-attachment ${attachment.kind}`}
                              href={attachmentHref}
                              target="_blank"
                              rel="noreferrer"
                              title={attachment.filename}
                              onClick={(event) => {
                                if (!attachment.doc_id || !filePreviewKind(attachment.filename)) return;
                                event.preventDefault();
                                openFilePreview({ filename: attachment.filename, docId: attachment.doc_id });
                              }}
                            >
                              <span>{attachment.kind === "image" ? tr("Image", "图片") : tr("Document", "文档")}</span>
                              <strong>{attachment.filename}</strong>
                              {attachment.size_bytes ? <em>{formatBytes(attachment.size_bytes)}</em> : null}
                            </a>
                          );
                        })}
                      </div>
                    )}
                    <MessageTimeline content={message.content} events={message.toolEvents} reasoningContent={message.reasoningContent}
                      citations={message.role === "assistant" ? citations : undefined} citationScope={message.id} tr={tr} baseUrl={api.baseUrl} userId={userId}
                      onPreviewFile={message.role === "assistant" ? openGeneratedFiles : undefined} />
                    {message.role === "assistant" && <CitationList citations={citations} content={readableContent} scope={message.id} tr={tr} userId={userId} baseUrl={api.baseUrl} citationStatus={parseCitationStatus({ citation_status: message.extra?.citation_status })} />}
                    {message.role === "assistant" && (
                      <FollowupQuestions
                        questions={followupQuestions}
                        disabled={runBusy}
                        onSelect={selectFollowupQuestion}
                        tr={tr}
                      />
                    )}
                    {(links.tencentRouteUrls.length > 0 || links.renderUrls.length > 0 || links.downloadUrls.length > 0) && (
                      <div className="artifact-actions">
                        {links.tencentRouteUrls.map((url) => (
                          <a key={url} href={url} target="_blank" rel="noreferrer">
                            {tr("Open Tencent Map", "打开腾讯地图")}
                          </a>
                        ))}
                        {Array.from(previewLinks, ([url, file]) => (
                          <button key={url} type="button" onClick={() => openFilePreview(file)}>
                            {tr("Preview", "预览")} {file.filename}
                          </button>
                        ))}
                        {inlineRenderUrls.map((url) => (
                          <a key={`preview_${url}`} href={url} target="_blank" rel="noreferrer">
                            {tr("Preview", "预览")} {fileLinkName(url, api.baseUrl, tr("File", "文件"))}
                          </a>
                        ))}
                        {links.downloadUrls.map((url) => (
                          <a key={`download_${url}`} href={url} target="_blank" rel="noreferrer">
                            {tr("Download", "下载")} {fileLinkName(url, api.baseUrl, tr("File", "文件"))}
                          </a>
                        ))}
                      </div>
                    )}
                    {hasArtifactPreview && (
                      <details className="artifact-preview" open>
                        <summary>
                          <span>{tr("File Preview", "文件预览")}</span>
                          <em>{tr("Rendered below", "已在下方渲染")}</em>
                        </summary>
                        <div className="artifact-preview-body">
                          {inlineRenderUrls.map((fullUrl, index) => {
                            const previewAttachment = attachments.find((attachment) => attachment.render_url === fullUrl);
                            const title = previewAttachment?.filename || fileLinkName(fullUrl, api.baseUrl, `${tr("File", "文件")} ${index + 1}`);
                            if (isImagePreview({ title, renderUrl: fullUrl, kind: previewAttachment?.kind, mimeType: previewAttachment?.mime_type })) {
                              return <img key={fullUrl} src={fullUrl} alt={title} className="artifact-image" loading="lazy" />;
                            }
                            return (
                              <iframe
                                key={fullUrl}
                                src={fullUrl}
                                title={`${tr("File Preview", "文件预览")} ${index + 1}`}
                                className="artifact-frame"
                                loading="lazy"
                              />
                            );
                          })}
                        </div>
                      </details>
                    )}
                    <div className="message-actions">
                      {message.role === "assistant" && (
                        <button
                          className="message-export-button"
                          disabled={Boolean(exportingMessageId)}
                          onClick={() => void exportMessagePdf(message)}
                          title={tr("Export as PDF", "导出为 PDF")}
                          aria-label={tr("Export as PDF", "导出为 PDF")}
                        >
                          {exportingMessageId === message.id ? "..." : "PDF"}
                        </button>
                      )}
                      <button
                        className={`message-icon-button ${copiedMessageId === message.id ? "copied" : ""}`}
                        onClick={() => void copyMessage(message)}
                        title={copiedMessageId === message.id ? tr("Copied", "已复制") : tr("Copy message", "复制消息")}
                        aria-label={copiedMessageId === message.id ? tr("Copied", "已复制") : tr("Copy message", "复制消息")}
                      >
                        {copiedMessageId === message.id ? tr("OK", "已") : tr("COPY", "复制")}
                      </button>
                    </div>
                  </div>
                </article>
              );
            })}

            {!visibleMessages.length && !hasStreamingAssistantBubble && (
              <div className="chat-empty-state">
                <strong>{emptyStateTitle}</strong>
                <p>{emptyStateDescription}</p>
              </div>
            )}

            {hasStreamingAssistantBubble && (
              <article className="message-row assistant">
                <div className="message-role-card">AI</div>
                <div className="message assistant">
                  <MessageTimeline content={streamingAssistant} events={streamingToolEvents} reasoningContent={streamingReasoning}
                    citations={streamingCitations} citationScope="streaming" streaming={isSending} tr={tr} baseUrl={api.baseUrl} userId={userId} />
                  {showWaitingIndicator && (
                    <div className="typing-indicator in-message" aria-live="polite" aria-label={tr("Waiting for assistant", "等待助手回复")}>
                      <span />
                      <span />
                      <span />
                    </div>
                  )}
                  <CitationList citations={streamingCitations} content={stripAssistantToolMarkup(streamingAssistant)} scope="streaming" tr={tr} userId={userId} baseUrl={api.baseUrl} citationStatus={streamingCitationStatus} />
                  <FollowupQuestions
                    questions={streamingFollowupQuestions}
                    disabled={runBusy}
                    onSelect={selectFollowupQuestion}
                    tr={tr}
                  />
                </div>
              </article>
            )}

          </div>
        </section>
      </LiveTaskPanel>

      <div className="chat-input-area">
        <div className="chat-input-main">
          <input
            ref={documentInputRef}
            className="hidden-file-input"
            type="file"
            multiple
            accept=".doc,.docx,.ppt,.pptx,.xls,.xlsx,.pdf,.ofd,.xml,.txt,.md,.markdown,.json,.csv,.log,.text"
            onChange={(event) => {
              const files = Array.from(event.target.files ?? []);
              event.currentTarget.value = "";
              addDraftAttachments(files);
            }}
          />
          <input
            ref={imageInputRef}
            className="hidden-file-input"
            type="file"
            multiple
            accept="image/*"
            onChange={(event) => {
              const files = Array.from(event.target.files ?? []);
              event.currentTarget.value = "";
              addDraftAttachments(files);
            }}
          />
          {(error || invalidMention || restrictionHint || isUploadingAttachment || isRecording || callConnecting) && (
            <div className={`chat-status-line ${error || invalidMention ? "error" : ""}`}>
              {error || (invalidMention && tr("Choose an available @agent.", "请选择列表中的 @智能体。")) || restrictionHint ||
                (isUploadingAttachment
                  ? tr("Uploading attachment...", "正在上传附件...")
                  : isRecording
                    ? tr("Recording... release to send", "正在录音... 松开发送")
                    : tr("Calling...", "正在拨号..."))}
            </div>
          )}
          <div className="chat-mode-row">
            <label className="checkbox-line">
              <input type="checkbox" checked={voiceResponse} onChange={(e) => setVoiceResponse(e.target.checked)} />
              {tr("Voice Reply", "语音回复")}
            </label>
            <label className="checkbox-line">
              <input type="checkbox" checked={useEmotion} onChange={(e) => setUseEmotion(e.target.checked)} />
              {tr("Use Emotion", "使用情绪")}
            </label>
          </div>

          {callActive ? (
            <div className="voice-call-panel chat-input-composer">
              <AgentMentionInput
                value={callPrompt}
                onChange={setCallPrompt}
                options={agentOptions}
                tr={tr}
                onKeyDown={(event) => {
                  if (event.key !== "Enter" || event.shiftKey || event.nativeEvent.isComposing) {
                    return;
                  }
                  event.preventDefault();
                  if (readAgentMention(callPrompt).text) {
                    void sendCallText();
                  }
                }}
                placeholder={tr("Type a message or @ an agent", "输入消息，或使用 @ 指定智能体")}
                actions={<>
                  <button className="icon-button btn-primary" disabled={!readAgentMention(callPrompt).text} onClick={() => void sendCallText()} title={tr("Send Text", "发送文字")} aria-label={tr("Send Text", "发送文字")}>
                    <SendIcon />
                  </button>
                  <button className="icon-button" disabled title={tr("Call mode is recording", "电话模式正在录音")} aria-label={tr("Call mode is recording", "电话模式正在录音")}>
                    <MicIcon />
                  </button>
                  <button
                    className="icon-button btn-danger phone-call-button connected"
                    onClick={() => void stopVoiceCall()}
                    title={tr("Hang Up", "挂断电话")}
                    aria-label={tr("Hang Up", "挂断电话")}
                  >
                    <PhoneIcon />
                  </button>
                </>}
              />
            </div>
          ) : (
            <div className="chat-input-composer">
              <AgentMentionInput
                inputRef={promptTextareaRef}
                value={prompt}
                onChange={setPrompt}
                onPaste={pasteChatImages}
                options={agentOptions}
                tr={tr}
                onKeyDown={(event) => {
                  if (event.key === "Escape" && runBusy) {
                    event.preventDefault();
                    void stopCurrentResponse();
                    return;
                  }
                  if (event.key !== "Enter" || event.shiftKey || event.nativeEvent.isComposing) {
                    return;
                  }
                  event.preventDefault();
                  if (promptText || hasPendingAttachments) {
                    if (canAppendToRun) void appendToCurrentRun();
                    else void sendTextMessage();
                  } else if (voiceBlob) {
                    void sendVoiceMessage();
                  }
                }}
                placeholder={tr("Type a message or @ an agent", "输入消息，或使用 @ 指定智能体")}
                attachmentPreviews={<ChatComposerAttachments
                  items={pendingAttachments}
                  disabled={runBusy}
                  onRemove={id => setPendingAttachments(previous => previous.filter(item => item.id !== id))}
                  tr={tr}
                />}
                attachments={<>
                  <button
                    className="icon-button"
                    disabled={attachmentUnavailable}
                    onClick={() => openDocumentPicker()}
                    title={isUploadingAttachment ? tr("Uploading...", "上传中...") : tr("Upload Document", "上传文档")}
                    aria-label={isUploadingAttachment ? tr("Uploading...", "上传中...") : tr("Upload Document", "上传文档")}
                  >
                    <PaperclipIcon />
                  </button>
                  <button
                    className="icon-button"
                    disabled={attachmentUnavailable}
                    onClick={() => openImagePicker()}
                    title={isUploadingAttachment ? tr("Uploading...", "上传中...") : tr("Upload or paste an image", "上传图片，也可直接粘贴截图")}
                    aria-label={isUploadingAttachment ? tr("Uploading...", "上传中...") : tr("Upload Image", "上传图片")}
                  >
                    <ImageIcon />
                  </button>
                </>}
                actions={<>
                  {runBusy && <button
                    type="button"
                    className="icon-button btn-stop chat-stop-response"
                    disabled={isStopping}
                    onClick={() => void stopCurrentResponse()}
                    title={tr("Stop current response", "中断当前回复")}
                    aria-label={tr("Stop current response", "中断当前回复")}
                  >
                    <StopIcon />
                    <span>{isStopping ? tr("Stopping…", "正在停止…") : tr("Stop response", "停止回复")}</span>
                  </button>}
                  <button
                    type="button"
                    className="icon-button btn-primary"
                    disabled={sendingDisabled || isUploadingAttachment || isStopping || isAddingFollowup || isRecording ||
                      (canAppendToRun ? !promptText || hasPendingAttachments : runBusy || (!promptText && !hasPendingAttachments && !voiceBlob))}
                    onClick={() => {
                      if (canAppendToRun) void appendToCurrentRun();
                      else void (promptText || hasPendingAttachments ? sendTextMessage() : sendVoiceMessage());
                    }}
                    title={canAppendToRun ? tr("Send to the active task", "追加到当前任务") : voiceBlob && !promptText && !hasPendingAttachments ? tr("Send Voice", "发送语音") : tr("Send message", "发送消息")}
                    aria-label={canAppendToRun ? tr("Send to the active task", "追加到当前任务") : voiceBlob && !promptText && !hasPendingAttachments ? tr("Send Voice", "发送语音") : tr("Send message", "发送消息")}
                  >
                    <SendIcon />
                  </button>
                  <button
                    className={`icon-button voice-record-button ${isRecording ? "active recording" : ""}`}
                    disabled={sendingDisabled || runBusy || hasPendingAttachments}
                    onPointerDown={(event) => {
                      if (event.button !== 0) {
                        return;
                      }
                      event.preventDefault();
                      event.currentTarget.setPointerCapture(event.pointerId);
                      beginVoicePress();
                    }}
                    onPointerUp={(event) => {
                      event.preventDefault();
                      if (event.currentTarget.hasPointerCapture(event.pointerId)) {
                        event.currentTarget.releasePointerCapture(event.pointerId);
                      }
                      void endVoicePress();
                    }}
                    onPointerCancel={(event) => {
                      event.preventDefault();
                      if (event.currentTarget.hasPointerCapture(event.pointerId)) {
                        event.currentTarget.releasePointerCapture(event.pointerId);
                      }
                      void endVoicePress();
                    }}
                    onKeyDown={(event) => {
                      if ((event.key !== " " && event.key !== "Enter") || event.repeat) {
                        return;
                      }
                      event.preventDefault();
                      beginVoicePress();
                    }}
                    onKeyUp={(event) => {
                      if (event.key !== " " && event.key !== "Enter") {
                        return;
                      }
                      event.preventDefault();
                      void endVoicePress();
                    }}
                    onContextMenu={(event) => event.preventDefault()}
                    title={isRecording ? tr("Release to send", "松开发送") : tr("Hold to record, release to send", "按住录音，松开发送")}
                    aria-label={isRecording ? tr("Release to send", "松开发送") : tr("Hold to record, release to send", "按住录音，松开发送")}
                  >
                    <MicIcon />
                    <span className="recording-bars" aria-hidden="true">
                      <span />
                      <span />
                      <span />
                    </span>
                  </button>
                  <button
                    className={`icon-button phone-call-button ${callConnecting ? "calling btn-danger" : ""}`}
                    disabled={!callConnecting && (sendingDisabled || runBusy || isUploadingAttachment)}
                    onClick={() => void (callConnecting ? stopVoiceCall() : startVoiceCall())}
                    title={callConnecting ? tr("Hang Up", "挂断电话") : tr("Start Call Mode", "开始电话模式")}
                    aria-label={callConnecting ? tr("Hang Up", "挂断电话") : tr("Start Call Mode", "开始电话模式")}
                  >
                    <PhoneIcon />
                  </button>
                </>}
              />
              {isLiveAgent && <div className="live-task-submit">
                <button type="button" disabled={sendingDisabled || runBusy || isRecording || (!promptText && !hasPendingAttachments)} onClick={() => void sendTextMessage(true)}>
                  {tr("Submit background task", "提交后台任务")}
                </button>
              </div>}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
