import { useState } from "react";
import { Button, Card, Flex, Input, Radio, Select, Switch, Typography, message } from "antd";
import { invalidVmResources, privateNetworkEntries, validPrivateNetwork, vmCapabilities, vmCustomResources, vmResourceRanges } from "../api/sandboxTypes";
import type { VmExecution, VmImageArchive, VmInventory, VmResources } from "../api/sandboxTypes";
import type { TranslateFn } from "../types";

interface Props {
  settings: VmExecution;
  inventory?: VmInventory;
  dockerBackend: boolean;
  plainDocker?: boolean;
  imageControllerReady: boolean;
  archives?: VmImageArchive[];
  archiveBusy: boolean;
  archiveError: boolean;
  onSave: (value: VmExecution) => Promise<void>;
  onReload: () => Promise<void>;
  tr: TranslateFn;
}

const keys: (keyof VmResources)[] = ["vcpus", "memory_mib", "data_gib"];

export default function VmExecutionSettings({
  settings, inventory, dockerBackend, plainDocker, imageControllerReady, archives, archiveBusy, archiveError, onSave, onReload, tr,
}: Props): JSX.Element {
  const [messages, holder] = message.useMessage();
  const [draft, setDraft] = useState<VmExecution>();
  const [privateDraft, setPrivateDraft] = useState<string>();
  const [pending, setPending] = useState(false);
  const [failure, setFailure] = useState<string>();
  const value = draft ?? settings;
  const custom = value.resources !== null;
  const caps = vmCapabilities(inventory, dockerBackend);
  const ranges = vmResourceRanges(inventory);
  const invalid = invalidVmResources(value.resources, inventory);
  const stale = value.revision !== settings.revision || failure === "409";
  const resourcesChanged = keys.some(key => value.resources?.[key] !== settings.resources?.[key]);
  const current = settings.archive_id ?? "";
  const selected = value.archive_id ?? "";
  const container = dockerBackend && value.runtime === "docker";
  const showImages = value.runtime === "docker";
  const options = inventory?.docker_capabilities;
  const active = settings.docker ?? options?.defaults;
  const docker = value.docker ?? active;
  const addressText = privateDraft ?? (docker?.private_networks ?? []).join("\n");
  const networks = privateNetworkEntries(addressText);
  const privateEndpoints = options?.private_endpoints === true;
  const invalidPrivate = container && docker?.private_network
    && (!networks.length || networks.length > 128 || networks.some(entry =>
      !validPrivateNetwork(entry) || (!privateEndpoints && entry.includes(":"))));
  const maxGpu = Math.min(64, options?.gpu_count ?? 0);
  const dockerChanged = container && (docker?.user !== active?.user || docker?.network !== active?.network
    || !!docker?.ssh !== !!active?.ssh
    || docker?.gpu_count !== active?.gpu_count || !!docker?.private_network !== !!active?.private_network
    || (docker?.private_network && networks.join() !== active?.private_networks?.join()));
  const unsupported = !caps.runtimes.includes(value.runtime) || (custom && !caps.custom)
    || (container && !!docker && (!options || docker.gpu_count > maxGpu || (docker.network && !options.network)
      || (docker.ssh && (!docker.network || !options.ssh))
      || (docker.private_network && (!docker.network || !options.private_network))));
  const imageChanged = container && current !== selected;
  const missing = imageChanged && !!selected && !archives?.some(item => item.id === selected);
  const changed = value.runtime !== settings.runtime || resourcesChanged || imageChanged || dockerChanged;
  const locked = pending || stale || archiveBusy;
  const canSave = changed && !unsupported && !missing && !invalid.length && !invalidPrivate
    && (!dockerBackend || imageControllerReady);
  const defaultName = tr("System default", "系统默认");
  const activeName = current ? archives?.find(item => item.id === current)?.filename ?? current.slice(0, 12) : defaultName;
  const inUse = tr("In use", "使用中");
  const imageOptions = [
    ...(container ? [{ value: "", label: current ? defaultName : `${defaultName} · ${inUse}`, disabled: !imageControllerReady }] : []),
    ...(archives ?? []).map(item => ({
      value: item.id,
      label: [item.id === current && inUse, item.filename, item.id.slice(0, 12)].filter(Boolean).join(" · "),
      title: [item.filename, ...item.tags, item.id].join(" · "),
      disabled: !imageControllerReady,
    })),
  ];
  const labels = { vcpus: "vCPU", memory_mib: tr("Memory (MiB)", "内存 (MiB)"),
    data_gib: dockerBackend ? tr("Workspace quota (GiB, soft)", "工作区配额 (GiB，软限制)") : tr("Data disk (GiB)", "数据盘 (GiB)") };

  const edit = (patch: Partial<VmExecution>) => {
    setFailure(undefined);
    setDraft({ ...value, ...patch });
  };

  const submit = async () => {
    if (pending || archiveBusy) return;
    setPending(true);
    try {
      if (stale) {
        await onReload();
      } else {
        if (!canSave) return;
        const policy = docker?.private_network ? { ...docker, private_networks: networks } : docker;
        await onSave(container && policy ? { ...value, docker: policy } : value);
        void messages.success(inventory || dockerBackend ? tr("Settings saved.", "设置已保存。")
          : tr("Settings saved. Application awaits a node connection.", "设置已保存，等待节点连接。"));
      }
      setFailure(undefined);
      setDraft(undefined);
      setPrivateDraft(undefined);
    } catch (err) {
      const code = err instanceof Error ? err.message.match(/^HTTP (\d+)/)?.[1] : undefined;
      const invalidImage = dockerBackend && err instanceof Error && code === "422" && err.message.includes("Docker image validation failed");
      setFailure(stale ? "409" : invalidImage ? "image" : code || "unknown");
    } finally {
      setPending(false);
    }
  };

  const error = stale ? tr("Settings changed. Reload to discard this draft.", "设置已更新，请重新载入。当前修改将被放弃。")
    : unsupported ? tr("The node does not support this combination.", "当前节点不支持此执行方式或资源分配。")
    : missing ? tr("Archive not found. Choose a different image.", "镜像包不存在，请重新选择。")
    : failure === "image" ? tr("Image failed validation. Check the image and retry.", "镜像校验失败，请检查镜像后重试。")
    : failure === "422" ? (dockerBackend ? tr("Allocation exceeds container limits.", "资源超出容器上限，请调整后重试。")
      : tr("Allocation exceeds node limits.", "资源超出节点上限，请调整后重试。"))
    : failure === "503" ? (dockerBackend ? tr("Container service unavailable or settings unsupported.", "容器服务不可用或不支持此设置。")
      : tr("Node unavailable or settings unsupported.", "节点连接异常或不支持此设置。"))
    : failure ? tr("Save failed. Refresh and retry.", "保存失败，请刷新后重试。") : "";

  const allocation = <Flex vertical gap={5}>
    <label id="vm-allocation">{container ? tr("Resource allocation", "资源分配")
      : dockerBackend ? tr("Resources per user container", "每用户容器资源") : tr("Resources per user VM", "每用户虚拟机资源")}</label>
    <Radio.Group aria-labelledby="vm-allocation" optionType="button" disabled={locked}
      value={custom ? "custom" : "node"} onChange={e => edit({
        resources: e.target.value === "node" ? null : settings.resources ?? vmCustomResources(inventory),
      })} options={[
        { value: "node", label: dockerBackend ? tr("System defaults", "系统默认") : tr("Node defaults", "跟随节点") },
        { value: "custom", label: tr("Custom", "自定义"), disabled: !caps.custom },
      ]} />
  </Flex>;

  const resourceFields = keys.map(key => {
    const { min, max } = ranges[key];
    const amount = custom ? value.resources?.[key] : inventory?.limits[key];
    const bad = invalid.includes(key);
    return <Flex key={key} vertical gap={5} style={{ flex: dockerBackend && key === "data_gib" ? "1 1 170px" : "1 1 90px", minWidth: 0 }}>
      <label htmlFor={`vm-${key}`}>{labels[key]}</label>
      <Input id={`vm-${key}`} type="number" inputMode="numeric" min={min} max={max} step={1}
        disabled={locked || !custom} placeholder="—" status={bad ? "error" : undefined}
        aria-invalid={bad} value={Number.isFinite(amount) ? amount : ""}
        onChange={e => value.resources && edit({ resources: { ...value.resources, [key]: e.target.valueAsNumber } })} />
      {bad && <Typography.Text type="danger">{min}–{max} {tr("integer", "整数")}</Typography.Text>}
    </Flex>;
  });

  const dockerFields = container && docker && options && <>
    <Flex vertical gap={5} style={{ minWidth: 0 }}>
      <label htmlFor="vm-gpu-count">{tr("GPU count", "GPU 数量")}</label>
      <Select id="vm-gpu-count" disabled={locked}
        value={docker.gpu_count} onChange={gpu_count => edit({ docker: { ...docker, gpu_count } })}
        options={Array.from({ length: maxGpu + 1 }, (_, n) => ({
          value: n, label: n ? tr(`${n} GPU`, `${n} 张`) : tr("0 · CPU only", "0 · 仅 CPU"),
        }))}
        popupRender={menu => <>{menu}{maxGpu === 0 && <Typography.Text type="secondary"
          style={{ display: "block", padding: "4px 12px" }}>{tr("No GPUs available", "暂无可分配的 GPU")}</Typography.Text>}</>} />
    </Flex>
    <Flex vertical gap={5} style={{ minWidth: 0 }}>
      <label htmlFor="vm-user">{tr("Run as", "运行用户")}</label>
      <Select id="vm-user" disabled={locked || options.root === false}
        value={docker.user} onChange={user => edit({ docker: { ...docker, user } })}
        options={[{ value: "agent", label: tr("agent", "普通用户 agent") }, { value: "root", label: "root" }]} />
    </Flex>
    <Flex gap={14} justify="flex-end" wrap="wrap">
      <Flex vertical gap={5} align="flex-end">
        <label htmlFor="vm-network">{tr("Network", "允许联网")}</label>
        <Switch id="vm-network" style={{ marginTop: 5 }} checked={docker.network} disabled={locked || (!options.network && !docker.network)}
          checkedChildren={tr("On", "开")} unCheckedChildren={tr("Off", "关")}
          onChange={network => edit({ docker: { ...docker, network, private_network: network && !!docker.private_network,
            ssh: network && !!docker.ssh } })} />
      </Flex>
      <Flex vertical gap={5} align="flex-end">
        <label htmlFor="vm-private-network">{tr("Private LAN", "内网访问")}</label>
        <Switch id="vm-private-network" style={{ marginTop: 5 }} checked={!!docker.private_network}
          disabled={locked || (!docker.private_network && (!docker.network || !options.private_network))}
          checkedChildren={tr("On", "开")} unCheckedChildren={tr("Off", "关")}
          onChange={private_network => edit({ docker: { ...docker, private_network } })} />
      </Flex>
      <Flex vertical gap={5} align="flex-end"
        title={tr("Outbound SSH uses the selected network policy. Set the port with ssh -p 2222 user@host.",
          "允许沙箱连接远程设备，内网地址需在允许范围内。可用 ssh -p 2222 user@host 指定端口。")}>
        <label htmlFor="vm-ssh">{tr("Allow SSH", "允许 SSH")}</label>
        <Switch id="vm-ssh" style={{ marginTop: 5 }} checked={!!docker.ssh}
          disabled={locked || (!docker.ssh && (!docker.network || !options.ssh))}
          checkedChildren={tr("On", "开")} unCheckedChildren={tr("Off", "关")}
          onChange={ssh => edit({ docker: { ...docker, ssh } })} />
      </Flex>
    </Flex>
    {docker.private_network && <Flex vertical gap={5} style={{ gridColumn: "1 / -1", minWidth: 0 }}>
      <label htmlFor="vm-private-addresses">{privateEndpoints
        ? tr("Allowed private IPs, CIDRs or IP with ports", "允许的内网 IP、网段或 IP:端口")
        : tr("Allowed private IPv4 addresses or CIDRs", "允许的内网 IP 或网段")}</label>
      <Input.TextArea id="vm-private-addresses" value={addressText} disabled={locked}
        autoSize={{ minRows: 2, maxRows: 5 }} maxLength={4096}
        placeholder={privateEndpoints
          ? tr("One per line. For this host use its LAN IP, e.g. 192.168.1.10:62003 or 192.168.1.10:62000-62010.", "每行一个。本机示例 192.168.1.10:62003 或 192.168.1.10:62000-62010。")
          : tr("One per line, e.g. 192.168.1.10 or 10.20.0.0/16", "每行一个，例如 192.168.1.10 或 10.20.0.0/16")}
        status={invalidPrivate && privateDraft !== undefined ? "error" : undefined}
        onChange={event => { setPrivateDraft(event.target.value); edit({ docker }); }} />
      {invalidPrivate && privateDraft !== undefined && <Typography.Text type="danger" role="alert">
        {privateEndpoints
          ? tr("Enter 1–128 private IPv4 addresses, aligned CIDRs, or IPs with a port or ascending range within 1–65535.", "请填写 1～128 个内网 IPv4 地址、对齐的 CIDR 网段或 IP:端口。端口范围请按从小到大填写，范围为 1～65535。")
          : tr("Enter 1–128 private IPv4 addresses or aligned CIDRs, without ports.", "请填写 1～128 个内网 IPv4 地址或 CIDR 网段，网段请使用网络地址，无需端口。")}
      </Typography.Text>}
    </Flex>}
  </>;

  return <Card size="small" title={tr("Global execution settings", "全局执行设置")}
    extra={<Button type="primary" size="small" loading={pending}
      disabled={archiveBusy || (!stale && !canSave)} onClick={() => void submit()}>
      {stale ? tr("Reload", "重新载入") : tr("Save settings", "保存设置")}
    </Button>}>
    {holder}
    <Flex vertical gap={10}>
      <Flex gap={16} wrap="wrap" align={container ? "center" : "start"}>
        <Flex vertical gap={10} style={{ flex: showImages ? "1 1 320px" : "0 1 245px", minWidth: 0, paddingTop: container ? 12 : 0 }}>
          <Flex vertical gap={5}>
            <label htmlFor="vm-runtime">{tr("Runtime", "执行方式")}</label>
            <Select id="vm-runtime" value={value.runtime} disabled={pending || stale}
              onChange={runtime => edit({ runtime })} options={[
                { value: "docker", label: plainDocker ? "Docker (runc)" : dockerBackend ? "Docker (Kata)" : tr("Docker in VM", "虚拟机内的 Docker"),
                  disabled: !caps.runtimes.includes("docker") },
                { value: "native", label: tr("Native sandbox (Linux bubblewrap)", "原生沙箱 (Linux bubblewrap)"), disabled: !caps.runtimes.includes("native") },
              ].filter(option => option.value === "docker" || !dockerBackend || !option.disabled)} />
          </Flex>
          {showImages && <Flex vertical gap={5}>
            <label htmlFor="vm-archive">{container ? tr("Docker image", "Docker 镜像") : tr("Uploaded Docker images", "已上传的 Docker 镜像")}</label>
            <Select id="vm-archive" showSearch optionFilterProp="label" value={container ? selected : undefined}
              placeholder={archives?.length === 1 ? archives[0].filename : archives?.length
                ? tr(`View ${archives.length} archives`, `查看 ${archives.length} 个镜像包`)
                : tr("Image archives", "镜像包")}
              notFoundContent={tr("No image archives", "暂无镜像包")}
              options={imageOptions} loading={archiveBusy && !archives} disabled={locked}
              status={archiveError || missing ? "error" : undefined}
              labelRender={({ label, value: id }) => label ?? String(id).slice(0, 12)}
              onChange={id => { if (imageControllerReady) edit({ archive_id: id || null }); }} />
            {archiveError ? <Typography.Text type="danger" role="alert">
              {tr("Image list unavailable. Refresh to retry.", "镜像列表加载失败，请刷新重试。")}
            </Typography.Text> : !imageControllerReady ? <Typography.Text type="secondary">
              {tr("Connect a Docker execution controller to use these images.", "连接 Docker 执行控制器后可启用镜像。")}
            </Typography.Text> : imageChanged && <Typography.Text type="secondary" ellipsis={{ tooltip: true }}>
              {inUse} · {activeName}
            </Typography.Text>}
          </Flex>}
        </Flex>
        {container ? <fieldset className="vm-container-settings">
          <legend>{tr("Per-user container settings", "每用户容器配置")}</legend>
          <Flex gap={16} wrap="wrap" align="start">
            {allocation}
            <div className="vm-container-fields">
              {resourceFields}
              {dockerFields}
            </div>
          </Flex>
        </fieldset> : <>
          {allocation}
          <Flex gap={12} wrap="wrap" style={{ flex: "2 1 360px", minWidth: 0 }}>
            {resourceFields}
          </Flex>
        </>}
      </Flex>
      {error ? <Typography.Text role="alert" type="danger">{error}</Typography.Text>
        : resourcesChanged && <Typography.Text type="secondary">{dockerBackend
          ? tr("CPU and memory change after active jobs finish.", "当前任务结束后调整 CPU 和内存。")
          : tr(
          "CPU and memory change after active jobs finish. Disk size applies only to new volumes.",
          "当前任务结束后调整 CPU 和内存，数据盘容量仅用于新建卷。")}</Typography.Text>}
    </Flex>
  </Card>;
}
