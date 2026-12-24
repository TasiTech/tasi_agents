import { useEffect, useRef, useState, type CSSProperties, type PointerEvent, type ReactNode } from "react";
import { Tag } from "antd";
import type { ApiClient } from "../api/client";
import type { LiveQueueTask, TranslateFn } from "../types";
import { extractArtifactLinks, fileLinkName } from "../utils/artifacts";
import { generatedFileFromUrl, generatedFilesInText, normalizeGeneratedLinks, type GeneratedFile } from "../utils/generatedFiles";
import { chatActionError } from "../utils/chatAvailability";
import { normalizeMarkdownForRender, renderMarkdownToHtml } from "../utils/markdown";
import { GeneratedFileCards } from "./GeneratedFiles";

interface Props {
  api: ApiClient;
  userId: string;
  sessionId: string;
  active: boolean;
  liveAgent: boolean;
  sending: boolean;
  tr: TranslateFn;
  onPreviewFile: (file: GeneratedFile) => void;
  conversationTrace: ReactNode;
  conversationTraceCount: number;
  children: ReactNode;
}

type TaskTrace = NonNullable<LiveQueueTask["trace"]>[number];
type PaneWidths = [number, number, number];
type Separator = 0 | 1;

const MIN_PANE_WIDTH = 180;
const TASK_STATUSES: Record<string, [string, string, string]> = {
  queued: ["Queued", "排队中", "gold"],
  running: ["Running", "执行中", "processing"],
  completed: ["Completed", "已完成", "success"],
  failed: ["Failed", "失败", "error"],
};

function isReasoning(entry: TaskTrace): boolean {
  return entry.data_type === "reasoning_content" || entry.label === "Reasoning";
}

function taskFailure(error: unknown, tr: TranslateFn): string {
  return chatActionError(error, tr, tr("The task did not finish. Please try again.", "任务未完成，请重试。"));
}

function taskTrace(task: LiveQueueTask, tr: TranslateFn): TaskTrace[] {
  const sections: TaskTrace[] = [];
  for (const entry of task.trace || []) {
    if ((entry.task_id && entry.task_id !== task.task_id) || !entry.content?.trim()) continue;
    const failure = entry.id === `${task.task_id}_error` && taskFailure(task.error, tr);
    if (failure) {
      sections.push({ ...entry, label: tr("Task failed", "任务失败"), content: failure });
      continue;
    }
    const previous = sections[sections.length - 1];
    if (previous && previous.title === entry.title && previous.label === entry.label && previous.data_type === entry.data_type) {
      previous.content += `${isReasoning(entry) ? "" : "\n\n"}${entry.content}`;
    } else {
      sections.push({ ...entry });
    }
  }
  return sections;
}

function traceLabel(entry: TaskTrace, tr: TranslateFn): string {
  if (entry.label === "Tool Error") return tr("Tool error", "工具错误");
  switch (entry.data_type) {
    case "tool_call": return tr("Tool call", "工具调用");
    case "tool_result": return tr("Tool result", "工具结果");
    case "workflow_status": return tr("Workflow status", "工作流状态");
    case "workflow_output": return tr("Workflow output", "工作流输出");
    case "realtime_function_call": return tr("Realtime function call", "实时函数调用");
    default: return entry.label && entry.label !== "Trace" ? entry.label : tr("Execution output", "执行输出");
  }
}

export default function LiveTaskPanel({ api, userId, sessionId, active, liveAgent, sending, tr, onPreviewFile, conversationTrace, conversationTraceCount, children }: Props): JSX.Element {
  const [tasks, setTasks] = useState<LiveQueueTask[]>([]);
  const [selected, setSelected] = useState("");
  const [collapsed, setCollapsed] = useState<Set<string>>(() => new Set());
  const [flashing, setFlashing] = useState<Set<string>>(() => new Set());
  const [widths, setWidths] = useState<PaneWidths>([2, 1, 1]);
  const statuses = useRef(new Map<string, string>());
  const layout = useRef<HTMLDivElement>(null);
  const tracePanel = useRef<HTMLElement>(null);
  const traceBody = useRef<HTMLDivElement>(null);
  const drag = useRef<{ x: number; widths: PaneWidths }>();
  const activeTask = tasks.find((task) => task.task_id === selected);
  const activeTrace = activeTask ? taskTrace(activeTask, tr).filter((entry) => !isReasoning(entry)) : [];
  const lastTrace = activeTrace[activeTrace.length - 1]?.content;
  const showPanels = active && (liveAgent || tasks.length > 0);

  useEffect(() => {
    if (!active) return;
    let cancelled = false;
    let timer: ReturnType<typeof setTimeout>;

    async function refresh(): Promise<void> {
      let delay = liveAgent ? 2500 : 5000;
      try {
        const result = await api.listLiveQueueTasks(userId, sessionId, 50);
        if (result.result_code !== 0) throw new Error(result.result_message || "Could not load Live Agent tasks");
        if (cancelled) return;
        const rows = result.tasks || [];
        const finished = rows.filter(({ task_id, status }) => {
          const previous = statuses.current.get(task_id);
          return (previous === "queued" || previous === "running") && (status === "completed" || status === "failed");
        });
        const nextStatuses = new Map(rows.map((task) => [task.task_id, task.status]));
        statuses.current = nextStatuses;
        if (finished.length) setFlashing((current) => new Set([...current, ...finished.map((task) => task.task_id)]));
        setTasks(rows);
        setSelected((current) => nextStatuses.has(current) ? current : "");
        if (sending || rows.some((task) => task.status === "queued" || task.status === "running")) delay = 1200;
      } catch {
        // Keep the last queue and retry on the next tick.
      } finally {
        if (!cancelled) timer = setTimeout(() => void refresh(), delay);
      }
    }

    void refresh();
    return () => { cancelled = true; clearTimeout(timer); };
  }, [active, api, liveAgent, sending, sessionId, userId]);

  useEffect(() => {
    const body = traceBody.current;
    if (body) body.scrollTop = body.scrollHeight;
  }, [selected, lastTrace, conversationTraceCount]);

  function measuredWidths(): PaneWidths | undefined {
    const panes = layout.current?.querySelectorAll<HTMLElement>(":scope > .chat-panel");
    if (panes?.length !== 3) return;
    return [panes[0].getBoundingClientRect().width, panes[1].getBoundingClientRect().width, panes[2].getBoundingClientRect().width];
  }

  function resize(boundary: Separator, initial: PaneWidths, delta: number): void {
    const next: PaneWidths = [...initial];
    const pairWidth = initial[boundary] + initial[boundary + 1];
    const left = Math.max(MIN_PANE_WIDTH, Math.min(pairWidth - MIN_PANE_WIDTH, initial[boundary] + delta));
    next[boundary] = left;
    next[boundary + 1] = pairWidth - left;
    setWidths(next);
  }

  function startResize(event: PointerEvent<HTMLDivElement>): void {
    if (event.button !== 0) return;
    const initial = measuredWidths();
    if (!initial) return;
    event.preventDefault();
    event.currentTarget.setPointerCapture(event.pointerId);
    drag.current = { x: event.clientX, widths: initial };
  }

  function divider(boundary: Separator, label: string): JSX.Element {
    return <div className="panel-resizer" role="separator" aria-orientation="vertical" aria-label={label} tabIndex={0}
      aria-valuenow={Math.round(100 * widths[boundary] / (widths[boundary] + widths[boundary + 1]))}
      onPointerDown={startResize} onLostPointerCapture={() => { drag.current = undefined; }}
      onPointerMove={(event) => {
        if (drag.current && event.currentTarget.hasPointerCapture(event.pointerId)) {
          resize(boundary, drag.current.widths, event.clientX - drag.current.x);
        }
      }}
      onKeyDown={(event) => {
        if (event.key !== "ArrowLeft" && event.key !== "ArrowRight") return;
        const initial = measuredWidths();
        if (!initial) return;
        event.preventDefault();
        resize(boundary, initial, event.key === "ArrowLeft" ? -24 : 24);
      }} />;
  }

  function selectTask(taskId: string): void {
    setSelected(taskId);
    if (window.matchMedia("(max-width: 1180px)").matches) tracePanel.current?.scrollIntoView({ block: "nearest" });
  }

  function toggleTask(taskId: string): void {
    setCollapsed((current) => {
      const next = new Set(current);
      if (next.has(taskId)) next.delete(taskId);
      else next.add(taskId);
      return next;
    });
  }

  return <div ref={layout} className={`chat-content-grid ${showPanels ? "live-agent-layout" : "chat-only-layout"}`}
    style={showPanels ? { "--live-chat-width": `${widths[0]}fr`, "--live-queue-width": `${widths[1]}fr`, "--live-trace-width": `${widths[2]}fr` } as CSSProperties : undefined}
    onKeyDown={(event) => { if (event.key === "Escape") setSelected(""); }}>
    {children}
    {showPanels && <>
      {divider(0, tr("Resize chat and queue", "调整聊天和队列宽度"))}
      <aside className="tool-panel queue-panel chat-panel" aria-label={tr("Live Agent task queue", "Live Agent 后台任务队列")}>
        <div className="tool-panel-header panel-header-simple">
          <div className="tool-panel-title"><strong>{tr("Task queue", "任务队列")}</strong><span>{tasks.length}</span></div>
        </div>
        <div className="tool-panel-body">
          <div className="side-list">
            {tasks.map((task) => {
              const [en, zh, color] = TASK_STATUSES[task.status] || [task.status, task.status, "default"];
              const isCollapsed = collapsed.has(task.task_id);
              const reasoning = isCollapsed ? [] : taskTrace(task, tr).filter(isReasoning);
              const errorText = task.error && taskFailure(task.error, tr);
              const output = errorText || task.result || (task.status === "completed" || task.status === "failed"
                ? tr("No output", "暂无结果内容") : tr("Waiting for output", "等待输出"));
              const files = isCollapsed ? [] : generatedFilesInText(task.result || "", api.baseUrl, userId);
              const downloads = isCollapsed ? [] : extractArtifactLinks(task.result || "", { baseUrl: api.baseUrl, userId }).downloadUrls
                .filter((url) => !generatedFileFromUrl(url, api.baseUrl, userId));
              return <article key={task.task_id}
                className={`side-event-card live-task-card ${task.status} ${isCollapsed ? "collapsed" : ""} ${selected === task.task_id ? "selected" : ""} ${flashing.has(task.task_id) ? "flash-complete" : ""}`}
                onClick={(event) => { if (event.target instanceof Element && !event.target.closest("a, button")) selectTask(task.task_id); }}
                onAnimationEnd={(event) => {
                  if (event.target === event.currentTarget) setFlashing((current) => new Set([...current].filter((id) => id !== task.task_id)));
                }}>
                <div className="live-task-card-header">
                  <button type="button" className="live-task-id" aria-pressed={selected === task.task_id}
                    onClick={() => selectTask(task.task_id)}
                    aria-label={`${tr("View trace for", "查看任务轨迹")} ${task.name || task.task_id}`} title={task.task_id}>
                    <strong>{tr("Task ID", "任务 ID")}</strong><code>{task.task_id}</code>
                  </button>
                  <Tag color={color}>{tr(en, zh)}</Tag>
                  <button type="button" className="live-task-collapse-button" aria-expanded={!isCollapsed}
                    aria-label={isCollapsed ? tr("Expand task", "展开任务") : tr("Collapse task", "折叠任务")}
                    onClick={() => toggleTask(task.task_id)}>
                    {isCollapsed ? "+" : "−"}
                  </button>
                </div>
                <div className={`queue-io-block${isCollapsed ? " compact" : ""}`}>
                  <strong>{tr("Input", "输入")}</strong><p>{task.task}</p>
                </div>
                {reasoning.length > 0 && <div className="queue-io-block">
                  <strong>{tr("Reasoning", "推理过程")}</strong>
                  <pre className="process-content" tabIndex={0} aria-label={tr("Reasoning", "推理过程")}>{reasoning.map((entry) => entry.content).join("\n\n")}</pre>
                </div>}
                <div className={`queue-io-block${isCollapsed ? " compact" : ""}`}>
                  <strong>{tr("Output", "输出")}</strong>
                  {isCollapsed || task.error || !task.result ? <p>{output}</p> : <div className="queue-output-markdown markdown-content"
                    dangerouslySetInnerHTML={{ __html: renderMarkdownToHtml(normalizeMarkdownForRender(normalizeGeneratedLinks(task.result, api.baseUrl, userId, Boolean(files.length)))) }} />}
                </div>
                <GeneratedFileCards files={files} baseUrl={api.baseUrl} userId={userId} tr={tr} onPreview={onPreviewFile} />
                {downloads.length > 0 && <div className="artifact-actions">
                  {downloads.map((url) => <a key={url} href={url} target="_blank" rel="noreferrer">
                    {tr("Download", "下载")} {fileLinkName(url, api.baseUrl, tr("File", "文件"))}
                  </a>)}
                </div>}
              </article>;
            })}
            {tasks.length === 0 && <p className="tool-empty">{tr("No queued tasks", "暂无后台任务")}</p>}
          </div>
        </div>
      </aside>
      {divider(1, tr("Resize queue and trace", "调整队列和轨迹宽度"))}
      <aside ref={tracePanel} className="tool-panel trace-panel chat-panel" aria-label={tr("Execution trace", "执行轨迹")}>
        <div className="tool-panel-header panel-header-simple">
          <div className="tool-panel-title">
            <strong>{tr("Execution trace", "执行轨迹")}</strong><span>{activeTask ? activeTrace.length : conversationTraceCount}</span>
          </div>
          {activeTask && <button type="button" className="live-task-trace-reset" onClick={() => setSelected("")}>{tr("Chat trace", "会话轨迹")}</button>}
        </div>
        <div className="tool-panel-body" ref={traceBody}>
          {activeTask && <strong className="live-task-trace-title">{activeTask.name || activeTask.task_id}</strong>}
          {activeTask && activeTrace.length > 0 ? <div className="side-list">
            {activeTrace.map((entry, index) => <div className="side-event-card" key={entry.id || index}>
              <div className="side-event-top"><strong>{traceLabel(entry, tr)}</strong><span>{entry.title || activeTask.agent_name}</span></div>
              <pre className="live-queue-trace process-content" tabIndex={0} aria-label={traceLabel(entry, tr)}>{entry.content}</pre>
            </div>)}
          </div> : !activeTask && conversationTraceCount > 0 ? conversationTrace :
            <p className="tool-empty">{activeTask ? tr("No trace for this task yet", "该任务暂无轨迹") : tr("No conversation trace yet", "暂无会话轨迹")}</p>}
        </div>
      </aside>
    </>}
  </div>;
}
