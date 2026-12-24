import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { ApiClient } from "../src/webui/src/api/client";
import { chatRestriction, preferredQaAgent, toolFailure, toolRestrictionMessage, type ChatAvailability } from "../src/webui/src/utils/chatAvailability";
import {
  executionPolicy, sandboxPolicy, invalidVmResources, vmCapabilities, vmCustomResources, vmResourceRanges,
  type SandboxStatus, type VmInventory, type VmSettings,
} from "../src/webui/src/api/sandboxTypes";

const payload = { user_id: "alice", session_id: "chat", agent_name: "analyst", text: "hello" };
const row = { id: "run-1", user_id: "alice", session_id: "chat", status: "completed" };
const event = (seq: number, content: string): string => JSON.stringify({ seq, type: "chunk", chunk: {
  user_id: "alice", session_id: "chat", agent_name: "analyst", chunk_message: { chunk_type: "final_chunk", data_type: "text", content },
} }) + "\n";

describe("Sandbox execution policy", () => {
  const policy = (mode: SandboxStatus["settings"]["mode"], flags: Partial<SandboxStatus> = {}) =>
    sandboxPolicy({ settings: { mode }, ...flags } as SandboxStatus);

  it("keeps VM isolation visible without querying an unconfigured node", () => {
    expect(policy("disabled", {
      vm_required: true, vm_configured: false, vm_users_enabled: false,
    })).toEqual({ mode: "vm", queryVms: false, noVmUsers: true, localDev: false, hostExecution: false });
  });

  it("allows inventory checks when the node is configured but no accounts can run tools", () => {
    expect(policy("docker", {
      execution_environment: "vm", vm_configured: true, vm_users_enabled: false,
    })).toMatchObject({ mode: "vm", queryVms: true, noVmUsers: true });
  });

  it("warns about direct host access only for the effective execution environment", () => {
    expect(policy("docker", { execution_environment: "disabled", local_dev: true })).toMatchObject({
      mode: "disabled", hostExecution: true, localDev: true, queryVms: false,
    });
    expect(policy("disabled", { execution_environment: "native", local_dev: true })).toMatchObject({
      mode: "native", hostExecution: false, localDev: true, queryVms: false,
    });
  });

  it("keeps older VM and Docker deployments usable when readiness fields are absent", () => {
    expect(policy("vm", { vm_required: true })).toMatchObject({ queryVms: true, noVmUsers: false });
    expect(policy("docker")).toMatchObject({ mode: "docker", localDev: false, queryVms: false });
  });
});

describe("VM status without the node editor", () => {
  it("shows the effective status without requiring a host or certificate form", () => {
    const status = { vm_required: true, vm_configured: true, vm_users_enabled: true } as SandboxStatus;
    expect(sandboxPolicy(status)).toMatchObject({ queryVms: true, noVmUsers: false });
  });

  it("does not query an incomplete legacy deployment", () => {
    const vm_settings: VmSettings = {
      host: "node.example", port: 9743, users: [], revision: "v1", source: "deployment",
      tls: { ca: true, cert: true, key: false },
    };
    expect(sandboxPolicy({ vm_required: true, vm_settings } as SandboxStatus))
      .toMatchObject({ queryVms: false, noVmUsers: true });
  });
});

describe("Global VM execution settings", () => {
  const resources = { vcpus: 4, memory_mib: 8192, data_gib: 20 };
  const node: VmInventory = {
    instances: [], runtimes: ["native"],
    limits: { ...resources, max_vms: 6, max_sessions: 2, max_pending: 4, idle_seconds: 240, run_seconds: 900, queue_timeout: 60 },
    resource_caps: { vcpus: 8, memory_mib: 16384, data_gib: 64 },
  };

  it("permits preconfiguration before a node is available and leaves inheritance as null", () => {
    expect(vmCapabilities()).toEqual({ runtimes: ["docker", "native"], custom: true });
    expect(vmCustomResources()).toEqual({ vcpus: 2, memory_mib: 4096, data_gib: 10 });
    expect(invalidVmResources(null)).toEqual([]);
  });

  it("honors node runtime and resource capabilities including older Docker-only nodes", () => {
    expect(vmCapabilities(node)).toEqual({ runtimes: ["native"], custom: true });
    expect(vmCapabilities({ ...node, runtimes: ["docker"] })).toEqual({ runtimes: ["docker"], custom: true });
    expect(vmCapabilities({ ...node, runtimes: undefined, resource_caps: undefined }))
      .toEqual({ runtimes: ["docker"], custom: false });
    expect(vmCapabilities({ ...node, resource_caps: undefined }).custom).toBe(false);
    expect(vmCustomResources(node)).toEqual(resources);
    expect(invalidVmResources({ ...resources, vcpus: 9, data_gib: 65 }, node)).toEqual(["vcpus", "data_gib"]);
    expect(invalidVmResources({ ...resources, memory_mib: 16385 }, node)).toEqual(["memory_mib"]);
  });

  it("keeps the managed API and only offers runtimes advertised by the controller", () => {
    const status = { vm_required: true, execution_backend: "docker", vm_configured: true, settings: { mode: "vm" } } as SandboxStatus;
    expect(sandboxPolicy(status)).toMatchObject({ mode: "vm", hostExecution: false, queryVms: true });
    expect(vmCapabilities(undefined, true)).toEqual({ runtimes: ["docker"], custom: true });
    expect(vmCapabilities({ ...node, runtimes: ["docker"] }, true)).toEqual({ runtimes: ["docker"], custom: true });
    expect(vmCapabilities({ ...node, runtimes: ["docker", "native"] }, true)).toEqual({ runtimes: ["docker", "native"], custom: true });
    expect(invalidVmResources({ ...resources, data_gib: 65 }, node)).toEqual(["data_gib"]);
  });

  it("only selects an uploaded archive in the managed Docker deployment", () => {
    const base = { runtime: "docker" as const, resources, revision: "r2" };
    const saved = { ...base, archive_id: "d".repeat(64) };
    expect(executionPolicy(saved, true)).toEqual(saved);
    const docker = { user: "agent" as const, network: true, gpu_count: 2 };
    expect(executionPolicy({ ...saved, docker }, true)).toEqual({ ...saved, docker });
    expect(executionPolicy({ ...saved, docker }, false)).toEqual(base);
    expect(executionPolicy({ ...saved, docker, runtime: "native" }, true)).not.toHaveProperty("docker");
    expect(executionPolicy({ ...base, runtime: "native" }, true)).toEqual({ ...base, runtime: "native", archive_id: null });
    expect(executionPolicy({ ...saved, runtime: "native" }, true)).toEqual({ ...saved, runtime: "native" });
    expect(executionPolicy(saved, false)).toEqual(base);
    expect(executionPolicy({ ...saved, runtime: "native" }, false)).toEqual({ ...base, runtime: "native" });
  });

  it("enforces integer allocations and both boundaries even if a node advertises higher caps", () => {
    expect(invalidVmResources({ vcpus: 1, memory_mib: 512, data_gib: 1 })).toEqual([]);
    expect(invalidVmResources({ vcpus: 64, memory_mib: 262144, data_gib: 2048 })).toEqual([]);
    for (const values of [
      { vcpus: 0, memory_mib: 511, data_gib: -1 }, { vcpus: 65, memory_mib: 262145, data_gib: 2049 },
      { vcpus: 1.5, memory_mib: Number.NaN, data_gib: 2.1 },
    ]) expect(invalidVmResources(values)).toEqual(["vcpus", "memory_mib", "data_gib"]);
    expect(vmResourceRanges({ ...node, resource_caps: { vcpus: 100, memory_mib: 500000, data_gib: 3000 } }))
      .toEqual(vmResourceRanges());
  });
});

describe("Chat availability", () => {
  const visible = {
    loop_agent: { agent_class: "LoopAgent" }, live_agent: { agent_class: "LiveAgent" },
    mixed: { agent_class: "LLMAgent" }, rag: { agent_class: "RAGAgent" },
    other: { agent_class: "LLMAgent" }, simple: { agent_class: "LLMAgent" },
  };
  const offline: ChatAvailability = { tool_status: "not_configured", qa_agents: ["rag", "simple", "other", "hidden"] };

  it("keeps older deployments and accounts with working tools unchanged", () => {
    for (const availability of [undefined, { ...offline, tool_status: "ready" as const }]) {
      expect(chatRestriction(availability, "live_agent")).toBeUndefined();
      expect(preferredQaAgent(availability, visible, "loop_agent")).toBeUndefined();
    }
  });

  it("only defaults to visible server-approved agents in preference, simple, LLM, RAG order", () => {
    expect(preferredQaAgent(offline, visible, "loop_agent", "rag")).toBe("rag");
    expect(preferredQaAgent(offline, visible, "live_agent", "hidden", "mixed")).toBe("simple");
    expect(preferredQaAgent({ ...offline, qa_agents: ["rag", "other"] }, visible)).toBe("other");
    expect(preferredQaAgent({ ...offline, qa_agents: ["rag"] }, visible)).toBe("rag");
    expect(preferredQaAgent({ ...offline, qa_agents: ["hidden"] }, visible)).toBeUndefined();
    expect(chatRestriction(offline, "mixed")).toBe("not_configured");
    expect(chatRestriction(offline, "rag")).toBeUndefined();
    expect(chatRestriction({ ...offline, tool_status: "not_authorized" }, "live_agent")).toBe("not_authorized");
  });

  it("recognizes direct, queued and resumed tool failures without translating unrelated errors", () => {
    expect(toolFailure(new Error('HTTP 403: {"detail":"Tool execution is not enabled for this account"}'))).toBe("not_authorized");
    expect(toolFailure("Error: Run stopped: Tool execution is unavailable: VM node not configured")).toBe("not_configured");
    expect(toolFailure("Virtual machine run failed (unavailable)")).toBe("unavailable");
    expect(toolFailure("HTTP 503: Virtual machine service unavailable. Check the node and mutual TLS configuration.")).toBe("unavailable");
    expect(toolFailure("HTTP 403: Another resource")).toBeUndefined();
    expect(toolFailure("Run stopped: quota exceeded")).toBeUndefined();
    expect(toolRestrictionMessage("not_authorized", (_en, zh) => zh, "simple")).toContain("「simple」");
    expect(toolRestrictionMessage("not_configured", en => en)).toContain("No execution node");
  });
});

describe("Background run transport", () => {
  const fetchMock = vi.fn();
  beforeEach(() => {
    fetchMock.mockReset();
    vi.stubGlobal("window", { location: { origin: "https://agents.test" }, setTimeout, dispatchEvent: vi.fn() });
    vi.stubGlobal("document", { cookie: "tasi_csrf=csrf-value" });
    vi.stubGlobal("fetch", fetchMock);
  });
  afterEach(() => vi.unstubAllGlobals());

  it("keeps a terminal Live Agent access error distinct from reconnectable stream failures", async () => {
    fetchMock.mockResolvedValueOnce(Response.json({ ...row, status: "running" }))
      .mockResolvedValueOnce(new Response(""))
      .mockResolvedValueOnce(Response.json({ ...row, status: "failed", error: "Tool execution is not enabled for this account" }));
    const run = new ApiClient("/api").streamChat({ ...payload, agent_name: "live_agent", queueLiveTask: true }, () => {});
    await expect(run).rejects.toThrow("Run stopped:");
    expect(JSON.parse(fetchMock.mock.calls[0][1].body)).toMatchObject({ queue_live_task: true, agent_name: "live_agent" });
    expect(fetchMock).toHaveBeenCalledTimes(3);
  });

  it("starts one authenticated run and consumes its numbered event stream", async () => {
    fetchMock.mockImplementation(async (url: string) => url.endsWith("/chat/runs")
      ? Response.json(row) : url.includes("/events?") ? new Response(event(1, "one") + event(2, "two")) : Response.json(row));
    const received: string[] = [];
    await new ApiClient("/api").streamChat(payload, (message) => received.push(String(message.chunk_message.content)));
    expect(received).toEqual(["one", "two"]);
    const [url, options] = fetchMock.mock.calls[0];
    expect(url).toBe("https://agents.test/api/chat/runs");
    expect(JSON.parse(options.body).client_request_id).toBeTruthy();
    expect(options.credentials).toBe("include");
    expect(options.headers.get("X-CSRF-Token")).toBe("csrf-value");
  });

  it("reconnects from the last event and does not repeat delivered chunks", async () => {
    let streams = 0;
    fetchMock.mockImplementation(async (url: string) => {
      if (!url.includes("/events?")) return Response.json(row);
      streams += 1;
      if (streams === 1) {
        let pulls = 0;
        return new Response(new ReadableStream({ pull(controller) {
          if (pulls++ === 0) controller.enqueue(new TextEncoder().encode(event(1, "one")));
          else controller.error(new Error("connection lost"));
        } }));
      }
      expect(url).toContain("after=1");
      return new Response(event(1, "one") + event(2, "two"));
    });
    const received: string[] = [];
    await new ApiClient("/api").followRun("run-1", (message) => received.push(String(message.chunk_message.content)));
    expect(received).toEqual(["one", "two"]);
    expect(streams).toBe(2);
  });

  it("can cancel by request ID before the start response arrives", async () => {
    let finish: (response: Response) => void = () => {};
    fetchMock.mockImplementation((url: string) => url.endsWith("/chat/runs")
      ? new Promise<Response>((resolve) => { finish = resolve; }) : Promise.resolve(Response.json({ cancelled: true })));
    const api = new ApiClient("/api");
    const controller = new AbortController();
    const waiting = api.streamChat(payload, () => {}, controller.signal);
    await api.cancelActiveRun("alice", "chat");
    expect(fetchMock.mock.calls[1][0]).toMatch(/\/chat\/run_requests\/[^/]+\/cancel$/);
    controller.abort(); finish(Response.json(row));
    await expect(waiting).rejects.toMatchObject({ name: "AbortError" });
  });
});
