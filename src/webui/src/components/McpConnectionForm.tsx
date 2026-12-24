import { useState, type FormEvent } from "react";
import type { ManagedMcpConnection } from "../api/client";
import type { TranslateFn } from "../types";
import McpTlsFields from "./McpTlsFields";
import { formatMcpStartup, parseMcpConfig, parseMcpPairs, parseMcpStartup, validateMcpServers, type McpServers } from "../utils/mcpConfig";

interface Props {
  examples: ManagedMcpConnection[];
  onAdd: (servers: McpServers) => Promise<void>;
  tr: TranslateFn;
}

const emptyDraft = {
  name: "",
  transport: "stdio",
  startup: "",
  env: "",
  url: "",
  headers: "",
};

const jsonExample = JSON.stringify({
  mcpServers: {
    "my-mcp": { type: "streamable-http", url: "https://example.com/mcp" },
  },
}, null, 2);

export default function McpConnectionForm({ examples, onAdd, tr }: Props) {
  const [mode, setMode] = useState<"fields" | "json">("fields");
  const [draft, setDraft] = useState(emptyDraft);
  const [tls, setTls] = useState<Record<string, unknown>>({});
  const [json, setJson] = useState("");
  const [error, setError] = useState("");
  const [saving, setSaving] = useState(false);

  const stdio = draft.transport === "stdio";
  const update = (field: keyof typeof emptyDraft, value: string) => {
    setDraft(previous => ({ ...previous, [field]: value }));
    setError("");
  };

  const add = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    if (saving) return;
    setError("");
    setSaving(true);
    try {
      const config = mode === "json" ? parseMcpConfig(json, tr) : validateMcpServers({
        [draft.name]: stdio ? {
          type: draft.transport,
          ...parseMcpStartup(draft.startup, tr),
          env: parseMcpPairs(draft.env, "=", tr),
        } : {
          type: draft.transport,
          url: draft.url,
          ...tls,
          headers: parseMcpPairs(draft.headers, ":", tr),
        },
      }, tr);
      await onAdd(config);
      setDraft(emptyDraft);
      setTls({});
      setJson("");
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : tr("Could not add MCP services.", "添加 MCP 服务失败。"));
    } finally {
      setSaving(false);
    }
  };

  return (
    <form className="mcp-create-form" onSubmit={add} autoComplete="off">
      <div className="mcp-create-heading">
        <h3>{tr("Add MCP service", "添加 MCP 服务")}</h3>
        <p>{tr(
          "Configure each service once. The agent chooses a tool and supplies its arguments for each call.",
          "每个 MCP 服务填写一次。调用时，智能体自主选择工具并传入参数。",
        )}</p>
      </div>
      {examples.length > 0 && (
        <details className="mcp-create-examples">
          <summary>{tr("View configuration examples", "查看填写示例")}</summary>
          <div className="mcp-example-grid">
            {examples.map(example => (
              <section key={example.name} className="mcp-example">
                <h4>{example.transport === "stdio" ? "stdio" : "Streamable HTTP"}</h4>
                <dl>
                  <dt>{tr("MCP service name", "MCP 服务名称")}</dt>
                  <dd><code>{example.name}</code></dd>
                  {example.transport === "stdio" ? (
                    <>
                      <dt>{tr("Startup command", "启动命令")}</dt>
                      <dd><code>{formatMcpStartup(example.command, example.args)}</code></dd>
                    </>
                  ) : (
                    <>
                      <dt>{tr("Connection URL", "连接地址")}</dt>
                      <dd><code>{example.url}</code></dd>
                    </>
                  )}
                </dl>
              </section>
            ))}
          </div>
        </details>
      )}
      <div className="mcp-create-actions" role="group" aria-label={tr("Entry mode", "填写方式")}>
        <button type="button" className={mode === "fields" ? "btn-primary" : undefined} aria-pressed={mode === "fields"}
          disabled={saving} onClick={() => { setMode("fields"); setError(""); }}>
          {tr("Fill fields", "表单填写")}
        </button>
        <button type="button" className={mode === "json" ? "btn-primary" : undefined} aria-pressed={mode === "json"}
          disabled={saving} onClick={() => { setMode("json"); setError(""); }}>
          {tr("Paste JSON", "粘贴 JSON")}
        </button>
      </div>
      {mode === "fields" ? (
        <div className="mcp-create-fields">
          <label>
            {tr("MCP service name", "MCP 服务名称")}
            <input value={draft.name} onChange={e => update("name", e.target.value)} disabled={saving} required />
          </label>
          <label>
            {tr("Transport", "传输方式")}
            <select value={draft.transport} onChange={e => update("transport", e.target.value)} disabled={saving}>
              <option value="stdio">stdio</option>
              <option value="streamable-http">Streamable HTTP</option>
            </select>
          </label>
          {stdio ? (
            <>
              <label className="mcp-create-endpoint">
                {tr("Startup command", "启动命令")}
                <input value={draft.startup} onChange={e => update("startup", e.target.value)}
                  placeholder='python "server path/mcp_server.py" stdio' spellCheck={false} disabled={saving} required />
              </label>
              <label className="mcp-create-detail">
                {tr("Environment variables", "环境变量")}
                <textarea rows={3} value={draft.env} onChange={e => update("env", e.target.value)} disabled={saving}
                  placeholder="KEY=value" spellCheck={false} />
              </label>
            </>
          ) : (
            <>
              <label className="mcp-create-endpoint">
                {tr("Connection URL", "连接地址")}
                <input type="url" value={draft.url} onChange={e => {
                  if (/^http:\/\//i.test(e.target.value)) setTls({});
                  update("url", e.target.value);
                }}
                  placeholder="https://example.com/mcp" disabled={saving} required />
              </label>
              <label className="mcp-create-detail">
                {tr("Request headers", "请求头")}
                <textarea rows={3} value={draft.headers} onChange={e => update("headers", e.target.value)} disabled={saving}
                  placeholder="Header-Name: value" spellCheck={false} />
              </label>
              {!/^http:\/\//i.test(draft.url) && <McpTlsFields value={tls} disabled={saving} tr={tr}
                onChange={next => { setTls(next); setError(""); }} />}
            </>
          )}
        </div>
      ) : (
        <label className="mcp-create-json">
          {tr("MCP configuration JSON", "MCP 配置 JSON")}
          <textarea rows={7} value={json} onChange={e => { setJson(e.target.value); setError(""); }}
            placeholder={jsonExample} disabled={saving} spellCheck={false} required />
        </label>
      )}
      <div className="mcp-create-footer">
        {error && <span className="mcp-create-error" role="alert">{error}</span>}
        <button className="btn-primary" type="submit" disabled={saving}>
          {saving ? tr("Adding…", "添加中…") : tr("Add MCP", "添加 MCP")}
        </button>
      </div>
    </form>
  );
}
