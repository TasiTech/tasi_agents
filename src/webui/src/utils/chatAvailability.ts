import { ConnectionError } from "../api/client";
import type { TranslateFn } from "../types";

export type ToolRestriction = "not_configured" | "not_authorized" | "unavailable";

export interface ChatAvailability {
  tool_status: "ready" | ToolRestriction;
  qa_agents: string[];
}

export function chatRestriction(availability: ChatAvailability | undefined, agent: string): ToolRestriction | undefined {
  if (!availability || availability.tool_status === "ready" || availability.qa_agents.includes(agent)) return;
  return availability.tool_status;
}

// Only the server can classify an agent as safe to use without tool execution.
export function preferredQaAgent(
  availability: ChatAvailability | undefined,
  visible: Record<string, Record<string, unknown>>,
  ...preferences: string[]
): string | undefined {
  if (!availability || availability.tool_status === "ready") return;
  const names = Object.keys(visible).filter(name => availability.qa_agents.includes(name));
  return [...preferences, "simple"].find(name => names.includes(name))
    ?? names.find(name => visible[name].agent_class === "LLMAgent")
    ?? names.find(name => visible[name].agent_class === "RAGAgent")
    ?? names[0];
}

function failureDetail(error: unknown): string {
  let detail = (error instanceof Error ? error.message : String(error)).replace(/^Error: /, "").replace(/^Run stopped: /, "");
  const http = detail.match(/^HTTP \d+: (.*)$/s);
  if (http) {
    detail = http[1];
    try {
      const body = JSON.parse(detail);
      if (typeof body?.detail === "string") detail = body.detail;
    } catch { /* An HTTP error may contain plain text. */ }
  }
  return detail;
}

// A failed turn does not change which agents or tools this account can use.
export function runFailureMessage(error: unknown, tr: TranslateFn): string | undefined {
  const detail = failureDetail(error);
  if (detail.startsWith("User quota reached for ")) {
    return tr("Your usage quota has been reached. Please contact an administrator.", "已达到使用配额，请联系管理员。");
  }
  switch (detail) {
    case "Background run capacity reached; retry later":
      return tr("Too many tasks are running. Please try again later.", "运行中的任务较多，请稍后重试。");
    case "Background run exceeded its time limit":
      return tr("The task timed out. Try a smaller request.", "任务执行超时，请缩小任务范围后重试。");
    case "Run event output limit exceeded":
      return tr("The reply exceeded the output limit. Try a smaller request.", "回复超出长度限制，请缩小任务范围后重试。");
    case "Virtual machine model request failed":
      return tr("The model request failed. The reply is incomplete.", "模型请求失败，回复未完成。");
    case "Virtual machine stream timed out":
      return tr("The sandbox connection timed out before the reply finished.", "沙箱通信超时，回复中断。");
  }
}

// Only use this for a user action or a confirmed failed task. Polling has no
// user-facing error state. Never interpolate untrusted server or browser details.
export function chatActionError(error: unknown, tr: TranslateFn, fallback: string): string {
  const restriction = toolFailure(error);
  if (restriction) return toolRestrictionMessage(restriction, tr);
  const known = runFailureMessage(error, tr);
  if (known) return known;
  const status = (error instanceof Error ? error.message : String(error)).match(/^(?:Error: )?HTTP (\d+)/)?.[1];
  switch (status) {
    case "401": return tr("Please sign in again.", "登录已过期，请重新登录。");
    case "403": return tr("You don't have permission for this action.", "当前账号无权执行此操作。");
    case "413": return tr("The file is too large. Choose a smaller file.", "文件过大，请选择更小的文件。");
    case "429": return tr("Too many requests. Please try again later.", "请求过于频繁，请稍后重试。");
  }
  return fallback;
}

export function sendFailureMessage(error: unknown, tr: TranslateFn, voice = false): string {
  if (error instanceof ConnectionError || error instanceof TypeError) {
    return tr("Connection interrupted. Check the conversation before resending.",
      "连接中断，请恢复网络后查看会话，确认消息是否已发送。");
  }
  return chatActionError(error, tr, voice
    ? tr("The voice message could not be processed. Please try again.", "语音消息处理失败，请重试。")
    : tr("The message could not be processed. Please try again.", "消息处理失败，请重试。"));
}

export function toolFailure(error: unknown): ToolRestriction | undefined {
  const detail = failureDetail(error);
  if (detail === "Tool execution is not enabled for this account") return "not_authorized";
  if (detail === "Tool execution is unavailable: VM node not configured") return "not_configured";
  if (detail.startsWith("Virtual machine service unavailable") || detail === "Virtual machine run failed (unavailable)"
    || detail === "Virtual machine task failed or lost contact with its execution node") return "unavailable";
}

export function toolRestrictionMessage(reason: ToolRestriction, tr: TranslateFn, alternative?: string): string {
  const text = reason === "not_configured" ? tr("No execution node is configured.", "尚未配置工具执行节点。")
    : reason === "not_authorized" ? tr("Your account cannot run tools.", "当前账号未获工具执行权限。")
    : tr("The tool execution service is unavailable.", "工具执行服务暂不可用。");
  return text + (alternative
    ? tr(` Switch to ${alternative} for Q&A.`, `可切换到「${alternative}」问答。`)
    : tr(" Contact your administrator.", "请联系管理员。"));
}
