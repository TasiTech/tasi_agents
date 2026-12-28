import { useEffect, useState } from "react";
import type { TranslateFn } from "../types";

export interface ComposerAttachment {
  id: string;
  file: File;
  kind: "image" | "document";
  docId?: string;
}

function AttachmentThumbnail({ file }: { file: File }): JSX.Element | null {
  const [url, setUrl] = useState("");
  useEffect(() => {
    const localUrl = URL.createObjectURL(file);
    setUrl(localUrl);
    return () => URL.revokeObjectURL(localUrl);
  }, [file]);
  return url ? <img className="chat-draft-thumbnail" src={url} alt="" /> : null;
}

export default function ChatComposerAttachments({ items, onRemove, disabled, tr }: {
  items: ComposerAttachment[];
  onRemove: (id: string) => void;
  disabled?: boolean;
  tr: TranslateFn;
}): JSX.Element | null {
  if (!items.length) return null;
  return (
    <ul className="chat-draft-attachments" aria-label={tr("Pending attachments", "待发送附件")}>
      {items.map(({ id, file, kind }) => (
        <li className={`chat-draft-attachment ${kind}`} key={id} title={file.name}>
          {kind === "image" ? <AttachmentThumbnail file={file} /> : (
            <svg viewBox="0 0 24 24" className="chat-draft-document-icon" aria-hidden="true">
              <path d="M7 3h7l4 4v14H6V3h1Zm7 0v5h4M9 12h6m-6 4h6" />
            </svg>
          )}
          <span className="chat-draft-filename">{file.name}</span>
          <button
            type="button"
            className="chat-draft-remove"
            disabled={disabled}
            onClick={() => onRemove(id)}
            title={tr("Remove attachment", "移除附件")}
            aria-label={`${tr("Remove attachment", "移除附件")} ${file.name}`}
          >
            <svg viewBox="0 0 16 16" aria-hidden="true"><path d="m4 4 8 8m0-8-8 8" /></svg>
          </button>
        </li>
      ))}
    </ul>
  );
}
