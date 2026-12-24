import { useId, useState } from "react";
import type { TranslateFn } from "../types";
import { validMcpPem } from "../utils/mcpConfig";

interface Props {
  value: Record<string, unknown>;
  onChange: (settings: Record<string, unknown>) => void;
  disabled?: boolean;
  tr: TranslateFn;
}

export default function McpTlsFields({ value, onChange, disabled, tr }: Props) {
  const id = useId();
  const [reading, setReading] = useState(false);
  const [error, setError] = useState("");
  const mode = String(value.ssl_verify ?? "default");
  const saved = value.ca_cert_configured === true;

  async function selectFile(file: File) {
    setReading(true);
    setError("");
    const blank = { ssl_verify: "custom", ca_cert: "", ca_cert_configured: false };
    onChange(blank);
    try {
      if (!file.size || file.size > 65536) throw new Error();
      const next = { ...blank, ca_cert: await file.text() };
      if (!validMcpPem(next.ca_cert)) throw new Error();
      onChange(next);
    } catch {
      setError(tr("Select a PEM certificate up to 64 KiB without a private key.", "请上传不含私钥的 PEM 格式证书，文件不超过 64 KiB。"));
    } finally {
      setReading(false);
    }
  }

  return <div className="mcp-tls">
    <label htmlFor={id}>{tr("SSL certificate verification", "SSL 证书验证")}</label>
    <select id={id} value={mode} disabled={disabled || reading}
      onChange={event => {
        setError("");
        onChange({ ssl_verify: event.target.value, ca_cert: "" });
      }}>
      <option value="default">{tr("System default", "系统默认")}</option>
      <option value="custom">{tr("Custom certificate", "自定义证书")}</option>
      <option value="insecure">{tr("Skip verification", "跳过证书验证")}</option>
    </select>
    {mode === "custom" && <>
      <label className="mcp-cert-picker">
        <span>{reading ? tr("Reading…", "读取中…") : value.ca_cert
          ? tr("Certificate selected · Replace", "已选择证书 · 更换") : saved
            ? tr("Certificate saved · Replace", "已配置证书 · 更换") : tr("Upload .crt or .pem", "上传 .crt 或 .pem")}</span>
        <input type="file" accept=".pem,.crt,.cer" disabled={disabled || reading}
          onChange={e => {
            const file = e.currentTarget.files?.[0];
            e.currentTarget.value = "";
            if (file) void selectFile(file);
          }} />
      </label>
      {error && <small className="mcp-create-error" role="alert">{error}</small>}
    </>}
    {mode === "insecure" && <small className="mcp-create-error" role="alert">
      {tr("Server identity will not be verified. Tokens may be exposed. Use only for testing.", "仅用于临时调试。跳过验证可能导致令牌泄露。")}
    </small>}
  </div>;
}
