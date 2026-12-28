import { useEffect, useRef, useState } from "react";
import { Alert, Button, Card, Space } from "antd";
import { RunStoppedError, type ApiClient } from "../api/client";
import type { ChatRun, ToolApproval } from "../api/runtimeTypes";
import type { TranslateFn } from "../types";
import { appendRecoveredChunk, emptyReply, type RecoveredRun, type RecoveredTurn } from "../utils/replyTimeline";
import { chatActionError } from "../utils/chatAvailability";

interface Props {
  api: ApiClient; userId: string; sessionId: string; active: boolean; streamingInMain: boolean;
  onBusy: (busy: boolean) => void; onComplete: () => Promise<boolean>; tr: TranslateFn;
  onReplay: (run: RecoveredRun | undefined) => void;
}

export default function BackgroundRunPanel({ api, userId, sessionId, active, streamingInMain, onBusy, onComplete, tr, onReplay }: Props): JSX.Element | null {
  const [approvals, setApprovals] = useState<ToolApproval[]>([]);
  const [error, setError] = useState<{ action: "approval" | "run"; cause: unknown }>();
  const [deciding, setDeciding] = useState("");
  const [latest, setLatest] = useState<ChatRun>();
  const completed = useRef("");

  useEffect(() => {
    if (!active) return;
    let disposed = false;
    let controller: AbortController | undefined;
    let following = "";
    let pendingHistory = "";
    let timer: ReturnType<typeof setTimeout>;
    setApprovals([]); setError(undefined);
    const poll = async (): Promise<void> => {
      try {
        const [result, review] = await Promise.all([api.getRuns(userId, sessionId), api.getApprovals(userId, sessionId)]);
        if (disposed) return;
        setApprovals(review.approvals);
        setLatest(result.runs[0]);
        const current = result.runs.find((row) => ["running", "waiting_approval", "cancelling"].includes(row.status));
        const stopping = result.runs.find((row) => row.status === "cancelled" && row.worker_done === false);
        onBusy(Boolean(current || stopping));
        // A disconnected stream may finish while offline. Reconcile on the
        // next successful poll without resubmitting the user's message.
        if (!current && !following && pendingHistory) {
          const finished = result.runs.find(row => row.id === pendingHistory);
          if (finished && ["failed", "interrupted"].includes(finished.status)) {
            setError({ action: "run", cause: finished.error });
            pendingHistory = "";
          } else if (await onComplete() && !disposed) {
            pendingHistory = "";
            onReplay(undefined);
          }
        }
        if (disposed) return;
        if (current && !streamingInMain && following !== current.id && completed.current !== current.id) {
          following = current.id;
          if (pendingHistory !== current.id) onReplay(undefined);
          pendingHistory = current.id;
          controller = new AbortController();
          let turns: RecoveredTurn[] = [{ reply: emptyReply }];
          void api.followRun(current.id, (response) => {
            if (disposed || following !== current.id) return;
            const next = appendRecoveredChunk(turns, response);
            if (next === turns) return;
            turns = next;
            onReplay({ id: current.id, created: current.created, historyStartedAt: current.history_started_at, turns });
          }, controller.signal).then(async () => {
            if (disposed || following !== current.id) return;
            completed.current = current.id;
            if (await onComplete() && !disposed && following === current.id) {
              pendingHistory = "";
              onReplay(undefined);
            }
          }).catch((err: unknown) => {
            if (!disposed && following === current.id && err instanceof RunStoppedError) {
              pendingHistory = "";
              completed.current = current.id;
              setError({ action: "run", cause: err });
            }
          }).finally(() => { if (!disposed && following === current.id) following = ""; });
        }
      } catch { /* Leave the current task and approvals visible until the next poll. */ }
      finally { if (!disposed) timer = setTimeout(() => void poll(), 1500); }
    };
    void poll();
    return () => { disposed = true; clearTimeout(timer); controller?.abort(); onBusy(false); onReplay(undefined); };
  }, [api, userId, sessionId, active, streamingInMain, onBusy, onComplete, onReplay]);

  const decide = async (id: string, value: "approve" | "reject" | "allow_chat"): Promise<void> => {
    setDeciding(id); setError(undefined);
    try { await api.decideTool(id, value); setApprovals((items) => items.filter((item) => item.id !== id)); }
    catch (cause) { setError({ action: "approval", cause }); }
    finally { setDeciding(""); }
  };
  const failureMessage = error && chatActionError(error.cause, tr, error.action === "approval"
    ? tr("Could not confirm your decision. Check the approval and try again.", "审批结果未确认，请检查审批状态后重试。")
    : tr("The task did not finish. Please try again.", "任务未完成，请重试。"));
  const queued = latest?.pending_followups || [];
  if (!active || (!approvals.length && !error && !queued.length)) return null;
  return <Space direction="vertical" style={{ width: "100%", marginBottom: 12 }}>
    {failureMessage && <Alert type="error" message={failureMessage} closable onClose={() => setError(undefined)} />}
    {queued.length > 0 && <div className="chat-queued-followups" role="status">
      <strong>{latest && ["running", "waiting_approval"].includes(latest.status)
        ? tr("Input added to the active task", "已追加到当前任务") : tr("Unapplied input", "未应用的追加消息")}</strong>
      <ul>{queued.map(({ id, text }) => <li key={id}>{text}</li>)}</ul>
    </div>}
    {approvals.map((item) => <Card size="small" key={item.id} title={`${tr("Review tool call", "审批工具调用")}: ${item.tool}`}>
      <pre style={{ whiteSpace: "pre-wrap", maxHeight: 240, overflow: "auto" }}>{JSON.stringify(item.arguments, null, 2)}</pre>
      <Space wrap>
        <Button type="primary" disabled={Boolean(deciding)} loading={deciding === item.id} onClick={() => void decide(item.id, "approve")}>{tr("Approve once", "允许本次")}</Button>
        {item.allow_chat !== false && <Button disabled={Boolean(deciding)} onClick={() => void decide(item.id, "allow_chat")}>{tr("Remember for this chat", "本会话记住授权")}</Button>}
        <Button danger disabled={Boolean(deciding)} onClick={() => void decide(item.id, "reject")}>{tr("Reject", "拒绝")}</Button>
      </Space>
    </Card>)}
  </Space>;
}
