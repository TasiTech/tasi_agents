import { describe, expect, it } from "vitest";
import { readWebReply, webChatLinks } from "../src/utils/webChat";

describe("Web publication", () => {
  it("creates a standalone URL and safe iframe without putting credentials in the query", () => {
    const origin = "https://example.org:8501";
    const name = '客服 & "></iframe><script>';
    const { link, code } = webChatLinks(origin, name, "web_sample", "zh");
    const url = new URL(link);
    expect(url.origin + url.pathname).toBe(origin + "/embed.html");
    expect(url.search).toBe("");
    const fragment = new URLSearchParams(url.hash.slice(1));
    expect(fragment.get("name")).toBe(name);
    expect(fragment.get("token")).toBe("web_sample");
    expect(code).not.toContain("<script>");
    expect(code.replace(/&amp;/g, "&")).toContain('src="' + link + '"');
  });

  function stream(data: string) {
    return new ReadableStream<Uint8Array>({ start(controller) {
      for (const byte of new TextEncoder().encode(data)) controller.enqueue(Uint8Array.of(byte));
      controller.close();
    } });
  }

  it("handles chunk boundaries inside Chinese text, newlines and continuation ids", async () => {
    let text = "";
    const id = await readWebReply(stream('{"text":"你"}\n{"text":"好"}\n{"done":true,"conversation":"guest"}'), value => text += value);
    expect(id).toBe("guest");
    expect(text).toBe("你好");
  });

  it.each(['{"text":"partial"}\n', '{"error":"reply_failed"}\n'])("rejects interrupted replies", async data => {
    await expect(readWebReply(stream(data), () => {})).rejects.toThrow();
  });
});
