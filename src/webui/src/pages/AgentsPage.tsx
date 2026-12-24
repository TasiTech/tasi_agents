import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { ArrowLeftOutlined, InfoCircleOutlined } from "@ant-design/icons";
import { Button, Popover, Select } from "antd";
import { ApiClient, type ManagedMcpConnection, type ToolCatalog } from "../api/client";
import { normalizeMarkdownForRender, renderMarkdownToHtml } from "../utils/markdown";
import ListPagination, { useListPagination } from "../components/ListPagination";
import WebPublishButton from "../components/WebPublishButton";
import AgentCatalogPanel from "../components/AgentCatalogPanel";
import McpOAuthPanel from "../components/McpOAuthPanel";
import type { McpConnection } from "../api/collabTypes";
import McpConnectionForm from "../components/McpConnectionForm";
import McpTlsFields from "../components/McpTlsFields";
import { formatMcpStartup, MCP_SECRET_MASK, mcpIssueText, mcpSaveError, mcpServiceRows, mcpTlsOptions, parseMcpStartupUpdate, type McpServers } from "../utils/mcpConfig";
import type { TranslateFn } from "../types";

interface AgentsPageProps {
  api: ApiClient;
  userId: string;
  fixedTab?: TabKey;
  tr: TranslateFn;
  onOpenAgent?: (agentName: string) => void;
}

type TabKey = "agents" | "mcps" | "skills";

function UnavailableReason({ service, catalog, tr }: {
  service?: string; catalog: ToolCatalog | null; tr: TranslateFn;
}) {
  const code = catalog?.mcp_disabled ? "disabled"
    : service ? catalog?.mcp_issues?.[service] : "missing";
  const reason = catalog ? mcpIssueText(code, tr) : tr("Could not load the tool catalog. Refresh the page.", "暂时无法加载工具清单，请刷新页面。");
  return (
    <Popover trigger="click" placement="top" title={tr("Why is this unavailable?", "不可用原因")}
      content={<div className="mcp-issue-detail">{reason}</div>}>
      <button type="button" className="mcp-issue-button" aria-label={tr("Unavailable, show reason", "不可用，查看原因")}>
        {tr("Unavailable", "不可用")} <InfoCircleOutlined aria-hidden />
      </button>
    </Popover>
  );
}
type AgentEditorMode = "list" | "create" | "edit";

type AgentSlotKey = "root" | "rag" | "llm" | "live" | "live_model";

const SUPPORTED_AGENT_SLOTS: Array<{
  key: AgentSlotKey;
  label: string;
  className: "LoopAgent" | "RAGAgent" | "LLMAgent" | "LiveAgent" | "LiveModel";
  fallbackName: string;
  description: string;
}> = [
  {
    key: "root",
    label: "Loop Agent",
    className: "LoopAgent",
    fallbackName: "default",
    description: "Main coordinator with tools and skills.",
  },
  {
    key: "rag",
    label: "RAG Agent",
    className: "RAGAgent",
    fallbackName: "rag",
    description: "Direct answer agent grounded by one knowledge base.",
  },
  {
    key: "llm",
    label: "LLM Agent",
    className: "LLMAgent",
    fallbackName: "simple",
    description: "Direct conversational model without tools or knowledge base.",
  },
  {
    key: "live",
    label: "Live Agent",
    className: "LiveAgent",
    fallbackName: "live_agent",
    description: "Live front-door agent that queues complex work in the background.",
  },
  {
    key: "live_model",
    label: "Live Model",
    className: "LiveModel",
    fallbackName: "live_model",
    description: "Realtime voice model that uses an LLM model and passes client tools through.",
  },
];

function agentSlotLabel(slotKey: AgentSlotKey, tr: TranslateFn): string {
  switch (slotKey) {
    case "root":
      return tr("Loop Agent", "Loop Agent");
    case "rag":
      return tr("RAG Agent", "RAG Agent");
    case "llm":
      return tr("LLM Agent", "LLM Agent");
    case "live":
      return tr("Live Agent", "Live Agent");
    case "live_model":
      return tr("Live Model", "Live Model");
    default:
      return tr("Agent", "智能体");
  }
}

function agentSlotDescription(slotKey: AgentSlotKey, tr: TranslateFn): string {
  switch (slotKey) {
    case "root":
      return tr("Main coordinator with tools and skills.", "带有工具和技能的主协调智能体。");
    case "rag":
      return tr("Direct answer agent grounded by one knowledge base.", "基于单个知识库直接回答的智能体。");
    case "llm":
      return tr("Direct conversational model without tools or knowledge base.", "不使用工具或知识库的直接对话模型。");
    case "live":
      return tr(
        "Live front-door agent that queues complex work in the background.",
        "接收实时对话并将复杂任务放入后台队列的智能体。",
      );
    case "live_model":
      return tr(
        "Realtime voice model that uses an LLM model and passes client tools through.",
        "使用 LLM Model 进行实时语音对话，并透传客户端工具调用。",
      );
    default:
      return tr("Agent configuration.", "智能体配置。");
  }
}

function agentSlotKeyFromClass(className: string): AgentSlotKey {
  const slot = SUPPORTED_AGENT_SLOTS.find((item) => item.className === className);
  return slot?.key || "root";
}

function defaultAgentConfigForSlot(slot: (typeof SUPPORTED_AGENT_SLOTS)[number]): Record<string, unknown> {
  return {
    agent_class: slot.className,
    name: "",
    description: "",
    instruction: "",
    memory: slot.key !== "llm",
  };
}

const ALL_TOOLS_CONFIG_NAME = "ALL";
const LIVE_TASK_QUEUE_TOOL_NAME = "live_task_queue";

const ROOT_TOOL_DESCRIPTIONS: Record<string, string> = {
  python: "Run Python code in the workspace runtime.",
  shell: "Run shell commands in the workspace, including background output and stop controls.",
  shell_output: "Read output from a running shell command.",
  shell_kill: "Stop a running shell command.",
  read_file: "Read files from the workspace.",
  write_file: "Create or overwrite workspace files.",
  edit_file: "Apply targeted edits to workspace files.",
  list_dir: "Browse workspace directories.",
  kb_search: "Search configured knowledge bases.",
  cron: "Create and manage scheduled tasks.",
  spawn_tool: "Delegate work to a task agent.",
};

const ROOT_TOOL_DESCRIPTIONS_ZH: Record<string, string> = {
  python: "在工作区运行 Python 代码。",
  shell: "在工作区运行命令行命令，包括后台输出和停止控制。",
  shell_output: "读取正在运行的命令输出。",
  shell_kill: "停止正在运行的命令。",
  read_file: "读取工作区文件。",
  write_file: "创建或覆盖工作区文件。",
  edit_file: "对工作区文件进行定向编辑。",
  list_dir: "浏览工作区目录。",
  kb_search: "搜索已配置的知识库。",
  cron: "创建和管理定时任务。",
  spawn_tool: "将工作委派给任务智能体。",
  search_files: "按文件名、文本或正则表达式搜索工作区。",
  inspect_artifact: "检查 PDF、Office 和文本产物的大小与结构。",
  install_package: "从管理员提供的离线包安装依赖。",
};

const ROOT_TOOL_CATEGORIES: Record<string, string> = {
  python: "Code",
  shell: "Shell",
  shell_output: "Shell",
  shell_kill: "Shell",
  read_file: "Files",
  write_file: "Files",
  edit_file: "Files",
  list_dir: "Files",
  kb_search: "Knowledge",
  cron: "Automation",
  spawn_tool: "Agent",
  search_files: "Files",
  inspect_artifact: "Files",
  install_package: "Code",
};

const ROOT_TOOL_CATEGORIES_ZH: Record<string, string> = {
  python: "代码",
  shell: "命令行",
  shell_output: "命令行",
  shell_kill: "命令行",
  read_file: "文件",
  write_file: "文件",
  edit_file: "文件",
  list_dir: "文件",
  kb_search: "知识库",
  cron: "自动化",
  spawn_tool: "智能体",
  search_files: "文件",
  inspect_artifact: "文件",
  install_package: "代码",
};

type SkillPanel = "installed" | "upload" | "detail";

function pretty(value: unknown): string {
  return JSON.stringify(value ?? {}, null, 2);
}

function asRecord(value: unknown): Record<string, unknown> {
  return value && typeof value === "object" && !Array.isArray(value) ? (value as Record<string, unknown>) : {};
}

function asStringList(value: unknown): string[] {
  if (!Array.isArray(value)) {
    return [];
  }
  return value.map((item) => String(item || "").trim()).filter(Boolean);
}

function numberFromConfig(value: unknown, fallback: number): number {
  const parsed = Number(value);
  return Number.isFinite(parsed) ? parsed : fallback;
}

function clampNumber(value: number, min: number, max: number): number {
  if (!Number.isFinite(value)) {
    return min;
  }
  return Math.min(max, Math.max(min, value));
}

function normalizeNameList(value: unknown): string[] {
  if (!Array.isArray(value)) {
    return [];
  }
  return value
    .map((item) => {
      if (typeof item === "string") {
        return item;
      }
      if (item && typeof item === "object") {
        const record = item as Record<string, unknown>;
        return String(record.name || record.tool_name || record.agent_name || "");
      }
      return "";
    })
    .map((item) => item.trim())
    .filter(Boolean);
}

function agentClassOf(config: Record<string, unknown>): string {
  return String(config.agent_class || config.class || "");
}

function isHiddenAgentCard(config: Record<string, unknown>): boolean {
  return Boolean(config.hidden_from_agents || config.internal);
}

function agentConfigKey(entryKey: string, config: Record<string, unknown>): string {
  return String(config._config_key || entryKey).trim() || entryKey;
}

function findAgentEntry(
  agentsMap: Record<string, Record<string, unknown>>,
  slot: (typeof SUPPORTED_AGENT_SLOTS)[number],
  selectedAgentName?: string,
): { key: string; config: Record<string, unknown> } {
  if (selectedAgentName && agentsMap[selectedAgentName]) {
    return { key: agentConfigKey(selectedAgentName, agentsMap[selectedAgentName]), config: agentsMap[selectedAgentName] };
  }

  const byClass = Object.entries(agentsMap).find(([, config]) => agentClassOf(config) === slot.className);
  if (byClass) {
    return { key: agentConfigKey(byClass[0], byClass[1]), config: byClass[1] };
  }

  const fallback = agentsMap[slot.fallbackName];
  if (fallback) {
    return { key: agentConfigKey(slot.fallbackName, fallback), config: fallback };
  }

  return {
    key: slot.fallbackName,
    config: {
      agent_class: slot.className,
      name: slot.fallbackName,
      description: slot.description,
      instruction: "",
      memory: slot.key !== "llm",
    },
  };
}

function serializeToolNames(names: string[]): Array<{ name: string }> {
  return names
    .map((name) => name.trim())
    .filter(Boolean)
    .map((name) => ({ name }));
}

function skillToolName(displayName: string, detail: Record<string, unknown>): string {
  const rawName = String(detail.tool_name || detail.name || displayName).trim();
  return rawName.startsWith("skills.") ? rawName : `skills.${rawName}`;
}

function isAllToolsConfigName(name: string): boolean {
  return name.trim().toUpperCase() === ALL_TOOLS_CONFIG_NAME;
}

function loopAgentNamesFromMap(agentsMap: Record<string, Record<string, unknown>>): string[] {
  return Object.entries(agentsMap)
    .filter(([, config]) => agentClassOf(config) === "LoopAgent")
    .map(([name]) => name)
    .sort((a, b) => a.localeCompare(b));
}

function llmAgentNamesFromMap(agentsMap: Record<string, Record<string, unknown>>): string[] {
  return Object.entries(agentsMap)
    .filter(([, config]) => agentClassOf(config) === "LLMAgent")
    .map(([name]) => name)
    .sort((a, b) => a.localeCompare(b));
}

function shouldShowMaxIterations(slotKey: AgentSlotKey): boolean {
  return slotKey === "root";
}

function defaultMaxIterations(slotKey: AgentSlotKey): number {
  return slotKey === "root" ? 15 : 10;
}

function shouldShowConversationDocs(slotKey: AgentSlotKey): boolean {
  return slotKey !== "live" && slotKey !== "live_model";
}

function normalizeRetrievalType(value: unknown): string {
  const type = String(value || "rt_hybrid");
  return type === "rt_fulltext" ? "rt_keyword" : type;
}

function kbSearchConfigFromAgent(config: Record<string, unknown>): Record<string, unknown> {
  const nested = asRecord(config.kb_search);
  return {
    enabled: nested.enabled ?? config.use_knowledge_base ?? true,
    kb_ids: nested.kb_ids ?? (nested.kb_id ? [nested.kb_id] : config.kb_ids ?? (config.kb_id ? [config.kb_id] : [])),
    doc_ids: nested.doc_ids ?? config.doc_ids ?? [],
    top_k: nested.top_k ?? config.top_k ?? 3,
    retrieval_type: nested.retrieval_type ?? config.retrieval_type ?? "rt_hybrid",
    retrieval_threshold: nested.retrieval_threshold ?? config.retrieval_threshold ?? 0.1,
  };
}

function skillCategory(name: string, detail: Record<string, unknown>): string {
  return String(detail.category || detail.group || detail.domain || "").trim() || "General";
}

function mcpServersFromConfig(config: Record<string, unknown>): Record<string, Record<string, unknown>> {
  const servers = asRecord(config.mcp_servers);
  return Object.fromEntries(
    Object.entries(servers).map(([name, value]) => [name, asRecord(value)]),
  );
}

function withMcpServers(config: Record<string, unknown>, servers: Record<string, Record<string, unknown>>): Record<string, unknown> {
  return { ...config, mcp_servers: servers };
}

function argsFromText(value: string): string[] {
  return value
    .split(/\r?\n/)
    .map((item) => item.trim())
    .filter(Boolean);
}

function envTextFromConfig(value: unknown): string {
  const record = asRecord(value);
  return Object.entries(record)
    .map(([key, item]) => `${key}=${String(item ?? "")}`)
    .join("\n");
}

function envFromText(value: string): Record<string, string> {
  const env: Record<string, string> = {};
  value.split(/\r?\n/).forEach((line) => {
    const trimmed = line.trim();
    if (!trimmed) {
      return;
    }
    const separatorIndex = trimmed.indexOf("=");
    if (separatorIndex < 0) {
      env[trimmed] = "";
      return;
    }
    const key = trimmed.slice(0, separatorIndex).trim();
    if (!key) {
      return;
    }
    env[key] = trimmed.slice(separatorIndex + 1);
  });
  return env;
}

function agentCardTitle(name: string, config: Record<string, unknown>): string {
  return String(config.name || name).trim() || name;
}

function agentCardDescription(config: Record<string, unknown>, slotKey: AgentSlotKey, tr: TranslateFn): string {
  return String(config.description || "").trim() || agentSlotDescription(slotKey, tr);
}

function agentCardTags(config: Record<string, unknown>, slotKey: AgentSlotKey, tr: TranslateFn): string[] {
  const tags = [agentSlotLabel(slotKey, tr)];
  if (config.memory) {
    tags.push(tr("Memory", "记忆"));
  }
  if (slotKey === "rag" || String(config.kb_id || "").trim()) {
    tags.push(tr("Knowledge Base", "知识库"));
  }
  if (slotKey === "root" && normalizeNameList(config.tools || config.tool_configs).length) {
    tags.push(tr("Tools", "工具"));
  }
  if (slotKey === "live") {
    tags.push(tr("Realtime", "实时"));
  }
  return [...new Set(tags)].slice(0, 4);
}

function agentAvatarTone(slotKey: AgentSlotKey): string {
  return {
    root: "violet",
    rag: "emerald",
    llm: "blue",
    live: "violet",
    live_model: "cyan",
  }[slotKey];
}

export default function AgentsPage({ api, userId, fixedTab, tr, onOpenAgent }: AgentsPageProps): JSX.Element {
  const activeTab = fixedTab ?? "agents";
  const pageTitle = {
    agents: tr("Agents", "智能体"),
    mcps: tr("MCPs", "数据接入"),
    skills: tr("Skills", "技能"),
  }[activeTab];

  const [agentEditorMode, setAgentEditorMode] = useState<AgentEditorMode>("list");
  const [agentsMap, setAgentsMap] = useState<Record<string, Record<string, unknown>>>({});
  const [selectedAgentSlot, setSelectedAgentSlot] = useState<AgentSlotKey>("root");
  const [selectedAgentName, setSelectedAgentName] = useState("");
  const [agentNameField, setAgentNameField] = useState("");
  const [agentDescription, setAgentDescription] = useState("");
  const [agentInstruction, setAgentInstruction] = useState("");
  const [catalogRefresh, setCatalogRefresh] = useState(0);
  const [agentMemory, setAgentMemory] = useState(false);
  const [agentReasoningEnabled, setAgentReasoningEnabled] = useState(false);
  const [agentMaxIterations, setAgentMaxIterations] = useState(10);
  const [agentTemperature, setAgentTemperature] = useState(0.7);
  const [agentMaxConversationDocs, setAgentMaxConversationDocs] = useState(10);
  const [liveLoopAgentName, setLiveLoopAgentName] = useState("loop_agent");
  const [liveLlmAgentName, setLiveLlmAgentName] = useState("");
  const [toolCatalog, setToolCatalog] = useState<ToolCatalog | null>(null);
  const [toolCatalogError, setToolCatalogError] = useState(false);
  const toolRequest = useRef(0);
  const [refreshingTools, setRefreshingTools] = useState(false);
  const toolTable = useRef<HTMLDivElement>(null);
  const [rootToolSelection, setRootToolSelection] = useState<string[] | null>(null);
  const [rootSkills, setRootSkills] = useState<string[]>([]);
  const [loopKbSearchEnabled, setLoopKbSearchEnabled] = useState(true);
  const [loopKbSearchKbIds, setLoopKbSearchKbIds] = useState<string[]>([]);
  const [loopKbSearchDocIds, setLoopKbSearchDocIds] = useState("");
  const [loopKbSearchTopK, setLoopKbSearchTopK] = useState(3);
  const [loopKbSearchRetrievalType, setLoopKbSearchRetrievalType] = useState("rt_hybrid");
  const [loopKbSearchRetrievalThreshold, setLoopKbSearchRetrievalThreshold] = useState(0.1);
  const [ragKbIds, setRagKbIds] = useState<string[]>([]);
  const [ragKnowledgeBaseOnly, setRagKnowledgeBaseOnly] = useState(true);
  const [ragTopK, setRagTopK] = useState(3);
  const [ragRetrievalType, setRagRetrievalType] = useState("rt_hybrid");
  const [ragRetrievalThreshold, setRagRetrievalThreshold] = useState(0.1);
  const [ragRefusalInstruction, setRagRefusalInstruction] = useState("");
  const [kbIds, setKbIds] = useState<string[]>([]);

  const [mcpMap, setMcpMap] = useState<Record<string, unknown>>({});
  const [mcpExamples, setMcpExamples] = useState<ManagedMcpConnection[]>([]);
  const [mcpStartupDrafts, setMcpStartupDrafts] = useState<Record<string, string>>({});
  const [mcpTlsDrafts, setMcpTlsDrafts] = useState<McpServers>({});
  const [oauthConnections, setOauthConnections] = useState<McpConnection[]>([]);

  const [skills, setSkills] = useState<string[]>([]);
  const [skillDetails, setSkillDetails] = useState<Record<string, Record<string, unknown>>>({});
  const [selectedSkill, setSelectedSkill] = useState("");
  const [skillUploadFiles, setSkillUploadFiles] = useState<File[]>([]);
  const [skillPanel, setSkillPanel] = useState<SkillPanel>("installed");
  const [skillQuery, setSkillQuery] = useState("");
  const [skillUploadBusy, setSkillUploadBusy] = useState(false);

  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  const refreshAgents = useCallback(async () => {
    try {
      const result = await api.getAgents(userId);
      const map = result.agents || {};
      setAgentsMap(map);
    } catch (e) {
      setError(`加载智能体失败: ${String(e)}`);
      setAgentsMap({});
    }
  }, [api, userId]);

  const refreshKbs = useCallback(async () => {
    try {
      const result = await api.listKbs(userId);
      setKbIds([...(result.kb_ids || []), ...(result.shared_kbs || [])]);
    } catch (e) {
      setKbIds([]);
      setNotice(`知识库列表暂不可用: ${String(e)}`);
    }
  }, [api, userId]);

  const refreshSkills = useCallback(async () => {
    try {
      const result = await api.getSkills(userId);
      setSkills(result.skills || []);
      setSkillDetails(result.skill_details || {});
      setSelectedSkill((prev) => ((result.skills || []).includes(prev) ? prev : (result.skills || [""])[0] || ""));
    } catch {
      setSkills([]);
      setSkillDetails({});
      setSelectedSkill("");
    }
  }, [api, userId]);

  const refreshTools = useCallback(async () => {
    const request = ++toolRequest.current;
    setRefreshingTools(true);
    const [catalog, connections, oauth] = await Promise.allSettled([
      api.getTools(userId), api.getMcps(userId), api.mcpConnections(),
    ]);
    if (request !== toolRequest.current) return;
    setRefreshingTools(false);
    setToolCatalogError(catalog.status === "rejected" || connections.status === "rejected");
    setToolCatalog(catalog.status === "fulfilled" ? catalog.value : null);
    const saved = connections.status === "fulfilled" ? connections.value : null;
    setMcpMap(saved?.mcp_configs || {});
    setMcpExamples(saved?.managed_connections || []);
    setMcpStartupDrafts({});
    setMcpTlsDrafts({});
    setOauthConnections(oauth.status === "fulfilled" ? oauth.value.connections || [] : []);
  }, [api, userId]);

  const refreshAll = useCallback(async () => {
    setError("");
    setNotice("");
    const requests = [refreshAgents(), refreshKbs(), refreshSkills()];
    if (activeTab === "mcps") requests.push(refreshTools());
    await Promise.allSettled(requests);
  }, [activeTab, refreshAgents, refreshKbs, refreshSkills, refreshTools]);

  useEffect(() => {
    void refreshAll();
  }, [refreshAll]);

  useEffect(() => {
    if (activeTab !== "agents" || agentEditorMode === "list" || selectedAgentSlot !== "root") return;
    const reload = () => { void refreshTools(); };
    reload();
    window.addEventListener("focus", reload);
    return () => window.removeEventListener("focus", reload);
  }, [activeTab, agentEditorMode, selectedAgentSlot, refreshTools]);

  useEffect(() => {
    if (agentEditorMode === "create") {
      return;
    }
    const slot = SUPPORTED_AGENT_SLOTS.find((item) => item.key === selectedAgentSlot) || SUPPORTED_AGENT_SLOTS[0];
    const names = Object.entries(agentsMap)
      .filter(([, config]) => agentClassOf(config) === slot.className)
      .map(([name]) => name)
      .sort();
    setSelectedAgentName((prev) => (prev && names.includes(prev) ? prev : names[0] || ""));
  }, [agentEditorMode, agentsMap, selectedAgentSlot]);

  useEffect(() => {
    const slot = SUPPORTED_AGENT_SLOTS.find((item) => item.key === selectedAgentSlot) || SUPPORTED_AGENT_SLOTS[0];
    const config = agentEditorMode === "create" ? defaultAgentConfigForSlot(slot) : findAgentEntry(agentsMap, slot, selectedAgentName).config;
    const configuredTools = normalizeNameList(config.tools || config.tool_configs);
    const configuredSkills = configuredTools.filter((name) => name.startsWith("skills."));
    const configuredSkillNames = configuredSkills.map((name) => {
      const normalizedName = name.replace(/^skills\./, "");
      const displayName = Object.keys(skillDetails).find((item) => {
        const detail = skillDetails[item] || {};
        return item === normalizedName || detail.tool_name === normalizedName || detail.name === normalizedName;
      });
      return displayName || normalizedName;
    });

    setAgentNameField(String(config.name || (agentEditorMode === "create" ? "" : selectedAgentSlot)));
    setAgentDescription(String(config.description || ""));
    setAgentInstruction(String(config.instruction || config.system_prompt || ""));
    setAgentMemory(Boolean(config.memory));
    const reasoningValue = config.reasoning_enabled ?? config.enable_reasoning ?? config.thinking_enabled ?? config.enable_thinking;
    setAgentReasoningEnabled(reasoningValue === undefined ? slot.className === "LoopAgent" : [true, 1, "true", "1", "yes", "on"].includes(reasoningValue as string | number | boolean));
    setAgentMaxIterations(
      numberFromConfig(config.max_iterations ?? config.max_iteration, defaultMaxIterations(slot.key)),
    );
    setAgentTemperature(numberFromConfig(config.temperature, 0.7));
    setAgentMaxConversationDocs(numberFromConfig(config.max_conversation_docs, 10));
    const loopAgentNames = loopAgentNamesFromMap(agentsMap);
    const configuredLoopAgentName = String(config.loop_agent_name || config.target_agent_name || "").trim();
    setLiveLoopAgentName(
      configuredLoopAgentName && loopAgentNames.includes(configuredLoopAgentName)
        ? configuredLoopAgentName
        : loopAgentNames[0] || "",
    );
    const llmAgentNames = llmAgentNamesFromMap(agentsMap);
    const configuredLlmAgentName = String(config.llm_agent_name || config.target_agent_name || "").trim();
    setLiveLlmAgentName(
      configuredLlmAgentName && llmAgentNames.includes(configuredLlmAgentName)
        ? configuredLlmAgentName
        : llmAgentNames[0] || "",
    );
    setRootToolSelection(null);
    setRootSkills(agentEditorMode === "create" ? skills : [...new Set(configuredSkillNames)]);
    const kbSearchConfig = kbSearchConfigFromAgent(config);
    setLoopKbSearchEnabled(kbSearchConfig.enabled !== false);
    setLoopKbSearchKbIds(asStringList(kbSearchConfig.kb_ids));
    setLoopKbSearchDocIds(asStringList(kbSearchConfig.doc_ids).join("\n"));
    setLoopKbSearchTopK(Number(kbSearchConfig.top_k || 3));
    setLoopKbSearchRetrievalType(normalizeRetrievalType(kbSearchConfig.retrieval_type));
    setLoopKbSearchRetrievalThreshold(Number(kbSearchConfig.retrieval_threshold ?? 0.1));
    const ragRetrievalConfig = asRecord(config.retrieval);
    const configuredRagKbIds = config.kb_ids ?? ragRetrievalConfig.kb_ids;
    setRagKbIds(Array.isArray(configuredRagKbIds) ? asStringList(configuredRagKbIds) : asStringList([config.kb_id || ragRetrievalConfig.kb_id].filter(Boolean)));
    setRagKnowledgeBaseOnly(config.knowledge_base_only !== false);
    setRagTopK(Number(config.top_k || 3));
    setRagRetrievalType(normalizeRetrievalType(config.retrieval_type));
    setRagRetrievalThreshold(Number(config.retrieval_threshold ?? 0.1));
    setRagRefusalInstruction(String(config.refusal_instruction || config.response_instruction || ""));
  }, [
    agentsMap,
    agentEditorMode,
    selectedAgentName,
    selectedAgentSlot,
    skillDetails,
    skills,
  ]);

  const saveAgent = async (draft = false): Promise<void> => {
    const slot = SUPPORTED_AGENT_SLOTS.find((item) => item.key === selectedAgentSlot) || SUPPORTED_AGENT_SLOTS[0];
    const createMode = agentEditorMode === "create";
    const nextAgentName = agentNameField.trim();
    if (createMode && !nextAgentName) {
      setError(tr("Agent name is required.", "请输入智能体名称。"));
      return;
    }
    if (createMode && agentsMap[nextAgentName]) {
      setError(tr(`Agent "${nextAgentName}" already exists.`, `智能体 "${nextAgentName}" 已存在。`));
      return;
    }
    const existingEntry = findAgentEntry(agentsMap, slot, selectedAgentName);
    const agentKey = createMode ? nextAgentName : existingEntry.key;
    const config = createMode ? defaultAgentConfigForSlot(slot) : existingEntry.config;
    setError("");
    try {
      const nextConfig: Record<string, unknown> = {
        ...config,
        agent_class: slot.className,
        name: agentNameField.trim() || String(config.name || agentKey || slot.fallbackName),
        description: agentDescription,
        instruction: agentInstruction,
        prompt_ref: null,
        memory: agentMemory,
        reasoning_enabled: agentReasoningEnabled,
        temperature: Number(clampNumber(agentTemperature, 0, 2).toFixed(2)),
      };
      if (shouldShowConversationDocs(slot.key)) {
        nextConfig.max_conversation_docs = Math.floor(clampNumber(agentMaxConversationDocs, 0, 50));
      } else {
        delete nextConfig.max_conversation_docs;
      }
      if (shouldShowMaxIterations(slot.key)) {
        nextConfig.max_iterations = Math.floor(clampNumber(agentMaxIterations, 1, 100));
      } else {
        delete nextConfig.max_iterations;
      }

      delete nextConfig.model;
      delete nextConfig.model_name;
      delete nextConfig.max_iteration;
      delete nextConfig._config_key;
      delete nextConfig.loop_agent_name;
      delete nextConfig.llm_agent_name;
      delete nextConfig.target_agent_name;
      delete nextConfig.llm_model_name;
      delete nextConfig.live_model_name;
      delete nextConfig.tool_configs;
      delete nextConfig.sub_agents;
      delete nextConfig.sub_agent_configs;

      if (slot.key === "root") {
        const selectedToolSet = new Set(rootTools);
        const skillNames = rootSkills.map((name) => {
          const displayName = Object.keys(skillDetails).find((item) => {
            const detail = skillDetails[item] || {};
            return item === name || detail.tool_name === name || detail.name === name;
          });
          return skillToolName(displayName || name, skillDetails[displayName || name] || {});
        });
        const configured = normalizeNameList(config.tools ?? config.tool_configs).filter((name) => !name.startsWith("skills."));
        const implicit = !Array.isArray(config.tools) && !Array.isArray(config.tool_configs);
        const nextTools = rootToolSelection ?? (createMode && toolCatalog ? rootTools : implicit ? [ALL_TOOLS_CONFIG_NAME] : configured);
        nextConfig.tools = serializeToolNames([...new Set([...nextTools, ...skillNames])]);
        if (selectedToolSet.has("kb_search") || (rootToolSelection === null && nextTools.some(isAllToolsConfigName))) {
          nextConfig.kb_search = {
            enabled: loopKbSearchEnabled,
            kb_ids: loopKbSearchKbIds,
            doc_ids: argsFromText(loopKbSearchDocIds),
            top_k: Math.max(1, Math.floor(loopKbSearchTopK || 1)),
            retrieval_type: loopKbSearchRetrievalType,
            retrieval_threshold: Math.max(0, loopKbSearchRetrievalThreshold || 0),
          };
        } else {
          delete nextConfig.kb_search;
        }
      } else if (slot.key === "live") {
        const liveToolNames = normalizeNameList(config.tools || config.tool_configs)
          .filter((name) => name !== LIVE_TASK_QUEUE_TOOL_NAME);
        const selectedLoopAgentName = liveLoopAgentName.trim();
        const loopAgentNames = loopAgentNamesFromMap(agentsMap);
        if (!selectedLoopAgentName || !loopAgentNames.includes(selectedLoopAgentName)) {
          throw new Error(tr("Select an existing LoopAgent agent.", "请选择一个已有的 LoopAgent 类型智能体。"));
        }
        nextConfig.loop_agent_name = selectedLoopAgentName;
        nextConfig.tools = serializeToolNames(liveToolNames);
        if (Array.isArray(config.tool_configs)) {
          nextConfig.tool_configs = [];
        }
      } else if (slot.key === "live_model") {
        const selectedLlmAgentName = liveLlmAgentName.trim();
        const llmAgentNames = llmAgentNamesFromMap(agentsMap);
        if (!selectedLlmAgentName || !llmAgentNames.includes(selectedLlmAgentName)) {
          throw new Error(tr("Select an existing LLMAgent agent.", "请选择一个已有的 LLMAgent 类型智能体。"));
        }
        nextConfig.llm_agent_name = selectedLlmAgentName;
        nextConfig.tools = [];
      } else {
        nextConfig.tools = [];
      }

      if (slot.key === "rag") {
        nextConfig.kb_ids = ragKbIds;
        delete nextConfig.kb_id;
        nextConfig.top_k = Math.max(1, Math.floor(ragTopK || 1));
        nextConfig.retrieval_type = ragRetrievalType;
        nextConfig.retrieval_threshold = Math.max(0, ragRetrievalThreshold || 0);
        nextConfig.knowledge_base_only = ragKnowledgeBaseOnly;
        nextConfig.refusal_instruction = ragRefusalInstruction;
        delete nextConfig.use_knowledge_base;
        delete nextConfig.doc_ids;
        delete nextConfig.response_instruction;
      } else {
        delete nextConfig.use_knowledge_base;
        delete nextConfig.knowledge_base_only;
        delete nextConfig.kb_id;
        delete nextConfig.kb_ids;
        delete nextConfig.doc_ids;
        delete nextConfig.top_k;
        delete nextConfig.retrieval_type;
        delete nextConfig.retrieval_threshold;
        delete nextConfig.refusal_instruction;
        delete nextConfig.response_instruction;
        if (slot.key !== "root") {
          delete nextConfig.kb_search;
        }
      }

      const result = draft ? await api.saveRevision(userId, "agent", agentKey, nextConfig) : createMode ? await api.createAgent(userId, agentKey, nextConfig) : await api.updateAgent(userId, agentKey, nextConfig);
      if (result.result_code !== 0) {
        throw new Error(result.result_message || "保存失败");
      }
      setCatalogRefresh((value) => value + 1);
      if (draft) { setNotice(tr("Draft saved; production is unchanged", "草稿已保存，生产版保持不变")); return; }
      setNotice(`已保存 ${agentNameField.trim() || slot.label}`);
      await refreshAgents();
      setSelectedAgentName(agentKey);
      setAgentEditorMode(createMode ? "list" : "edit");
    } catch (e) {
      setError(`保存 Agent 失败: ${String(e)}`);
    }
  };

  const deleteSelectedAgent = async (): Promise<void> => {
    const slot = SUPPORTED_AGENT_SLOTS.find((item) => item.key === selectedAgentSlot) || SUPPORTED_AGENT_SLOTS[0];
    const { key: agentKey, config } = findAgentEntry(agentsMap, slot, selectedAgentName);
    const isPersisted = Object.entries(agentsMap).some(
      ([name, itemConfig]) => agentClassOf(itemConfig) === slot.className && agentConfigKey(name, itemConfig) === agentKey,
    );
    if (!isPersisted) {
      setError("当前智能体尚未保存，无法删除");
      return;
    }
    const displayName = String(config.name || selectedAgentName || agentKey).trim() || agentKey;
    if (!window.confirm(tr(`Delete agent "${displayName}"? This cannot be undone.`, `确定删除智能体 "${displayName}"？此操作不可撤销。`))) {
      return;
    }

    setError("");
    try {
      const result = await api.deleteAgent(userId, agentKey);
      if (result.result_code !== 0) {
        throw new Error(result.result_message || "删除失败");
      }
      setNotice(`已删除智能体: ${displayName}`);
      setSelectedAgentName("");
      await refreshAgents();
    } catch (e) {
      setError(`删除 Agent 失败: ${String(e)}`);
    }
  };

  const startCreateAgent = (): void => {
    setError("");
    setNotice("");
    setSelectedAgentSlot("root");
    setSelectedAgentName("");
    setAgentEditorMode("create");
  };

  const startEditAgent = (name: string, config: Record<string, unknown>): void => {
    setError("");
    setNotice("");
    setSelectedAgentSlot(agentSlotKeyFromClass(agentClassOf(config)));
    setSelectedAgentName(name);
    setAgentEditorMode("edit");
  };

  const deleteAgentFromCard = async (name: string, config: Record<string, unknown>): Promise<void> => {
    const agentKey = agentConfigKey(name, config);
    const displayName = agentCardTitle(name, config);
    if (!window.confirm(tr(`Delete agent "${displayName}"? This cannot be undone.`, `确定删除智能体 "${displayName}"？此操作不可撤销。`))) {
      return;
    }
    setError("");
    try {
      const result = await api.deleteAgent(userId, agentKey);
      if (result.result_code !== 0) {
        throw new Error(result.result_message || "删除失败");
      }
      setNotice(`已删除智能体: ${displayName}`);
      if (selectedAgentName === name) {
        setSelectedAgentName("");
      }
      await refreshAgents();
    } catch (e) {
      setError(`删除 Agent 失败: ${String(e)}`);
    }
  };

  const discoverMcps = async () => {
    setError("");
    setRefreshingTools(true);
    try {
      const result = await api.discoverMcps(userId);
      if (result.result_code !== 0) throw new Error();
      const catalog = await api.getTools(userId);
      setToolCatalog(catalog);
      if (result.result_message === "MCP discovery unavailable") {
        setError(tr("Tool discovery could not finish. Click Unavailable for details.", "工具发现未完成，点击「不可用」查看原因。"));
      }
    } catch {
      setError(tr("Could not discover MCP tools.", "无法发现 MCP 工具，请检查服务和沙箱状态。"));
    } finally {
      setRefreshingTools(false);
    }
  };

  const createMcps = async (additions: McpServers): Promise<void> => {
    setError("");
    setNotice("");
    const unavailable = tr("Could not save the MCP configuration. Please try again.", "保存 MCP 配置失败，请重试。");
    const current = await api.getMcps(userId).catch(() => { throw new Error(unavailable); });
    if (current.result_code !== 0) throw new Error(unavailable);
    const names = Object.keys(additions);
    const servers = mcpServersFromConfig(current.mcp_configs || {});
    const reserved = names.find(name => oauthConnections.some(connection => connection.name === name));
    if (reserved) {
      throw new Error(tr(`${reserved} already exists as a managed service.`, `${reserved} 已是系统管理的 MCP 服务，无需重复添加。`));
    }
    const duplicate = names.find(name => Object.prototype.hasOwnProperty.call(servers, name));
    if (duplicate) {
      throw new Error(tr(`MCP service ${duplicate} already exists.`, `MCP 服务 ${duplicate} 已存在。`));
    }
    try {
      const result = await api.updateMcpConfigs(userId, withMcpServers(current.mcp_configs || {}, { ...servers, ...additions }));
      if (result.result_code !== 0) throw new Error(unavailable);
    } catch (cause) {
      throw new Error(mcpSaveError(cause, unavailable, tr));
    }
    setNotice(tr(`Added ${names.length} MCP service(s).`, `已添加 ${names.length} 个 MCP 服务。`));
    await refreshTools();
  };

  const saveMcp = async (name: string, config: Record<string, unknown>): Promise<void> => {
    if (!name) {
      return;
    }
    const servers = mcpServersFromConfig(mcpMap);
    setError("");
    let tls: Record<string, string> = {};
    if (Object.prototype.hasOwnProperty.call(mcpTlsDrafts, name)) {
      try {
        tls = mcpTlsOptions({ ...config, ...mcpTlsDrafts[name] }, tr, true);
      } catch (cause) {
        setError(cause instanceof Error ? cause.message : tr("Invalid SSL settings.", "SSL 证书配置有误。"));
        return;
      }
    }
    try {
      const startup = Object.prototype.hasOwnProperty.call(mcpStartupDrafts, name)
        ? parseMcpStartupUpdate(mcpStartupDrafts[name], config.args_configured === true, tr)
        : {};
      const result = await api.updateMcpConfigs(userId, withMcpServers(mcpMap, { ...servers, [name]: { ...config, ...startup, ...tls } }));
      if (result.result_code !== 0) {
        throw new Error(result.result_message || "保存失败");
      }
      setNotice(`已保存 MCP: ${name}`);
      await refreshTools();
    } catch (e) {
      setError(mcpSaveError(e, tr("Could not save the MCP service.", "保存 MCP 服务失败，请检查配置。"), tr));
    }
  };

  const removeMcp = async (name: string): Promise<void> => {
    if (!name) {
      return;
    }
    setError("");
    try {
      const nextServers = { ...mcpServersFromConfig(mcpMap) };
      delete nextServers[name];
      const result = await api.updateMcpConfigs(userId, withMcpServers(mcpMap, nextServers));
      if (result.result_code !== 0) {
        throw new Error(result.result_message || "删除失败");
      }
      setNotice(`已删除 MCP: ${name}`);
      await refreshTools();
    } catch (e) {
      setError(String(e));
    }
  };

  const uploadSkills = async (): Promise<void> => {
    if (!skillUploadFiles.length) {
      return;
    }
    setError("");
    setNotice("");
    setSkillUploadBusy(true);
    try {
      const result = await api.uploadSkills(userId, skillUploadFiles);
      if (result.result_code !== 0) {
        throw new Error(result.result_message || "上传失败");
      }
      setNotice(`已上传技能: ${(result.uploaded_skills || []).join(", ")}`);
      setSkillUploadFiles([]);
      await refreshSkills();
      setSkillPanel("installed");
    } catch (e) {
      setError(String(e));
    } finally {
      setSkillUploadBusy(false);
    }
  };

  const removeSkill = async (skillName = selectedSkill): Promise<void> => {
    if (!skillName) {
      return;
    }
    const detail = skillDetails[skillName] || {};
    const skillDir = String(detail.skill_dir || "");
    if (!skillDir) {
      setError("选中技能缺少 skill_dir");
      return;
    }

    setError("");
    try {
      const result = await api.deleteSkill(userId, skillDir);
      if (result.result_code !== 0) {
        throw new Error(result.result_message || "删除失败");
      }
      setNotice(`已删除 Skill: ${skillName}`);
      await refreshSkills();
      setSkillPanel("installed");
    } catch (e) {
      setError(String(e));
    }
  };

  const toolMetadata = useMemo(() => new Map(toolCatalog?.tools.map((tool) => [tool.name, tool])), [toolCatalog]);
  const mcpServers = useMemo(() => mcpServersFromConfig(mcpMap), [mcpMap]);
  const connectedOAuth = useMemo(() => oauthConnections.filter(item => item.connected).map(item => item.name), [oauthConnections]);
  const mcpServices = useMemo(() => mcpServiceRows(mcpServers, toolCatalog?.tools || [], connectedOAuth), [mcpServers, toolCatalog, connectedOAuth]);
  const serviceByAlias = useMemo(() => {
    const aliases = new Map<string, string>();
    for (const [key, service] of mcpServices) {
      for (const tool of service.tools) {
        if (tool.legacy_name) aliases.set(tool.legacy_name, key);
      }
    }
    return aliases;
  }, [mcpServices]);
  const availableTools = useMemo(() => [...new Set([
    ...[...toolMetadata.values()].filter(tool => !tool.mcp_service).map(tool => tool.name),
    ...[...mcpServices].filter(([, service]) => service.tools.length).map(([name]) => name),
    ...(toolCatalog?.mcp_selectable ? connectedOAuth.map(name => `mcps.${name}`) : []),
  ])].sort(), [toolCatalog, toolMetadata, mcpServices, connectedOAuth]);
  const toolEditorSlot = SUPPORTED_AGENT_SLOTS.find((slot) => slot.key === selectedAgentSlot) || SUPPORTED_AGENT_SLOTS[0];
  const toolEditorConfig = agentEditorMode === "create" ? {} : findAgentEntry(agentsMap, toolEditorSlot, selectedAgentName).config;
  const savedTools = normalizeNameList(toolEditorConfig.tools ?? toolEditorConfig.tool_configs);
  const implicitTools = (!Array.isArray(toolEditorConfig.tools) && !Array.isArray(toolEditorConfig.tool_configs)) || savedTools.some(isAllToolsConfigName);
  const savedToolNames = savedTools.filter((name) => !isAllToolsConfigName(name) && !name.startsWith("skills."))
    .map((name) => name.replace(/^tools\./, ""));
  const rootTools = rootToolSelection ?? [...new Set([
    ...(implicitTools ? availableTools.filter((name) => !name.startsWith("mcps.") && !toolMetadata.get(name)?.mcp_transport) : []),
    ...savedToolNames.map(name => serviceByAlias.get(name) ?? name),
  ])];
  const isMcpTool = (name: string) => name.startsWith("mcps.") || mcpServices.has(name) || Boolean(toolMetadata.get(name)?.mcp_transport);
  const rootToolOptions = new Set([...availableTools, ...rootTools]);
  const toolRows = [...new Set([...rootToolOptions, ...mcpServices.keys()])].sort((a, b) =>
    Number(isMcpTool(b)) - Number(isMcpTool(a)) || a.localeCompare(b));

  const skillOptions = useMemo(() => {
    return [...new Set([...skills, ...rootSkills])].filter(Boolean).sort();
  }, [rootSkills, skills]);

  const filteredSkills = useMemo(() => {
    const query = skillQuery.trim().toLowerCase();
    if (!query) {
      return skills;
    }
    return skills.filter((name) => {
      const detail = skillDetails[name] || {};
      return [name, detail.name, detail.description, detail.source, detail.category, detail.skill_dir]
        .map((item) => String(item || "").toLowerCase())
        .some((item) => item.includes(query));
    });
  }, [skillDetails, skillQuery, skills]);

  const selectedSkillDetail = skillDetails[selectedSkill] || {};
  const selectedSkillAllowedTools = asStringList(selectedSkillDetail.allowed_tools);
  const selectedSkillParameters = asRecord(selectedSkillDetail.parameters);
  const selectedSkillExecution = asRecord(selectedSkillDetail.execution);
  const selectedSkillIsWorkspace = String(selectedSkillDetail.source || "") === "workspace";
  const selectedSkillMarkdown = String(selectedSkillDetail.skill_md || "").trim();
  const agentCards = useMemo(
    () =>
      Object.entries(agentsMap)
        .filter(([, config]) => agentClassOf(config) !== "WorkflowAgent" && !isHiddenAgentCard(config))
        .map(([name, config]) => {
          const slotKey = agentSlotKeyFromClass(agentClassOf(config));
          return {
            name,
            config,
            slotKey,
            title: agentCardTitle(name, config),
            description: agentCardDescription(config, slotKey, tr),
            tags: agentCardTags(config, slotKey, tr),
            tone: agentAvatarTone(slotKey),
          };
        })
        .sort((a, b) => a.title.localeCompare(b.title)),
    [agentsMap, tr],
  );
  const selectedSlot = SUPPORTED_AGENT_SLOTS.find((item) => item.key === selectedAgentSlot) || SUPPORTED_AGENT_SLOTS[0];
  const existingAgentsForType = Object.entries(agentsMap)
    .filter(([, config]) => agentClassOf(config) === selectedSlot.className)
    .map(([name, config]) => ({ name, configKey: agentConfigKey(name, config) }))
    .sort((a, b) => a.name.localeCompare(b.name));
  const selectedAgentConfigKey = findAgentEntry(agentsMap, selectedSlot, selectedAgentName).key;
  const selectedAgentPersisted = agentEditorMode !== "create" && existingAgentsForType.some((agent) => agent.configKey === selectedAgentConfigKey);
  const loopAgentOptions = loopAgentNamesFromMap(agentsMap);
  const llmAgentOptions = llmAgentNamesFromMap(agentsMap);
  const saveDisabled =
    (selectedAgentSlot === "live" && !loopAgentOptions.length) ||
    (selectedAgentSlot === "live_model" && !llmAgentOptions.length);
  const skillUploadInfo = skillUploadFiles.length
    ? tr(`${skillUploadFiles.length} package(s) selected`, `已选择 ${skillUploadFiles.length} 个技能包`)
    : tr("No package selected", "未选择技能包");
  const mcpRows = useMemo(() => Object.entries(mcpServers).sort(([a], [b]) => a.localeCompare(b)), [mcpServers]);
  const agentPagination = useListPagination(agentCards, userId);
  const skillPagination = useListPagination(filteredSkills, JSON.stringify([userId, skillQuery]));
  const mcpPagination = useListPagination(mcpRows, userId);
  const updateMcpServer = useCallback((name: string, patch: Record<string, unknown>) => {
    setMcpMap((prev) => {
      const servers = mcpServersFromConfig(prev);
      return withMcpServers(prev, {
        ...servers,
        [name]: {
          ...(servers[name] || {}),
          ...patch,
        },
      });
    });
  }, []);
  const selectedRootToolSet = useMemo(() => new Set(rootTools), [rootTools]);
  const selectedRootSkillSet = useMemo(() => new Set(rootSkills), [rootSkills]);
  const rootSkillsAllSelected = useMemo(
    () => skillOptions.every((name) => selectedRootSkillSet.has(name)),
    [selectedRootSkillSet, skillOptions],
  );
  const selectAllRootTools = () => setRootToolSelection([...new Set([...rootTools, ...availableTools])]);
  const clearRootTools = useCallback(() => {
    setRootToolSelection([]);
  }, []);
  const selectAllRootSkills = useCallback(() => {
    setRootSkills(skillOptions);
  }, [skillOptions]);
  const clearRootSkills = useCallback(() => {
    setRootSkills([]);
  }, []);
  const toggleRootTool = (name: string) => {
    setRootToolSelection(rootTools.includes(name) ? rootTools.filter((item) => item !== name) : [...rootTools, name].sort());
  };
  const toggleRootSkill = useCallback((name: string) => {
    setRootSkills((prev) => (prev.includes(name) ? prev.filter((item) => item !== name) : [...prev, name].sort()));
  }, []);
  return (
    <div className={activeTab === "agents" || activeTab === "skills" ? "agents-page-shell" : "card"}>
      {activeTab !== "agents" && (
        <>
          <h3>{pageTitle}</h3>
          <div className="tab-header">
            <button onClick={() => void refreshAll()}>{tr("Refresh All", "全部刷新")}</button>
            {activeTab === "mcps" && mcpRows.length > 0 && (
              <button disabled={refreshingTools} onClick={() => void discoverMcps()}>
                {refreshingTools ? tr("Discovering…", "发现中…") : tr("Discover tools", "重新发现工具")}
              </button>
            )}
          </div>
        </>
      )}

      {activeTab === "agents" && (
        <div className="agent-workbench">
          {agentEditorMode === "list" ? (
            <section className="agent-card-page">
              <div className="agent-card-page-head">
                <h3>{tr("Agents", "智能体")}</h3>
                <button className="btn-primary" onClick={startCreateAgent}>
                  {tr("Create Agent", "+ 创建智能体")}
                </button>
              </div>
              {agentCards.length ? (
                <div className="agent-card-grid">
                  {agentPagination.items.map((agent) => (
                    <article className="agent-card" key={agent.name}>
                      <div className="agent-card-main">
                        <div className={`agent-card-avatar tone-${agent.tone}`}>
                          {agent.title.slice(0, 1).toUpperCase()}
                        </div>
                        <div className="agent-card-copy">
                          <strong>{agent.title}</strong>
                          <span>{agentSlotLabel(agent.slotKey, tr)}</span>
                        </div>
                      </div>
                      <p>{agent.description}</p>
                      <div className="agent-card-tags">
                        {agent.tags.map((tag) => (
                          <span key={tag}>{tag}</span>
                        ))}
                      </div>
                      <div className="agent-card-actions">
                        <button type="button" onClick={() => startEditAgent(agent.name, agent.config)}>
                          {tr("Edit", "编辑")}
                        </button>
                        <button type="button" className="btn-danger" onClick={() => void deleteAgentFromCard(agent.name, agent.config)}>
                          {tr("Delete", "删除")}
                        </button>
                        <button type="button" className="btn-primary" onClick={() => onOpenAgent?.(agent.name)}>
                          {tr("Open", "打开")}
                        </button>
                      </div>
                    </article>
                  ))}
                </div>
              ) : (
                <div className="tool-empty">{tr("No agents yet.", "暂无智能体。")}</div>
              )}
              <ListPagination {...agentPagination} tr={tr} />
            </section>
          ) : (
          <div className="agent-config-page">
          <section className="agent-config-panel">
            <div className="agent-config-toolbar">
              <div className="agent-config-navigation">
                <Button type="text" icon={<ArrowLeftOutlined />} onClick={() => setAgentEditorMode("list")}>
                  {tr("Back to agents", "返回列表")}
                </Button>
                <div className="agent-config-selectors">
                  <label>
                    {tr("Agent Type", "智能体类型")}
                    <select value={selectedAgentSlot} onChange={(e) => setSelectedAgentSlot(e.target.value as AgentSlotKey)}>
                      {SUPPORTED_AGENT_SLOTS.map((slot) => (
                        <option key={slot.key} value={slot.key}>
                          {agentSlotLabel(slot.key, tr)}
                        </option>
                      ))}
                    </select>
                  </label>
                  <label>
                    {tr("Existing Agent", "已有智能体")}
                    <select
                      value={selectedAgentName}
                      onChange={(e) => {
                        const nextName = e.target.value;
                        setSelectedAgentName(nextName);
                        setAgentEditorMode(nextName ? "edit" : "create");
                      }}
                    >
                      <option value="">{tr("New agent", "新建智能体")}</option>
                      {existingAgentsForType.length ? (
                        existingAgentsForType.map((agent) => (
                          <option key={agent.name} value={agent.name}>
                            {agent.name}
                          </option>
                        ))
                      ) : (
                        <option value="">{tr("Default new configuration", "默认新配置")}</option>
                      )}
                    </select>
                  </label>
                </div>
              </div>
              <div className="agent-config-save-actions">
                <WebPublishButton key={JSON.stringify([userId, selectedAgentConfigKey])} api={api} tr={tr}
                  agentKey={selectedAgentPersisted ? selectedAgentConfigKey : ""} voiceOnly={selectedAgentSlot === "live_model"} />
                <Button onClick={() => void saveAgent(true)} disabled={saveDisabled}>
                  {tr("Save draft", "保存草稿")}
                </Button>
                <Button type="primary" onClick={() => void saveAgent()} disabled={saveDisabled}>
                  {agentEditorMode === "create" ? tr("Create", "创建") : tr("Save", "保存")}
                </Button>
              </div>
            </div>

            <div className="agent-config-head">
              <div>
                <h4>{agentSlotLabel(selectedSlot.key, tr)}</h4>
                <p>{agentSlotDescription(selectedSlot.key, tr)}</p>
              </div>
            </div>

            <div className="agent-config-grid">
              <label>
                {tr("Agent Name", "智能体名字")}
                <input value={agentNameField} onChange={(e) => setAgentNameField(e.target.value)} />
              </label>
              <label>
                {tr("Description", "描述")}
                <input value={agentDescription} onChange={(e) => setAgentDescription(e.target.value)} />
              </label>
              {shouldShowMaxIterations(selectedAgentSlot) && (
                <label>
                  {tr("Max Iterations", "最大迭代次数")}
                  <input
                    type="number"
                    min={1}
                    max={100}
                    value={agentMaxIterations}
                    onChange={(e) => setAgentMaxIterations(Number(e.target.value || 1))}
                  />
                </label>
              )}
              <label>
                {tr("Temperature", "温度")}
                <input
                  type="number"
                  min={0}
                  max={2}
                  step={0.01}
                  value={agentTemperature}
                  onChange={(e) => setAgentTemperature(Number(e.target.value || 0))}
                />
              </label>
              {shouldShowConversationDocs(selectedAgentSlot) && (
                <label>
                  {tr("Conversation Docs", "对话最大文档数")}
                  <input
                    type="number"
                    min={0}
                    max={50}
                    value={agentMaxConversationDocs}
                    onChange={(e) => setAgentMaxConversationDocs(Number(e.target.value || 0))}
                  />
                </label>
              )}
              {selectedAgentSlot === "live" && (
                <label>
                  {tr("Loop Agent", "调用的 Loop Agent 名字")}
                  <select value={liveLoopAgentName} onChange={(e) => setLiveLoopAgentName(e.target.value)}>
                    {loopAgentOptions.length ? (
                      loopAgentOptions.map((name) => (
                        <option key={name} value={name}>
                          {name}
                        </option>
                      ))
                    ) : (
                      <option value="">{tr("No LoopAgent agents available", "没有可用的 LoopAgent 类型智能体")}</option>
                    )}
                  </select>
                </label>
              )}
              {selectedAgentSlot === "live_model" && (
                <label>
                  {tr("LLM Agent", "LLM Agent")}
                  <select value={liveLlmAgentName} onChange={(e) => setLiveLlmAgentName(e.target.value)}>
                    {llmAgentOptions.length ? (
                      llmAgentOptions.map((name) => (
                        <option key={name} value={name}>
                          {name}
                        </option>
                      ))
                    ) : (
                      <option value="">{tr("No LLMAgent agents available", "没有可用的 LLMAgent 类型智能体")}</option>
                    )}
                  </select>
                </label>
              )}
              <div className="agent-toggle-row">
                <label className="checkbox-line agent-memory-toggle">
                  <input type="checkbox" checked={agentReasoningEnabled} onChange={(e) => setAgentReasoningEnabled(e.target.checked)} />
                  {tr("Reasoning", "推理模式")}
                </label>
                <label className="checkbox-line agent-memory-toggle">
                  <input type="checkbox" checked={agentMemory} onChange={(e) => setAgentMemory(e.target.checked)} />
                  {tr("Memory", "记忆")}
                </label>
                {selectedAgentSlot === "rag" && (
                  <label className="checkbox-line agent-memory-toggle">
                    <input
                      type="checkbox"
                      checked={ragKnowledgeBaseOnly}
                      onChange={(e) => setRagKnowledgeBaseOnly(e.target.checked)}
                    />
                    {tr("Knowledge Base Only", "仅知识库回答")}
                  </label>
                )}
              </div>

              {(selectedAgentSlot === "root" || selectedAgentSlot === "llm" || selectedAgentSlot === "rag" || selectedAgentSlot === "live" || selectedAgentSlot === "live_model") && (
                <label className="wide-field">
                  {tr("System Prompt", "系统提示词")}
                  <textarea rows={10} value={agentInstruction} onChange={(e) => setAgentInstruction(e.target.value)} />
                </label>
              )}
              <div style={{ gridColumn: "1 / -1" }}>
                <AgentCatalogPanel key={JSON.stringify([userId, agentEditorMode === "create" ? agentNameField.trim() : selectedAgentName])} api={api} userId={userId}
                  agentName={agentEditorMode === "create" ? agentNameField.trim() : findAgentEntry(agentsMap, SUPPORTED_AGENT_SLOTS.find((item) => item.key === selectedAgentSlot) || SUPPORTED_AGENT_SLOTS[0], selectedAgentName).key}
                  refreshKey={catalogRefresh} tr={tr}
                  onPublished={async () => { await refreshAgents(); setSelectedAgentName(agentNameField.trim()); setAgentEditorMode("edit"); }} />
              </div>

              {selectedAgentSlot === "rag" && (
                <>
                  <label>
                    {tr("Knowledge Base", "知识库")}
                    <Select
                      mode="multiple"
                      value={ragKbIds}
                      onChange={setRagKbIds}
                      options={[...new Set([...kbIds, ...ragKbIds])].map((kbId) => ({ value: kbId, label: kbId }))}
                      placeholder={tr("No Knowledge Base", "不使用知识库")}
                      allowClear
                      showSearch
                      style={{ width: "100%" }}
                    />
                  </label>
                  <label>
                    {tr("Top K per KB", "每库检索数量")}
                    <input type="number" min={1} max={20} value={ragTopK} onChange={(e) => setRagTopK(Number(e.target.value || 3))} />
                  </label>
                  <label>
                    {tr("Retrieval Type", "检索类型")}
                    <select value={ragRetrievalType} onChange={(e) => setRagRetrievalType(e.target.value)}>
                      <option value="rt_hybrid">rt_hybrid</option>
                      <option value="rt_vector">rt_vector</option>
                      <option value="rt_keyword">rt_keyword</option>
                    </select>
                  </label>
                  <label>
                    {tr("Threshold", "阈值")}
                    <input
                      type="number"
                      min={0}
                      max={1}
                      step={0.01}
                      value={ragRetrievalThreshold}
                      onChange={(e) => setRagRetrievalThreshold(Number(e.target.value || 0))}
                    />
                  </label>
                  <label className="wide-field">
                    {tr("Refusal Policy", "拒答配置")}
                    <textarea
                      rows={6}
                      value={ragRefusalInstruction}
                      onChange={(e) => setRagRefusalInstruction(e.target.value)}
                      placeholder={tr("Tell the agent what to say when retrieved knowledge is insufficient.", "知识库内容不足时，告诉智能体应该如何回复。")}
                    />
                  </label>
                </>
              )}

              {selectedAgentSlot === "root" && (
                <section className="root-resource-editor wide-field">
                  {selectedRootToolSet.has("kb_search") && (
                    <section className="kb-search-tool-config">
                      <div className="root-resource-column-head">
                        <div>
                          <h4>{tr("kb_search Config", "kb_search 配置")}</h4>
                          <span className="soft-badge">{tr("Knowledge", "知识库")}</span>
                        </div>
                        <label className="checkbox-line agent-memory-toggle">
                          <input
                            type="checkbox"
                            checked={loopKbSearchEnabled}
                            onChange={(e) => setLoopKbSearchEnabled(e.target.checked)}
                          />
                          {tr("Enabled", "启用")}
                        </label>
                      </div>
                      <div className="kb-search-config-grid">
                        <label>
                          {tr("Knowledge Base", "知识库")}
                          <Select
                            mode="multiple"
                            value={loopKbSearchKbIds}
                            onChange={setLoopKbSearchKbIds}
                            options={[...new Set([...kbIds, ...loopKbSearchKbIds])].map((kbId) => ({ value: kbId, label: kbId }))}
                            placeholder={tr("Default user KB", "默认用户知识库")}
                            allowClear
                            showSearch
                            style={{ width: "100%" }}
                          />
                        </label>
                        <label>
                          {tr("Top K per KB", "每库检索数量")}
                          <input type="number" min={1} max={20} value={loopKbSearchTopK} onChange={(e) => setLoopKbSearchTopK(Number(e.target.value || 3))} />
                        </label>
                        <label>
                          {tr("Retrieval Type", "检索类型")}
                          <select value={loopKbSearchRetrievalType} onChange={(e) => setLoopKbSearchRetrievalType(e.target.value)}>
                            <option value="rt_hybrid">rt_hybrid</option>
                            <option value="rt_vector">rt_vector</option>
                            <option value="rt_keyword">rt_keyword</option>
                          </select>
                        </label>
                        <label>
                          {tr("Threshold", "阈值")}
                          <input
                            type="number"
                            min={0}
                            max={1}
                            step={0.01}
                            value={loopKbSearchRetrievalThreshold}
                            onChange={(e) => setLoopKbSearchRetrievalThreshold(Number(e.target.value || 0))}
                          />
                        </label>
                        <label className="wide-field">
                          {tr("Document IDs", "文档 ID")}
                          <textarea
                            rows={3}
                            value={loopKbSearchDocIds}
                            onChange={(e) => setLoopKbSearchDocIds(e.target.value)}
                            placeholder={tr("Optional, one document ID per line", "可选，每行一个文档 ID")}
                          />
                        </label>
                      </div>
                    </section>
                  )}
                  <div className="root-resource-columns">
                    <div className="root-resource-column">
                      <div className="root-resource-column-head">
                        <div>
                          <h4>{tr("Tools", "工具")}</h4>
                          <span className="soft-badge">{rootTools.length}/{rootToolOptions.size}</span>
                        </div>
                        <div className="root-resource-actions">
                          <button type="button" disabled={refreshingTools} onClick={() => {
                            toolTable.current?.scrollTo(0, 0);
                            void refreshTools();
                          }}>{tr("Refresh", "刷新")}</button>
                          <button type="button" disabled={!availableTools.length} onClick={selectAllRootTools}>{tr("Select All", "全选")}</button>
                          <button type="button" onClick={clearRootTools}>{tr("Clear", "清空")}</button>
                        </div>
                      </div>
                      {toolCatalogError && <div className="tool-empty">
                        {tr("Tool catalog unavailable.", "暂时无法加载工具清单。")}
                      </div>}
                      {toolRows.length ? (
                        <div ref={toolTable} className="root-resource-table-wrap">
                          <table className="root-resource-table tools-table">
                          <colgroup>
                            <col className="resource-name-column" />
                            <col className="resource-category-column" />
                            <col />
                            <col className="resource-status-column" />
                            <col className="resource-action-column" />
                          </colgroup>
                            <thead>
                              <tr>
                                <th>{tr("Name", "名称")}</th>
                                <th>{tr("Category", "分类")}</th>
                                <th>{tr("Description", "描述")}</th>
                                <th>{tr("Status", "状态")}</th>
                                <th>{tr("Action", "操作")}</th>
                              </tr>
                            </thead>
                            <tbody>
                              {toolRows.map((name) => {
                                const selected = selectedRootToolSet.has(name);
                                const available = availableTools.includes(name);
                                const metadata = toolMetadata.get(name);
                                const service = mcpServices.get(name);
                                const description = service && !available
                                  ? tr("No tools available for this service in the current environment.", "当前执行环境未提供该服务的工具。")
                                  : tr(ROOT_TOOL_DESCRIPTIONS[name] || metadata?.description || "",
                                    ROOT_TOOL_DESCRIPTIONS_ZH[name] || metadata?.description || "");
                                const transport = service?.transport || (metadata?.mcp_transport === "streamable-http" ? "Streamable HTTP" : metadata?.mcp_transport);
                                return (
                                  <tr key={name} className={selected ? "selected" : ""}>
                                    <td>
                                      <code>{service?.name ?? (metadata?.mcp_service ? metadata.display_name : undefined) ?? name.replace(/^mcps\./, "")}</code>
                                    </td>
                                    <td><span className="soft-badge">{transport ? `MCP · ${transport}` : tr(ROOT_TOOL_CATEGORIES[name] || "Tool", ROOT_TOOL_CATEGORIES_ZH[name] || "工具")}</span></td>
                                    <td>
                                      {service?.tools.length ? (
                                        <details className="mcp-tool-list">
                                          <summary>{tr(`${service.tools.length} tools`, `${service.tools.length} 个工具`)} · {service.tools.map(t => t.mcp_tool).join("、")}</summary>
                                          {service.tools.map(tool => (
                                            <div key={tool.name}><code>{tool.mcp_tool}</code> {tool.description}</div>
                                          ))}
                                        </details>
                                      ) : <div className="resource-description" title={description}>{description}</div>}
                                    </td>
                                    <td>
                                      {!available && toolCatalog
                                        ? <UnavailableReason service={service?.name} catalog={toolCatalog} tr={tr} />
                                        : <span className={selected && available ? "badge-ok" : "badge-muted"}>
                                            {!available ? tr("Saved", "已配置") : selected ? tr("Enabled", "已启用") : tr("Available", "可用")}
                                          </span>}
                                    </td>
                                    <td>
                                      <button
                                        type="button"
                                        className={selected ? "btn-danger" : "btn-primary"}
                                        disabled={!available && !selected}
                                        onClick={() => toggleRootTool(name)}
                                      >
                                        {selected ? tr("Remove", "移除") : tr("Add", "添加")}
                                      </button>
                                    </td>
                                  </tr>
                                );
                              })}
                            </tbody>
                          </table>
                        </div>
                      ) : toolCatalog && <div className="tool-empty">{tr("No tools available.", "暂无可用工具。")}</div>}
                    </div>

                    <div className="root-resource-column">
                      <div className="root-resource-column-head">
                        <div>
                          <h4>{tr("Skills", "技能")}</h4>
                          <span className="soft-badge">{rootSkills.length}/{skillOptions.length}</span>
                          {rootSkillsAllSelected && <span className="badge-ok">ALL</span>}
                        </div>
                        <div className="root-resource-actions">
                          <button type="button" onClick={selectAllRootSkills}>{tr("Select All", "全选")}</button>
                          <button type="button" onClick={clearRootSkills}>{tr("Clear", "清空")}</button>
                        </div>
                      </div>
                      {skillOptions.length ? (
                        <div className="root-resource-table-wrap">
                          <table className="root-resource-table skills-table">
                          <colgroup>
                            <col className="resource-name-column" />
                            <col className="resource-category-column" />
                            <col />
                            <col className="resource-source-column" />
                            <col className="resource-status-column" />
                            <col className="resource-action-column" />
                          </colgroup>
                            <thead>
                              <tr>
                                <th>{tr("Name", "名称")}</th>
                                <th>{tr("Category", "分类")}</th>
                                <th>{tr("Description", "描述")}</th>
                                <th>{tr("Source", "来源")}</th>
                                <th>{tr("Status", "状态")}</th>
                                <th>{tr("Action", "操作")}</th>
                              </tr>
                            </thead>
                            <tbody>
                              {skillOptions.map((name) => {
                                const detail = skillDetails[name] || {};
                                const selected = selectedRootSkillSet.has(name);
                                const source = String(detail.source || "");
                                const displayName = String(detail.display_name || detail.name || name);
                                return (
                                  <tr key={name} className={selected ? "selected" : ""}>
                                    <td>
                                      <strong>{displayName}</strong>
                                      <code>{String(detail.tool_name || detail.name || name)}</code>
                                    </td>
                                    <td><span className="soft-badge">{skillCategory(name, detail)}</span></td>
                                    <td>
                                      <div className="resource-description" title={String(detail.description || tr("No description", "暂无描述"))}>
                                        {String(detail.description || tr("No description", "暂无描述"))}
                                      </div>
                                    </td>
                                    <td>
                                      <span className={source === "workspace" ? "badge-ok" : "badge-muted"}>{source || "-"}</span>
                                    </td>
                                    <td>
                                      <span className={selected ? "badge-ok" : "badge-muted"}>
                                        {selected ? tr("Enabled", "已启用") : tr("Available", "可用")}
                                      </span>
                                    </td>
                                    <td>
                                      <button
                                        type="button"
                                        className={selected ? "btn-danger" : "btn-primary"}
                                        onClick={() => toggleRootSkill(name)}
                                      >
                                        {selected ? tr("Remove", "移除") : tr("Add", "添加")}
                                      </button>
                                    </td>
                                  </tr>
                                );
                              })}
                            </tbody>
                          </table>
                        </div>
                      ) : (
                        <div className="tool-empty">{tr("No skills available.", "暂无可用技能。")}</div>
                      )}
                    </div>
                  </div>
                </section>
              )}
            </div>
            {agentEditorMode === "edit" && (
              <footer className="agent-config-footer">
                <Button danger disabled={!selectedAgentPersisted} onClick={() => void deleteSelectedAgent()}>
                  {tr("Delete agent", "删除智能体")}
                </Button>
              </footer>
            )}
          </section>
        </div>
          )}
        </div>
      )}

      {activeTab === "mcps" && (
        <div className="mcp-config-page">
          <McpOAuthPanel api={api} tr={tr} />
          <McpConnectionForm key={userId} examples={mcpExamples} onAdd={createMcps} tr={tr} />

          {mcpRows.length ? (
            <div className="mcp-table-wrap">
              <table className="mcp-config-table">
                <thead>
                  <tr>
                    <th>{tr("Name", "名称")}</th>
                    <th>{tr("Transport", "传输方式")}</th>
                    <th>{tr("Connection", "连接配置")}</th>
                    <th>{tr("Discovered tools", "已发现的工具")}</th>
                    <th>{tr("Action", "操作")}</th>
                  </tr>
                </thead>
                <tbody>
                  {mcpPagination.items.map(([name, config]) => {
                    const url = typeof config.url === "string" ? config.url : undefined;
                    const tls = { ...config, ...mcpTlsDrafts[name] };
                    const discovered = mcpServices.get(`mcps.${name}`)?.tools || [];
                    const savedExample = mcpExamples.find(example => example.name === name && example.matches_saved_config);
                    const visibleArgs = savedExample?.transport === "stdio" ? savedExample.args
                      : Array.isArray(config.args) ? config.args.map(String) : [];
                    const maskedArgs = config.args_configured === true && visibleArgs.length === 0;
                    return <tr key={name}>
                      <td><code>{name}</code></td>
                      <td>{url === undefined ? "stdio" : config.type === "streamable-http" ? "Streamable HTTP" : "SSE"}</td>
                      <td>
                        {url !== undefined ? <>
                          <input aria-label={tr("URL", "连接地址")} value={url}
                            placeholder={config.url_configured === true ? MCP_SECRET_MASK : undefined}
                            onChange={(e) => updateMcpServer(name, { url: e.target.value })} />
                          {config.headers_configured === true && <small className="mcp-saved-headers">
                            {tr("Request headers", "请求头")} <code>{MCP_SECRET_MASK}</code>
                          </small>}
                          {(!/^http:\/\//i.test(url) || tls.ssl_verify === "custom" || tls.ssl_verify === "insecure") &&
                            <McpTlsFields value={tls} tr={tr} disabled={refreshingTools}
                              onChange={next => {
                                setError("");
                                setMcpTlsDrafts(prev => ({ ...prev, [name]: next }));
                              }} />}
                        </> : <div className="mcp-stdio-fields">
                          <label>{tr("Startup command", "启动命令")}
                            <input value={Object.prototype.hasOwnProperty.call(mcpStartupDrafts, name)
                              ? mcpStartupDrafts[name]
                              : formatMcpStartup(String(config.command || ""), maskedArgs ? [MCP_SECRET_MASK] : visibleArgs)}
                              onChange={(e) => {
                                const value = e.target.value;
                                setMcpStartupDrafts(previous => ({ ...previous, [name]: value }));
                              }} />
                            {maskedArgs && <small>
                              {tr("Replace **** with the complete new arguments to update them.", "将 **** 替换为完整的新参数即可更新。")}
                            </small>}
                          </label>
                          <label>{tr("Env", "环境变量")}<textarea rows={3} value={envTextFromConfig(config.env)}
                            placeholder={config.env_configured === true ? MCP_SECRET_MASK : undefined}
                            onChange={(e) => updateMcpServer(name, { env: envFromText(e.target.value) })} /></label>
                        </div>}
                      </td>
                      <td>
                        {discovered.length ? discovered.map(tool => <div key={tool.name}><code title={tool.description}>{tool.mcp_tool}</code></div>)
                          : <UnavailableReason service={name} catalog={toolCatalog} tr={tr} />}
                      </td>
                      <td><div className="mcp-row-actions">
                        <button className="btn-primary" onClick={() => void saveMcp(name, config)}>{tr("Save", "保存")}</button>
                        <button className="btn-danger" onClick={() => void removeMcp(name)}>{tr("Delete", "删除")}</button>
                      </div></td>
                    </tr>;
                  })}
                </tbody>
              </table>
            </div>
          ) : (
            <div className="tool-empty">{tr("No MCP configs yet.", "暂无 MCP 配置。")}</div>
          )}
          <ListPagination {...mcpPagination} tr={tr} />
        </div>
      )}

      {activeTab === "skills" && (
        <div className={`skills-page skills-mode-${skillPanel}`}>
          <div className="skills-card-page-head">
            <h3>{tr("Skills", "技能")}</h3>
            <div className="skills-card-toolbar">
              {skillPanel === "installed" && (
                <input value={skillQuery} onChange={(e) => setSkillQuery(e.target.value)} placeholder={tr("Search skills", "搜索技能")} />
              )}
              <button className={skillPanel === "installed" ? "btn-primary" : ""} onClick={() => setSkillPanel(skillPanel === "installed" ? "upload" : "installed")}>
                {skillPanel === "upload" ? tr("Back", "返回") : tr("Add Skill", "+ 添加技能")}
              </button>
            </div>
          </div>
          <div className="skill-tabs" role="tablist" aria-label={tr("Skill sections", "技能分区")}>
            <button className={skillPanel === "installed" ? "active" : ""} onClick={() => setSkillPanel("installed")} role="tab">
              {tr("Installed Skills", "已安装技能")}
            </button>
            <button className={skillPanel === "upload" ? "active" : ""} onClick={() => setSkillPanel("upload")} role="tab">
              {tr("Upload", "上传")}
            </button>
          </div>

          <div className="skills-summary">
            <span className="soft-badge">{tr("Installed", "已安装")}: {skills.length}</span>
            <span className="soft-badge">{tr("Workspace", "工作区")}: {skills.filter((name) => skillDetails[name]?.source === "workspace").length}</span>
            <span className="soft-badge">{tr("Built-in", "内置")}: {skills.filter((name) => skillDetails[name]?.source === "builtin").length}</span>
          </div>

          {skillPanel === "installed" && (
            <div className="skills-layout">
              <section className="skills-list-panel">
                <div className="skill-list-head">
                  <h4>{tr("Installed Skills", "已安装技能")}</h4>
                  <input value={skillQuery} onChange={(e) => setSkillQuery(e.target.value)} placeholder={tr("Search skills", "搜索技能")} />
                </div>
                <div className="skills-grid">
                  {skillPagination.items.map((name) => {
                    const detail = skillDetails[name] || {};
                    const source = String(detail.source || "");
                    const displayName = String(detail.display_name || detail.name || name);
                    return (
                      <article
                        key={name}
                        role="button"
                        tabIndex={0}
                        className={`skill-card ${selectedSkill === name ? "active" : ""}`}
                        onClick={() => {
                          setSelectedSkill(name);
                          setSkillPanel("detail");
                        }}
                        onKeyDown={(event) => {
                          if (event.key !== "Enter" && event.key !== " ") {
                            return;
                          }
                          event.preventDefault();
                          setSelectedSkill(name);
                          setSkillPanel("detail");
                        }}
                      >
                        <span className="skill-card-icon" aria-hidden="true">
                          {displayName.slice(0, 1).toUpperCase()}
                        </span>
                        <span className="skill-card-top">
                          <strong>{displayName}</strong>
                          <span className={source === "workspace" ? "badge-ok" : "badge-muted"}>
                            {source === "workspace" ? tr("Workspace", "工作区") : tr("Built-in", "内置")}
                          </span>
                        </span>
                        <span className="skill-description">{String(detail.description || tr("No description", "暂无描述"))}</span>
                        <span className="skill-footer">
                          <span>{String(detail.name || name)}</span>
                          <span>{asStringList(detail.allowed_tools).length} {tr("tools", "工具")}</span>
                        </span>
                        <span className="skill-card-actions">
                          <button
                            type="button"
                            onClick={(event) => {
                              event.stopPropagation();
                              setSelectedSkill(name);
                              setSkillPanel("detail");
                            }}
                          >
                            {tr("Details", "详情")}
                          </button>
                          <button
                            type="button"
                            className="btn-danger"
                            disabled={source !== "workspace"}
                            onClick={(event) => {
                              event.stopPropagation();
                              void removeSkill(name);
                            }}
                          >
                            {tr("Delete", "删除")}
                          </button>
                        </span>
                      </article>
                    );
                  })}
                  {!filteredSkills.length && <div className="tool-empty">{tr("No skills matched.", "没有匹配的技能。")}</div>}
                </div>
                <ListPagination {...skillPagination} tr={tr} />
              </section>

              <section className="skill-detail-panel">
                {selectedSkill ? (
                  <>
                    <div className="skill-detail-head">
                      <div>
                        <h4>{String(selectedSkillDetail.display_name || selectedSkillDetail.name || selectedSkill)}</h4>
                        <p>{String(selectedSkillDetail.description || tr("No description", "暂无描述"))}</p>
                      </div>
                      <button className="btn-danger" disabled={!selectedSkillIsWorkspace} onClick={() => void removeSkill()}>
                        {tr("Delete Skill", "删除技能")}
                      </button>
                    </div>

                    <div className="skill-detail-meta">
                      <span className={selectedSkillIsWorkspace ? "badge-ok" : "badge-muted"}>
                        {selectedSkillIsWorkspace ? tr("Workspace", "工作区") : tr("Built-in Readonly", "内置只读")}
                      </span>
                      <span className="soft-badge">{String(selectedSkillDetail.tool_name || selectedSkillDetail.name || selectedSkill)}</span>
                    </div>

                    <div className="skill-info-grid">
                      <div>
                        <span>{tr("Skill Directory", "技能目录")}</span>
                        <code>{String(selectedSkillDetail.skill_dir || "-")}</code>
                      </div>
                      <div>
                        <span>{tr("Source", "来源")}</span>
                        <code>{String(selectedSkillDetail.source || "-")}</code>
                      </div>
                      <div>
                        <span>{tr("Name", "名称")}</span>
                        <code>{String(selectedSkillDetail.name || selectedSkill)}</code>
                      </div>
                      <div>
                        <span>{tr("Allowed Tools", "可用工具")}</span>
                        <code>{selectedSkillAllowedTools.length ? selectedSkillAllowedTools.join(", ") : "-"}</code>
                      </div>
                    </div>

                    <details className="skill-json-panel" open>
                      <summary>{tr("Parameters", "参数")}</summary>
                      <pre>{pretty(selectedSkillParameters)}</pre>
                    </details>
                    <details className="skill-json-panel">
                      <summary>{tr("Execution", "执行配置")}</summary>
                      <pre>{pretty(selectedSkillExecution)}</pre>
                    </details>
                  </>
                ) : (
                  <div className="tool-empty">{tr("Select a skill to inspect.", "请选择一个技能查看详情。")}</div>
                )}
              </section>
            </div>
          )}

          {skillPanel === "detail" && (
            <section className="skill-detail-panel skill-detail-page">
              {selectedSkill ? (
                <>
                  {selectedSkillMarkdown ? (
                    <div
                      className="skill-md-content markdown-content"
                      dangerouslySetInnerHTML={{ __html: renderMarkdownToHtml(normalizeMarkdownForRender(selectedSkillMarkdown)) }}
                    />
                  ) : (
                    <div className="tool-empty">{tr("No SKILL.md content.", "暂无 SKILL.md 内容。")}</div>
                  )}
                  <div className="skill-detail-head">
                    <div>
                      <h4>{String(selectedSkillDetail.display_name || selectedSkillDetail.name || selectedSkill)}</h4>
                      <p>{String(selectedSkillDetail.description || tr("No description", "暂无描述"))}</p>
                    </div>
                    <div className="skill-detail-actions">
                      <button type="button" onClick={() => setSkillPanel("installed")}>
                        {tr("Back", "返回")}
                      </button>
                      <button className="btn-danger" disabled={!selectedSkillIsWorkspace} onClick={() => void removeSkill()}>
                        {tr("Delete Skill", "删除技能")}
                      </button>
                    </div>
                  </div>

                  <div className="skill-detail-meta">
                    <span className={selectedSkillIsWorkspace ? "badge-ok" : "badge-muted"}>
                      {selectedSkillIsWorkspace ? tr("Workspace", "工作区") : tr("Built-in Readonly", "内置只读")}
                    </span>
                    <span className="soft-badge">{String(selectedSkillDetail.tool_name || selectedSkillDetail.name || selectedSkill)}</span>
                  </div>

                  <div className="skill-info-grid">
                    <div>
                      <span>{tr("Skill Directory", "技能目录")}</span>
                      <code>{String(selectedSkillDetail.skill_dir || "-")}</code>
                    </div>
                    <div>
                      <span>{tr("Source", "来源")}</span>
                      <code>{String(selectedSkillDetail.source || "-")}</code>
                    </div>
                    <div>
                      <span>{tr("Name", "名称")}</span>
                      <code>{String(selectedSkillDetail.name || selectedSkill)}</code>
                    </div>
                    <div>
                      <span>{tr("Allowed Tools", "可用工具")}</span>
                      <code>{selectedSkillAllowedTools.length ? selectedSkillAllowedTools.join(", ") : "-"}</code>
                    </div>
                  </div>

                  <details className="skill-json-panel" open>
                    <summary>{tr("Parameters", "参数")}</summary>
                    <pre>{pretty(selectedSkillParameters)}</pre>
                  </details>
                  <details className="skill-json-panel">
                    <summary>{tr("Execution", "执行配置")}</summary>
                    <pre>{pretty(selectedSkillExecution)}</pre>
                  </details>
                </>
              ) : (
                <div className="tool-empty">{tr("Select a skill to inspect.", "请选择一个技能查看详情。")}</div>
              )}
            </section>
          )}

          {skillPanel === "upload" && (
            <section className="skill-upload-panel">
              <div>
                <h4>{tr("Upload Skill Package", "上传技能包")}</h4>
                <p className="hint">{tr("Install local skill archives into the workspace skill directory.", "将本地技能压缩包安装到工作区技能目录。")}</p>
              </div>
              <div className="upload-row">
                <label>
                  {tr("Package", "技能包")}
                  <input
                    type="file"
                    multiple
                    accept=".zip,.tar,.gz,.bz2,.xz,.tgz,.tbz,.txz"
                    onChange={(e) => setSkillUploadFiles(Array.from(e.target.files || []))}
                  />
                </label>
                <span className="soft-badge">{skillUploadInfo}</span>
                <button className="btn-primary" disabled={!skillUploadFiles.length || skillUploadBusy} onClick={() => void uploadSkills()}>
                  {skillUploadBusy ? tr("Uploading...", "上传中...") : tr("Upload Skills", "上传技能")}
                </button>
              </div>
              {skillUploadFiles.length > 0 && (
                <div className="skill-upload-list">
                  {skillUploadFiles.map((file) => (
                    <div key={`${file.name}-${file.size}`} className="skill-upload-row">
                      <span>{file.name}</span>
                      <span>{(file.size / 1024).toFixed(1)} KB</span>
                    </div>
                  ))}
                </div>
              )}
            </section>
          )}
        </div>
      )}

      {error && <p className="error-text">{error}</p>}
      {notice && <p className="ok-text">{notice}</p>}
    </div>
  );
}
