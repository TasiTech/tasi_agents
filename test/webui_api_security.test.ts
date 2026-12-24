import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { ApiClient, ConnectionError, GatewayError } from "../src/webui/src/api/client";
import { privateNetworkEntries, validPrivateNetwork } from "../src/webui/src/api/sandboxTypes";
import { chatActionError, sendFailureMessage, toolFailure } from "../src/webui/src/utils/chatAvailability";

describe("WebUI authenticated transport", () => {
  const fetchMock = vi.fn();
  const dispatch = vi.fn();

  beforeEach(() => {
    fetchMock.mockReset();
    dispatch.mockReset();
    vi.stubGlobal("window", { location: { origin: "https://agents.example.test" }, dispatchEvent: dispatch });
    vi.stubGlobal("document", { cookie: "tasi_csrf=csrf-value" });
    vi.stubGlobal("fetch", fetchMock);
    fetchMock.mockImplementation(async () => new Response("{}\n", { status: 200 }));
  });
  afterEach(() => vi.unstubAllGlobals());

  it("posts an admin password reset to the same origin with CSRF and no credentials in the URL", async () => {
    await new ApiClient("/api").resetUserPassword("alice", "new-test-password");
    const [url, options] = fetchMock.mock.calls[0];
    expect(url).toBe("https://agents.example.test/api/user/reset_password");
    expect(options.method).toBe("POST");
    expect(options.credentials).toBe("include");
    expect(options.headers.get("x-csrf-token")).toBe("csrf-value");
    expect(JSON.parse(options.body)).toEqual({ user_id: "alice", new_password: "new-test-password" });
  });

  it.each([502, 503, 504])("keeps HTTP %i proxy pages out of polling warnings", async (status) => {
    fetchMock.mockResolvedValueOnce(new Response("<html><h1>Gateway error</h1></html><!-- padding -->", {
      status, headers: { "Content-Type": "text/html; charset=utf-8" },
    }));
    const error = await new ApiClient("/api").getRuns("alice", "chat").catch(e => e);
    expect(error).toBeInstanceOf(GatewayError);
    expect(String(error)).not.toContain("<html>");
    expect(error.status).toBe(status);
    expect(String(error)).not.toMatch(/HTTP|Error:/);
    expect(sendFailureMessage(error, (_, zh) => zh)).toContain("查看会话");
  });

  it("recognizes a proxy page without HTML headers and never replays a chat submission", async () => {
    fetchMock.mockResolvedValueOnce(new Response("  <!DOCTYPE html><html>nginx</html>", { status: 502 }));
    const api = new ApiClient("/api");
    await expect(api.streamChat({ user_id: "alice", session_id: "chat", agent_name: "a", text: "hello" },
      () => {})).rejects.toThrow(GatewayError);
    expect(fetchMock).toHaveBeenCalledTimes(1);
  });

  it("preserves API errors even if they use the same status as the proxy", async () => {
    fetchMock.mockResolvedValueOnce(Response.json({ detail: "Virtual machine service unavailable" }, { status: 503 }));
    const error = await new ApiClient("/api").getRuns("alice", "chat").catch(e => e);
    expect(toolFailure(error)).toBe("unavailable");
    expect(error).not.toBeInstanceOf(GatewayError);
  });

  it.each(["Failed to fetch", "Load failed", "NetworkError when attempting to fetch resource."])(
    "keeps transport details private and does not resubmit after %s", async (detail) => {
      const cause = new TypeError(detail);
      fetchMock.mockRejectedValueOnce(cause);
      const api = new ApiClient("/api", (_, zh) => zh);
      const error = await api.streamChat({ user_id: "u", session_id: "s", agent_name: "a", text: "test" },
        () => {}).catch(e => e);
      expect(error).toBeInstanceOf(ConnectionError);
      expect(error.cause).toBe(cause);
      expect(String(error)).toContain("检查网络");
      expect(String(error)).not.toContain(detail);
      expect(sendFailureMessage(error, en => en)).toContain("before resending");
      expect(fetchMock).toHaveBeenCalledTimes(1);
      expect(dispatch).not.toHaveBeenCalled();
    });

  it("does not display parse errors or turn cancellation into a connectivity error", async () => {
    const api = new ApiClient("/api");
    fetchMock.mockResolvedValueOnce(new Response("<html>invalid</html>"));
    await expect(api.getRuns("u", "s")).rejects.toThrow(ConnectionError);
    const cancelled = new DOMException("Stopped", "AbortError");
    fetchMock.mockRejectedValueOnce(cancelled);
    await expect(api.getRuns("u", "s")).rejects.toBe(cancelled);
  });

  it("uses action-specific messages for unexpected errors and keeps recognizable restrictions", () => {
    const zh = (_: string, text: string) => text;
    expect(chatActionError(new TypeError("Failed to fetch"), zh, "上传失败")).toBe("上传失败");
    expect(chatActionError(new Error('HTTP 500: {"detail":"trace"}'), zh, "审批失败")).toBe("审批失败");
    expect(chatActionError(new Error("HTTP 413: too large"), zh, "上传失败")).toContain("文件过大");
    expect(chatActionError(new Error("Run stopped: Tool execution is not enabled for this account"), zh, "失败"))
      .toContain("未获工具执行权限");
  });

  it("uses the same-origin proxy for HTTP, WebSocket and file URLs", () => {
    const api = new ApiClient("/api");
    expect(api.wsBiUrl()).toBe("wss://agents.example.test/api/chat/bi_streaming_chat");
    const render = new URL(api.fileRenderUrl("alice", { path: "report.html" }));
    expect(render.origin).toBe("https://agents.example.test");
    expect(render.pathname).toBe("/api/file/render");
    expect(render.searchParams.has("token")).toBe(false);
    expect(() => new ApiClient("https://untrusted.example/api")).toThrow("same-origin");
  });

  it("attaches cookies and CSRF protection to settings saves", async () => {
    await new ApiClient("/api").updateSettings("alice", { theme: { mode: "dark" } });
    const [url, options] = fetchMock.mock.calls[0];
    expect(url).toBe("https://agents.example.test/api/settings/update");
    expect(options.credentials).toBe("include");
    expect(options.headers.get("X-CSRF-Token")).toBe("csrf-value");
  });

  it("protects streaming, multipart uploads and PDF exports", async () => {
    fetchMock.mockImplementation(async (url: string) => url.endsWith("/chat/runs")
      ? Response.json({ id: "run-test" }) : url.includes("/events?") ? new Response("")
        : url.endsWith("/chat/runs/run-test") ? Response.json({ status: "completed" }) : Response.json({}));
    const api = new ApiClient("/api");
    await api.streamChat({
      user_id: "alice", session_id: "s", agent_name: "default",
      agentArgs: { top_k: 3, sandbox_mode: "native", _sandbox_mode: "disabled", sandbox_workspace_scope: "user" },
    }, () => {});
    expect(JSON.parse(fetchMock.mock.calls[0][1].body).agent_args).toEqual({ top_k: 3 });
    await api.uploadDocs("alice", []);
    await api.uploadSkills("alice", []);
    await api.exportMessagePdf({ title: "test", content: "test" });
    expect(fetchMock).toHaveBeenCalledTimes(6);
    for (const [, options] of fetchMock.mock.calls) {
      expect(options.credentials).toBe("include");
      if (["POST", "PUT", "DELETE"].includes(options.method || "GET")) expect(options.headers.get("X-CSRF-Token")).toBe("csrf-value");
    }
  });

  it("clears UI authentication on expired sessions", async () => {
    fetchMock.mockResolvedValue(new Response("expired", { status: 401 }));
    await expect(new ApiClient("/api").getSession()).rejects.toThrow("401");
    expect(fetchMock).toHaveBeenCalledTimes(1);
    expect(dispatch.mock.calls[0][0].type).toBe("tasi:unauthorized");
  });

  const expired = () => Response.json({ detail: "Session expired" }, {
    status: 401, headers: { "X-Tasi-Session-Expired": "1" },
  });

  it("renews browser authentication and retries the same chat request and conversation", async () => {
    const api = new ApiClient("/api");
    fetchMock.mockResolvedValueOnce(expired())
      .mockResolvedValueOnce(new Response(null, { status: 204 }))
      .mockResolvedValueOnce(Response.json({ id: "run-123" }))
      .mockResolvedValueOnce(new Response('{"seq":1,"type":"completed"}\n'))
      .mockResolvedValueOnce(Response.json({ status: "completed" }));
    await api.streamChat({ user_id: "alice", session_id: "old-chat", agent_name: "analyst", text: "continue" }, vi.fn());
    const [[firstUrl, firstInit], [refreshUrl, refreshInit], [retryUrl, retryInit]] = fetchMock.mock.calls;
    expect(firstUrl).toEqual(retryUrl);
    expect(firstInit.body).toEqual(retryInit.body);
    expect(JSON.parse(retryInit.body)).toMatchObject({ session_id: "old-chat", message: { text: "continue" } });
    expect(refreshUrl).toBe("https://agents.example.test/api/user/session/refresh");
    expect(refreshInit).toMatchObject({ method: "POST", credentials: "include", headers: { "X-CSRF-Token": "csrf-value" } });
    expect(dispatch).not.toHaveBeenCalled();
  });

  it("shares one renewal between parallel requests", async () => {
    const api = new ApiClient("/api");
    fetchMock.mockResolvedValueOnce(expired()).mockResolvedValueOnce(expired())
      .mockResolvedValueOnce(new Response(null, { status: 204 }))
      .mockResolvedValueOnce(Response.json({ runs: [] })).mockResolvedValueOnce(Response.json({ approvals: [] }));
    await expect(Promise.all([api.getRuns("alice", "chat"), api.getApprovals("alice", "chat")])).resolves.toHaveLength(2);
    expect(fetchMock.mock.calls.filter(([url]) => url.endsWith("/user/session/refresh"))).toHaveLength(1);
    expect(dispatch).not.toHaveBeenCalled();
  });

  it("does not replay after login is revoked or while the browser changes accounts", async () => {
    const api = new ApiClient("/api");
    fetchMock.mockResolvedValueOnce(expired()).mockResolvedValueOnce(Response.json({}, { status: 401 }));
    await expect(api.getSession()).rejects.toThrow("401");
    expect(fetchMock).toHaveBeenCalledTimes(2);
    expect(dispatch).toHaveBeenCalledTimes(1);

    dispatch.mockClear();
    fetchMock.mockClear().mockResolvedValueOnce(expired()).mockImplementationOnce(async () => {
      document.cookie = "tasi_csrf=another-account";
      return new Response(null, { status: 204 });
    });
    await expect(api.getRuns("alice", "chat")).rejects.toThrow("401");
    expect(fetchMock).toHaveBeenCalledTimes(2);
    expect(dispatch).not.toHaveBeenCalled();
  });

  it("omits legacy sandbox overrides from agent saves, drafts and version previews", async () => {
    const api = new ApiClient("/api");
    const config = { name: "report", memory: true, args: { temperature: 0.7 } };
    const overrides = { sandbox_mode: "native", sandbox_workspace_scope: "user", _sandbox_mode: "disabled" };
    const legacy = { ...config, ...overrides, args: { ...config.args, ...overrides } };
    await api.createAgent("alice", "report", legacy);
    await api.updateAgent("alice", "report", legacy);
    await api.updateAgentSettings("alice", "report", legacy);
    await api.saveRevision("alice", "agent", "report", legacy);
    await api.generateWorkflow("alice", { mode: "edit", description: "report", current_agent_config: legacy });
    const bodies = fetchMock.mock.calls.map(([, options]) => JSON.parse(options.body));
    expect(bodies[0].agent_config).toEqual(config);
    expect(bodies[1].agent_config).toEqual(config);
    expect(bodies[2].settings).toEqual(config);
    expect(bodies[3].payload).toEqual(config);
    expect(bodies[4].current_agent_config).toEqual(config);
    fetchMock.mockImplementationOnce(async () => Response.json({ version: 1, payload: legacy }));
    const revision = await api.getRevision("alice", "agent", "report", 1);
    expect(revision.payload).toEqual(config);
    expect(legacy).toMatchObject({ ...overrides, args: overrides });
  });

  it("keeps the system execution mode and discards legacy agent backend choices", async () => {
    const api = new ApiClient("/api");
    const policy = { mode: "docker", image: "sha256:managed", workspace_scope: "conversation" };
    fetchMock.mockImplementationOnce(async () => Response.json({ settings: { ...policy, agent_backends: ["native"] } }));
    const { settings } = await api.getSandboxStatus();
    await api.updateSandboxSettings(settings);
    expect(JSON.parse(fetchMock.mock.calls[1][1].body)).toEqual({ settings: policy });
  });

  it("obtains account chat availability with the agent list without calling the admin API", async () => {
    const availability = { tool_status: "not_authorized", qa_agents: ["simple", "rag"] };
    fetchMock.mockResolvedValueOnce(Response.json({ agents: {}, chat_availability: availability }));
    expect((await new ApiClient("/api").getAgents("alice")).chat_availability).toEqual(availability);
    expect(fetchMock).toHaveBeenCalledTimes(1);
    const [url, options] = fetchMock.mock.calls[0];
    expect(url).toBe("https://agents.example.test/api/agent/get_agents?user_id=alice");
    expect(options.credentials).toBe("include");
  });

  it("reads VM readiness and access policy without requesting an inventory", async () => {
    const status = {
      execution_environment: "vm", vm_required: true, local_dev: false,
      vm_configured: false, vm_users_enabled: false, settings: { mode: "vm" },
    };
    fetchMock.mockResolvedValueOnce(Response.json(status));
    await expect(new ApiClient("/api").getSandboxStatus()).resolves.toEqual(status);
    expect(fetchMock).toHaveBeenCalledTimes(1);
    const [url, options] = fetchMock.mock.calls[0];
    expect(url).toBe("https://agents.example.test/api/sandbox/status");
    expect(options.credentials).toBe("include");
    expect(options.method || "GET").toBe("GET");
  });

  it("tests, saves and resets only versioned VM settings with cookie and CSRF protection", async () => {
    const api = new ApiClient("/api");
    const fields = { host: "node.local", port: 9743, users: ["alice"], revision: "r1/+?=" };
    const settings = { ...fields, tls: { ca: true, cert: true, key: true }, source: "admin", mode: "disabled" };
    fetchMock.mockResolvedValueOnce(Response.json({ connected: true }))
      .mockResolvedValueOnce(Response.json({ vm_settings: settings }))
      .mockResolvedValueOnce(Response.json({ vm_settings: { ...settings, source: "deployment" } }));
    expect(await api.testVmConnection(settings)).toEqual({ connected: true });
    expect((await api.updateVmSettings(settings)).vm_settings?.source).toBe("admin");
    expect((await api.resetVmSettings(settings.revision)).vm_settings?.source).toBe("deployment");
    expect(fetchMock.mock.calls.map(([url, init]) => [url, init.method])).toEqual([
      ["https://agents.example.test/api/sandbox/vm/test", "POST"],
      ["https://agents.example.test/api/sandbox/vm/settings", "PUT"],
      ["https://agents.example.test/api/sandbox/vm/settings?revision=r1%2F%2B%3F%3D", "DELETE"],
    ]);
    for (const [, options] of fetchMock.mock.calls) {
      expect(options.credentials).toBe("include");
      expect(options.headers.get("X-CSRF-Token")).toBe("csrf-value");
      if (options.method !== "DELETE") expect(JSON.parse(options.body)).toEqual(fields);
    }
  });

  it("propagates stale VM revisions and connection failures without saving a test", async () => {
    const api = new ApiClient("/api");
    const settings = { host: "node.local", port: 9743, users: [], revision: "old" };
    fetchMock.mockResolvedValueOnce(Response.json({}, { status: 503 })).mockResolvedValueOnce(Response.json({}, { status: 409 }));
    await expect(api.testVmConnection(settings)).rejects.toThrow("HTTP 503");
    await expect(api.resetVmSettings("old")).rejects.toThrow("HTTP 409");
    expect(fetchMock).toHaveBeenCalledTimes(2);
  });

  it("saves only the VM execution policy and resets allocation without exposing node settings", async () => {
    const api = new ApiClient("/api");
    const resources = { vcpus: 3, memory_mib: 6144, data_gib: 15 };
    const revision = "0".repeat(32);
    const policy = { runtime: "native" as const, resources, revision };
    const saved = { ...policy, revision: "1".repeat(32) };
    const defaults = { ...saved, runtime: "docker" as const, resources: null };
    const draft = { ...policy, resources: { ...resources, network: true }, users: ["*"], host: "example.invalid" };
    fetchMock.mockResolvedValueOnce(Response.json({ vm_execution: saved }))
      .mockResolvedValueOnce(Response.json({ vm_execution: defaults }));
    expect((await api.updateVmExecution(draft)).vm_execution).toEqual(saved);
    expect((await api.updateVmExecution(defaults)).vm_execution).toEqual(defaults);
    expect(fetchMock.mock.calls.map(([, init]) => JSON.parse(init.body))).toEqual([policy, defaults]);
    for (const [url, init] of fetchMock.mock.calls) {
      expect(url).toBe("https://agents.example.test/api/sandbox/vm/execution");
      expect(init.method).toBe("PUT");
      expect(init.credentials).toBe("include");
      expect(init.headers.get("X-CSRF-Token")).toBe("csrf-value");
    }
  });

  it("validates private IPv4 prefixes and verifies the saved Docker network policy", async () => {
    const allowed = privateNetworkEntries("10.1.0.0/16，192.168.1.7\n172.16.0.0/12 10.1.0.0/16\n192.168.12.48:62000-62010");
    expect(allowed).toEqual(["10.1.0.0/16", "192.168.1.7", "172.16.0.0/12", "192.168.12.48:62000-62010"]);
    expect(allowed.every(validPrivateNetwork)).toBe(true);
    expect(validPrivateNetwork("192.168.12.48:62003")).toBe(true);
    for (const invalid of ["10.1.1.1/24", "192.168.12.48:62010-62000", "192.168.12.48:0-62000", "192.168.12.48:62000-65536",
        "10.0.0.0/7", "192.168.0.0/15", "172.32.0.0/16",
        "example.com", "169.254.169.254", "127.0.0.1", "100.64.0.1", "0.0.0.0/0", "10.2.3.04", "10.2.3.256"]) {
      expect(validPrivateNetwork(invalid)).toBe(false);
    }
    const api = new ApiClient("/api");
    const docker = { user: "agent" as const, gpu_count: 0, network: true, ssh: true, private_network: true, private_networks: allowed };
    const policy = { docker, runtime: "docker" as const, revision: "0".repeat(32), resources: null };
    fetchMock.mockResolvedValueOnce(Response.json({ vm_execution: policy }));
    await api.updateVmExecution(policy);
    expect(JSON.parse(fetchMock.mock.calls[0][1].body)).toEqual(policy);
    fetchMock.mockResolvedValueOnce(Response.json({ vm_execution: { docker: { ...docker, private_networks: [] } } }));
    await expect(api.updateVmExecution(policy)).rejects.toThrow("not confirmed");
    fetchMock.mockResolvedValueOnce(Response.json({ vm_execution: { docker: { ...docker, ssh: undefined } } }));
    await expect(api.updateVmExecution(policy)).rejects.toThrow("not confirmed");
    fetchMock.mockResolvedValueOnce(Response.json({ vm_execution: policy }));
    await expect(api.updateVmExecution({ ...policy, docker: { ...docker, ssh: false } })).rejects.toThrow("not confirmed");
  });

  it("reports stale revisions, resource limits and unavailable nodes without trying a local runtime", async () => {
    const api = new ApiClient("/api");
    for (const status of [409, 422, 503]) {
      fetchMock.mockResolvedValueOnce(Response.json({}, { status }));
      await expect(api.updateVmExecution({ runtime: "docker", resources: null, revision: "0".repeat(32) }))
        .rejects.toThrow(`HTTP ${status}`);
    }
    expect(fetchMock).toHaveBeenCalledTimes(3);
  });

  it("verifies the active Docker archive and supports resetting to the system default", async () => {
    const api = new ApiClient("/api");
    const policy = { runtime: "docker" as const, resources: null, revision: "r1" };
    const archive_id = "a".repeat(64);
    for (const id of [archive_id, null]) {
      const saved = { ...policy, archive_id: id };
      fetchMock.mockResolvedValueOnce(Response.json({ vm_execution: saved }));
      const draft = { ...saved, filename: "test.tar", image: "other:latest" };
      expect((await api.updateVmExecution(draft)).vm_execution).toEqual(saved);
      const [path, request] = fetchMock.mock.lastCall!;
      expect(path).toBe("https://agents.example.test/api/sandbox/vm/execution");
      expect(JSON.parse(request.body)).toEqual(saved);
      expect(request.signal).toBeUndefined();
      expect(request.headers.get("X-CSRF-Token")).toBe("csrf-value");
    }
    fetchMock.mockResolvedValueOnce(Response.json({ vm_execution: policy }));
    await expect(api.updateVmExecution({ ...policy, archive_id })).rejects.toThrow("not confirmed");
    fetchMock.mockResolvedValueOnce(Response.json({ vm_execution: { ...policy, archive_id } }));
    await expect(api.updateVmExecution({ ...policy, archive_id: null })).rejects.toThrow("not confirmed");
    fetchMock.mockResolvedValueOnce(Response.json({ detail: "Docker image validation failed" }, { status: 422 }));
    await expect(api.updateVmExecution({ ...policy, archive_id })).rejects.toThrow("Docker image validation failed");
    await expect(api.updateVmExecution({ ...policy, archive_id: "malformed" })).rejects.toThrow("Invalid Docker archive ID");
    expect(fetchMock).toHaveBeenCalledTimes(5);
  });

  it("scopes VM management to the requested owner and cancels only the chosen run", async () => {
    const api = new ApiClient("/api");
    await api.getUserVms();
    await api.cancelVmRun("alice", "run-1");
    await api.stopUserVm("bob");
    expect(fetchMock.mock.calls.map(([url]) => url)).toEqual([
      "https://agents.example.test/api/sandbox/vms",
      "https://agents.example.test/api/sandbox/vms/cancel",
      "https://agents.example.test/api/sandbox/vms/stop",
    ]);
    for (const [, options] of fetchMock.mock.calls.slice(1)) {
      expect(options.method).toBe("POST");
      expect(options.credentials).toBe("include");
      expect(options.headers.get("X-CSRF-Token")).toBe("csrf-value");
    }
    expect(JSON.parse(fetchMock.mock.calls[1][1].body)).toEqual({ user_id: "alice", run_id: "run-1" });
    expect(JSON.parse(fetchMock.mock.calls[2][1].body)).toEqual({ user_id: "bob" });
  });

  it("propagates VM node unavailability rather than reporting an empty inventory", async () => {
    fetchMock.mockResolvedValueOnce(Response.json({ detail: "unavailable" }, { status: 503 }));
    await expect(new ApiClient("/api").getUserVms()).rejects.toThrow("HTTP 503");
  });

  it("manages offline image archives through VM endpoints independently of the Docker host and VM node", async () => {
    const api = new ApiClient("/api");
    const archive = Object.assign(new Blob(["archive bytes"]), { name: "runtime #1.tar.gz" }) as File;
    const image = { id: "a".repeat(64), filename: archive.name, tags: ["runtime:1"], image_ids: ["sha256:xyz"],
      size: archive.size, created_at: "2026-12-16T02:00:00Z" };
    const legacy = { id: "sha256:legacy", managed: true, source: "snapshot", tags: ["old:1"] };
    fetchMock.mockResolvedValueOnce(Response.json({ images: [], legacy_images: [legacy] }))
      .mockResolvedValueOnce(Response.json({ image }))
      .mockResolvedValueOnce(Response.json({ deleted: image.id }));

    expect((await api.getVmImages()).legacy_images).toEqual([legacy]);
    expect((await api.uploadVmImage(archive)).image).toEqual(image);
    expect(api.vmImageExportUrl(image.id)).toBe(`https://agents.example.test/api/sandbox/vm/images/${image.id}/export`);
    expect((await api.deleteVmImage(image.id)).deleted).toBe(image.id);
    expect(fetchMock.mock.calls.map(([url, options]) => [url, options.method || "GET"])).toEqual([
      ["https://agents.example.test/api/sandbox/vm/images", "GET"],
      ["https://agents.example.test/api/sandbox/vm/images/upload?filename=runtime%20%231.tar.gz", "POST"],
      ["https://agents.example.test/api/sandbox/vm/images/delete", "POST"],
    ]);
    for (const [, options] of fetchMock.mock.calls) {
      expect(options.credentials).toBe("include");
      if (options.method === "POST") expect(options.headers.get("X-CSRF-Token")).toBe("csrf-value");
    }
    const upload = fetchMock.mock.calls[1][1];
    expect(upload.body).toBe(archive);
    expect(upload.headers.get("Content-Type")).toBe("application/octet-stream");
    expect(JSON.parse(fetchMock.mock.calls[2][1].body)).toEqual({ reference: image.id });
  });

  it("reports archive failures without falling back to local Docker", async () => {
    const api = new ApiClient("/api");
    const file = Object.assign(new Blob(["bad bytes"]), { name: "bad.tar" }) as File;
    fetchMock.mockResolvedValueOnce(new Response("Unavailable", { status: 503 }))
      .mockResolvedValueOnce(new Response("Invalid archive", { status: 400 }))
      .mockResolvedValueOnce(new Response("Archive missing", { status: 404 }));
    await expect(api.getVmImages()).rejects.toThrow("HTTP 503");
    await expect(api.uploadVmImage(file)).rejects.toThrow("HTTP 400");
    await expect(api.deleteVmImage("b".repeat(64))).rejects.toThrow("HTTP 404");
    expect(fetchMock).toHaveBeenCalledTimes(3);
    expect(fetchMock.mock.calls.every(([url]) => url.startsWith("https://agents.example.test/api/sandbox/vm/images"))).toBe(true);
  });

  it("uploads sandbox images as binary with CSRF and reports import failures", async () => {
    const api = new ApiClient("/api");
    const archive = Object.assign(new Blob(["archive bytes"]), { name: "sandbox image.tar" }) as File;
    await api.uploadSandboxImage(archive);
    const [url, options] = fetchMock.mock.calls[0];
    expect(url).toBe("https://agents.example.test/api/sandbox/images/upload?filename=sandbox%20image.tar");
    expect(options.body).toBe(archive);
    expect(options.credentials).toBe("include");
    expect(options.headers.get("X-CSRF-Token")).toBe("csrf-value");
    expect(options.headers.get("Content-Type")).toBe("application/octet-stream");
    fetchMock.mockResolvedValue(new Response("bad archive", { status: 400 }));
    await expect(api.uploadSandboxImage(archive)).rejects.toThrow("bad archive");
  });

  it("sends sandbox lifecycle changes through authenticated API endpoints", async () => {
    const api = new ApiClient("/api");
    await api.createSandboxInstance("alice");
    await api.sandboxInstanceAction("container-id", "stop");
    await api.deleteSandboxImage("sha256:image-id");
    await api.saveSandboxImage("container-id", "report-env:v1");
    await api.saveSandboxImage("container-id", "report-env:v2", "chat-2");
    expect(JSON.parse(fetchMock.mock.calls[0][1].body)).toEqual({ user_id: "alice" });
    expect(fetchMock.mock.calls[1][0]).toContain("/sandbox/instances/container-id/stop");
    expect(JSON.parse(fetchMock.mock.calls[2][1].body)).toEqual({ reference: "sha256:image-id" });
    expect(fetchMock.mock.calls[3][0]).toBe("https://agents.example.test/api/sandbox/instances/container-id/save-image");
    expect(JSON.parse(fetchMock.mock.calls[3][1].body)).toEqual({ reference: "report-env:v1" });
    expect(JSON.parse(fetchMock.mock.calls[4][1].body)).toEqual({ reference: "report-env:v2", workspace_id: "chat-2" });
    expect(api.sandboxImageExportUrl("sha256:image-id")).toBe("https://agents.example.test/api/sandbox/images/sha256%3Aimage-id/export");
    for (const [, options] of fetchMock.mock.calls) expect(options.headers.get("X-CSRF-Token")).toBe("csrf-value");
  });
});
