import { useCallback, useEffect, useRef, useState } from "react";
import { Alert, Button, Card, Descriptions, Flex, Input, Modal, Popconfirm, Space, Statistic, Table, Tabs, Tag, Typography } from "antd";
import { DownOutlined, RightOutlined } from "@ant-design/icons";
import type { ApiClient } from "../api/client";
import { executionPolicy, sandboxPolicy, type SandboxStatus, type UserVm, type VmExecution, type VmInventory, type VmSession } from "../api/sandboxTypes";
import AgentRuntimeSettingsCard from "../components/AgentRuntimeSettingsCard";
import VmExecutionSettings from "../components/VmExecutionSettings";
import VmImageArchives, { useVmImageArchives } from "../components/VmImageArchives";
import type { TranslateFn } from "../types";

interface Props {
  api: ApiClient;
  tr: TranslateFn;
  initial: SandboxStatus;
  onModeChange: (next: SandboxStatus) => void;
  tab: string;
  onTabChange: (tab: string) => void;
}

function duration(seconds: number, tr: TranslateFn): string {
  return seconds % 60 ? `${seconds} ${tr("sec", "秒")}` : `${seconds / 60} ${tr("min", "分钟")}`;
}

function stateTag(state: string, tr: TranslateFn, dockerBackend = false) {
  const labels: Record<string, [string, string]> = {
    starting: ["processing", tr("Starting", "启动中")],
    running: ["success", tr("Running", "运行中")],
    stopping: ["processing", dockerBackend ? tr("Stopping", "停止中") : tr("Stopping", "关机中")],
    stopped: ["default", dockerBackend ? tr("Stopped", "已停止") : tr("Stopped", "已关机")],
    quarantined: ["error", tr("Quarantined", "已隔离")],
    cancelling: ["warning", tr("Cancelling", "取消中")],
    queued: ["processing", tr("Queued", "排队中")],
  };
  const [color, label] = labels[state] ?? ["default", state];
  return <Tag color={color}>{label}</Tag>;
}

export default function VmSandboxPage({ api, tr, initial, onModeChange, tab, onTabChange }: Props): JSX.Element {
  const initialTab = useRef(tab);
  const [inventory, setInventory] = useState<VmInventory>();
  const [status, setStatus] = useState(initial);
  const dockerBackend = status.execution_backend === "docker";
  const plainDocker = dockerBackend && status.docker_runtime === "docker";
  const imagePolicy = dockerBackend ? status.vm_execution : undefined;
  const imageControllerReady = dockerBackend && status.vm_configured === true && !!inventory
    && (inventory.runtimes ?? ["docker"]).includes("docker");
  const archives = useVmImageArchives(api, tab === "images" || tab === "execution" ? tab : undefined);
  const { queryVms } = sandboxPolicy(status);
  const [error, setError] = useState<"node" | "policy">();
  const [notice, setNotice] = useState<{ type: "error" | "success"; message: string }>();
  const [busy, setBusy] = useState(false);
  const [saveTarget, setSaveTarget] = useState<UserVm>();
  const [imageName, setImageName] = useState("");
  const [saving, setSaving] = useState(false);
  const [saveError, setSaveError] = useState("");
  const sequence = useRef(0);
  const refresh = useCallback(async (known?: SandboxStatus, background = false) => {
    const current = ++sequence.current;
    if (!background) setBusy(true);
    let phase: "policy" | "node" = "policy";
    try {
      const next = known ?? await api.getSandboxStatus();
      if (current !== sequence.current) return;
      const deployment = sandboxPolicy(next);
      if (deployment.mode !== "vm") { onModeChange(next); return; }
      setStatus(next);
      if (!deployment.queryVms) {
        setInventory(undefined);
        setError(undefined);
        return;
      }
      phase = "node";
      const value = await api.getUserVms();
      if (!Array.isArray(value.instances) || !value.limits) throw new Error("Invalid VM status");
      if (current !== sequence.current) return;
      setInventory(value);
      setError(undefined);
    } catch {
      if (current !== sequence.current) return;
      setInventory(undefined);
      setError(phase);
    } finally {
      if (current === sequence.current) setBusy(false);
    }
  }, [api, onModeChange]);

  useEffect(() => {
    if (initialTab.current !== "runtime") void refresh(initial);
    return () => { sequence.current++; };
  }, [initial, refresh]);
  useEffect(() => {
    if (tab !== "instances" || busy || !queryVms || error) return;
    const id = window.setInterval(() => {
      if (document.visibilityState === "visible") void refresh(undefined, true);
    }, 15000);
    return () => window.clearInterval(id);
  }, [busy, tab, refresh, queryVms, error]);

  const syncExecution = async (value?: VmExecution) => {
    const current = ++sequence.current;
    setBusy(true);
    try {
      const next = value ? await api.updateVmExecution(executionPolicy(value, dockerBackend)) : await api.getSandboxStatus();
      if (!next.vm_execution) throw new Error("Missing VM execution settings");
      if (current === sequence.current) void refresh(next, true);
    } catch (err) {
      if (dockerBackend && value && current === sequence.current) void refresh();
      throw err;
    } finally {
      setBusy(false);
    }
  };

  const act = async (operation: () => Promise<unknown>, message: string) => {
    sequence.current++;
    setBusy(true);
    setNotice(undefined);
    try {
      await operation();
      setNotice({ type: "success", message });
    } catch {
      setNotice({ type: "error", message: tr(
        "The operation was not confirmed. Check the current status before retrying.",
        "操作未确认，请核对最新状态后再试。",
      ) });
    } finally {
      await refresh();
    }
  };

  const validName = /^[a-z0-9][a-z0-9._-]{0,47}$/.test(imageName.trim());
  const saveImage = async () => {
    if (!saveTarget || !validName || saving) return;
    setSaving(true);
    setSaveError("");
    try {
      const { image } = await api.saveUserContainerImage(saveTarget.user_id, saveTarget.generation, imageName.trim());
      archives.addImage(image);
      setSaveTarget(undefined);
      onTabChange("images");
      setNotice({ type: "success", message: tr("Image saved.", "镜像已保存。") });
    } catch (err) {
      const code = err instanceof Error ? err.message.match(/^HTTP (\d+)/)?.[1] : undefined;
      setSaveError(code === "409" ? tr("The container is busy or has changed. Refresh before retrying.", "容器忙或状态已变化，请刷新后再试。")
        : code === "413" ? tr("The image exceeds the size limit.", "镜像超过大小限制。")
        : tr("Could not save the image.", "保存镜像失败。"));
    } finally {
      setSaving(false);
    }
  };

  const limits = inventory?.limits;
  const instancesTitle = dockerBackend ? tr("User containers", "用户容器") : tr("User VMs", "用户虚拟机");
  const stopLabel = dockerBackend ? tr("Stop", "停止") : tr("Shut down", "关机");
  const caps = inventory?.resource_caps;
  const showResources = inventory?.instances.some(vm => vm.resources);
  const refreshButton = <Button loading={busy} onClick={() => {
    setNotice(undefined);
    if (tab === "execution") void archives.run({ kind: "list" });
    void refresh();
  }}>
    {error ? tr("Retry", "重试") : tr("Refresh", "刷新")}
  </Button>;
  const policy = <Flex vertical gap={12}>
    {status.vm_execution && <VmExecutionSettings settings={status.vm_execution} inventory={inventory} tr={tr} dockerBackend={dockerBackend}
      plainDocker={plainDocker}
      imageControllerReady={imageControllerReady}
      archives={archives.library?.images} archiveError={archives.failure?.kind === "list"}
      archiveBusy={!!archives.pending || (dockerBackend && busy)}
      onSave={syncExecution} onReload={() => syncExecution()} />}
    <Card size="small" title={tr("Overview", "运行概况")} extra={refreshButton}>
      <Flex align="center" wrap="wrap" gap={16}>
        <Statistic style={{ flex: "1 1 120px" }} title={dockerBackend ? tr("Running containers", "运行中容器") : tr("Running VMs", "运行中虚拟机")}
          value={inventory?.instances.filter(vm => vm.status === "running").length ?? "—"} />
        <Statistic style={{ flex: "1 1 120px" }} title={tr("Active sessions", "活跃会话")}
          value={inventory?.instances.reduce((sum, vm) => sum + vm.active_sessions, 0) ?? "—"} />
        <Statistic style={{ flex: "1 1 120px" }} title={tr("Queued runs", "排队任务")}
          value={inventory?.instances.reduce((sum, vm) => sum + vm.pending, 0) ?? "—"} />
      </Flex>
    </Card>
    {limits && <Card size="small" title={tr("Resource limits", "资源限制")}>
      <Descriptions bordered size="small" column={{ xs: 1, sm: 2, md: 2, lg: 3, xl: 3, xxl: 3 }}>
        <Descriptions.Item label={dockerBackend ? tr("Container limit", "容器上限") : tr("VM limit", "虚拟机上限")}>{limits.max_vms}</Descriptions.Item>
        <Descriptions.Item label={tr("Concurrent sessions per user", "每用户并发会话")}>{limits.max_sessions}</Descriptions.Item>
        <Descriptions.Item label={tr("Queued runs per user", "每用户排队上限")}>{limits.max_pending}</Descriptions.Item>
        <Descriptions.Item label={dockerBackend ? tr("Idle stop", "空闲停止") : tr("Idle shutdown", "空闲关机")}>{duration(limits.idle_seconds, tr)}</Descriptions.Item>
        <Descriptions.Item label={tr("Queue timeout", "排队超时")}>{duration(limits.queue_timeout, tr)}</Descriptions.Item>
        <Descriptions.Item label={tr("Run timeout", "执行超时")}>{duration(limits.run_seconds, tr)}</Descriptions.Item>
        {caps ? <>
          <Descriptions.Item label={tr("vCPU limit", "vCPU 上限")}>{caps.vcpus}</Descriptions.Item>
          <Descriptions.Item label={tr("Memory limit", "内存上限")}>{caps.memory_mib} MiB</Descriptions.Item>
          <Descriptions.Item label={dockerBackend ? tr("Max workspace quota (soft)", "工作区配额上限（软限制）") : tr("Disk limit", "数据盘上限")}>{caps.data_gib} GiB</Descriptions.Item>
        </> : <>
          {limits.vcpus != null && <Descriptions.Item label={tr("Default vCPU", "默认 vCPU")}>{limits.vcpus}</Descriptions.Item>}
          {limits.memory_mib != null && <Descriptions.Item label={tr("Default memory", "默认内存")}>{limits.memory_mib} MiB</Descriptions.Item>}
          {limits.data_gib != null && <Descriptions.Item label={dockerBackend ? tr("Default workspace quota (soft)", "默认工作区配额（软限制）") : tr("Default disk", "默认数据盘")}>{limits.data_gib} GiB</Descriptions.Item>}
        </>}
      </Descriptions>
    </Card>}
  </Flex>;

  const sessions = (vm: UserVm) => <Table<VmSession> rowKey="run_id" dataSource={vm.sessions}
    size="small" pagination={false} columns={[
      { title: tr("Conversation", "会话"), dataIndex: "session_id", ellipsis: true },
      { title: tr("Run", "任务"), dataIndex: "run_id", ellipsis: true },
      { title: tr("Status", "状态"), dataIndex: "status", width: 110, render: state => stateTag(state, tr) },
      { title: tr("Actions", "操作"), key: "actions", width: 120, render: (_, task) =>
        <Popconfirm title={tr("Cancel only this run?", "确认仅取消此任务？")}
          okText={tr("Confirm", "确认")} cancelText={tr("Back", "返回")}
          description={task.run_id} onConfirm={() => act(() => api.cancelVmRun(vm.user_id, task.run_id),
            tr("Cancellation requested", "已提交取消请求"))}>
          <Button size="small" danger disabled={busy || !["queued", "running"].includes(task.status)}>
            {tr("Cancel run", "取消任务")}
          </Button>
        </Popconfirm> },
    ]} />;

  const machines = <Card size="small" title={instancesTitle} extra={refreshButton}>
    {!inventory && <Typography.Text type="secondary">{busy ? tr("Loading…", "加载中…")
      : tr("No data available", "暂无数据")}</Typography.Text>}
    {inventory && <Table<UserVm> rowKey="user_id" dataSource={inventory.instances} pagination={{ pageSize: 8 }}
      scroll={{ x: showResources ? 1200 : 925 }} expandable={{
        expandedRowRender: sessions,
        rowExpandable: vm => vm.sessions.length > 0,
        columnWidth: 56,
        expandIcon: ({ expanded, record, onExpand }) => record.sessions.length > 0 && (
          <Button type="text" size="small" onClick={e => onExpand(record, e)}
            aria-expanded={expanded} aria-label={`${tr("Session details", "会话详情")} · ${record.user_id}`}
            icon={expanded ? <DownOutlined /> : <RightOutlined />} />
        ),
      }}
      locale={{ emptyText: dockerBackend ? tr("No user containers yet", "暂无用户容器") : tr("No user VMs yet", "暂无用户虚拟机") }} columns={[
        { title: tr("Owner", "所属用户"), key: "owner", ellipsis: true, render: (_, vm) => <>
          <Typography.Text strong ellipsis={{ tooltip: true }}>{vm.user_id}</Typography.Text>
          <Typography.Text type="secondary" style={{ display: "block" }} ellipsis={{ tooltip: true }}>{vm.vm_id}</Typography.Text>
        </> },
        { title: tr("Status", "状态"), dataIndex: "status", width: 120, render: state => stateTag(state, tr, dockerBackend) },
        { title: tr("Generation", "启动代次"), dataIndex: "generation", width: 105 },
        { title: tr("Sessions", "活跃会话"), key: "sessions", width: 105,
          render: (_, vm) => `${vm.active_sessions} / ${inventory.limits.max_sessions}` },
        { title: tr("Queued", "排队"), dataIndex: "pending", width: 85 },
        ...(showResources ? [{
          title: dockerBackend ? tr("Container resources · Soft workspace quota", "容器资源 · 工作区软配额") : tr("VM resources", "虚拟机资源"),
          key: "resources", width: 245,
          render: (_: unknown, vm: UserVm) => vm.resources
            ? <Flex vertical gap={2}>
              <span>{vm.resources.vcpus} vCPU · {vm.resources.memory_mib} MiB · {vm.resources.data_gib} GiB</span>
              {vm.docker && vm.status === "running" && <Typography.Text type="secondary">
                {vm.docker.gpu_count} GPU · {vm.docker.user} · {vm.docker.network ? tr("Online", "联网") : tr("Offline", "离线")}
              </Typography.Text>}
            </Flex> : "—",
        }] : []),
        { title: tr("Last used", "最近使用"), dataIndex: "last_used", width: 180,
          render: seconds => seconds ? new Date(seconds * 1000).toLocaleString() : "—" },
        { title: tr("Actions", "操作"), key: "actions", width: dockerBackend ? 205 : 108, render: (_, vm) =>
          <Space>
          <Popconfirm title={dockerBackend ? tr("Stop this idle container?", "确认停止空闲容器？") : tr("Shut down this idle VM?", "确认关闭空闲虚拟机？")}
            okText={stopLabel} cancelText={tr("Cancel", "取消")}
            description={vm.user_id} onConfirm={() => act(() => api.stopUserVm(vm.user_id),
              dockerBackend ? tr("Container stopped", "容器已停止") : tr("VM stopped", "虚拟机已关机"))}>
            <Button size="small" disabled={busy || saving || vm.status !== "running" || vm.active_sessions !== 0 || vm.pending !== 0}>
              {stopLabel}
            </Button>
          </Popconfirm>
          {dockerBackend && inventory.can_save_images && <Button size="small"
            disabled={busy || saving || !vm.generation || !["running", "stopped"].includes(vm.status) || vm.active_sessions !== 0 || vm.pending !== 0}
            onClick={() => { setSaveTarget(vm); setImageName(""); setSaveError(""); }}>
            {tr("Save as image", "保存为镜像")}
          </Button>}
          </Space> },
      ]} />}
  </Card>;

  return <Flex vertical gap={12}>
    {notice && <Alert showIcon type={notice.type} message={notice.message} closable onClose={() => setNotice(undefined)} />}
    <Tabs activeKey={tab} onChange={key => {
      onTabChange(key);
      setNotice(undefined);
      if (key !== "runtime" && (tab === "runtime" || key === "instances") && !busy) void refresh();
    }} items={[
      { key: "execution", label: tr("Execution sandbox", "执行沙箱"), children: policy },
      { key: "runtime", label: tr("Background tasks and tool policy", "后台任务与工具策略"), children: <AgentRuntimeSettingsCard api={api} tr={tr} /> },
      { key: "images", label: tr("Docker images", "Docker 镜像管理"), children: <VmImageArchives api={api} tr={tr} archives={archives}
        busy={!!imagePolicy && busy} current={imagePolicy?.archive_id} onRefresh={imagePolicy ? () => void refresh() : undefined}
        dockerActive={imagePolicy?.runtime === "docker"}
        canActivate={imageControllerReady}
        onActivate={imagePolicy ? id => syncExecution({ ...imagePolicy, runtime: "docker", archive_id: id }) : undefined} /> },
      { key: "instances", label: instancesTitle, children: machines },
    ]} />
    <Modal open={!!saveTarget} title={tr("Save container as image", "将用户容器保存为镜像")}
      okText={tr("Save image", "保存镜像")} cancelText={tr("Cancel", "取消")} confirmLoading={saving}
      okButtonProps={{ disabled: !validName }} closable={!saving} cancelButtonProps={{ disabled: saving }} maskClosable={!saving}
      onCancel={() => { if (!saving) setSaveTarget(undefined); }} onOk={() => void saveImage()}>
      <Flex vertical gap={10}>
        <Typography.Text>{saveTarget?.user_id}</Typography.Text>
        <label htmlFor="snapshot-image-name">{tr("Image name", "镜像名称")}</label>
        <Input id="snapshot-image-name" value={imageName} disabled={saving} onChange={e => setImageName(e.target.value)}
          maxLength={48} placeholder="my-sandbox-v1" />
        <Typography.Text type="secondary">{tr("Includes the base image and approved offline packages from the most recent session.",
          "保存基础镜像和最近会话中已安装的离线 Python 依赖。")}</Typography.Text>
        {saveError && <Alert type="error" message={saveError} />}
      </Flex>
    </Modal>
  </Flex>;
}
