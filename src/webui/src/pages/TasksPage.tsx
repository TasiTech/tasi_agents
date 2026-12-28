import { useCallback, useEffect, useMemo, useState } from "react";
import { ApiClient } from "../api/client";
import type { ScheduledTask, ScheduledTaskCreateRequest, ScheduledTaskType, TranslateFn } from "../types";

interface TasksPageProps {
  api: ApiClient;
  userId: string;
  tr: TranslateFn;
}

const WEEKDAYS = [
  { value: 1, en: "Mon", zh: "周一" },
  { value: 2, en: "Tue", zh: "周二" },
  { value: 3, en: "Wed", zh: "周三" },
  { value: 4, en: "Thu", zh: "周四" },
  { value: 5, en: "Fri", zh: "周五" },
  { value: 6, en: "Sat", zh: "周六" },
  { value: 0, en: "Sun", zh: "周日" },
];

function toDateTimeLocal(date: Date): string {
  const offsetMs = date.getTimezoneOffset() * 60_000;
  return new Date(date.getTime() - offsetMs).toISOString().slice(0, 16);
}

function formatDateTime(value: string | undefined, fallback: string): string {
  if (!value) {
    return fallback;
  }
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) {
    return value;
  }
  return date.toLocaleString();
}

function padTime(value: number | undefined): string {
  return String(value ?? 0).padStart(2, "0");
}

function parseMonthDays(value: string): number[] {
  return value
    .split(/[\s,，]+/)
    .map((item) => Number(item.trim()))
    .filter((item) => Number.isInteger(item) && item >= 1 && item <= 31);
}

function scheduleLabel(task: ScheduledTask, tr: TranslateFn): string {
  if (task.customCron) {
    return `Cron ${task.customCron}`;
  }
  const hour = padTime(task.scheduleHour ?? 9);
  const minute = padTime(task.scheduleMinute ?? 0);
  if (task.scheduleType === "once") {
    return tr("Once at", "一次执行") + " " + formatDateTime(task.runAt, "");
  }
  if (task.scheduleType === "interval") {
    return tr("Every", "每隔") + ` ${task.intervalMinutes ?? 60} ` + tr("minutes", "分钟");
  }
  if (task.scheduleType === "daily") {
    return tr("Daily", "每天") + ` ${hour}:${minute}`;
  }
  if (task.scheduleType === "weekly") {
    const names = (task.scheduleWeekdays || [])
      .map((day) => WEEKDAYS.find((item) => item.value === day))
      .filter(Boolean)
      .map((item) => (item ? tr(item.en, item.zh) : ""))
      .join(", ");
    return tr("Weekly", "每周") + ` ${names || tr("Mon", "周一")} ${hour}:${minute}`;
  }
  const days = (task.scheduleMonthDays || [1]).join(", ");
  return tr("Monthly", "每月") + ` ${days} ${hour}:${minute}`;
}

function taskStatusLabel(task: ScheduledTask, tr: TranslateFn): string {
  if (task.isRunning || task.status === "running") {
    return tr("Running", "运行中");
  }
  if (!task.enabled) {
    return tr("Paused", "已暂停");
  }
  if (task.lastError) {
    return tr("Failed", "失败");
  }
  return tr("Enabled", "已启用");
}

export default function TasksPage({ api, userId, tr }: TasksPageProps): JSX.Element {
  const [tasks, setTasks] = useState<ScheduledTask[]>([]);
  const [defaultTimezone, setDefaultTimezone] = useState("");
  const [agents, setAgents] = useState<string[]>(["loop_agent"]);
  const [name, setName] = useState("");
  const [prompt, setPrompt] = useState("");
  const [scheduleType, setScheduleType] = useState<ScheduledTaskType>("daily");
  const [runAt, setRunAt] = useState(() => toDateTimeLocal(new Date(Date.now() + 60 * 60 * 1000)));
  const [intervalMinutes, setIntervalMinutes] = useState(60);
  const [scheduleHour, setScheduleHour] = useState(9);
  const [scheduleMinute, setScheduleMinute] = useState(0);
  const [scheduleWeekdays, setScheduleWeekdays] = useState<number[]>([1, 2, 3, 4, 5]);
  const [scheduleMonthDaysText, setScheduleMonthDaysText] = useState("1");
  const [agentName, setAgentName] = useState("loop_agent");
  const [sessionId, setSessionId] = useState("");
  const [executionMode, setExecutionMode] = useState("workspace");
  const [deliver, setDeliver] = useState(true);
  const [busyTaskId, setBusyTaskId] = useState("");
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  const enabledCount = useMemo(() => tasks.filter((task) => task.enabled).length, [tasks]);

  const refreshTasks = useCallback(async () => {
    setError("");
    try {
      const result = await api.listScheduledTasks(userId);
      if (result.result_code !== 0) {
        throw new Error(result.result_message || "Failed to load tasks");
      }
      setTasks(result.tasks || []);
      setDefaultTimezone(result.default_timezone || "");
    } catch (e) {
      setError(String(e));
      setTasks([]);
    }
  }, [api, userId]);

  useEffect(() => {
    void refreshTasks();
  }, [refreshTasks]);

  useEffect(() => {
    let cancelled = false;
    const loadAgents = async (): Promise<void> => {
      try {
        const result = await api.getAgents(userId);
        if (cancelled || result.result_code !== 0) {
          return;
        }
        const names = Object.keys(result.agents || {}).sort();
        const nextAgents = names.length ? names : ["loop_agent"];
        setAgents(nextAgents);
        if (!nextAgents.includes(agentName)) {
          setAgentName(nextAgents[0]);
        }
      } catch {
        if (!cancelled) {
          setAgents(["loop_agent"]);
        }
      }
    };
    void loadAgents();
    return () => {
      cancelled = true;
    };
  }, [agentName, api, userId]);

  const createTask = async (): Promise<void> => {
    setError("");
    setNotice("");
    if (!name.trim() || !prompt.trim()) {
      setError(tr("Task name and prompt are required.", "任务名称和任务内容必填。"));
      return;
    }
    const monthDays = parseMonthDays(scheduleMonthDaysText);
    if (scheduleType === "monthly" && monthDays.length === 0) {
      setError(tr("Enter at least one valid month day from 1 to 31.", "请至少输入一个 1-31 的有效日期。"));
      return;
    }

    const payload: ScheduledTaskCreateRequest = {
      name: name.trim(),
      prompt: prompt.trim(),
      scheduleType,
      runAt,
      intervalMinutes,
      scheduleHour,
      scheduleMinute,
      scheduleWeekdays,
      scheduleMonthDays: monthDays,
      agentName,
      sessionId: sessionId.trim(),
      timezone: defaultTimezone || undefined,
      deliver,
      enabled: true,
      executionMode,
    };

    try {
      const result = await api.createScheduledTask(userId, payload);
      if (result.result_code !== 0) {
        throw new Error(result.result_message || "Failed to create task");
      }
      setNotice(tr("Scheduled task created.", "定时任务已创建。"));
      setName("");
      setPrompt("");
      await refreshTasks();
    } catch (e) {
      setError(String(e));
    }
  };

  const updateEnabled = async (task: ScheduledTask): Promise<void> => {
    setBusyTaskId(task.id);
    setError("");
    setNotice("");
    try {
      const result = await api.updateScheduledTask(userId, { id: task.id, enabled: !task.enabled });
      if (result.result_code !== 0) {
        throw new Error(result.result_message || "Failed to update task");
      }
      setNotice(task.enabled ? tr("Task paused.", "任务已暂停。") : tr("Task enabled.", "任务已启用。"));
      await refreshTasks();
    } catch (e) {
      setError(String(e));
    } finally {
      setBusyTaskId("");
    }
  };

  const runNow = async (task: ScheduledTask): Promise<void> => {
    setBusyTaskId(task.id);
    setError("");
    setNotice("");
    try {
      const result = await api.runScheduledTaskNow(userId, task.id);
      if (result.result_code !== 0) {
        throw new Error(result.result_message || "Failed to run task");
      }
      setNotice(result.status === "running" ? tr("Task is already running.", "任务正在运行。") : tr("Task started.", "任务已启动。"));
      await refreshTasks();
    } catch (e) {
      setError(String(e));
    } finally {
      setBusyTaskId("");
    }
  };

  const removeTask = async (task: ScheduledTask): Promise<void> => {
    setBusyTaskId(task.id);
    setError("");
    setNotice("");
    try {
      const result = await api.deleteScheduledTask(userId, task.id);
      if (result.result_code !== 0) {
        throw new Error(result.result_message || "Failed to delete task");
      }
      setNotice(tr("Task deleted.", "任务已删除。"));
      await refreshTasks();
    } catch (e) {
      setError(String(e));
    } finally {
      setBusyTaskId("");
    }
  };

  return (
    <div className="tasks-layout">
      <section className="card task-compose-card">
        <div className="section-title-row">
          <div>
            <h3>{tr("Create Task", "创建任务")}</h3>
            <p>{tr("Run an Agent on a schedule.", "按计划调度智能体执行任务。")}</p>
          </div>
          <span className="soft-badge">{tr("Cron", "定时")}</span>
        </div>

        <div className="task-form-grid">
          <label>
            {tr("Task Name", "任务名称")}
            <input value={name} onChange={(e) => setName(e.target.value)} placeholder={tr("Daily briefing", "每日简报")} />
          </label>
          <label>
            {tr("Agent", "智能体")}
            <select value={agentName} onChange={(e) => setAgentName(e.target.value)}>
              {agents.map((agent) => (
                <option key={agent} value={agent}>
                  {agent}
                </option>
              ))}
            </select>
          </label>
          <label className="wide-field">
            {tr("Prompt", "任务内容")}
            <textarea
              value={prompt}
              onChange={(e) => setPrompt(e.target.value)}
              placeholder={tr("Describe the job the Agent should complete...", "描述智能体需要完成的任务...")}
            />
          </label>
          <label>
            {tr("Schedule", "计划类型")}{defaultTimezone ? ` · ${defaultTimezone}` : ""}
            <select value={scheduleType} onChange={(e) => setScheduleType(e.target.value as ScheduledTaskType)}>
              <option value="once">{tr("Once", "一次")}</option>
              <option value="interval">{tr("Interval", "间隔")}</option>
              <option value="daily">{tr("Daily", "每天")}</option>
              <option value="weekly">{tr("Weekly", "每周")}</option>
              <option value="monthly">{tr("Monthly", "每月")}</option>
            </select>
          </label>
          <label>
            {tr("Execution", "执行模式")}
            <select value={executionMode} onChange={(e) => setExecutionMode(e.target.value)}>
              <option value="workspace">{tr("Workspace", "工作区")}</option>
              <option value="chat">{tr("Chat", "会话")}</option>
            </select>
          </label>

          {scheduleType === "once" && (
            <label className="wide-field">
              {tr("Run At", "执行时间")}
              <input type="datetime-local" value={runAt} onChange={(e) => setRunAt(e.target.value)} />
            </label>
          )}

          {scheduleType === "interval" && (
            <label className="wide-field">
              {tr("Interval Minutes", "间隔分钟")}
              <input
                type="number"
                min={1}
                value={intervalMinutes}
                onChange={(e) => setIntervalMinutes(Math.max(1, Number(e.target.value || 1)))}
              />
            </label>
          )}

          {scheduleType !== "once" && scheduleType !== "interval" && (
            <div className="inline-fields wide-field">
              <label>
                {tr("Hour", "小时")}
                <input
                  type="number"
                  min={0}
                  max={23}
                  value={scheduleHour}
                  onChange={(e) => setScheduleHour(Math.max(0, Math.min(23, Number(e.target.value || 0))))}
                />
              </label>
              <label>
                {tr("Minute", "分钟")}
                <input
                  type="number"
                  min={0}
                  max={59}
                  value={scheduleMinute}
                  onChange={(e) => setScheduleMinute(Math.max(0, Math.min(59, Number(e.target.value || 0))))}
                />
              </label>
            </div>
          )}

          {scheduleType === "weekly" && (
            <div className="check-grid wide-field">
              {WEEKDAYS.map((weekday) => (
                <label key={weekday.value} className="check-tile">
                  <input
                    type="checkbox"
                    checked={scheduleWeekdays.includes(weekday.value)}
                    onChange={(e) =>
                      setScheduleWeekdays((current) =>
                        e.target.checked ? [...new Set([...current, weekday.value])] : current.filter((day) => day !== weekday.value),
                      )
                    }
                  />
                  <span>{tr(weekday.en, weekday.zh)}</span>
                </label>
              ))}
            </div>
          )}

          {scheduleType === "monthly" && (
            <label className="wide-field">
              {tr("Month Days", "每月日期")}
              <input value={scheduleMonthDaysText} onChange={(e) => setScheduleMonthDaysText(e.target.value)} placeholder="1, 15, 28" />
            </label>
          )}

          <label>
            {tr("Session ID", "会话 ID")}
            <input value={sessionId} onChange={(e) => setSessionId(e.target.value)} placeholder={tr("Optional", "可选")} />
          </label>
          <label className="toggle-line task-toggle">
            <input type="checkbox" checked={deliver} onChange={(e) => setDeliver(e.target.checked)} />
            <span>{tr("Write result to history", "结果写入历史")}</span>
          </label>
        </div>

        <div className="button-row">
          <button className="btn-primary" onClick={() => void createTask()}>
            {tr("Create Scheduled Task", "创建定时任务")}
          </button>
          <button onClick={() => void refreshTasks()}>{tr("Refresh", "刷新")}</button>
        </div>
        {error && <p className="error-text">{error}</p>}
        {notice && <p className="ok-text">{notice}</p>}
      </section>

      <section className="card task-list-card">
        <div className="section-title-row">
          <div>
            <h3>{tr("Task Queue", "任务列表")}</h3>
            <p>
              {tasks.length} {tr("total", "总数")} · {enabledCount} {tr("enabled", "已启用")}
            </p>
          </div>
          <button onClick={() => void refreshTasks()}>{tr("Refresh", "刷新")}</button>
        </div>

        <div className="task-board scheduled-task-board">
          {tasks.map((task) => (
            <article key={task.id} className={`task-card scheduled-task-card ${task.enabled ? "" : "muted"}`}>
              <div className="side-event-top">
                <div>
                  <strong>{task.name || task.id}</strong>
                  <span>{task.id}</span>
                </div>
                <span className={task.enabled ? "badge-ok" : "badge-muted"}>{taskStatusLabel(task, tr)}</span>
              </div>

              <p className="task-prompt">{task.prompt}</p>

              <div className="meta-row wrap">
                <span>{scheduleLabel(task, tr)}</span>
                <span>{task.agentName || "loop_agent"}</span>
                <span>{task.executionMode || "workspace"}</span>
                <span>{tr("Runs", "运行")} {task.runCount ?? 0}</span>
              </div>

              <div className="task-time-grid">
                <div>
                  <span>{tr("Next", "下次")}</span>
                  <strong>{formatDateTime(task.nextRunAt, tr("Not scheduled", "未计划"))}</strong>
                </div>
                <div>
                  <span>{tr("Last", "上次")}</span>
                  <strong>{formatDateTime(task.lastRunAt, tr("No run yet", "尚未运行"))}</strong>
                </div>
              </div>

              {task.lastError && <pre className="code-block small error">{task.lastError}</pre>}
              {!task.lastError && task.lastResult && <pre className="code-block small">{task.lastResult}</pre>}

              <div className="button-row compact">
                <button disabled={busyTaskId === task.id} onClick={() => void updateEnabled(task)}>
                  {task.enabled ? tr("Pause", "暂停") : tr("Enable", "启用")}
                </button>
                <button disabled={busyTaskId === task.id} onClick={() => void runNow(task)}>
                  {tr("Run Now", "立即运行")}
                </button>
                <button className="btn-danger" disabled={busyTaskId === task.id} onClick={() => void removeTask(task)}>
                  {tr("Delete", "删除")}
                </button>
              </div>
            </article>
          ))}
          {!tasks.length && <p className="tool-empty">{tr("No scheduled tasks yet.", "暂无定时任务。")}</p>}
        </div>
      </section>
    </div>
  );
}
