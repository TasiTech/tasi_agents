import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { Alert, Modal, Select } from "antd";
import { ApiClient, type ConversationProject } from "../api/client";
import type { AppResponseMessage, HistoryRecord, TranslateFn } from "../types";
import {
  chatActionError, chatRestriction, preferredQaAgent, sendFailureMessage, toolFailure, toolRestrictionMessage,
  type ChatAvailability, type ToolRestriction,
} from "../utils/chatAvailability";
import {
  appendReplyChunk, emptyReply, isAsrChunk, isReasoningDataType, isToolFailureText,
  mergeStreamingToolEvents, replyParts, stringifyToolValue, toolEventsFromIntermediateChunk, type UiToolEvent,
} from "../utils/replyTimeline";
import { extractArtifactLinks, fileLinkName } from "../utils/artifacts";
import { generatedFileFromUrl, generatedFilesInText, normalizeGeneratedLinks, type GeneratedFile } from "../utils/generatedFiles";
import BackgroundRunPanel from "../components/BackgroundRunPanel";
import GeneratedFilesDrawer, { GeneratedFileCards } from "../components/GeneratedFiles";
import LiveTaskPanel from "../components/LiveTaskPanel";
import { normalizeMarkdownForRender, renderMarkdownToHtml } from "../utils/markdown";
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

interface CitationSource {
  id: string;
  index?: number;
  type?: string;
  title?: string;
  source_name?: string;
  content?: string;
  source_highlight?: string;
  answer_highlight?: string;
  answer_highlights?: string[];
  used?: boolean;
  url?: string;
  render_url?: string;
  download_url?: string;
  doc_id?: string;
  metadata?: Record<string, unknown>;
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
const CHAT_AGENT_STORAGE_KEY = "tasi_chat_selected_agent";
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

function readStoredChatAgent(): string {
  try {
    return window.localStorage.getItem(CHAT_AGENT_STORAGE_KEY) || "";
  } catch {
    return "";
  }
}

function storeChatAgent(agentName: string): void {
  try {
    if (agentName) {
      window.localStorage.setItem(CHAT_AGENT_STORAGE_KEY, agentName);
    }
  } catch {
    // Browser storage may be unavailable in private or embedded contexts.
  }
}

function agentClassOf(config?: Record<string, unknown>): string {
  return String(config?.agent_class || config?.class || "");
}

function isHiddenChatAgent(config?: Record<string, unknown>): boolean {
  return Boolean(config?.hidden_from_chat || config?.internal);
}

function chooseChatAgent(
  agentNames: string[],
  agentConfigs: Record<string, Record<string, unknown>>,
  preferredAgent = "",
): string {
  const available = agentNames.filter(Boolean);
  if (!available.length) {
    return "loop_agent";
  }
  if (preferredAgent && available.includes(preferredAgent)) {
    return preferredAgent;
  }
  const storedAgent = readStoredChatAgent();
  if (storedAgent && available.includes(storedAgent)) {
    return storedAgent;
  }
  if (available.includes("loop_agent")) {
    return "loop_agent";
  }
  const loopAgent = available.find((name) => agentClassOf(agentConfigs[name]) === "LoopAgent");
  return loopAgent || available[0];
}

function historyAgentName(records: HistoryRecord[]): string {
  const nameOf = (record: HistoryRecord): string => {
    const name = String(record.agent_name || "").trim();
    return ["asr", "tts", "tool", "system"].includes(name.toLowerCase()) ? "" : name;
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

function ToolTraceBlock({ events: timeline, tr, baseUrl, userId, onPreviewFile }: MessageDisplayProps & { events: UiToolEvent[] }): JSX.Element | null {
  if (!timeline.length) return null;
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
      <div className="artifact-actions">
        {Array.from(new Set(timeline.filter((event) => event.dataType === "tool_result").flatMap((event) => extractArtifactLinks(event.content || "", { baseUrl, userId }).downloadUrls)))
          .filter((url) => !onPreviewFile || !generatedFileFromUrl(url, baseUrl, userId)).map((url) => (
          <a key={url} href={url} target="_blank" rel="noreferrer">{fileLinkName(url, baseUrl, tr("Generated file", "生成文件"))}</a>
        ))}
      </div>
    </section>
  );
}

export function MessageTimeline({ content, events = [], reasoningContent, citations = [], ...display }: MessageDisplayProps & {
  content: string;
  events?: UiToolEvent[];
  reasoningContent?: string;
  citations?: CitationSource[];
}): JSX.Element {
  if (reasoningContent?.trim() && !events.some((event) => isReasoningDataType(event.dataType))) {
    events = [{ id: "legacy_reasoning", dataType: "reasoning_content", toolName: "", content: reasoningContent, status: "completed", ok: true }, ...events];
  }
  const files = display.onPreviewFile ? generatedFilesInText(
    [content, ...events.filter((event) => event.dataType === "tool_result").map((event) => event.content)].join("\n"),
    display.baseUrl, display.userId,
  ) : [];
  return <>{replyParts(content, events).map((part, index) => {
    if ("events" in part) return <ToolTraceBlock key={part.events[0].id} events={part.events} {...display} />;
    const text = normalizeGeneratedLinks(part.text, display.baseUrl, display.userId, Boolean(files.length));
    return text.trim() ? (
      <div key={`reply_${index}`} className="markdown-content"
        dangerouslySetInnerHTML={{ __html: renderMessageMarkdown(text, citations) }} />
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
      append(toolEventsFromIntermediateChunk(text, dataType || "text"));
      continue;
    }
    if (type === "assistant_tool_calls" || (role === "assistant" && record.tool_calls?.length)) {
      if (!rawReasoning && record.reasoning_content) append(toolEventsFromIntermediateChunk(record.reasoning_content, "reasoning_content"));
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
        append(toolEventsFromIntermediateChunk(record.reasoning_content, "reasoning_content"));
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
  const citationIds = (messages: UiMessage[]) => new Set(messages.flatMap((message) => citationsFromExtra(message.extra).map((citation) => citation.id)));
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

function citationMarkerIds(citation: CitationSource): string[] {
  const ids = new Set<string>();
  const id = String(citation.id || "").trim();
  if (id) {
    ids.add(id);
    const stableIdMatch = id.match(/^(cite_\d+)(?:[_.:-].*)?$/);
    if (stableIdMatch) {
      ids.add(stableIdMatch[1]);
    }
  }
  if (citation.index) {
    ids.add(`cite_${citation.index}`);
  }
  return [...ids].filter(Boolean);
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

function collectAnswerHighlights(content: string, citation: CitationSource): string[] {
  const highlights = [...(citation.answer_highlights || [])];
  if (citation.answer_highlight) {
    highlights.push(citation.answer_highlight);
  }
  const markerRe = new RegExp(`\\[\\^?${escapeRegExpLiteral(citation.id)}\\]`, "g");
  let match: RegExpExecArray | null;
  while ((match = markerRe.exec(content)) !== null) {
    const before = content.slice(0, match.index).trimEnd();
    const boundaryMatches = [...before.matchAll(/[。！？.!?\n]/g)].filter((item) => (item.index ?? 0) + item[0].length < before.length);
    const lastBoundary = boundaryMatches.length ? (boundaryMatches[boundaryMatches.length - 1].index ?? -1) + 1 : -1;
    const start = lastBoundary >= 0 ? lastBoundary : Math.max(0, before.length - 180);
    const highlight = before.slice(start).replace(/\s+/g, " ").trim();
    if (highlight) {
      highlights.push(highlight);
    }
  }
  return [...new Set(highlights)].filter((item) => item.length >= 6);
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

function collectAnswerHighlightRanges(content: string, citations: CitationSource[]): Array<{ start: number; end: number }> {
  const ranges: Array<{ start: number; end: number }> = [];
  for (const citation of citations) {
    const markerRe = new RegExp(`\\[\\^?${escapeRegExpLiteral(citation.id)}\\]`, "g");
    let match: RegExpExecArray | null;
    while ((match = markerRe.exec(content)) !== null) {
      const range = sentenceRangeBeforeMarker(content, match.index);
      if (range) {
        ranges.push(range);
      }
    }
  }
  ranges.sort((a, b) => (a.start === b.start ? a.end - b.end : a.start - b.start));
  const merged: Array<{ start: number; end: number }> = [];
  for (const range of ranges) {
    const previous = merged[merged.length - 1];
    if (previous && range.start <= previous.end) {
      previous.end = Math.max(previous.end, range.end);
    } else {
      merged.push({ ...range });
    }
  }
  return merged;
}

function markAnswerHighlightRanges(content: string, citations: CitationSource[]): string {
  const ranges = collectAnswerHighlightRanges(content, citations);
  if (!ranges.length) {
    return content;
  }
  let marked = content;
  for (let index = ranges.length - 1; index >= 0; index -= 1) {
    const range = ranges[index];
    marked = `${marked.slice(0, range.start)}@@CITATION_HL_START@@${marked.slice(range.start, range.end)}@@CITATION_HL_END@@${marked.slice(range.end)}`;
  }
  return marked;
}

function renderMessageMarkdown(content: string, citations: CitationSource[]): string {
  const normalized = normalizeMarkdownForRender(content);
  let html = renderMarkdownToHtml(markAnswerHighlightRanges(normalized, citations));
  html = html
    .replace(/@@CITATION_HL_START@@/g, `<span class="answer-citation-highlight used">`)
    .replace(/@@CITATION_HL_END@@/g, "</span>");
  for (const citation of citations) {
    const label = citation.index || citations.indexOf(citation) + 1;
    const markerIds = citationMarkerIds(citation);
    const isUsed = citation.used || markerIds.some((markerId) => new RegExp(`\\[\\^?${escapeRegExpLiteral(markerId)}\\]`).test(normalized));
    const replacement = `<a class="citation-ref ${isUsed ? "used" : ""}" href="#citation-${escapeHtmlLiteral(citation.id)}">[${label}]</a>`;
    for (const markerId of markerIds) {
      for (const marker of [escapeHtmlLiteral(`[^${markerId}]`), escapeHtmlLiteral(`[${markerId}]`)]) {
        html = html.replace(new RegExp(escapeRegExpLiteral(marker), "g"), replacement);
      }
    }
  }
  return html;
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

function CitationList({ citations, content, tr, userId = "", baseUrl = "", citationStatus }: { citations: CitationSource[]; content: string; tr: TranslateFn; userId?: string; baseUrl?: string; citationStatus?: CitationStatus }) {
  if (!citations.length) {
    return citationStatus ? (
      <section className="citation-list">
        <div className="citation-list-title">{tr("Source references", "引用溯源")}</div>
        <p className="citation-empty-status" role="status">{citationStatus.message}</p>
      </section>
    ) : null;
  }
  const visible = citations.filter((citation) => citation.used || citation.source_highlight || citation.content || citationOpenUrl(citation, userId, baseUrl) || citation.doc_id || citationMetadataText(citation, "doc_id", "kn_doc_id", "doc_name", "filename", "source_path"));
  if (!visible.length) {
    return null;
  }
  return (
    <div className="citation-list">
      <div className="citation-list-title">{tr("Source references", "引用溯源")}</div>
      {visible.map((citation, index) => {
        const label = citation.index || index + 1;
        const title = citationDisplayTitle(citation);
        const sourceText = citation.content || citation.source_highlight || "";
        const highlight = citation.source_highlight || citation.content || "";
        const answerHighlights = collectAnswerHighlightsPrecise(content, citation);
        const openUrl = appendTextFragment(citationOpenUrl(citation, userId, baseUrl), highlight);
        const downloadUrl = citationDownloadUrl(citation, userId, baseUrl);
        const renderUrl = citationRenderUrl(citation, userId, baseUrl);
        return (
          <details key={citation.id} id={`citation-${citation.id}`} className={`citation-card ${citation.used ? "used" : ""}`}>
            <summary>
              <span>[{label}]</span>
              <strong>{title}</strong>
              {citation.type && <em>{citationTypeLabel(citation.type, tr)}</em>}
            </summary>
            {answerHighlights.length > 0 && (
              <div className="citation-answer">
                <span>{tr("Answer span", "回复片段")}</span>
                {answerHighlights.map((highlight) => (
                  <p key={highlight}>{highlight}</p>
                ))}
              </div>
            )}
            {sourceText && <blockquote>{textWithHighlight(sourceText, highlight)}</blockquote>}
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
  return <span className="send-stop-icon" aria-hidden="true" />;
}

function PaperclipIcon(): JSX.Element {
  return (
    <svg viewBox="0 0 24 24" aria-hidden="true">
      <path d="M21 11.5L12.2 20.3A6 6 0 0 1 3.7 11.8L13 2.5A4 4 0 0 1 18.7 8.2L8.8 18.1A2 2 0 0 1 6 15.3L14.4 6.9" />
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
      <path d="M12 14A4 4 0 0 0 16 10V6A4 4 0 0 0 8 6V10A4 4 0 0 0 12 14Z" />
      <path d="M5 10A7 7 0 0 0 19 10" />
      <path d="M12 17V21" />
      <path d="M9 21H15" />
    </svg>
  );
}

function PhoneIcon(): JSX.Element {
  return (
    <svg viewBox="0 0 24 24" aria-hidden="true">
      <path d="M6 5L9 4L12 9L10 11C11.2 13.4 12.6 14.8 15 16L17 14L22 17L21 20C20.5 21.2 19.4 22 18 22C9.2 21 3 14.8 2 6C2 4.6 2.8 3.5 4 3L6 5Z" />
    </svg>
  );
}

export default function ChatPage({ api, userId, active = true, openedSession, openAgent, projects, tr }: ChatPageProps): JSX.Element {
  const [generatedFilesPanel, setGeneratedFilesPanel] = useState<{ scope: string; file?: GeneratedFile }>();
  const [agents, setAgents] = useState<string[]>([]);
  const [agentConfigs, setAgentConfigs] = useState<Record<string, Record<string, unknown>>>({});
  const [selectedAgent, setSelectedAgent] = useState(() => readStoredChatAgent() || "loop_agent");
  const [availability, setAvailability] = useState<ChatAvailability>();
  const [agentsLoaded, setAgentsLoaded] = useState(false);
  const [sendRestriction, setSendRestriction] = useState<ToolRestriction>();
  const [chatLanguage, setChatLanguage] = useState<"Chinese" | "English" | "Cantonese" | "Auto">("Chinese");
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
  const [optimisticMessages, setOptimisticMessages] = useState<UiMessage[]>([]);
  const [prompt, setPrompt] = useState("");

  const [voiceResponse, setVoiceResponse] = useState(false);
  const [streamingReply, setStreamingReply] = useState(emptyReply);
  const { content: streamingAssistant, reasoning: streamingReasoning, events: streamingToolEvents } = streamingReply;
  const [streamingCitations, setStreamingCitations] = useState<CitationSource[]>([]);
  const [streamingCitationStatus, setStreamingCitationStatus] = useState<CitationStatus>();
  const [streamingFollowupQuestions, setStreamingFollowupQuestions] = useState<FollowupQuestion[]>([]);

  const [isSending, setIsSending] = useState(false);
  const [backgroundBusy, setBackgroundBusy] = useState(false);
  const [isStopping, setIsStopping] = useState(false);
  const [isAudioPlaying, setIsAudioPlaying] = useState(false);
  const [isUploadingAttachment, setIsUploadingAttachment] = useState(false);
  const [historyLoading, setHistoryLoading] = useState(true);
  const [error, setError] = useState("");
  const [, setNotice] = useState("");
  const [copiedMessageId, setCopiedMessageId] = useState("");
  const [exportingMessageId, setExportingMessageId] = useState("");
  const [isRecording, setIsRecording] = useState(false);
  const recorderRef = useRef<MicCaptureContext | null>(null);
  const [voiceBlob, setVoiceBlob] = useState<Blob | null>(null);
  const [voiceReadySeconds, setVoiceReadySeconds] = useState(0);

  const [callActive, setCallActive] = useState(false);
  const [callConnecting, setCallConnecting] = useState(false);
  const [biStatus, setBiStatus] = useState("Ready");
  const [biMessages, setBiMessages] = useState<UiMessage[]>([]);
  const [callPrompt, setCallPrompt] = useState("");
  const [useEmotion, setUseEmotion] = useState(false);

  const wsRef = useRef<WebSocket | null>(null);
  const realtimeMicRef = useRef<RealtimeMicContext | null>(null);
  const playerRef = useRef<PcmPlayer>(new PcmPlayer());
  const activeChatAbortRef = useRef<AbortController | null>(null);
  const activeAudioRef = useRef<HTMLAudioElement | null>(null);
  const activeAudioUrlRef = useRef("");
  const audioPlayingTimerRef = useRef<number | null>(null);
  const messagesPaneRef = useRef<HTMLElement | null>(null);
  const followLatest = useRef(true);
  const historyLoadSeqRef = useRef(0);
  const selectedSessionRef = useRef(selectedSession);
  const openedSessionIdRef = useRef("");
  const historyAgentNameRef = useRef("");
  const explicitAgentRef = useRef("");
  const agentLoadSeqRef = useRef(0);
  const pendingHistoryAgentSessionRef = useRef("");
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
  const visibleMessages = useMemo(
    () => (callActive ? [...historyMessages, ...biMessages] : [...historyMessages, ...optimisticMessages]),
    [biMessages, callActive, historyMessages, optimisticMessages],
  );
  const runBusy = isSending || backgroundBusy || isAudioPlaying || isStopping;

  useEffect(() => {
    try { window.sessionStorage.setItem(`tasi:chat-session:${userId}`, selectedSession); } catch { /* Storage may be unavailable. */ }
  }, [userId, selectedSession]);

  useEffect(() => {
    setGeneratedFilesPanel(undefined);
  }, [active, selectedSession, userId]);

  useEffect(() => () => {
    activeChatAbortRef.current?.abort();
    activeChatAbortRef.current = null;
    setIsSending(false); setIsStopping(false); setBackgroundBusy(false);
  }, [selectedSession, userId]);
  const showWaitingIndicator = isSending && !streamingAssistant.trim() && !streamingReasoning.trim() && streamingToolEvents.length === 0;
  const hasStreamingAssistantBubble =
    isSending || Boolean(streamingAssistant.trim()) || Boolean(streamingReasoning.trim()) || streamingToolEvents.length > 0;
  const selectedAgentConfig = agentConfigs[selectedAgent] || {};
  const selectedAgentClass = String(selectedAgentConfig.agent_class || "");
  const isLiveAgent = selectedAgentClass === "LiveAgent";
  const restricted = availability && availability.tool_status !== "ready";
  const blocked = chatRestriction(availability, selectedAgent);
  const qaAgent = useMemo(() => preferredQaAgent(availability, agentConfigs, selectedAgent,
    restricted ? readStoredChatAgent() : ""), [availability, agentConfigs, restricted, selectedAgent]);
  const sendingDisabled = !agentsLoaded || !!blocked || (!!restricted && historyLoading);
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

  const startBlankSession = useCallback((sessionListMode: "append" | "replace" = "append", sessionId = createSessionUuid(), keepText = false): string => {
    historyLoadSeqRef.current += 1;
    openedSessionIdRef.current = "";
    historyAgentNameRef.current = "";
    explicitAgentRef.current = "";
    setSendRestriction(undefined);
    pendingHistoryAgentSessionRef.current = "";
    selectedSessionRef.current = sessionId;
    setExtraSessions((prev) => (sessionListMode === "replace" ? [sessionId] : prev.includes(sessionId) ? prev : [...prev, sessionId]));
    setSelectedSession(sessionId);
    setRecords([]);
    setHistoryLoading(false);
    setOptimisticMessages([]);
    setBiMessages([]);
    setStreamingReply(emptyReply);
    if (!keepText) setPrompt("");
    setCallPrompt("");
    setError("");
    setNotice("");
    setVoiceBlob(null);
    setVoiceReadySeconds(0);
    return sessionId;
  }, []);

  const restoreHistoryAgent = useCallback((historyRecords: HistoryRecord[]) => {
    const name = historyAgentName(historyRecords);
    if (!name) return;
    historyAgentNameRef.current = name;
    const resolved = resolveHistoryAgent(name, agentConfigsRef.current);
    setSelectedAgent(resolved);
    setAgents((previous) => previous.includes(resolved) ? previous : [...previous, resolved]);
    storeChatAgent(resolved);
  }, []);

  const refreshAgents = useCallback(async () => {
    const seq = ++agentLoadSeqRef.current;
    try {
      const result = await api.getAgents(userId);
      if (seq !== agentLoadSeqRef.current || userId !== activeUserIdRef.current) return;
      if (!isApiSuccess(result)) {
        throw new Error(result.result_message || "Failed to load agents");
      }
      const visibleAgents = Object.fromEntries(
        Object.entries(result.agents || {}).filter(([, config]) => !isHiddenChatAgent(config)),
      );
      const names = Object.keys(visibleAgents).sort();
      const fallback = names.length ? names : ["loop_agent"];
      agentConfigsRef.current = visibleAgents;
      setAgentConfigs(visibleAgents);
      setAvailability(result.chat_availability);
      setAgentsLoaded(true);
      setAgents(fallback);
      const historyName = historyAgentNameRef.current && resolveHistoryAgent(historyAgentNameRef.current, visibleAgents);
      if (result.chat_availability && result.chat_availability.tool_status !== "ready") {
        // Do not replace an explicit selection or a draft when availability changes during polling.
        if (historyName && !explicitAgentRef.current) setSelectedAgent(historyName);
      } else {
        setSelectedAgent((prev) => chooseChatAgent(fallback, visibleAgents, historyName || prev));
      }
    } catch {
      if (seq !== agentLoadSeqRef.current || userId !== activeUserIdRef.current) return;
      const hasAgents = Object.keys(agentConfigsRef.current).length > 0;
      if (hasAgents) return;
      setAgentsLoaded(true);
      if (historyAgentNameRef.current) {
        const name = resolveHistoryAgent(historyAgentNameRef.current, agentConfigsRef.current);
        setAgents((previous) => previous.includes(name) ? previous : [...previous, name]);
        setSelectedAgent(name);
      } else {
        setAgentConfigs({});
        setAgents(["loop_agent"]);
        setSelectedAgent((prev) => chooseChatAgent(["loop_agent"], {}, prev));
      }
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
      if (pendingHistoryAgentSessionRef.current === sessionId) {
        restoreHistoryAgent(historyAgentName(nextRecords) ? nextRecords : fallbackRecords);
        pendingHistoryAgentSessionRef.current = "";
      }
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
      if (pendingHistoryAgentSessionRef.current === sessionId) {
        restoreHistoryAgent(fallbackRecords);
        pendingHistoryAgentSessionRef.current = "";
      }
      return false;
    } finally {
      if (historyLoadSeqRef.current === loadSeq && selectedSessionRef.current === sessionId) {
        setHistoryLoading(false);
      }
    }
  }, [api, restoreHistoryAgent, userId]);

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
    setError("");
    explicitAgentRef.current = "";
    setSendRestriction(undefined);
    openedSessionIdRef.current = sessionId;
    pendingHistoryAgentSessionRef.current = sessionId;
    historyAgentNameRef.current = "";
    restoreHistoryAgent(snapshotRecords);
    selectedSessionRef.current = sessionId;
    setExtraSessions((prev) => (prev.includes(sessionId) ? prev : [...prev, sessionId]));
    setSelectedSession(sessionId);
    setRecords(snapshotRecords);
    setOptimisticMessages([]);
    setBiMessages([]);
    setStreamingReply(emptyReply);
    setStreamingCitations([]);
    setStreamingCitationStatus(undefined);
    setStreamingFollowupQuestions([]);
    void loadHistoryForSession(sessionId, snapshotRecords);
  }, [loadHistoryForSession, openedSession, restoreHistoryAgent, startBlankSession]);

  const appendHistory = useCallback(
    async (type: string, text: string, extra?: Record<string, unknown>) => {
      const content = String(text || "").trim();
      if (!content) {
        return;
      }
      await api.appendHistory({
        userId,
        type,
        text: content,
        sessionId: selectedSession,
        agentName: selectedAgent,
        source: "webui_chat",
        extra,
      });
    },
    [api, selectedAgent, selectedSession, userId],
  );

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
  }, []);

  const openDocumentPicker = useCallback(() => {
    if (isSending || isUploadingAttachment || callActive) {
      return;
    }
    if (documentInputRef.current) {
      documentInputRef.current.value = "";
      documentInputRef.current.click();
    }
  }, [callActive, isSending, isUploadingAttachment]);

  const openImagePicker = useCallback(() => {
    if (isSending || isUploadingAttachment || callActive) {
      return;
    }
    if (imageInputRef.current) {
      imageInputRef.current.value = "";
      imageInputRef.current.click();
    }
  }, [callActive, isSending, isUploadingAttachment]);

  const uploadChatAttachments = useCallback(
    async (files: File[]) => {
      if (!files.length || isUploadingAttachment) {
        return;
      }

      setError("");
      setNotice("");
      setIsUploadingAttachment(true);

      try {
        const result = await api.uploadDocs(userId, files);
        if (!isApiSuccess(result)) {
          throw new Error(result.result_message || "Upload failed");
        }

        const docIds = result.doc_ids || [];
        if (docIds.length !== files.length) {
          throw new Error(tr("Upload response did not match selected files.", "上传返回的文件数量与选择文件不一致。"));
        }

        const attachments: ChatAttachment[] = files.map((file, index) => {
          const docId = docIds[index];
          return {
            doc_id: docId,
            filename: file.name,
            kind: isImageFile(file) ? "image" : "document",
            size_bytes: file.size,
            mime_type: file.type || undefined,
            render_url: api.fileRenderUrl(userId, { docId }),
            download_url: api.fileDownloadUrl(userId, { docId }),
          };
        });

        const text = `${tr("Uploaded attachments", "已上传附件")}:\n${attachments.map((item) => `- ${item.filename}`).join("\n")}`;
        const extraAttachments = attachments as unknown as Array<Record<string, unknown>>;
        const extra = { attachments: extraAttachments };
        setOptimisticMessages((prev) => [...prev, { id: uuid(), role: "user", content: text, extra }]);
        await appendHistory("user_text", text, extra);
        const contextResult = await api.addDocsToSessionContext(userId, selectedSession, docIds, extraAttachments);
        const failedDocs = (contextResult.docs || []).filter((doc) => doc.status === "failed");
        if (failedDocs.length > 0) {
          setNotice(
            `${tr("Uploaded, but some files were not parsed into session context:", "已上传，但部分文件未能解析到会话上下文：")} ${failedDocs
              .map((doc) => doc.filename || doc.doc_id || "document")
              .join(", ")}`,
          );
        } else {
          setNotice(tr("Attachment uploaded and added to this session context.", "附件已上传并加入当前会话上下文。"));
        }
        await refreshSessions();
        await refreshHistory();
        setOptimisticMessages([]);
      } catch (e) {
        setError(chatActionError(e, tr, tr("File upload failed. Please try again.", "文件上传失败，请重试。")));
      } finally {
        setIsUploadingAttachment(false);
      }
    },
    [api, appendHistory, isUploadingAttachment, refreshHistory, refreshSessions, selectedSession, tr, userId],
  );

  const startOneShotRecorder = useCallback(async () => {
    setError("");
    setNotice("");
    if (isRecording || isSending || isUploadingAttachment) {
      return;
    }
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true, video: false });
      if (!voicePressActiveRef.current) {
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

      if (!voicePressActiveRef.current) {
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
  }, [isRecording, isSending, isUploadingAttachment]);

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
    activeChatAbortRef.current?.abort();
    stopActiveAudioPlayback();
    try {
      await Promise.all([cancellation, stopOneShotRecorder()]);
    } catch (err) {
      if (selectedSessionRef.current === selectedSession) setError(chatActionError(err, tr,
        tr("Could not confirm that the task stopped. Check its status.", "未能确认任务是否已停止，请检查任务状态。")));
    } finally {
      if (selectedSessionRef.current === selectedSession) setIsStopping(false);
    }
  }, [api, userId, selectedSession, isStopping, runBusy, stopActiveAudioPlayback, stopOneShotRecorder, tr]);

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
  }, []);

  const sendTextMessage = useCallback(async (queueLiveTask = false) => {
    const text = prompt.trim();
    if (!text || runBusy || sendingDisabled) {
      return;
    }

    setSendRestriction(undefined);
    setError("");
    setNotice("");
    setIsSending(true);
    setStreamingReply(emptyReply);
    setStreamingCitations([]);
    setStreamingCitationStatus(undefined);
    stopActiveAudioPlayback();
    setPrompt("");
    const visibleSnapshot = visibleMessages;
    const optimisticUserId = uuid();
    let submissionStarted = false;
    setOptimisticMessages((prev) => [...prev, { id: optimisticUserId, role: "user", content: text }]);
    const controller = new AbortController();
    activeChatAbortRef.current = controller;
    let reply = emptyReply;
    let assistantCitations: CitationSource[] = [];
    let assistantCitationStatus: CitationStatus | undefined;
    let assistantFollowupQuestions: FollowupQuestion[] = [];
    let audioChunkCount = 0;

    try {
      const historyResult = await api.getHistory(userId, selectedSession, 100);
      if (!isApiSuccess(historyResult)) throw new Error("Could not load conversation");
      const history = (historyResult.records || []) as unknown as Array<Record<string, unknown>>;

      submissionStarted = true;
      await api.streamChat(
        {
          user_id: userId,
          session_id: selectedSession,
          agent_name: selectedAgent,
          text,
          queueLiveTask,
          history,
          language: chatLanguage,
          agentArgs: ragSessionAgentArgs,
          response_type: voiceResponse ? "mixed" : "text",
        },
        (response: AppResponseMessage) => {
          if (controller.signal.aborted || selectedSessionRef.current !== selectedSession) {
            return;
          }
          const chunk = response.chunk_message;
          const content = String(chunk.content ?? "");
          if (!content) {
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

          if (chunk.chunk_type === "final_chunk" && chunk.data_type === "audio") {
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

      if (audioChunkCount > 0) {
        scheduleStreamingAudioEnd();
      } else if (voiceResponse) {
        setNotice(tr("Text reply completed, but no voice audio was returned. Check TTS settings.", "文字回复已完成，但没有收到语音音频。请检查 TTS 配置。"));
      }

      const completedAt = new Date().toISOString();
      const fallbackRecords: HistoryRecord[] = [
        ...uiMessagesToHistoryRecords(visibleSnapshot, userId, selectedSession, selectedAgent),
        {
          time: completedAt,
          type: "user_text",
          text,
          role: "user",
          user_id: userId,
          session_id: selectedSession,
          agent_name: selectedAgent,
          source: "webui_fallback",
        },
        ...(reply.content.trim() || reply.events.length
          ? [
              {
                time: completedAt,
                type: "final_result",
                text: reply.content,
                role: "assistant",
                reasoning_content: reply.reasoning,
                user_id: userId,
                session_id: selectedSession,
                agent_name: selectedAgent,
                source: "webui_fallback",
                extra: { ...buildAssistantExtra(assistantCitations, assistantFollowupQuestions, assistantCitationStatus), processEvents: reply.events },
              } as HistoryRecord,
            ]
          : []),
      ];
      await refreshSessions();
      await loadHistoryForSession(selectedSession, fallbackRecords);
      setOptimisticMessages([]);
    } catch (e) {
      if (selectedSessionRef.current !== selectedSession) return;
      if (isAbortLikeError(e) || controller.signal.aborted) {
        setNotice("");
        const interruptedAt = new Date().toISOString();
        const fallbackRecords: HistoryRecord[] = [
          ...uiMessagesToHistoryRecords(visibleSnapshot, userId, selectedSession, selectedAgent),
          {
            time: interruptedAt,
            type: "user_text",
            text,
            role: "user",
            user_id: userId,
            session_id: selectedSession,
            agent_name: selectedAgent,
            source: "webui_interrupted",
          },
          ...(reply.content.trim() || reply.events.length
            ? [
                {
                  time: interruptedAt,
                  type: "final_result",
                  text: reply.content,
                  role: "assistant",
                  reasoning_content: reply.reasoning,
                  user_id: userId,
                  session_id: selectedSession,
                  agent_name: selectedAgent,
                  source: "webui_interrupted",
                  extra: { ...buildAssistantExtra(assistantCitations, assistantFollowupQuestions, assistantCitationStatus), processEvents: reply.events },
                } as HistoryRecord,
              ]
            : []),
        ];
        await refreshSessions();
        await loadHistoryForSession(selectedSession, fallbackRecords);
        setOptimisticMessages([]);
      } else if (!submissionStarted || /^Error: HTTP 429:/.test(String(e)) && !reply.content && !reply.events.length) {
        setOptimisticMessages(previous => previous.filter(message => message.id !== optimisticUserId));
        setPrompt(draft => draft || prompt);
        setError(chatActionError(e, tr, tr("Message not sent. Your draft is saved. Please try again.",
          "消息未发送，已保留草稿，请稍后重试。")));
      } else if (/^Error: HTTP 409:/.test(String(e)) && !reply.content && !reply.events.length) {
        setOptimisticMessages((previous) => previous.filter((message) => message.id !== optimisticUserId));
        setPrompt((draft) => draft || text);
        setError(tr("The previous run is still stopping. Your message is ready to resend.", "上一轮任务正在停止，待发送的消息已保留。"));
      } else {
        if (reply.content.trim() || reply.events.length) {
          setOptimisticMessages((previous) => [...previous, { id: uuid(), role: "assistant", content: reply.content, reasoningContent: reply.reasoning, toolEvents: reply.events, extra: buildAssistantExtra(assistantCitations, assistantFollowupQuestions, assistantCitationStatus) }]);
        }
        const reason = toolFailure(e);
        if (reason) {
          setSendRestriction(reason);
          if (!reply.content.trim() && !reply.events.length) {
            setOptimisticMessages(previous => previous.filter(message => message.id !== optimisticUserId));
            setPrompt(draft => draft || prompt);
          }
        } else setError(sendFailureMessage(e, tr));
      }
    } finally {
      if (activeChatAbortRef.current !== controller) return;
      if (activeChatAbortRef.current === controller) {
        activeChatAbortRef.current = null;
      }
      setIsSending(false);
      setStreamingReply(emptyReply);
      setStreamingCitations([]);
      setStreamingCitationStatus(undefined);
      setStreamingFollowupQuestions([]);
    }
  }, [api, appendHistory, chatLanguage, enqueueStreamingPcmAudio, loadHistoryForSession, prompt, ragSessionAgentArgs, refreshHistory, refreshSessions, runBusy, scheduleStreamingAudioEnd, selectedAgent, selectedSession, sendingDisabled, stopActiveAudioPlayback, tr, userId, visibleMessages, voiceResponse]);

  const sendVoiceBlobMessage = useCallback(async (blob: Blob) => {
    if (!blob || runBusy || sendingDisabled) {
      return;
    }

    setSendRestriction(undefined);
    setError("");
    setNotice("");
    setIsSending(true);
    setStreamingReply(emptyReply);
    setStreamingCitations([]);
    setStreamingCitationStatus(undefined);
    stopActiveAudioPlayback();
    const visibleSnapshot = visibleMessages;
    const controller = new AbortController();
    activeChatAbortRef.current = controller;
    let asrText = "";
    let asrMessageId = "";
    let reply = emptyReply;
    let assistantCitations: CitationSource[] = [];
    let assistantCitationStatus: CitationStatus | undefined;
    let assistantFollowupQuestions: FollowupQuestion[] = [];
    let audioChunkCount = 0;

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
          if (controller.signal.aborted || selectedSessionRef.current !== selectedSession) {
            return;
          }
          const chunk = response.chunk_message;
          const content = String(chunk.content ?? "");
          if (!content) {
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

          if (chunk.chunk_type === "final_chunk" && chunk.data_type === "audio") {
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

      if (audioChunkCount > 0) {
        scheduleStreamingAudioEnd();
      } else if (voiceResponse) {
        setNotice(tr("Text reply completed, but no voice audio was returned. Check TTS settings.", "文字回复已完成，但没有收到语音音频。请检查 TTS 配置。"));
      }

      setVoiceBlob(null);
      setVoiceReadySeconds(0);
      const completedAt = new Date().toISOString();
      const fallbackRecords: HistoryRecord[] = [
        ...uiMessagesToHistoryRecords(visibleSnapshot, userId, selectedSession, selectedAgent),
        ...(asrText.trim()
          ? [
              {
                time: completedAt,
                type: "user_text",
                text: asrText,
                role: "user",
                user_id: userId,
                session_id: selectedSession,
                agent_name: selectedAgent,
                source: "webui_fallback",
              } as HistoryRecord,
            ]
          : []),
        ...(reply.content.trim() || reply.events.length
          ? [
              {
                time: completedAt,
                type: "final_result",
                text: reply.content,
                role: "assistant",
                reasoning_content: reply.reasoning,
                user_id: userId,
                session_id: selectedSession,
                agent_name: selectedAgent,
                source: "webui_fallback",
                extra: { ...buildAssistantExtra(assistantCitations, assistantFollowupQuestions, assistantCitationStatus), processEvents: reply.events },
              } as HistoryRecord,
            ]
          : []),
      ];
      await refreshSessions();
      await loadHistoryForSession(selectedSession, fallbackRecords);
      setOptimisticMessages([]);
    } catch (e) {
      if (selectedSessionRef.current !== selectedSession) return;
      if (isAbortLikeError(e) || controller.signal.aborted) {
        setNotice("");
        const interruptedAt = new Date().toISOString();
        const fallbackRecords: HistoryRecord[] = [
          ...uiMessagesToHistoryRecords(visibleSnapshot, userId, selectedSession, selectedAgent),
          ...(asrText.trim()
            ? [
                {
                  time: interruptedAt,
                  type: "user_text",
                  text: asrText,
                  role: "user",
                  user_id: userId,
                  session_id: selectedSession,
                  agent_name: selectedAgent,
                  source: "webui_interrupted",
                } as HistoryRecord,
              ]
            : []),
          ...(reply.content.trim() || reply.events.length
            ? [
                {
                  time: interruptedAt,
                  type: "final_result",
                  text: reply.content,
                  role: "assistant",
                  reasoning_content: reply.reasoning,
                  user_id: userId,
                  session_id: selectedSession,
                  agent_name: selectedAgent,
                  source: "webui_interrupted",
                  extra: { ...buildAssistantExtra(assistantCitations, assistantFollowupQuestions, assistantCitationStatus), processEvents: reply.events },
                } as HistoryRecord,
              ]
            : []),
        ];
        await refreshSessions();
        await loadHistoryForSession(selectedSession, fallbackRecords);
        setOptimisticMessages([]);
      } else {
        if (reply.content.trim() || reply.events.length) {
          setOptimisticMessages((previous) => [...previous, { id: uuid(), role: "assistant", content: reply.content, reasoningContent: reply.reasoning, toolEvents: reply.events, extra: buildAssistantExtra(assistantCitations, assistantFollowupQuestions, assistantCitationStatus) }]);
        }
        const reason = toolFailure(e);
        if (reason) setSendRestriction(reason);
        else setError(sendFailureMessage(e, tr, true));
      }
    } finally {
      if (activeChatAbortRef.current !== controller) return;
      if (activeChatAbortRef.current === controller) {
        activeChatAbortRef.current = null;
      }
      setIsSending(false);
      setStreamingReply(emptyReply);
      setStreamingCitations([]);
      setStreamingCitationStatus(undefined);
      setStreamingFollowupQuestions([]);
    }
  }, [api, appendHistory, chatLanguage, enqueueStreamingPcmAudio, loadHistoryForSession, ragSessionAgentArgs, refreshHistory, refreshSessions, runBusy, scheduleStreamingAudioEnd, selectedAgent, selectedSession, sendingDisabled, stopActiveAudioPlayback, tr, userId, visibleMessages, voiceResponse]);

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

      ws.onclose = () => {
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
    const ws = wsRef.current;
    if (!ws || ws.readyState !== WebSocket.OPEN || !text || sendingDisabled) {
      return;
    }

    await flushBiAssistant();

    setBiMessages((prev) => [...prev, { id: uuid(), role: "user", content: text }]);
    setCallPrompt("");

    biCurrentAssistantRef.current = emptyReply;
    biAssistantMsgIdRef.current = null;
    biFinalLoggedRef.current = false;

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
        message: {
          text,
        },
        history: [],
      }),
    );
  }, [callPrompt, chatLanguage, flushBiAssistant, ragSessionAgentArgs, selectedAgent, selectedSession, sendingDisabled, useEmotion, userId]);

  useEffect(() => {
    return () => {
      activeChatAbortRef.current?.abort();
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

  const changeAgent = async (agentName: string, projectId?: string, fromPicker = false): Promise<void> => {
    if (!agentName) return;
    if (agentName === selectedAgent) {
      explicitAgentRef.current = agentName;
      return;
    }
    let nextSession: string | undefined;
    const keepText = fromPicker && !!(restriction || chatRestriction(availability, agentName)) && !runBusy;
    const keepDraft = !!projectId && !visibleMessages.length && !runBusy && !callActive && !callConnecting;
    if (projectId && !keepDraft) {
      try {
        nextSession = (await api.createProjectSession(projectId)).session_id;
      } catch (err) {
        setError(chatActionError(err, tr, tr("Could not start a conversation. Please try again.", "会话创建失败，请重试。")));
        return;
      }
    }
    activeChatAbortRef.current?.abort();
    activeChatAbortRef.current = null;
    stopActiveAudioPlayback();
    await stopOneShotRecorder();
    if (callActive || callConnecting || wsRef.current) {
      await stopVoiceCall();
    }
    storeChatAgent(agentName);
    setSelectedAgent(agentName);
    if (!keepDraft) {
      const opened = startBlankSession("append", nextSession, keepText);
      setSessionProject({ session: opened, projectId: projectId || null });
    }
    explicitAgentRef.current = agentName;
    setSendRestriction(undefined);
    setNotice(tr("New session started for selected agent.", "已为所选 Agent 开启新会话。"));
  };

  useEffect(() => {
    if (!openAgent?.name) {
      return;
    }
    void changeAgent(openAgent.name);
  }, [openAgent?.name, openAgent?.nonce]);

  useEffect(() => {
    // Pick a usable default only for an untouched conversation. A restored tab
    // may still be waiting for history when the agents request finishes.
    if (!active || !restricted || selectedSessionRef.current !== selectedSession || historyLoading
      || historyAgentNameRef.current || explicitAgentRef.current
      || pendingHistoryAgentSessionRef.current || runBusy || prompt || voiceBlob || callPrompt
      || isRecording || callActive || callConnecting || isUploadingAttachment || optimisticMessages.length) return;
    if (records.length) {
      restoreHistoryAgent(records);
      return;
    }
    if (openedSessionIdRef.current) return;
    const next = qaAgent || chooseChatAgent(agents, agentConfigs, selectedAgent);
    if (next !== selectedAgent) setSelectedAgent(next);
  }, [active, restricted, historyLoading, selectedSession, records, runBusy, prompt, voiceBlob, callPrompt, isRecording,
      callActive, callConnecting, isUploadingAttachment, optimisticMessages, qaAgent, selectedAgent, agents, agentConfigs, restoreHistoryAgent]);

  const clearCurrentSession = async (): Promise<void> => {
    try {
      await api.deleteHistory(userId, selectedSession, true);
      setRecords([]);
      await refreshHistory();
      setOptimisticMessages([]);
      setBiMessages([]);
      setNotice(`已清空会话: ${selectedSession}`);
    } catch (e) {
      setError(chatActionError(e, tr, tr("Could not clear the conversation. Please try again.", "清空会话失败，请重试。")));
    }
  };

  const copyMessage = useCallback(
    async (message: UiMessage) => {
      try {
        await copyTextToClipboard(message.content);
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
        const normalized = normalizeMarkdownForRender(message.content);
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
        <label>
          Agent
          <select value={selectedAgent} onChange={(e) => void changeAgent(e.target.value, currentProject?.id, true)}>
            {restricted && !agents.includes(selectedAgent) && <option value={selectedAgent}>{selectedAgent}</option>}
            {agents.map((agent) => (
              <option key={agent} value={agent}>
                {agent}
              </option>
            ))}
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
        <button className="btn-danger" onClick={() => void clearCurrentSession()}>{tr("Clear", "清空")}</button>
      </div>
      <GeneratedFilesDrawer key={generatedFilesScope} api={api} userId={userId} sessionId={selectedSession} tr={tr}
        open={generatedFilesOpen} file={generatedFilesOpen ? generatedFilesPanel.file : undefined}
        onSelect={openGeneratedFiles} onClose={() => setGeneratedFilesPanel(undefined)}
        refreshKey={`${runBusy}:${records.length}`} />
      <Modal open={active && newSessionProject !== undefined} destroyOnHidden title={tr("New conversation", "新建会话")}
        onCancel={() => { if (!newSessionBusy) setNewSessionProject(undefined); }}
        onOk={() => void createSession(newSessionProject || "")} okText={tr("Create", "创建")} confirmLoading={newSessionBusy}>
        {newSessionError && <Alert type="error" message={newSessionError} />}
        <Select aria-label={tr("Project", "项目")} value={newSessionProject} onChange={setNewSessionProject}
          style={{ width: "100%" }} options={[{ value: "", label: tr("No project", "无项目") },
            ...projects.map(({ id, name }) => ({ value: id, label: name }))]} />
      </Modal>
      <BackgroundRunPanel api={api} userId={userId} sessionId={selectedSession} active={active} streamingInMain={isSending} onBusy={setBackgroundBusy} onComplete={refreshHistory} tr={tr}
        renderReplay={(reply) => <MessageTimeline content={reply.content} events={reply.events} tr={tr} baseUrl={api.baseUrl} userId={userId} onPreviewFile={openGeneratedFiles} />} />
      <LiveTaskPanel key={JSON.stringify([userId, selectedSession])} api={api} userId={userId} sessionId={selectedSession}
        active={active} liveAgent={isLiveAgent} sending={isSending} tr={tr} conversationTraceCount={conversationTrace.length}
        onPreviewFile={openGeneratedFiles}
        conversationTrace={<ToolTraceBlock events={conversationTrace} tr={tr} baseUrl={api.baseUrl} userId={userId} />}>
        <section className="chat-messages-pane chat-panel" ref={messagesPaneRef} onScroll={(event) => {
          const pane = event.currentTarget;
          followLatest.current = pane.scrollHeight - pane.scrollTop - pane.clientHeight <= 48;
        }}>
          <div className="message-list">
            {visibleMessages.map((message) => {
              const links = extractArtifactLinks(message.content, { baseUrl: api.baseUrl, userId, extra: message.extra });
              if (message.role === "assistant") {
                links.renderUrls = links.renderUrls.filter((url) => !generatedFileFromUrl(url, api.baseUrl, userId));
                links.downloadUrls = links.downloadUrls.filter((url) => !generatedFileFromUrl(url, api.baseUrl, userId));
              }
              const attachments = attachmentsFromExtra(message.extra);
              const citations = citationsFromExtra(message.extra);
              const followupQuestions = followupQuestionsFromExtra(message.extra);
              const hasArtifactPreview = links.renderUrls.length > 0;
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
                      citations={citations} tr={tr} baseUrl={api.baseUrl} userId={userId}
                      onPreviewFile={message.role === "assistant" ? openGeneratedFiles : undefined} />
                    {message.role === "assistant" && <CitationList citations={citations} content={message.content} tr={tr} userId={userId} baseUrl={api.baseUrl} citationStatus={parseCitationStatus({ citation_status: message.extra?.citation_status })} />}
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
                        {links.renderUrls.map((url) => (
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
                          {links.renderUrls.map((fullUrl, index) => {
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
                    citations={streamingCitations} tr={tr} baseUrl={api.baseUrl} userId={userId} />
                  {showWaitingIndicator && (
                    <div className="typing-indicator in-message" aria-live="polite" aria-label={tr("Waiting for assistant", "等待助手回复")}>
                      <span />
                      <span />
                      <span />
                    </div>
                  )}
                  <CitationList citations={streamingCitations} content={streamingAssistant} tr={tr} userId={userId} baseUrl={api.baseUrl} citationStatus={streamingCitationStatus} />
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
              if (files.length > 0) {
                void uploadChatAttachments(files);
              }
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
              if (files.length > 0) {
                void uploadChatAttachments(files);
              }
            }}
          />
          {(error || restrictionHint || isUploadingAttachment || isRecording || callConnecting) && (
            <div className={`chat-status-line ${error ? "error" : ""}`}>
              {error || restrictionHint ||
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
              <div className="chat-input-shell">
                <textarea
                  rows={2}
                  value={callPrompt}
                  onChange={(e) => setCallPrompt(e.target.value)}
                  onKeyDown={(event) => {
                    if (event.key !== "Enter" || event.shiftKey || event.nativeEvent.isComposing) {
                      return;
                    }
                    event.preventDefault();
                    if (callPrompt.trim()) {
                      void sendCallText();
                    }
                  }}
                  placeholder={tr("Enter to send, Shift+Enter for newline", "Enter 发送，Shift+Enter 换行")}
                />
                <div className="chat-input-actions">
                  <button className="icon-button btn-primary" disabled={sendingDisabled} onClick={() => void sendCallText()} title={tr("Send Text", "发送文字")} aria-label={tr("Send Text", "发送文字")}>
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
                </div>
              </div>
            </div>
          ) : (
            <div className="chat-input-composer">
              <div className="chat-input-shell">
                <textarea
                  ref={promptTextareaRef}
                  rows={2}
                  value={prompt}
                  onChange={(e) => setPrompt(e.target.value)}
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
                    if (prompt.trim()) {
                      void sendTextMessage();
                    } else if (voiceBlob) {
                      void sendVoiceMessage();
                    }
                  }}
                  placeholder={tr("Type a question. Enter to send, Shift+Enter for newline", "输入问题。Enter 发送，Shift+Enter 换行")}
                />
                <div className="chat-input-attachments">
                  <button
                    className="icon-button"
                    disabled={runBusy || isUploadingAttachment}
                    onClick={() => openDocumentPicker()}
                    title={isUploadingAttachment ? tr("Uploading...", "上传中...") : tr("Upload Document", "上传文档")}
                    aria-label={isUploadingAttachment ? tr("Uploading...", "上传中...") : tr("Upload Document", "上传文档")}
                  >
                    <PaperclipIcon />
                  </button>
                  <button
                    className="icon-button"
                    disabled={runBusy || isUploadingAttachment}
                    onClick={() => openImagePicker()}
                    title={isUploadingAttachment ? tr("Uploading...", "上传中...") : tr("Upload Image", "上传图片")}
                    aria-label={isUploadingAttachment ? tr("Uploading...", "上传中...") : tr("Upload Image", "上传图片")}
                  >
                    <ImageIcon />
                  </button>
                </div>
                <div className="chat-input-actions">
                  <button
                    className={`icon-button ${runBusy ? "btn-stop chat-stop-response" : "btn-primary"}`}
                    disabled={runBusy ? isStopping : sendingDisabled || isUploadingAttachment || (!prompt.trim() && !voiceBlob)}
                    onClick={() => {
                      if (runBusy) {
                        void stopCurrentResponse();
                        return;
                      }
                      void (prompt.trim() ? sendTextMessage() : sendVoiceMessage());
                    }}
                    title={runBusy ? tr("Stop current response", "中断当前回复") : voiceBlob && !prompt.trim() ? tr("Send Voice", "发送语音") : tr("Send Text", "发送文本")}
                    aria-label={runBusy ? tr("Stop current response", "中断当前回复") : voiceBlob && !prompt.trim() ? tr("Send Voice", "发送语音") : tr("Send Text", "发送文本")}
                  >
                    {runBusy ? (
                      <>
                        <StopIcon />
                        <span>{isStopping ? tr("Stopping…", "正在停止…") : tr("Stop response", "停止回复")}</span>
                      </>
                    ) : <SendIcon />}
                  </button>
                  <button
                    className={`icon-button voice-record-button ${isRecording ? "active recording" : ""}`}
                    disabled={sendingDisabled || runBusy || isUploadingAttachment}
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
                </div>
              </div>
              {isLiveAgent && <div className="live-task-submit">
                <button type="button" disabled={sendingDisabled || runBusy || isUploadingAttachment || !prompt.trim()} onClick={() => void sendTextMessage(true)}>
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
