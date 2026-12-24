export interface BaseResponse {
  result_code: number;
  result_message?: string;
}

export type UiLanguage = "zh" | "en";
export type TranslateFn = (en: string, zh: string) => string;
export type UserRole = "admin" | "user";

export interface AuthUser {
  user_id: string;
  username: string;
  role: UserRole;
  phone?: string;
}

export interface ChunkMessage {
  chunk_type: "intermediate_chunk" | "final_chunk" | string;
  data_type: "text" | "audio" | "event" | "reasoning_content" | "tool_call" | "tool_result" | "workflow_status" | "workflow_output" | "realtime_function_call" | string;
  content: unknown;
  time: string;
  agent_name?: string;
  emotion?: string;
}

export interface AppResponseMessage {
  user_id: string;
  session_id: string;
  agent_name: string;
  chunk_message: ChunkMessage;
}

export interface HistoryRecord {
  time?: string;
  createdAt?: string;
  startedAt?: string;
  completedAt?: string;
  type: string;
  text: string;
  role?: string;
  reasoning_content?: string;
  tool_calls?: Array<Record<string, unknown>>;
  chunk_type?: string;
  data_type?: string;
  user_id?: string;
  session_id?: string;
  agent_name?: string;
  source?: string;
  name?: string;
  tool_call_id?: string;
  success?: boolean;
  extra?: Record<string, unknown>;
}

export interface FileInfo {
  name: string;
  relative_path: string;
  size: number;
  mtime: number;
}

export type ScheduledTaskType = "once" | "interval" | "daily" | "weekly" | "monthly";

export interface ScheduledTask {
  id: string;
  name: string;
  prompt: string;
  scheduleType: ScheduledTaskType;
  runAt?: string;
  intervalMinutes?: number;
  scheduleHour?: number;
  scheduleMinute?: number;
  scheduleWeekdays?: number[];
  scheduleMonthDays?: number[];
  customCron?: string;
  agentName?: string;
  sessionId?: string;
  timezone?: string;
  deliver?: boolean;
  enabled: boolean;
  isRunning?: boolean;
  status?: string;
  nextRunAt?: string;
  lastRunAt?: string;
  lastResult?: string;
  lastError?: string;
  lastStatus?: string;
  runCount?: number;
  executionMode?: string;
  notifyByEmail?: boolean;
  notifyByWechat?: boolean;
  createdAt?: string;
  updatedAt?: string;
}

export interface ScheduledTaskCreateRequest {
  name: string;
  prompt: string;
  scheduleType: ScheduledTaskType;
  runAt?: string;
  intervalMinutes?: number;
  scheduleHour?: number;
  scheduleMinute?: number;
  scheduleWeekdays?: number[];
  scheduleMonthDays?: number[];
  agentName?: string;
  sessionId?: string;
  timezone?: string;
  deliver?: boolean;
  enabled?: boolean;
  executionMode?: string;
}

export interface ScheduledTaskPatchRequest extends Partial<ScheduledTaskCreateRequest> {
  id: string;
}

export interface LiveQueueTask {
  task_id: string;
  name: string;
  task: string;
  status: "queued" | "running" | "completed" | "failed" | string;
  agent_name?: string;
  session_id?: string;
  parent_session_id?: string;
  created_at?: string;
  started_at?: string;
  finished_at?: string;
  updated_at?: string;
  result?: string;
  error?: string;
  trace?: Array<{
    id?: string;
    task_id?: string;
    title?: string;
    label?: string;
    data_type?: string;
    content?: string;
    time?: string;
  }>;
}
