import { useId, useRef, useState, type ClipboardEventHandler, type KeyboardEvent, type ReactNode, type RefObject } from "react";
import type { TranslateFn } from "../types";
import { findAgentMentionQuery, formatAgentMention, insertAgentMention } from "../utils/agentMention";

interface Props {
  value: string;
  onChange: (value: string) => void;
  options: { name: string; description?: string }[];
  tr: TranslateFn;
  onKeyDown: (event: KeyboardEvent<HTMLTextAreaElement>) => void;
  onPaste?: ClipboardEventHandler<HTMLTextAreaElement>;
  inputRef?: RefObject<HTMLTextAreaElement>;
  placeholder: string;
  attachmentPreviews?: ReactNode;
  attachments?: ReactNode;
  actions: ReactNode;
}

export default function AgentMentionInput({
  value, onChange, options, tr, onKeyDown, onPaste, inputRef, placeholder, attachmentPreviews, attachments, actions,
}: Props): JSX.Element {
  const localRef = useRef<HTMLTextAreaElement>(null);
  const ref = inputRef || localRef;
  const listId = useId();
  const [caret, setCaret] = useState<number | null>(null);
  const [activeIndex, setActiveIndex] = useState(0);
  const [dismissed, setDismissed] = useState(false);
  const [openedWithButton, setOpenedWithButton] = useState(false);
  const query = caret === null ? null : findAgentMentionQuery(value, caret);
  const search = openedWithButton ? "" : query?.search.toLowerCase() || "";
  const suggestions = (query || openedWithButton) && !dismissed
    ? options.filter(({ name }) => name.toLowerCase().includes(search))
      .sort((a, b) => Number(b.name.toLowerCase().startsWith(search)) - Number(a.name.toLowerCase().startsWith(search)))
    : [];
  const index = Math.min(activeIndex, suggestions.length - 1);

  const select = (name: string): void => {
    const head = formatAgentMention(name);
    onChange(insertAgentMention(value, name, openedWithButton ? undefined : query || undefined));
    setOpenedWithButton(false);
    setDismissed(true);
    window.requestAnimationFrame(() => {
      ref.current?.focus();
      ref.current?.setSelectionRange(head.length, head.length);
      setCaret(head.length);
    });
  };

  return (
    <div className="chat-input-shell">
      {attachmentPreviews}
      <textarea
        ref={ref}
        rows={2}
        value={value}
        aria-label={tr("Message", "消息")}
        aria-autocomplete="list"
        aria-controls={suggestions.length ? listId : undefined}
        aria-activedescendant={index >= 0 ? `${listId}-${index}` : undefined}
        onPaste={onPaste}
        onFocus={(event) => setCaret(event.currentTarget.selectionStart)}
        onBlur={() => { setCaret(null); setOpenedWithButton(false); }}
        onSelect={(event) => setCaret(event.currentTarget.selectionStart)}
        onChange={(event) => {
          onChange(event.currentTarget.value);
          setCaret(event.currentTarget.selectionStart);
          setActiveIndex(0);
          setDismissed(false);
          setOpenedWithButton(false);
        }}
        onKeyDown={(event) => {
          if (suggestions.length && !event.nativeEvent.isComposing) {
            if (event.key === "ArrowDown" || event.key === "ArrowUp") {
              event.preventDefault();
              const next = (index + (event.key === "ArrowDown" ? 1 : suggestions.length - 1)) % suggestions.length;
              setActiveIndex(next);
              document.getElementById(`${listId}-${next}`)?.scrollIntoView({ block: "nearest" });
              return;
            }
            if ((event.key === "Enter" && !event.shiftKey) || event.key === "Tab") {
              event.preventDefault();
              select(suggestions[index].name);
              return;
            }
            if (event.key === "Escape") {
              event.preventDefault();
              setDismissed(true);
              return;
            }
          }
          onKeyDown(event);
        }}
        placeholder={placeholder}
      />
      <div className="chat-input-toolbar">
        <div className="chat-input-attachments">
          <button type="button" className="icon-button chat-agent-mention-trigger"
            title={tr("Mention an agent", "指定智能体")} aria-label={tr("Mention an agent", "指定智能体")}
            aria-haspopup="listbox" aria-expanded={suggestions.length > 0} disabled={!options.length}
            onPointerDown={(event) => event.preventDefault()}
            onClick={() => {
              ref.current?.focus();
              setOpenedWithButton(true);
              setActiveIndex(0);
              setDismissed(false);
            }}>
            <svg viewBox="0 0 24 24" aria-hidden="true">
              <circle cx="12" cy="12" r="3" />
              <path d="M15 9v4a2 2 0 0 0 4 0v-1a7 7 0 1 0-3 5.7" />
            </svg>
          </button>
          {attachments}
        </div>
        <div className="chat-input-actions">{actions}</div>
      </div>
      {suggestions.length > 0 && (
        <div className="chat-agent-mentions" id={listId} role="listbox" aria-label={tr("Choose an agent", "选择智能体")}>
          {suggestions.map(({ name, description }, optionIndex) => (
            <button type="button" role="option" id={`${listId}-${optionIndex}`} aria-selected={optionIndex === index}
              key={name} tabIndex={-1} onPointerDown={(event) => event.preventDefault()} onClick={() => select(name)}>
              <strong>@{name}</strong>
              {description && <span>{description}</span>}
            </button>
          ))}
        </div>
      )}
    </div>
  );
}
