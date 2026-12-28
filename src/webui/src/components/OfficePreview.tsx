import { useEffect, useRef, useState } from "react";
import { Alert, Spin } from "antd";
import type { ApiClient, OfficePreviewConfig } from "../api/client";
import type { TranslateFn } from "../types";
import { fileExtension, type PreviewFile } from "../utils/filePreview";
import OnlyOfficePreview from "./OnlyOfficePreview";

const scripts = {
  docx: () => import("../office/docx.ts?office-script"),
  pptx: () => import("../office/pptx.ts?office-script"),
  xlsx: () => import("../office/xlsx.ts?office-script"),
};

function frameDocument(script: string): string {
  const nonce = Array.from(window.crypto.getRandomValues(new Uint8Array(16)), (byte) => byte.toString(16).padStart(2, "0")).join("");
  return `<!doctype html><html><head><meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta http-equiv="Content-Security-Policy"
    content="default-src 'none'; script-src 'nonce-${nonce}'; style-src 'unsafe-inline'; img-src blob: data:; font-src blob: data:; media-src blob: data:; base-uri 'none'; form-action 'none'">
  <style>
    html, body { margin: 0; background: #eef1f3; color: #24313a; font-family: system-ui, sans-serif; }
    #office-document { min-width: 0; }
    .office-toolbar { display: flex; align-items: center; justify-content: center; gap: 12px; padding: 8px; white-space: nowrap; }
    .office-toolbar button { background: #fff; color: inherit; border: 1px solid #cbd4d9; border-radius: 5px; padding: 4px 8px; cursor: pointer; font: inherit; }
    .office-toolbar button:disabled { opacity: .5; cursor: default; }
    .office-toolbar button[aria-pressed="true"] { border-color: #167461; color: #126151; font-weight: 600; }
    .office-slide { overflow: hidden; }
    .office-slide > div { transform-origin: top left; }
    .office-sheet-tabs { position: sticky; top: 0; justify-content: flex-start; overflow-x: auto; background: #eef1f3; }
    .office-sheet-grid { overflow: auto; padding: 0 8px 8px; }
    .office-sheet { table-layout: fixed; border-collapse: collapse; width: max-content; background: #fff; color: #172129; font: 11pt Calibri, Arial, sans-serif; }
    .office-sheet td { padding: 0 3px; border: 1px solid #d9dfe3; overflow: hidden; white-space: nowrap; vertical-align: bottom; }
  </style></head><body><main id="office-document"></main>
  <script nonce="${nonce}">${script.replace(/<\/script/gi, "<\\/script")}</script></body></html>`;
}

interface OfficePreviewProps {
  api: ApiClient; userId: string; file: PreviewFile; tr: TranslateFn;
}

function BrowserOfficePreview({ api, userId, file, tr }: OfficePreviewProps): JSX.Element {
  const { filename, path, docId } = file;
  const extension = fileExtension(filename);
  const format = extension === "docx" || extension === "pptx" || extension === "xlsx" ? extension : undefined;
  const frame = useRef<HTMLIFrameElement>(null);
  const payload = useRef<ArrayBuffer>();
  const [source, setSource] = useState("");
  const [state, setState] = useState<"loading" | "ready" | "failed">("loading");

  useEffect(() => {
    if (!format) return;
    const controller = new AbortController();
    setSource("");
    setState("loading");
    const onMessage = (event: MessageEvent) => {
      if (event.source !== frame.current?.contentWindow || event.origin !== "null") return;
      if (event.data?.type === "office-ready") setState("ready");
      if (event.data?.type === "office-error") setState("failed");
    };
    window.addEventListener("message", onMessage);
    void Promise.all([scripts[format](), api.readOfficeFile(userId, { path, docId }, controller.signal)])
      .then(([module, bytes]) => {
        if (controller.signal.aborted) return;
        payload.current = bytes;
        setSource(frameDocument(module.default));
      })
      .catch(() => { if (!controller.signal.aborted) setState("failed"); });
    return () => {
      window.removeEventListener("message", onMessage);
      controller.abort();
      payload.current = undefined;
    };
  }, [api, userId, path, docId, format]);

  if (!format || state === "failed") {
    return <Alert showIcon type="error" message={tr("Preview unavailable. Download the original file to open it.", "暂时无法预览，请下载原文件打开。")} />;
  }
  return <div className="office-preview">
    {state === "loading" && <div className="office-preview-progress"><Spin /></div>}
    {source && <iframe ref={frame} srcDoc={source} title={filename} sandbox="allow-scripts" referrerPolicy="no-referrer"
      onLoad={() => {
        const bytes = payload.current;
        if (bytes && frame.current?.contentWindow) {
          payload.current = undefined;
          frame.current.contentWindow.postMessage({ type: "office-file", file: bytes, language: tr("en", "zh") }, "*", [bytes]);
        }
      }} />}
  </div>;
}

function OfficeLayoutPreview({ api, userId, file, tr }: OfficePreviewProps): JSX.Element {
  const { filename, path, docId } = file;
  const [url, setUrl] = useState("");
  const [failed, setFailed] = useState(false);
  const [basic, setBasic] = useState(false);
  useEffect(() => {
    const controller = new AbortController();
    let objectUrl: string | undefined;
    setUrl("");
    setFailed(false);
    setBasic(false);
    void Promise.resolve().then(() => {
      controller.signal.throwIfAborted();
      return api.readOfficeLayout(userId, { path, docId }, controller.signal);
    }).then(pdf => {
      if (controller.signal.aborted) return;
      objectUrl = URL.createObjectURL(pdf);
      setUrl(objectUrl);
    }).catch(() => {
      if (!controller.signal.aborted) setFailed(true);
    });
    return () => {
      controller.abort();
      if (objectUrl) URL.revokeObjectURL(objectUrl);
    };
  }, [api, userId, path, docId]);

  if (basic) return <div className="office-preview-basic">
    <span className="file-preview-toolbar">{tr("Basic preview", "简易预览")}</span>
    <BrowserOfficePreview api={api} userId={userId} file={file} tr={tr} />
  </div>;
  if (failed) return <Alert type="info" showIcon
    message={tr("Original-layout preview and the layout snapshot are unavailable.", "原版式预览和版式快照暂不可用。")}
    action={<button type="button" onClick={() => setBasic(true)}>{tr("Open basic preview", "查看简易预览")}</button>} />;
  return <div className="office-preview-basic">
    <span className="file-preview-toolbar">{tr("Layout snapshot", "版式快照")}</span>
    <div className="office-preview">
      {url ? <iframe src={url + "#view=Fit&pagemode=none"} title={filename} referrerPolicy="no-referrer" />
        : <div className="office-preview-progress"><Spin /></div>}
    </div>
  </div>;
}

export default function OfficePreview({ api, userId, file, tr }: OfficePreviewProps): JSX.Element {
  const { filename, path, docId } = file;
  const language = tr("en", "zh-CN");
  const [preview, setPreview] = useState<OfficePreviewConfig>();
  const [failed, setFailed] = useState(false);
  const [attempt, setAttempt] = useState(0);

  useEffect(() => {
    const controller = new AbortController();
    setPreview(undefined);
    setFailed(false);
    void api.officePreviewConfig(userId, { path, docId }, language, controller.signal).then((config) => {
      if (!controller.signal.aborted) setPreview(config);
    }).catch(() => {
      if (!controller.signal.aborted) setFailed(true);
    });
    return () => controller.abort();
  }, [api, userId, path, docId, language, attempt]);

  const retry = () => setAttempt(current => current + 1);
  if (failed) return <Alert type="error" showIcon message={tr("Original-layout preview is temporarily unavailable.", "原版式预览暂不可用。")}
    action={<button type="button" onClick={retry}>{tr("Retry", "重试")}</button>} />;
  if (!preview) return <div className="office-preview"><div className="office-preview-progress"><Spin /></div></div>;
  if (preview.provider === "onlyoffice") {
    return <OnlyOfficePreview preview={preview} filename={filename} tr={tr} onRetry={retry} />;
  }
  return <OfficeLayoutPreview api={api} userId={userId} file={file} tr={tr} />;
}
