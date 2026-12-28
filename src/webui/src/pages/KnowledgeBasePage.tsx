import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { ApiClient } from "../api/client";
import type { TuningOptions } from "../api/kbTuningTypes";
import KbTuningPanel from "../components/KbTuningPanel";
import ListPagination, { useListPagination } from "../components/ListPagination";
import { FilePreviewDialog } from "../components/FilePreview";
import { filePreviewKind, type PreviewFile } from "../utils/filePreview";
import type { TranslateFn } from "../types";
import { bytesToBase64 } from "../utils/audio";

interface KnowledgeBasePageProps {
  api: ApiClient;
  userId: string;
  selectedKb: string;
  onSelectedKbChange: (kbId: string) => void;
  addEvent?: {
    nonce: number;
    kbId: string;
    docIds: string[];
    tasks: Array<{ doc_id?: string; task_id?: string; status?: string; message?: string }>;
  } | null;
  tr: TranslateFn;
}

interface DocItem {
  id: string;
  name: string;
  docVersion: string;
}

interface DocTaskState {
  kbId: string;
  docId: string;
  taskId: string;
  status: string;
  message: string;
  progress: number;
}

interface KbChunkPreview {
  chunkId: string;
  content: string;
  metadata: Record<string, unknown>;
}

function docTaskKey(kbId: string, docId: string): string {
  return `${kbId}::${docId}`;
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return Boolean(value) && typeof value === "object" && !Array.isArray(value);
}

function stringifyUnknown(value: unknown): string {
  if (typeof value === "string") {
    return value;
  }
  if (value === null || value === undefined) {
    return "";
  }
  try {
    return JSON.stringify(value, null, 2);
  } catch {
    return String(value);
  }
}

function normalizeSnapshotChunks(value: unknown): KbChunkPreview[] {
  const root = isRecord(value) ? value : {};
  const rawItems = Array.isArray(value)
    ? value
    : Array.isArray(root.data)
      ? root.data
      : Array.isArray(root.items)
        ? root.items
        : [];

  return rawItems.map((item) => {
    const record = isRecord(item) ? item : {};
    const source = isRecord(record._source) ? record._source : record;
    const metadataValue = source.metadata ?? record.metadata;
    const contentValue = source.kn_content ?? source.content ?? record.content;
    const metadata = isRecord(metadataValue) ? metadataValue : {};
    const chunkId = stringifyUnknown(metadata.chunk_id ?? metadata.record_id ?? record._id ?? record.id);
    return {
      chunkId,
      content: stringifyUnknown(contentValue),
      metadata: chunkId ? { ...metadata, chunk_id: metadata.chunk_id ?? chunkId } : metadata,
    };
  });
}

function previewChunkKey(chunk: KbChunkPreview, index: number): string {
  return chunk.chunkId || `chunk-${index}`;
}

function metadataString(metadata: Record<string, unknown>, keys: string[]): string {
  for (const key of keys) {
    const value = metadata[key];
    if (value !== undefined && value !== null && String(value).trim()) {
      return String(value).trim();
    }
  }
  return "";
}

function previewChunkPageLabel(metadata: Record<string, unknown>, tr: TranslateFn): string {
  const pageKey = ["page", "page_no", "page_num", "page_number", "source_page"].find((key) => metadata[key] !== undefined && metadata[key] !== null);
  if (pageKey) {
    return tr(`Page ${String(metadata[pageKey])}`, `第 ${String(metadata[pageKey])} 页`);
  }
  const pageIndexValue = metadata.page_index ?? metadata.page_idx;
  if (pageIndexValue !== undefined && pageIndexValue !== null && String(pageIndexValue).trim()) {
    const numeric = Number(pageIndexValue);
    const page = Number.isFinite(numeric) ? numeric + 1 : String(pageIndexValue);
    return tr(`Page ${page}`, `第 ${page} 页`);
  }
  return "";
}

function previewChunkTypeLabel(metadata: Record<string, unknown>, fallback: string): string {
  return metadataString(metadata, ["block_type", "type", "category", "chunk_type"]) || fallback;
}

function docTaskLabel(task: DocTaskState | undefined, tr: TranslateFn): string {
  if (!task) {
    return tr("Indexed", "已添加");
  }
  if (task.status === "failed" || task.progress < 0) {
    return tr("Failed", "失败");
  }
  if (task.status === "completed" || task.progress >= 100) {
    return tr("Completed", "已完成");
  }
  return tr("Processing", "处理中");
}

function normalizeKbTaskInfos(value: Array<unknown> | Record<string, unknown> | undefined): Array<Record<string, unknown>> {
  if (!value) {
    return [];
  }
  const rawItems = Array.isArray(value)
    ? value
    : Object.entries(value).map(([taskId, item]) => {
        if (item && typeof item === "object" && !Array.isArray(item)) {
          return { task_id: taskId, ...(item as Record<string, unknown>) };
        }
        return { task_id: taskId, value: item };
      });

  return rawItems
    .map((item) => {
      if (!item) {
        return null;
      }
      if (typeof item === "string") {
        try {
          const parsed = JSON.parse(item) as unknown;
          return parsed && typeof parsed === "object" && !Array.isArray(parsed) ? (parsed as Record<string, unknown>) : null;
        } catch {
          return null;
        }
      }
      if (typeof item === "object" && !Array.isArray(item)) {
        const record = item as Record<string, unknown>;
        if (typeof record.value === "string") {
          try {
            const parsed = JSON.parse(record.value) as unknown;
            return parsed && typeof parsed === "object" && !Array.isArray(parsed)
              ? { ...record, ...(parsed as Record<string, unknown>) }
              : record;
          } catch {
            return record;
          }
        }
        return record;
      }
      return null;
    })
    .filter((item): item is Record<string, unknown> => Boolean(item));
}

export default function KnowledgeBasePage({ api, userId, selectedKb, onSelectedKbChange, addEvent, tr }: KnowledgeBasePageProps): JSX.Element {
  const [kbIds, setKbIds] = useState<string[]>([]);
  const [newKbName, setNewKbName] = useState("");
  const [openedKbId, setOpenedKbId] = useState("");
  const [selectedDocIdToAdd, setSelectedDocIdToAdd] = useState("");

  const [allDocs, setAllDocs] = useState<DocItem[]>([]);
  const [boundDocIds, setBoundDocIds] = useState<Set<string>>(new Set());
  const [docTasks, setDocTasks] = useState<Record<string, DocTaskState>>({});
  const [previewDoc, setPreviewDoc] = useState<DocItem | null>(null);
  const [originalFile, setOriginalFile] = useState<PreviewFile>();
  const [previewChunks, setPreviewChunks] = useState<KbChunkPreview[]>([]);
  const [previewLoading, setPreviewLoading] = useState(false);
  const [chunkBusy, setChunkBusy] = useState<Record<string, "saving" | "deleting">>({});
  const [activePreviewChunkId, setActivePreviewChunkId] = useState("");
  const [expandedPreviewChunkIds, setExpandedPreviewChunkIds] = useState<Set<string>>(new Set());
  const previewDocChunkRefs = useRef<Record<string, HTMLElement | null>>({});
  const previewListChunkRefs = useRef<Record<string, HTMLElement | null>>({});

  const [query, setQuery] = useState("");
  const [retrievalDocVersion, setRetrievalDocVersion] = useState("");
  const [topK, setTopK] = useState(5);
  const [retrievalThreshold, setRetrievalThreshold] = useState(0.1);
  const [retrievalType, setRetrievalType] = useState<TuningOptions["retrieval_type"]>("rt_hybrid");
  const [searchResults, setSearchResults] = useState<Array<Record<string, unknown>>>([]);
  const regexMode = retrievalType === "rt_regex";
  const [searching, setSearching] = useState(false);
  const [searchError, setSearchError] = useState("");
  const [retrievalTab, setRetrievalTab] = useState<"text" | "image" | "tuning">("text");
  const textSearchRequest = useRef(0);

  const clearTextResults = useCallback(() => {
    textSearchRequest.current += 1;
    setSearchResults([]);
    setSearchError("");
    setSearching(false);
  }, []);

  useEffect(() => { clearTextResults(); }, [clearTextResults, userId, selectedKb]);

  const [imageQueryFile, setImageQueryFile] = useState<File | null>(null);
  const [imageTopK, setImageTopK] = useState(5);
  const [imageRetrievalThreshold, setImageRetrievalThreshold] = useState(0.1);
  const [imageResults, setImageResults] = useState<Array<Record<string, unknown>>>([]);

  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [dropActive, setDropActive] = useState(false);
  const taskPollInFlight = useRef(false);

  const refreshBase = useCallback(async () => {
    setError("");
    try {
      const [kbResp, docsResp] = await Promise.all([api.listKbs(userId), api.listDocs(userId)]);
      const ids = kbResp.kb_ids || [];
      setKbIds(ids);
      const nextSelectedKb = ids.includes(selectedKb) ? selectedKb : ids[0] || "";
      if (nextSelectedKb !== selectedKb) {
        onSelectedKbChange(nextSelectedKb);
      }

      const docs: DocItem[] = Object.entries(docsResp.doc_infos || {}).map(([docId, info]) => ({
        id: docId,
        name: String((info as Record<string, unknown>).doc_name || docId),
        docVersion: String((info as Record<string, unknown>).doc_version || ""),
      }));
      setAllDocs(docs);
    } catch (e) {
      setError(String(e));
      setKbIds([]);
      setAllDocs([]);
      if (selectedKb) {
        onSelectedKbChange("");
      }
    }
  }, [api, onSelectedKbChange, selectedKb, userId]);

  const refreshBoundDocs = useCallback(async () => {
    if (!selectedKb) {
      setBoundDocIds(new Set());
      return;
    }
    try {
      const result = await api.kbDocs(userId, selectedKb);
      setBoundDocIds(new Set(result.doc_ids || []));
    } catch (e) {
      setError(String(e));
      setBoundDocIds(new Set());
    }
  }, [api, selectedKb, userId]);

  useEffect(() => {
    void refreshBase();
  }, [refreshBase]);

  useEffect(() => {
    void refreshBoundDocs();
  }, [refreshBoundDocs]);

  useEffect(() => {
    if (openedKbId && !kbIds.includes(openedKbId)) {
      setOpenedKbId("");
    }
  }, [kbIds, openedKbId]);

  useEffect(() => {
    if (
      selectedDocIdToAdd &&
      (
        !allDocs.some((doc) => doc.id === selectedDocIdToAdd) ||
        boundDocIds.has(selectedDocIdToAdd) ||
        Boolean(docTasks[docTaskKey(selectedKb, selectedDocIdToAdd)])
      )
    ) {
      setSelectedDocIdToAdd("");
    }
  }, [allDocs, boundDocIds, docTasks, selectedDocIdToAdd, selectedKb]);

  useEffect(() => {
    if (!addEvent || addEvent.kbId !== selectedKb) {
      return;
    }
    setDocTasks((prev) => {
      let next = prev;
      for (const docId of addEvent.docIds) {
        const task = addEvent.tasks.find((item) => String(item.doc_id || "") === docId);
        if (!task) {
          continue;
        }
        if (next === prev) {
          next = { ...prev };
        }
        next[docTaskKey(addEvent.kbId, docId)] = {
          kbId: addEvent.kbId,
          docId,
          taskId: String(task.task_id || ""),
          status: String(task.status || "processing"),
          message: String(task.message || ""),
          progress: task.status === "failed" ? -1 : 0,
        };
      }
      return next;
    });
    void refreshBase();
    void refreshBoundDocs();
  }, [addEvent, refreshBase, refreshBoundDocs, selectedKb]);

  useEffect(() => {
    if (!previewChunks.length) {
      if (activePreviewChunkId) {
        setActivePreviewChunkId("");
      }
      setExpandedPreviewChunkIds(new Set());
      return;
    }
    if (!previewChunks.some((chunk, index) => previewChunkKey(chunk, index) === activePreviewChunkId)) {
      setActivePreviewChunkId(previewChunkKey(previewChunks[0], 0));
    }
  }, [activePreviewChunkId, previewChunks]);

  useEffect(() => {
    if (!previewDoc || !activePreviewChunkId) {
      return;
    }
    previewDocChunkRefs.current[activePreviewChunkId]?.scrollIntoView({ block: "center" });
    previewListChunkRefs.current[activePreviewChunkId]?.scrollIntoView({ block: "nearest" });
  }, [activePreviewChunkId, previewDoc]);

  const createKb = async (): Promise<void> => {
    const name = newKbName.trim();
    if (!name) {
      return;
    }
    setError("");
    try {
      const result = await api.createKb(userId, name);
      if (result.result_code !== 0) {
        throw new Error(result.result_message || "创建失败");
      }
      setNotice(`已创建知识库: ${name}`);
      setNewKbName("");
      await refreshBase();
      setBoundDocIds(new Set());
      clearTextResults();
      setImageResults([]);
      setPreviewDoc(null);
      setSelectedDocIdToAdd("");
      onSelectedKbChange(name);
      setOpenedKbId(name);
    } catch (e) {
      setError(String(e));
    }
  };

  const deleteKb = async (): Promise<void> => {
    const targetKb = openedKbId || selectedKb;
    if (!targetKb) {
      return;
    }
    setError("");
    try {
      const result = await api.deleteKb(userId, targetKb);
      if (result.result_code !== 0) {
        throw new Error(result.result_message || "删除失败");
      }
      setNotice(`已删除知识库: ${targetKb}`);
      setOpenedKbId("");
      await refreshBase();
    } catch (e) {
      setError(String(e));
    }
  };

  const deleteKnowledgeBase = async (kbId: string): Promise<void> => {
    if (!kbId || !window.confirm(tr(`Delete knowledge base ${kbId}?`, `删除知识库 ${kbId}？`))) {
      return;
    }
    setError("");
    try {
      const result = await api.deleteKb(userId, kbId);
      if (result.result_code !== 0) {
        throw new Error(result.result_message || "删除失败");
      }
      setNotice(`已删除知识库: ${kbId}`);
      if (openedKbId === kbId) {
        setOpenedKbId("");
      }
      await refreshBase();
    } catch (e) {
      setError(String(e));
    }
  };

  const bindDoc = async (docId: string): Promise<void> => {
    if (!selectedKb) {
      return;
    }
    if (boundDocIds.has(docId)) {
      setNotice(tr("Document is already in this knowledge base.", "文档已在当前知识库中。"));
      return;
    }
    setError("");
    try {
      const result = await api.addDocsToKb(userId, selectedKb, [docId]);
      if (result.result_code !== 0) {
        throw new Error(result.result_message || "绑定失败");
      }
      const task = (result.doc_tasks || []).find((item) => String(item.doc_id || "") === docId);
      if (task) {
        const taskKbId = selectedKb;
        setDocTasks((prev) => ({
          ...prev,
          [docTaskKey(taskKbId, docId)]: {
            kbId: taskKbId,
            docId,
            taskId: String(task.task_id || ""),
            status: String(task.status || "processing"),
            message: String(task.message || ""),
            progress: task.status === "failed" ? -1 : 0,
          },
        }));
      }
      setNotice(tr("Document added to knowledge base.", "文档已添加到知识库。"));
      setSelectedDocIdToAdd("");
      await refreshBoundDocs();
    } catch (e) {
      setError(String(e));
    }
  };

  const previewDocChunks = async (doc: DocItem): Promise<void> => {
    if (!selectedKb) {
      return;
    }
    setError("");
    setPreviewDoc(doc);
    setPreviewChunks([]);
    setChunkBusy({});
    setActivePreviewChunkId("");
    setExpandedPreviewChunkIds(new Set());
    setPreviewLoading(true);
    try {
      const snapshot = await api.kbSnapshot(userId, selectedKb, [doc.id]);
      const chunks = normalizeSnapshotChunks(snapshot);
      const firstChunkKey = chunks[0] ? previewChunkKey(chunks[0], 0) : "";
      setPreviewChunks(chunks);
      setActivePreviewChunkId(firstChunkKey);
      setExpandedPreviewChunkIds(firstChunkKey ? new Set([firstChunkKey]) : new Set());
    } catch (e) {
      setError(String(e));
      setPreviewChunks([]);
      setActivePreviewChunkId("");
      setExpandedPreviewChunkIds(new Set());
    } finally {
      setPreviewLoading(false);
    }
  };

  const updatePreviewChunkContent = (chunkId: string, content: string): void => {
    setPreviewChunks((prev) => prev.map((chunk) => (chunk.chunkId === chunkId ? { ...chunk, content } : chunk)));
  };

  const savePreviewChunk = async (chunk: KbChunkPreview): Promise<void> => {
    if (!selectedKb || !chunk.chunkId) {
      return;
    }
    const docId = stringifyUnknown(chunk.metadata.kn_doc_id ?? previewDoc?.id);
    setChunkBusy((prev) => ({ ...prev, [chunk.chunkId]: "saving" }));
    setError("");
    try {
      const result = await api.updateKbChunk(userId, selectedKb, chunk.chunkId, chunk.content, docId);
      if (result.result_code !== 0) {
        throw new Error(result.result_message || "Chunk update failed");
      }
      setNotice("Chunk saved and embedding updated.");
      if (previewDoc) {
        await previewDocChunks(previewDoc);
      }
    } catch (e) {
      setError(String(e));
    } finally {
      setChunkBusy((prev) => {
        const next = { ...prev };
        delete next[chunk.chunkId];
        return next;
      });
    }
  };

  const deletePreviewChunk = async (chunk: KbChunkPreview): Promise<void> => {
    if (!selectedKb || !chunk.chunkId) {
      return;
    }
    if (!window.confirm("Delete this chunk from the knowledge base?")) {
      return;
    }
    const docId = stringifyUnknown(chunk.metadata.kn_doc_id ?? previewDoc?.id);
    setChunkBusy((prev) => ({ ...prev, [chunk.chunkId]: "deleting" }));
    setError("");
    try {
      const result = await api.deleteChunkFromKb(userId, selectedKb, chunk.chunkId, docId);
      if (result.result_code !== 0) {
        throw new Error(result.result_message || "Chunk delete failed");
      }
      const remainingChunks = previewChunks.filter((item) => item.chunkId !== chunk.chunkId);
      setPreviewChunks(remainingChunks);
      setExpandedPreviewChunkIds((prev) => {
        const next = new Set(prev);
        next.delete(chunk.chunkId);
        return next;
      });
      if (activePreviewChunkId === chunk.chunkId) {
        setActivePreviewChunkId(remainingChunks[0] ? previewChunkKey(remainingChunks[0], 0) : "");
      }
      setNotice("Chunk deleted from knowledge base.");
      await refreshBoundDocs();
    } catch (e) {
      setError(String(e));
    } finally {
      setChunkBusy((prev) => {
        const next = { ...prev };
        delete next[chunk.chunkId];
        return next;
      });
    }
  };

  const unbindDoc = async (docId: string): Promise<void> => {
    if (!selectedKb) {
      return;
    }
    setError("");
    try {
      const result = await api.deleteDocFromKb(userId, selectedKb, docId);
      if (result.result_code !== 0) {
        throw new Error(result.result_message || "移除失败");
      }
      setDocTasks((prev) => {
        const next = { ...prev };
        delete next[docTaskKey(selectedKb, docId)];
        return next;
      });
      await refreshBoundDocs();
    } catch (e) {
      setError(String(e));
    }
  };

  const handleDocDrop = async (event: React.DragEvent<HTMLDivElement>): Promise<void> => {
    event.preventDefault();
    setDropActive(false);
    if (!selectedKb) {
      setError(tr("Select a knowledge base first.", "请先选择知识库。"));
      return;
    }
    try {
      const raw = event.dataTransfer.getData("application/x-tasi-doc");
      const payload = JSON.parse(raw || "{}") as { id?: string };
      const docId = String(payload.id || "").trim();
      if (!docId) {
        throw new Error("missing document id");
      }
      await bindDoc(docId);
    } catch {
      setError(tr("Dropped item is not a document.", "拖放内容不是文档。"));
    }
  };

  const refreshDocTaskStatuses = useCallback(async (taskIds: string[]): Promise<void> => {
    if (!taskIds.length) {
      return;
    }
    if (taskPollInFlight.current) {
      return;
    }
    taskPollInFlight.current = true;
    setError("");
    try {
      const result = await api.kbTasksInfo(userId, taskIds);
      const infos = normalizeKbTaskInfos(result.task_infos);
      setDocTasks((prev) => {
        let next = prev;
        const taskEntries = new Map(Object.entries(prev).map(([key, task]) => [task.taskId, { key, task }]));
        infos.forEach((item: Record<string, unknown>) => {
          const taskId = String(item.task_id || "");
          const taskEntry = taskEntries.get(taskId);
          const docId = String(item.doc_id || taskEntry?.task.docId || "");
          const taskKey = taskEntry?.key || docTaskKey(String(taskEntry?.task.kbId || ""), docId);
          if (!taskId || !docId || !taskKey || !next[taskKey]) {
            return;
          }
          const current = next[taskKey];
          const progress = Number(item.progress ?? current.progress ?? 0);
          const message = String(item.progress_msg || item.message || current.message || "");
          const status = progress < 0 ? "failed" : progress >= 100 ? "completed" : "processing";
          if (current.taskId === taskId && current.progress === progress && current.message === message && current.status === status) {
            return;
          }
          if (next === prev) {
            next = { ...prev };
          }
          next[taskKey] = {
            ...current,
            taskId,
            progress,
            message,
            status,
          };
        });
        return next;
      });
    } catch (e) {
      setError(String(e));
    } finally {
      taskPollInFlight.current = false;
    }
  }, [api, userId]);

  const activeDocTaskIdsKey = useMemo(
    () =>
      Object.values(docTasks)
        .filter((task) => task.taskId && task.progress >= 0 && task.progress < 100)
        .map((task) => task.taskId)
        .join("|"),
    [docTasks],
  );

  useEffect(() => {
    const taskIds = activeDocTaskIdsKey.split("|").filter(Boolean);
    if (!taskIds.length) {
      return;
    }
    void refreshDocTaskStatuses(taskIds);
    const timer = window.setInterval(() => {
      void refreshDocTaskStatuses(taskIds);
    }, 1800);
    return () => window.clearInterval(timer);
  }, [activeDocTaskIdsKey, refreshDocTaskStatuses]);

  const searchText = async (): Promise<void> => {
    if (!selectedKb || !query.trim() || searching) {
      return;
    }
    setError("");
    clearTextResults();
    if (regexMode && query.length > 512) {
      setSearchError(tr("Use up to 512 characters.", "正则表达式最多 512 个字符。"));
      return;
    }
    const request = textSearchRequest.current;
    setSearching(true);
    try {
      const result = await api.searchKb({
        userId,
        kbId: selectedKb,
        query: regexMode ? query : query.trim(),
        topK,
        retrievalType,
        retrievalThreshold: regexMode ? 0 : Math.max(0, retrievalThreshold || 0),
        docVersion: retrievalDocVersion,
      });
      if (request !== textSearchRequest.current) return;
      setSearchResults(result.reference_list || []);
    } catch (e) {
      if (request !== textSearchRequest.current) return;
      const reason = String(e);
      setSearchError(regexMode && reason.includes("Invalid regular expression")
        ? tr("Invalid regular expression. Check the syntax.", "正则表达式无效，请检查语法。")
        : regexMode && reason.includes("Regular expression search timed out")
          ? tr("Search timed out. Simplify the pattern or filter by version.", "检索超时，请简化正则表达式或限定文档版本。")
          : reason);
    } finally {
      if (request === textSearchRequest.current) setSearching(false);
    }
  };

  const searchImage = async (): Promise<void> => {
    if (!selectedKb || !imageQueryFile) {
      return;
    }
    setError("");
    try {
      const bytes = new Uint8Array(await imageQueryFile.arrayBuffer());
      const result = await api.searchKbImage({
        userId,
        kbId: selectedKb,
        pictureData: bytesToBase64(bytes),
        topK: imageTopK,
        retrievalThreshold: Math.max(0, imageRetrievalThreshold || 0),
        docVersion: retrievalDocVersion,
      });
      setImageResults(result.reference_list || []);
    } catch (e) {
      setError(String(e));
      setImageResults([]);
    }
  };

  const currentKbDocTasks = useMemo(
    () => Object.values(docTasks).filter((task) => task.kbId === selectedKb),
    [docTasks, selectedKb],
  );
  const currentKbDocTaskByDocId = useMemo(
    () => new Map(currentKbDocTasks.map((task) => [task.docId, task])),
    [currentKbDocTasks],
  );
  const visibleKbDocs = useMemo(
    () => allDocs.filter((doc) => boundDocIds.has(doc.id) || currentKbDocTaskByDocId.has(doc.id)),
    [allDocs, boundDocIds, currentKbDocTaskByDocId],
  );
  const kbPagination = useListPagination(kbIds, userId);
  const docPagination = useListPagination(visibleKbDocs, JSON.stringify([userId, selectedKb]));
  const availableDocsToAdd = useMemo(
    () => allDocs.filter((doc) => !boundDocIds.has(doc.id) && !currentKbDocTaskByDocId.has(doc.id)),
    [allDocs, boundDocIds, currentKbDocTaskByDocId],
  );
  const activeTaskCount = useMemo(
    () => currentKbDocTasks.filter((task) => task.progress >= 0 && task.progress < 100).length,
    [currentKbDocTasks],
  );
  const failedTaskCount = useMemo(
    () => currentKbDocTasks.filter((task) => task.status === "failed" || task.progress < 0).length,
    [currentKbDocTasks],
  );
  const openedKb = openedKbId && kbIds.includes(openedKbId) ? openedKbId : "";
  const indexingKbIds = useMemo(() => new Set(Object.values(docTasks)
    .filter((task) => task.taskId && task.progress >= 0 && task.progress < 100)
    .map((task) => task.kbId)), [docTasks]);
  const activePreviewChunk = useMemo(
    () => previewChunks.find((chunk, index) => previewChunkKey(chunk, index) === activePreviewChunkId) || previewChunks[0] || null,
    [activePreviewChunkId, previewChunks],
  );
  const activePreviewChunkIndex = useMemo(
    () => previewChunks.findIndex((chunk, index) => previewChunkKey(chunk, index) === activePreviewChunkId),
    [activePreviewChunkId, previewChunks],
  );

  const openKnowledgeBase = (kbId: string): void => {
    if (kbId !== selectedKb) {
      setBoundDocIds(new Set());
      clearTextResults();
      setImageResults([]);
      setPreviewDoc(null);
      setSelectedDocIdToAdd("");
    }
    onSelectedKbChange(kbId);
    setOpenedKbId(kbId);
  };

  const addSelectedDocToKb = async (): Promise<void> => {
    const docId = selectedDocIdToAdd.trim();
    if (!docId) {
      return;
    }
    await bindDoc(docId);
  };

  return (
    <div className="knowledge-base-page">
      {openedKb ? (
        <>
          <section className="kb-overview-band">
            <div className="kb-overview-main">
              <span className="kb-overview-eyebrow">{tr("Knowledge Base", "知识库")}</span>
              <h3>{openedKb}</h3>
              <p>{tr(`${visibleKbDocs.length} indexed documents · ${allDocs.length} uploaded documents`, `${visibleKbDocs.length} 个索引文档 · ${allDocs.length} 个已上传文档`)}</p>
            </div>
            <div className="kb-overview-stats" aria-label={tr("Knowledge base summary", "知识库概览")}>
              <span>
                <strong>{visibleKbDocs.length}</strong>
                {tr("Indexed Docs", "索引文档")}
              </span>
              <span>
                <strong>{activeTaskCount}</strong>
                {tr("Processing", "处理中")}
              </span>
              <span>
                <strong>{failedTaskCount}</strong>
                {tr("Failed", "失败")}
              </span>
            </div>
          </section>

          <div className="kb-detail-actions">
            <button onClick={() => setOpenedKbId("")}>{tr("Back to Knowledge Bases", "返回知识库列表")}</button>
            <button className="btn-danger" disabled={!selectedKb} onClick={() => void deleteKb()}>
              {tr("Delete KB", "删除知识库")}
            </button>
          </div>

          <div className="knowledge-workbench kb-workbench-redesign">
            <section id="kb-indexed-documents" className="card knowledge-management-card kb-management-panel">
              <div className="section-title-row kb-title-row">
                <h3>{tr("Knowledge Base Documents", "知识库文档列表")}</h3>
              </div>
              <div className="kb-add-doc-row">
                <label>
                  {tr("Add Document", "添加文档")}
                  <select value={selectedDocIdToAdd} onChange={(event) => setSelectedDocIdToAdd(event.target.value)}>
                    <option value="">{tr("Select a document", "选择文档")}</option>
                    {availableDocsToAdd.map((doc) => (
                      <option key={doc.id} value={doc.id}>
                        {doc.docVersion ? `${doc.name} · ${tr(`Version ${doc.docVersion}`, `版本 ${doc.docVersion}`)}` : `${doc.name} · ${tr("Version Unset", "版本 未设置")}`}
                      </option>
                    ))}
                  </select>
                </label>
                <button className="btn-primary" disabled={!selectedDocIdToAdd || !selectedKb} onClick={() => void addSelectedDocToKb()}>
                  {tr("Add", "添加")}
                </button>
              </div>
              <div
                className={`table-like kb-drop-zone ${dropActive ? "active" : ""}`}
                onDragOver={(event) => {
                  event.preventDefault();
                  event.dataTransfer.dropEffect = selectedKb ? "copy" : "none";
                  setDropActive(true);
                }}
                onDragLeave={() => setDropActive(false)}
                onDrop={(event) => void handleDocDrop(event)}
              >
                {docPagination.items.map((doc) => {
                  const task = currentKbDocTaskByDocId.get(doc.id);
                  const progress = Math.max(0, Math.min(100, Number(task?.progress ?? 100)));
                  return (
                    <div key={doc.id} className="row kb-doc-row">
                      <span className="kb-doc-name" title={doc.name}>{doc.name}</span>
                      <span className="kb-doc-version-badge">
                        <span className="soft-badge">{tr(`Version ${doc.docVersion || "Unset"}`, `版本 ${doc.docVersion || "未设置"}`)}</span>
                      </span>
                      <div className="kb-doc-progress-line" title={task?.message || ""}>
                        <progress max={100} value={progress} />
                        <small>{progress}%</small>
                      </div>
                      <span className={task?.status === "failed" || (task?.progress ?? 0) < 0 ? "badge-muted kb-doc-state-badge" : "badge-ok kb-doc-state-badge"}>
                        {docTaskLabel(task, tr)}
                      </span>
                      <div className="row-actions">
                        <button disabled={!selectedKb} onClick={() => void previewDocChunks(doc)}>
                          {tr("Preview", "预览")}
                        </button>
                        <button className="btn-danger" onClick={() => void unbindDoc(doc.id)}>
                          {tr("Delete", "删除")}
                        </button>
                      </div>
                    </div>
                  );
                })}
                {!visibleKbDocs.length && <p className="hint">{tr("No documents in this knowledge base", "当前知识库暂无文档")}</p>}
              </div>
              <ListPagination {...docPagination} tr={tr} />
            </section>

            <section className="card knowledge-retrieval-card kb-retrieval-panel">
              <div className="section-title-row kb-title-row">
                <h3>{tr("Knowledge Retrieval Test", "知识库检索测试")}</h3>
                <div className="kb-retrieval-tabs" role="tablist" aria-label={tr("Knowledge retrieval", "知识库检索")}>
                  <button className={retrievalTab === "text" ? "active" : ""} onClick={() => setRetrievalTab("text")} role="tab" aria-selected={retrievalTab === "text"}>
                    {tr("Text", "文本检索")}
                  </button>
                  <button className={retrievalTab === "image" ? "active" : ""} onClick={() => setRetrievalTab("image")} role="tab" aria-selected={retrievalTab === "image"}>
                    {tr("Image", "图片检索")}
                  </button>
                  <button className={retrievalTab === "tuning" ? "active" : ""} onClick={() => setRetrievalTab("tuning")} role="tab" aria-selected={retrievalTab === "tuning"}>
                    {tr("Knowledge Base Tuning", "知识库微调")}
                  </button>
                </div>
              </div>

              {retrievalTab === "text" && (
                <div className="kb-retrieval-tab-page">
                  <form className="toolbar-row kb-retrieval-form" onSubmit={event => { event.preventDefault(); void searchText(); }}>
                    <label>
                      {tr("Retrieval Type", "检索类型")}
                      <select value={retrievalType} onChange={e => {
                        clearTextResults();
                        setRetrievalType(e.target.value as TuningOptions["retrieval_type"]);
                      }}>
                        <option value="rt_hybrid">{tr("Hybrid", "混合检索")}</option>
                        <option value="rt_vector">{tr("Vector", "向量检索")}</option>
                        <option value="rt_keyword">{tr("Keyword", "关键词检索")}</option>
                        <option value="rt_regex">{tr("Regular expression", "正则表达式检索")}</option>
                      </select>
                    </label>
                    <label>
                      {regexMode ? tr("Regular expression", "正则表达式") : tr("Query", "问题")}
                      <input value={query} onChange={e => { setQuery(e.target.value); clearTextResults(); }}
                        placeholder={regexMode ? tr("Example: INC-\\d{6}", "例如 INC-\\d{6}") : tr("Enter a retrieval query", "请输入检索问题")} />
                    </label>
                    <label>
                      {tr("Document Version", "文档版本号")}
                      <input value={retrievalDocVersion} onChange={(e) => setRetrievalDocVersion(e.target.value)} placeholder={tr("All versions", "全部版本")} />
                    </label>
                    <label>
                      Top K
                      <input type="number" min={1} max={10} value={topK} onChange={(e) => setTopK(Number(e.target.value || 5))} />
                    </label>
                    {!regexMode && <label>
                      {tr("Threshold", "阈值")}
                      <input
                        type="number"
                        min={0}
                        step={0.01}
                        value={retrievalThreshold}
                        onChange={(e) => setRetrievalThreshold(Number(e.target.value || 0))}
                      />
                    </label>}
                    <button className="btn-primary" type="submit" disabled={!selectedKb || !query.trim() || searching}>
                      {searching ? tr("Searching…", "检索中…") : tr("Search", "检索")}
                    </button>
                  </form>

                  <div className="result-list" aria-busy={searching}>
                    {searchError && <p role="alert" className="error-text">{searchError}</p>}
                    {searchResults.map((item, index) => (
                      <details key={`${index}_${String(item.score || "")}`} open={index === 0}>
                        <summary>{tr("Result", "结果")} {index + 1}</summary>
                        <pre>{String(item.content || "")}</pre>
                        <pre>{JSON.stringify(item.metadata || {}, null, 2)}</pre>
                      </details>
                    ))}
                    {!searching && !searchError && !searchResults.length && <p className="hint">{tr("No text retrieval results", "暂无文本检索结果")}</p>}
                  </div>
                </div>
              )}

              {retrievalTab === "image" && (
                <div className="kb-retrieval-tab-page">
                  <div className="toolbar-row kb-retrieval-form">
                    <label>
                      {tr("Query Image", "检索图片")}
                      <input type="file" accept=".png,.jpg,.jpeg,.webp" onChange={(e) => setImageQueryFile(e.target.files?.[0] || null)} />
                    </label>
                    <label>
                      {tr("Document Version", "文档版本号")}
                      <input value={retrievalDocVersion} onChange={(e) => setRetrievalDocVersion(e.target.value)} placeholder={tr("All versions", "全部版本")} />
                    </label>
                    <label>
                      Top K
                      <input type="number" min={1} max={10} value={imageTopK} onChange={(e) => setImageTopK(Number(e.target.value || 5))} />
                    </label>
                    <label>
                      {tr("Threshold", "阈值")}
                      <input
                        type="number"
                        min={0}
                        step={0.01}
                        value={imageRetrievalThreshold}
                        onChange={(e) => setImageRetrievalThreshold(Number(e.target.value || 0))}
                      />
                    </label>
                    <button className="btn-primary" disabled={!selectedKb || !imageQueryFile} onClick={() => void searchImage()}>
                      {tr("Search Image", "检索图片")}
                    </button>
                  </div>

                  <div className="result-list">
                    {imageResults.map((item, index) => (
                      <details key={`${index}_${String(item.content || "")}`} open={index === 0}>
                        <summary>{tr("Image Result", "图片结果")} {index + 1}</summary>
                        <pre>{String(item.content || "")}</pre>
                        <pre>{JSON.stringify(item.metadata || {}, null, 2)}</pre>
                      </details>
                    ))}
                    {!imageResults.length && <p className="hint">{tr("No image retrieval results", "暂无图片检索结果")}</p>}
                  </div>
                </div>
              )}

              {retrievalTab === "tuning" && (
                <div className="kb-retrieval-tab-page">
                  <KbTuningPanel key={JSON.stringify([userId, openedKb])} api={api} userId={userId} kbId={openedKb}
                    kbIds={kbIds} indexingKbIds={indexingKbIds} tr={tr}
                    initialOptions={{ retrieval_type: retrievalType, top_k: topK, retrieval_threshold: retrievalThreshold, doc_version: retrievalDocVersion }} />
                </div>
              )}

              {error && <p className="error-text">{error}</p>}
              {notice && <p className="ok-text">{notice}</p>}
            </section>
          </div>
        </>
      ) : (
        <section className="card kb-library-card">
          <div className="section-title-row kb-title-row">
            <h3>{tr("Knowledge Bases", "知识库")}</h3>
            <span className="soft-badge">{tr(`${kbIds.length} total`, `共 ${kbIds.length} 个`)}</span>
          </div>
          <div className="toolbar-row kb-create-row">
            <label>
              {tr("New KB", "新知识库")}
              <input value={newKbName} onChange={(e) => setNewKbName(e.target.value)} />
            </label>
            <button className="btn-primary" onClick={() => void createKb()}>{tr("Create KB", "创建知识库")}</button>
          </div>
          <div className="kb-card-grid" aria-label={tr("Knowledge bases", "知识库列表")}>
            {kbPagination.items.map((id) => (
              <article key={id} className="kb-card">
                <div className="kb-card-header">
                  <span className="kb-card-icon">{id.trim().slice(0, 1).toUpperCase() || "K"}</span>
                  <span className="kb-card-title">
                    <strong>{id}</strong>
                    <small>{tr("Knowledge Base", "知识库")}</small>
                  </span>
                </div>
                <p>{tr("Manage documents, preview chunks, and run retrieval tests in this knowledge base.", "管理这个知识库里的文档、Chunk 预览和检索测试。")}</p>
                <div className="kb-card-tags">
                  <span>{tr("Knowledge Base", "知识库")}</span>
                  <span>{tr("Documents", "文档")}</span>
                  <span>{tr("Retrieval", "检索")}</span>
                </div>
                <div className="kb-card-actions">
                  <button className="btn-danger" onClick={() => void deleteKnowledgeBase(id)}>
                    {tr("Delete", "删除")}
                  </button>
                  <button onClick={() => openKnowledgeBase(id)}>{tr("Open", "打开")}</button>
                </div>
              </article>
            ))}
            {!kbIds.length && <p className="hint">{tr("No knowledge bases yet", "暂无知识库")}</p>}
          </div>
          <ListPagination {...kbPagination} tr={tr} />
          {error && <p className="error-text">{error}</p>}
          {notice && <p className="ok-text">{notice}</p>}
        </section>
      )}

      <FilePreviewDialog api={api} userId={userId} file={originalFile} tr={tr} onClose={() => setOriginalFile(undefined)} />
      {previewDoc && (
        <div className="kb-chunk-modal-backdrop" role="presentation" onClick={() => setPreviewDoc(null)}>
          <section
            className="kb-chunk-modal"
            role="dialog"
            aria-modal="true"
            aria-label={tr("Chunk Preview", "Chunk 预览")}
            onClick={(event) => event.stopPropagation()}
          >
            <div className="kb-chunk-modal-header">
              <div>
                <h3>{tr("Chunk Preview", "Chunk 预览")}</h3>
                <p>{previewDoc.name}</p>
              </div>
              <button onClick={() => setPreviewDoc(null)}>{tr("Close", "关闭")}</button>
            </div>

            {previewLoading ? (
              <p className="hint">{tr("Loading chunks...", "正在加载 Chunk...")}</p>
            ) : (
              <div className="kb-chunk-compare">
                <section className="kb-chunk-document-pane" aria-label={tr("Document preview", "文档预览")}>
                  <div className="kb-chunk-document-toolbar">
                    <span>{tr("Document", "文档")}</span>
                    {filePreviewKind(previewDoc.name) ? (
                      <button type="button" onClick={() => setOriginalFile({ filename: previewDoc.name, docId: previewDoc.id })}>
                        {tr("Open Original", "打开原文")}
                      </button>
                    ) : (
                      <a href={api.fileRenderUrl(userId, { docId: previewDoc.id })} target="_blank" rel="noreferrer">
                        {tr("Open Original", "打开原文")}
                      </a>
                    )}
                  </div>
                  <div className="kb-chunk-document-text">
                    {previewChunks.map((chunk, index) => {
                      const chunkKey = previewChunkKey(chunk, index);
                      const isActive = chunkKey === activePreviewChunkId;
                      return (
                        <section
                          key={`${previewDoc.id}_text_${chunkKey}`}
                          ref={(element) => {
                            previewDocChunkRefs.current[chunkKey] = element;
                          }}
                          className={`kb-chunk-document-snippet ${isActive ? "active" : ""}`}
                        >
                          <p>{chunk.content}</p>
                        </section>
                      );
                    })}
                    {!previewChunks.length && <p className="hint">{tr("No chunks found for this document.", "当前文档暂无 Chunk。")}</p>}
                  </div>
                  <div className="kb-chunk-current">
                    <span>{activePreviewChunk ? previewChunkPageLabel(activePreviewChunk.metadata, tr) : tr("No selection", "未选择")}</span>
                    <strong>{activePreviewChunkIndex >= 0 ? `Chunk ${activePreviewChunkIndex + 1}` : "Chunk"}</strong>
                    <p>{activePreviewChunk?.content || tr("Select a chunk to inspect it.", "选择一个 Chunk 查看对应内容。")}</p>
                  </div>
                </section>

                <section className="kb-chunk-inspector-pane" aria-label={tr("Chunk list", "Chunk 列表")}>
                  <div className="kb-chunk-inspector-toolbar">
                    <div className="kb-retrieval-tabs" role="tablist" aria-label={tr("Chunk preview mode", "Chunk 预览模式")}>
                      <button className="active" type="button">{tr("Markdown", "Markdown")}</button>
                    </div>
                    <span>{tr(`${previewChunks.length} chunks`, `${previewChunks.length} 个 Chunk`)}</span>
                  </div>
                  <div className="kb-chunk-list">
                    {previewChunks.map((chunk, index) => {
                      const chunkKey = previewChunkKey(chunk, index);
                      const busyState = chunkBusy[chunk.chunkId];
                      const isActive = chunkKey === activePreviewChunkId;
                      const pageLabel = previewChunkPageLabel(chunk.metadata, tr);
                      return (
                        <details
                          key={`${previewDoc.id}_${chunkKey}`}
                          ref={(element) => {
                            previewListChunkRefs.current[chunkKey] = element;
                          }}
                          className={`kb-chunk-item ${isActive ? "active" : ""}`}
                          open={expandedPreviewChunkIds.has(chunkKey)}
                          onToggle={(event) => {
                            const isOpen = event.currentTarget.open;
                            setExpandedPreviewChunkIds((prev) => {
                              const next = new Set(prev);
                              if (isOpen) {
                                next.add(chunkKey);
                              } else {
                                next.delete(chunkKey);
                              }
                              return next;
                            });
                            if (isOpen) {
                              setActivePreviewChunkId(chunkKey);
                            }
                          }}
                        >
                          <summary className="kb-chunk-item-head">
                            <span>
                              <b>{previewChunkTypeLabel(chunk.metadata, `Chunk ${index + 1}`)}</b>
                              {pageLabel && <small>{pageLabel}</small>}
                            </span>
                            <small>{chunk.content.length} chars</small>
                          </summary>
                      <textarea
                        className="kb-chunk-editor"
                        value={chunk.content}
                        onFocus={() => setActivePreviewChunkId(chunkKey)}
                        onChange={(event) => updatePreviewChunkContent(chunk.chunkId, event.target.value)}
                        disabled={!chunk.chunkId || Boolean(busyState)}
                      />
                      <div className="kb-chunk-actions">
                        <button disabled={!chunk.chunkId || Boolean(busyState)} onClick={() => void savePreviewChunk(chunk)}>
                          {busyState === "saving" ? "Saving..." : "Save"}
                        </button>
                        <button className="btn-danger" disabled={!chunk.chunkId || Boolean(busyState)} onClick={() => void deletePreviewChunk(chunk)}>
                          {busyState === "deleting" ? "Deleting..." : "Delete"}
                        </button>
                      </div>
                      <pre>{JSON.stringify(chunk.metadata, null, 2)}</pre>
                        </details>
                      );
                    })}
                {!previewChunks.length && <p className="hint">{tr("No chunks found for this document.", "当前文档暂无 Chunk。")}</p>}
              </div>
                </section>
              </div>
            )}
          </section>
        </div>
      )}
    </div>
  );
}
