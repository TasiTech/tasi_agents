export interface McpConnection {
  name: string;
  label: string;
  url: string;
  configured: boolean;
  connected: boolean;
  discovery_required: boolean;
  tools: string[];
  issue: string;
}

export interface BranchPoint { id: string; text: string; type: string; time: string }

export interface MonitoredTask {
  id: string;
  user_id: string;
  agent_name: string;
  status: string;
  created: number;
  started: number | null;
  ended: number | null;
  failure: string;
}

export interface TaskAudit {
  id: number;
  created: number;
  actor: string;
  event: string;
  detail: string;
}

export interface ToolExecutionStats {
  name: string;
  succeeded: number;
  failed: number;
  timed_out: number;
  blocked: number;
}

export interface Team { id: string; name: string; owner: string }
export type ShareKind = "agent" | "prompt" | "kb";
export interface SharedResource { id: string; name: string; kind: ShareKind; owner: string; created: number }
export interface TeamDetail extends Team { members: string[]; items: SharedResource[] }
