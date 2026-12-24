import { describe, expect, it } from "vitest";
import type { AppResponseMessage, HistoryRecord } from "../src/webui/src/types";
import { shouldUseAssistantFallback, toUiMessages } from "../src/webui/src/pages/ChatPage";
import { appendReplyChunk, emptyReply, replyParts, type UiToolEvent } from "../src/webui/src/utils/replyTimeline";

const chunk = (data_type: string, content: string, agent_name = "loop"): AppResponseMessage => ({
  user_id: "user", session_id: "session", agent_name,
  chunk_message: { chunk_type: data_type === "text" ? "final_chunk" : "intermediate_chunk", data_type, content, time: "" },
});
const user = { type: "user_text", role: "user", text: "Start" };
const event = (data_type: string, text: string, reply_offset?: number): HistoryRecord => ({
  type: "intermediate_chunk", role: "event", data_type, text, extra: { reply_offset },
});
const final = (text: string, processEvents?: UiToolEvent[]): HistoryRecord => ({
  type: "final_result", role: "assistant", text, extra: { processEvents },
});
const sequence = (content: string, events?: UiToolEvent[]) => replyParts(content, events).flatMap(part =>
  "text" in part ? [part.text] : part.events.map(item => item.dataType === "tool_call" ? item.toolName : item.content));
const order = (records: HistoryRecord[]) => toUiMessages(records).map(m => sequence(m.content, m.toolEvents));
const stream = [
  chunk("reasoning_content", "one"), chunk("thinking", " two"),
  chunk("text", " 先"), chunk("text", "看🔎\n"),
  chunk("tool_call", "Executing tool: lookup"), chunk("tool_result", "Tool result:\nFound"),
  chunk("text", "**OK**"), chunk("reasoning_content", "check"), chunk("text", "done"),
];
const reply = stream.reduce(appendReplyChunk, emptyReply);
const expected = ["one two", " 先看🔎\n", "lookup", "Found", "**OK**", "check", "done"];

describe("ordered replies", () => {
  it("keeps long thought, tool argument and output tails for both streaming and history", () => {
    const long = "测试行\n".repeat(400) + "x".repeat(2000);
    const events = [
      chunk("reasoning_content", long + "thought-end"),
      chunk("tool_call", "Executing tool: example\nArguments:\n" + long + "argument-end"),
      chunk("tool_result", "Tool result:\n" + long + "result-end"),
    ];
    const streamed = events.reduce(appendReplyChunk, emptyReply);
    const records = events.map(({ chunk_message: part }) => event(part.data_type, String(part.content)));
    const restored = toUiMessages([user, ...records, final("done")]);
    for (const timeline of [streamed.events, restored[1].toolEvents!]) {
      expect(timeline[0].content).toBe(long + "thought-end");
      expect(timeline[1].args).toBe(long + "argument-end");
      expect(timeline[2].content).toBe(long + "result-end");
    }
  });

  it("preserves the visible prefix as new events arrive and keeps the full answer for copy/export", () => {
    const partial = stream.slice(0, 5).reduce(appendReplyChunk, emptyReply);
    expect(sequence(partial.content, partial.events)).toEqual(expected.slice(0, 3));
    expect(sequence(reply.content, reply.events)).toEqual(expected);
    expect(reply.content).toBe(" 先看🔎\n**OK**done");
    expect(reply.events.map(item => item.replyOffset)).toEqual([0, 5, 5, 11]);
    expect(appendReplyChunk(reply, chunk("text", "voice input", "asr"))).toBe(reply);
    expect(appendReplyChunk(reply, chunk("citations", "[]"))).toBe(reply);
  });

  it("merges thinking deltas only until visible text arrives", () => {
    const result = [chunk("thinking", "A"), chunk("text", "B"), chunk("thinking", "C")].reduce(appendReplyChunk, emptyReply);
    expect(sequence(result.content, result.events)).toEqual(["A", "B", "C"]);
    expect(order([user, final(result.content, result.events)])[1]).toEqual(["A", "B", "C"]);
  });

  it("matches sandbox history and interrupted snapshots even with emoji and leading whitespace", () => {
    const history = [user, event("reasoning_content", "one two", 0),
      event("tool_call", "Executing tool: lookup", 5), event("tool_result", "Tool result:\nFound", 5),
      event("reasoning_content", "check", 11), final(reply.content)];
    const snapshot = [user, final(reply.content, reply.events)];
    expect(order(history)[1]).toEqual(expected);
    expect(order(snapshot)[1]).toEqual(expected);
    expect(shouldUseAssistantFallback(history, snapshot)).toBe(false);
    const legacy = history.map(record => ({ ...record, extra: undefined }));
    expect(shouldUseAssistantFallback(legacy, snapshot)).toBe(true);
    expect(order(legacy)[1].at(-1)).toBe(reply.content);
  });

  it("restores local tool-call text exactly once when both structured and streamed events exist", () => {
    const call = { type: "assistant_tool_calls", role: "assistant", text: "Before", reasoning_content: "plan",
      tool_calls: [{ id: "c1", function: { name: "lookup" } }] };
    const result = { role: "tool", type: "tool_result", tool_call_id: "c1", text: "Found" };
    const records = [user, event("reasoning_content", "plan"), call, event("tool_call", "Executing tool: lookup"),
      event("tool_result", "Tool result:\nFound"), result, final("After")];
    expect(order(records)[1]).toEqual(["plan", "Before", "lookup", "Found", "After"]);
    expect(order([user, call, result, final("After")])[1]).toEqual(order(records)[1]);
    const suppressed = { ...call, extra: { suppress_reply: true } };
    expect(order([user, suppressed, result, final("After")])[1]).toEqual(["plan", "lookup", "Found", "After"]);
    const live = { ...call, source: "LiveAgent" };
    expect(order([user, live, result, final("After")])[1]).not.toContain("Before");
    expect(order([user, { ...live, extra: { suppress_reply: false } }, result, final("After")])[1]).toEqual(order(records)[1]);
    expect(order([user, call, result, user, final("Next")])).toEqual([["Start"], ["plan", "Before", "lookup", "Found"], ["Start"], ["Next"]]);
  });

  it("keeps multiple local replies between calls and keeps tool-free follow-ups separate", () => {
    const call = (name: string, text: string) => ({
      type: "assistant_tool_calls", role: "assistant", text, tool_calls: [{ id: name, function: { name } }],
    });
    const result = (name: string) => ({ type: "tool_result", role: "tool", tool_call_id: name, text: name + " result" });
    const history = [user, call("first", "A"), result("first"), call("second", "B"), result("second"),
      final("C"), user, final("D")];
    expect(order(history)).toEqual([["Start"], ["A", "first", "first result", "B", "second", "second result", "C"], ["Start"], ["D"]]);
  });

  it("does not move trailing events before the answer or drop text on malformed offsets", () => {
    expect(order([user, final("Before"), event("tool_result", "Found")])[1]).toEqual(["Before", "Found"]);
    expect(order([user, event("thinking", "A", 100), event("tool_result", "B", -1), final("ok")])[1]).toEqual(["ok", "A", "B"]);
  });
});
