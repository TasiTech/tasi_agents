import { useCallback, useEffect, useMemo, useState } from "react";
import { ApiClient } from "../api/client";
import ListPagination, { useListPagination } from "../components/ListPagination";
import type { TranslateFn } from "../types";

interface DocumentsPageProps {
  api: ApiClient;
  userId: string;
  tr: TranslateFn;
}

interface DocRow {
  docId: string;
  docName: string;
  docType: string;
  docStoreMode: string;
  docVersion: string;
}

const SUPPORTED_UPLOAD_ACCEPT = [
  ".pdf",
  ".md",
  ".markdown",
  ".txt",
  ".json",
  ".html",
  ".htm",
  ".docx",
  ".xlsx",
  ".pptx",
  ".doc",
  ".xls",
  ".ppt",
  ".png",
  ".jpg",
  ".jpeg",
  ".webp",
  ".gif",
  ".bmp",
  ".tif",
  ".tiff",
].join(",");

function isRenderable(name: string): boolean {
  const lower = name.toLowerCase();
  return [
    ".html",
    ".htm",
    ".pdf",
    ".md",
    ".markdown",
    ".txt",
    ".json",
    ".svg",
    ".png",
    ".jpg",
    ".jpeg",
    ".gif",
    ".webp",
    ".docx",
    ".xlsx",
    ".pptx",
  ].some((suffix) => lower.endsWith(suffix));
}

export default function DocumentsPage({ api, userId, tr }: DocumentsPageProps): JSX.Element {
  const [docs, setDocs] = useState<DocRow[]>([]);
  const [uploadFiles, setUploadFiles] = useState<File[]>([]);
  const [uploadDocVersion, setUploadDocVersion] = useState("");
  const [selectedDocIds, setSelectedDocIds] = useState<Set<string>>(new Set());
  const [isDeletingSelected, setIsDeletingSelected] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const pagination = useListPagination(docs, userId);

  const refresh = useCallback(async () => {
    setError("");
    try {
      const docResp = await api.listDocs(userId);
      const rows: DocRow[] = Object.entries(docResp.doc_infos || {}).map(([docId, info]) => ({
        docId,
        docName: String((info as Record<string, unknown>).doc_name || docId),
        docType: String((info as Record<string, unknown>).doc_type || "document"),
        docStoreMode: String((info as Record<string, unknown>).doc_store_mode || ""),
        docVersion: String((info as Record<string, unknown>).doc_version || ""),
      }));
      setDocs(rows);
    } catch (e) {
      setError(String(e));
      setDocs([]);
    }
  }, [api, userId]);

  useEffect(() => {
    void refresh();
  }, [refresh]);

  useEffect(() => {
    setSelectedDocIds((prev) => {
      const validIds = new Set(docs.map((doc) => doc.docId));
      const next = new Set([...prev].filter((docId) => validIds.has(docId)));
      return next.size === prev.size ? prev : next;
    });
  }, [docs]);

  const totalInfo = useMemo(() => tr(`Documents ${docs.length}`, `文档 ${docs.length} 个`), [docs.length, tr]);
  const selectedCount = selectedDocIds.size;
  const allVisibleSelected = pagination.items.length > 0 && pagination.items.every((doc) => selectedDocIds.has(doc.docId));
  const uploadInfo = useMemo(() => {
    if (!uploadFiles.length) {
      return tr("No files selected", "未选择文件");
    }
    return tr(`${uploadFiles.length} files selected`, `已选择 ${uploadFiles.length} 个文件`);
  }, [tr, uploadFiles.length]);

  const upload = async (): Promise<void> => {
    if (!uploadFiles.length) {
      return;
    }
    setError("");
    setNotice("");
    try {
      const result = await api.uploadDocs(userId, uploadFiles, uploadDocVersion);
      if (result.result_code !== 0) {
        throw new Error(result.result_message || "上传失败");
      }
      setUploadFiles([]);
      setUploadDocVersion("");
      await refresh();
    } catch (e) {
      setError(String(e));
    }
  };

  const toggleDocSelection = (docId: string, checked: boolean): void => {
    setSelectedDocIds((prev) => {
      const next = new Set(prev);
      if (checked) {
        next.add(docId);
      } else {
        next.delete(docId);
      }
      return next;
    });
  };

  const toggleAllDocs = (checked: boolean): void => {
    setSelectedDocIds((previous) => {
      const next = new Set(previous);
      pagination.items.forEach((doc) => checked ? next.add(doc.docId) : next.delete(doc.docId));
      return next;
    });
  };

  const removeDoc = async (docId: string): Promise<void> => {
    setError("");
    setNotice("");
    try {
      const result = await api.deleteDoc(userId, docId);
      if (result.result_code !== 0) {
        throw new Error(result.result_message || "删除失败");
      }
      setNotice(`已删除文档 ${docId}`);
      setSelectedDocIds((prev) => {
        const next = new Set(prev);
        next.delete(docId);
        return next;
      });
      await refresh();
    } catch (e) {
      setError(String(e));
    }
  };

  const removeSelectedDocs = async (): Promise<void> => {
    const docIds = [...selectedDocIds];
    if (!docIds.length) {
      return;
    }
    if (!window.confirm(tr(`Delete ${docIds.length} selected documents?`, `删除选中的 ${docIds.length} 个文档？`))) {
      return;
    }
    setError("");
    setNotice("");
    setIsDeletingSelected(true);
    try {
      for (const docId of docIds) {
        const result = await api.deleteDoc(userId, docId);
        if (result.result_code !== 0) {
          throw new Error(result.result_message || `删除失败: ${docId}`);
        }
      }
      setSelectedDocIds(new Set());
      setNotice(tr(`${docIds.length} documents deleted.`, `已删除 ${docIds.length} 个文档。`));
      await refresh();
    } catch (e) {
      setError(String(e));
      await refresh();
    } finally {
      setIsDeletingSelected(false);
    }
  };

  const startDocDrag = (event: React.DragEvent<HTMLDivElement>, doc: DocRow): void => {
    event.dataTransfer.effectAllowed = "copy";
    event.dataTransfer.setData("application/x-tasi-doc", JSON.stringify({ id: doc.docId, name: doc.docName }));
    event.dataTransfer.setData("text/plain", doc.docName);
  };

  return (
    <section className="card document-panel">
      <h3>{tr("Document Management", "文档管理")}</h3>
      <p className="hint">{totalInfo}</p>

      <div className="upload-row document-upload-row">
        <label>
          {tr("Files", "文件")}
          <input type="file" multiple accept={SUPPORTED_UPLOAD_ACCEPT} onChange={(e) => setUploadFiles(Array.from(e.target.files || []))} />
        </label>
        <label>
          {tr("Document Version", "文档版本号")}
          <input value={uploadDocVersion} onChange={(e) => setUploadDocVersion(e.target.value)} placeholder="v1.0" />
        </label>
        <label>
          {tr("Folder", "文件夹")}
          <input
            type="file"
            multiple
            ref={(input) => {
              input?.setAttribute("webkitdirectory", "");
              input?.setAttribute("directory", "");
            }}
            onChange={(e) => setUploadFiles(Array.from(e.target.files || []))}
          />
        </label>
        <button className="btn-primary" disabled={!uploadFiles.length} onClick={() => void upload()}>
          {tr("Upload Documents", "上传文档")}
        </button>
        <span className="soft-badge">{uploadInfo}</span>
      </div>

      <h4>{tr("Documents", "文档列表")}</h4>
      <div className="document-list-toolbar">
        <label className="checkbox-line document-select-all">
          <input type="checkbox" checked={allVisibleSelected} disabled={!docs.length} onChange={(e) => toggleAllDocs(e.target.checked)} />
          {tr("Select This Page", "全选本页")}
        </label>
        <span className="soft-badge">{tr(`${selectedCount} selected`, `已选 ${selectedCount} 个`)}</span>
        <button className="btn-danger" disabled={!selectedCount || isDeletingSelected} onClick={() => void removeSelectedDocs()}>
          {isDeletingSelected ? tr("Deleting...", "删除中...") : tr("Batch Delete", "批量删除")}
        </button>
      </div>
      <div className="table-like document-table">
        {pagination.items.map((doc) => {
          const renderUrl = api.fileRenderUrl(userId, { docId: doc.docId });
          const downloadUrl = api.fileDownloadUrl(userId, { docId: doc.docId });
          const canRender = isRenderable(doc.docName);
          const selected = selectedDocIds.has(doc.docId);
          return (
            <div
              key={doc.docId}
              className={`row document-row draggable-doc-row ${selected ? "selected" : ""}`}
              draggable
              onDragStart={(event) => startDocDrag(event, doc)}
            >
              <label className="document-checkbox" title={tr("Select document", "选择文档")}>
                <input type="checkbox" checked={selected} onChange={(e) => toggleDocSelection(doc.docId, e.target.checked)} />
              </label>
              <div className="document-file-main">
                <span className="document-file-name">{doc.docName}</span>
                <span className="document-file-meta">
                  <span className="soft-badge">{doc.docType}</span>
                  <span className="soft-badge">{tr(`Version ${doc.docVersion || "Unset"}`, `版本 ${doc.docVersion || "未设置"}`)}</span>
                  {doc.docStoreMode && <span>{doc.docStoreMode}</span>}
                </span>
              </div>
              <div className="row-actions">
                {canRender ? (
                  <a className="document-action-button" href={renderUrl} target="_blank" rel="noreferrer">
                    {tr("Preview", "预览")}
                  </a>
                ) : (
                  <button disabled>{tr("Preview", "预览")}</button>
                )}
                <a className="document-action-button" href={downloadUrl} target="_blank" rel="noreferrer">
                  {tr("Download", "下载")}
                </a>
                <button className="btn-danger" onClick={() => void removeDoc(doc.docId)}>
                  {tr("Delete", "删除")}
                </button>
              </div>
            </div>
          );
        })}
        {!docs.length && <p className="hint">{tr("No documents", "暂无文档")}</p>}
      </div>

      <ListPagination {...pagination} tr={tr} />

      {error && <p className="error-text">{error}</p>}
      {notice && <p className="ok-text">{notice}</p>}
    </section>
  );
}
