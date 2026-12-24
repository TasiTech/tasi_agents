export function webChatLinks(origin: string, name: string, token: string, lang: string) {
  const url = new URL("/embed.html", origin);
  url.hash = new URLSearchParams({ name, lang, token }).toString();
  const link = url.toString();
  const code = `<iframe
  src="${link.replace(/&/g, "&amp;")}"
  title="${lang === "zh" ? "在线对话" : "Chat"}"
  width="100%" height="640"
  style="border:0;border-radius:12px"
  referrerpolicy="no-referrer">
</iframe>`;
  return { link, code };
}

export async function copyChatText(text: string) {
  try {
    await navigator.clipboard.writeText(text);
  } catch {
    const field = document.createElement("textarea");
    field.value = text;
    field.style.cssText = "position:fixed;left:-9999px;top:0";
    document.body.append(field);
    try {
      field.select();
      if (!document.execCommand("copy")) throw new Error("Copy unavailable");
    } finally {
      field.remove();
    }
  }
}

export async function readWebReply(body: ReadableStream<Uint8Array>, onText: (value: string) => void) {
  const reader = body.getReader();
  const decoder = new TextDecoder();
  let pending = "";
  try {
    while (true) {
      const { done, value } = await reader.read();
      const lines = (pending + decoder.decode(value, { stream: !done })).split("\n");
      pending = done ? "" : lines.pop()!;
      for (const line of lines) {
        if (!line.trim()) continue;
        const event = JSON.parse(line);
        if (event.error) throw new Error("Reply failed");
        if (typeof event.text === "string") onText(event.text);
        if (event.done && typeof event.conversation === "string") return event.conversation;
      }
      if (done) throw new Error("Incomplete reply");
    }
  } finally {
    reader.releaseLock();
  }
}
