import { useLayoutEffect, useRef, useState } from "react";
import { createRoot } from "react-dom/client";
import { normalizeMarkdownForRender, renderMarkdownToHtml } from "./utils/markdown";
import { copyChatText, readWebReply } from "./utils/webChat";
import "./embed.css";

const params = new URLSearchParams(location.hash.slice(1));
const token = params.get("token");
const en = params.get("lang") === "en";
const tr = (english: string, chinese: string) => en ? english : chinese;
const title = params.get("name") || tr("Chat", "在线对话");
document.title = title;
document.documentElement.lang = en ? "en" : "zh-CN";
// Keep the public capability in memory, out of requests, referrers and persistent storage.
history.replaceState(null, "", location.pathname);

type Turn = { question: string; answer: string };

function WebChat() {
  const [turns, setTurns] = useState<Turn[]>([]);
  const [draft, setDraft] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [copied, setCopied] = useState(-1);
  const conversation = useRef<string>();
  const active = useRef<AbortController>();
  const scroll = useRef<HTMLDivElement>(null);
  const input = useRef<HTMLTextAreaElement>(null);
  const follow = useRef(true);
  const expired = tr("This link is no longer available. Ask for a new link.", "链接已失效，请联系发布者获取新链接。");

  useLayoutEffect(() => {
    const el = scroll.current;
    if (el && follow.current) el.scrollTop = el.scrollHeight;
  }, [turns, busy, error]);

  function reset() {
    active.current?.abort();
    active.current = undefined;
    conversation.current = undefined;
    setTurns([]);
    setDraft("");
    setBusy(false);
    setError("");
    setCopied(-1);
    input.current?.focus();
  }

  async function send() {
    const question = draft.trim();
    if (!question || active.current || !token) return;
    const controller = new AbortController();
    active.current = controller;
    follow.current = true;
    setDraft("");
    setError("");
    setCopied(-1);
    setBusy(true);
    setTurns([...turns, { question, answer: "" }]);
    try {
      const response = await fetch("/api/chat/embed", {
        method: "POST", signal: controller.signal, credentials: "omit", redirect: "error",
        headers: { "Content-Type": "application/json", Authorization: "Bearer " + token },
        body: JSON.stringify({ message: question, conversation: conversation.current }),
      });
      if ([401, 404, 410].includes(response.status)) return setError(expired);
      if (response.status === 409) return setError(tr("Conversation expired. Start a new chat.", "会话已过期，请新建对话。"));
      if (response.status === 429) return setError(tr("Too many messages. Try again in a minute.", "发送太频繁，请稍后再试。"));
      if (!response.ok || !response.body) throw new Error("Chat unavailable");
      let answer = "";
      const next = await readWebReply(response.body, text => {
        if (controller.signal.aborted) return;
        answer += text;
        setTurns([...turns, { question, answer }]);
      });
      if (!controller.signal.aborted) conversation.current = next;
    } catch {
      if (!controller.signal.aborted) setError(tr("Could not finish the reply. Try again.", "回复未完成，请稍后重试。"));
    } finally {
      if (active.current === controller) {
        active.current = undefined;
        setBusy(false);
        input.current?.focus();
      }
    }
  }

  return <main>
    <header>
      <span className="badge">AI</span><h1>{title}</h1>
      <button onClick={reset}>＋ {tr("New chat", "新建对话")}</button>
    </header>
    <div className="messages" ref={scroll} onScroll={event => {
      const el = event.currentTarget;
      follow.current = el.scrollHeight - el.scrollTop - el.clientHeight < 64;
    }}>
      {!turns.length && <section className="empty">
        <svg aria-hidden="true" viewBox="0 0 24 24"><path d="M6 19H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2h-9l-5 3zM7 9h10M7 13h6"/></svg>
        <h2>{token ? tr("How can I help?", "有什么可以帮你？") : expired}</h2>
      </section>}
      {turns.map(({ question, answer }, index) => <section key={index} className="turn">
        <div className="question">{question}</div>
        {answer && <>
          <article dangerouslySetInnerHTML={{ __html: renderMarkdownToHtml(normalizeMarkdownForRender(answer)) }} />
          <button className="copy" onClick={() => void copyChatText(answer).then(() => setCopied(index),
            () => setError(tr("Select the message to copy it.", "请选中回复手动复制。")))}>
            {copied === index ? tr("Copied", "已复制") : tr("Copy", "复制")}
          </button>
        </>}
      </section>)}
      {busy && <div role="status">{tr("Replying…", "正在回复…")}</div>}
      {error && <div role="alert">{error}</div>}
    </div>
    <footer>
      <form onSubmit={event => { event.preventDefault(); void send(); }}>
        <textarea ref={input} disabled={!token} rows={2} maxLength={16000} value={draft}
          placeholder={tr("Message", "输入消息")} aria-label={tr("Message", "输入消息")}
          onChange={event => setDraft(event.target.value)} onKeyDown={event => {
            if (event.key === "Enter" && !event.shiftKey && !event.nativeEvent.isComposing) {
              event.preventDefault();
              void send();
            }
          }} />
        {busy ? <button className="send" type="button" onClick={() => active.current?.abort()}
          aria-label={tr("Stop", "停止")} title={tr("Stop", "停止")}>■</button>
          : <button className="send" type="submit" aria-label={tr("Send", "发送")} title={tr("Send", "发送")}
            disabled={!draft.trim() || !token}>↑</button>}
      </form>
    </footer>
  </main>;
}

createRoot(document.getElementById("root")!).render(<WebChat />);
