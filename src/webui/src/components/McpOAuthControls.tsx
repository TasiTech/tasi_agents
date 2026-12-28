import { useState } from "react";
import { Button, Popconfirm, Tag } from "antd";
import type { ApiClient } from "../api/client";
import type { McpConnection } from "../api/collabTypes";
import type { TranslateFn } from "../types";

interface Props {
  api: ApiClient;
  tr: TranslateFn;
  connection: McpConnection;
  refresh: () => Promise<void>;
}

function authorizationError(cause: unknown, tr: TranslateFn): string {
  const message = cause instanceof Error ? cause.message : "";
  if (message.includes("OAuth service could not be reached") || message.includes("OAuth service address could not be resolved")) {
    return tr("Could not reach the OAuth service. Check the connection address and network access.", "无法连接 OAuth 授权服务，请检查连接地址和网络。");
  }
  if (message.includes("OAuth service rejected the request") || message.includes("did not register the requested public client")) {
    return tr("The OAuth service rejected client registration. Check the callback URL and client registration settings.", "授权服务拒绝了客户端注册，请核对回调地址和客户端配置。");
  }
  if (message.includes("protected resource metadata") || message.includes("issuer and S256 PKCE")) {
    return tr("Could not verify the OAuth metadata. Check the MCP service URL.", "无法验证 OAuth 授权信息，请核对 MCP 服务地址。");
  }
  return tr("Could not start authorization. Check the OAuth configuration.", "无法启动授权，请检查 OAuth 配置。");
}

export default function McpOAuthControls({ api, tr, connection, refresh }: Props): JSX.Element {
  const { name, configured, connected, discovery_required } = connection;
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [busy, setBusy] = useState<"authorize" | "discover" | "disconnect" | null>(null);

  async function connect(): Promise<void> {
    setError("");
    setNotice("");
    const preparing = new URL(`${import.meta.env.BASE_URL}mcp-oauth-preparing.html`, window.location.href);
    preparing.hash = tr("en", "zh");
    const popup = window.open(preparing.href, "_blank");
    if (!popup) { setError(tr("Allow popups to connect your account", "请允许弹出窗口以连接账号")); return; }
    popup.opener = null;
    setBusy("authorize");
    try {
      const { authorization_url } = await api.startMcpConnection(name);
      if (!popup.closed) popup.location.replace(authorization_url);
    } catch (cause) {
      if (!popup.closed) popup.close();
      setError(authorizationError(cause, tr));
    }
    finally { setBusy(null); }
  }

  async function discover(): Promise<void> {
    setBusy("discover");
    setError("");
    setNotice("");
    try { await api.discoverMcpConnection(name); }
    catch { setError(tr("Tool discovery could not finish.", "工具发现未完成，请检查沙箱状态。")); }
    finally { await refresh(); setBusy(null); }
  }

  async function disconnect(): Promise<void> {
    setBusy("disconnect");
    setError("");
    setNotice("");
    try {
      const result = await api.disconnectMcp(name);
      setNotice(result.provider_revoked ? tr("Provider authorization revoked", "服务端授权已撤销") : tr("Disconnected in TASI.", "已在 TASI 断开授权。"));
      await refresh();
    } catch { setError(tr("Could not disconnect this account.", "暂时无法断开授权。")); }
    finally { setBusy(null); }
  }

  return <div className="mcp-oauth-controls">
    <div className="mcp-oauth-actions">
      <Tag color={connected ? "green" : undefined}>
        {connected ? tr("Connected", "已授权") : configured ? tr("Disconnected", "未授权") : tr("Setup required", "待管理员配置")}
      </Tag>
      <Button size="small" loading={busy === "authorize"} disabled={!configured || !!busy}
        onClick={() => void connect()}>{connected ? tr("Reconnect", "重新授权") : tr("Authorize", "授权")}</Button>
      {connected && discovery_required && <Button size="small" loading={busy === "discover"} disabled={!!busy}
        onClick={() => void discover()}>{tr("Discover tools", "发现工具")}</Button>}
      {connected && <Popconfirm title={tr("Disconnect this account?", "断开这个账号授权？")} onConfirm={disconnect}>
        <Button size="small" loading={busy === "disconnect"} disabled={!!busy}>{tr("Disconnect", "断开")}</Button>
      </Popconfirm>}
    </div>
    {error && <small className="mcp-create-error" role="alert">{error}</small>}
    {notice && <small role="status">{notice}</small>}
  </div>;
}
