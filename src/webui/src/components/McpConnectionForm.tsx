import { useState, type FormEvent } from "react";
import { Modal } from "antd";
import type { ManagedMcpConnection } from "../api/client";
import type { TranslateFn } from "../types";
import McpTlsFields from "./McpTlsFields";
import {
  formatMcpStartup, MCP_SECRET_MASK, mcpTransportType, parseMcpConfig, parseMcpPairs,
  parseMcpStartup, parseMcpStartupUpdate, savedMcpStartup, validateMcpServers, type McpClearField, type McpServers,
} from "../utils/mcpConfig";

type Props = { tr: TranslateFn } & (
  | { examples: ManagedMcpConnection[]; onAdd: (servers: McpServers) => Promise<void>; edit?: never }
  | { edit: {
      name: string;
      config: Record<string, unknown>;
      exampleArgs?: string[];
      onSave: (config: Record<string, unknown>, clearFields: McpClearField[]) => Promise<void>;
      onCancel: () => void;
    } }
);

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

export default function McpConnectionForm(props: Props) {
  const { tr, edit } = props;
  const saved = edit?.config;
  const [mode, setMode] = useState<"fields" | "json">("fields");
  const [draft, setDraft] = useState(() => edit ? {
    ...emptyDraft,
    name: edit.name,
    transport: mcpTransportType(edit.config),
    startup: savedMcpStartup(edit.config, edit.exampleArgs),
    url: String(edit.config.url ?? ""),
  } : emptyDraft);
  const [tls, setTls] = useState<Record<string, unknown>>(() => ({
    ssl_verify: saved?.ssl_verify,
    ca_cert_configured: saved?.ca_cert_configured === true,
  }));
  const [json, setJson] = useState("");
  const [clearPairs, setClearPairs] = useState(false);
  const [error, setError] = useState("");
  const [saving, setSaving] = useState(false);

  const stdio = draft.transport === "stdio";
  const maskedUrl = !stdio && saved?.url_configured === true;
  const savedPairs = stdio ? saved?.env_configured === true : saved?.headers_configured === true;
  const update = (field: keyof typeof emptyDraft, value: string) => {
    setDraft(previous => ({ ...previous, [field]: value }));
    setError("");
  };

  const submit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    if (saving) return;
    setError("");
    setSaving(true);
    try {
      const startup = stdio && mode === "fields"
        ? parseMcpStartupUpdate(draft.startup, saved?.args_configured === true, tr)
        : {};
      const config = mode === "json" ? parseMcpConfig(json, tr) : validateMcpServers({
        [draft.name]: stdio ? {
          type: draft.transport,
          ...startup,
          env: clearPairs ? {} : parseMcpPairs(draft.env, "=", tr),
        } : {
          type: draft.transport,
          url: draft.url,
          ...(maskedUrl ? { url_configured: true } : {}),
          ...tls,
          headers: clearPairs ? {} : parseMcpPairs(draft.headers, ":", tr),
        },
      }, tr, Boolean(edit));
      if (edit) {
        const clearFields: McpClearField[] = [];
        if (clearPairs) clearFields.push(stdio ? "env" : "headers");
        if (stdio && saved?.args_configured === true && !parseMcpStartup(draft.startup, tr).args.length) {
          clearFields.push("args");
        }
        await edit.onSave(config[edit.name], clearFields);
        return;
      }
      await props.onAdd(config);
      setDraft(emptyDraft);
      setTls({});
      setJson("");
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : tr("Could not save the MCP configuration.", "保存 MCP 配置失败。"));
    } finally {
      setSaving(false);
    }
  };

  const form = (
    <form className={edit ? "mcp-create-form mcp-edit-form" : "mcp-create-form"} onSubmit={submit} autoComplete="off">
      {!edit && <div className="mcp-create-heading">
        <h3>{tr("Add MCP service", "添加 MCP 服务")}</h3>
        <p>{tr(
          "Configure each service once. The agent chooses a tool and supplies its arguments for each call.",
          "每个 MCP 服务填写一次。调用时，智能体自主选择工具并传入参数。",
        )}</p>
      </div>}
      {!edit && props.examples.length > 0 && (
        <details className="mcp-create-examples">
          <summary>{tr("View configuration examples", "查看填写示例")}</summary>
          <div className="mcp-example-grid">
            {props.examples.map(example => (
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
      {!edit && <div className="mcp-create-actions" role="group" aria-label={tr("Entry mode", "填写方式")}>
        <button type="button" className={mode === "fields" ? "btn-primary" : undefined} aria-pressed={mode === "fields"}
          disabled={saving} onClick={() => { setMode("fields"); setError(""); }}>
          {tr("Fill fields", "表单填写")}
        </button>
        <button type="button" className={mode === "json" ? "btn-primary" : undefined} aria-pressed={mode === "json"}
          disabled={saving} onClick={() => { setMode("json"); setError(""); }}>
          {tr("Paste JSON", "粘贴 JSON")}
        </button>
      </div>}
      {mode === "fields" ? (
        <div className="mcp-create-fields">
          <label>
            {tr("MCP service name", "MCP 服务名称")}
            <input value={draft.name} onChange={e => update("name", e.target.value)} readOnly={Boolean(edit)} disabled={saving} required />
          </label>
          <label>
            {tr("Transport", "传输方式")}
            <select value={draft.transport} onChange={e => {
              setClearPairs(false);
              update("transport", e.target.value);
            }} disabled={saving}>
              <option value="stdio">stdio</option>
              <option value="streamable-http">Streamable HTTP</option>
              {saved?.type === "sse" && <option value="sse">SSE</option>}
            </select>
          </label>
          {stdio ? (
            <>
              <label className="mcp-create-endpoint">
                {tr("Startup command", "启动命令")}
                <input value={draft.startup} onChange={e => update("startup", e.target.value)}
                  placeholder='python "server path/mcp_server.py" stdio' spellCheck={false} disabled={saving} required />
                {saved?.args_configured === true && edit?.exampleArgs === undefined && <small>
                  {tr("Keep **** to reuse the saved arguments. Remove it to clear them or enter all new arguments.", "保留 **** 可沿用已保存的参数，也可删除或填入完整的新参数。")}
                </small>}
              </label>
              <label className="mcp-create-detail">
                {tr("Environment variables", "环境变量")}
                <textarea rows={3} value={clearPairs ? "" : draft.env} onChange={e => update("env", e.target.value)}
                  disabled={saving || clearPairs}
                  placeholder={savedPairs && !clearPairs ? MCP_SECRET_MASK : "KEY=value"} spellCheck={false} />
              </label>
            </>
          ) : (
            <>
              <label className="mcp-create-endpoint">
                {tr("Connection URL", "连接地址")}
                <input type="url" value={draft.url} onChange={e => {
                  if (/^http:\/\//i.test(e.target.value)) setTls({ ssl_verify: "default" });
                  update("url", e.target.value);
                }}
                  placeholder={maskedUrl ? MCP_SECRET_MASK : "https://example.com/mcp"} disabled={saving} required={!maskedUrl} />
              </label>
              <label className="mcp-create-detail">
                {tr("Request headers", "请求头")}
                <textarea rows={3} value={clearPairs ? "" : draft.headers} onChange={e => update("headers", e.target.value)}
                  disabled={saving || clearPairs}
                  placeholder={savedPairs && !clearPairs ? MCP_SECRET_MASK : "Header-Name: value"} spellCheck={false} />
              </label>
              {!/^http:\/\//i.test(draft.url) && <McpTlsFields value={tls} disabled={saving} tr={tr}
                onChange={next => { setTls(next); setError(""); }} />}
            </>
          )}
          {savedPairs && <div className="mcp-edit-credentials">
            <small>{tr("Leave blank to keep the saved values. Enter a complete set to replace them.", "留空沿用已保存的值，填写后会替换整组。")}</small>
            <label>
              <input type="checkbox" checked={clearPairs} disabled={saving} onChange={e => setClearPairs(e.target.checked)} />
              {stdio ? tr("Clear saved environment variables", "清除已保存的环境变量") : tr("Clear saved headers", "清除已保存的请求头")}
            </label>
          </div>}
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
        {edit && <button type="button" disabled={saving} onClick={edit.onCancel}>{tr("Cancel", "取消")}</button>}
        <button className="btn-primary" type="submit" disabled={saving}>
          {edit ? (saving ? tr("Saving…", "保存中…") : tr("Save", "保存"))
            : (saving ? tr("Adding…", "添加中…") : tr("Add MCP", "添加 MCP"))}
        </button>
      </div>
    </form>
  );
  return edit ? <Modal open title={tr("Edit MCP service", "编辑 MCP 服务")} width={680} footer={null}
    closable={!saving} keyboard={!saving} maskClosable={!saving} onCancel={edit.onCancel}>
    {form}
  </Modal> : form;
}
