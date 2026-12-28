import { describe, expect, it } from "vitest";
import { findAgentMentionQuery, formatAgentMention, insertAgentMention, readAgentMention } from "../src/utils/agentMention";
import { chatRestriction } from "../src/utils/chatAvailability";

describe("chat agent mentions", () => {
  it("routes an ordinary message automatically and leaves email addresses intact", () => {
    const text = "Send to user@example.com";
    expect(readAgentMention(text)).toEqual({ agent: "auto", text, end: 0 });
  });

  it("parses an explicit name and keeps the body separate", () => {
    expect(readAgentMention("@weather 帮我查天气")).toMatchObject({ agent: "weather", text: "帮我查天气" });
    expect(readAgentMention("@weather ")).toMatchObject({ agent: "weather", text: "" });
  });

  it("uses the dropdown selection for an unaddressed draft and honors explicit mentions", () => {
    expect(readAgentMention("Inspect the file", "loop_agent")).toEqual({ agent: "loop_agent", text: "Inspect the file", end: 0 });
    expect(readAgentMention("Inspect the file", "auto").agent).toBe("auto");
    expect(readAgentMention("@rag 查知识库", "loop_agent")).toMatchObject({ agent: "rag", text: "查知识库" });
    expect(readAgentMention("@Auto 处理一下", "simple")).toMatchObject({ agent: "auto", text: "处理一下" });
  });

  it("round-trips agent names containing spaces and quotes", () => {
    const agent = 'Research "Team"';
    expect(readAgentMention(formatAgentMention(agent) + "Run a check"))
      .toMatchObject({ agent, text: "Run a check" });
  });

  it("supports typing a mention after a draft while preserving its message", () => {
    const draft = "@old 先查看 @loo 这个文件";
    const query = findAgentMentionQuery(draft, draft.indexOf(" 这个"));
    expect(query?.search).toBe("loo");
    expect(readAgentMention(insertAgentMention(draft, "loop_agent", query!)))
      .toMatchObject({ agent: "loop_agent", text: "先查看 这个文件" });
    const address = "Write to person@example";
    expect(findAgentMentionQuery(address, address.length)).toBeNull();
    expect(insertAgentMention("查资料", "Research Team")).toBe('@"Research Team" 查资料');
  });

  it("keeps auto routing available through read-only agents when tools are offline", () => {
    const availability = { tool_status: "unavailable" as const, qa_agents: ["simple"] };
    expect(chatRestriction(availability, "auto")).toBeUndefined();
    expect(chatRestriction(availability, "loop_agent")).toBe("unavailable");
  });
});
