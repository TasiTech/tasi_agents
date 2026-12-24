import { useEffect, useState } from "react";
import { Alert, Button, Card, Input, InputNumber, Select, Space, Tag, Typography } from "antd";
import type { ApiClient } from "../api/client";
import type { TuningBaseline, TuningCase, TuningCaseResult, TuningComparison, TuningOptions } from "../api/kbTuningTypes";
import type { TranslateFn } from "../types";

interface Props {
  api: ApiClient;
  userId: string;
  kbId: string;
  kbIds: string[];
  indexingKbIds: Set<string>;
  initialOptions: TuningOptions;
  tr: TranslateFn;
}

function retrievalLabels(tr: TranslateFn): Record<TuningOptions["retrieval_type"], string> {
  return { rt_hybrid: tr("Hybrid", "混合检索"), rt_vector: tr("Vector", "向量检索"),
    rt_keyword: tr("Keyword", "关键词检索"), rt_regex: tr("Regular expression", "正则表达式检索") };
}

function describeOptions(options: TuningOptions, tr: TranslateFn): string {
  const type = retrievalLabels(tr)[options.retrieval_type];
  const version = options.doc_version.trim() || tr("All versions", "全部版本");
  const threshold = options.retrieval_type === "rt_regex" ? "" : ` · ${tr("Threshold", "阈值")} ${options.retrieval_threshold}`;
  return `${type} · Top K ${options.top_k}${threshold} · ${version}`;
}

function SearchOptions({ value, onChange, disabled, tr }: {
  value: TuningOptions;
  onChange: (options: TuningOptions) => void;
  disabled: boolean;
  tr: TranslateFn;
}): JSX.Element {
  return <div className="kb-tuning-fields">
    <label>{tr("Retrieval type", "检索方式")}
      <Select value={value.retrieval_type} disabled={disabled} aria-label={tr("Retrieval type", "检索方式")}
        onChange={(retrieval_type: TuningOptions["retrieval_type"]) => onChange({ ...value, retrieval_type })}
        options={Object.entries(retrievalLabels(tr)).map(([value, label]) => ({ value, label }))} />
    </label>
    <label>Top K
      <InputNumber min={1} max={10} precision={0} disabled={disabled} value={value.top_k} aria-label="Top K"
        onChange={(top_k) => onChange({ ...value, top_k: top_k ?? 5 })} />
    </label>
    {value.retrieval_type !== "rt_regex" && <label>{tr("Score threshold", "检索阈值")}
      <InputNumber min={-1} step={0.05} disabled={disabled} value={value.retrieval_threshold}
        aria-label={tr("Score threshold", "检索阈值")}
        onChange={(retrieval_threshold) => onChange({ ...value, retrieval_threshold: retrieval_threshold ?? 0.1 })} />
    </label>}
    <label>{tr("Document version", "文档版本")}
      <Input value={value.doc_version} maxLength={128} disabled={disabled}
        placeholder={tr("All versions", "全部版本")} onChange={(event) => onChange({ ...value, doc_version: event.target.value })} />
    </label>
  </div>;
}

function SearchResult({ label, result, tr }: { label: string; result: TuningCaseResult; tr: TranslateFn }): JSX.Element {
  const match = result.first_match;
  return <section className="kb-tuning-result" aria-label={label}>
    <Space wrap>
      <strong>{label}</strong>
      {result.case.expected_text && <Tag color={match ? "success" : "default"}>
        {match ? tr(`First match #${match}`, `首个命中第 ${match} 位`) : tr("No match", "未命中")}
      </Tag>}
      <Typography.Text type="secondary">{tr(`${result.hits.length} passages`, `${result.hits.length} 个片段`)} · {result.elapsed_ms} ms</Typography.Text>
    </Space>
    <ol>
      {result.hits.map((hit, index) => <li key={index}>
        {(hit.document || hit.doc_version) && <Typography.Text type="secondary">
          {[hit.document, hit.doc_version].filter(Boolean).join(" · ")}
        </Typography.Text>}
        <div>{hit.text}</div>
      </li>)}
    </ol>
  </section>;
}

export default function KbTuningPanel({ api, userId, kbId, kbIds, indexingKbIds, initialOptions, tr }: Props): JSX.Element {
  const [baseline, setBaseline] = useState<TuningBaseline | null>(null);
  const [baselineOptions, setBaselineOptions] = useState(initialOptions);
  const [candidateOptions, setCandidateOptions] = useState(initialOptions);
  const [candidateKb, setCandidateKb] = useState(kbId);
  const [cases, setCases] = useState<TuningCase[]>([{ query: "", expected_text: "" }]);
  const [comparison, setComparison] = useState<TuningComparison | null>(null);
  const [editingBaseline, setEditingBaseline] = useState(false);
  const [pending, setPending] = useState<"load" | "baseline" | "compare" | null>("load");
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;
    void api.getKbTuningBaseline(userId, kbId).then(({ baseline: saved }) => {
      if (!active || !saved) return;
      setBaseline(saved);
      setCases(saved.run.results.map((row) => row.case));
      setBaselineOptions(saved.run.options);
      setCandidateOptions(saved.run.options);
    }).catch((err: unknown) => {
      if (active) setError(String(err));
    }).finally(() => {
      if (active) setPending(null);
    });
    return () => { active = false; };
  }, [api, kbId, userId]);

  async function captureBaseline(): Promise<void> {
    setPending("baseline");
    setError("");
    try {
      const response = await api.captureKbTuningBaseline(userId, kbId, baselineOptions, cases);
      setBaseline(response.baseline);
      setCandidateOptions(response.baseline.run.options);
      setComparison(null);
      setEditingBaseline(false);
    } catch (err) {
      setError(String(err));
    } finally {
      setPending(null);
    }
  }

  async function compare(): Promise<void> {
    if (!baseline) return;
    setPending("compare");
    setError("");
    setComparison(null);
    try {
      setComparison(await api.compareKbTuning(userId, kbId, baseline.id, candidateKb, candidateOptions));
    } catch (err) {
      setError(String(err));
    } finally {
      setPending(null);
    }
  }

  const docList = <a href="#kb-indexed-documents">{tr("Open indexed documents", "查看索引文档")}</a>;
  const editCases = !baseline || editingBaseline;
  const before = baseline?.run;
  const after = comparison?.candidate;

  return <Space direction="vertical" size="middle" style={{ width: "100%" }}>
    {error && <Alert type="error" showIcon message={error} />}
    <Card size="small" title={tr("Update changed content", "更新变更内容")} loading={pending === "load"}>
      <Space direction="vertical" style={{ width: "100%" }}>
        {editCases && <>
          <Typography.Text type="secondary">{tr(
            "Capture the baseline before editing documents. Add expected text to measure whether a passage answers each test query.",
            "先保存调整前基线，再更新文档。可以为每个测试问题填写预期出现的原文，用于统计命中。",
          )}</Typography.Text>
          {cases.map((item, index) => <div className="kb-tuning-case" key={index}>
            <Input value={item.query} maxLength={400} disabled={!!pending} placeholder={tr("Test question", "测试问题")}
              aria-label={`${tr("Test question", "测试问题")} ${index + 1}`}
              onChange={(event) => setCases(cases.map((row, position) => position === index ? { ...row, query: event.target.value } : row))} />
            <Input value={item.expected_text} maxLength={200} disabled={!!pending} placeholder={tr("Expected text (optional)", "预期原文（选填）")}
              aria-label={`${tr("Expected text", "预期原文")} ${index + 1}`}
              onChange={(event) => setCases(cases.map((row, position) => position === index ? { ...row, expected_text: event.target.value } : row))} />
            {cases.length > 1 && <Button type="text" disabled={!!pending}
              onClick={() => setCases(cases.filter((_, position) => position !== index))}>{tr("Remove", "移除")}</Button>}
          </div>)}
          <Button disabled={!!pending || cases.length >= 10} onClick={() => setCases([...cases, { query: "", expected_text: "" }])}>
            {tr("Add test question", "添加测试问题")}
          </Button>
          <SearchOptions value={baselineOptions} onChange={setBaselineOptions} disabled={!!pending} tr={tr} />
          {indexingKbIds.has(kbId) && <Typography.Text type="secondary">{tr("Wait for indexing to finish before capturing the baseline.", "当前知识库正在入库，请等待后采集基线。")}</Typography.Text>}
          <Space wrap>
            <Button type="primary" loading={pending === "baseline"} disabled={!!pending || indexingKbIds.has(kbId) || cases.some((item) => !item.query.trim())}
              onClick={() => void captureBaseline()}>{baseline ? tr("Replace baseline with current results", "用当前检索结果替换基线") : tr("Capture baseline", "保存调整前基线")}</Button>
            {baseline && <Button disabled={!!pending} onClick={() => {
              setCases(baseline.run.results.map((row) => row.case));
              setBaselineOptions(baseline.run.options);
              setEditingBaseline(false);
            }}>{tr("Cancel", "取消")}</Button>}
          </Space>
        </>}
        {baseline && !editingBaseline && <>
          <Space wrap>
            <Tag color="success">{tr("Baseline saved", "基线已保存")}</Tag>
            <Typography.Text type="secondary">{baseline.run.results.length} {tr("questions", "个问题")} · {new Date(baseline.captured_at).toLocaleString()}</Typography.Text>
            <Button size="small" disabled={!!pending} onClick={() => setEditingBaseline(true)}>{tr("Capture a new baseline", "重新采集基线")}</Button>
          </Space>
          <Typography.Text type="secondary">{describeOptions(baseline.run.options, tr)}</Typography.Text>
          <Typography.Text>{tr(
            "Update the changed passages or add revised documents in the indexed documents list. To compare work in a separate knowledge base, index the revised content there and select it below.",
            "从索引文档列表编辑发生变化的片段，或添加新版文档。也可以把新版文档入库到另一座知识库，随后选择该库进行对比。",
          )}</Typography.Text>
          {docList}
        </>}
      </Space>
    </Card>

    {baseline && !editingBaseline && <>
      <Card size="small" title={tr("Tune retrieval", "调整检索")}>
        <Space direction="vertical" style={{ width: "100%" }}>
          <label className="kb-tuning-kb">{tr("Candidate knowledge base", "调整后的知识库")}
            <Select value={candidateKb} disabled={!!pending} aria-label={tr("Candidate knowledge base", "调整后的知识库")}
              options={kbIds.filter((id) => !id.startsWith("teamkb_")).map((id) => ({ value: id, label: id }))}
              onChange={(id: string) => { setCandidateKb(id); setComparison(null); }} />
          </label>
          <SearchOptions value={candidateOptions} onChange={(options) => { setCandidateOptions(options); setComparison(null); }} disabled={!!pending} tr={tr} />
        </Space>
      </Card>

      <Card size="small" title={tr("Compare results", "对比效果")}>
        <Space direction="vertical" style={{ width: "100%" }}>
          <Button type="primary" loading={pending === "compare"} disabled={!!pending || !kbIds.includes(candidateKb) || indexingKbIds.has(candidateKb)}
            onClick={() => void compare()}>{tr("Run comparison", "运行前后对比")}</Button>
          {indexingKbIds.has(candidateKb) && <Typography.Text type="secondary">{tr("Wait for indexing to finish before comparing.", "调整后的知识库正在入库，请等待后对比。")}</Typography.Text>}
          {before && after && comparison && <>
            <Typography.Text role="status" strong>{before.labeled_count ? tr(
              `Labeled questions matched ${before.matched_count}/${before.labeled_count} → ${after.matched_count}/${after.labeled_count}`,
              `标注问题命中 ${before.matched_count}/${before.labeled_count} → ${after.matched_count}/${after.labeled_count}`,
            ) : tr("Passages retrieved for the same test questions", "同组测试问题的前后检索结果")}</Typography.Text>
            <div className="kb-tuning-comparison">
              <Typography.Text type="secondary">{tr("Before", "调整前")} · {kbId} · {describeOptions(before.options, tr)}</Typography.Text>
              <Typography.Text type="secondary">{tr("After", "调整后")} · {comparison.candidate_kb_id} · {describeOptions(after.options, tr)}</Typography.Text>
            </div>
            <div className="result-list">
              {before.results.map((result, index) => <details key={index} open={index === 0}>
                <summary>{result.case.query}</summary>
                {result.case.expected_text && <p className="hint">{tr("Expected text", "预期原文")} · {result.case.expected_text}</p>}
                <div className="kb-tuning-comparison">
                  <SearchResult label={tr("Before", "调整前")} result={result} tr={tr} />
                  <SearchResult label={tr("After", "调整后")} result={after.results[index]} tr={tr} />
                </div>
              </details>)}
            </div>
          </>}
        </Space>
      </Card>
    </>}
  </Space>;
}
