import { lazy, Suspense, useEffect, useMemo, useState } from "react";
import { Alert, Button, Empty, Modal, Spin } from "antd";
import type { ApiClient } from "../api/client";
import type { TranslateFn } from "../types";
import { codeLanguageForFile, filePreviewKind, type PreviewFile } from "../utils/filePreview";
import { renderMarkdownToHtml } from "../utils/markdown";
import OfficePreview from "./OfficePreview";

const CodeFilePreview = lazy(() => import("./CodeFilePreview"));
const ModelFilePreview = lazy(() => import("./ModelFilePreview"));

interface FilePreviewProps {
  api: ApiClient;
  userId: string;
  file: PreviewFile;
  tr: TranslateFn;
}

function htmlPreviewDocument(content: string): string {
  const template = document.createElement("template");
  template.innerHTML = content;
  // Templates keep parsed assets inert. The frame also blocks network access,
  // scripting and navigation from links, forms and redirects in the original.
  template.content.querySelectorAll("base, meta, script, iframe, frame, object, embed").forEach((element) => element.remove());
  template.content.querySelectorAll("a, area").forEach((element) => {
    const href = element.getAttribute("href");
    if (!href?.startsWith("#")) element.removeAttribute("href");
    element.removeAttribute("xlink:href");
    element.removeAttribute("ping");
  });
  return `<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
    <meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; img-src data:; font-src data:; base-uri 'none'; form-action 'none'">
    ${template.innerHTML}`;
}

function HtmlFilePreview({ filename, content, tr }: { filename: string; content: string; tr: TranslateFn }): JSX.Element {
  const [showSource, setShowSource] = useState(false);
  const source = useMemo(() => htmlPreviewDocument(content), [content]);
  return <div className="file-html-preview">
    <div className="file-preview-toolbar">
      <Button size="small" type={showSource ? "default" : "primary"} onClick={() => setShowSource(false)}>
        {tr("Preview", "预览")}
      </Button>
      <Button size="small" type={showSource ? "primary" : "default"} onClick={() => setShowSource(true)}>
        {tr("Source", "源码")}
      </Button>
    </div>
    {showSource ? <Suspense fallback={<Spin />}><CodeFilePreview language="xml" content={content} tr={tr} /></Suspense>
      : <iframe className="generated-preview-frame" sandbox="" referrerPolicy="no-referrer" srcDoc={source} title={filename} />}
  </div>;
}

export default function FilePreview({ file, api, userId, tr }: FilePreviewProps): JSX.Element {
  const { filename, path, docId } = file;
  const kind = filePreviewKind(filename);
  const [result, setResult] = useState<{ content: string; truncated: boolean }>();
  const [failed, setFailed] = useState(false);
  useEffect(() => {
    if (kind !== "text" && kind !== "code" && kind !== "html" && kind !== "markdown") return;
    const controller = new AbortController();
    void api.readFilePreview(userId, { path, docId }, controller.signal).then((preview) => {
      if (!controller.signal.aborted) setResult(preview);
    }).catch(() => {
      if (!controller.signal.aborted) setFailed(true);
    });
    return () => controller.abort();
  }, [api, path, docId, kind, userId]);
  if (kind === "office") return <OfficePreview file={file} api={api} userId={userId} tr={tr} />;
  if (kind === "model") return <Suspense fallback={<Spin />}>
    <ModelFilePreview file={file} api={api} userId={userId} tr={tr} />
  </Suspense>;
  if (failed) return <Alert showIcon type="error" message={tr("Preview unavailable. You can download the original file.", "暂时无法预览，可下载原文件。")} />;
  const url = api.fileRenderUrl(userId, { path, docId });
  if (kind === "image") return <div className="generated-preview-image">
    <img src={url} alt={filename} onError={() => setFailed(true)} />
  </div>;
  if (kind === "video") return <div className="generated-preview-image">
    <video src={url} aria-label={filename} controls playsInline preload="metadata" onError={() => setFailed(true)} />
  </div>;
  if (kind === "audio") return <div className="file-audio-preview">
    <audio src={url} aria-label={filename} controls preload="metadata" onError={() => setFailed(true)} />
  </div>;
  if (kind === "pdf") return <iframe className="generated-preview-frame" src={url + "#view=Fit&pagemode=none"} title={filename} />;
  if (!kind) return <Empty image={Empty.PRESENTED_IMAGE_SIMPLE} description={tr("Download this file to open it.", "请下载文件后打开。")} />;
  if (!result) return <Spin />;
  return <>
    {result.truncated && <Alert showIcon type="info" message={tr("Showing the first 512 KB. Download to view the full file.", "当前预览前 512 KB，下载可查看完整文件。")} />}
    {kind === "code" ? <Suspense fallback={<Spin />}>
      <CodeFilePreview content={result.content} language={codeLanguageForFile(filename) || "plaintext"} tr={tr} />
    </Suspense> : kind === "markdown" ? (
      <div className="file-markdown-preview markdown-content" dangerouslySetInnerHTML={{ __html: renderMarkdownToHtml(result.content) }} />
    ) : kind === "html" ? (
      <HtmlFilePreview filename={filename} content={result.content} tr={tr} />
    ) : <pre className="generated-file-text">{result.content}</pre>}
  </>;
}

export function FilePreviewDialog({ api, userId, file, tr, onClose }: Omit<FilePreviewProps, "file"> & {
  file?: PreviewFile; onClose: () => void;
}): JSX.Element {
  return <Modal open={Boolean(file)} destroyOnHidden title={file?.filename} width="min(1120px, 96vw)"
    onCancel={onClose}
    footer={file ? <a className="document-action-button" href={api.fileDownloadUrl(userId, file)} download={file.filename}>
      {tr("Download original", "下载原文件")}
    </a> : null}>
    {file && <div className="file-preview-dialog-content">
      <FilePreview key={JSON.stringify([userId, file.path, file.docId])} api={api} userId={userId} file={file} tr={tr} />
    </div>}
  </Modal>;
}
