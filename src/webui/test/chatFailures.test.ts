import { afterEach, describe, expect, it, vi } from "vitest";
import { ApiClient } from "../src/api/client";
import { runFailureMessage, toolFailure } from "../src/utils/chatAvailability";
import { appendReplyChunk, emptyReply } from "../src/utils/replyTimeline";

describe("sandbox chat interruptions", () => {
  afterEach(() => vi.unstubAllGlobals());

  it.each([
    ["Virtual machine model request failed", "模型请求失败", "model request failed"],
    ["Virtual machine stream timed out", "沙箱通信超时", "sandbox connection timed out"],
    ["User quota reached for daily runs (UTC limit: 1).", "已达到使用配额", "quota has been reached"],
    ["Background run exceeded its time limit", "任务执行超时", "task timed out"],
  ])("localizes %s without disabling tools", (message, zh, en) => {
    for (const error of [
      message, new Error(`Run stopped: ${message}`), `Error: Run stopped: ${message}`,
      new Error(`HTTP 502: ${JSON.stringify({ detail: message })}`),
    ]) {
      expect(toolFailure(error)).toBeUndefined();
      expect(runFailureMessage(error, (_, text) => text)).toContain(zh);
      expect(runFailureMessage(error, text => text)).toContain(en);
    }
  });

  it("keeps account restrictions and unrelated errors separate", () => {
    expect(runFailureMessage("Tool execution is not enabled for this account", en => en)).toBeUndefined();
    expect(runFailureMessage("Run stopped: quota exceeded", en => en)).toBeUndefined();
    expect(toolFailure("Virtual machine run failed (unavailable)")).toBe("unavailable");
  });

  it("keeps the partial reply and tool result on a terminal stream timeout", async () => {
    const chunks = [
      { chunk_type: "final_chunk", data_type: "text", content: "Checking files" },
      { chunk_type: "intermediate_chunk", data_type: "tool_result", content: "Tool result:\nFound" },
    ];
    const stream = chunks.map((chunk_message, index) => JSON.stringify({
      seq: index + 1, type: "chunk", chunk: { chunk_message },
    })).join("\n");
    const fetchMock = vi.fn()
      .mockResolvedValueOnce(new Response(stream))
      .mockResolvedValueOnce(Response.json({ status: "failed", error: "Virtual machine stream timed out" }));
    vi.stubGlobal("window", { location: { origin: "https://agents.test" }, setTimeout });
    vi.stubGlobal("document", { cookie: "" });
    vi.stubGlobal("fetch", fetchMock);
    let reply = emptyReply;
    const follow = new ApiClient("/api").followRun("sample", chunk => { reply = appendReplyChunk(reply, chunk); });
    const message = await follow.catch(error => runFailureMessage(error, (_, zh) => zh));
    expect(message).toContain("沙箱通信超时");
    expect(reply.content).toBe("Checking files");
    expect(reply.events).toMatchObject([{ dataType: "tool_result", content: "Found" }]);
    expect(fetchMock).toHaveBeenCalledTimes(2);
  });
});
