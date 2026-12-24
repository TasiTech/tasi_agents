export interface UsageQuota {
  daily_runs: number | null;
  daily_model_calls: number | null;
  daily_sandbox_jobs: number | null;
  daily_mcp_calls: number | null;
  daily_tokens: number | null;
  monthly_tokens: number | null;
}

export interface UsageCounters {
  runs: number;
  model_calls: number;
  unreported_model_calls: number;
  input_tokens: number;
  output_tokens: number;
  tokens: number;
  sandbox_jobs: number;
  sandbox_ms: number;
  mcp_calls: number;
}

export interface UsageSummary {
  user_id: string;
  day: string;
  month: string;
  quota: UsageQuota;
  today: UsageCounters;
  this_month: UsageCounters;
  breakdown: Array<UsageCounters & { agent: string; model: string }>;
  activity: Record<"today" | "this_month", { user_uses: number; agent_uses: number; kb_calls: number }>;
}

export type UsageRankingLimit = 5 | 10 | 20;
export type UsageRankingCategory = "users" | "agents" | "knowledge_bases";
export interface UsageRankingRange {
  start_date: string;
  end_date: string;
}

export type UsageRankings = Record<UsageRankingCategory, { name: string; count: number; owner?: string }[]> & UsageRankingRange & {
  day: string;
  month: string;
  trend: ({ day: string } & Record<UsageRankingCategory, number>)[];
};
