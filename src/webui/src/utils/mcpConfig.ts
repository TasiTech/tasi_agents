import type { WorkflowTool } from "../api/client";
import type { TranslateFn } from "../types";

export type McpServers = Record<string, Record<string, unknown>>;
export type McpClearField = "args" | "env" | "headers";
export const MCP_SECRET_MASK = "****";

export function validMcpPem(pem: unknown): pem is string {
  return typeof pem === "string" && pem.length <= 65536 && !!pem.trim()
    && !pem.replace(/-----BEGIN CERTIFICATE-----[\sA-Za-z0-9+/=]+-----END CERTIFICATE-----/g, "").trim();
}

export function mcpTlsOptions(config: Record<string, unknown>, tr: TranslateFn, editing = false): Record<string, string> {
  const mode = config.ssl_verify ?? "default";
  const pem = config.ca_cert;
  if (mode === "default" && !pem) return config.ssl_verify === undefined ? {} : { ssl_verify: "default" };
  const https = typeof config.url === "string" && /^https:\/\//i.test(config.url.trim());
  if (config.type === "stdio" || (!https && !(editing && !config.url && config.url_configured === true))) {
    throw new Error(tr("SSL settings require an HTTPS URL.", "SSL 证书验证仅适用于 HTTPS 地址。"));
  }
  if (mode === "insecure" && !pem) return { ssl_verify: mode };
  if (mode !== "custom") throw new Error(tr("Invalid SSL verification mode.", "请选择有效的 SSL 证书验证方式。"));
  if (editing && !pem && config.ca_cert_configured === true) return { ssl_verify: mode };
  if (!validMcpPem(pem)) {
    throw new Error(tr("Select a PEM certificate up to 64 KiB without a private key.", "请上传不含私钥的 PEM 格式证书，文件不超过 64 KiB。"));
  }
  return { ssl_verify: mode, ca_cert: pem };
}

export function mcpSaveError(error: unknown, fallback: string, tr: TranslateFn): string {
  return error instanceof Error && error.message.includes("Invalid MCP TLS settings")
    ? tr("Check the HTTPS URL and upload a valid public PEM certificate.", "请检查 HTTPS 地址，并上传有效的 PEM 格式公有证书。")
    : fallback;
}

// Only local text is rendered. Never echo server errors, headers, URLs or command lines.
export function mcpIssueText(code: string | undefined, tr: TranslateFn): string {
  switch (code) {
    case "private_address": return tr("The address is blocked. Ask the administrator to check private network access and the allowlist in Execution sandbox. Loopback addresses are blocked.", "该地址受访问策略限制。请联系管理员检查「执行沙箱」的内网开关和白名单。回环地址仍受保护。");
    case "network_disabled": return tr("This sandbox has no network access. Ask the administrator to check its network settings.", "当前沙箱未开放网络访问，请联系管理员检查沙箱的联网设置。");
    case "disabled": return tr("Tool execution is disabled for this account. Contact the administrator.", "当前账号未获工具执行权限，请联系管理员。");
    case "sandbox": return tr("Tool discovery could not run. Check sandbox availability and try again.", "沙箱未能完成工具发现。请检查执行服务状态后重新发现工具。");
    case "invalid_config": return tr("Check the transport, connection address and request headers or the startup command.", "连接配置有误，请检查传输方式、连接地址和请求头，或核对启动命令。");
    case "unauthorized": return tr("Authentication failed (401). Check the Authorization header and token expiration.", "身份验证失败（401）。请检查 Authorization 请求头格式和令牌有效期。");
    case "forbidden": return tr("Access was denied (403). Check service permissions and network policy.", "访问被拒绝（403）。请检查账号权限和网络访问策略。");
    case "not_found": return tr("The MCP endpoint was not found (404). Check its path.", "找不到 MCP 接口（404），请检查连接地址中的路径。");
    case "http_error": return tr("The service returned an unexpected HTTP status. Check the endpoint and service availability.", "服务返回异常状态，请核对 MCP 接口地址和服务运行状态。");
    case "tls": return tr("Check the certificate expiry and the server name or IP. For self-signed services, choose Custom certificate.", "请检查证书有效期及域名或 IP 是否匹配。自签服务可在「SSL 证书验证」中选择「自定义证书」。");
    case "dns": return tr("The service name could not be resolved. Check the domain and DNS.", "域名解析失败，请检查服务域名和 DNS 配置。");
    case "proxy": return tr("The sandbox gateway could not reach the service. Check IPv4 routing and network policy.", "沙箱网关无法访问该服务，请检查 IPv4 路由和网络策略。");
    case "connect": return tr("Could not connect to the service. Check the address and whether the service is running.", "无法连接到服务，请检查连接地址及服务是否已启动。");
    case "timeout": return tr("Tool discovery timed out. Check service latency and try again.", "工具发现超时，请检查网络和服务响应速度后重试。");
    case "stdio": return tr("The local MCP process could not start or respond. Check the command, dependencies and permissions.", "MCP 进程启动失败或没有响应，请检查命令、依赖和执行权限。");
    case "protocol": return tr("The MCP handshake or tool request failed. Check the transport and endpoint.", "MCP 握手或工具列表请求失败，请核对传输方式和接口地址。");
    case "invalid_tools": return tr("The tool list failed validation. Check for invalid or duplicate tool definitions.", "工具清单未通过校验，请检查工具名称是否重复、参数定义是否有效。");
    case "too_large": return tr("The service returned too much tool metadata. Reduce the size of its tool list.", "服务返回的工具清单过大，请精简工具描述或参数定义。");
    case "empty": return tr("Connected, but the service returned no tools. Check which tools are published for this account.", "已连接，但服务没有返回工具。请检查是否已发布工具并授权当前账号使用。");
    case "not_checked": return tr("No diagnostic result for this configuration yet. Use Discover tools in Data access.", "当前配置还没有诊断记录，请在「数据接入」点击「重新发现工具」。");
    case "missing": return tr("This tool is no longer in the catalog. Check the saved service or tool configuration.", "当前清单中找不到该工具，请检查对应的服务或工具是否仍然存在。");
    default: return tr("Tool discovery failed. Check the configuration and run Discover tools in Data access.", "未能获取工具清单，请检查配置后在「数据接入」点击「重新发现工具」。");
  }
}

export function mcpServiceRows(servers: McpServers, tools: WorkflowTool[], oauthServices: string[] = []) {
  const rows = new Map<string, { name: string; transport: string; tools: WorkflowTool[] }>();
  for (const [name, config] of Object.entries(servers)) {
    const type = mcpTransportType(config);
    const transport = type === "stdio" ? "stdio" : type === "sse" ? "SSE" : "Streamable HTTP";
    rows.set(`mcps.${name}`, { name, transport, tools: [] });
  }
  for (const name of oauthServices) {
    rows.set(`mcps.${name}`, { name, transport: "Streamable HTTP", tools: [] });
  }
  for (const tool of tools) {
    if (tool.mcp_service && tool.mcp_tool) rows.get(`mcps.${tool.mcp_service}`)?.tools.push(tool);
  }
  return rows;
}

export function mcpTransportType(config: Record<string, unknown>): "stdio" | "sse" | "streamable-http" {
  if (config.type === "sse") return "sse";
  if (config.type === "stdio" || (config.type === undefined && typeof config.url !== "string")) return "stdio";
  return "streamable-http";
}

export function savedMcpStartup(config: Record<string, unknown>, exampleArgs?: string[]): string {
  const args = exampleArgs ?? (config.args_configured === true ? [MCP_SECRET_MASK] : []);
  return formatMcpStartup(String(config.command ?? ""), args);
}

export function formatMcpStartup(command: string, args: string[]): string {
  if (!command && !args.length) return "";
  return [command, ...args].map(part => {
    if (part && !/[\s"'\\]/.test(part)) return part;
    return `"${part.replace(/["\\]/g, "\\$&")}"`;
  }).join(" ");
}

export function parseMcpStartup(line: string, tr: TranslateFn): { command: string; args: string[] } {
  const parts: string[] = [];
  let part: string | null = null;
  let quote = "";
  if (/[\r\n\0]/.test(line)) {
    throw new Error(tr("Enter the startup command on one line.", "请在一行内填写启动命令。"));
  }
  for (let index = 0; index < line.length; index++) {
    const char = line[index];
    const next = line[index + 1];
    if (char === "\\" && quote === '"' && (next === '"' || next === "\\")) {
      part = (part ?? "") + next;
      index++;
    } else if (quote ? char === quote : char === '"' || char === "'") {
      quote = quote ? "" : char;
      part ??= "";
    } else if (!quote && /\s/.test(char)) {
      if (part !== null) parts.push(part);
      part = null;
    } else {
      part = (part ?? "") + char;
    }
  }
  if (quote) throw new Error(tr("Close the quote in the startup command.", "请补全启动命令中的引号。"));
  if (part !== null) parts.push(part);
  const [command, ...args] = parts;
  if (!command?.trim()) throw new Error(tr("Enter a startup command.", "请填写启动命令。"));
  return { command, args };
}

export function parseMcpStartupUpdate(line: string, hasSavedArgs: boolean, tr: TranslateFn): { command: string; args: string[] } {
  const startup = parseMcpStartup(line, tr);
  if (!hasSavedArgs) return startup;
  if (startup.args.length === 1 && startup.args[0] === MCP_SECRET_MASK) {
    // The MCP update API keeps write-only arguments when the input array is empty.
    return { command: startup.command, args: [] };
  }
  if (startup.args.some(arg => arg === MCP_SECRET_MASK || arg.endsWith(`=${MCP_SECRET_MASK}`))) {
    throw new Error(tr(
      "Enter the complete startup arguments to replace the saved ones.",
      "要替换已保存的参数，请输入完整的新参数。",
    ));
  }
  return startup;
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return Boolean(value && typeof value === "object" && !Array.isArray(value));
}

export function validateMcpServers(value: unknown, tr: TranslateFn, editing = false): McpServers {
  const entries = isRecord(value) ? Object.entries(value) : [];
  if (!entries.length) {
    throw new Error(tr("Enter at least one MCP service.", "请填写至少一个 MCP 服务。"));
  }
  const names = new Set<string>();
  return Object.fromEntries(entries.map(([key, config]) => {
    const name = key.trim();
    if (!name || name.length > 128 || name.includes(":") || ["__proto__", "prototype", "constructor"].includes(name) || names.has(name)) {
      throw new Error(tr("Each service needs a valid, unique name.", "请为每个服务填写有效且唯一的名称。"));
    }
    names.add(name);
    if (!isRecord(config)) {
      throw new Error(tr("Each service needs a configuration object.", "每个服务的配置都应为 JSON 对象。"));
    }
    const type = config.type ?? ("url" in config ? "streamable-http" : "stdio");
    mcpTlsOptions(config, tr, editing);
    if (type === "stdio") {
      const command = typeof config.command === "string" ? config.command.trim() : "";
      const args = config.args ?? [];
      if (!command || "url" in config || !Array.isArray(args) || args.some(arg => typeof arg !== "string")) {
        throw new Error(tr("Enter a stdio startup command and use strings for startup arguments.", "请填写 stdio 启动命令，并使用字符串作为启动参数。"));
      }
      validateStringMap(config.env, tr);
      return [name, { ...config, type, command, args }];
    }
    if (type !== "sse" && type !== "streamable-http" && type !== "http" && type !== "streamable_http") {
      throw new Error(tr("Use stdio, Streamable HTTP or SSE.", "请使用 stdio、Streamable HTTP 或 SSE。"));
    }
    const url = typeof config.url === "string" ? config.url.trim() : "";
    try {
      if ("command" in config) throw new Error();
      if (!(editing && !url && config.url_configured === true)) {
        const address = new URL(url);
        if (!/^https?:\/\//i.test(url) || address.username || address.password || address.hash) throw new Error();
      }
    } catch {
      throw new Error(tr("Enter a valid HTTP(S) URL without credentials or a fragment.", "请填写有效的 HTTP(S) 连接地址，认证信息可填在请求头中。"));
    }
    validateStringMap(config.headers, tr);
    return [name, { ...config, type: type === "sse" ? "sse" : "streamable-http", url }];
  }));
}

function validateStringMap(value: unknown, tr: TranslateFn): void {
  if (value !== undefined && (!isRecord(value) || Object.values(value).some(item => typeof item !== "string"))) {
    throw new Error(tr("Environment variables and headers must contain string values.", "环境变量和请求头的值应为字符串。"));
  }
}

export function parseMcpConfig(text: string, tr: TranslateFn): McpServers {
  let value: unknown;
  try {
    value = JSON.parse(text);
  } catch {
    throw new Error(tr("Enter valid JSON.", "请输入有效的 JSON。"));
  }
  if (isRecord(value)) {
    if ("mcpServers" in value || "mcp_servers" in value) {
      value = value.mcpServers ?? value.mcp_servers;
    } else if (typeof value.name === "string") {
      const { name, ...config } = value;
      value = { [name]: config };
    }
  }
  return validateMcpServers(value, tr);
}

export function parseMcpPairs(text: string, separator: "=" | ":", tr: TranslateFn): Record<string, string> {
  const keys = new Set<string>();
  return Object.fromEntries(text.split(/\r?\n/).filter(line => line.trim()).map(line => {
    const index = line.indexOf(separator);
    const key = index > 0 ? line.slice(0, index).trim() : "";
    const identity = separator === ":" ? key.toLowerCase() : key;
    if (!key || keys.has(identity)) {
      throw new Error(separator === "="
        ? tr("Use one unique KEY=value entry per line.", "请按每行一个 KEY=value 填写，变量名需唯一。")
        : tr("Use one unique Header: value entry per line.", "请按每行一个 Header: value 填写，请求头名称需唯一。"));
    }
    keys.add(identity);
    const value = line.slice(index + 1);
    return [key, separator === ":" ? value.trim() : value];
  }));
}
