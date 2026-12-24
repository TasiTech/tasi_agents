import { useCallback, useEffect, useState } from "react";
import { Alert, Button, Card, Popconfirm, Select, Space } from "antd";
import type { ApiClient } from "../api/client";
import type { RevisionHistory } from "../api/catalogTypes";
import type { TranslateFn } from "../types";

interface Props {
  api: ApiClient;
  userId: string;
  agentName: string;
  refreshKey: number;
  onPublished: () => Promise<void>;
  tr: TranslateFn;
}

export default function AgentCatalogPanel({ api, userId, agentName, refreshKey, onPublished, tr }: Props): JSX.Element {
  const [history, setHistory] = useState<RevisionHistory>({ production: null, versions: [] });
  const [selected, setSelected] = useState<number>();
  const [preview, setPreview] = useState("");
  const [production, setProduction] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const load = useCallback(async () => {
    if (!agentName) return;
    const result = await api.getRevisionHistory(userId, "agent", agentName);
    const active = result.production ? await api.getRevision(userId, "agent", agentName, result.production) : null;
    setHistory(result);
    setSelected(result.versions[0]?.version);
    setProduction(active ? JSON.stringify(active.payload, null, 2) : "");
  }, [api, agentName, userId]);

  useEffect(() => { void load().catch((err: unknown) => setError(String(err))); }, [load, refreshKey]);

  useEffect(() => {
    let active = true;
    setPreview("");
    if (agentName && selected) void api.getRevision(userId, "agent", agentName, selected).then((revision) => {
      if (active) setPreview(JSON.stringify(revision.payload, null, 2));
    }).catch((err: unknown) => {
      if (active) setError(String(err));
    });
    return () => { active = false; };
  }, [api, userId, agentName, selected]);

  const current = history.production ?? 0;
  const canPublish = selected !== undefined && selected > current;
  const canRollback = selected !== undefined && selected < current;

  async function apply(action: "publish" | "rollback"): Promise<void> {
    if (selected === undefined || (action === "publish" ? !canPublish : !canRollback)) return;
    setBusy(true);
    setError("");
    try {
      if (action === "publish") await api.publishRevision(userId, "agent", agentName, selected, current);
      else await api.rollbackAgentRevision(userId, agentName, selected, current);
      await load();
      await onPublished();
    } catch (err) {
      setError(String(err));
    } finally {
      setBusy(false);
    }
  }

  return <Card size="small" title={tr("Agent versions", "智能体版本")}>
    <Space direction="vertical" style={{ width: "100%" }}>
      {error && <Alert type="error" message={error} />}
      <div className="agent-version-actions">
        <Select aria-label={tr("Agent version", "智能体版本")} style={{ width: "min(260px, 100%)" }} value={selected} disabled={busy}
          onChange={setSelected} placeholder={tr("No saved versions", "暂无版本")}
          options={history.versions.map((item) => ({ value: item.version,
            label: `v${item.version}${current === item.version ? tr(" · Production", " · 生产版") : ""} · ${new Date(item.created * 1000).toLocaleString()}` }))} />
        <Popconfirm title={tr(`Publish version ${selected}?`, `发布版本 v${selected}？`)} onConfirm={() => apply("publish")}>
          <Button type="primary" disabled={busy || !canPublish}>{tr("Publish", "发布")}</Button>
        </Popconfirm>
        <Popconfirm title={tr(`Roll back to version ${selected}?`, `回滚到版本 v${selected}？`)} onConfirm={() => apply("rollback")}>
          <Button disabled={busy || !canRollback}>{tr("Roll back", "回滚")}</Button>
        </Popconfirm>
      </div>
      {preview && <details><summary>{tr("Compare with production", "与当前生产版比较")}</summary>
        <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(min(100%, 260px), 1fr))", gap: 12 }}>
          <div><strong>{tr("Production", "当前生产版")}</strong><pre style={{ whiteSpace: "pre-wrap", maxHeight: 360, overflow: "auto" }}>{production || tr("Awaiting publication", "尚未发布")}</pre></div>
          <div><strong>{tr("Selected version", "所选版本")}</strong><pre style={{ whiteSpace: "pre-wrap", maxHeight: 360, overflow: "auto" }}>{preview}</pre></div>
        </div>
      </details>}
    </Space>
  </Card>;
}
