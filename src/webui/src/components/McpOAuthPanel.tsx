import { useCallback, useEffect, useState } from "react";
import { Alert, Button, Card, Popconfirm, Space, Tag } from "antd";
import type { ApiClient } from "../api/client";
import type { McpConnection } from "../api/collabTypes";
import type { TranslateFn } from "../types";
import { mcpIssueText } from "../utils/mcpConfig";

export default function McpOAuthPanel({ api, tr }: { api: ApiClient; tr: TranslateFn }): JSX.Element | null {
  const [connections, setConnections] = useState<McpConnection[]>([]);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [busy, setBusy] = useState("");
  const refresh = useCallback(async () => {
    try { setConnections((await api.mcpConnections()).connections); }
    catch { setError(tr("Could not load MCP accounts.", "暂时无法加载 MCP 账号。")); }
  }, [api, tr]);
  useEffect(() => {
    const reload = () => { void refresh(); };
    reload();
    window.addEventListener("focus", reload);
    return () => window.removeEventListener("focus", reload);
  }, [refresh]);

  async function connect(name: string): Promise<void> {
    const popup = window.open("about:blank", "_blank");
    if (!popup) { setError(tr("Allow popups to connect your account", "请允许弹出窗口以连接账号")); return; }
    popup.opener = null;
    setBusy(name);
    setError("");
    setNotice("");
    try { popup.location.assign((await api.startMcpConnection(name)).authorization_url); }
    catch { popup.close(); setError(tr("Could not start authorization. Check the OAuth configuration.", "无法启动授权，请检查 OAuth 配置。")); }
    finally { setBusy(""); }
  }

  if (!connections.length && !error) return null;
  return <Card size="small" title={tr("MCP OAuth", "MCP OAuth 授权")} extra={<Button onClick={() => void refresh()}>{tr("Refresh", "刷新")}</Button>}>
    <Space direction="vertical" size="middle">
      {error && <Alert type="error" message={error} />}
      {notice && <Alert type="info" message={notice} />}
      {connections.map(({ name, label, url, connected, configured, tools, issue, discovery_required }) => {
        const title = name === "kling-ai" ? tr("Kling AI Global", "可灵 AI 国际站")
          : name === "kling-ai-cn" ? tr("Kling AI China", "可灵 AI 国内站") : label;
        return <Space key={name} direction="vertical" size={4}>
          <Space wrap>
            <strong>{title}</strong>
            <Tag color={connected ? "green" : undefined}>
              {connected ? tr("Connected", "已授权") : configured ? tr("Disconnected", "未授权") : tr("Setup required", "待管理员配置")}
            </Tag>
            <Button loading={busy === name && !connected} disabled={!configured || !!busy}
              onClick={() => void connect(name)}>{connected ? tr("Reconnect", "重新授权") : tr("Authorize", "授权")}</Button>
            {connected && discovery_required && <Button disabled={!!busy} loading={busy === name} onClick={async () => {
              setBusy(name);
              setError("");
              try { await api.discoverMcpConnection(name); }
              catch { setError(tr("Tool discovery could not finish.", "工具发现未完成，请检查沙箱状态。")); }
              finally { await refresh(); setBusy(""); }
            }}>{tr("Discover tools", "发现工具")}</Button>}
            {connected && <Popconfirm title={tr("Disconnect this account?", "断开这个账号授权？")} onConfirm={async () => {
              setError("");
              try {
                const result = await api.disconnectMcp(name);
                setNotice(result.provider_revoked ? tr("Provider authorization revoked", "服务端授权已撤销") : tr("Disconnected in TASI.", "已在 TASI 断开授权。"));
                await refresh();
              } catch { setError(tr("Could not disconnect this account.", "暂时无法断开授权。")); }
            }}><Button disabled={!!busy}>{tr("Disconnect", "断开")}</Button></Popconfirm>}
          </Space>
          {url && <small><code>{url}</code> · Streamable HTTP</small>}
          {connected && tools.length > 0 && <Space wrap size={[4, 4]}>{tools.map(tool => <Tag key={tool}>{tool}</Tag>)}</Space>}
          {connected && issue && <small role="status">{mcpIssueText(issue, tr)}</small>}
        </Space>;
      })}
    </Space>
  </Card>;
}
