import { useCallback, useEffect, useRef, useState, type ReactNode } from "react";
import { Alert, Button, Card, Flex, Form, Input, InputNumber, Modal, Popconfirm, Select, Space, Switch, Table, Tabs, Tag, Tooltip, Typography } from "antd";
import { ApiClient } from "../api/client";
import type { SandboxImage, SandboxInstance, SandboxSettings, SandboxStatus } from "../api/sandboxTypes";
import { sandboxPolicy } from "../api/sandboxTypes";
import type { TranslateFn } from "../types";
import AgentRuntimeSettingsCard from "../components/AgentRuntimeSettingsCard";
import VmSandboxPage from "./VmSandboxPage";

interface Props { api: ApiClient; userId: string; tr: TranslateFn }
const formatBytes = (size: number): string => size >= 1024 ** 3 ? `${(size / 1024 ** 3).toFixed(2)} GB` : `${(size / 1024 ** 2).toFixed(1)} MB`;
const imageReference = /^[a-z0-9]+(?:[._/-][a-z0-9]+)*(?::[A-Za-z0-9_][A-Za-z0-9_.-]{0,127})?$/;
const imageLabel = (image: SandboxImage): string => image.tags.join(", ") || image.id;
const sandboxTabs = ["execution", "runtime", "images", "instances"];

function sandboxError(error: unknown): string {
  const message = error instanceof Error ? error.message : String(error);
  const body = message.match(/^HTTP \d+: (\{.*\})$/)?.[1];
  if (!body) return message;
  try {
    const { detail } = JSON.parse(body);
    return typeof detail === "string" ? detail : message;
  } catch {
    return message;
  }
}

export default function SandboxPage({ api, userId, tr }: Props): JSX.Element {
  const tabKey = `tasi_webui_sandbox_tab:${userId}`;
  const [tab, setTab] = useState(() => {
    try {
      const saved = sessionStorage.getItem(tabKey);
      return sandboxTabs.find(key => key === saved) || "execution";
    } catch {
      return "execution";
    }
  });
  const changeTab = (next: string): void => {
    if (!sandboxTabs.includes(next)) return;
    setTab(next);
    try { sessionStorage.setItem(tabKey, next); } catch { /* Tab selection still works. */ }
  };
  const [status, setStatus] = useState<SandboxStatus>();
  const [error, setError] = useState("");
  const [retry, setRetry] = useState(0);
  useEffect(() => {
    let current = true;
    setStatus(undefined);
    setError("");
    void api.getSandboxStatus().then(value => {
      if (current) setStatus(value);
    }).catch((err: unknown) => {
      if (current) setError(sandboxError(err));
    });
    return () => { current = false; };
  }, [api, retry]);
  if (error) return <Alert showIcon type="error" message={error}
    action={<Button onClick={() => setRetry(n => n + 1)}>{tr("Retry", "重试")}</Button>} />;
  if (!status) return <Card loading />;
  if (sandboxPolicy(status).mode === "vm") return <VmSandboxPage api={api} tr={tr} initial={status}
    onModeChange={setStatus} tab={tab} onTabChange={changeTab} />;
  return <ClassicSandboxPage api={api} userId={userId} tr={tr} initial={status} onModeChange={setStatus}
    tab={tab} onTabChange={changeTab} />;
}

function ClassicSandboxPage({ api, userId, tr, initial, onModeChange, tab, onTabChange }: Props & {
  initial: SandboxStatus; onModeChange: (next: SandboxStatus) => void;
  tab: string; onTabChange: (tab: string) => void;
}): JSX.Element {
  const [form] = Form.useForm<SandboxSettings>();
  const mode = Form.useWatch("mode", form);
  const [status, setStatus] = useState(initial);
  const policy = sandboxPolicy(status);
  const [images, setImages] = useState<SandboxImage[]>([]);
  const [instances, setInstances] = useState<SandboxInstance[]>([]);
  const fileInput = useRef<HTMLInputElement>(null);
  const [file, setFile] = useState<File>();
  const [saveTarget, setSaveTarget] = useState<SandboxInstance>();
  const [reference, setReference] = useState("");
  const validReference = imageReference.test(reference.trim());
  const [owner, setOwner] = useState(userId);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState<ReactNode>();
  const dockerScheduling = tr(
    "Each user shares one Docker container across agents and conversations. Their Docker tasks run one at a time, with additional tasks queued.",
    "同一用户的所有会话和智能体共用一个 Docker 容器。每次执行一个 Docker 任务，其余任务排队等待。",
  );

  const refresh = useCallback(async (replaceSettings = false, known?: SandboxStatus) => {
    const next = known ?? await api.getSandboxStatus();
    if (sandboxPolicy(next).mode === "vm") { onModeChange(next); return; }
    setStatus(next);
    if (replaceSettings) form.setFieldsValue(next.settings);
    if (next.docker.available) {
      const [imageResult, instanceResult] = await Promise.all([api.getSandboxImages(), api.getSandboxInstances()]);
      const managed = imageResult.images.filter((image) => image.managed);
      setImages(managed);
      setInstances(instanceResult.instances);
      const selected = form.getFieldValue("image");
      if (selected !== next.settings.image && !managed.some((image) => image.id === selected)) {
        form.setFieldValue("image", next.settings.image);
      }
    } else { setImages([]); setInstances([]); }
  }, [api, form, onModeChange]);

  useEffect(() => { void refresh(true, initial).catch((err: unknown) => setError(sandboxError(err))); }, [refresh, initial]);

  const act = async (operation: (() => Promise<unknown>) | undefined, message: ReactNode, replaceSettings = false): Promise<void> => {
    setBusy(true); setError(""); setNotice("");
    try { await operation?.(); await refresh(replaceSettings); setNotice(message); }
    catch (err) { setError(sandboxError(err)); }
    finally { setBusy(false); }
  };
  const reload = () => void act(undefined, tr("Refreshed", "已刷新"));
  const exportButton = (image: SandboxImage) => (
    <Button size="small" href={api.sandboxImageExportUrl(image.id)} target="_blank" rel="noreferrer" disabled={busy}>
      {tr("Export .tar", "导出 .tar")}
    </Button>
  );

  const saveImage = async (): Promise<void> => {
    if (!saveTarget || !validReference || busy) return;
    setBusy(true);
    setError("");
    setNotice("");
    try {
      const { image } = await api.saveSandboxImage(saveTarget.id, reference.trim(), saveTarget.workspace_id);
      setSaveTarget(undefined);
      onTabChange("images");
      setImages((previous) => [image, ...previous.filter((item) => item.id !== image.id)]);
      setNotice(<Space wrap>{tr("Image saved", "镜像已保存")} · {imageLabel(image)} {exportButton(image)}</Space>);
      await refresh();
    } catch (err) {
      setError(sandboxError(err));
    } finally {
      setBusy(false);
    }
  };

  const executionPolicy = (
    <Card>
      <Flex wrap="wrap" gap={8} justify="space-between" align="center" style={{ marginBottom: 16 }}>
        <Space wrap>
          <Tag color={status?.docker.available ? "green" : "default"}>Docker: {status?.docker.available ? tr("Available", "可用") : tr("Unavailable", "不可用")}</Tag>
          <Tag color={status?.native.available ? "green" : "default"}>{status?.native.backend || "Native"}: {status?.native.available ? tr("Available", "可用") : tr("Unavailable", "不可用")}</Tag>
        </Space>
        <Button disabled={busy} onClick={reload}>{tr("Refresh", "刷新")}</Button>
      </Flex>
      <Typography.Paragraph>{tr("Queued", "排队中")}: {status?.queue?.queued || 0} · {tr("Running", "执行中")}: {status?.queue?.running || 0}</Typography.Paragraph>
      <Typography.Paragraph type="secondary">{tr("Saving a policy stops current sandbox commands and existing Docker sandbox containers. Workspace files are retained.", "保存策略会停止当前沙箱命令和已有 Docker 沙箱容器，执行目录中的文件会保留。")}</Typography.Paragraph>
      <Form form={form} layout="vertical" onFinish={(values) => void act(() => api.updateSandboxSettings(values), tr("Policy saved; subsequent commands use this policy", "策略已保存，后续命令按新策略运行"), true)}>
        <Form.Item name="mode" label={tr("System execution mode", "系统执行模式")} rules={[{ required: true }]}>
          <Select options={[
            { value: "disabled", label: tr("Host execution (sandbox disabled)", "宿主执行（关闭沙箱）") },
            { value: "docker", label: tr("Docker container sandbox", "Docker 容器虚拟沙箱") },
            { value: "native", label: tr("Native sandbox (Linux bubblewrap / macOS Seatbelt)", "原生沙箱（Linux bubblewrap / macOS Seatbelt）") },
          ]} />
        </Form.Item>
        {mode === "disabled" && !policy.hostExecution && <Alert style={{ marginBottom: 16 }} showIcon type="warning"
          message={tr("Saving this change will allow tools to run directly on the host.", "保存后工具将直接在宿主机上执行，失去沙箱隔离。")} />}
        <Form.Item name="image" label={tr("Docker image", "Docker 镜像")} rules={[{ required: true }]}>
          <Select showSearch optionFilterProp="label"
            options={images.map((image) => ({
              value: image.id,
              label: image.tags.length ? `${imageLabel(image)} · ${image.id.replace(/^sha256:/, "").slice(0, 12)}` : image.id,
            }))}
            labelRender={({ label, value }) => label ?? `${value} · ${tr("Current configuration", "当前配置")}`}
            notFoundContent={tr("Upload or save an image in Docker images.", "请先上传镜像或从沙箱实例保存镜像。")} />
        </Form.Item>
        <Form.Item name="network_enabled" label={tr("Allow networking (all destinations)", "允许联网（不限制目标域名）")} valuePropName="checked"><Switch /></Form.Item>
        <Form.Item name="workspace_scope" label={tr("Default workspace file sharing scope", "默认工作区文件共享范围")} rules={[{ required: true }]}
          extra={tr("This setting controls which tasks can reuse files in the workspace.", "该设置仅决定哪些任务可以复用工作区文件。")}>
          <Select options={[
            { value: "conversation", label: tr("Conversation", "按会话隔离（推荐）") },
            { value: "agent-user", label: tr("User × Agent", "用户 × Agent") },
            { value: "user", label: tr("User", "按用户共享") },
            { value: "temporary", label: tr("Temporary run", "临时任务工作区") },
          ]} />
        </Form.Item>
        <Typography.Paragraph type="secondary">
          {dockerScheduling} {tr("Native sandbox tasks follow the concurrency limits below.", "原生沙箱任务可按下方并发上限并行执行。")}
        </Typography.Paragraph>
        <Space wrap align="start">
          <Form.Item name="max_concurrent_jobs" label={tr("Global concurrency", "全局并发")} rules={[{ required: true }]}><InputNumber min={1} max={64} /></Form.Item>
          <Form.Item name="max_concurrent_per_user" label={tr("User concurrency", "每用户并发")} rules={[{ required: true }]}><InputNumber min={1} max={64} /></Form.Item>
          <Form.Item name="max_pending_jobs" label={tr("Global queue capacity", "全局任务容量")} rules={[{ required: true }]}><InputNumber min={1} max={1024} /></Form.Item>
          <Form.Item name="max_pending_per_user" label={tr("User queue capacity", "每用户任务容量")} rules={[{ required: true }]}><InputNumber min={1} max={128} /></Form.Item>
          <Form.Item name="queue_timeout_seconds" label={tr("Queue timeout (s)", "排队超时（秒）")} rules={[{ required: true }]}><InputNumber min={1} max={3600} /></Form.Item>
          <Form.Item name="max_file_mb" label={tr("Transfer file limit (MB)", "单文件传输上限（MB）")} rules={[{ required: true }]}><InputNumber min={1} max={256} /></Form.Item>
        </Space>
        <Space wrap align="start">
          <Form.Item name="memory_mb" label={tr("Docker memory (MB)", "Docker 内存（MB）")} rules={[{ required: true }]}><InputNumber min={128} max={32768} /></Form.Item>
          <Form.Item name="cpu_limit" label={tr("Docker CPUs", "Docker CPU 核数")} rules={[{ required: true }]}><InputNumber min={0.1} max={16} step={0.1} /></Form.Item>
          <Form.Item name="pids_limit" label={tr("Docker process limit", "Docker 进程数上限")} rules={[{ required: true }]}><InputNumber min={16} max={4096} /></Form.Item>
          <Form.Item name="timeout_seconds" label={tr("Command timeout (s)", "命令超时（秒）")} rules={[{ required: true }]}><InputNumber min={1} max={3600} /></Form.Item>
          <Form.Item name="max_output_kb" label={tr("Output limit (KB)", "输出上限（KB）")} rules={[{ required: true }]}><InputNumber min={16} max={4096} /></Form.Item>
          <Form.Item name="idle_minutes" label={tr("Docker idle stop (min)", "Docker 空闲停止（分钟）")} rules={[{ required: true }]}><InputNumber min={1} max={1440} /></Form.Item>
        </Space>
        <Space><Button type="primary" htmlType="submit" loading={busy}>{tr("Save policy", "保存策略")}</Button>
          <Button disabled={busy || status?.settings.mode === "disabled"} onClick={() => void act(async () => {
            const result = await api.probeSandbox();
            if (result.error || result.returncode !== 0) throw new Error(result.error || result.stderr || "Sandbox probe failed");
          }, tr("Sandbox probe passed", "沙箱执行验证通过"))}>{tr("Test saved policy", "验证已保存策略")}</Button></Space>
      </Form>
    </Card>
  );

  const imageManagement = (
    <Card>
      <Typography.Paragraph>{tr("Upload a docker save archive (.tar, .tar.gz or .tgz). Include /bin/sh in the image and Python if you use Python tools.", "上传 docker save 导出的镜像包（.tar、.tar.gz 或 .tgz）。镜像需包含 /bin/sh，使用 Python 工具还需安装 Python。")}</Typography.Paragraph>
      <Space wrap style={{ marginBottom: 16 }}>
        <input ref={fileInput} aria-label={tr("Image archive", "镜像文件")} type="file" accept=".tar,.tar.gz,.tgz" disabled={busy} onChange={(event) => setFile(event.target.files?.[0])} />
        {file && <Typography.Text>{formatBytes(file.size)}</Typography.Text>}
        <Button type="primary" loading={busy} disabled={!file || !status?.docker.available} onClick={() => file && void act(async () => {
          await api.uploadSandboxImage(file);
          setFile(undefined);
          if (fileInput.current) fileInput.current.value = "";
        }, tr("Image imported", "镜像已导入"))}>{tr("Upload and import", "上传并导入")}</Button>
        <Button disabled={busy} onClick={reload}>{tr("Refresh", "刷新")}</Button>
      </Space>
      <Table<SandboxImage> rowKey="id" dataSource={images} scroll={{ x: 760 }} pagination={{ pageSize: 8 }}
        locale={{ emptyText: tr("Upload an image or save an environment from Docker sandbox instances.", "请上传镜像，或在「Docker 沙箱实例」中将环境保存为镜像。") }} columns={[
        { title: tr("Image", "镜像"), key: "image", render: (_, image) => <div><div>{image.tags.join(", ") || tr("Untagged", "无标签")}</div><Typography.Text type="secondary">{image.id.slice(0, 24)}</Typography.Text></div> },
        { title: tr("Size", "大小"), dataIndex: "size", render: formatBytes },
        { title: tr("Source", "来源"), key: "source", render: (_, image) => image.source === "snapshot" ? tr("Saved instance", "实例保存") : tr("Upload", "上传") },
        { title: tr("Actions", "操作"), key: "actions", render: (_, image) => <Space><Button size="small" disabled={busy} onClick={() => {
          form.setFieldValue("image", image.id);
          onTabChange("execution");
        }}>{tr("Select", "选用")}</Button>
          {exportButton(image)}
          <Popconfirm title={tr("Delete this image? Images used by containers cannot be deleted.", "删除此镜像？正在被容器使用的镜像无法删除。")}
            onConfirm={() => act(() => api.deleteSandboxImage(image.id), tr("Image deleted", "镜像已删除"))}>
            <Button danger size="small" disabled={busy}>{tr("Delete", "删除")}</Button>
          </Popconfirm></Space> },
      ]} />
    </Card>
  );

  const instancesCard = (
    <Card>
      <Typography.Paragraph type="secondary">{dockerScheduling}</Typography.Paragraph>
      <Flex wrap="wrap" gap={8} style={{ marginBottom: 16 }}>
        <Space.Compact style={{ flex: "1 1 16rem", minWidth: 0 }}>
          <Input aria-label={tr("Sandbox owner user ID", "沙箱所属用户 ID")} value={owner} onChange={(event) => setOwner(event.target.value)} />
          <Button disabled={busy || !owner.trim() || !status?.docker.available} onClick={() => void act(() => api.createSandboxInstance(owner.trim()), tr("User sandbox ready", "用户沙箱已就绪"))}>{tr("Create sandbox", "创建沙箱")}</Button>
        </Space.Compact>
        <Button disabled={busy} onClick={reload}>{tr("Refresh", "刷新")}</Button>
      </Flex>
      <Table<SandboxInstance> rowKey="id" dataSource={instances} scroll={{ x: 800 }} pagination={{ pageSize: 8 }} columns={[
        { title: tr("Owner", "所属用户"), dataIndex: "owner_user_id", render: (user: string, instance) => <>
          <Typography.Text strong ellipsis={{ tooltip: true }}>{user}</Typography.Text>
          <Typography.Text type="secondary" style={{ display: "block" }} ellipsis={{ tooltip: true }}>{instance.name}</Typography.Text>
        </> },
        { title: tr("Image", "镜像"), dataIndex: "image", ellipsis: true, render: (value: string) => images.find((image) => image.id === value)?.tags.join(", ") || value },
        { title: tr("Status", "状态"), dataIndex: "status", render: (value: string) => <Tag color={value === "running" ? "green" : "default"}>{value}</Tag> },
        { title: tr("Actions", "操作"), key: "actions", width: 316, render: (_, instance) => <Space wrap>
          <Button size="small" disabled={busy || instance.status === "running"} onClick={() => void act(() => api.sandboxInstanceAction(instance.id, "start"), tr("Started", "已启动"))}>{tr("Start", "启动")}</Button>
          <Button size="small" disabled={busy || instance.status !== "running"} onClick={() => void act(() => api.sandboxInstanceAction(instance.id, "stop"), tr("Stopped", "已停止"))}>{tr("Stop", "停止")}</Button>
          <Tooltip title={instance.status !== "exited" ? tr("Stop this instance first", "请先停止实例") : undefined}>
            <Button size="small" disabled={busy || instance.status !== "exited"} onClick={() => {
              setError("");
              setNotice("");
              setReference("");
              setSaveTarget(instance);
            }}>{tr("Save as image", "保存为镜像")}</Button>
          </Tooltip>
          <Popconfirm title={tr("Remove this sandbox instance? Running commands will stop.", "删除此沙箱实例？正在运行的命令会停止。")}
            onConfirm={() => act(() => api.sandboxInstanceAction(instance.id, "remove"), tr("Removed", "已删除"))}>
            <Button danger size="small" disabled={busy}>{tr("Remove", "删除")}</Button>
          </Popconfirm></Space> },
      ]} />
    </Card>
  );

  return <Flex vertical gap={12}>
    {error && !saveTarget && <Alert type="error" showIcon message={error} />}
    {notice && <Alert type="success" showIcon message={notice} />}
    <Tabs activeKey={tab} onChange={onTabChange} items={[
      {
        key: "execution",
        label: tr("Execution sandbox", "执行沙箱"),
        forceRender: true,
        children: executionPolicy,
      },
      {
        key: "runtime",
        label: tr("Background tasks and tool policy", "后台任务与工具策略"),
        children: <AgentRuntimeSettingsCard api={api} tr={tr} />,
      },
      {
        key: "images",
        label: tr("Docker images", "Docker 镜像管理"),
        children: imageManagement,
      },
      {
        key: "instances",
        label: tr("Docker sandbox instances", "Docker 沙箱实例"),
        children: instancesCard,
      },
    ]} />
    <Modal open={!!saveTarget} destroyOnHidden title={tr("Save environment as image", "将沙箱环境保存为镜像")}
      okText={tr("Save image", "保存镜像")} cancelText={tr("Cancel", "取消")}
      confirmLoading={busy} okButtonProps={{ disabled: !validReference }} cancelButtonProps={{ disabled: busy }}
      onOk={() => void saveImage()} onCancel={() => {
        if (busy) return;
        setSaveTarget(undefined);
        setError("");
      }}>
      <Typography.Paragraph>
        <Typography.Text strong>{saveTarget?.owner_user_id}</Typography.Text>
        {saveTarget?.workspace_name && <> · {tr("Last mounted workspace", "最近挂载的工作区")} {saveTarget.workspace_name}</>}
      </Typography.Paragraph>
      <Typography.Paragraph type="secondary">{tr(
        "The image includes the base image and .venv, deps and node_modules from the root of the last mounted workspace. Conversation files and credential directories are excluded.",
        "保存基础镜像及最近挂载的工作区根目录中的 .venv、deps 和 node_modules，排除会话文件和凭据目录。",
      )}</Typography.Paragraph>
      <Form.Item label={tr("Image name", "镜像名称")} htmlFor="sandbox-image-reference"
        validateStatus={reference && !validReference ? "error" : undefined}
        help={reference && !validReference
          ? tr("Use a lowercase image name and an optional tag, e.g. report-env:v1.", "请使用小写镜像名，可附加标签，例如 report-env:v1。")
          : tr("The default tag is latest.", "默认标签为 latest。")}>
        <Input id="sandbox-image-reference" autoFocus maxLength={128} value={reference} placeholder="report-env:v1"
          disabled={busy} onChange={(event) => { setReference(event.target.value); setError(""); }}
          onPressEnter={() => void saveImage()} />
      </Form.Item>
      {error && <Alert type="error" showIcon message={error} />}
    </Modal>
  </Flex>;
}
