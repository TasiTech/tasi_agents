export interface TuningOptions {
  retrieval_type: "rt_keyword" | "rt_vector" | "rt_hybrid" | "rt_regex";
  top_k: number;
  retrieval_threshold: number;
  doc_version: string;
}

export interface TuningCase {
  query: string;
  expected_text: string;
}

export interface TuningCaseResult {
  case: TuningCase;
  first_match: number | null;
  elapsed_ms: number;
  hits: Array<{ text: string; document: string; doc_version: string }>;
}

export interface TuningRun {
  options: TuningOptions;
  results: TuningCaseResult[];
  labeled_count: number;
  matched_count: number;
}

export interface TuningBaseline {
  id: string;
  captured_at: string;
  run: TuningRun;
}

export interface TuningComparison {
  baseline_id: string;
  candidate_kb_id: string;
  candidate: TuningRun;
}
