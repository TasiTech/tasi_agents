import { useCallback, useEffect, useState } from "react";
import { Alert, Button, Card, Input, List, Popconfirm, Select, Space, Table, Typography } from "antd";
import type { ApiClient } from "../api/client";
import type { ShareKind, Team, TeamDetail } from "../api/collabTypes";
import type { TranslateFn } from "../types";

export default function TeamsPage({ api, userId, tr }: { api: ApiClient; userId: string; tr: TranslateFn }): JSX.Element {
  const [teams, setTeams] = useState<Team[]>([]);
  const [selected, setSelected] = useState("");
  const [detail, setDetail] = useState<TeamDetail>();
  const [newTeam, setNewTeam] = useState("");
  const [member, setMember] = useState("");
  const [kind, setKind] = useState<ShareKind>("agent");
  const [resource, setResource] = useState<string>();
  const [available, setAvailable] = useState<Record<ShareKind, string[]>>({ agent: [], prompt: [], kb: [] });
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  const load = useCallback(async () => {
    const data = await api.listTeams();
    setTeams(data.teams);
    setSelected((current) => data.teams.some((team) => team.id === current) ? current : data.teams[0]?.id || "");
  }, [api]);

  useEffect(() => { void load().catch((err: unknown) => setError(String(err))); }, [load]);
  useEffect(() => {
    let live = true;
    setDetail(undefined);
    if (selected) void api.teamDetails(selected).then((data) => { if (live) setDetail(data); }).catch((err: unknown) => {
      if (live) setError(String(err));
    });
    return () => { live = false; };
  }, [api, selected]);

  useEffect(() => {
    void Promise.all([api.getAgents(userId), api.listKbs(userId)]).then(([agents, bases]) => {
      setAvailable({
        agent: Object.entries(agents.agents).map(([name, config]) => String(config._config_key || name)),
        prompt: [],
        kb: bases.kb_ids,
      });
    }).catch((err: unknown) => setError(String(err)));
  }, [api, userId]);

  async function change(action: () => Promise<void>): Promise<void> {
    setBusy(true);
    setError("");
    setNotice("");
    try { await action(); }
    catch (err) { setError(String(err)); }
    finally { setBusy(false); }
  }

  const labels = { agent: "Agent", prompt: "Prompt", kb: tr("Knowledge base", "知识库") };
  return <Space direction="vertical" style={{ width: "100%" }} size="middle">
    {error && <Alert type="error" message={error} />}
    {notice && <Alert type="success" message={notice} />}
    <Space wrap>
      <Select value={selected || undefined} placeholder={tr("Choose a team", "选择团队")} disabled={busy} style={{ minWidth: 200 }}
        options={teams.map((team) => ({ value: team.id, label: team.name }))} onChange={setSelected} />
      <Input placeholder={tr("New team name", "新团队名称")} value={newTeam} maxLength={100} onChange={(event) => setNewTeam(event.target.value)} />
      <Button disabled={!newTeam.trim()} loading={busy} onClick={() => void change(async () => {
        const team = await api.createTeam(newTeam.trim());
        setNewTeam("");
        await load();
        setSelected(team.id);
      })}>{tr("Create team", "创建团队")}</Button>
    </Space>
    {detail && <>
      <Card title={tr("Members", "团队成员")} size="small">
        {detail.owner === userId && <Space wrap>
          <Input placeholder={tr("User ID or username", "用户 ID 或用户名")} value={member} onChange={(event) => setMember(event.target.value)} />
          <Button disabled={!member.trim()} loading={busy} onClick={() => void change(async () => {
            await api.changeTeamMember(detail.id, member.trim(), true);
            setMember("");
            setDetail(await api.teamDetails(detail.id));
          })}>{tr("Add member", "添加成员")}</Button>
        </Space>}
        <List size="small" dataSource={detail.members} renderItem={(account) => <List.Item actions={detail.owner === userId && account !== detail.owner ? [
          <Popconfirm key="remove" title={tr("Remove this member?", "移除此成员？")} onConfirm={() => change(async () => {
            await api.changeTeamMember(detail.id, account, false);
            setDetail(await api.teamDetails(detail.id));
          })}><Button size="small" danger>{tr("Remove", "移除")}</Button></Popconfirm>,
        ] : []}>{account}{account === detail.owner && ` · ${tr("Owner", "所有者")}`}</List.Item>} />
      </Card>
      <Card title={tr("Shared resources", "共享资源")} size="small">
        <Space wrap style={{ marginBottom: 12 }}>
          <Select style={{ minWidth: 120 }} value={kind} onChange={(value) => { setKind(value); setResource(undefined); }}
            options={[{ value: "agent", label: labels.agent }, { value: "kb", label: labels.kb }]} />
          <Select showSearch style={{ minWidth: 225 }} placeholder={tr("Choose one of your resources", "选择自己的资源")} value={resource}
            options={available[kind].map((value) => ({ value }))} onChange={setResource} />
          <Button disabled={!resource} loading={busy} type="primary" onClick={() => void change(async () => {
            if (!resource) return;
            await api.shareWithTeam(detail.id, kind, resource);
            setDetail(await api.teamDetails(detail.id));
          })}>{tr("Share", "共享")}</Button>
        </Space>
        <Table size="small" rowKey="id" dataSource={detail.items} pagination={{ pageSize: 10 }} scroll={{ x: 560 }} columns={[
          { title: tr("Resource", "资源"), dataIndex: "name" },
          { title: tr("Type", "类型"), dataIndex: "kind", render: (value: ShareKind) => labels[value] },
          { title: tr("Publisher", "发布者"), dataIndex: "owner" },
          { title: tr("Action", "操作"), render: (_, item) => <Space wrap>
            {item.kind === "kb" ? <Typography.Text copyable={{ text: item.id }}>{tr("Copy search ID", "复制检索 ID")}</Typography.Text> : (
              <Button size="small" disabled={busy} onClick={() => void change(async () => {
                const result = await api.copyTeamResource(detail.id, item.id);
                setNotice(`${tr("Copied to your workspace", "已复制到个人工作区")} · ${result.name}`);
              })}>{tr("Copy to my workspace", "复制到我的工作区")}</Button>
            )}
            {[detail.owner, item.owner].includes(userId) && <Popconfirm title={tr("Remove this share?", "停止共享此资源？")}
              onConfirm={() => change(async () => { await api.removeTeamShare(detail.id, item.id); setDetail(await api.teamDetails(detail.id)); })}>
              <Button size="small" danger>{tr("Unshare", "停止共享")}</Button>
            </Popconfirm>}
          </Space> },
        ]} />
      </Card>
    </>}
  </Space>;
}
