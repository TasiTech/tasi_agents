import { useEffect, useState } from "react";
import { Popconfirm } from "antd";
import type { ApiClient, PersonalizationEdit, ReplyPreferences, UserPersonalization } from "../api/client";
import type { TranslateFn } from "../types";

function editable({ revision, enabled, suggest_from_chat, learn_from_chat, preferences }: UserPersonalization): PersonalizationEdit {
  return { revision, enabled, suggest_from_chat, learn_from_chat: learn_from_chat ?? false, preferences };
}

const fields = ["language", "detail", "format"] as const;

export default function PersonalizationSettings({ api, tr }: { api: ApiClient; tr: TranslateFn }) {
  const [profile, setProfile] = useState<UserPersonalization>();
  const [draft, setDraft] = useState<PersonalizationEdit>();
  const [busy, setBusy] = useState(true);
  const [reload, setReload] = useState(0);
  const [status, setStatus] = useState<"" | "saved" | "conflict" | "unavailable">("");

  useEffect(() => {
    let active = true;
    setBusy(true);
    setStatus("");
    void api.getPersonalization().then(next => {
      if (active) {
        setProfile(next);
        setDraft(editable(next));
      }
    }).catch(() => {
      if (active) setStatus("unavailable");
    }).finally(() => {
      if (active) setBusy(false);
    });
    return () => { active = false; };
  }, [api, reload]);

  const change = async (request: () => Promise<UserPersonalization>, keepDraft = false) => {
    setBusy(true);
    setStatus("");
    try {
      const next = await request();
      setProfile(next);
      setDraft(current => keepDraft && current ? { ...current, revision: next.revision } : editable(next));
      setStatus("saved");
    } catch (error) {
      setStatus(String(error).includes("HTTP 409") ? "conflict" : "unavailable");
    } finally {
      setBusy(false);
    }
  };

  const labels = { language: tr("Reply language", "回复语言"), detail: tr("Answer detail", "详略程度"), format: tr("Answer format", "回答格式") };
  const choices = {
    language: { Chinese: tr("Chinese", "中文"), English: tr("English", "英文"), Cantonese: tr("Cantonese", "粤语") },
    detail: { brief: tr("Brief", "简洁"), balanced: tr("Balanced", "适中"), detailed: tr("Detailed", "详细") },
    format: { paragraphs: tr("Paragraphs", "段落"), bullets: tr("Bullet points", "列表"), table: tr("Table when suitable", "适合时用表格") },
  };
  const suggestions = profile?.suggestions;
  const pending = suggestions ? fields.filter(field => suggestions[field]) : [];
  const learned = fields.filter(field => profile?.learned?.[field]);
  const topics = profile?.frequent_topics ?? [];
  const topicLabels = {
    software: tr("Software development", "软件开发"),
    operations: tr("Operations", "系统运维"),
    knowledge: tr("Knowledge management", "知识库"),
    documents: tr("Documents and slides", "文档与演示"),
    data: tr("Data analysis", "数据分析"),
  };
  const changed = profile && draft && JSON.stringify(editable(profile)) !== JSON.stringify(draft);

  function setPreference<K extends keyof PersonalizationEdit["preferences"]>(key: K, value: PersonalizationEdit["preferences"][K]) {
    setDraft(current => current && { ...current, preferences: { ...current.preferences, [key]: value } });
    setStatus("");
  }

  function applySuggestion(key: keyof ReplyPreferences) {
    if (!suggestions) return;
    setDraft(current => current && { ...current, preferences: { ...current.preferences, [key]: suggestions[key] } });
    setStatus("");
  }

  return (
    <section className="card settings-panel">
      <div className="settings-card-header">
        <h3>{tr("User profile", "用户画像")}</h3>
        <div className="settings-header-actions">
          <button type="button" disabled={busy} onClick={() => setReload(value => value + 1)}>{tr("Reload", "重新加载")}</button>
          <button type="button" className="btn-primary" disabled={busy || !changed}
            onClick={() => draft && void change(() => api.savePersonalization(draft))}>
            {tr("Save profile", "保存画像")}
          </button>
        </div>
      </div>
      {draft && profile && (
        <>
          <div className="settings-form-grid">
            <label className="checkbox-line">
              <input type="checkbox" checked={draft.enabled} disabled={busy}
                onChange={event => setDraft({ ...draft, enabled: event.target.checked })} />
              {tr("Use my profile in chat", "在对话中使用画像")}
            </label>
            <label className="checkbox-line">
              <input type="checkbox" checked={draft.learn_from_chat} disabled={busy || !draft.enabled}
                onChange={event => setDraft({ ...draft, learn_from_chat: event.target.checked })} />
              {tr("Learn from my chats", "从对话自动积累画像")}
            </label>
            {draft.learn_from_chat && <small className="wide-field muted">{tr(
              "After you save, chats can learn reply preferences and work topics from repeated requests. Manual preferences take priority.",
              "保存后，系统会从多次会话中学习回复偏好和常用场景。手动设置优先。",
            )}</small>}
            <label>
              {tr("Preferred name", "称呼偏好")}
              <input maxLength={48} value={draft.preferences.name} disabled={busy}
                onChange={event => setPreference("name", event.target.value)} />
            </label>
            <label>
              {labels.language}
              <select value={draft.preferences.language || ""} disabled={busy}
                onChange={event => setPreference("language", (event.target.value || null) as ReplyPreferences["language"])}>
                <option value="">{tr("Automatic", "自动")}</option>
                {Object.entries(choices.language).map(([value, label]) => <option key={value} value={value}>{label}</option>)}
              </select>
            </label>
            <label>
              {labels.detail}
              <select value={draft.preferences.detail || ""} disabled={busy}
                onChange={event => setPreference("detail", (event.target.value || null) as ReplyPreferences["detail"])}>
                <option value="">{tr("Automatic", "自动")}</option>
                {Object.entries(choices.detail).map(([value, label]) => <option key={value} value={value}>{label}</option>)}
              </select>
            </label>
            <label>
              {labels.format}
              <select value={draft.preferences.format || ""} disabled={busy}
                onChange={event => setPreference("format", (event.target.value || null) as ReplyPreferences["format"])}>
                <option value="">{tr("Automatic", "自动")}</option>
                {Object.entries(choices.format).map(([value, label]) => <option key={value} value={value}>{label}</option>)}
              </select>
            </label>
            <label className="wide-field">
              {tr("Work context", "工作场景")}
              <textarea rows={2} maxLength={300} value={draft.preferences.work_context} disabled={busy}
                placeholder={tr("For example, internal IT operations", "例如，企业内部系统运维")}
                onChange={event => setPreference("work_context", event.target.value)} />
              <small>{tr("When enabled, this context is sent to the model configured for your chat.", "启用后，此处的背景信息会随聊天请求发送给所配置的模型。")}</small>
            </label>
          </div>
          {(profile.learn_from_chat || learned.length > 0 || topics.length > 0) && (
            <div className="settings-save-row">
              <h4>{tr("Learned from chat", "自动积累的画像")}</h4>
              {learned.length === 0 && topics.length === 0 && (
                <p className="muted">{tr("No consistent preferences or work topics yet.", "暂未发现稳定的偏好或常用场景。")}</p>
              )}
              {learned.map(field => (
                <div key={field}>{labels[field]} · {(choices[field] as Record<string, string>)[profile.learned[field] || ""]}</div>
              ))}
              {topics.length > 0 && <p>{tr("Frequent work topics", "常用场景")} · {topics.map(topic => topicLabels[topic]).join(tr(", ", "、"))}</p>}
              <Popconfirm title={tr("Clear preferences and topics learned from chats?", "清除自动积累的偏好和常用场景？")}
                okText={tr("Clear", "清空")} cancelText={tr("Cancel", "取消")} disabled={busy}
                onConfirm={() => change(() => api.clearPersonalizationLearning(profile.revision), true)}>
                <button type="button" disabled={busy}>{tr("Clear learning history", "清除学习记录")}</button>
              </Popconfirm>
            </div>
          )}
          {pending.length > 0 && suggestions && (
            <div className="settings-save-row">
              <h4>{tr("Suggestions to review", "待确认的偏好建议")}</h4>
              <p className="muted">{tr("Apply suggestions to the form and save to use them in chat.", "将建议填入表单，保存后生效。")}</p>
              {pending.map(field => (
                <div className="toolbar-row" key={field}>
                  <span>{labels[field]} · {(choices[field] as Record<string, string>)[suggestions[field] || ""]}</span>
                  <button type="button" disabled={busy || draft.preferences[field] === suggestions[field]}
                    onClick={() => applySuggestion(field)}>{tr("Apply", "采用")}</button>
                </div>
              ))}
              <button type="button" disabled={busy} onClick={() => void change(() => api.dismissPersonalizationSuggestions(profile.revision), true)}>
                {tr("Dismiss suggestions", "忽略建议")}
              </button>
            </div>
          )}
          <div className="toolbar-row settings-save-row">
            <Popconfirm title={tr("Clear your entire profile and learning history?", "清空画像和所有学习记录？")}
              okText={tr("Clear", "清空")} cancelText={tr("Cancel", "取消")} disabled={busy || !profile.revision}
              onConfirm={() => change(() => api.clearPersonalization(profile.revision))}>
              <button type="button" disabled={busy || !profile.revision}>{tr("Clear profile", "清空画像")}</button>
            </Popconfirm>
          </div>
        </>
      )}
      {status === "saved" && <p role="status">{tr("Changes saved.", "更改已保存。")}</p>}
      {status === "conflict" && <p className="error-text" role="alert">{tr("The profile changed in another tab. Reload before saving again.", "画像已在其他页面修改，请重新加载后再保存。")}</p>}
      {status === "unavailable" && <p className="error-text" role="alert">{tr("The profile is temporarily unavailable. Try again.", "暂时无法读取或保存画像，请重试。")}</p>}
    </section>
  );
}
