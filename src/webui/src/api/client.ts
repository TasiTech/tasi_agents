import type { AppResponseMessage, BaseResponse, FileInfo, HistoryRecord, TranslateFn } from "../types";
import type { ChatAvailability } from "../utils/chatAvailability";

import type { LiveQueueTask, ScheduledTask, ScheduledTaskCreateRequest, ScheduledTaskPatchRequest } from "../types";
import type { AuthUser } from "../types";
import type { SandboxImage, SandboxInstance, SandboxSettings, SandboxStatus, VmExecution, VmImageArchive, VmImageLibrary, VmInventory, VmSettingsUpdate } from "./sandboxTypes";
import type { AgentRuntimeSettings, ChatRun, RunConcurrency, ToolApproval } from "./runtimeTypes";
import type { UsageQuota, UsageRankingRange, UsageRankings, UsageSummary } from "./usageTypes";
import type { BranchPoint, McpConnection, MonitoredTask, ShareKind, TaskAudit, Team, TeamDetail, ToolExecutionStats } from "./collabTypes";
import type { Revision, RevisionHistory } from "./catalogTypes";
import type { TuningBaseline, TuningCase, TuningComparison, TuningOptions } from "./kbTuningTypes";

export interface StreamChatRequest {
  user_id: string;
  session_id: string;
  agent_name: string;
  text?: string;
  audio?: string;
  image?: string | Record<string, unknown>;
  images?: Array<string | Record<string, unknown>>;
  attachmentIds?: string[];
  kbId?: string;
  useKnowledgeBase?: boolean;
  agentArgs?: Record<string, unknown>;
  history?: Array<Record<string, unknown>>;
  language?: string;
  reasoningEnabled?: boolean;
  queueLiveTask?: boolean;
  response_type?: "text" | "audio" | "mixed";
}

export interface HistorySessionSummary {
  id: string;
  title: string;
  category: string;
  isWechat: boolean;
  updatedAt: string;
  recordCount: number;
  project_id?: string | null;
}

export interface ConversationProject {
  id: string;
  name: string;
}

export interface HistorySummaryPage extends BaseResponse {
  sessions: HistorySessionSummary[];
  total: number;
  page: number;
  page_size: number;
  category_counts: Record<string, number>;
}

export interface ToolCatalog {
  tools: WorkflowTool[];
  mcp_selectable?: boolean;
  mcp_issues?: Record<string, string>;
  mcp_disabled?: boolean;
}

export interface WorkflowTool {
  mcp_transport?: "stdio" | "streamable-http" | "sse";
  mcp_service?: string;
  mcp_tool?: string;
  legacy_name?: string;
  name: string;
  display_name?: string;
  description?: string;
  parameters?: Record<string, unknown>;
}

export type ManagedMcpConnection = { name: string; matches_saved_config?: boolean } & (
  { transport: "stdio"; command: string; args: string[] }
  | { transport: "streamable-http"; url: string }
);

export interface GenerateWorkflowRequest {
  mode: "create" | "edit";
  description: string;
  current_agent_config?: Record<string, unknown>;
}

export interface GenerateWorkflowResponse extends BaseResponse {
  agent_config: Record<string, unknown>;
  validation: Record<string, unknown>;
  summary?: string;
  raw_output?: string;
}

export type UserAuthResponse = AuthUser & BaseResponse;
export interface UserRecord extends AuthUser {
  created_at?: string;
  updated_at?: string;
}

export interface ReplyPreferences {
  language: "Chinese" | "English" | "Cantonese" | null;
  detail: "brief" | "balanced" | "detailed" | null;
  format: "paragraphs" | "bullets" | "table" | null;
}

export interface PersonalizationEdit {
  revision: string;
  enabled: boolean;
  suggest_from_chat: boolean;
  learn_from_chat: boolean;
  preferences: ReplyPreferences & { name: string; work_context: string };
}

export interface UserPersonalization extends PersonalizationEdit {
  suggestions: ReplyPreferences;
  learned: ReplyPreferences;
  frequent_topics: WorkTopic[];
}

export type WorkTopic = "software" | "operations" | "knowledge" | "documents" | "data";

export interface AllowedPhoneRecord {
  phone: string;
  created_by?: string;
  created_at?: string;
  registered_user_id?: string;
  registered_at?: string;
}

// Older deployments and agent versions can still return per-agent sandbox overrides.
function withoutSandboxOverrides(config: Record<string, unknown>): Record<string, unknown> {
  const current = { ...config };
  const fields = ["sandbox_mode", "_sandbox_mode", "sandbox_workspace_scope"];
  for (const field of fields) delete current[field];
  if (current.args && typeof current.args === "object" && !Array.isArray(current.args)) {
    const args: Record<string, unknown> = { ...current.args };
    for (const field of fields) delete args[field];
    current.args = args;
  }
  return current;
}

function normalizeResponseLanguage(language?: string): string | undefined {
  const value = String(language || "").trim();
  if (!value || value.toLowerCase() === "auto") {
    return undefined;
  }
  return value;
}

function filenameFromContentDisposition(value: string | null, fallback: string): string {
  if (!value) {
    return fallback;
  }
  const encoded = value.match(/filename\*=UTF-8''([^;]+)/i)?.[1];
  if (encoded) {
    try {
      return decodeURIComponent(encoded);
    } catch {
      return encoded;
    }
  }
  return value.match(/filename="?([^";]+)"?/i)?.[1] || fallback;
}

// Many pages display String(error). Keep browser exceptions out of user messages
// while retaining the original cause for diagnostics.
export class ConnectionError extends Error {
  constructor(message: string, readonly cause?: unknown) { super(message); }
  override toString(): string { return this.message; }
}

export class GatewayError extends ConnectionError {
  constructor(readonly status: number, tr: TranslateFn = en => en) {
    super(tr("The service is temporarily unavailable. Please try again later.", "服务暂时不可用，请稍后重试。"));
  }
}

export class RunStoppedError extends Error {}

export type OfficePreviewConfig =
  | { provider: "browser" }
  | { provider: "onlyoffice"; script_url: string; config: Record<string, unknown> };

function readCsrfCookie(): string | undefined {
  return document.cookie.split(/;\s*/).find((part) => part.startsWith("tasi_csrf="))?.slice("tasi_csrf=".length);
}

type SkillsResponse = { skills: string[]; skill_details: Record<string, Record<string, unknown>> } & BaseResponse;

export class ApiClient {
  readonly baseUrl: string;
  private pendingRenewal?: { csrf: string; result: Promise<boolean> };
  private pendingSkills = new Map<string, Promise<SkillsResponse>>();

  constructor(baseUrl: string, private readonly tr: TranslateFn = en => en) {
    const resolved = new URL(baseUrl, window.location.origin);
    if (resolved.origin !== window.location.origin) throw new Error("API must use the same-origin proxy");
    this.baseUrl = resolved.toString().replace(/\/$/, "");
  }

  private fetchWithCookies(url: string, init: RequestInit): Promise<Response> {
    return fetch(url, { ...init, credentials: "include" }).catch((cause: unknown) => {
      if (init.signal?.aborted || (cause instanceof Error && cause.name === "AbortError")) throw cause;
      throw new ConnectionError(this.tr("Unable to connect. Please check your network and try again.",
        "无法连接服务，请检查网络后重试。"), cause);
    });
  }

  private renewSession(csrf: string): Promise<boolean> {
    if (this.pendingRenewal?.csrf === csrf) return this.pendingRenewal.result;
    const result = this.fetchWithCookies(`${this.baseUrl}/user/session/refresh`, {
      method: "POST",
      headers: { "X-CSRF-Token": csrf },
    }).then((response) => {
      void response.body?.cancel().catch(() => undefined);
      if (response.status === 401 || response.status === 403) return false;
      if (!response.ok) throw new GatewayError(response.status, this.tr);
      return true;
    }).finally(() => {
      if (this.pendingRenewal?.result === result) this.pendingRenewal = undefined;
    });
    this.pendingRenewal = { csrf, result };
    return result;
  }

  private async authenticatedFetch(url: string, init: RequestInit = {}): Promise<Response> {
    const headers = new Headers(init.headers);
    const csrf = readCsrfCookie();
    if (csrf) headers.set("X-CSRF-Token", csrf);
    const request = { ...init, headers };
    let response = await this.fetchWithCookies(url, request);
    if (response.status === 401 && response.headers.get("X-Tasi-Session-Expired") === "1"
        && csrf && csrf === readCsrfCookie() && !headers.has("Authorization") && !init.signal?.aborted) {
      const renewed = await this.renewSession(csrf);
      init.signal?.throwIfAborted();
      // A login in another tab may have changed the account while we waited.
      if (renewed && csrf === readCsrfCookie()) {
        void response.body?.cancel().catch(() => undefined);
        response = await this.fetchWithCookies(url, request);
      }
    }
    if (response.status === 401 && !url.endsWith("/user/login") && csrf === readCsrfCookie()) {
      window.dispatchEvent(new Event("tasi:unauthorized"));
    }
    if (!response.ok) {
      const text = await response.text();
      const html = response.headers.get("content-type")?.includes("text/html") || /^\s*<(?:!doctype\s+html|html)\b/i.test(text);
      // A proxy may return a complete HTML document instead of the API's
      // normal JSON error. Keep structured errors for callers to classify.
      if ([502, 503, 504].includes(response.status) && (html || !text.trim())) {
        throw new GatewayError(response.status, this.tr);
      }
      throw new Error(`HTTP ${response.status}: ${(!html && text) || response.statusText || "Request failed"}`);
    }
    return response;
  }

  publishChat(agentName: string): Promise<{ token: string; name: string; expires_at: number }> {
    return this.requestJson("/chat/publication", {
      method: "POST", body: JSON.stringify({ agent_name: agentName }),
    });
  }

  revokeChat(agentName: string): Promise<{ revoked: boolean }> {
    return this.requestJson("/chat/publication", {
      method: "DELETE", body: JSON.stringify({ agent_name: agentName }),
    });
  }

  getSession(): Promise<{ user: AuthUser } & BaseResponse> {
    return this.requestJson("/user/session");
  }

  logoutUser(): Promise<BaseResponse> {
    return this.requestJson("/user/logout", { method: "POST" });
  }

  wsBiUrl(): string {
    const httpUrl = new URL(this.baseUrl);
    httpUrl.protocol = httpUrl.protocol === "https:" ? "wss:" : "ws:";
    httpUrl.pathname = `${httpUrl.pathname.replace(/\/$/, "")}/chat/bi_streaming_chat`;
    return httpUrl.toString();
  }

  fileRenderUrl(userId: string, options: { path?: string; docId?: string; layout?: boolean }): string {
    const url = new URL(`${this.baseUrl}/file/render`);
    url.searchParams.set("user_id", userId);
    if (options.path) {
      url.searchParams.set("path", options.path);
    }
    if (options.docId) {
      url.searchParams.set("doc_id", options.docId);
    }
    if (options.layout) url.searchParams.set("layout", "true");
    return url.toString();
  }

  fileDownloadUrl(userId: string, options: { path?: string; docId?: string }): string {
    const url = new URL(`${this.baseUrl}/file/download`);
    url.searchParams.set("user_id", userId);
    if (options.path) {
      url.searchParams.set("path", options.path);
    }
    if (options.docId) {
      url.searchParams.set("doc_id", options.docId);
    }
    return url.toString();
  }

  async sandboxArtifacts(sessionId: string, signal: AbortSignal): Promise<{
    artifacts: { path: string; filename: string; size_bytes: number }[];
  }> {
    return this.requestJson(`/file/sandbox_artifacts?session_id=${encodeURIComponent(sessionId)}`, { signal });
  }

  async readOfficeFile(userId: string, options: { path?: string; docId?: string }, signal: AbortSignal): Promise<ArrayBuffer> {
    const buffer = await this.readBinaryPreview(userId, options, signal, 16 * 1024 * 1024);
    const bytes = new Uint8Array(buffer);
    if (bytes[0] !== 0x50 || bytes[1] !== 0x4b || bytes[2] !== 3 || bytes[3] !== 4) {
      throw new Error("Invalid Office document");
    }
    return buffer;
  }

  officePreviewConfig(userId: string, file: { path?: string; docId?: string }, language: string,
    signal: AbortSignal): Promise<OfficePreviewConfig> {
    return this.requestJson("/file/onlyoffice/config", {
      method: "POST", signal, body: JSON.stringify({ user_id: userId, path: file.path, doc_id: file.docId, language }),
    });
  }

  async readOfficeLayout(userId: string, file: { path?: string; docId?: string }, signal: AbortSignal): Promise<Blob> {
    const response = await this.authenticatedFetch(this.fileRenderUrl(userId, { ...file, layout: true }), { signal });
    if (response.headers.get("content-type")?.split(";", 1)[0].trim().toLowerCase() !== "application/pdf") {
      await response.body?.cancel().catch(() => {});
      throw new Error("Office layout preview unavailable");
    }
    const bytes = await this.readPreviewBytes(response, 24 * 1024 * 1024);
    return new Blob([bytes], { type: "application/pdf" });
  }

  async readBinaryPreview(userId: string, options: { path?: string; docId?: string }, signal: AbortSignal, limit: number): Promise<ArrayBuffer> {
    const response = await this.authenticatedFetch(this.fileDownloadUrl(userId, options), { signal });
    return this.readPreviewBytes(response, limit);
  }

  private async readPreviewBytes(response: Response, limit: number): Promise<ArrayBuffer> {
    if (Number(response.headers.get("content-length")) > limit) {
      await response.body?.cancel().catch(() => {});
      throw new Error("File preview is too large");
    }
    const reader = response.body?.getReader();
    if (!reader) throw new Error("Empty file response");
    const chunks: Uint8Array[] = [];
    let size = 0;
    try {
      for (;;) {
        const { value, done } = await reader.read();
        if (done) break;
        size += value.byteLength;
        if (size > limit) throw new Error("File preview is too large");
        chunks.push(value);
      }
    } finally {
      await reader.cancel().catch(() => {});
      reader.releaseLock();
    }
    const bytes = new Uint8Array(size);
    let offset = 0;
    for (const chunk of chunks) {
      bytes.set(chunk, offset);
      offset += chunk.byteLength;
    }
    return bytes.buffer;
  }

  async readFilePreview(userId: string, options: { path?: string; docId?: string }, signal: AbortSignal): Promise<{ content: string; truncated: boolean }> {
    const response = await this.authenticatedFetch(this.fileDownloadUrl(userId, options), { signal });
    const reader = response.body?.getReader();
    if (!reader) throw new Error("Empty file response");
    const limit = 512 * 1024;
    const decoder = new TextDecoder();
    let remaining = limit;
    let content = "";
    try {
      for (;;) {
        const { value, done } = await reader.read();
        if (done) return { content: content + decoder.decode(), truncated: false };
        if (value.length > remaining) {
          return { content: content + decoder.decode(value.subarray(0, remaining), { stream: true }), truncated: true };
        }
        content += decoder.decode(value, { stream: true });
        remaining -= value.length;
      }
    } finally {
      await reader.cancel().catch(() => {});
      reader.releaseLock();
    }
  }

  private async readJson<T>(response: Response): Promise<T> {
    try {
      return await response.json() as T;
    } catch (cause) {
      if (cause instanceof Error && cause.name === "AbortError") throw cause;
      throw new ConnectionError(this.tr("Unable to read the response. Please try again later.",
        "未能获取完整结果，请稍后重试。"), cause);
    }
  }

  private async requestJson<T>(path: string, init: RequestInit = {}): Promise<T> {
    const response = await this.authenticatedFetch(`${this.baseUrl}${path}`, {
      ...init,
      headers: {
        "Content-Type": "application/json",
        ...(init.headers ?? {}),
      },
    });

    return this.readJson<T>(response);
  }

  registerUser(username: string, password: string, phone = ""): Promise<UserAuthResponse> {
    return this.requestJson("/user/register", {
      method: "POST",
      headers: { "X-Tasi-Session": "renewable" },
      body: JSON.stringify({ username, password, phone }),
    });
  }

  loginUser(username: string, password: string): Promise<UserAuthResponse> {
    return this.requestJson("/user/login", {
      method: "POST",
      headers: { "X-Tasi-Session": "renewable" },
      body: JSON.stringify({ username, password }),
    });
  }

  getUserProfile(userId: string): Promise<{ user: UserRecord } & BaseResponse> {
    return this.requestJson(`/user/profile?user_id=${encodeURIComponent(userId)}`);
  }

  getPersonalization(): Promise<UserPersonalization> {
    return this.requestJson("/user/personalization");
  }

  savePersonalization(profile: PersonalizationEdit): Promise<UserPersonalization> {
    return this.requestJson("/user/personalization", { method: "PUT", body: JSON.stringify(profile) });
  }

  clearPersonalization(revision: string): Promise<UserPersonalization> {
    return this.requestJson(`/user/personalization?revision=${encodeURIComponent(revision)}`, { method: "DELETE" });
  }

  dismissPersonalizationSuggestions(revision: string): Promise<UserPersonalization> {
    return this.requestJson(`/user/personalization/suggestions?revision=${encodeURIComponent(revision)}`, { method: "DELETE" });
  }

  clearPersonalizationLearning(revision: string): Promise<UserPersonalization> {
    return this.requestJson(`/user/personalization/learned?revision=${encodeURIComponent(revision)}`, { method: "DELETE" });
  }

  updateUserProfile(
    userId: string,
    payload: { username?: string; currentPassword?: string; newPassword?: string },
  ): Promise<{ user: UserRecord } & BaseResponse> {
    return this.requestJson("/user/profile", {
      method: "PUT",
      body: JSON.stringify({
        user_id: userId,
        username: payload.username ?? "",
        current_password: payload.currentPassword ?? "",
        new_password: payload.newPassword ?? "",
      }),
    });
  }

  listUsers(actorUserId: string): Promise<{ users: UserRecord[]; allowed_phones: AllowedPhoneRecord[] } & BaseResponse> {
    return this.requestJson("/user/list", {
      method: "POST",
      body: JSON.stringify({ actor_user_id: actorUserId }),
    });
  }

  addUserPhone(actorUserId: string, phone: string): Promise<{ users: UserRecord[]; allowed_phones: AllowedPhoneRecord[] } & BaseResponse> {
    return this.requestJson("/user/phones", {
      method: "POST",
      body: JSON.stringify({ actor_user_id: actorUserId, phone }),
    });
  }

  resetUserPassword(userId: string, newPassword: string): Promise<BaseResponse> {
    return this.requestJson("/user/reset_password", {
      method: "POST",
      body: JSON.stringify({ user_id: userId, new_password: newPassword }),
    });
  }

  deleteUser(actorUserId: string, userId: string): Promise<{ users: UserRecord[]; allowed_phones: AllowedPhoneRecord[] } & BaseResponse> {
    return this.requestJson("/user/delete", {
      method: "DELETE",
      body: JSON.stringify({ actor_user_id: actorUserId, user_id: userId }),
    });
  }

  async streamChat(
    payload: StreamChatRequest,
    onChunk: (chunk: AppResponseMessage) => void,
    signal?: AbortSignal,
  ): Promise<void> {
    if (signal?.aborted) throw new DOMException("Chat request stopped", "AbortError");
    const responseLanguage = normalizeResponseLanguage(payload.language);
    const requestId = globalThis.crypto?.randomUUID?.() || `${Date.now()}-${Math.random().toString(36).slice(2)}`;
    const key = `${payload.user_id}:${payload.session_id}`;
    this.pendingRunRequests.set(key, requestId);
    try {
    const response = await this.authenticatedFetch(`${this.baseUrl}/chat/runs`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        client_request_id: requestId,
        user_id: payload.user_id,
        session_id: payload.session_id,
        agent_name: payload.agent_name?.trim() || "auto",
        ...(payload.queueLiveTask ? { queue_live_task: true } : {}),
        response_type: payload.response_type ?? "text",
        reasoning_enabled: payload.reasoningEnabled ?? null,
        agent_args: {
          ...withoutSandboxOverrides(payload.agentArgs ?? {}),
          ...(responseLanguage ? { language: responseLanguage } : {}),
          ...(payload.useKnowledgeBase !== undefined ? { use_knowledge_base: payload.useKnowledgeBase } : {}),
          ...(payload.kbId ? { kb_id: payload.kbId } : {}),
        },
        message: {
          text: payload.text || null,
          audio: payload.audio || null,
          image: payload.image || null,
          images: payload.images || null,
        },
        history: payload.history ?? [],
        ...(payload.attachmentIds?.length ? { attachment_ids: payload.attachmentIds } : {}),
      }),
      signal,
    });

    const run = await this.readJson<ChatRun>(response);
    if (typeof run.id !== "string" || !run.id) throw new Error("Invalid run response");
    await this.followRun(run.id, onChunk, signal);
    } finally {
      if (this.pendingRunRequests.get(key) === requestId) this.pendingRunRequests.delete(key);
    }
  }

  private pendingRunRequests = new Map<string, string>();

  getRuns(userId: string, sessionId: string): Promise<{ runs: ChatRun[] }> {
    return this.requestJson(`/chat/runs?user_id=${encodeURIComponent(userId)}&session_id=${encodeURIComponent(sessionId)}`);
  }

  getRun(runId: string): Promise<ChatRun> {
    return this.requestJson(`/chat/runs/${encodeURIComponent(runId)}`);
  }

  async addRunMessage(userId: string, sessionId: string, text: string, agentName: string, requestId: string): Promise<void> {
    const { runs } = await this.getRuns(userId, sessionId);
    const run = runs.find((item) => item.status === "running" || item.status === "waiting_approval");
    if (!run) throw new Error("HTTP 409: No active run");
    await this.requestJson(`/chat/runs/${encodeURIComponent(run.id)}/messages`, {
      method: "POST", body: JSON.stringify({ text, agent_name: agentName, client_request_id: requestId }),
    });
  }

  async cancelActiveRun(userId: string, sessionId: string): Promise<void> {
    const requestId = this.pendingRunRequests.get(`${userId}:${sessionId}`);
    if (requestId) {
      await this.requestJson(`/chat/run_requests/${encodeURIComponent(requestId)}/cancel`, { method: "POST", body: "{}" });
      return;
    }
    const { runs } = await this.getRuns(userId, sessionId);
    for (const run of runs.filter((row) => ["running", "waiting_approval", "cancelling"].includes(row.status))) {
      await this.requestJson(`/chat/runs/${encodeURIComponent(run.id)}/cancel`, { method: "POST", body: "{}" });
    }
  }

  async followRun(runId: string, onChunk: (chunk: AppResponseMessage) => void, signal?: AbortSignal): Promise<void> {
    let after = 0;
    let failures = 0;
    while (!signal?.aborted) {
      try {
        const response = await this.authenticatedFetch(`${this.baseUrl}/chat/runs/${encodeURIComponent(runId)}/events?after=${after}`, { signal });
        if (!response.body) throw new Error("Missing run event stream");
        const reader = response.body.getReader();
        const decoder = new TextDecoder();
        let buffer = "";
        const accept = (line: string): void => {
          if (!line.trim()) return;
          const event = JSON.parse(line) as { seq: number; type: string; chunk?: AppResponseMessage };
          if (!Number.isSafeInteger(event.seq) || event.seq < 1) throw new Error("Invalid run event");
          if (event.seq <= after) return;
          after = event.seq;
          if (event.type === "chunk" && event.chunk) onChunk(event.chunk);
        };
        try {
          while (true) {
            const { done, value } = await reader.read();
            if (done) break;
            buffer += decoder.decode(value, { stream: true });
            const lines = buffer.split(/\r?\n/);
            buffer = lines.pop() || "";
            lines.forEach(accept);
          }
          buffer += decoder.decode();
          accept(buffer);
        } finally { reader.releaseLock(); }
        const run = await this.getRun(runId);
        if (!run.status) throw new Error("Invalid run response");
        if (["completed", "cancelled"].includes(run.status)) return;
        if (["failed", "interrupted"].includes(run.status)) throw new RunStoppedError(`Run stopped: ${run.error || run.status}`);
        failures = 0;
      } catch (err) {
        if (signal?.aborted || /HTTP (400|401|403|404)|Run stopped:|Invalid run/.test(String(err)) || ++failures > 8) throw err;
        await new Promise((resolve) => window.setTimeout(resolve, Math.min(2000, failures * 250)));
      }
    }
    throw new DOMException("Detached from background run", "AbortError");
  }

  getApprovals(userId: string, sessionId: string): Promise<{ approvals: ToolApproval[] }> {
    return this.requestJson(`/chat/approvals?user_id=${encodeURIComponent(userId)}&session_id=${encodeURIComponent(sessionId)}`);
  }

  decideTool(approvalId: string, decision: "approve" | "reject" | "allow_chat"): Promise<ToolApproval> {
    return this.requestJson(`/chat/approvals/${encodeURIComponent(approvalId)}/decision`, { method: "POST", body: JSON.stringify({ decision }) });
  }

  clearToolGrants(sessionId: string): Promise<{ cleared: boolean }> {
    return this.requestJson(`/chat/tool_grants?session_id=${encodeURIComponent(sessionId)}`, { method: "DELETE" });
  }

  getAgentRuntimeSettings(): Promise<{ settings: AgentRuntimeSettings }> {
    return this.requestJson("/chat/runtime_settings");
  }

  getUsage(userId: string): Promise<UsageSummary> {
    return this.requestJson(`/chat/usage?user_id=${encodeURIComponent(userId)}`);
  }

  getUsageRankings(node: string, range?: UsageRankingRange): Promise<UsageRankings> {
    const query = new URLSearchParams({ limit: "20" });
    if (range) {
      query.set("start_date", range.start_date);
      query.set("end_date", range.end_date);
    }
    if (node) query.set("node", node);
    return this.requestJson(`/chat/usage/rankings?${query}`);
  }

  saveUsageQuota(userId: string, quota: UsageQuota): Promise<UsageSummary> {
    return this.requestJson(`/chat/usage/quota?user_id=${encodeURIComponent(userId)}`, { method: "PUT", body: JSON.stringify({ user_id: userId, quota }) });
  }

  taskNodes(): Promise<{ nodes: string[] }> {
    return this.requestJson("/chat/task_nodes");
  }

  monitorTasks(query: URLSearchParams): Promise<{ items: MonitoredTask[]; total: number }> {
    return this.requestJson(`/chat/task_monitor?${query}`);
  }

  toolExecutionStats(node: string, account: string): Promise<{ items: ToolExecutionStats[] }> {
    return this.requestJson(`/chat/task_monitor/tool_stats?${new URLSearchParams({ node, account })}`);
  }

  taskAudit(id: string, node: string, before?: number): Promise<{ events: TaskAudit[] }> {
    const query = new URLSearchParams({ node });
    if (before !== undefined) query.set("before", String(before));
    return this.requestJson(`/chat/task_monitor/${encodeURIComponent(id)}/audit?${query}`);
  }

  cancelMonitoredTask(id: string, node: string): Promise<{ ok: boolean }> {
    return this.requestJson(`/chat/task_monitor/${encodeURIComponent(id)}/cancel?node=${encodeURIComponent(node)}`, { method: "POST" });
  }

  mcpConnections(): Promise<{ connections: McpConnection[] }> {
    return this.requestJson("/agent/oauth");
  }

  startMcpConnection(name: string): Promise<{ authorization_url: string }> {
    return this.requestJson(`/agent/oauth/${encodeURIComponent(name)}/start`, { method: "POST" });
  }

  discoverMcpConnection(name: string): Promise<{ checked: boolean }> {
    return this.requestJson(`/agent/oauth/${encodeURIComponent(name)}/discover`, { method: "POST" });
  }

  disconnectMcp(name: string): Promise<{ provider_revoked: boolean }> {
    return this.requestJson(`/agent/oauth/${encodeURIComponent(name)}`, { method: "DELETE" });
  }

  branchPoints(sessionId: string, before = ""): Promise<{ points: BranchPoint[]; before: string | null }> {
    return this.requestJson(`/history/branch_points?${new URLSearchParams({ session_id: sessionId, before })}`);
  }

  forkConversation(sessionId: string, messageId: string, includeArtifacts: boolean): Promise<{ session_id: string }> {
    return this.requestJson("/history/branch", { method: "POST", body: JSON.stringify({
      session_id: sessionId, message_id: messageId, include_artifacts: includeArtifacts,
    }) });
  }

  listTeams(): Promise<{ teams: Team[] }> {
    return this.requestJson("/teams");
  }

  createTeam(name: string): Promise<Team> {
    return this.requestJson("/teams", { method: "POST", body: JSON.stringify({ name }) });
  }

  teamDetails(id: string): Promise<TeamDetail> {
    return this.requestJson(`/teams/${encodeURIComponent(id)}`);
  }

  changeTeamMember(id: string, account: string, add: boolean): Promise<{ ok: boolean }> {
    return this.requestJson(`/teams/${encodeURIComponent(id)}/members/${encodeURIComponent(account)}`, { method: add ? "PUT" : "DELETE" });
  }

  shareWithTeam(id: string, kind: ShareKind, name: string, version?: number): Promise<{ id: string }> {
    return this.requestJson(`/teams/${encodeURIComponent(id)}/shares`, { method: "POST", body: JSON.stringify({ kind, name, version }) });
  }

  copyTeamResource(id: string, item: string): Promise<{ name: string }> {
    return this.requestJson(`/teams/${encodeURIComponent(id)}/shares/${encodeURIComponent(item)}/copy`, { method: "POST" });
  }

  removeTeamShare(id: string, item: string): Promise<{ ok: boolean }> {
    return this.requestJson(`/teams/${encodeURIComponent(id)}/shares/${encodeURIComponent(item)}`, { method: "DELETE" });
  }

  saveAgentRuntimeSettings(settings: AgentRuntimeSettings): Promise<{ settings: AgentRuntimeSettings }> {
    return this.requestJson("/chat/runtime_settings", { method: "PUT", body: JSON.stringify({ settings }) });
  }

  saveRunConcurrency(limits: RunConcurrency): Promise<{ settings: AgentRuntimeSettings }> {
    return this.requestJson("/chat/runtime_settings/concurrency", { method: "PATCH", body: JSON.stringify({ limits }) });
  }

  getAgents(userId: string): Promise<{ agents: Record<string, Record<string, unknown>>; chat_availability?: ChatAvailability } & BaseResponse> {
    return this.requestJson(`/agent/get_agents?user_id=${encodeURIComponent(userId)}`);
  }

  getRevisionHistory(userId: string, kind: "agent" | "prompt", name: string): Promise<RevisionHistory> {
    return this.requestJson(`/agent/revisions/${kind}/${encodeURIComponent(name)}?user_id=${encodeURIComponent(userId)}`);
  }
  async getRevision(userId: string, kind: "agent" | "prompt", name: string, version: number): Promise<Revision> {
    const revision = await this.requestJson<Revision>(`/agent/revisions/${kind}/${encodeURIComponent(name)}/${version}?user_id=${encodeURIComponent(userId)}`);
    return kind === "agent" ? { ...revision, payload: withoutSandboxOverrides(revision.payload) } : revision;
  }
  saveRevision(userId: string, kind: "agent" | "prompt", name: string, payload: Record<string, unknown>): Promise<BaseResponse & { version: number }> {
    return this.requestJson(`/agent/revisions/${kind}/${encodeURIComponent(name)}`, {
      method: "POST",
      body: JSON.stringify({ user_id: userId, payload: kind === "agent" ? withoutSandboxOverrides(payload) : payload }),
    });
  }
  publishRevision(userId: string, kind: "agent" | "prompt", name: string, version: number, expectedProduction?: number | null): Promise<BaseResponse> {
    return this.requestJson(`/agent/revisions/${kind}/${encodeURIComponent(name)}/publish`, { method: "POST", body: JSON.stringify({ user_id: userId, version, expected_production: expectedProduction }) });
  }
  rollbackAgentRevision(userId: string, name: string, version: number, expectedProduction: number): Promise<BaseResponse> {
    return this.requestJson(`/agent/revisions/agent/${encodeURIComponent(name)}/rollback`, {
      method: "POST",
      body: JSON.stringify({ user_id: userId, version, expected_production: expectedProduction }),
    });
  }

  createAgent(userId: string, agentName: string, agentConfig: Record<string, unknown>): Promise<BaseResponse> {
    return this.requestJson("/agent/create_agents", {
      method: "POST",
      body: JSON.stringify({ user_id: userId, agent_name: agentName, agent_config: withoutSandboxOverrides(agentConfig) }),
    });
  }

  updateAgent(userId: string, agentName: string, agentConfig: Record<string, unknown>): Promise<BaseResponse> {
    return this.requestJson("/agent/update_agents", {
      method: "PUT",
      body: JSON.stringify({ user_id: userId, agent_name: agentName, agent_config: withoutSandboxOverrides(agentConfig) }),
    });
  }

  getAgentSettings(
    userId: string,
    agentName: string,
  ): Promise<{ agent_name: string; settings: Record<string, unknown>; agent_config: Record<string, unknown> } & BaseResponse> {
    const params = new URLSearchParams({ user_id: userId, agent_name: agentName });
    return this.requestJson(`/agent/get_agent_settings?${params.toString()}`);
  }

  updateAgentSettings(
    userId: string,
    agentName: string,
    settings: Record<string, unknown>,
  ): Promise<{ agent_name: string; settings: Record<string, unknown>; agent_config: Record<string, unknown> } & BaseResponse> {
    return this.requestJson("/agent/update_agent_settings", {
      method: "PUT",
      body: JSON.stringify({ user_id: userId, agent_name: agentName, settings: withoutSandboxOverrides(settings) }),
    });
  }

  deleteAgent(userId: string, agentName: string): Promise<BaseResponse> {
    return this.requestJson("/agent/delete_agents", {
      method: "DELETE",
      body: JSON.stringify({ user_id: userId, agent_name: agentName }),
    });
  }

  generateWorkflow(userId: string, request: GenerateWorkflowRequest): Promise<GenerateWorkflowResponse> {
    const { current_agent_config, ...options } = request;
    return this.requestJson("/agent/generate_workflow", {
      method: "POST",
      body: JSON.stringify({
        user_id: userId,
        ...options,
        current_agent_config: current_agent_config && withoutSandboxOverrides(current_agent_config),
      }),
    });
  }

  getMcps(userId: string): Promise<{ mcp_configs: Record<string, unknown>; managed_connections?: ManagedMcpConnection[] } & BaseResponse> {
    return this.requestJson(`/agent/get_mcps?user_id=${encodeURIComponent(userId)}`);
  }

  updateMcpConfigs(userId: string, mcpConfigs: Record<string, unknown>): Promise<BaseResponse> {
    return this.requestJson("/agent/update_mcp_configs", {
      method: "PUT",
      body: JSON.stringify({ user_id: userId, mcp_configs: mcpConfigs }),
    });
  }

  updateMcpService(userId: string, name: string, config: Record<string, unknown>, clearFields: string[]): Promise<BaseResponse> {
    return this.requestJson("/agent/update_mcp_configs", {
      method: "PUT",
      body: JSON.stringify({
        user_id: userId,
        service_name: name,
        mcp_configs: { mcp_servers: { [name]: config } },
        clear_fields: clearFields,
      }),
    });
  }

  discoverMcps(userId: string): Promise<BaseResponse> {
    return this.requestJson("/agent/update_mcp_configs", {
      method: "PUT",
      body: JSON.stringify({ user_id: userId, mcp_configs: {}, refresh_only: true }),
    });
  }

  getTools(userId: string): Promise<ToolCatalog & BaseResponse> {
    return this.requestJson(`/agent/get_tools?user_id=${encodeURIComponent(userId)}`);
  }

  getSkills(userId: string, refresh = false): Promise<SkillsResponse> {
    const pending = this.pendingSkills.get(userId);
    if (pending && !refresh) return pending;
    const url = `/agent/get_skills?user_id=${encodeURIComponent(userId)}${refresh ? "&refresh=true" : ""}`;
    const request = this.requestJson<SkillsResponse>(url).finally(() => {
      if (this.pendingSkills.get(userId) === request) this.pendingSkills.delete(userId);
    });
    this.pendingSkills.set(userId, request);
    return request;
  }

  deleteSkill(userId: string, skillDir: string): Promise<BaseResponse> {
    return this.requestJson("/agent/delete_skills", {
      method: "DELETE",
      body: JSON.stringify({ user_id: userId, skill_dir: skillDir }),
    });
  }

  async uploadSkills(userId: string, files: File[]): Promise<BaseResponse & { uploaded_skills?: string[] }> {
    const form = new FormData();
    form.append("data", JSON.stringify({ user_id: userId }));
    files.forEach((file) => form.append("files", file));

    const response = await this.authenticatedFetch(`${this.baseUrl}/agent/upload_skills`, {
      method: "POST",
      body: form,
    });
    return this.readJson<BaseResponse & { uploaded_skills?: string[] }>(response);
  }

  appendHistory(payload: {
    userId: string;
    type: string;
    text: string;
    sessionId?: string;
    agentName?: string;
    source?: string;
    extra?: Record<string, unknown>;
  }): Promise<BaseResponse> {
    return this.requestJson("/history/append", {
      method: "POST",
      body: JSON.stringify({
        user_id: payload.userId,
        record_type: payload.type,
        text: payload.text,
        session_id: payload.sessionId ?? "",
        agent_name: payload.agentName ?? "",
        source: payload.source ?? "",
        extra: payload.extra ?? null,
      }),
    });
  }

  getHistory(userId: string, sessionId = "", limit: number | null = 100): Promise<{ records: HistoryRecord[] } & BaseResponse> {
    const params = new URLSearchParams({ user_id: userId, session_id: sessionId });
    if (limit !== null) {
      params.set("limit", String(limit));
    }
    return this.requestJson(`/history/records?${params.toString()}`);
  }

  getHistorySessions(userId: string): Promise<{ sessions: string[] } & BaseResponse> {
    return this.requestJson(`/history/sessions?user_id=${encodeURIComponent(userId)}`);
  }

  getHistorySummaries(userId: string, page: number, pageSize: number, category = "all", query = "", customCategories: string[] = [], projectId = ""): Promise<HistorySummaryPage> {
    const params = new URLSearchParams({ user_id: userId, page: String(page), page_size: String(pageSize), category, query });
    customCategories.forEach((value) => params.append("custom_categories", value));
    if (projectId) params.set("project_id", projectId);
    return this.requestJson(`/history/session_summaries?${params.toString()}`);
  }

  listProjects(): Promise<{ projects: ConversationProject[] }> {
    return this.requestJson("/history/projects");
  }

  saveProject(name: string, projectId?: string): Promise<ConversationProject> {
    const path = projectId ? `/history/projects/${encodeURIComponent(projectId)}` : "/history/projects";
    return this.requestJson(path, { method: projectId ? "PUT" : "POST", body: JSON.stringify({ name }) });
  }

  deleteProject(projectId: string): Promise<{ ok: boolean }> {
    return this.requestJson(`/history/projects/${encodeURIComponent(projectId)}`, { method: "DELETE" });
  }

  createProjectSession(projectId: string): Promise<{ session_id: string }> {
    return this.requestJson("/history/project_session", { method: "POST", body: JSON.stringify({ project_id: projectId }) });
  }

  getSessionProject(sessionId: string): Promise<{ project_id: string | null }> {
    return this.requestJson(`/history/session_project?session_id=${encodeURIComponent(sessionId)}`);
  }

  moveSessionToProject(sessionId: string, projectId: string | null, allowDraft = false): Promise<{ project_id: string | null }> {
    return this.requestJson("/history/session_project", {
      method: "PUT", body: JSON.stringify({ session_id: sessionId, project_id: projectId, allow_draft: allowDraft }),
    });
  }

  deleteHistory(userId: string, sessionId = "", keepProject = false): Promise<BaseResponse & { deleted_count?: number }> {
    return this.requestJson("/history/delete", {
      method: "DELETE",
      body: JSON.stringify({ user_id: userId, session_id: sessionId, keep_project: keepProject }),
    });
  }

  listScheduledTasks(userId: string): Promise<{ tasks: ScheduledTask[]; default_timezone?: string } & BaseResponse> {
    return this.requestJson(`/tasks/list?user_id=${encodeURIComponent(userId)}`);
  }

  createScheduledTask(userId: string, request: ScheduledTaskCreateRequest): Promise<{ task?: ScheduledTask } & BaseResponse> {
    return this.requestJson("/tasks/create", {
      method: "POST",
      body: JSON.stringify({ user_id: userId, ...request }),
    });
  }

  updateScheduledTask(userId: string, request: ScheduledTaskPatchRequest): Promise<{ task?: ScheduledTask } & BaseResponse> {
    return this.requestJson("/tasks/update", {
      method: "PUT",
      body: JSON.stringify({ user_id: userId, ...request }),
    });
  }

  deleteScheduledTask(userId: string, id: string): Promise<BaseResponse> {
    return this.requestJson("/tasks/delete", {
      method: "DELETE",
      body: JSON.stringify({ user_id: userId, id }),
    });
  }

  runScheduledTaskNow(userId: string, id: string): Promise<{ task?: ScheduledTask; status?: string } & BaseResponse> {
    return this.requestJson("/tasks/run_now", {
      method: "POST",
      body: JSON.stringify({ user_id: userId, id }),
    });
  }

  listLiveQueueTasks(userId: string, sessionId = "", limit = 50): Promise<{ tasks: LiveQueueTask[] } & BaseResponse> {
    const params = new URLSearchParams({
      user_id: userId,
      limit: String(limit),
    });
    if (sessionId) {
      params.set("session_id", sessionId);
    }
    return this.requestJson(`/tasks/live_queue?${params.toString()}`);
  }

  listDocs(userId: string): Promise<{ doc_infos: Record<string, Record<string, unknown>> } & BaseResponse> {
    return this.requestJson(`/doc/doc_list?user_id=${encodeURIComponent(userId)}`);
  }

  deleteDoc(userId: string, docId: string): Promise<BaseResponse> {
    return this.requestJson(`/doc/delete_doc?user_id=${encodeURIComponent(userId)}&doc_id=${encodeURIComponent(docId)}`, {
      method: "DELETE",
    });
  }

  async uploadDocs(userId: string, files: File[], docVersion = "", signal?: AbortSignal): Promise<BaseResponse & { doc_ids?: string[] }> {
    const form = new FormData();
    form.append("data", JSON.stringify({ user_id: userId, doc_version: docVersion.trim() }));
    files.forEach((file) => form.append("files", file));

    const response = await this.authenticatedFetch(`${this.baseUrl}/doc/upload_doc`, {
      method: "POST",
      body: form,
      signal,
    });
    return this.readJson<BaseResponse & { doc_ids?: string[] }>(response);
  }

  listWorkspaceFiles(userId: string, limit = 120): Promise<{ files: FileInfo[] } & BaseResponse> {
    return this.requestJson(`/file/list?user_id=${encodeURIComponent(userId)}&limit=${limit}`);
  }

  async exportMessagePdf(payload: { title: string; content: string; html?: string }): Promise<{ blob: Blob; filename: string }> {
    const response = await this.authenticatedFetch(`${this.baseUrl}/file/export_message_pdf`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(payload),
    });

    return {
      blob: await response.blob(),
      filename: filenameFromContentDisposition(response.headers.get("Content-Disposition"), "assistant-reply.pdf"),
    };
  }

  listKbs(userId: string): Promise<{ kb_ids: string[]; shared_kbs?: string[] } & BaseResponse> {
    return this.requestJson(`/kb/knowledge_list?user_id=${encodeURIComponent(userId)}`);
  }

  createKb(userId: string, kbId: string): Promise<BaseResponse> {
    return this.requestJson("/kb/knowledge_create", {
      method: "POST",
      body: JSON.stringify({ user_id: userId, kb_id: kbId }),
    });
  }

  deleteKb(userId: string, kbId: string): Promise<BaseResponse> {
    return this.requestJson(`/kb/knowledge_delete_kb?user_id=${encodeURIComponent(userId)}&kb_id=${encodeURIComponent(kbId)}`, {
      method: "DELETE",
    });
  }

  kbDocs(userId: string, kbId: string): Promise<{ doc_ids: string[] } & BaseResponse> {
    return this.requestJson(`/kb/knowledge_kb_docs?user_id=${encodeURIComponent(userId)}&kb_id=${encodeURIComponent(kbId)}`);
  }

  getKbTuningBaseline(userId: string, kbId: string): Promise<{ baseline: TuningBaseline | null }> {
    const query = new URLSearchParams({ user_id: userId, kb_id: kbId });
    return this.requestJson(`/kb/knowledge_tuning/baseline?${query}`);
  }

  captureKbTuningBaseline(userId: string, kbId: string, options: TuningOptions, cases: TuningCase[]): Promise<{ baseline: TuningBaseline }> {
    return this.requestJson("/kb/knowledge_tuning/baseline", {
      method: "POST",
      body: JSON.stringify({ user_id: userId, kb_id: kbId, options, cases }),
    });
  }

  compareKbTuning(userId: string, kbId: string, baselineId: string, candidateKbId: string, options: TuningOptions): Promise<TuningComparison> {
    return this.requestJson("/kb/knowledge_tuning/compare", {
      method: "POST",
      body: JSON.stringify({ user_id: userId, kb_id: kbId, baseline_id: baselineId, candidate_kb_id: candidateKbId, options }),
    });
  }

  addDocsToKb(
    userId: string,
    kbId: string,
    docIds: string[],
  ): Promise<{ doc_tasks?: Array<{ doc_id?: string; task_id?: string; status?: string; message?: string }> } & BaseResponse> {
    return this.requestJson("/kb/knowledge_add", {
      method: "POST",
      body: JSON.stringify({ user_id: userId, kb_id: kbId, doc_ids: docIds }),
    });
  }

  addDocsToSessionContext(
    userId: string,
    sessionId: string,
    docIds: string[],
    attachments: Array<Record<string, unknown>> = [],
  ): Promise<{ docs?: Array<{ doc_id?: string; filename?: string; status?: string; char_count?: number; message?: string }> } & BaseResponse> {
    return this.requestJson("/doc/session_context_add", {
      method: "POST",
      body: JSON.stringify({ user_id: userId, session_id: sessionId, doc_ids: docIds, attachments }),
    });
  }

  deleteDocFromKb(userId: string, kbId: string, docId: string): Promise<BaseResponse> {
    return this.requestJson(
      `/kb/knowledge_delete_doc?user_id=${encodeURIComponent(userId)}&kb_id=${encodeURIComponent(kbId)}&doc_id=${encodeURIComponent(docId)}`,
      { method: "DELETE" },
    );
  }

  deleteChunkFromKb(userId: string, kbId: string, chunkId: string, docId = ""): Promise<BaseResponse> {
    return this.requestJson("/kb/knowledge_delete_chunk", {
      method: "DELETE",
      body: JSON.stringify({ user_id: userId, kb_id: kbId, chunk_id: chunkId, doc_id: docId || null }),
    });
  }

  updateKbChunk(userId: string, kbId: string, chunkId: string, content: string, docId = ""): Promise<BaseResponse> {
    return this.requestJson("/kb/knowledge_update_chunk", {
      method: "PUT",
      body: JSON.stringify({ user_id: userId, kb_id: kbId, chunk_id: chunkId, content, doc_id: docId || null }),
    });
  }

  kbTasksInfo(userId: string, taskIds: string[]): Promise<{ task_infos: Array<unknown> | Record<string, unknown> } & BaseResponse> {
    return this.requestJson("/kb/knowledge_tasks_info", {
      method: "POST",
      body: JSON.stringify({ user_id: userId, task_ids: taskIds }),
    });
  }

  kbSnapshot(
    userId: string,
    kbId: string,
    docIds: string[] = [],
    fields?: string[],
  ): Promise<{ data?: Array<Record<string, unknown>>; items?: Array<Record<string, unknown>> } | Array<Record<string, unknown>>> {
    return this.requestJson("/kb/knowledge_snapshot", {
      method: "POST",
      body: JSON.stringify({ user_id: userId, kb_id: kbId, doc_ids: docIds, fields }),
    });
  }

  searchKb(payload: {
    userId: string;
    kbId: string;
    query: string;
    topK: number;
    retrievalType: string;
    retrievalThreshold: number;
    docVersion?: string;
  }): Promise<{ reference_list: Array<Record<string, unknown>>; reference_len: number } & BaseResponse> {
    const docVersion = payload.docVersion?.trim();
    return this.requestJson("/kb/knowledge_retrieval", {
      method: "POST",
      body: JSON.stringify({
        user_id: payload.userId,
        kb_id: payload.kbId,
        query: payload.query,
        top_k: payload.topK,
        retrieval_type: payload.retrievalType,
        retrieval_threshold: payload.retrievalThreshold,
        metadata: docVersion ? { doc_version: docVersion } : undefined,
      }),
    });
  }

  searchKbImage(payload: {
    userId: string;
    kbId: string;
    pictureData: string;
    topK: number;
    retrievalThreshold: number;
    docVersion?: string;
  }): Promise<{ reference_list: Array<Record<string, unknown>> } & BaseResponse> {
    const docVersion = payload.docVersion?.trim();
    return this.requestJson("/kb/knowledge_retrieval_picture", {
      method: "POST",
      body: JSON.stringify({
        user_id: payload.userId,
        kb_id: payload.kbId,
        picture_data: payload.pictureData,
        top_k: payload.topK,
        retrieval_threshold: payload.retrievalThreshold,
        metadata: docVersion ? { doc_version: docVersion } : undefined,
      }),
    });
  }

  getLlms(userId: string): Promise<{ llms: Record<string, Record<string, unknown>> } & BaseResponse> {
    return this.requestJson(`/llm/get_llms?user_id=${encodeURIComponent(userId)}`);
  }

  updateLlms(userId: string, llms: Record<string, Record<string, unknown>>): Promise<BaseResponse> {
    return this.requestJson("/llm/update_llm_configs", {
      method: "PUT",
      body: JSON.stringify({ user_id: userId, llms }),
    });
  }

  getSettings(userId: string): Promise<{ settings: Record<string, unknown> } & BaseResponse> {
    return this.requestJson(`/settings/get?user_id=${encodeURIComponent(userId)}`);
  }

  getSandboxStatus(): Promise<SandboxStatus> {
    return this.requestJson("/sandbox/status");
  }

  async updateVmExecution({ runtime, resources, revision, archive_id, docker }: VmExecution): Promise<SandboxStatus> {
    if (archive_id != null && !/^[a-f0-9]{64}$/.test(archive_id)) throw new Error("Invalid Docker archive ID");
    const allocation = resources && {
      vcpus: resources.vcpus, memory_mib: resources.memory_mib, data_gib: resources.data_gib,
    };
    const status = await this.requestJson<SandboxStatus>("/sandbox/vm/execution", {
      method: "PUT", body: JSON.stringify({ runtime, resources: allocation, revision, archive_id,
        docker: runtime === "docker" && docker ? {
          user: docker.user, network: docker.network, gpu_count: docker.gpu_count,
          ...(docker.ssh ? { ssh: true } : {}),
          ...(docker.private_network || docker.private_networks?.length ? {
            private_network: !!docker.private_network, private_networks: docker.private_networks ?? [],
          } : {}),
        } : undefined }),
    });
    if (runtime === "docker" && docker) {
      const applied = status.vm_execution?.docker;
      if (!applied || applied.user !== docker.user || applied.network !== docker.network || applied.gpu_count !== docker.gpu_count
        || !!applied.ssh !== !!docker.ssh || !!applied.private_network !== !!docker.private_network
        || JSON.stringify(applied.private_networks ?? []) !== JSON.stringify(docker.private_networks ?? [])) {
        throw new Error("Docker policy was not confirmed");
      }
    }
    if (archive_id !== undefined && (!status.vm_execution || (status.vm_execution.archive_id ?? null) !== archive_id)) {
      throw new Error("Docker archive selection was not confirmed");
    }
    return status;
  }

  updateVmSettings({ host, port, users, revision }: VmSettingsUpdate): Promise<SandboxStatus> {
    return this.requestJson("/sandbox/vm/settings", {
      method: "PUT", body: JSON.stringify({ host, port, users, revision }),
    });
  }

  resetVmSettings(revision: string): Promise<SandboxStatus> {
    return this.requestJson(`/sandbox/vm/settings?revision=${encodeURIComponent(revision)}`, { method: "DELETE" });
  }

  testVmConnection({ host, port, users, revision }: VmSettingsUpdate): Promise<{ connected: boolean }> {
    return this.requestJson("/sandbox/vm/test", {
      method: "POST", body: JSON.stringify({ host, port, users, revision }),
    });
  }

  getVmImages(): Promise<VmImageLibrary> {
    return this.requestJson("/sandbox/vm/images");
  }

  uploadVmImage(file: File): Promise<{ image: VmImageArchive }> {
    return this.uploadImageArchive("/sandbox/vm/images", file);
  }

  vmImageExportUrl(id: string): string {
    return `${this.baseUrl}/sandbox/vm/images/${encodeURIComponent(id)}/export`;
  }

  deleteVmImage(reference: string): Promise<{ deleted: string }> {
    return this.requestJson("/sandbox/vm/images/delete", { method: "POST", body: JSON.stringify({ reference }) });
  }

  getUserVms(): Promise<VmInventory> {
    return this.requestJson("/sandbox/vms");
  }

  stopUserVm(userId: string): Promise<{ stopped: boolean }> {
    return this.requestJson("/sandbox/vms/stop", { method: "POST", body: JSON.stringify({ user_id: userId }) });
  }

  saveUserContainerImage(userId: string, generation: number, reference: string): Promise<{ image: VmImageArchive }> {
    return this.requestJson("/sandbox/vms/save-image", {
      method: "POST", body: JSON.stringify({ user_id: userId, generation, reference }),
    });
  }

  cancelVmRun(userId: string, runId: string): Promise<{ cancelled: boolean }> {
    return this.requestJson("/sandbox/vms/cancel", {
      method: "POST", body: JSON.stringify({ user_id: userId, run_id: runId }),
    });
  }

  updateSandboxSettings(settings: SandboxSettings): Promise<{ settings: SandboxSettings }> {
    const policy: Record<string, unknown> = { ...settings };
    delete policy.agent_backends;
    return this.requestJson("/sandbox/settings", { method: "PUT", body: JSON.stringify({ settings: policy }) });
  }

  getSandboxImages(): Promise<{ images: SandboxImage[] }> {
    return this.requestJson("/sandbox/images");
  }

  sandboxImageExportUrl(imageId: string): string {
    return `${this.baseUrl}/sandbox/images/${encodeURIComponent(imageId)}/export`;
  }

  deleteSandboxImage(reference: string): Promise<unknown> {
    return this.requestJson("/sandbox/images/delete", { method: "POST", body: JSON.stringify({ reference }) });
  }

  uploadSandboxImage(file: File): Promise<unknown> {
    return this.uploadImageArchive("/sandbox/images", file);
  }

  private async uploadImageArchive<T>(path: "/sandbox/images" | "/sandbox/vm/images", file: File): Promise<T> {
    const response = await this.authenticatedFetch(`${this.baseUrl}${path}/upload?filename=${encodeURIComponent(file.name)}`, {
      method: "POST", headers: { "Content-Type": "application/octet-stream" }, body: file,
    });
    return this.readJson(response);
  }

  getSandboxInstances(): Promise<{ instances: SandboxInstance[] }> {
    return this.requestJson("/sandbox/instances");
  }

  createSandboxInstance(userId: string): Promise<unknown> {
    return this.requestJson("/sandbox/instances", { method: "POST", body: JSON.stringify({ user_id: userId }) });
  }

  saveSandboxImage(instanceId: string, reference: string, workspaceId?: string): Promise<{ image: SandboxImage }> {
    return this.requestJson(`/sandbox/instances/${encodeURIComponent(instanceId)}/save-image`, {
      method: "POST",
      body: JSON.stringify({ reference, workspace_id: workspaceId }),
    });
  }

  sandboxInstanceAction(id: string, action: "start" | "stop" | "remove"): Promise<unknown> {
    return this.requestJson(`/sandbox/instances/${encodeURIComponent(id)}/${action}`, { method: "POST" });
  }

  probeSandbox(): Promise<{ stdout: string; stderr: string; error: string; returncode: number | null }> {
    return this.requestJson("/sandbox/probe", { method: "POST" });
  }

  updateSettings(
    userId: string,
    settings: Record<string, unknown>,
    clearSecrets: string[][] = [],
  ): Promise<{ settings: Record<string, unknown> } & BaseResponse> {
    return this.requestJson("/settings/update", {
      method: "PUT",
      body: JSON.stringify({ user_id: userId, settings, clear_secrets: clearSecrets }),
    });
  }
}
