import { describe, expect, it } from "vitest";
import { formatMcpStartup, mcpIssueText, mcpServiceRows, mcpTlsOptions, parseMcpConfig, parseMcpPairs, parseMcpStartup, parseMcpStartupUpdate, savedMcpStartup, validateMcpServers } from "../src/utils/mcpConfig";

const tr = (en: string) => en;

describe("MCP service configuration", () => {
  it("configures TLS per HTTPS service and preserves a masked saved certificate", () => {
    const url = "https://service.example:18443/mcp";
    const ca_cert = "-----BEGIN CERTIFICATE-----\nQUJD\n-----END CERTIFICATE-----\n";
    const custom = { url, ssl_verify: "custom", ca_cert };
    const config = parseMcpConfig(JSON.stringify({ a: custom, b: { url, type: "sse", ssl_verify: "insecure" }, c: { url } }), tr);
    expect(config.a).toMatchObject(custom);
    expect(config.b.ssl_verify).toBe("insecure");
    expect(config.c.ssl_verify).toBeUndefined();
    const masked = { ...custom, ca_cert: "", ca_cert_configured: true };
    expect(mcpTlsOptions(masked, tr, true)).toEqual({ ssl_verify: "custom" });
    expect(() => mcpTlsOptions(masked, tr)).toThrow();
    expect(() => mcpTlsOptions({ ...custom, ca_cert: ca_cert + "-----BEGIN PRIVATE KEY-----" }, tr)).toThrow();
    expect(() => mcpTlsOptions({ ...custom, ca_cert: "A".repeat(65537) }, tr)).toThrow();
    expect(() => mcpTlsOptions({ ...custom, url: "http://example.org" }, tr)).toThrow();
    expect(() => mcpTlsOptions({ type: "stdio", ssl_verify: "insecure" }, tr)).toThrow();
    expect(() => mcpTlsOptions({ url, ssl_verify: false }, tr)).toThrow();
  });

  it("explains discovery failures using local text only", () => {
    const zh = (_: string, text: string) => text;
    expect(mcpIssueText("private_address", zh)).toContain("内网");
    expect(mcpIssueText("unauthorized", zh)).toContain("401");
    expect(mcpIssueText("timeout", zh)).toContain("超时");
    expect(mcpIssueText("empty", zh)).toContain("已连接");
    expect(mcpIssueText("private_address", tr)).toContain("private");
    expect(mcpIssueText("Bearer private_token https://bad:18443", zh)).not.toMatch(/private_token|18443/);
  });
  it("groups discovered commands by saved service and ignores stale catalog items", () => {
    const tools = [
      { name: "one", mcp_service: "files", mcp_tool: "open" },
      { name: "two", mcp_service: "files", mcp_tool: "list" },
      { name: "three", mcp_service: "gone", mcp_tool: "list" },
    ];
    const rows = mcpServiceRows({ files: { command: "python" }, other: { url: "https://example.com/mcp" } }, tools);
    expect([...rows]).toEqual([
      ["mcps.files", { name: "files", transport: "stdio", tools: tools.slice(0, 2) }],
      ["mcps.other", { name: "other", transport: "Streamable HTTP", tools: [] }],
    ]);
    expect(mcpServiceRows({}, tools).size).toBe(0);
  });

  it("shows discovered tools from an authorized OAuth service without a manual MCP entry", () => {
    const tool = { name: "kling-image", mcp_service: "kling-ai", mcp_tool: "text_to_image" };
    expect(mcpServiceRows({}, [tool], ["kling-ai"]).get("mcps.kling-ai")).toEqual({
      name: "kling-ai", transport: "Streamable HTTP", tools: [tool],
    });
    expect(mcpServiceRows({}, [tool]).size).toBe(0);
  });

  it("splits a pasted startup line into the executable and individual arguments", () => {
    const line = "python -I -B /opt/tasi/src/agent/vm/mcp_demo_server.py stdio";
    const config = parseMcpStartup(line, tr);
    expect(config).toEqual({ command: "python", args: ["-I", "-B", "/opt/tasi/src/agent/vm/mcp_demo_server.py", "stdio"] });
    expect(formatMcpStartup(config.command, config.args)).toBe(line);
  });

  it("preserves quoted paths, empty arguments and literal backslashes", () => {
    const line = String.raw`"C:\Program Files\Python\python.exe" "server path/demo.py" --label='two words' ""`;
    const config = parseMcpStartup(line, tr);
    expect(config).toEqual({ command: String.raw`C:\Program Files\Python\python.exe`, args: ["server path/demo.py", "--label=two words", ""] });
    expect(parseMcpStartup(formatMcpStartup(config.command, config.args), tr)).toEqual(config);
  });

  it("rejects unfinished quotes and missing executables", () => {
    expect(() => parseMcpStartup('python "unfinished', tr)).toThrow("Close the quote");
    expect(() => parseMcpStartup('"" --flag', tr)).toThrow("Enter a startup command");
  });

  it("keeps saved arguments when a startup command still contains the displayed mask", () => {
    expect(savedMcpStartup({ command: "python", args_configured: true })).toBe("python ****");
    expect(parseMcpStartupUpdate("python3 ****", true, tr)).toEqual({ command: "python3", args: [] });
    expect(parseMcpStartupUpdate("python3 --mode stdio", true, tr)).toEqual({ command: "python3", args: ["--mode", "stdio"] });
    expect(() => parseMcpStartupUpdate("python3 --mode ****", true, tr)).toThrow("complete startup arguments");
    expect(() => parseMcpStartupUpdate("python3 --token=****", true, tr)).toThrow("complete startup arguments");
  });

  it("can edit a saved HTTPS connection with a hidden URL and certificate", () => {
    const saved = {
      type: "streamable-http", url: "", url_configured: true, ssl_verify: "custom", ca_cert_configured: true,
      headers: { Authorization: "Bearer replacement" },
    };
    expect(validateMcpServers({ remote: saved }, tr, true)).toEqual({ remote: saved });
    expect(() => validateMcpServers({ remote: saved }, tr)).toThrow();
  });

  it("imports a complete file containing multiple MCP services", () => {
    const stdio = { command: "npx", args: ["--directory", "/my workspace", ""], env: { MODE: "test" } };
    const http = { type: "http", url: "https://example.com/mcp", headers: { Authorization: "Bearer example" } };
    expect(parseMcpConfig(JSON.stringify({ mcpServers: { local: stdio, remote: http } }), tr)).toEqual({
      local: { ...stdio, type: "stdio" },
      remote: { ...http, type: "streamable-http" },
    });
  });

  it("accepts the existing settings format and explicit legacy SSE", () => {
    const remote = { type: "sse", url: "https://example.com/sse", sse_read_timeout: 60 };
    expect(parseMcpConfig(JSON.stringify({ mcp_servers: { remote } }), tr)).toEqual({ remote });
    expect(parseMcpConfig(JSON.stringify({ name: "local", command: "python" }), tr)).toEqual({
      local: { type: "stdio", command: "python", args: [] },
    });
  });

  it.each([
    "{bad json",
    '{"mcpServers":{"invalid":{"command":"python","args":"-m example"}}}',
    '{"mcpServers":{"invalid":{"url":"file:///example"}}}',
    '{"mcpServers":{"invalid":{"url":"https://user:password@example.com/mcp"}}}',
    '{"mcpServers":{"invalid":{"type":"stdio","url":"https://example.com/mcp","command":"python"}}}',
    '{"mcpServers":{"invalid":{"url":"https://example.com/mcp","headers":{"Example":1}}}}',
    '{"mcpServers":{"local":{"command":"python"}," local":{"command":"node"}}}',
    '{"mcpServers":{"__proto__":{"command":"python"}}}',
  ])("rejects invalid configuration %s", value => {
    expect(() => parseMcpConfig(value, tr)).toThrow();
  });

  it("preserves separators in values and catches duplicate headers", () => {
    expect(parseMcpPairs("TOKEN=abc==\nMODE=test", "=", tr)).toEqual({ TOKEN: "abc==", MODE: "test" });
    expect(parseMcpPairs("Authorization: Bearer a:b", ":", tr)).toEqual({ Authorization: "Bearer a:b" });
    expect(() => parseMcpPairs("X-Test: first\nx-test: second", ":", tr)).toThrow();
  });
});
