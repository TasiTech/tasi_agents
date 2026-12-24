import { useEffect, useState } from "react";
import { Alert, Button, Card, Form, Input, InputNumber, Select, Space, Switch, Typography } from "antd";
import type { ApiClient } from "../api/client";
import type { AgentRuntimeSettings } from "../api/runtimeTypes";
import type { TranslateFn } from "../types";

export default function AgentRuntimeSettingsCard({ api, tr }: { api: ApiClient; tr: TranslateFn }): JSX.Element {
  const [form] = Form.useForm();
  const [settings, setSettings] = useState<AgentRuntimeSettings>();
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  useEffect(() => { void api.getAgentRuntimeSettings().then(({ settings: value }) => {
    setSettings(value); form.setFieldsValue({ ...value, allow: value.allow.join("\n"), ask: value.ask.join("\n"), deny: value.deny.join("\n") });
  }).catch((err: unknown) => setError(String(err))); }, [api, form]);
  return <Card>
    {error && <Alert type="error" message={error} />}{message && <Alert type="success" message={message} />}
    <Typography.Paragraph>{tr("Closing a page detaches the view. Stop task cancels execution. Tool discovery only searches tools already equipped on the agent.", "关闭页面后任务继续运行；停止任务会取消执行。工具检索只查找当前 Agent 已装备的工具。")}</Typography.Paragraph>
    <Form form={form} layout="vertical" onFinish={(values) => {
      if (!settings) return;
      const next = { ...settings, ...values } as AgentRuntimeSettings;
      for (const key of ["allow", "ask", "deny"] as const) next[key] = String(values[key] || "").split(/\r?\n/).map((item) => item.trim()).filter(Boolean);
      setBusy(true); setError(""); setMessage("");
      void api.saveAgentRuntimeSettings(next).then(({ settings: value }) => { setSettings(value); setMessage(tr("Runtime policy saved", "运行策略已保存")); }).catch((err: unknown) => setError(String(err))).finally(() => setBusy(false));
    }}>
      <Form.Item name="approval_mode" label={tr("Default tool review", "默认工具审批")}><Select options={[
        { value: "off", label: tr("Off", "关闭默认询问") }, { value: "writes", label: tr("Review writes and unknown tools", "询问写操作及未知工具") }, { value: "all", label: tr("Review all tools", "询问所有工具") },
      ]} /></Form.Item>
      <Typography.Paragraph type="secondary">{tr("Rules use glob patterns, one per line. Deny takes precedence over ask and allow. MCP names use mcp:server:tool.", "规则每行一个，支持通配符；拒绝优先于询问和允许。MCP 工具格式为 mcp:服务名:工具名。")}</Typography.Paragraph>
      <Space wrap align="start">{(["deny", "ask", "allow"] as const).map((key) => <Form.Item key={key} name={key} label={key === "deny" ? tr("Deny", "拒绝") : key === "ask" ? tr("Ask", "询问") : tr("Allow", "允许")}><Input.TextArea rows={3} style={{ width: 240 }} /></Form.Item>)}</Space>
      <Space wrap align="start">
        <Form.Item name="approval_timeout_seconds" label={tr("Review timeout (s)", "审批超时（秒）")}><InputNumber min={10} max={3600} /></Form.Item>
        <Form.Item name="max_run_seconds" label={tr("Task time limit (s)", "任务最长时间（秒）")}><InputNumber min={30} max={14400} /></Form.Item>
        <Form.Item name="max_live_runs" label={tr("Global active task limit", "全局活动任务上限")}><InputNumber min={1} max={128} /></Form.Item>
        <Form.Item name="max_live_runs_per_user" label={tr("User active task limit", "每用户活动任务上限")}><InputNumber min={1} max={16} /></Form.Item>
      </Space>
      <Form.Item name="deferred_tools_enabled" label={tr("Load tools on demand", "工具按需加载")} valuePropName="checked"><Switch /></Form.Item>
      <Form.Item name="deferred_tools_threshold" label={tr("Defer when equipped tools exceed", "装备工具数超过此值时启用")}><InputNumber min={1} max={100} /></Form.Item>
      <Form.Item name="programmatic_tools_enabled" label={tr("Allow sandbox programs to call equipped remote MCP tools", "允许沙箱程序批量调用已装备的远程 MCP 工具")} valuePropName="checked"><Switch /></Form.Item>
      <Form.Item name="programmatic_max_calls" label={tr("MCP calls per program", "每个程序的 MCP 调用上限")}><InputNumber min={1} max={256} /></Form.Item>
      <Button type="primary" htmlType="submit" loading={busy} disabled={!settings}>{tr("Save runtime policy", "保存运行策略")}</Button>
    </Form>
  </Card>;
}
