import { describe, expect, it } from "vitest";
import { cleanAssistantTimeline, stripAssistantToolMarkup } from "../src/utils/toolMarkup";

const block = '<attempt_timeout>60</attempt_timeout>\n<invoke name="python">\n'
  + '<parameter name="code">print(42)</parameter>\n</invoke>\n';

describe("serialized tool calls in saved replies", () => {
  it("omits the bare invocation and keeps the text on both sides", () => {
    expect(stripAssistantToolMarkup("Before\n" + block + "After")).toBe("Before\nAfter");
  });

  it("hides unfinished invocations and keeps fenced examples literal", () => {
    expect(stripAssistantToolMarkup("Before\n" + block.split("</parameter>")[0])).toBe("Before\n");
    const example = "```xml\n" + block + "```";
    expect(stripAssistantToolMarkup(example)).toBe(example);
  });

  it("keeps adjacent events at the right point when one occurs inside hidden markup", () => {
    const event = { id: "event", toolName: "python", status: "completed" as const, ok: true, content: "Result" };
    const result = cleanAssistantTimeline("🙂\n" + block + "Reply", [
      { ...event, replyOffset: 10 }, { ...event, replyOffset: 3 + block.length },
    ]);
    expect(result.content).toBe("🙂\nReply");
    expect(result.events.map(item => item.replyOffset)).toEqual([2, 3]);
  });
});
