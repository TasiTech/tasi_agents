import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { Alert, Button, Checkbox, Modal, Select, Space } from "antd";
import ListPagination from "../components/ListPagination";
import { ApiClient, type ConversationProject, type HistorySessionSummary } from "../api/client";
import type { HistoryRecord, TranslateFn } from "../types";
import type { BranchPoint } from "../api/collabTypes";

interface HistoryPageProps {
  api: ApiClient;
  userId: string;
  projects: ConversationProject[];
  projectId?: string;
  onOpenSession: (sessionId: string, records: HistoryRecord[], fresh?: boolean) => void;
  tr: TranslateFn;
}

type MemoryDomain = "finance" | "daily_life" | "work" | "travel" | "reading" | "education" | "health" | "other";
type BuiltinHistoryCategory = MemoryDomain | "all" | "wechat-clawbot";
type CustomHistoryCategory = `custom:${string}`;
type HistoryCategory = BuiltinHistoryCategory | CustomHistoryCategory;

interface HistoryCategoryOption {
  value: HistoryCategory;
  labelEn: string;
  labelZh: string;
  removable?: boolean;
}

const HISTORY_CATEGORY_SETTINGS_KEY = "tasi_history_category_settings_v1";

const MEMORY_DOMAINS: Array<{ value: MemoryDomain; labelEn: string; labelZh: string }> = [
  { value: "finance", labelEn: "Finance", labelZh: "财经" },
  { value: "daily_life", labelEn: "Daily Life", labelZh: "日常" },
  { value: "work", labelEn: "Work", labelZh: "工作" },
  { value: "travel", labelEn: "Travel", labelZh: "旅行" },
  { value: "reading", labelEn: "Reading", labelZh: "阅读" },
  { value: "education", labelEn: "Education", labelZh: "教育" },
  { value: "health", labelEn: "Health", labelZh: "健康" },
  { value: "other", labelEn: "Other", labelZh: "其他" },
];

const BUILTIN_HISTORY_CATEGORIES: HistoryCategoryOption[] = [
  { value: "all", labelEn: "All", labelZh: "全部" },
  { value: "wechat-clawbot", labelEn: "WeChat", labelZh: "微信" },
  ...MEMORY_DOMAINS,
];

interface HistoryCategorySettings {
  custom: string[];
  hidden: BuiltinHistoryCategory[];
}

function loadHistoryCategorySettings(): HistoryCategorySettings {
  try {
    const raw = window.localStorage.getItem(HISTORY_CATEGORY_SETTINGS_KEY);
    if (!raw) {
      return { custom: [], hidden: [] };
    }
    const parsed = JSON.parse(raw) as Partial<HistoryCategorySettings>;
    return {
      custom: Array.isArray(parsed.custom) ? parsed.custom.filter((item) => typeof item === "string") : [],
      hidden: Array.isArray(parsed.hidden) ? parsed.hidden.filter((item): item is BuiltinHistoryCategory => item !== "all" && BUILTIN_HISTORY_CATEGORIES.some((category) => category.value === item)) : [],
    };
  } catch {
    return { custom: [], hidden: [] };
  }
}

function saveHistoryCategorySettings(settings: HistoryCategorySettings): void {
  try {
    window.localStorage.setItem(HISTORY_CATEGORY_SETTINGS_KEY, JSON.stringify(settings));
  } catch {
    // Local storage can be unavailable in embedded or private contexts.
  }
}

function normalizeCategoryName(value: string): string {
  return value.replace(/\s+/g, " ").trim().slice(0, 24);
}

function customCategoryValue(label: string): CustomHistoryCategory {
  return `custom:${encodeURIComponent(label)}`;
}

function isCustomHistoryCategory(value: HistoryCategory): value is CustomHistoryCategory {
  return value.startsWith("custom:");
}

function categoryIcon(value: HistoryCategory): string {
  if (value === "all") {
    return "⚙";
  }
  if (value === "wechat-clawbot") {
    return "💬";
  }
  if (value === "finance") {
    return "💰";
  }
  if (value === "daily_life") {
    return "🔔";
  }
  if (value === "work") {
    return "💼";
  }
  if (value === "travel") {
    return "🧭";
  }
  if (value === "reading") {
    return "📖";
  }
  if (value === "education") {
    return "🎓";
  }
  if (value === "health") {
    return "🏥";
  }
  if (value === "other") {
    return "🔑";
  }
  return "🏷";
}

function isApiSuccess(value: { result_code?: number }): boolean {
  return value.result_code === 0;
}

function prettyTime(value: string, fallback: string): string {
  if (!value) {
    return fallback;
  }
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) {
    return value;
  }
  return date.toLocaleString();
}

export default function HistoryPage({ api, userId, projects, projectId, onOpenSession, tr }: HistoryPageProps): JSX.Element {
  const [branch, setBranch] = useState<{ session: string; points: BranchPoint[]; before: string | null }>();
  const [branchPoint, setBranchPoint] = useState<string>();
  const [branchError, setBranchError] = useState("");
  const [branchBusy, setBranchBusy] = useState(false);
  const [branchArtifacts, setBranchArtifacts] = useState(false);
  const [sessions, setSessions] = useState<HistorySessionSummary[]>([]);
  const [activeCategory, setActiveCategory] = useState<HistoryCategory>("all");
  const [categorySettings, setCategorySettings] = useState<HistoryCategorySettings>(() => loadHistoryCategorySettings());
  const [newCategoryName, setNewCategoryName] = useState("");
  const [query, setQuery] = useState("");
  const [deletingCategory, setDeletingCategory] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [page, setPage] = useState(1);
  const [pageSize, setPageSize] = useState(12);
  const [total, setTotal] = useState(0);
  const [categoryCounts, setCategoryCounts] = useState<Map<string, number>>(new Map());
  const [loading, setLoading] = useState(false);
  const [openingSession, setOpeningSession] = useState("");
  const [projectFilter, setProjectFilter] = useState("");
  const [moving, setMoving] = useState<HistorySessionSummary>();
  const [destination, setDestination] = useState("");
  const [moveBusy, setMoveBusy] = useState(false);
  const [moveError, setMoveError] = useState("");
  const projectScope = projectId || projectFilter;
  const requestId = useRef(0);
  const changeCategory = (category: HistoryCategory): void => {
    setPage(1);
    setActiveCategory(category);
  };

  const historyCategories = useMemo<HistoryCategoryOption[]>(() => {
    const hidden = new Set<HistoryCategory>(categorySettings.hidden);
    const builtins = BUILTIN_HISTORY_CATEGORIES.filter((category) => category.value === "all" || !hidden.has(category.value)).map((category) => ({
      ...category,
      removable: category.value !== "all",
    }));
    const custom = categorySettings.custom.map((label) => ({
      value: customCategoryValue(label),
      labelEn: label,
      labelZh: label,
      removable: true,
    }));
    return [...builtins, ...custom];
  }, [categorySettings]);

  useEffect(() => {
    if (!historyCategories.some((category) => category.value === activeCategory)) {
      changeCategory("all");
    }
  }, [activeCategory, historyCategories]);

  const updateCategorySettings = useCallback((next: HistoryCategorySettings) => {
    setCategorySettings(next);
    saveHistoryCategorySettings(next);
  }, []);

  const customCategories = useMemo(() => categorySettings.custom.map(customCategoryValue), [categorySettings.custom]);
  const refreshSessions = useCallback(async () => {
    const currentRequest = ++requestId.current;
    setError("");
    setLoading(true);
    try {
      const result = await api.getHistorySummaries(userId, page, pageSize, activeCategory, query, customCategories, projectScope);
      if (!isApiSuccess(result)) {
        throw new Error(result.result_message || "Failed to load history");
      }
      if (currentRequest !== requestId.current) return;
      setSessions(result.sessions);
      setTotal(result.total);
      setPage(result.page);
      setCategoryCounts(new Map(Object.entries(result.category_counts)));
    } catch (e) {
      if (currentRequest !== requestId.current) return;
      setError(String(e));
      setSessions([]);
      setTotal(0);
      setCategoryCounts(new Map());
    } finally {
      if (currentRequest === requestId.current) setLoading(false);
    }
  }, [api, userId, page, pageSize, activeCategory, query, customCategories, projectScope]);

  useEffect(() => {
    void refreshSessions();
    return () => { requestId.current += 1; };
  }, [refreshSessions]);

  const moveSession = async (): Promise<void> => {
    if (!moving) return;
    setMoveBusy(true);
    setMoveError("");
    try {
      await api.moveSessionToProject(moving.id, destination || null);
      setMoving(undefined);
      await refreshSessions();
    } catch (err) {
      setMoveError(String(err));
    } finally {
      setMoveBusy(false);
    }
  };

  const openSession = async (session: HistorySessionSummary): Promise<void> => {
    setError("");
    setOpeningSession(session.id);
    try {
      const result = await api.getHistory(userId, session.id, 0);
      if (!isApiSuccess(result)) throw new Error(result.result_message || "Failed to open session");
      const records = result.records || [];
      onOpenSession(session.id, records, !session.recordCount && !records.length);
    } catch (e) {
      setError(String(e));
    } finally {
      setOpeningSession("");
    }
  };

  async function chooseBranch(session: string): Promise<void> {
    setError("");
    try {
      const result = await api.branchPoints(session);
      setBranch({ session, ...result });
      setBranchPoint(result.points[result.points.length - 1]?.id);
      setBranchArtifacts(false);
      setBranchError("");
    } catch (err) { setError(String(err)); }
  }

  async function createBranch(): Promise<void> {
    if (!branch || !branchPoint) return;
    setBranchBusy(true);
    setBranchError("");
    try {
      const { session_id } = await api.forkConversation(branch.session, branchPoint, branchArtifacts);
      const result = await api.getHistory(userId, session_id, 0);
      setBranch(undefined);
      onOpenSession(session_id, result.records || []);
    } catch (err) { setBranchError(String(err)); }
    finally { setBranchBusy(false); }
  }

  const activeCategoryLabel = useMemo(() => {
    const category = historyCategories.find((item) => item.value === activeCategory);
    return category ? tr(category.labelEn, category.labelZh) : activeCategory;
  }, [activeCategory, historyCategories, tr]);

  const addCategory = (): void => {
    const name = normalizeCategoryName(newCategoryName);
    if (!name) {
      return;
    }
    const exists = historyCategories.some((category) => [category.labelEn, category.labelZh].some((label) => normalizeCategoryName(label).toLowerCase() === name.toLowerCase()));
    if (exists) {
      setNotice(tr("Category already exists", "分类已存在"));
      return;
    }
    updateCategorySettings({
      ...categorySettings,
      custom: [...categorySettings.custom, name],
    });
    setNewCategoryName("");
    changeCategory(customCategoryValue(name));
    setNotice(tr("Category added", "分类已添加"));
  };

  const removeCategory = (category: HistoryCategory): void => {
    if (category === "all") {
      return;
    }
    const next =
      isCustomHistoryCategory(category)
        ? {
            ...categorySettings,
            custom: categorySettings.custom.filter((label) => customCategoryValue(label) !== category),
          }
        : {
            ...categorySettings,
            hidden: [...new Set([...categorySettings.hidden, category as BuiltinHistoryCategory])],
          };
    updateCategorySettings(next);
    if (activeCategory === category) {
      changeCategory("all");
    }
    setNotice(tr("Category removed", "分类已删除"));
  };

  const removeActiveCategory = (): void => {
    if (activeCategory === "all") {
      return;
    }
    removeCategory(activeCategory);
  };

  const deleteSession = async (session: HistorySessionSummary): Promise<void> => {
    setError("");
    setNotice("");
    try {
      const result = await api.deleteHistory(userId, session.id);
      if (!isApiSuccess(result)) {
        throw new Error(result.result_message || "Failed to delete history");
      }
      setNotice(tr("Session deleted", "会话已删除"));
      await refreshSessions();
    } catch (e) {
      setError(String(e));
    }
  };

  const deleteActiveCategory = async (): Promise<void> => {
    const count = categoryCounts.get(activeCategory) || 0;
    if (!count || deletingCategory) return;
    const confirmed = window.confirm(
      activeCategory === "all"
        ? tr(`Clear all ${count} sessions? This cannot be undone.`, `清空全部 ${count} 个会话？此操作无法撤销。`)
        : tr(
            `Clear ${count} sessions in category "${activeCategoryLabel}"? This cannot be undone.`,
            `清空“${activeCategoryLabel}”分类下的 ${count} 个会话？此操作无法撤销。`,
          ),
    );
    if (!confirmed) {
      return;
    }

    setError("");
    setNotice("");
    setDeletingCategory(true);
    try {
      // Gather every matching page before deleting, so page offsets cannot shift.
      const targets = new Set<string>();
      let targetPage = 1;
      while (true) {
        const result = await api.getHistorySummaries(userId, targetPage, 100, activeCategory);
        if (!isApiSuccess(result)) throw new Error(result.result_message || "Failed to load history");
        result.sessions.forEach((session) => targets.add(session.id));
        if (result.page * result.page_size >= result.total) break;
        targetPage += 1;
      }
      for (const id of targets) {
        const result = await api.deleteHistory(userId, id);
        if (!isApiSuccess(result)) throw new Error(result.result_message || "Failed to delete history");
      }
      setNotice(tr("Category deleted", "分类已删除"));
      await refreshSessions();
    } catch (e) {
      setError(String(e));
    } finally {
      setDeletingCategory(false);
    }
  };

  return (
    <div className="history-classified-page">
      <section className="card history-browser-card">
        <div className="tab-header history-toolbar">
          <input className="wide-input" value={query} onChange={(e) => { setPage(1); setQuery(e.target.value); }} placeholder={tr("Filter history", "筛选历史")} />
          {!projectId && projects.length > 0 && <Select aria-label={tr("Filter by project", "按项目筛选")} value={projectFilter}
            onChange={(value) => { setPage(1); setProjectFilter(value); }}
            options={[{ value: "", label: tr("All projects", "全部项目") }, ...projects.map(({ id, name }) => ({ value: id, label: name }))]} />}
          <button disabled={loading} onClick={() => void refreshSessions()}>{tr("Refresh", "刷新")}</button>
          {!projectScope && <button className="btn-danger" disabled={loading || deletingCategory || (categoryCounts.get(activeCategory) || 0) === 0} onClick={() => void deleteActiveCategory()}>
            {deletingCategory
              ? tr("Clearing...", "清空中...")
              : activeCategory === "all"
                ? tr("Clear All", "清空全部")
                : tr("Clear Category Records", "清空分类记录")}
          </button>}
        </div>

        {!projectId && <div className="history-category-summary">
          {tr("Current category", "当前分类")}: {activeCategoryLabel} · {categoryCounts.get(activeCategory) || 0} {tr("sessions", "个会话")}
        </div>}

        <div className="history-classified-grid" style={projectId ? { gridTemplateColumns: "minmax(0, 1fr)" } : undefined}>
          {!projectId && <aside className="history-category-bar">
            <form
              className="history-category-add"
              onSubmit={(event) => {
                event.preventDefault();
                addCategory();
              }}
            >
              <input value={newCategoryName} onChange={(event) => setNewCategoryName(event.target.value)} placeholder={tr("New category", "新分类")} />
              <div className="history-category-actions">
                <button className="btn-primary" type="submit">
                  {tr("Add", "添加")}
                </button>
                <button className="btn-danger" type="button" disabled={activeCategory === "all"} onClick={removeActiveCategory}>
                  {tr("Delete Category", "删除分类")}
                </button>
              </div>
            </form>

            <div className="history-category-list">
              {historyCategories.map((category) => (
                <button key={category.value} className={`history-category-item ${activeCategory === category.value ? "active" : ""}`} onClick={() => changeCategory(category.value)}>
                  <span className="history-category-icon">{categoryIcon(category.value)}</span>
                  <span>{tr(category.labelEn, category.labelZh)}</span>
                  <span className="soft-badge">{categoryCounts.get(category.value) || 0}</span>
                </button>
              ))}
            </div>
          </aside>}

          <div className="history-results">
            <div className="history-session-list" aria-busy={loading}>
              {loading && <p className="hint">{tr("Loading...", "加载中...")}</p>}
              {!loading && sessions.map((session) => {
                const isWechat = session.isWechat;
                const category = MEMORY_DOMAINS.find((item) => item.value === session.category);
                const project = projects.find((item) => item.id === session.project_id);
                return (
                  <article key={session.id} className="history-session-card">
                    <div>
                      <strong>{session.title || tr("Untitled session", "未命名会话")}</strong>
                      <p>
                        {session.recordCount} {tr("records", "条记录")} · {prettyTime(session.updatedAt, tr("No time", "无时间"))}
                      </p>
                      {isWechat && <span className="soft-badge">{tr("WeChat", "微信")}</span>}
                      {category && <span className="soft-badge">{tr(category.labelEn, category.labelZh)}</span>}
                      {!projectId && project && <span className="soft-badge">{project.name}</span>}
                    </div>
                    <div className="button-row compact">
                      <button
                        className="btn-primary"
                        disabled={Boolean(openingSession) || deletingCategory}
                        onClick={() => void openSession(session)}
                      >
                        {openingSession === session.id ? tr("Loading...", "加载中...") : tr("Open", "打开")}
                      </button>
                      <button disabled={!session.recordCount || deletingCategory || Boolean(openingSession)} onClick={() => void chooseBranch(session.id)}>
                        {tr("Branch", "新建分支")}
                      </button>
                      {(projects.length > 0 || session.project_id) && <button onClick={() => {
                        setMoving(session);
                        setDestination(session.project_id || "");
                        setMoveError("");
                      }}>{tr("Move to project", "移动到项目")}</button>}
                      <button className="btn-danger" disabled={deletingCategory || Boolean(openingSession)} onClick={() => void deleteSession(session)}>
                        {tr("Delete", "删除")}
                      </button>
                    </div>
                  </article>
                );
              })}
              {!loading && !sessions.length && <p className="tool-empty">{tr("No sessions matched this category or filter.", "没有匹配该分类或筛选条件的会话。")}</p>}
            </div>
            <ListPagination page={page} pageSize={pageSize} total={total} disabled={loading || deletingCategory} tr={tr} onChange={(nextPage, nextSize) => { setPage(nextPage); setPageSize(nextSize); }} />
          </div>
        </div>
        {error && <p className="error-text">{error}</p>}
        {notice && <p className="ok-text">{notice}</p>}
      </section>
      <Modal open={!!moving} destroyOnHidden title={tr("Move conversation to project", "移动会话到项目")} onCancel={() => { if (!moveBusy) setMoving(undefined); }}
        okText={tr("Save", "保存")} confirmLoading={moveBusy} onOk={() => void moveSession()}>
        {moveError && <Alert type="error" message={moveError} />}
        <Select aria-label={tr("Project", "项目")} value={destination} onChange={setDestination} style={{ width: "100%" }}
          options={[{ value: "", label: tr("No project", "无项目") }, ...projects.map(({ id, name }) => ({ value: id, label: name }))]} />
      </Modal>
      <Modal open={!!branch} title={tr("Branch from a message", "从消息新建分支")} onCancel={() => setBranch(undefined)}
        okText={tr("Create branch", "创建分支")} confirmLoading={branchBusy} okButtonProps={{ disabled: !branchPoint }}
        onOk={() => void createBranch()}>
        <Space direction="vertical" style={{ width: "100%" }}>
          {branchError && <Alert type="error" message={branchError} />}
          <Select aria-label={tr("Last message to include", "保留到哪一条消息")} value={branchPoint} onChange={setBranchPoint}
            style={{ width: "100%" }} options={(branch?.points || []).map((point) => ({
              value: point.id, label: `${point.type === "final_result" ? tr("Agent", "智能体") : tr("User", "用户")} · ${point.text}`,
            }))} />
          <Checkbox checked={branchArtifacts} onChange={(event) => setBranchArtifacts(event.target.checked)}>
            {tr("Include earlier sandbox files", "继承此前生成的沙箱文件")}
          </Checkbox>
          {branch?.before && <Button disabled={branchBusy} onClick={async () => {
            setBranchBusy(true);
            try {
              const page = await api.branchPoints(branch.session, branch.before || "");
              setBranch((current) => current === branch ? { ...branch, points: [...page.points, ...branch.points], before: page.before } : current);
            } catch (err) { setBranchError(String(err)); }
            finally { setBranchBusy(false); }
          }}>{tr("Load earlier messages", "加载更早的消息")}</Button>}
        </Space>
      </Modal>
    </div>
  );
}
