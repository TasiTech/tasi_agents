import { useCallback, useEffect, useRef, useState } from "react";
import { Alert, Button, Card, Flex, Popconfirm, Space, Table, Tag, Typography } from "antd";
import { ReloadOutlined, UploadOutlined } from "@ant-design/icons";
import type { ApiClient } from "../api/client";
import type { SandboxImage, VmImageArchive, VmImageLibrary } from "../api/sandboxTypes";
import type { TranslateFn } from "../types";

interface Props {
  api: ApiClient;
  tr: TranslateFn;
  archives: ReturnType<typeof useVmImageArchives>;
  current?: string | null;
  dockerActive?: boolean;
  canActivate?: boolean;
  onActivate?: (id: string) => Promise<void>;
  onRefresh?: () => void;
  busy: boolean;
}

type Operation = { kind: "list" } | { kind: "upload"; file: File } | { kind: "delete"; id: string }
  | { kind: "activate"; id: string; apply: () => Promise<void> };

function sizeLabel(bytes: number): string {
  const unit = bytes >= 1024 ** 3 ? 3 : bytes >= 1024 ** 2 ? 2 : bytes >= 1024 ? 1 : 0;
  return `${(bytes / 1024 ** unit).toFixed(unit ? 1 : 0)} ${["B", "KiB", "MiB", "GiB"][unit]}`;
}

// The picker and management table share a single copy, including newly uploaded files.
export function useVmImageArchives(api: ApiClient, active: "execution" | "images" | undefined) {
  const running = useRef(false);
  const [library, setLibrary] = useState<VmImageLibrary>();
  const [pending, setPending] = useState<Operation>();
  const [failure, setFailure] = useState<{ kind: Operation["kind"]; code?: string }>();
  const addImage = useCallback((image: VmImageArchive) => setLibrary(prev => prev && ({
    ...prev, images: [image, ...prev.images.filter(item => item.id !== image.id)],
  })), []);

  const run = useCallback(async (job: Operation) => {
    if (running.current) return;
    running.current = true;
    setPending(job);
    setFailure(undefined);
    try {
      if (job.kind === "list") {
        const { images, legacy_images } = await api.getVmImages();
        setLibrary({ images, legacy_images: legacy_images.filter(image => image.managed) });
      } else if (job.kind === "upload") {
        const { image } = await api.uploadVmImage(job.file);
        if (!image?.id) throw new Error("Invalid upload response");
        addImage(image);
      } else if (job.kind === "activate") {
        await job.apply();
      } else {
        const { deleted } = await api.deleteVmImage(job.id);
        if (deleted !== job.id) throw new Error("Deletion not confirmed");
        setLibrary(prev => prev && { ...prev, images: prev.images.filter(item => item.id !== deleted) });
      }
    } catch (error) {
      const code = error instanceof Error ? error.message.match(/^HTTP (\d+)/)?.[1] : undefined;
      setFailure({ kind: job.kind, code });
    } finally {
      running.current = false;
      setPending(undefined);
    }
  }, [api, addImage]);

  useEffect(() => {
    if (active) void run({ kind: "list" });
  }, [active, run]);

  return { library, pending, failure, run, addImage };
}

export default function VmImageArchives({ api, tr, archives, current, dockerActive = true, canActivate = true, onActivate, onRefresh, busy }: Props): JSX.Element {
  const picker = useRef<HTMLInputElement>(null);
  const { library, pending, failure, run } = archives;
  const locked = !!pending || busy;
  const errorMessage = failure?.kind === "list" ? tr("Could not load image archives. Refresh to retry.", "镜像包列表加载失败，请刷新重试。")
    : failure?.kind === "activate" ? (
      failure.code === "409" ? tr("Settings changed. Refresh before retrying.", "设置已更新，请刷新后重试。")
      : failure.code === "422" ? tr("Image failed validation. Check the image and retry.", "镜像校验失败，请检查镜像后重试。")
      : failure.code === "503" ? tr("Container service unavailable.", "容器服务暂不可用。")
      : tr("Activation was not confirmed. Refresh to check the active image.", "镜像启用未确认，请刷新核对。"))
    : failure?.kind === "delete" && failure.code === "409" ? tr("Image in use. Refresh the list.", "镜像正在使用，请刷新列表。")
    : failure?.kind === "delete" ? tr("Deletion was not confirmed. Refresh the list.", "未能确认删除结果，请刷新列表。")
    : failure?.code === "413" ? tr("The image archive exceeds the upload limit.", "镜像包超过上传大小限制。")
    : failure?.code === "409" ? tr("This archive already exists. Refresh the list.", "该镜像包已存在，请刷新列表。")
    : tr("Upload failed. Check the docker save archive and retry.", "上传失败，请检查 docker save 导出的镜像包后重试。");

  return <Flex vertical gap={12}>
    <Card size="small">
      <Flex vertical gap={12}>
        <Flex align="center" justify="space-between" gap={12} wrap="wrap">
          <Typography.Text strong>{onActivate ? tr("Image archives", "镜像包") : tr("Offline image archives", "离线镜像包")}</Typography.Text>
          <Space wrap>
            <input ref={picker} hidden type="file" aria-label={tr("Image archive", "镜像文件")} accept=".tar,.tar.gz,.tgz"
              disabled={locked || !library} onChange={event => {
                const file = event.target.files?.[0];
                event.target.value = "";
                if (file) void run({ kind: "upload", file });
              }} />
            <Button type="primary" icon={<UploadOutlined />} loading={pending?.kind === "upload"}
              disabled={locked || !library} onClick={() => picker.current?.click()}>
              {tr("Upload archive", "上传镜像包")}
            </Button>
            <Button icon={<ReloadOutlined />} loading={pending?.kind === "list"}
              disabled={locked} onClick={() => { onRefresh?.(); void run({ kind: "list" }); }}>{tr("Refresh list", "刷新列表")}</Button>
          </Space>
        </Flex>
        {failure && <Alert type="error" showIcon message={errorMessage} />}
        {library && <Table<VmImageArchive> rowKey="id" dataSource={library.images} size="small" scroll={{ x: 800 }}
          loading={pending?.kind === "list"} pagination={{ pageSize: 8, hideOnSinglePage: true }}
          locale={{ emptyText: tr("No image archives", "暂无镜像包") }} columns={[
            { title: tr("Image archive", "镜像包"), key: "archive", ellipsis: true, render: (_, item) =>
              <Flex vertical>
                <Typography.Text strong ellipsis={{ tooltip: true }}>{item.filename}</Typography.Text>
                {item.source === "snapshot" && <Tag>{tr("Saved from container", "容器保存")}</Tag>}
                <Typography.Text type="secondary" ellipsis={{ tooltip: true }}>
                  {item.tags.join(", ") || item.image_ids.join(", ")}
                </Typography.Text>
              </Flex> },
            { title: tr("Size", "大小"), dataIndex: "size", width: 110, render: sizeLabel },
            { title: "SHA-256", dataIndex: "id", width: 175, render: (id: string) =>
              <Typography.Text title={id} copyable={{ text: id }}>{id.slice(0, 12)}…</Typography.Text> },
            { title: tr("Created", "创建时间"), dataIndex: "created_at", width: 185,
              render: (time: string) => new Date(time).toLocaleString() },
            { title: tr("Actions", "操作"), key: "actions", width: onActivate ? 224 : 150, render: (_, item) =>
              <Space>
                {onActivate && (item.id === current && dockerActive ? <Tag color="success">{tr("In use", "使用中")}</Tag>
                  : <Button size="small" type="primary" disabled={locked || !canActivate}
                    loading={pending?.kind === "activate" && pending.id === item.id}
                    onClick={() => void run({ kind: "activate", id: item.id, apply: () => onActivate(item.id) })}>
                    {tr("Enable", "启用")}
                  </Button>)}
                <Button size="small" disabled={!!pending} href={api.vmImageExportUrl(item.id)} download={item.filename}>
                  {tr("Export", "导出")}
                </Button>
                <Popconfirm disabled={locked || item.id === current} title={tr("Delete this image archive?", "确认删除此镜像包？")}
                  description={item.filename} okText={tr("Delete", "删除")} cancelText={tr("Cancel", "取消")}
                  okButtonProps={{ danger: true }} onConfirm={() => run({ kind: "delete", id: item.id })}>
                  <Button danger size="small" disabled={locked || item.id === current} loading={pending?.kind === "delete" && pending.id === item.id}>
                    {tr("Delete", "删除")}
                  </Button>
                </Popconfirm>
              </Space> },
          ]} />}
      </Flex>
    </Card>
    {!!library?.legacy_images.length && <Card size="small" title={tr("Previous Docker images", "历史受管镜像")}
      extra={<Tag>{tr("Read only", "只读")}</Tag>}>
      <Table<SandboxImage> rowKey="id" size="small" dataSource={library.legacy_images} scroll={{ x: 580 }}
        pagination={{ pageSize: 6, hideOnSinglePage: true }} columns={[
          { title: tr("Image", "镜像"), key: "image", ellipsis: true, render: (_, item) => item.tags.join(", ") || item.id },
          { title: tr("Image ID", "镜像 ID"), dataIndex: "id", ellipsis: true },
          { title: tr("Size", "大小"), dataIndex: "size", width: 110, render: sizeLabel },
          { title: tr("Source", "来源"), key: "source", width: 140, render: (_, item) =>
            item.source === "snapshot" ? tr("Saved instance", "实例保存") : tr("Upload", "上传") },
        ]} />
    </Card>}
  </Flex>;
}
