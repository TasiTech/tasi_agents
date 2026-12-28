export const AUTO_AGENT = "auto";

const leadingMention = /^\s*@("(?:[^"\\\r\n]|\\.)*"|[^\s@"]+)(?=\s|$)/u;

export function readAgentMention(draft: string, fallbackAgent = AUTO_AGENT): { agent: string; text: string; end: number } {
  const match = leadingMention.exec(draft);
  if (match) {
    try {
      const agent = match[1].startsWith('"') ? String(JSON.parse(match[1])) : match[1];
      if (agent) return { agent: agent.toLowerCase() === AUTO_AGENT ? AUTO_AGENT : agent,
        text: draft.slice(match[0].length).trim(), end: match[0].length };
    } catch { /* Leave unfinished quoting in the draft. */ }
  }
  return { agent: fallbackAgent, text: draft.trim(), end: 0 };
}

export function formatAgentMention(agent: string): string {
  return `@${/^[^\s@"]+$/u.test(agent) ? agent : JSON.stringify(agent)} `;
}

export function findAgentMentionQuery(draft: string, caret: number): { start: number; end: number; search: string } | null {
  const match = /(?:^|\s)(@(?:"([^"\r\n]*)"?|([^\s@"]*)))$/u.exec(draft.slice(0, caret));
  if (!match) return null;
  const start = caret - match[1].length;
  const rest = leadingMention.exec(draft.slice(start));
  return { start, end: rest ? start + rest[0].length : caret, search: match[2] ?? match[3] ?? "" };
}

export function insertAgentMention(draft: string, agent: string, query?: { start: number; end: number }): string {
  const previous = readAgentMention(draft).end;
  let body = draft.slice(previous);
  if (query) {
    const before = draft.slice(previous, query.start);
    const after = draft.slice(Math.max(previous, query.end));
    body = before + (/[^\S\r\n]$/u.test(before) ? after.replace(/^[^\S\r\n]/u, "") : after);
  }
  return formatAgentMention(agent) + body.trimStart();
}
