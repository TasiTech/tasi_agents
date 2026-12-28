import { useEffect, useRef, useState } from "react";
import { Alert, Spin } from "antd";
import type { OfficePreviewConfig } from "../api/client";
import type { TranslateFn } from "../types";

interface DocsEditor {
  destroyEditor(): void;
}

interface DocsApi {
  DocEditor: new (placeholderId: string, config: Record<string, unknown>) => DocsEditor;
}

const scripts = new Map<string, Promise<DocsApi>>();
let placeholderSequence = 0;

async function loadDocsApi(scriptUrl: string): Promise<DocsApi> {
  const url = new URL(scriptUrl);
  if (!["http:", "https:"].includes(url.protocol) || url.username || url.password) {
    throw new Error("Invalid ONLYOFFICE script URL");
  }
  const existing = scripts.get(url.href);
  if (existing) return existing;

  const load = new Promise<DocsApi>((resolve, reject) => {
    const script = document.createElement("script");
    script.src = url.href;
    script.async = true;
    script.referrerPolicy = "no-referrer";
    const failed = () => {
      window.clearTimeout(timeout);
      script.remove();
      reject(new Error("ONLYOFFICE script failed to load"));
    };
    const timeout = window.setTimeout(failed, 20000);
    script.onerror = failed;
    script.onload = () => {
      const api = (window as Window & { DocsAPI?: DocsApi }).DocsAPI;
      if (!api || typeof api.DocEditor !== "function") {
        failed();
        return;
      }
      window.clearTimeout(timeout);
      resolve(api);
    };
    document.head.append(script);
  }).catch((error) => {
    scripts.delete(url.href);
    throw error;
  });
  scripts.set(url.href, load);
  return load;
}

export default function OnlyOfficePreview({ preview, filename, tr, onRetry }: {
  preview: Extract<OfficePreviewConfig, { provider: "onlyoffice" }>;
  filename: string;
  tr: TranslateFn;
  onRetry: () => void;
}): JSX.Element {
  const host = useRef<HTMLDivElement>(null);
  const [state, setState] = useState<"loading" | "ready" | "failed">("loading");

  useEffect(() => {
    const container = host.current;
    if (!container) return;
    let closed = false;
    let failed = false;
    let editor: DocsEditor | undefined;
    setState("loading");
    const fail = () => {
      window.clearTimeout(timeout);
      if (!closed && !failed) {
        failed = true;
        setState("failed");
      }
    };
    const timeout = window.setTimeout(fail, 90000);
    void loadDocsApi(preview.script_url).then(({ DocEditor }) => {
      if (closed || failed) return;
      const placeholder = document.createElement("div");
      placeholder.id = `tasi-office-viewer-${++placeholderSequence}`;
      container.replaceChildren(placeholder);
      editor = new DocEditor(placeholder.id, {
        ...preview.config,
        events: {
          onDocumentReady: () => {
            window.clearTimeout(timeout);
            if (!closed && !failed) setState("ready");
          },
          onError: fail,
        },
      });
    }).catch(fail);
    return () => {
      closed = true;
      window.clearTimeout(timeout);
      editor?.destroyEditor();
      container.replaceChildren();
    };
  }, [preview]);

  return <div className="office-preview">
    <div ref={host} className="office-preview-host" aria-label={filename} hidden={state === "failed"} />
    {state === "loading" && <div className="office-preview-progress"><Spin /></div>}
    {state === "failed" && <Alert type="error" showIcon message={tr(
      "Original-layout preview is temporarily unavailable.", "原版式预览暂不可用。",
    )} action={<button type="button" onClick={onRetry}>{tr("Retry", "重试")}</button>} />}
  </div>;
}
