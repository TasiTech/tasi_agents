import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import type { DragEvent as ReactDragEvent, KeyboardEvent as ReactKeyboardEvent, PointerEvent as ReactPointerEvent } from "react";
import { ApiClient, type WorkflowTool } from "../api/client";
import WebPublishButton from "../components/WebPublishButton";
import ListPagination, { useListPagination } from "../components/ListPagination";
import type { TranslateFn } from "../types";

interface WorkflowsPageProps {
  api: ApiClient;
  userId: string;
  tr: TranslateFn;
}

type WorkflowNodeType =
  | "start"
  | "llm"
  | "kb_search"
  | "tool"
  | "agent"
  | "if_else"
  | "template"
  | "variable_assigner"
  | "document_parse"
  | "human_input"
  | "answer";

interface WorkflowNodeDraft {
  id: string;
  type: WorkflowNodeType;
  x: number;
  y: number;
  config: Record<string, unknown>;
}

interface WorkflowEdge {
  source: string;
  target: string;
  label: string;
  field: "next" | "then" | "else";
}

interface ConnectionDragState {
  sourceId: string;
  x: number;
  y: number;
  edgeField?: WorkflowEdge["field"];
}

interface CanvasPanState {
  pointerId: number;
  startX: number;
  startY: number;
  scrollLeft: number;
  scrollTop: number;
}

interface ToolParameterSchema {
  type?: string | string[];
  title?: string;
  description?: string;
  default?: unknown;
  enum?: unknown[];
  properties?: Record<string, unknown>;
  required?: string[];
}

interface WorkflowSkillOption {
  name: string;
}

type WorkflowEditorMode = "list" | "edit" | "create";

const NODE_WIDTH = 220;
const NODE_HEIGHT = 108;
const EDGE_ENDPOINT_SIZE = 18;
const WORKFLOW_HANDLE_SIZE = 8;
const WORKFLOW_HANDLE_OUTSET = 5;
const CANVAS_WIDTH = 1600;
const CANVAS_HEIGHT = 980;
const MIN_ZOOM = 0.5;
const MAX_ZOOM = 1.6;

const NODE_TYPES: Array<{
  type: WorkflowNodeType;
  labelEn: string;
  labelZh: string;
  descriptionEn: string;
  descriptionZh: string;
}> = [
  { type: "start", labelEn: "Start", labelZh: "开始", descriptionEn: "Workflow entry point.", descriptionZh: "工作流入口，负责接收初始输入并进入下一步。" },
  { type: "llm", labelEn: "LLM", labelZh: "大模型", descriptionEn: "Call the configured model with instructions and prompts.", descriptionZh: "调用已配置的大模型，根据指令和提示词生成结果。" },
  { type: "kb_search", labelEn: "Knowledge", labelZh: "知识库", descriptionEn: "Retrieve relevant context from a knowledge base.", descriptionZh: "从知识库检索相关上下文，供后续节点使用。" },
  { type: "tool", labelEn: "Tool", labelZh: "工具", descriptionEn: "Call a server-side tool with structured arguments.", descriptionZh: "调用服务端工具，并传入结构化参数。" },
  { type: "agent", labelEn: "Agent", labelZh: "智能体", descriptionEn: "Delegate part of the workflow to another agent.", descriptionZh: "把当前步骤委托给另一个智能体处理。" },
  { type: "if_else", labelEn: "If / Else", labelZh: "条件分支", descriptionEn: "Route execution by a condition.", descriptionZh: "根据条件判断，把执行流分到不同节点。" },
  { type: "template", labelEn: "Template", labelZh: "模板", descriptionEn: "Format text or variables before the next step.", descriptionZh: "格式化文本或变量，整理后交给下一步。" },
  { type: "variable_assigner", labelEn: "Assign", labelZh: "变量赋值", descriptionEn: "Create or update workflow variables.", descriptionZh: "创建或更新工作流变量，便于后续节点引用。" },
  { type: "document_parse", labelEn: "Document", labelZh: "文档解析", descriptionEn: "Parse a file into workflow-readable content.", descriptionZh: "解析文件内容，让工作流后续节点可以读取。" },
  { type: "human_input", labelEn: "Human", labelZh: "人工输入", descriptionEn: "Pause and ask a person for input or review.", descriptionZh: "暂停流程，等待人工输入或审核。" },
  { type: "answer", labelEn: "Answer", labelZh: "最终回答", descriptionEn: "Return final content to the user.", descriptionZh: "输出最终内容并结束当前工作流路径。" },
];

const NODE_CLASS: Record<WorkflowNodeType, string> = {
  start: "node-start",
  llm: "node-llm",
  kb_search: "node-kb",
  tool: "node-tool",
  agent: "node-agent",
  if_else: "node-router",
  template: "node-template",
  variable_assigner: "node-assign",
  document_parse: "node-doc",
  human_input: "node-human",
  answer: "node-answer",
};

const CONDITION_OPERATORS: Array<{ value: "eq" | "ne"; labelEn: string; labelZh: string }> = [
  { value: "eq", labelEn: "Equals", labelZh: "等于" },
  { value: "ne", labelEn: "Not equals", labelZh: "不等于" },
];

const CONDITION_RIGHT_OPTIONS = [
  { value: "", labelEn: "Empty value", labelZh: "空值" },
];

function asRecord(value: unknown): Record<string, unknown> {
  return value && typeof value === "object" && !Array.isArray(value) ? (value as Record<string, unknown>) : {};
}

function asStringArray(value: unknown): string[] {
  return Array.isArray(value) ? value.map((item) => String(item).trim()).filter(Boolean) : [];
}

function isWorkflowNodeType(value: string): value is WorkflowNodeType {
  return NODE_TYPES.some((item) => item.type === value);
}

function nodeTypeMeta(type: WorkflowNodeType): (typeof NODE_TYPES)[number] {
  return NODE_TYPES.find((item) => item.type === type) || NODE_TYPES[0];
}

function nodeTypeLabel(type: WorkflowNodeType, tr: TranslateFn): string {
  const meta = nodeTypeMeta(type);
  return tr(meta.labelEn, meta.labelZh);
}

function nodeTypeDescription(type: WorkflowNodeType, tr: TranslateFn): string {
  const meta = nodeTypeMeta(type);
  return tr(meta.descriptionEn, meta.descriptionZh);
}

function clampZoom(value: number): number {
  return Math.min(MAX_ZOOM, Math.max(MIN_ZOOM, Number(value.toFixed(2))));
}

function normalizeConditionOperator(op: unknown): "eq" | "ne" {
  const normalized = String(op || "").trim().toLowerCase();
  if (["eq", "equals", "==", "empty", "falsy"].includes(normalized)) {
    return "eq";
  }
  return "ne";
}

function previousNodeFor(nodes: WorkflowNodeDraft[], targetId: string): WorkflowNodeDraft | undefined {
  return nodes.find((node) => {
    if (String(node.config.next || "") === targetId) {
      return true;
    }
    if (node.type !== "if_else") {
      return false;
    }
    const condition = asRecord(node.config.condition);
    return condition.then === targetId || condition.else === targetId;
  });
}

function nodeOutputVariable(node: WorkflowNodeDraft): string {
  return String(node.config.output_key || node.id).trim() || node.id;
}

function previousOutputTemplate(previousNode: WorkflowNodeDraft | undefined): string {
  if (!previousNode) {
    return "{{_previous_output}}";
  }
  const variable = nodeOutputVariable(previousNode);
  if (previousNode.type === "kb_search") {
    return `{{${variable}.result}}`;
  }
  if (previousNode.type === "document_parse") {
    return `{{${variable}.content}}`;
  }
  if (previousNode.type === "tool") {
    return `{{${variable}.content}}`;
  }
  return `{{${variable}}}`;
}

function conditionLeftTemplate(nodes: WorkflowNodeDraft[], nodeId: string): string {
  return previousOutputTemplate(previousNodeFor(nodes, nodeId));
}

function normalizeConditionConfig(node: WorkflowNodeDraft, nodes: WorkflowNodeDraft[]): Record<string, unknown> {
  if (node.type !== "if_else") {
    return node.config;
  }
  const condition = asRecord(node.config.condition);
  const op = normalizeConditionOperator(condition.op);
  const nextCondition: Record<string, unknown> = {
    ...condition,
    left: conditionLeftTemplate(nodes, node.id),
    op,
    right: "",
  };
  return { ...node.config, condition: nextCondition };
}

function defaultNodeConfig(type: WorkflowNodeType): Record<string, unknown> {
  switch (type) {
    case "start":
      return { type, next: "" };
    case "llm":
      return {
        type,
        instruction: "You are a helpful workflow step.",
        prompt: "Question: {{query}}\n\nKnowledge context:\n{{references.result}}\n\nAnswer the question using the knowledge context when it is relevant.",
        stream: true,
        output_key: "llm_result",
        next: "",
      };
    case "kb_search":
      return {
        type,
        query: "{{query}}",
        kb_id: "",
        top_k: 3,
        retrieval_type: "rt_hybrid",
        retrieval_threshold: 0.1,
        output_key: "references",
        next: "",
      };
    case "tool":
      return { type, tool: "", args: {}, output_key: "tool_result", next: "" };
    case "agent":
      return { type, agent: "", input: "{{query}}", instruction: "", max_iterations: 5, skills: [], tools: [], kb_id: "", output_key: "agent_result", next: "" };
    case "if_else":
      return {
        type,
        condition: { left: "{{_previous_output}}", op: "ne", right: "", then: "", else: "" },
      };
    case "template":
      return { type, template: "{{query}}", output_key: "draft", next: "" };
    case "variable_assigner":
      return { type, value: "{{_previous_output}}", assignments: {}, output_key: "assigned", next: "" };
    case "document_parse":
      return { type, path: "", output_key: "doc", next: "" };
    case "human_input":
      return { type, prompt: "Please review before continuing.", output_key: "human_prompt" };
    case "answer":
      return { type, content: "{{query}}" };
    default:
      return { type };
  }
}

function defaultWorkflowNodes(): WorkflowNodeDraft[] {
  const defaults: WorkflowNodeDraft[] = [
    { id: "start", type: "start", x: 80, y: 120, config: defaultNodeConfig("start") },
    { id: "knowledge", type: "kb_search", x: 360, y: 120, config: defaultNodeConfig("kb_search") },
    { id: "llm", type: "llm", x: 640, y: 120, config: defaultNodeConfig("llm") },
    { id: "answer", type: "answer", x: 920, y: 120, config: { ...defaultNodeConfig("answer"), content: "{{llm_result}}" } },
  ];
  return defaults.map((node, index, currentNodes) => ({
    ...node,
    config: index < currentNodes.length - 1 ? { ...node.config, next: currentNodes[index + 1].id } : node.config,
  }));
}

function agentConfigKey(entryKey: string, config: Record<string, unknown>): string {
  return String(config._config_key || entryKey).trim() || entryKey;
}

function nodeTypeOf(config: Record<string, unknown>): WorkflowNodeType {
  const type = String(config.type || "llm") as WorkflowNodeType;
  return isWorkflowNodeType(type) ? type : "llm";
}

function nodesFromWorkflow(workflow: Record<string, unknown>): WorkflowNodeDraft[] {
  const rawNodes = asRecord(workflow.nodes);
  const entries = Object.entries(rawNodes);
  if (!entries.length) {
    return defaultWorkflowNodes();
  }
  return entries.map(([id, rawConfig], index) => {
    const config = asRecord(rawConfig);
    const ui = asRecord(config.ui);
    const type = nodeTypeOf(config);
    return {
      id,
      type,
      x: Number(ui.x ?? 80 + (index % 4) * 280),
      y: Number(ui.y ?? 90 + Math.floor(index / 4) * 170),
      config: { ...config, type },
    };
  });
}

function workflowFromNodes(nodes: WorkflowNodeDraft[], maxSteps: number): Record<string, unknown> {
  const nodeMap: Record<string, Record<string, unknown>> = {};
  nodes.forEach((node) => {
    const config = normalizeConditionConfig(node, nodes);
    nodeMap[node.id] = {
      ...config,
      type: node.type,
      ui: { x: Math.round(node.x), y: Math.round(node.y) },
    };
  });
  const startNode = nodes.find((node) => node.type === "start") || nodes[0];
  return {
    start: startNode?.id || "start",
    max_steps: maxSteps,
    nodes: nodeMap,
  };
}

function edgesFromNodes(nodes: WorkflowNodeDraft[]): WorkflowEdge[] {
  const nodeIds = new Set(nodes.map((node) => node.id));
  const edges: WorkflowEdge[] = [];
  const addEdge = (source: string, target: unknown, label: string, field: WorkflowEdge["field"]): void => {
    const targetId = String(target || "").trim();
    if (!targetId || !nodeIds.has(targetId) || source === targetId) {
      return;
    }
    edges.push({ source, target: targetId, label, field });
  };

  nodes.forEach((node) => {
    if (node.type === "if_else") {
      const condition = asRecord(node.config.condition);
      addEdge(node.id, condition.then, "true", "then");
      addEdge(node.id, condition.else, "false", "else");
    }
    addEdge(node.id, node.config.next, "next", "next");
  });
  return edges;
}

function uniqueNodeId(nodes: WorkflowNodeDraft[], type: WorkflowNodeType): string {
  const taken = new Set(nodes.map((node) => node.id));
  let index = 1;
  while (taken.has(`${type}_${index}`)) {
    index += 1;
  }
  return `${type}_${index}`;
}

function recordToPairsText(value: unknown): string {
  return Object.entries(asRecord(value))
    .map(([key, item]) => `${key}=${typeof item === "string" ? item : JSON.stringify(item)}`)
    .join("\n");
}

function pairsTextToRecord(text: string): Record<string, unknown> {
  const record: Record<string, unknown> = {};
  text.split(/\r?\n/).forEach((line) => {
    const trimmed = line.trim();
    if (!trimmed) {
      return;
    }
    const separatorIndex = trimmed.indexOf("=");
    const key = (separatorIndex >= 0 ? trimmed.slice(0, separatorIndex) : trimmed).trim();
    if (!key) {
      return;
    }
    const rawValue = separatorIndex >= 0 ? trimmed.slice(separatorIndex + 1).trim() : "";
    if (!rawValue) {
      record[key] = "";
      return;
    }
    try {
      record[key] = JSON.parse(rawValue);
    } catch {
      record[key] = rawValue;
    }
  });
  return record;
}

function toolLabel(tool: WorkflowTool): string {
  if (tool.mcp_service && tool.mcp_tool) return `${tool.mcp_service} · ${tool.mcp_tool}`;
  const displayName = String(tool.display_name || tool.name || "").trim();
  const name = String(tool.name || "").trim();
  return displayName && displayName !== name ? `${displayName} (${name})` : name;
}

function toolParameterSchema(tool: WorkflowTool | undefined): ToolParameterSchema {
  return asRecord(tool?.parameters) as ToolParameterSchema;
}

function toolSchemaProperties(tool: WorkflowTool | undefined): Record<string, ToolParameterSchema> {
  const properties = asRecord(toolParameterSchema(tool).properties);
  return Object.fromEntries(Object.entries(properties).map(([key, value]) => [key, asRecord(value) as ToolParameterSchema]));
}

function toolSchemaRequired(tool: WorkflowTool | undefined): Set<string> {
  const required = toolParameterSchema(tool).required;
  return new Set(Array.isArray(required) ? required.map((item) => String(item)) : []);
}

function firstSchemaType(schema: ToolParameterSchema): string {
  return Array.isArray(schema.type) ? String(schema.type[0] || "") : String(schema.type || "");
}

function defaultValueForSchema(schema: ToolParameterSchema): unknown {
  if (schema.default !== undefined) {
    return schema.default;
  }
  if (Array.isArray(schema.enum) && schema.enum.length) {
    return schema.enum[0];
  }
  const type = firstSchemaType(schema);
  if (type === "boolean") {
    return false;
  }
  if (type === "integer" || type === "number") {
    return "";
  }
  if (type === "array") {
    return [];
  }
  if (type === "object") {
    return {};
  }
  return "";
}

function defaultArgsForTool(tool: WorkflowTool | undefined, existingArgs: Record<string, unknown> = {}): Record<string, unknown> {
  const properties = toolSchemaProperties(tool);
  if (!Object.keys(properties).length) {
    return { ...existingArgs };
  }
  return Object.fromEntries(
    Object.entries(properties).map(([key, schema]) => [
      key,
      existingArgs[key] !== undefined ? existingArgs[key] : defaultValueForSchema(schema),
    ]),
  );
}

function coerceToolArgValue(value: string | boolean, schema: ToolParameterSchema): unknown {
  const type = firstSchemaType(schema);
  if (type === "boolean") {
    return Boolean(value);
  }
  if (Array.isArray(schema.enum)) {
    const matched = schema.enum.find((item) => String(item) === String(value));
    return matched !== undefined ? matched : value;
  }
  if (type === "integer") {
    if (value === "") {
      return "";
    }
    const parsed = Number.parseInt(String(value), 10);
    return Number.isNaN(parsed) ? value : parsed;
  }
  if (type === "number") {
    if (value === "") {
      return "";
    }
    const parsed = Number(String(value));
    return Number.isNaN(parsed) ? value : parsed;
  }
  if (type === "array" || type === "object") {
    try {
      return JSON.parse(String(value));
    } catch {
      return value;
    }
  }
  return value;
}

function toolArgInputValue(value: unknown, schema: ToolParameterSchema): string {
  const type = firstSchemaType(schema);
  if ((type === "array" || type === "object") && typeof value !== "string") {
    return JSON.stringify(value ?? defaultValueForSchema(schema), null, 2);
  }
  return String(value ?? "");
}

function shouldUseTextareaForToolArg(name: string, schema: ToolParameterSchema): boolean {
  if (firstSchemaType(schema) !== "string") {
    return false;
  }
  const normalized = name.toLowerCase();
  return ["command", "cmd", "prompt", "query", "input", "script"].some((keyword) => normalized.includes(keyword));
}

export default function WorkflowsPage({ api, userId, tr }: WorkflowsPageProps): JSX.Element {
  const canvasRef = useRef<HTMLDivElement | null>(null);
  const canvasScrollRef = useRef<HTMLElement | null>(null);
  const suppressConnectionClickRef = useRef(false);
  const connectDragRef = useRef<ConnectionDragState | null>(null);
  const canvasPanRef = useRef<CanvasPanState | null>(null);
  const [agentsMap, setAgentsMap] = useState<Record<string, Record<string, unknown>>>({});
  const [workflowEditorMode, setWorkflowEditorMode] = useState<WorkflowEditorMode>("list");
  const [selectedWorkflowName, setSelectedWorkflowName] = useState("");
  const [workflowName, setWorkflowName] = useState("workflow_agent");
  const [workflowDescription, setWorkflowDescription] = useState("");
  const [workflowInstruction, setWorkflowInstruction] = useState("Execute the configured workflow reliably.");
  const [maxSteps, setMaxSteps] = useState(20);
  const [nodes, setNodes] = useState<WorkflowNodeDraft[]>(() => defaultWorkflowNodes());
  const [selectedNodeId, setSelectedNodeId] = useState("start");
  const [editorCollapsed, setEditorCollapsed] = useState(false);
  const [connectingFrom, setConnectingFrom] = useState("");
  const [connectDrag, setConnectDrag] = useState<ConnectionDragState | null>(null);
  const [dragState, setDragState] = useState<{ id: string; dx: number; dy: number } | null>(null);
  const [isCanvasPanning, setIsCanvasPanning] = useState(false);
  const [cutNode, setCutNode] = useState<WorkflowNodeDraft | null>(null);
  const [canvasZoom, setCanvasZoom] = useState(1);
  const [kbIds, setKbIds] = useState<string[]>([]);
  const [workflowTools, setWorkflowTools] = useState<WorkflowTool[]>([]);
  const [workflowSkills, setWorkflowSkills] = useState<WorkflowSkillOption[]>([]);
  const [designerPrompt, setDesignerPrompt] = useState("");
  const [designerBusy, setDesignerBusy] = useState(false);
  const [notice, setNotice] = useState("");
  const [error, setError] = useState("");

  const workflowAgents = useMemo(
    () =>
      Object.entries(agentsMap)
        .filter(([, config]) => String(config.agent_class || "") === "WorkflowAgent")
        .map(([name, config]) => ({ name, config, key: agentConfigKey(name, config) }))
        .sort((a, b) => a.name.localeCompare(b.name)),
    [agentsMap],
  );
  const pagination = useListPagination(workflowAgents, userId);
  const selectedNode = nodes.find((node) => node.id === selectedNodeId) || nodes[0];
  const edges = useMemo(() => edgesFromNodes(nodes), [nodes]);
  const selectedToolName = String(selectedNode?.config.tool || selectedNode?.config.tool_name || "").trim();
  const selectedWorkflowTool = workflowTools.find((tool) => tool.name === selectedToolName || tool.legacy_name === selectedToolName || tool.display_name === selectedToolName);
  const selectedToolSelectValue = selectedWorkflowTool?.name || selectedToolName;

  const loadAgents = useCallback(async (): Promise<void> => {
    setError("");
    try {
      const result = await api.getAgents(userId);
      setAgentsMap(result.agents || {});
    } catch (e) {
      setError(String(e));
      setAgentsMap({});
    }
  }, [api, userId]);

  const loadKbs = useCallback(async (): Promise<void> => {
    try {
      const result = await api.listKbs(userId);
      setKbIds([...(result.kb_ids || []), ...(result.shared_kbs || [])]);
    } catch {
      setKbIds([]);
    }
  }, [api, userId]);

  const loadTools = useCallback(async (): Promise<void> => {
    try {
      const result = await api.getTools(userId);
      setWorkflowTools(result.tools || []);
    } catch {
      setWorkflowTools([]);
    }
  }, [api, userId]);

  const loadSkills = useCallback(async (): Promise<void> => {
    try {
      const result = await api.getSkills(userId);
      const details = asRecord(result.skill_details);
      const names = result.skills || Object.keys(details);
      setWorkflowSkills(
        names
          .map((name) => ({ name }))
          .filter((skill) => skill.name.trim())
          .sort((a, b) => a.name.localeCompare(b.name)),
      );
    } catch {
      setWorkflowSkills([]);
    }
  }, [api, userId]);

  useEffect(() => {
    void loadAgents();
  }, [loadAgents]);

  const editorOpen = workflowEditorMode !== "list";
  useEffect(() => {
    if (editorOpen) void Promise.allSettled([loadKbs(), loadTools(), loadSkills()]);
  }, [editorOpen, loadKbs, loadTools, loadSkills]);

  const loadWorkflowIntoEditor = (selected: { name: string; config: Record<string, unknown> }): void => {
    const workflow = asRecord(selected.config.workflow);
    const nextNodes = nodesFromWorkflow(workflow);
    setSelectedWorkflowName(selected.name);
    setWorkflowName(String(selected.config.name || selected.name));
    setWorkflowDescription(String(selected.config.description || ""));
    setWorkflowInstruction(String(selected.config.instruction || ""));
    setMaxSteps(Number(workflow.max_steps || selected.config.max_steps || 20));
    setNodes(nextNodes);
    setSelectedNodeId(nextNodes[0]?.id || "");
  };

  const currentWorkflowAgentConfig = (): Record<string, unknown> => ({
    agent_class: "WorkflowAgent",
    name: workflowName.trim() || "workflow_agent",
    description: workflowDescription,
    instruction: workflowInstruction,
    memory: true,
    workflow: workflowFromNodes(nodes, maxSteps),
  });

  const applyWorkflowAgentConfig = (agentConfig: Record<string, unknown>): void => {
    const workflow = asRecord(agentConfig.workflow);
    const nextNodes = nodesFromWorkflow(workflow);
    setWorkflowName(String(agentConfig.name || workflowName || "workflow_agent"));
    setWorkflowDescription(String(agentConfig.description || ""));
    setWorkflowInstruction(String(agentConfig.instruction || ""));
    setMaxSteps(Number(workflow.max_steps || agentConfig.max_steps || 20));
    setNodes(nextNodes);
    setSelectedNodeId(nextNodes[0]?.id || "");
  };

  const updateSelectedConfig = (patch: Record<string, unknown>): void => {
    if (!selectedNode) {
      return;
    }
    setNodes((current) =>
      current.map((node) =>
        node.id === selectedNode.id
          ? { ...node, config: { ...node.config, ...patch, type: node.type } }
          : node,
      ),
    );
  };

  const selectTool = (toolName: string): void => {
    const tool = workflowTools.find((item) => item.name === toolName);
    updateSelectedConfig({ tool: toolName, args: defaultArgsForTool(tool) });
  };

  const toggleAgentSkill = (skillName: string, checked: boolean): void => {
    const current = new Set(asStringArray(selectedNode?.config.skills));
    if (checked) {
      current.add(skillName);
    } else {
      current.delete(skillName);
    }
    updateSelectedConfig({ skills: Array.from(current).sort((a, b) => a.localeCompare(b)) });
  };

  const toggleAgentTool = (toolName: string, checked: boolean): void => {
    const current = new Set(selectedAgentTools);
    if (checked) {
      current.add(toolName);
    } else {
      current.delete(toolName);
    }
    updateSelectedConfig({ tools: Array.from(current).sort((a, b) => a.localeCompare(b)) });
  };

  const setAllAgentSkills = (checked: boolean): void => {
    updateSelectedConfig({ skills: checked ? workflowSkills.map((skill) => skill.name).sort((a, b) => a.localeCompare(b)) : [] });
  };

  const setAllAgentTools = (checked: boolean): void => {
    updateSelectedConfig({ tools: checked ? workflowTools.map((tool) => tool.name).sort((a, b) => a.localeCompare(b)) : [] });
  };

  const updateToolArg = (name: string, schema: ToolParameterSchema, value: string | boolean): void => {
    const args = asRecord(selectedNode?.config.args);
    updateSelectedConfig({ args: { ...args, [name]: coerceToolArgValue(value, schema) } });
  };

  useEffect(() => {
    if (!selectedNode || selectedNode.type !== "kb_search" || !kbIds.length || selectedNode.config.kb_id) {
      return;
    }
    updateSelectedConfig({ kb_id: kbIds[0] });
  }, [kbIds, selectedNode?.config.kb_id, selectedNode?.id, selectedNode?.type]);

  const addNodeAt = (type: WorkflowNodeType, x: number, y: number): void => {
    const id = uniqueNodeId(nodes, type);
    const config = defaultNodeConfig(type);
    if (type === "kb_search" && kbIds.length && !config.kb_id) {
      config.kb_id = kbIds[0];
    }
    const node: WorkflowNodeDraft = {
      id,
      type,
      x: Math.max(16, Math.min(CANVAS_WIDTH - NODE_WIDTH - 16, x)),
      y: Math.max(16, Math.min(CANVAS_HEIGHT - NODE_HEIGHT - 16, y)),
      config,
    };
    setNodes((current) => [...current, node]);
    setSelectedNodeId(id);
  };

  const addNode = (type: WorkflowNodeType): void => {
    addNodeAt(type, 140 + (nodes.length % 4) * 260, 120 + Math.floor(nodes.length / 4) * 160);
  };

  const removeNodeById = (removedId: string): void => {
    setNodes((current) =>
      current
        .filter((node) => node.id !== removedId)
        .map((node) => {
          const nextConfig = { ...node.config };
          if (nextConfig.next === removedId) {
            nextConfig.next = "";
          }
          const condition = asRecord(nextConfig.condition);
          if (condition.then === removedId || condition.else === removedId) {
            nextConfig.condition = {
              ...condition,
              then: condition.then === removedId ? "" : condition.then,
              else: condition.else === removedId ? "" : condition.else,
            };
          }
          return { ...node, config: nextConfig };
        }),
    );
    setSelectedNodeId(nodes.find((node) => node.id !== removedId)?.id || "");
  };

  const deleteSelectedNode = (): void => {
    if (!selectedNode || selectedNode.type === "start") {
      return;
    }
    removeNodeById(selectedNode.id);
  };

  const cutSelectedNode = (): void => {
    if (!selectedNode || selectedNode.type === "start") {
      return;
    }
    setCutNode({ ...selectedNode, config: { ...selectedNode.config } });
    removeNodeById(selectedNode.id);
    setNotice(tr("Node cut.", "节点已剪切。"));
  };

  const pasteCutNode = (): void => {
    if (!cutNode) {
      return;
    }
    const id = nodes.some((node) => node.id === cutNode.id) ? uniqueNodeId(nodes, cutNode.type) : cutNode.id;
    const node: WorkflowNodeDraft = {
      ...cutNode,
      id,
      x: Math.max(16, Math.min(CANVAS_WIDTH - NODE_WIDTH - 16, cutNode.x + 32)),
      y: Math.max(16, Math.min(CANVAS_HEIGHT - NODE_HEIGHT - 16, cutNode.y + 32)),
      config: { ...cutNode.config, type: cutNode.type },
    };
    setNodes((current) => [...current, node]);
    setSelectedNodeId(id);
    setNotice(tr("Node pasted.", "节点已粘贴。"));
  };

  const connectNodes = (sourceId: string, targetId: string, edgeField?: WorkflowEdge["field"]): void => {
    if (!sourceId || !targetId || sourceId === targetId) {
      setConnectingFrom("");
      setConnectDrag(null);
      connectDragRef.current = null;
      return;
    }
    setNodes((current) =>
      current.map((node) => {
        if (node.id !== sourceId) {
          return node;
        }
        const nextConfig = { ...node.config };
        if (node.type === "if_else" && (edgeField === "then" || edgeField === "else")) {
          nextConfig.condition = { ...asRecord(nextConfig.condition), [edgeField]: targetId };
        } else if (node.type === "if_else") {
          const condition = { ...asRecord(nextConfig.condition) };
          if (!condition.then) {
            condition.then = targetId;
          } else if (!condition.else) {
            condition.else = targetId;
          } else {
            nextConfig.next = targetId;
          }
          nextConfig.condition = condition;
        } else {
          nextConfig.next = targetId;
        }
        return { ...node, config: nextConfig };
      }),
    );
    setConnectingFrom("");
    setConnectDrag(null);
    connectDragRef.current = null;
  };

  const reconnectEdgeTarget = (sourceId: string, field: WorkflowEdge["field"], targetId: string): void => {
    if (!sourceId || !targetId || sourceId === targetId) {
      setConnectingFrom("");
      setConnectDrag(null);
      connectDragRef.current = null;
      return;
    }
    setNodes((current) =>
      current.map((node) => {
        if (node.id !== sourceId) {
          return node;
        }
        const nextConfig = { ...node.config };
        if (field === "then" || field === "else") {
          nextConfig.condition = { ...asRecord(nextConfig.condition), [field]: targetId };
        } else {
          nextConfig.next = targetId;
        }
        return { ...node, config: nextConfig };
      }),
    );
    setConnectingFrom("");
    setConnectDrag(null);
    connectDragRef.current = null;
  };

  const detachEdgeTarget = (sourceId: string, field: WorkflowEdge["field"]): void => {
    if (!sourceId) {
      return;
    }
    setNodes((current) =>
      current.map((node) => {
        if (node.id !== sourceId) {
          return node;
        }
        const nextConfig = { ...node.config };
        if (field === "then" || field === "else") {
          nextConfig.condition = { ...asRecord(nextConfig.condition), [field]: "" };
        } else {
          nextConfig.next = "";
        }
        return { ...node, config: nextConfig };
      }),
    );
    setConnectingFrom("");
    setConnectDrag(null);
    connectDragRef.current = null;
  };

  const canvasPositionFromClient = (clientX: number, clientY: number): { x: number; y: number } | null => {
    const rect = canvasRef.current?.getBoundingClientRect();
    if (!rect) {
      return null;
    }
    return {
      x: (clientX - rect.left) / canvasZoom,
      y: (clientY - rect.top) / canvasZoom,
    };
  };

  const pointerPosition = (event: ReactPointerEvent): { x: number; y: number } | null => canvasPositionFromClient(event.clientX, event.clientY);

  const dragPosition = (event: ReactDragEvent): { x: number; y: number } | null => {
    const rect = canvasRef.current?.getBoundingClientRect();
    if (!rect) {
      return null;
    }
    return {
      x: (event.clientX - rect.left) / canvasZoom,
      y: (event.clientY - rect.top) / canvasZoom,
    };
  };

  const startPaletteDrag = (event: ReactDragEvent<HTMLButtonElement>, type: WorkflowNodeType): void => {
    event.dataTransfer.effectAllowed = "copy";
    event.dataTransfer.setData("application/x-workflow-node-type", type);
  };

  const handleCanvasDrop = (event: ReactDragEvent<HTMLElement>): void => {
    const type = event.dataTransfer.getData("application/x-workflow-node-type");
    if (!isWorkflowNodeType(type)) {
      return;
    }
    event.preventDefault();
    const position = dragPosition(event);
    if (!position) {
      return;
    }
    addNodeAt(type, position.x - NODE_WIDTH / 2, position.y - NODE_HEIGHT / 2);
  };

  const startConnectionDrag = (event: ReactPointerEvent<HTMLElement>, sourceId: string, edgeField?: WorkflowEdge["field"]): void => {
    event.preventDefault();
    event.stopPropagation();
    suppressConnectionClickRef.current = true;
    event.currentTarget.setPointerCapture(event.pointerId);
    const position = pointerPosition(event);
    if (!position) {
      return;
    }
    setConnectingFrom(sourceId);
    const nextDrag = { sourceId, edgeField, ...position };
    connectDragRef.current = nextDrag;
    setConnectDrag(nextDrag);
  };

  const targetNodeIdFromPoint = (clientX: number, clientY: number): string => {
    const target = document.elementFromPoint(clientX, clientY);
    return target instanceof Element
      ? target.closest("[data-workflow-input-node]")?.getAttribute("data-workflow-input-node")
        || target.closest("[data-workflow-node]")?.getAttribute("data-workflow-node")
        || ""
      : "";
  };

  const finishConnectionAt = (clientX: number, clientY: number): void => {
    const currentDrag = connectDragRef.current;
    if (!currentDrag) {
      setDragState(null);
      return;
    }
    const targetNodeId = targetNodeIdFromPoint(clientX, clientY);
    if (targetNodeId) {
      if (currentDrag.edgeField) {
        reconnectEdgeTarget(currentDrag.sourceId, currentDrag.edgeField, targetNodeId);
      } else {
        connectNodes(currentDrag.sourceId, targetNodeId);
      }
    } else if (currentDrag.edgeField) {
      detachEdgeTarget(currentDrag.sourceId, currentDrag.edgeField);
    } else {
      setConnectingFrom("");
      setConnectDrag(null);
      connectDragRef.current = null;
    }
    setDragState(null);
  };

  const finishConnectionDrag = (event: ReactPointerEvent): void => {
    finishConnectionAt(event.clientX, event.clientY);
  };

  const startCanvasPan = (event: ReactPointerEvent<HTMLElement>): void => {
    canvasScrollRef.current?.focus();
    if (event.button !== 0 || connectDragRef.current || dragState) {
      return;
    }
    const target = event.target as HTMLElement;
    if (target.closest("button, input, select, textarea, [data-workflow-node], .workflow-zoom-controls")) {
      return;
    }
    const scrollEl = canvasScrollRef.current;
    if (!scrollEl) {
      return;
    }
    event.preventDefault();
    event.currentTarget.setPointerCapture(event.pointerId);
    canvasPanRef.current = {
      pointerId: event.pointerId,
      startX: event.clientX,
      startY: event.clientY,
      scrollLeft: scrollEl.scrollLeft,
      scrollTop: scrollEl.scrollTop,
    };
    setIsCanvasPanning(true);
  };

  const moveCanvasPan = (event: ReactPointerEvent<HTMLElement>): boolean => {
    const pan = canvasPanRef.current;
    const scrollEl = canvasScrollRef.current;
    if (!pan || !scrollEl || pan.pointerId !== event.pointerId) {
      return false;
    }
    event.preventDefault();
    scrollEl.scrollLeft = pan.scrollLeft - (event.clientX - pan.startX);
    scrollEl.scrollTop = pan.scrollTop - (event.clientY - pan.startY);
    return true;
  };

  const endCanvasPan = (event?: ReactPointerEvent<HTMLElement>): void => {
    if (event && canvasPanRef.current?.pointerId === event.pointerId && event.currentTarget.hasPointerCapture(event.pointerId)) {
      event.currentTarget.releasePointerCapture(event.pointerId);
    }
    canvasPanRef.current = null;
    setIsCanvasPanning(false);
  };

  const moveCanvasPanFromWindow = (event: PointerEvent): void => {
    const pan = canvasPanRef.current;
    const scrollEl = canvasScrollRef.current;
    if (!pan || !scrollEl || pan.pointerId !== event.pointerId) {
      return;
    }
    event.preventDefault();
    scrollEl.scrollLeft = pan.scrollLeft - (event.clientX - pan.startX);
    scrollEl.scrollTop = pan.scrollTop - (event.clientY - pan.startY);
  };

  const endCanvasPanFromWindow = (event: PointerEvent): void => {
    const pan = canvasPanRef.current;
    if (!pan || pan.pointerId !== event.pointerId) {
      return;
    }
    canvasPanRef.current = null;
    setIsCanvasPanning(false);
  };

  const startDrag = (event: ReactPointerEvent<HTMLDivElement>, node: WorkflowNodeDraft): void => {
    if ((event.target as HTMLElement).closest("button, input, select, textarea")) {
      return;
    }
    canvasScrollRef.current?.focus();
    const position = pointerPosition(event);
    if (!position) {
      return;
    }
    setSelectedNodeId(node.id);
    setDragState({ id: node.id, dx: position.x - node.x, dy: position.y - node.y });
  };

  const moveDrag = (event: ReactPointerEvent<HTMLElement>): void => {
    if (moveCanvasPan(event)) {
      return;
    }
    if (connectDragRef.current) {
      const position = pointerPosition(event);
      if (position) {
      setConnectDrag((current) => {
        const sourceId = current?.sourceId || connectDragRef.current?.sourceId;
        const edgeField = current?.edgeField || connectDragRef.current?.edgeField;
        const nextDrag = sourceId ? { sourceId, edgeField, ...position } : null;
        connectDragRef.current = nextDrag;
        return nextDrag;
      });
      }
      return;
    }
    if (!dragState) {
      return;
    }
    const position = pointerPosition(event);
    if (!position) {
      return;
    }
    const x = Math.max(16, position.x - dragState.dx);
    const y = Math.max(16, position.y - dragState.dy);
    setNodes((current) => current.map((node) => (node.id === dragState.id ? { ...node, x, y } : node)));
  };

  const saveWorkflow = async (): Promise<void> => {
    setError("");
    setNotice("");
    const name = workflowName.trim() || "workflow_agent";
    const selected = workflowAgents.find((agent) => agent.name === selectedWorkflowName);
    const agentKey = selected?.key || selectedWorkflowName || name;
    const nextConfig: Record<string, unknown> = {
      ...(selected?.config || {}),
      agent_class: "WorkflowAgent",
      name,
      description: workflowDescription,
      instruction: workflowInstruction,
      memory: true,
      workflow: workflowFromNodes(nodes, maxSteps),
    };
    delete nextConfig._config_key;
    try {
      const result = await api.updateAgent(userId, agentKey, nextConfig);
      if (result.result_code !== 0) {
        throw new Error(result.result_message || "Save failed");
      }
      setNotice(tr("Workflow saved.", "工作流已保存。"));
      await loadAgents();
      setSelectedWorkflowName(name);
      setWorkflowEditorMode("edit");
    } catch (e) {
      setError(String(e));
    }
  };

  const deleteWorkflow = async (workflowNameToDelete = selectedWorkflowName): Promise<void> => {
    setError("");
    setNotice("");
    const selected = workflowAgents.find((agent) => agent.name === workflowNameToDelete);
    if (!selected) {
      setError(tr("Select a saved workflow to delete.", "\u8bf7\u5148\u9009\u62e9\u4e00\u4e2a\u5df2\u4fdd\u5b58\u7684\u5de5\u4f5c\u6d41\u3002"));
      return;
    }
    const displayName = String(selected.config.name || selected.name || selected.key).trim() || selected.key;
    if (!window.confirm(tr(`Delete workflow "${displayName}"? This cannot be undone.`, `\u786e\u5b9a\u5220\u9664\u5de5\u4f5c\u6d41 "${displayName}"\uff1f\u6b64\u64cd\u4f5c\u4e0d\u53ef\u64a4\u9500\u3002`))) {
      return;
    }
    try {
      const result = await api.deleteAgent(userId, selected.key);
      if (result.result_code !== 0) {
        throw new Error(result.result_message || "Delete failed");
      }
      setNotice(tr("Workflow deleted.", "\u5de5\u4f5c\u6d41\u5df2\u5220\u9664\u3002"));
      setSelectedWorkflowName("");
      setWorkflowEditorMode("list");
      await loadAgents();
    } catch (e) {
      setError(String(e));
    }
  };

  const startCreateWorkflow = (): void => {
    const existing = new Set(workflowAgents.map((agent) => agent.name));
    let index = workflowAgents.length + 1;
    let name = "workflow_agent";
    while (existing.has(name)) {
      name = `workflow_agent_${index}`;
      index += 1;
    }
    setSelectedWorkflowName("");
    setWorkflowName(name);
    setWorkflowDescription("A structured workflow agent.");
    setWorkflowInstruction("Execute the configured workflow reliably.");
    setMaxSteps(20);
    const nextNodes = defaultWorkflowNodes();
    setNodes(nextNodes);
    setSelectedNodeId(nextNodes[0].id);
    setWorkflowEditorMode("create");
    setNotice(tr("New workflow draft created.", "已创建新的工作流草稿。"));
  };

  const startEditWorkflow = (workflowAgent: { name: string; config: Record<string, unknown> }): void => {
    setNotice("");
    setError("");
    loadWorkflowIntoEditor(workflowAgent);
    setWorkflowEditorMode("edit");
  };

  const runWorkflowDesigner = async (mode: "create" | "edit"): Promise<void> => {
    const description = designerPrompt.trim();
    if (!description) {
      setError(tr("Describe the workflow you want first.", "请先描述你想要的工作流。"));
      return;
    }
    setDesignerBusy(true);
    setError("");
    setNotice("");
    try {
      const result = await api.generateWorkflow(userId, {
        mode,
        description,
        current_agent_config: currentWorkflowAgentConfig(),
      });
      if (result.result_code !== 0) {
        throw new Error(result.result_message || "Workflow generation failed");
      }
      applyWorkflowAgentConfig(result.agent_config || {});
      const warnings = Array.isArray(result.validation?.warnings) ? result.validation.warnings.length : 0;
      setNotice(
        warnings
          ? tr(`Workflow applied with ${warnings} warning(s).`, `工作流已应用，有 ${warnings} 条提醒。`)
          : tr("Workflow applied to editor.", "工作流已应用到编辑器。"),
      );
      setWorkflowEditorMode("edit");
    } catch (e) {
      setError(String(e));
    } finally {
      setDesignerBusy(false);
    }
  };

  const sourceAnchor = (source: WorkflowNodeDraft, field?: WorkflowEdge["field"]): { x: number; y: number } => {
    const yRatio = source.type === "if_else" && field === "then" ? 0.34 : source.type === "if_else" && field === "else" ? 0.66 : 0.5;
    return {
      x: source.x + NODE_WIDTH + WORKFLOW_HANDLE_OUTSET - WORKFLOW_HANDLE_SIZE / 2,
      y: source.y + NODE_HEIGHT * yRatio,
    };
  };

  const targetAnchor = (target: WorkflowNodeDraft): { x: number; y: number } => ({
    x: target.x - WORKFLOW_HANDLE_OUTSET + WORKFLOW_HANDLE_SIZE / 2,
    y: target.y + NODE_HEIGHT / 2,
  });

  const edgePath = (edge: WorkflowEdge): string => {
    const source = nodes.find((node) => node.id === edge.source);
    const target = nodes.find((node) => node.id === edge.target);
    if (!source || !target) {
      return "";
    }
    const { x: sx, y: sy } = sourceAnchor(source, edge.field);
    const { x: tx, y: ty } = targetAnchor(target);
    const curve = Math.max(70, Math.abs(tx - sx) * 0.4);
    return `M ${sx} ${sy} C ${sx + curve} ${sy}, ${tx - curve} ${ty}, ${tx} ${ty}`;
  };

  const connectionPreviewPath = (): string => {
    if (!connectDrag) {
      return "";
    }
    const source = nodes.find((node) => node.id === connectDrag.sourceId);
    if (!source) {
      return "";
    }
    const { x: sx, y: sy } = sourceAnchor(source, connectDrag.edgeField);
    const tx = connectDrag.x;
    const ty = connectDrag.y;
    const curve = Math.max(70, Math.abs(tx - sx) * 0.4);
    return `M ${sx} ${sy} C ${sx + curve} ${sy}, ${tx - curve} ${ty}, ${tx} ${ty}`;
  };

  const setConditionField = (field: string, value: unknown): void => {
    if (!selectedNode) {
      return;
    }
    const condition = {
      ...asRecord(selectedNode.config.condition),
      left: conditionLeftTemplate(nodes, selectedNode.id),
      [field]: field === "op" ? normalizeConditionOperator(value) : value,
      right: "",
    };
    updateSelectedConfig({ condition });
  };

  const updateZoom = (nextZoom: number): void => {
    setCanvasZoom(clampZoom(nextZoom));
  };

  const handleCanvasKeyDown = (event: ReactKeyboardEvent<HTMLElement>): void => {
    const target = event.target as HTMLElement;
    if (target.closest("input, textarea, select")) {
      return;
    }
    if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === "x") {
      event.preventDefault();
      cutSelectedNode();
      return;
    }
    if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === "v") {
      event.preventDefault();
      pasteCutNode();
    }
  };

  useEffect(() => {
    if (!connectDrag) {
      return undefined;
    }

    const handleWindowPointerMove = (event: PointerEvent): void => {
      const position = canvasPositionFromClient(event.clientX, event.clientY);
      if (!position) {
        return;
      }
      setConnectDrag((current) => {
        const sourceId = current?.sourceId || connectDragRef.current?.sourceId;
        const edgeField = current?.edgeField || connectDragRef.current?.edgeField;
        const nextDrag = sourceId ? { sourceId, edgeField, ...position } : null;
        connectDragRef.current = nextDrag;
        return nextDrag;
      });
    };

    const handleWindowPointerUp = (event: PointerEvent): void => {
      finishConnectionAt(event.clientX, event.clientY);
    };

    window.addEventListener("pointermove", handleWindowPointerMove);
    window.addEventListener("pointerup", handleWindowPointerUp);
    return () => {
      window.removeEventListener("pointermove", handleWindowPointerMove);
      window.removeEventListener("pointerup", handleWindowPointerUp);
    };
  }, [connectDrag?.sourceId, canvasZoom]);

  useEffect(() => {
    if (!isCanvasPanning) {
      return undefined;
    }
    window.addEventListener("pointermove", moveCanvasPanFromWindow);
    window.addEventListener("pointerup", endCanvasPanFromWindow);
    window.addEventListener("pointercancel", endCanvasPanFromWindow);
    return () => {
      window.removeEventListener("pointermove", moveCanvasPanFromWindow);
      window.removeEventListener("pointerup", endCanvasPanFromWindow);
      window.removeEventListener("pointercancel", endCanvasPanFromWindow);
    };
  }, [isCanvasPanning]);

  const selectedCondition = asRecord(selectedNode?.config.condition);
  const selectedConditionOp = normalizeConditionOperator(selectedCondition.op);
  const selectedConditionLeft = selectedNode?.type === "if_else" ? conditionLeftTemplate(nodes, selectedNode.id) : "";
  const selectedConditionPreviousNode = selectedNode?.type === "if_else" ? previousNodeFor(nodes, selectedNode.id) : undefined;
  const selectedToolProperties = toolSchemaProperties(selectedWorkflowTool);
  const selectedToolRequired = toolSchemaRequired(selectedWorkflowTool);
  const selectedToolArgs = asRecord(selectedNode?.config.args);
  const selectedAgentSkills = asStringArray(selectedNode?.config.skills);
  const selectedAgentTools = asStringArray(selectedNode?.config.tools).map(name => workflowTools.find(tool => tool.legacy_name === name)?.name ?? name);
  const allAgentSkillsSelected = workflowSkills.length > 0 && workflowSkills.every((skill) => selectedAgentSkills.includes(skill.name));
  const allAgentToolsSelected = workflowTools.length > 0 && workflowTools.every((tool) => selectedAgentTools.includes(tool.name));

  if (workflowEditorMode === "list") {
    return (
      <div className="workflow-page">
        <section className="agent-card-page">
          <div className="agent-card-page-head">
            <h3>{tr("Workflow Agents", "工作流智能体")}</h3>
            <button className="btn-primary" type="button" onClick={startCreateWorkflow}>
              {tr("Create Workflow", "+ 创建工作流")}
            </button>
          </div>
          {notice && <span className="ok-text">{notice}</span>}
          {error && <span className="error-text">{error}</span>}
          {workflowAgents.length ? (
            <div className="agent-card-grid">
              {pagination.items.map((agent) => {
                const title = String(agent.config.name || agent.name).trim() || agent.name;
                const description =
                  String(agent.config.description || agent.config.instruction || "").trim() ||
                  tr("A structured workflow agent.", "结构化工作流智能体。");
                const workflow = asRecord(agent.config.workflow);
                const nodeCount = Object.keys(asRecord(workflow.nodes)).length;
                const workflowMaxSteps = Number(workflow.max_steps || agent.config.max_steps || 20);
                return (
                  <article className="agent-card" key={agent.key}>
                    <div className="agent-card-main">
                      <div className="agent-card-avatar tone-cyan">{title.slice(0, 1).toUpperCase()}</div>
                      <div className="agent-card-copy">
                        <strong>{title}</strong>
                        <span>{tr("Workflow Agent", "工作流智能体")}</span>
                      </div>
                    </div>
                    <p>{description}</p>
                    <div className="agent-card-tags">
                      <span>{tr(`${nodeCount} node(s)`, `${nodeCount} 个节点`)}</span>
                      <span>{tr(`${workflowMaxSteps} max steps`, `最多 ${workflowMaxSteps} 步`)}</span>
                    </div>
                    <div className="agent-card-actions">
                      <button type="button" onClick={() => startEditWorkflow(agent)}>
                        {tr("Edit", "编辑")}
                      </button>
                      <button type="button" className="btn-danger" onClick={() => void deleteWorkflow(agent.name)}>
                        {tr("Delete", "删除")}
                      </button>
                    </div>
                  </article>
                );
              })}
            </div>
          ) : (
            <div className="tool-empty">{tr("No workflow agents yet.", "暂无工作流智能体。")}</div>
          )}
          <ListPagination {...pagination} tr={tr} />
        </section>
      </div>
    );
  }

  return (
    <div className="workflow-page">
      <section className="workflow-toolbar">
        <button type="button" onClick={() => setWorkflowEditorMode("list")}>
          {tr("Back", "返回")}
        </button>
        <label>
          {tr("Name", "名称")}
          <input value={workflowName} onChange={(event) => setWorkflowName(event.target.value)} />
        </label>
        <label>
          {tr("Max Steps", "最大步数")}
          <input
            type="number"
            min={1}
            max={100}
            value={maxSteps}
            onChange={(event) => setMaxSteps(Math.max(1, Math.min(100, Number(event.target.value || 1))))}
          />
        </label>
        <WebPublishButton key={JSON.stringify([userId, selectedWorkflowName])} api={api} tr={tr}
          agentKey={workflowAgents.find((agent) => agent.name === selectedWorkflowName)?.key || ""} />
        <button className="btn-primary" type="button" onClick={() => void saveWorkflow()}>
          {tr("Save", "保存")}
        </button>
        <button className="btn-danger" type="button" disabled={!selectedWorkflowName} onClick={() => void deleteWorkflow()}>
          {tr("Delete", "\u5220\u9664")}
        </button>
        {notice && <span className="ok-text">{notice}</span>}
        {error && <span className="error-text">{error}</span>}
      </section>

      <section className="workflow-ai-designer">
        <label>
          {tr("Describe Workflow", "描述工作流")}
          <textarea
            rows={3}
            value={designerPrompt}
            placeholder={tr(
              "Example: search the knowledge base, summarize the result, then ask an agent with selected skills to draft the final answer.",
              "例如：先查知识库，再总结结果，然后让带指定技能的智能体生成最终回答。",
            )}
            onChange={(event) => setDesignerPrompt(event.target.value)}
          />
        </label>
        <div className="workflow-ai-actions">
          <button
            className="btn-primary"
            type="button"
            disabled={designerBusy}
            onClick={() => void runWorkflowDesigner(selectedWorkflowName ? "edit" : "create")}
          >
            {designerBusy ? tr("Editing...", "编辑中...") : tr("Auto Edit", "自动编辑")}
          </button>
        </div>
      </section>

      <section className="workflow-meta">
        <label>
          {tr("Description", "描述")}
          <input value={workflowDescription} onChange={(event) => setWorkflowDescription(event.target.value)} />
        </label>
        <label>
          {tr("Instruction", "指令")}
          <input value={workflowInstruction} onChange={(event) => setWorkflowInstruction(event.target.value)} />
        </label>
      </section>

      <div className={`workflow-builder ${editorCollapsed ? "editor-collapsed" : ""}`}>
        <aside className="workflow-palette">
          <h3>{tr("Nodes", "节点")}</h3>
          {NODE_TYPES.map((item) => (
            <button
              key={item.type}
              type="button"
              className={`workflow-palette-node ${NODE_CLASS[item.type]}`}
              draggable
              title={tr("Drag to canvas or click to add.", "拖到画布，或点击添加。")}
              onClick={() => addNode(item.type)}
              onDragStart={(event) => startPaletteDrag(event, item.type)}
            >
              <strong>{nodeTypeLabel(item.type, tr)}</strong>
              <span>{nodeTypeDescription(item.type, tr)}</span>
            </button>
          ))}
        </aside>

        <section
          ref={canvasScrollRef}
          className={`workflow-canvas ${connectingFrom ? "is-connecting" : ""} ${isCanvasPanning ? "is-panning" : ""}`}
          tabIndex={0}
          onDragOver={(event) => {
            event.preventDefault();
            event.dataTransfer.dropEffect = "copy";
          }}
          onDrop={handleCanvasDrop}
          onKeyDown={handleCanvasKeyDown}
          onPointerDown={startCanvasPan}
          onPointerMove={moveDrag}
          onPointerUp={(event) => {
            finishConnectionDrag(event);
            endCanvasPan(event);
          }}
          onPointerCancel={endCanvasPan}
          onPointerLeave={() => {
            if (canvasPanRef.current) {
              return;
            }
            setDragState(null);
            setConnectDrag(null);
            connectDragRef.current = null;
            setConnectingFrom("");
          }}
        >
          <div className="workflow-zoom-controls" aria-label={tr("Canvas zoom controls", "画布缩放控件")}>
            <button type="button" onClick={() => updateZoom(canvasZoom - 0.1)} title={tr("Zoom out", "缩小")}>
              -
            </button>
            <input
              type="range"
              min={MIN_ZOOM}
              max={MAX_ZOOM}
              step={0.05}
              value={canvasZoom}
              onChange={(event) => updateZoom(Number(event.target.value))}
              title={tr("Zoom", "缩放")}
            />
            <button type="button" onClick={() => updateZoom(canvasZoom + 0.1)} title={tr("Zoom in", "放大")}>
              +
            </button>
            <button type="button" onClick={() => updateZoom(1)} title={tr("Reset zoom", "重置缩放")}>
              {Math.round(canvasZoom * 100)}%
            </button>
          </div>
          <div
            className="workflow-canvas-viewport"
            style={{ width: CANVAS_WIDTH * canvasZoom, height: CANVAS_HEIGHT * canvasZoom }}
          >
          <div className="workflow-canvas-surface" ref={canvasRef} style={{ transform: `scale(${canvasZoom})` }}>
            <svg className="workflow-edges" width={CANVAS_WIDTH} height={CANVAS_HEIGHT} viewBox={`0 0 ${CANVAS_WIDTH} ${CANVAS_HEIGHT}`}>
              <defs>
                <marker id="workflow-arrow" viewBox="0 0 10 10" refX="10" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
                  <path d="M 0 0 L 10 5 L 0 10 z" />
                </marker>
              </defs>
              {edges.map((edge, index) => (
                <g key={`${edge.source}-${edge.target}-${edge.label}-${index}`}>
                  <path d={edgePath(edge)} />
                  <text>
                    <textPath href={`#edge-${index}`}>{edge.label}</textPath>
                  </text>
                </g>
              ))}
              {edges.map((edge, index) => (
                <path id={`edge-${index}`} key={`path-${edge.source}-${edge.target}-${index}`} d={edgePath(edge)} className="workflow-edge-label-path" />
              ))}
              {connectDrag && <path className="workflow-edge-preview" d={connectionPreviewPath()} />}
            </svg>

            {edges.map((edge, index) => {
              const target = nodes.find((node) => node.id === edge.target);
              if (!target) {
                return null;
              }
              const anchor = targetAnchor(target);
              return (
                <span
                  key={`endpoint-${edge.source}-${edge.target}-${edge.field}-${index}`}
                  role="button"
                  tabIndex={0}
                  className="workflow-edge-endpoint"
                  data-workflow-node={edge.target}
                  style={{ left: anchor.x - EDGE_ENDPOINT_SIZE / 2, top: anchor.y - EDGE_ENDPOINT_SIZE / 2 }}
                  title={tr("Drag arrow end to reconnect.", "拖拽箭头末端以重新连接。")}
                  aria-label={tr("Drag arrow end to reconnect.", "拖拽箭头末端以重新连接。")}
                  onPointerDown={(event) => startConnectionDrag(event, edge.source, edge.field)}
                />
              );
            })}

            {nodes.map((node) => (
              <div
                key={node.id}
                className={`workflow-node ${NODE_CLASS[node.type]} ${selectedNodeId === node.id ? "selected" : ""}`}
                data-workflow-node={node.id}
                style={{ left: node.x, top: node.y }}
                title={nodeTypeDescription(node.type, tr)}
                onPointerDown={(event) => startDrag(event, node)}
              >
                <span
                  className="workflow-handle workflow-handle-in"
                  role="button"
                  tabIndex={0}
                  data-workflow-input-node={node.id}
                  title={tr("Connect here", "连接到这里")}
                  onClick={(event) => {
                    event.stopPropagation();
                    connectNodes(connectingFrom, node.id);
                  }}
                />
                <div className="workflow-node-head">
                  <span>{nodeTypeLabel(node.type, tr)}</span>
                  <code>{node.id}</code>
                </div>
                <div className="workflow-node-body">
                  {String(node.config.output_key || node.config.next || node.config.tool || node.config.agent || node.config.content || "") || node.type}
                </div>
                <div className="workflow-node-tooltip" role="tooltip">
                  <strong>{nodeTypeLabel(node.type, tr)}</strong>
                  <span>{nodeTypeDescription(node.type, tr)}</span>
                </div>
                <div className="workflow-node-actions">
                  <button type="button" onClick={() => setSelectedNodeId(node.id)}>
                    {tr("Edit", "编辑")}
                  </button>
                  {node.type !== "if_else" && (
                    <button
                      type="button"
                      onClick={(event) => {
                        event.stopPropagation();
                        setConnectingFrom(node.id);
                      }}
                    >
                      {connectingFrom === node.id ? tr("Linking", "连接中") : tr("Link", "连接")}
                    </button>
                  )}
                </div>
                {node.type === "if_else" ? (
                  <>
                    <span
                      className="workflow-handle workflow-handle-out workflow-handle-out-then"
                      role="button"
                      tabIndex={0}
                      onPointerDown={(event) => startConnectionDrag(event, node.id, "then")}
                      title={tr("True branch", "真分支")}
                      aria-label={tr("True branch", "真分支")}
                    />
                    <span
                      className="workflow-handle workflow-handle-out workflow-handle-out-else"
                      role="button"
                      tabIndex={0}
                      onPointerDown={(event) => startConnectionDrag(event, node.id, "else")}
                      title={tr("False branch", "假分支")}
                      aria-label={tr("False branch", "假分支")}
                    />
                  </>
                ) : (
                  <span
                    className="workflow-handle workflow-handle-out"
                    role="button"
                    tabIndex={0}
                    onPointerDown={(event) => startConnectionDrag(event, node.id)}
                    title={tr("Start connection", "Start connection")}
                    onClick={(event) => {
                      event.stopPropagation();
                      if (suppressConnectionClickRef.current) {
                        suppressConnectionClickRef.current = false;
                        return;
                      }
                      setConnectingFrom(node.id);
                    }}
                  />
                )}
              </div>
            ))}
          </div>
          </div>
        </section>

        <aside className={`workflow-editor ${editorCollapsed ? "is-collapsed" : ""}`}>
          <div className="workflow-editor-head">
            <h3>{tr("Editor", "编辑器")}</h3>
            <div className="workflow-editor-actions">
              <button type="button" onClick={() => setEditorCollapsed((collapsed) => !collapsed)}>
                {editorCollapsed ? tr("Expand", "展开") : tr("Collapse", "收起")}
              </button>
              {!editorCollapsed && (
                <button type="button" className="btn-danger" disabled={!selectedNode || selectedNode.type === "start"} onClick={deleteSelectedNode}>
                  {tr("Delete Node", "删除节点")}
                </button>
              )}
            </div>
          </div>

          {editorCollapsed && selectedNode && (
            <div className="workflow-editor-summary">
              <strong>{nodeTypeLabel(selectedNode.type, tr)}</strong>
              <code>{selectedNode.id}</code>
            </div>
          )}

          {!editorCollapsed && (selectedNode ? (
            <>
              <label>
                {tr("Node ID", "节点 ID")}
                <input value={selectedNode.id} readOnly />
              </label>
              <label>
                {tr("Type", "类型")}
                <input value={nodeTypeLabel(selectedNode.type, tr)} readOnly />
              </label>
              <label>
                {tr("Output Key", "输出变量")}
                <input value={String(selectedNode.config.output_key || "")} onChange={(event) => updateSelectedConfig({ output_key: event.target.value })} />
              </label>

              {selectedNode.type !== "answer" && selectedNode.type !== "human_input" && selectedNode.type !== "if_else" && (
                <label>
                  {tr("Next Node", "下一节点")}
                  <select value={String(selectedNode.config.next || "")} onChange={(event) => updateSelectedConfig({ next: event.target.value })}>
                    <option value="">{tr("End after this node", "此节点后结束")}</option>
                    {nodes
                      .filter((node) => node.id !== selectedNode.id)
                      .map((node) => (
                        <option key={node.id} value={node.id}>
                          {node.id}
                        </option>
                      ))}
                  </select>
                </label>
              )}

              {selectedNode.type === "llm" && (
                <>
                  <label className="checkbox-line">
                    <input
                      type="checkbox"
                      checked={selectedNode.config.stream !== false}
                      onChange={(event) => updateSelectedConfig({ stream: event.target.checked })}
                    />
                    {tr("Stream Output", "流式输出")}
                  </label>
                  <label>
                    {tr("Instruction", "指令")}
                    <textarea rows={4} value={String(selectedNode.config.instruction || "")} onChange={(event) => updateSelectedConfig({ instruction: event.target.value })} />
                  </label>
                  <label>
                    {tr("Prompt", "提示词")}
                    <textarea rows={4} value={String(selectedNode.config.prompt || "")} onChange={(event) => updateSelectedConfig({ prompt: event.target.value })} />
                  </label>
                </>
              )}

              {selectedNode.type === "kb_search" && (
                <>
                  <label>
                    {tr("Knowledge Base", "知识库")}
                    {kbIds.length ? (
                      <select value={String(selectedNode.config.kb_id || kbIds[0] || "")} onChange={(event) => updateSelectedConfig({ kb_id: event.target.value })}>
                        {kbIds.map((kbId) => (
                          <option key={kbId} value={kbId}>
                            {kbId}
                          </option>
                        ))}
                      </select>
                    ) : (
                      <input value={String(selectedNode.config.kb_id || "")} onChange={(event) => updateSelectedConfig({ kb_id: event.target.value })} />
                    )}
                  </label>
                  <label>
                    {tr("Query", "查询")}
                    <input value={String(selectedNode.config.query || "")} onChange={(event) => updateSelectedConfig({ query: event.target.value })} />
                  </label>
                  <label>
                    {tr("Top K", "召回数")}
                    <input type="number" min={1} max={50} value={Number(selectedNode.config.top_k || 3)} onChange={(event) => updateSelectedConfig({ top_k: Number(event.target.value || 3) })} />
                  </label>
                  <label>
                    {tr("Retrieval Type", "检索类型")}
                    <select value={String(selectedNode.config.retrieval_type || "rt_hybrid")} onChange={(event) => updateSelectedConfig({ retrieval_type: event.target.value })}>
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
                      value={Number(selectedNode.config.retrieval_threshold ?? 0.1)}
                      onChange={(event) => updateSelectedConfig({ retrieval_threshold: Number(event.target.value || 0) })}
                    />
                  </label>
                </>
              )}

              {selectedNode.type === "tool" && (
                <>
                  <label>
                    {tr("Tool Name", "工具名")}
                    <select value={selectedToolSelectValue} onChange={(event) => selectTool(event.target.value)}>
                      <option value="">{tr("Select tool", "选择工具")}</option>
                      {selectedToolName && !selectedWorkflowTool && <option value={selectedToolName}>{selectedToolName}</option>}
                      {workflowTools.filter((tool) => !tool.mcp_transport).map((tool) => (
                        <option key={tool.name} value={tool.name}>
                          {toolLabel(tool)}
                        </option>
                      ))}
                      {workflowTools.some((tool) => tool.mcp_transport) && <optgroup label="MCP">
                        {workflowTools.filter((tool) => tool.mcp_transport).map((tool) => (
                          <option key={tool.name} value={tool.name}>{toolLabel(tool)}</option>
                        ))}
                      </optgroup>}
                    </select>
                    {selectedWorkflowTool?.description && <span className="field-hint">{selectedWorkflowTool.description}</span>}
                  </label>
                  {selectedWorkflowTool && Object.keys(selectedToolProperties).length > 0 ? (
                    Object.entries(selectedToolProperties).map(([argName, schema]) => {
                      const argType = firstSchemaType(schema);
                      const argValue = selectedToolArgs[argName] ?? defaultValueForSchema(schema);
                      const labelText = `${schema.title || argName}${selectedToolRequired.has(argName) ? " *" : ""}`;
                      if (Array.isArray(schema.enum) && schema.enum.length) {
                        return (
                          <label key={argName}>
                            {labelText}
                            <select value={String(argValue ?? "")} onChange={(event) => updateToolArg(argName, schema, event.target.value)}>
                              {schema.enum.map((option) => (
                                <option key={String(option)} value={String(option)}>
                                  {String(option)}
                                </option>
                              ))}
                            </select>
                            {schema.description && <span className="field-hint">{schema.description}</span>}
                          </label>
                        );
                      }
                      if (argType === "boolean") {
                        return (
                          <label key={argName} className="checkbox-line">
                            <input
                              type="checkbox"
                              checked={Boolean(argValue)}
                              onChange={(event) => updateToolArg(argName, schema, event.target.checked)}
                            />
                            {labelText}
                            {schema.description && <span className="field-hint">{schema.description}</span>}
                          </label>
                        );
                      }
                      if (argType === "array" || argType === "object") {
                        return (
                          <label key={argName}>
                            {labelText}
                            <textarea
                              rows={5}
                              value={toolArgInputValue(argValue, schema)}
                              onChange={(event) => updateToolArg(argName, schema, event.target.value)}
                            />
                            {schema.description && <span className="field-hint">{schema.description}</span>}
                          </label>
                        );
                      }
                      if (shouldUseTextareaForToolArg(argName, schema)) {
                        return (
                          <label key={argName}>
                            {labelText}
                            <textarea
                              rows={4}
                              value={toolArgInputValue(argValue, schema)}
                              onChange={(event) => updateToolArg(argName, schema, event.target.value)}
                            />
                            {schema.description && <span className="field-hint">{schema.description}</span>}
                          </label>
                        );
                      }
                      return (
                        <label key={argName}>
                          {labelText}
                          <input
                            type={argType === "integer" || argType === "number" ? "number" : "text"}
                            value={toolArgInputValue(argValue, schema)}
                            onChange={(event) => updateToolArg(argName, schema, event.target.value)}
                          />
                          {schema.description && <span className="field-hint">{schema.description}</span>}
                        </label>
                      );
                    })
                  ) : (
                  <label>
                    {tr("Arguments", "参数")}
                    <textarea
                      rows={5}
                      value={recordToPairsText(selectedNode.config.args)}
                      placeholder={selectedWorkflowTool ? "{}" : selectedToolName ? "name=value" : tr("Select a tool first.", "请先选择工具。")}
                      onChange={(event) => updateSelectedConfig({ args: pairsTextToRecord(event.target.value) })}
                      disabled={!selectedToolName && !selectedWorkflowTool}
                    />
                  </label>
                  )}
                </>
              )}

              {selectedNode.type === "agent" && (
                <>
                  <label>
                    {tr("Agent Name", "智能体名")}
                    <input
                      value={String(selectedNode.config.agent || "")}
                      placeholder={tr("New agent node name", "新智能体节点名")}
                      onChange={(event) => updateSelectedConfig({ agent: event.target.value })}
                    />
                  </label>
                  <label>
                    {tr("Instruction", "指令")}
                    <textarea
                      rows={4}
                      value={String(selectedNode.config.instruction || selectedNode.config.system_prompt || "")}
                      placeholder={tr("Optional runtime instruction for this agent node.", "可选：本节点调用智能体时使用的运行时提示词。")}
                      onChange={(event) => updateSelectedConfig({ instruction: event.target.value })}
                    />
                  </label>
                  <label>
                    {tr("Input", "输入")}
                    <textarea rows={4} value={String(selectedNode.config.input || "")} onChange={(event) => updateSelectedConfig({ input: event.target.value })} />
                  </label>
                  <label>
                    {tr("Max Iterations", "最大迭代次数")}
                    <input
                      type="number"
                      min={1}
                      max={100}
                      value={Number(selectedNode.config.max_iterations || selectedNode.config.max_iteration || 5)}
                      onChange={(event) => updateSelectedConfig({ max_iterations: Math.min(100, Math.max(1, Number(event.target.value) || 1)) })}
                    />
                  </label>
                  <div className="workflow-skill-picker">
                    <div className="workflow-picker-heading">
                      <span>{tr("Skills", "技能")}</span>
                      {workflowSkills.length > 0 && (
                        <button type="button" className="workflow-picker-toggle" onClick={() => setAllAgentSkills(!allAgentSkillsSelected)}>
                          {allAgentSkillsSelected ? tr("Clear", "清空") : tr("Select all", "全选")}
                        </button>
                      )}
                    </div>
                    {workflowSkills.length ? (
                      <div className="workflow-skill-list">
                        {workflowSkills.map((skill) => (
                          <label key={skill.name} className="checkbox-line workflow-skill-option">
                            <input
                              type="checkbox"
                              checked={selectedAgentSkills.includes(skill.name)}
                              onChange={(event) => toggleAgentSkill(skill.name, event.target.checked)}
                            />
                            <span>
                              <strong>{skill.name}</strong>
                            </span>
                          </label>
                        ))}
                      </div>
                    ) : (
                      <span className="field-hint">{tr("No skills available.", "暂无可选技能。")}</span>
                    )}
                  </div>
                  <div className="workflow-skill-picker">
                    <div className="workflow-picker-heading">
                      <span>{tr("Tools", "工具")}</span>
                      {workflowTools.length > 0 && (
                        <button type="button" className="workflow-picker-toggle" onClick={() => setAllAgentTools(!allAgentToolsSelected)}>
                          {allAgentToolsSelected ? tr("Clear", "清空") : tr("Select all", "全选")}
                        </button>
                      )}
                    </div>
                    {workflowTools.length ? (
                      <div className="workflow-skill-list">
                        {workflowTools.map((tool) => (
                          <label key={tool.name} className="checkbox-line workflow-skill-option">
                            <input
                              type="checkbox"
                              checked={selectedAgentTools.includes(tool.name)}
                              onChange={(event) => toggleAgentTool(tool.name, event.target.checked)}
                            />
                            <span>
                              <strong>{toolLabel(tool)}</strong>
                            </span>
                          </label>
                        ))}
                      </div>
                    ) : (
                      <span className="field-hint">{tr("No tools available.", "暂无可选工具。")}</span>
                    )}
                  </div>
                  <label>
                    {tr("Knowledge Base", "知识库")}
                    {kbIds.length ? (
                      <select value={String(selectedNode.config.kb_id || "")} onChange={(event) => updateSelectedConfig({ kb_id: event.target.value })}>
                        <option value="">{tr("No knowledge base", "不使用知识库")}</option>
                        {kbIds.map((kbId) => (
                          <option key={kbId} value={kbId}>
                            {kbId}
                          </option>
                        ))}
                      </select>
                    ) : (
                      <input
                        value={String(selectedNode.config.kb_id || "")}
                        placeholder={tr("Knowledge base id", "知识库 ID")}
                        onChange={(event) => updateSelectedConfig({ kb_id: event.target.value })}
                      />
                    )}
                  </label>
                </>
              )}

              {selectedNode.type === "if_else" && (
                <>
                  <label>
                    {tr("Left Value", "\u5de6\u503c")}
                    <input value={selectedConditionLeft} readOnly />
                    <span className="field-hint">
                      {selectedConditionPreviousNode
                        ? tr("Automatically uses the previous node output.", "\u81ea\u52a8\u4f7f\u7528\u4e0a\u4e00\u4e2a\u8282\u70b9\u7684\u8f93\u51fa\u7ed3\u679c\u3002")
                        : tr("Connect a previous node to this condition node.", "\u8bf7\u5148\u8fde\u63a5\u6761\u4ef6\u8282\u70b9\u7684\u4e0a\u4e00\u4e2a\u8282\u70b9\u3002")}
                    </span>
                  </label>
                  <label>
                    {tr("Operator", "\u64cd\u4f5c\u7b26")}
                    <select value={selectedConditionOp} onChange={(event) => setConditionField("op", event.target.value)}>
                      {CONDITION_OPERATORS.map((op) => (
                        <option key={op.value} value={op.value}>
                          {tr(op.labelEn, op.labelZh)}
                        </option>
                      ))}
                    </select>
                  </label>
                  <label>
                    {tr("Right", "\u53f3\u503c")}
                    <select
                      value=""
                      onChange={() => setConditionField("right", "")}
                    >
                      {CONDITION_RIGHT_OPTIONS.map((option) => (
                        <option key={option.value || "empty"} value={option.value}>
                          {tr(option.labelEn, option.labelZh)}
                        </option>
                      ))}
                    </select>
                  </label>
                  <label>
                    {tr("True Branch", "\u771f\u5206\u652f")}
                    <select value={String(selectedCondition.then || "")} onChange={(event) => setConditionField("then", event.target.value)}>
                      <option value="">{tr("Select node", "\u9009\u62e9\u8282\u70b9")}</option>
                      {nodes.filter((node) => node.id !== selectedNode.id).map((node) => <option key={node.id} value={node.id}>{node.id}</option>)}
                    </select>
                  </label>
                  <label>
                    {tr("False Branch", "\u5047\u5206\u652f")}
                    <select value={String(selectedCondition.else || "")} onChange={(event) => setConditionField("else", event.target.value)}>
                      <option value="">{tr("Select node", "\u9009\u62e9\u8282\u70b9")}</option>
                      {nodes.filter((node) => node.id !== selectedNode.id).map((node) => <option key={node.id} value={node.id}>{node.id}</option>)}
                    </select>
                  </label>
                </>
              )}

              {selectedNode.type === "template" && (
                <label>
                  {tr("Template", "模板")}
                  <textarea rows={5} value={String(selectedNode.config.template || "")} onChange={(event) => updateSelectedConfig({ template: event.target.value })} />
                </label>
              )}

              {selectedNode.type === "variable_assigner" && (
                <>
                  <label>
                    {tr("Value", "值")}
                    <textarea
                      rows={4}
                      value={String(selectedNode.config.value ?? "")}
                      placeholder="{{_previous_output}}"
                      onChange={(event) => updateSelectedConfig({ value: event.target.value })}
                    />
                    <span className="field-hint">{tr("This becomes the node output. Reference it with the Output Key.", "这里会作为本节点输出，后续用输出变量引用。")}</span>
                  </label>
                  <label>
                    {tr("Advanced Assignments", "高级变量赋值")}
                    <textarea
                      rows={4}
                      value={recordToPairsText(selectedNode.config.assignments)}
                      placeholder="name=value"
                      onChange={(event) => updateSelectedConfig({ assignments: pairsTextToRecord(event.target.value) })}
                    />
                    <span className="field-hint">{tr("Optional key=value variables. Do not put plain answer text here.", "可选的 key=value 变量，不要把普通回答文本直接写在这里。")}</span>
                  </label>
                </>
              )}

              {selectedNode.type === "document_parse" && (
                <label>
                  {tr("File Path", "文件路径")}
                  <input value={String(selectedNode.config.path || "")} onChange={(event) => updateSelectedConfig({ path: event.target.value })} />
                </label>
              )}

              {(selectedNode.type === "answer" || selectedNode.type === "human_input") && (
                <label>
                  {selectedNode.type === "answer" ? tr("Content", "内容") : tr("Prompt", "提示")}
                  <textarea
                    rows={5}
                    value={String(selectedNode.config.content || selectedNode.config.prompt || "")}
                    onChange={(event) => updateSelectedConfig(selectedNode.type === "answer" ? { content: event.target.value } : { prompt: event.target.value })}
                  />
                </label>
              )}

            </>
          ) : (
            <div className="workflow-empty">{tr("Select a node to edit.", "选择一个节点进行编辑。")}</div>
          ))}

        </aside>
      </div>
    </div>
  );
}
