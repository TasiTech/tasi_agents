import { useState } from "react";
import { Alert, Button, Card, Empty, Flex, Input, Modal, Popconfirm } from "antd";
import { FolderOutlined, PlusOutlined } from "@ant-design/icons";
import type { ApiClient, ConversationProject } from "../api/client";
import type { HistoryRecord, TranslateFn } from "../types";
import HistoryPage from "./HistoryPage";

interface Props {
  api: ApiClient;
  userId: string;
  projects: ConversationProject[];
  loading: boolean;
  projectError: string;
  onProjectsChange: () => void;
  onOpenSession: (sessionId: string, records: HistoryRecord[], fresh?: boolean) => void;
  tr: TranslateFn;
}

export default function ProjectsPage({ api, userId, projects, loading, projectError, onProjectsChange, onOpenSession, tr }: Props): JSX.Element {
  const [selected, setSelected] = useState("");
  const [editing, setEditing] = useState<{ id?: string; name: string }>();
  const [error, setError] = useState("");
  const [editError, setEditError] = useState("");
  const [busy, setBusy] = useState(false);
  const project = projects.find((item) => item.id === selected) ?? projects[0];

  async function save(): Promise<void> {
    if (!editing?.name.trim()) return;
    setBusy(true);
    setEditError("");
    try {
      const saved = await api.saveProject(editing.name.trim(), editing.id);
      setSelected(saved.id);
      setEditing(undefined);
      onProjectsChange();
    } catch (err) {
      setEditError(String(err));
    } finally {
      setBusy(false);
    }
  }

  async function newConversation(projectId: string): Promise<void> {
    setBusy(true);
    setError("");
    try {
      const { session_id } = await api.createProjectSession(projectId);
      onOpenSession(session_id, [], true);
    } catch (err) {
      setError(String(err));
    } finally {
      setBusy(false);
    }
  }

  async function remove(projectId: string): Promise<void> {
    setBusy(true);
    setError("");
    try {
      await api.deleteProject(projectId);
      onProjectsChange();
    } catch (err) {
      setError(String(err));
    } finally {
      setBusy(false);
    }
  }

  function openEditor(value: { id?: string; name: string }): void {
    setEditError("");
    setEditing(value);
  }

  return <Flex vertical gap={12}>
    {(error || projectError) && <Alert type="error" showIcon message={error || projectError} />}
    <div className="conversation-projects">
      <Card size="small" className="conversation-project-directory">
        <Flex vertical gap={6}>
          <Button icon={<PlusOutlined />} type="primary" disabled={busy} onClick={() => openEditor({ name: "" })}>
            {tr("New project", "新建项目")}
          </Button>
          {projects.map((item) => (
            <Button className="conversation-project-item" key={item.id} icon={<FolderOutlined />}
              type={item.id === project?.id ? "default" : "text"} title={item.name} aria-pressed={item.id === project?.id}
              onClick={() => { setSelected(item.id); setError(""); }}>
              <span>{item.name}</span>
            </Button>
          ))}
        </Flex>
      </Card>
      <Flex vertical gap={12} className="conversation-project-content">
        {project ? <>
          <Flex gap={10} wrap="wrap" align="center" justify="space-between">
            <h2>{project.name}</h2>
            <Flex gap={8} wrap="wrap">
              <Button disabled={busy} onClick={() => openEditor(project)}>{tr("Rename", "重命名")}</Button>
              <Popconfirm key={project.id} title={tr(`Delete project “${project.name}”?`, `删除项目“${project.name}”？`)}
                description={tr("Its chats will remain in history.", "项目中的会话会保留在历史记录里。")}
                onConfirm={() => remove(project.id)}>
                <Button danger disabled={busy}>{tr("Delete project", "删除项目")}</Button>
              </Popconfirm>
              <Button type="primary" disabled={busy} onClick={() => void newConversation(project.id)}>
                {tr("New conversation", "新会话")}
              </Button>
            </Flex>
          </Flex>
          <HistoryPage key={project.id} projectId={project.id} projects={projects}
            api={api} userId={userId} onOpenSession={onOpenSession} tr={tr} />
        </> : !loading && <Card><Empty image={Empty.PRESENTED_IMAGE_SIMPLE}
          description={tr("Create a project to organize related conversations.", "新建项目后即可归类会话。")} /></Card>}
      </Flex>
    </div>
    <Modal open={!!editing} title={editing?.id ? tr("Rename project", "重命名项目") : tr("New project", "新建项目")}
      onCancel={() => { if (!busy) setEditing(undefined); }} onOk={() => void save()}
      okText={tr("Save", "保存")} confirmLoading={busy} okButtonProps={{ disabled: !editing?.name.trim() }}>
      <Flex vertical gap={8}>
        {editError && <Alert type="error" showIcon message={editError} />}
        <Input aria-label={tr("Project name", "项目名称")} placeholder={tr("Project name", "项目名称")}
          maxLength={100} value={editing?.name ?? ""} onChange={(event) => setEditing({ ...editing, name: event.target.value })}
          onPressEnter={() => { if (!busy) void save(); }} />
      </Flex>
    </Modal>
  </Flex>;
}
