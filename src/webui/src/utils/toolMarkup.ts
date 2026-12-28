// Older assistant messages can contain a tool invocation serialized as prose.
// Leave fenced examples and inline code alone.
import type { UiToolEvent } from "./replyTimeline";

const protocol = /(?<literal>^[ \t]{0,3}(?<fence>`{3,}|~{3,})[^\n]*\n[\s\S]*?(?:^[ \t]{0,3}\k<fence>[ \t]*(?=\n|$)|(?![\s\S]))|`+[^\n`]*`+)|^[ \t]*<attempt_timeout>\s*\d{1,6}\s*<\/attempt_timeout\s*>[ \t]*(?:\r?\n)?|^[ \t]*<invoke\s+name\s*=\s*["'][^'"\s<>]+["']\s*>[\s\S]*?(?:<\/parameter\s*>\s*<\/invoke\s*>|^[ \t]*<\/invoke\s*>|(?![\s\S]))[ \t]*(?:\r?\n)?/gm;

export function stripAssistantToolMarkup(text: string, onRemove?: (index: number, value: string) => void): string {
  if (!/<(?:invoke|attempt_timeout)\b/.test(text)) return text;
  return text.replace(protocol, (match, literal: string | undefined, _fence: string | undefined, index: number) => {
    if (literal) return match;
    onRemove?.(index, match);
    return "";
  });
}

export function cleanAssistantTimeline(content: string, events: UiToolEvent[]) {
  const removed: Array<{ start: number; length: number }> = [];
  const cleaned = stripAssistantToolMarkup(content, (index, value) => {
    removed.push({ start: Array.from(content.slice(0, index)).length, length: Array.from(value).length });
  });
  if (!removed.length) return { content, events };
  return {
    content: cleaned,
    events: events.map(event => {
      const offset = event.replyOffset;
      if (offset === undefined) return event;
      const hidden = removed.reduce((count, { start, length }) => count + Math.min(length, Math.max(0, offset - start)), 0);
      return { ...event, replyOffset: offset - hidden };
    }),
  };
}
