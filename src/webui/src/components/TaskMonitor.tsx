import { useCallback, useEffect, useState } from "react";
import { Alert, Button, Card, Drawer, Input, List, Popconfirm, Select, Space, Table, Tag } from "antd";
import type { ApiClient } from "../api/client";
import type { MonitoredTask, TaskAudit, ToolExecutionStats } from "../api/collabTypes";
import type { TranslateFn } from "../types";

const active = new Set(["queued", "running", "waiting_approval", "cancelling"]);
const states = ["queued", "running", "waiting_approval", "cancelling", "completed", "failed", "cancelled", "interrupted"];
const pageSize = 20;

export default function TaskMonitor({ api, tr }: { api: ApiClient; tr: TranslateFn }): JSX.Element {
  const [nodes, setNodes] = useState<string[]>([]);
  const [node, setNode] = useState("");
  const [kind, setKind] = useState("run");
  const [status, setStatus] = useState("");
  const [account, setAccount] = useState("");
  const [page, setPage] = useState(1);
  const [total, setTotal] = useState(0);
  const [items, setItems] = useState<MonitoredTask[]>([]);
  const [selected, setSelected] = useState<{ id: string; node: string }>();
  const [events, setEvents] = useState<TaskAudit[]>([]);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [auditMore, setAuditMore] = useState(false);
  const [toolStats, setToolStats] = useState<ToolExecutionStats[]>([]);
  const [toolStatsError, setToolStatsError] = useState(false);
  const [toolStatsBusy, setToolStatsBusy] = useState(true);
  const [toolsRefresh, setToolsRefresh] = useState(0);

  useEffect(() => {
    void api.taskNodes().then(({ nodes }) => { setNodes(nodes); setNode(nodes[0] || ""); }).catch((err: unknown) => setError(String(err)));
  }, [api]);

  const query = useCallback(() => new URLSearchParams({
    kind, status, account, node, offset: String((page - 1) * pageSize), limit: String(pageSize),
  }), [kind, status, account, node, page]);

  useEffect(() => {
    let live = true;
    setBusy(true);
    setItems([]);
    setError("");
    async function load(): Promise<void> {
      try {
        const result = await api.monitorTasks(query());
        if (live) { setItems(result.items); setTotal(result.total); }
      } catch (err) { if (live) setError(String(err)); }
      finally { if (live) setBusy(false); }
    }
    void load();
    return () => { live = false; };
  }, [api, query]);

  async function reload(): Promise<void> {
    setError("");
    setBusy(true);
    try { const result = await api.monitorTasks(query()); setItems(result.items); setTotal(result.total); }
    catch (err) { setError(String(err)); }
    finally { setBusy(false); }
  }

  useEffect(() => {
    let live = true;
    setToolStats([]);
    setToolStatsError(false);
    setToolStatsBusy(true);
    void api.toolExecutionStats(node, account).then(({ items }) => {
      if (live) setToolStats(items);
    }).catch(() => {
      if (live) setToolStatsError(true);
    }).finally(() => {
      if (live) setToolStatsBusy(false);
    });
    return () => { live = false; };
  }, [api, node, account, toolsRefresh]);

  useEffect(() => {
    if (!selected) return;
    let live = true;
    setEvents([]);
    setAuditMore(false);
    void api.taskAudit(selected.id, selected.node).then(({ events }) => {
      if (live) { setEvents(events); setAuditMore(events.length === 50); }
    }).catch((err: unknown) => { if (live) setError(String(err)); });
    return () => { live = false; };
  }, [api, selected]);

  return <Card>
    <Space wrap style={{ marginBottom: 12 }}>
      {!!nodes.length && <Select aria-label={tr("Node", "执行节点")} value={node} options={nodes.map((value) => ({ value }))}
        onChange={(value) => { setNode(value); setPage(1); }} />}
      <Select value={kind} aria-label={tr("Task type", "任务类型")} onChange={(value) => { setKind(value); setPage(1); }}
        options={[{ value: "run", label: tr("Agent runs", "Agent 任务") }, { value: "sandbox", label: tr("Sandbox executions", "沙箱执行") }]} />
      <Select allowClear value={status || undefined} placeholder={tr("All statuses", "全部状态")} style={{ minWidth: 155 }}
        options={states.map((value) => ({ value }))} onChange={(value) => { setStatus(value || ""); setPage(1); }} />
      <Input.Search placeholder={tr("User ID", "用户 ID")} allowClear onSearch={(value) => { setAccount(value.trim()); setPage(1); }} />
      <Input.Search placeholder={tr("Audit by task ID", "按任务 ID 查审计")} onSearch={(value) => {
        if (value.trim()) setSelected({ id: value.trim(), node });
      }} />
      <Button onClick={() => { void reload(); setToolsRefresh((count) => count + 1); }} loading={busy || toolStatsBusy}>{tr("Refresh", "刷新")}</Button>
    </Space>
    {error && <Alert type="error" message={error} />}
    <Table rowKey="id" size="small" loading={busy} dataSource={items} scroll={{ x: 750 }}
      pagination={{ current: page, pageSize, total, showSizeChanger: false, onChange: setPage }} columns={[
        { title: tr("Task", "任务"), render: (_, row) => <Button type="link" onClick={() => setSelected({ id: row.id, node })}>{row.agent_name || row.id.slice(0, 12)}</Button> },
        { title: tr("User", "用户"), dataIndex: "user_id" },
        { title: tr("Status", "状态"), dataIndex: "status", render: (value: string) => <Tag>{value}</Tag> },
        { title: tr("Created", "创建时间"), dataIndex: "created", render: (value: number) => new Date(value * 1000).toLocaleString() },
        { title: tr("Elapsed", "耗时"), render: (_, row) => `${Math.max(0, Math.round((active.has(row.status) ? Date.now() / 1000 : row.ended || row.created) - (row.started || row.created)))} s` },
        { title: tr("Failure", "失败类别"), dataIndex: "failure" },
        { title: tr("Action", "操作"), render: (_, row) => active.has(row.status) && row.status !== "cancelling" && (
          <Popconfirm title={tr("Cancel this task?", "取消该任务？")} onConfirm={async () => {
            try { await api.cancelMonitoredTask(row.id, node); await reload(); } catch (err) { setError(String(err)); }
          }}><Button danger size="small">{tr("Cancel", "取消")}</Button></Popconfirm>
        ) },
      ]} />
    <h3>{tr("Tool executions · Last 7 days", "工具执行统计 · 最近 7 天")}</h3>
    {toolStatsError && <Alert type="error" message={tr("Unable to load tool statistics.", "暂时无法加载工具执行统计。")} />}
    <Table rowKey="name" size="small" loading={toolStatsBusy} dataSource={toolStats} scroll={{ x: 540 }}
      locale={{ emptyText: tr("No tool execution records", "暂无工具执行记录") }}
      pagination={toolStats.length > 10 ? { pageSize: 10, showSizeChanger: false } : false} columns={[
        { title: tr("Tool", "工具"), dataIndex: "name" },
        { title: tr("Succeeded", "成功"), dataIndex: "succeeded", align: "right", sorter: (a, b) => a.succeeded - b.succeeded },
        { title: tr("Failed", "失败"), dataIndex: "failed", align: "right", sorter: (a, b) => a.failed - b.failed },
        { title: tr("Timed out", "超时"), dataIndex: "timed_out", align: "right", sorter: (a, b) => a.timed_out - b.timed_out },
        { title: tr("Blocked", "拦截"), dataIndex: "blocked", align: "right", sorter: (a, b) => a.blocked - b.blocked },
      ]} />
    <Drawer open={!!selected} onClose={() => setSelected(undefined)} title={tr("Task audit", "任务审计")}>
      <List dataSource={events} rowKey="id" renderItem={(event) => <List.Item>
        <List.Item.Meta title={event.event} description={`${new Date(event.created * 1000).toLocaleString()} · ${event.actor}${event.detail ? ` · ${event.detail}` : ""}`} />
      </List.Item>} />
      {selected && auditMore && <Button onClick={async () => {
        try {
          const result = await api.taskAudit(selected.id, selected.node, events[events.length - 1]?.id);
          setEvents((old) => [...old, ...result.events]);
          setAuditMore(result.events.length === 50);
        } catch (err) { setError(String(err)); }
      }}>{tr("Earlier events", "更早的事件")}</Button>}
    </Drawer>
  </Card>;
}
