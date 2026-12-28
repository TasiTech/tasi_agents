export interface ChatRun {
  id: string;
  user_id: string;
  session_id: string;
  agent_name: string;
  status: "running" | "waiting_approval" | "cancelling" | "completed" | "failed" | "cancelled" | "interrupted";
  created: number;
  /** Start time in the server's session-history clock. */
  history_started_at?: string;
  updated: number;
  last_event: number;
  error: string;
  worker_done?: boolean;
  pending_followups?: Array<{ id: string; text: string }>;
}

export interface ToolApproval {
  id: string;
  allow_chat?: boolean;
  run_id: string;
  session_id: string;
  tool: string;
  arguments: Record<string, unknown>;
  created: number;
  expires: number;
  status: string;
  decision: string;
}

export interface AgentRuntimeSettings {
  approval_mode: "off" | "writes" | "all";
  allow: string[];
  ask: string[];
  deny: string[];
  approval_timeout_seconds: number;
  max_run_seconds: number;
  max_live_runs: number;
  max_live_runs_per_user: number;
  max_events: number;
  max_event_mb: number;
  deferred_tools_enabled: boolean;
  deferred_tools_threshold: number;
  programmatic_tools_enabled: boolean;
  programmatic_max_calls: number;
}

export type RunConcurrency = Pick<AgentRuntimeSettings, "max_live_runs" | "max_live_runs_per_user">;
