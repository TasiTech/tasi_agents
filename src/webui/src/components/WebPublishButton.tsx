import { useState } from "react";
import { Button, Input, Modal, Popconfirm, Space, Typography } from "antd";
import { CopyOutlined, ExportOutlined, GlobalOutlined } from "@ant-design/icons";
import type { ApiClient } from "../api/client";
import type { TranslateFn } from "../types";
import { copyChatText, webChatLinks } from "../utils/webChat";

type Props = { api: ApiClient; agentKey: string; tr: TranslateFn; voiceOnly?: boolean };
type Published = Awaited<ReturnType<ApiClient["publishChat"]>>;

export default function WebPublishButton({ api, agentKey, tr, voiceOnly }: Props) {
  const [open, setOpen] = useState(false);
  const [busy, setBusy] = useState(false);
  const [published, setPublished] = useState<Published>();
  const [status, setStatus] = useState("");
  const [error, setError] = useState("");
  const links = published && webChatLinks(window.location.origin, published.name, published.token, tr("en", "zh"));

  async function publish() {
    setOpen(true);
    setBusy(true);
    setStatus("");
    setError("");
    try {
      setPublished(await api.publishChat(agentKey));
    } catch {
      setError(tr("Could not publish. Check the saved text chat configuration.", "发布失败，请检查已保存的文字对话配置。"));
    } finally {
      setBusy(false);
    }
  }

  async function revoke() {
    setBusy(true);
    setStatus("");
    setError("");
    try {
      await api.revokeChat(agentKey);
      setPublished(undefined);
      setStatus(tr("Revoked. All copies of this link have stopped working.", "已撤销，使用此链接的网页将无法继续对话。"));
    } catch {
      setError(tr("Revocation failed. Try again.", "撤销失败，请重试。"));
    } finally {
      setBusy(false);
    }
  }

  async function copy(text: string) {
    setError("");
    setStatus("");
    try {
      await copyChatText(text);
      setStatus(tr("Copied", "已复制"));
    } catch {
      setError(tr("Select the text and copy it manually.", "请选中文本手动复制。"));
    }
  }

  return <>
    <Button icon={<GlobalOutlined />} disabled={!agentKey || voiceOnly} loading={busy}
      title={voiceOnly ? tr("Text chat only", "仅支持文字对话") : agentKey
        ? tr("Publish saved configuration", "发布已保存的配置") : tr("Save first", "请先保存")}
      onClick={() => void publish()}>{tr("Publish to web", "发布到网页")}</Button>
    <Modal open={open} width={620} title={tr("Publish to web", "发布到网页")}
      onCancel={() => { setOpen(false); setPublished(undefined); }} closable={!busy}
      maskClosable={!busy} keyboard={!busy} footer={null} destroyOnHidden>
      {published && links && <>
        <Typography.Paragraph>
          <strong>{published.name}</strong> · {tr("Saved configuration", "已保存的配置")} · {tr("Expires", "有效期至")} {new Date(published.expires_at * 1000).toLocaleDateString()}
        </Typography.Paragraph>
        <Typography.Paragraph type="secondary">
          {tr("Anyone with the link can chat using this configuration, its tools and knowledge sources against your quota. Publish again after configuration changes.",
            "持有链接的人可使用此配置的对话、工具和知识库，消耗你的配额。配置变更后请重新发布并替换代码。")}
        </Typography.Paragraph>
        <Typography.Text strong>{tr("Chat link", "对话链接")}</Typography.Text>
        <Space.Compact block style={{ margin: "6px 0 16px" }}>
          <Input aria-label={tr("Chat link", "对话链接")} readOnly value={links.link} onFocus={e => e.target.select()} />
          <Button icon={<CopyOutlined />} onClick={() => void copy(links.link)}>{tr("Copy link", "复制链接")}</Button>
          <Button icon={<ExportOutlined />} href={links.link} target="_blank" rel="noopener noreferrer">{tr("Preview", "预览")}</Button>
        </Space.Compact>
        <Typography.Text strong>{tr("HTML embed", "网页嵌入代码")}</Typography.Text>
        <Input.TextArea aria-label={tr("HTML embed", "网页嵌入代码")} value={links.code} readOnly rows={8}
          spellCheck={false} onFocus={e => e.target.select()}
          style={{ margin: "6px 0 10px", font: "12px/1.6 monospace", wordBreak: "break-all" }} />
        <Typography.Paragraph type="secondary">
          {tr("Paste into the page body. The link includes a chat-only token.", "粘贴到网页正文即可。链接已包含专用对话 Token。")}
        </Typography.Paragraph>
        <details>
          <summary style={{ cursor: "pointer" }}>{tr("API endpoint and token", "调用地址和 Token")}</summary>
          <p><code>POST {api.baseUrl}/chat/embed</code></p>
          <Input.Password readOnly value={published.token} autoComplete="off" aria-label="Token"
            addonAfter={<Button type="text" size="small" onClick={() => void copy(published.token)}>{tr("Copy token", "复制 Token")}</Button>} />
        </details>
        <div style={{ display: "flex", justifyContent: "space-between", marginTop: 18 }}>
          <Popconfirm title={tr("Disable this link on every site?", "撤销后，所有使用此链接的网页都将停止对话。")}
            okText={tr("Revoke", "撤销")} cancelText={tr("Cancel", "取消")} onConfirm={revoke}>
            <Button danger disabled={busy}>{tr("Revoke", "撤销发布")}</Button>
          </Popconfirm>
          <Button type="primary" icon={<CopyOutlined />} disabled={busy} onClick={() => void copy(links.code)}>
            {tr("Copy embed code", "复制嵌入代码")}
          </Button>
        </div>
      </>}
      {busy && !published && tr("Publishing…", "正在发布…")}
      {status && <div role="status"><Typography.Text type="success">{status}</Typography.Text></div>}
      {error && <div role="alert"><Typography.Text type="danger">{error}</Typography.Text></div>}
    </Modal>
  </>;
}
