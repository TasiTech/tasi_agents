import { Tabs } from "antd";
import type { ApiClient } from "../api/client";
import TaskMonitor from "../components/TaskMonitor";
import type { TranslateFn } from "../types";
import UsagePage from "./UsagePage";

export default function AuditPage({ api, admin, tr }: { api: ApiClient; admin: boolean; tr: TranslateFn }): JSX.Element {
  if (!admin) return <UsagePage api={api} admin={false} tr={tr} />;

  return <Tabs defaultActiveKey="usage" items={[
    { key: "usage", label: tr("Usage statistics", "用量统计"), children: <UsagePage api={api} admin tr={tr} /> },
    { key: "monitor", label: tr("Task Monitoring & Audit", "任务监控与审计"), children: <TaskMonitor api={api} tr={tr} /> },
  ]} />;
}
