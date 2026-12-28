import type { AppResponseMessage } from "../types";

export interface UiToolEvent {
  dataType?: string;
  /** Count Unicode code points, matching the offsets stored by the API. */
  replyOffset?: number;
  id: string;
  toolName: string;
  args?: unknown;
  status: "running" | "completed" | "failed" | "cancelled";
  ok: boolean;
  content: string;
  createdAt?: string;
  completedAt?: string;
}

export function isToolFailureText(text: string): boolean {
  return /(^|\n)\s*stderr:|(^|\n)\s*error:|failed|failure|exception|traceback|unable to connect|not recognized|timed out|timeout|失败|错误|无法|异常/i.test(text);
}

export function normalizeReasoningStreamChunk(content: string): string {
  return content.replace(/\\n/g, "\n").replace(/\r\n/g, "\n").replace(/\r/g, "\n");
}

export function isReasoningDataType(value: unknown): boolean {
  const dataType = String(value || "").trim().toLowerCase();
  return ["reasoning_content", "reasoning", "thinking", "thought", "thoughts"].includes(dataType);
}

export function stringifyToolValue(value: unknown): string {
  if (value === undefined || value === null || value === "") {
    return "";
  }
  if (typeof value === "string") {
    const trimmed = value.trim();
    if (!trimmed) {
      return "";
    }
    try {
      return JSON.stringify(JSON.parse(trimmed), null, 2);
    } catch {
      return trimmed;
    }
  }
  try {
    return JSON.stringify(value, null, 2);
  } catch {
    return String(value);
  }
}

export function toolEventsFromIntermediateChunk(content: string, dataType = "text", time?: string): UiToolEvent[] {
  const normalized = normalizeReasoningStreamChunk(content).trim();
  if (!normalized && (!isReasoningDataType(dataType) || !content)) {
    return [];
  }
  const toolCallMatch = normalized.match(/^Executing tool:\s*([^\n]+)(?:\n+Arguments:\n([\s\S]*))?$/i);
  if (toolCallMatch && (dataType === "tool_call" || dataType === "text")) {
    return [
      {
        id: `stream_tool_${Date.now()}_${Math.random().toString(36).slice(2, 8)}`,
        dataType: "tool_call",
        toolName: toolCallMatch[1].trim() || "tool",
        args: toolCallMatch[2]?.trim() || {},
        status: "running",
        ok: true,
        content: "",
        createdAt: time,
      },
    ];
  }

  const toolResultMatch = normalized.match(/^Tool result:\n([\s\S]*)$/i);
  if (toolResultMatch && (dataType === "tool_result" || dataType === "text")) {
    const resultText = toolResultMatch[1].trim();
    return [
      {
        id: `stream_tool_result_${Date.now()}_${Math.random().toString(36).slice(2, 8)}`,
        dataType: "tool_result",
        toolName: "tool",
        status: isToolFailureText(resultText) ? "failed" : "completed",
        ok: !isToolFailureText(resultText),
        content: resultText,
        completedAt: time,
      },
    ];
  }

  return [
    {
      id: `stream_event_${Date.now()}_${Math.random().toString(36).slice(2, 8)}`,
      dataType,
      toolName: dataType.startsWith("workflow_") ? "workflow" : dataType === "realtime_function_call" ? "realtime_function_call" : "tool",
      status: isToolFailureText(normalized) ? "failed" : "completed",
      ok: !isToolFailureText(normalized),
      content: isReasoningDataType(dataType) ? normalizeReasoningStreamChunk(content) : normalized,
      createdAt: time,
      completedAt: time,
    },
  ];
}

export function mergeStreamingToolEvents(current: UiToolEvent[], incoming: UiToolEvent[], replyOffset: number): UiToolEvent[] {
  const next = [...current];
  for (const item of incoming) {
    const event = { ...item, replyOffset };
    const last = next[next.length - 1];
    if (isReasoningDataType(event.dataType) && last && last.replyOffset === replyOffset && isReasoningDataType(last.dataType)) {
      next[next.length - 1] = {
        ...last,
        content: last.content + event.content,
        completedAt: event.completedAt || last.completedAt,
      };
    } else {
      const call = event.dataType === "tool_result" && event.toolName === "tool"
        ? [...next].reverse().find((item) => item.dataType === "tool_call")
        : undefined;
      next.push(call ? { ...event, toolName: call.toolName } : event);
    }
  }
  return next;
}

export function isAsrChunk(response: AppResponseMessage): boolean {
  const chunk = response.chunk_message;
  const names = [response.agent_name, chunk.agent_name].map((name) => String(name || "").trim().toLowerCase());
  return names.includes("asr");
}

export interface ReplyState {
  content: string;
  length: number;
  reasoning: string;
  events: UiToolEvent[];
}

export const emptyReply: ReplyState = { content: "", length: 0, reasoning: "", events: [] };

export interface RecoveredTurn {
  input?: string;
  reply: ReplyState;
  citations?: unknown;
  followupQuestions?: string;
}

export interface RecoveredRun {
  id: string;
  created: number;
  historyStartedAt?: string;
  turns: RecoveredTurn[];
}

export function appendRecoveredChunk(turns: RecoveredTurn[], response: AppResponseMessage): RecoveredTurn[] {
  const chunk = response.chunk_message;
  const current = turns[turns.length - 1];
  if (chunk.data_type === "followup_turn") {
    return [...turns, { input: String(chunk.content), reply: emptyReply }];
  }
  if (chunk.data_type === "citations") {
    return [...turns.slice(0, -1), { ...current, citations: chunk.content }];
  }
  if (chunk.data_type === "followup_questions") {
    return [...turns.slice(0, -1), { ...current, followupQuestions: String(chunk.content) }];
  }
  const reply = appendReplyChunk(current.reply, response);
  return reply === current.reply ? turns : [...turns.slice(0, -1), { ...current, reply }];
}

export function appendReplyChunk(reply: ReplyState, response: AppResponseMessage): ReplyState {
  const chunk = response.chunk_message;
  const content = String(chunk.content ?? "");
  if (!content || isAsrChunk(response)) return reply;
  if (chunk.chunk_type === "final_chunk" && chunk.data_type === "text") {
    return { ...reply, content: reply.content + content, length: reply.length + Array.from(content).length };
  }
  const thinking = isReasoningDataType(chunk.data_type);
  if (!thinking && chunk.chunk_type !== "intermediate_chunk") return reply;
  if (["citations", "followup_questions", "audio"].includes(chunk.data_type)) return reply;
  const value = typeof chunk.content === "string" ? content : stringifyToolValue(chunk.content);
  const events = toolEventsFromIntermediateChunk(value, chunk.data_type, chunk.time);
  if (!events.length) return reply;
  return {
    ...reply,
    reasoning: thinking ? reply.reasoning + normalizeReasoningStreamChunk(value) : reply.reasoning,
    events: mergeStreamingToolEvents(reply.events, events, reply.length),
  };
}

type ReplyPart = { text: string } | { events: UiToolEvent[] };

export function toolTraceElapsedSeconds(events: UiToolEvent[]): number {
  let first = Infinity;
  let last = -Infinity;
  for (const { createdAt, completedAt } of events) {
    for (const time of [createdAt, completedAt]) {
      const timestamp = time ? Date.parse(time) : NaN;
      if (Number.isFinite(timestamp)) {
        first = Math.min(first, timestamp);
        last = Math.max(last, timestamp);
      }
    }
  }
  return last > first ? Math.floor((last - first) / 1000) : 0;
}

export function replyParts(content: string, events: UiToolEvent[] = []): ReplyPart[] {
  if (!events.length) return content ? [{ text: content }] : [];
  const parts: ReplyPart[] = [];
  // Only traverse the prefix before the last event. The streaming tail may be large.
  const chars = content[Symbol.iterator]();
  let offset = 0;
  let cursor = 0;
  for (const event of events) {
    const start = cursor;
    const target = event.replyOffset ?? 0;
    if (Number.isSafeInteger(target)) {
      while (offset < target && cursor < content.length) {
        cursor += chars.next().value!.length;
        offset++;
      }
    }
    const text = content.slice(start, cursor);
    if (text.trim()) parts.push({ text });
    const last = parts[parts.length - 1];
    if (last && "events" in last) last.events.push(event);
    else parts.push({ events: [event] });
  }
  const tail = content.slice(cursor);
  if (tail.trim()) parts.push({ text: tail });
  return parts;
}
