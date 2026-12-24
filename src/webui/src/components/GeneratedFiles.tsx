import { useEffect, useRef, useState } from "react";
import { Alert, Button, Drawer, Empty, Spin } from "antd";
import { CloseOutlined, CompressOutlined, DownloadOutlined, ExpandOutlined, EyeOutlined, FileOutlined } from "@ant-design/icons";
import type { ApiClient } from "../api/client";
import type { TranslateFn } from "../types";
import { buildFileUrl } from "../utils/artifacts";
import { generatedFile, generatedPreviewKind, type GeneratedFile } from "../utils/generatedFiles";

interface FileActions {
  baseUrl: string;
  userId: string;
  tr: TranslateFn;
}

export function GeneratedFileCards({ files, onPreview, baseUrl, userId, tr }: FileActions & {
  files: GeneratedFile[];
  onPreview: (file: GeneratedFile) => void;
}): JSX.Element | null {
  if (!files.length) return null;
  return <ul className="generated-file-list" aria-label={tr("Generated files", "生成文件")}>
    {files.map((file) => {
      const type = file.filename.includes(".") ? file.filename.split(".").pop()?.toUpperCase() : "";
      const size = typeof file.size === "number" ? (file.size < 1024
        ? `${file.size} B` : file.size < 1024 ** 2 ? `${(file.size / 1024).toFixed(1)} KB` : `${(file.size / 1024 ** 2).toFixed(1)} MB`) : "";
      return <li key={file.path} className="generated-file-card">
        <span className="generated-file-icon" aria-hidden><FileOutlined /></span>
        <div className="generated-file-name">
          <strong title={file.filename}>{file.filename}</strong>
          {(type || size) && <small>{[type, size].filter(Boolean).join(" · ")}</small>}
        </div>
        <div className="generated-file-actions">
          {generatedPreviewKind(file.filename) &&
            <Button size="small" icon={<EyeOutlined />} aria-label={`${tr("Preview", "预览")} ${file.filename}`}
              onClick={() => onPreview(file)}>{tr("Preview", "预览")}</Button>}
          <Button size="small" icon={<DownloadOutlined />} download={file.filename}
            aria-label={`${tr("Download", "下载")} ${file.filename}`}
            href={buildFileUrl(baseUrl, userId, "download", { path: file.path })}>{tr("Download", "下载")}</Button>
        </div>
      </li>;
    })}
  </ul>;
}

const OFFICE_CSP = "<meta http-equiv=\"Content-Security-Policy\" content=\"default-src 'none'; style-src 'unsafe-inline'; img-src data:; base-uri 'none'; form-action 'none'\">";

function FilePreview({ file, api, userId, tr }: { file: GeneratedFile; api: ApiClient; userId: string; tr: TranslateFn }): JSX.Element {
  const kind = generatedPreviewKind(file.filename);
  const [result, setResult] = useState<
    { kind: "pdf"; url: string } | { kind: "html" | "text"; content: string; truncated: boolean }
  >();
  const [failed, setFailed] = useState(false);
  useEffect(() => {
    if (kind !== "text" && kind !== "office") return;
    const controller = new AbortController();
    let pdfUrl: string | undefined;
    void api.readFilePreview(userId, file.path, kind === "office", controller.signal).then((preview) => {
      if (controller.signal.aborted) return;
      if (preview.kind === "pdf") {
        pdfUrl = URL.createObjectURL(preview.blob);
        setResult({ kind: "pdf", url: pdfUrl });
      } else {
        setResult(preview);
      }
    }).catch(() => {
      if (!controller.signal.aborted) setFailed(true);
    });
    return () => {
      controller.abort();
      if (pdfUrl) URL.revokeObjectURL(pdfUrl);
    };
  }, [api, file.path, kind, userId]);
  if (failed) return <Alert showIcon type="error" message={tr("Preview unavailable. You can download the original file.", "暂时无法预览，可下载原文件。")} />;
  const url = api.fileRenderUrl(userId, { path: file.path });
  if (kind === "image") return <div className="generated-preview-image">
    <img src={url} alt={file.filename} onError={() => setFailed(true)} />
  </div>;
  if (kind === "video") return <div className="generated-preview-image">
    <video src={url} aria-label={file.filename} controls playsInline preload="metadata" onError={() => setFailed(true)} />
  </div>;
  if (kind === "pdf") return <iframe className="generated-preview-frame" src={url + "#view=Fit&pagemode=none"} title={file.filename} />;
  if (!kind) return <Empty image={Empty.PRESENTED_IMAGE_SIMPLE} description={tr("Download this file to open it.", "请下载文件后打开。")} />;
  if (!result) return <Spin />;
  if (result.kind === "pdf") return <iframe className="generated-preview-frame" src={result.url + "#view=Fit&pagemode=none"} title={file.filename} />;
  if (result.kind === "html") {
    const isolatedHtml = result.content.replace(/<head>/i, "$&" + OFFICE_CSP);
    return <>
      <span className="generated-preview-mode">{tr("Content preview", "内容预览")}</span>
      <iframe className="generated-preview-frame" sandbox="" srcDoc={isolatedHtml} title={file.filename} />
    </>;
  }
  return <>
    {result.truncated && <Alert showIcon type="info" message={tr("Showing the first 512 KB. Download to view the full file.", "当前预览前 512 KB，下载可查看完整文件。")} />}
    <pre className="generated-file-text">{result.content}</pre>
  </>;
}

export default function GeneratedFilesDrawer({ open, api, userId, sessionId, file, onSelect, onClose, refreshKey, tr }: {
  open: boolean;
  api: ApiClient;
  userId: string;
  sessionId: string;
  file?: GeneratedFile;
  onSelect: (file?: GeneratedFile) => void;
  onClose: () => void;
  refreshKey: string;
  tr: TranslateFn;
}): JSX.Element {
  const [files, setFiles] = useState<GeneratedFile[]>();
  const [error, setError] = useState(false);
  const [viewport, setViewport] = useState(() => window.innerWidth);
  const [preferredWidth, setPreferredWidth] = useState<number>();
  const [expanded, setExpanded] = useState(false);
  const drag = useRef<{ x: number; width: number }>();
  const narrow = viewport <= 640;
  const minWidth = Math.min(440, viewport);
  const clamp = (width: number) => Math.max(minWidth, Math.min(viewport, width));
  const width = expanded || narrow ? viewport : clamp(preferredWidth ?? Math.min(880, viewport * 0.72));
  const resize = (width: number) => {
    setExpanded(false);
    setPreferredWidth(clamp(width));
  };

  useEffect(() => {
    const update = () => setViewport(window.innerWidth);
    window.addEventListener("resize", update);
    return () => window.removeEventListener("resize", update);
  }, []);

  const showingList = !file;
  useEffect(() => {
    if (!open || !showingList) return;
    const controller = new AbortController();
    setError(false);
    void api.sandboxArtifacts(sessionId, controller.signal).then(({ artifacts }) => {
      if (controller.signal.aborted) return;
      setFiles(artifacts.slice().reverse().flatMap((item) => {
        const entry = generatedFile(item.path, item.filename, item.size_bytes);
        return entry ? [entry] : [];
      }));
    }).catch(() => {
      if (!controller.signal.aborted) setError(true);
    });
    return () => controller.abort();
  }, [api, open, refreshKey, sessionId, showingList]);

  return <Drawer open={open} destroyOnHidden closable={false} keyboard maskClosable onClose={onClose}
    title={<span className="generated-drawer-filename">{file?.filename || tr("Generated files", "生成文件")}</span>}
    width={width}
    rootClassName="generated-files-drawer"
    styles={{ body: file ? { padding: 12, overflow: "hidden" } : { padding: 16 } }}
    drawerRender={(panel) => <>
      {!narrow && <div className="generated-drawer-resizer" role="separator" aria-orientation="vertical" tabIndex={0}
        aria-label={tr("Resize file preview", "调整预览宽度")} aria-valuemin={minWidth} aria-valuemax={viewport} aria-valuenow={Math.round(width)}
        onPointerDown={(event) => {
          if (event.button !== 0) return;
          event.preventDefault();
          event.currentTarget.setPointerCapture(event.pointerId);
          drag.current = { x: event.clientX, width };
        }}
        onPointerMove={(event) => {
          if (drag.current && event.currentTarget.hasPointerCapture(event.pointerId)) {
            resize(drag.current.width + drag.current.x - event.clientX);
          }
        }}
        onLostPointerCapture={() => { drag.current = undefined; }}
        onKeyDown={(event) => {
          if (event.key !== "ArrowLeft" && event.key !== "ArrowRight") return;
          event.preventDefault();
          resize(width + (event.key === "ArrowLeft" ? 32 : -32));
        }} />}
      {panel}
    </>}
    extra={<div className="generated-file-actions">
      {!narrow && <Button size="small" icon={expanded ? <CompressOutlined /> : <ExpandOutlined />}
        onClick={() => setExpanded((value) => !value)}>{expanded ? tr("Restore", "还原") : tr("Expand", "放大")}</Button>}
      {file && <Button size="small" icon={<DownloadOutlined />} download={file.filename}
        href={api.fileDownloadUrl(userId, { path: file.path })}>{tr("Download original", "下载原文件")}</Button>}
      <Button htmlType="button" size="small" icon={<CloseOutlined />} onClick={onClose}>{tr("Close", "关闭")}</Button>
    </div>}>
    {open && (file ? <div className="generated-file-preview">
      <Button className="generated-preview-back" type="link" onClick={() => onSelect()}>{tr("All files in this conversation", "查看当前会话的全部文件")}</Button>
      <div className="generated-preview-viewport">
        <FilePreview key={file.path} file={file} api={api} userId={userId} tr={tr} />
      </div>
    </div> : error ? <Alert showIcon type="error" message={tr("Could not load generated files.", "无法加载生成文件。")} />
      : !files ? <Spin />
      : !files.length ? <Empty image={Empty.PRESENTED_IMAGE_SIMPLE} description={tr("No files generated in this conversation.", "当前会话还没有生成文件。")} />
      : <GeneratedFileCards files={files} baseUrl={api.baseUrl} userId={userId} tr={tr} onPreview={onSelect} />)}
  </Drawer>;
}
