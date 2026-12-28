import { describe, expect, it } from "vitest";
import { readFileSync } from "node:fs";
import { resolve } from "node:path";

const SOURCE_FILE = "src/webui/src/pages/AgentsPage.tsx";
const EXPECTED_FUNCTIONS = ["AgentsPage", "UnavailableReason", "agentAvatarTone", "agentCardDescription", "agentCardTags", "agentCardTitle", "agentClassOf", "agentConfigKey", "agentSlotDescription", "agentSlotKeyFromClass", "agentSlotLabel", "argsFromText", "asRecord", "asStringList", "clampNumber", "defaultAgentConfigForSlot", "defaultMaxIterations", "discoverMcps", "findAgentEntry", "isAllToolsConfigName", "isCurrent", "isHiddenAgentCard", "isMcpTool", "kbSearchConfigFromAgent", "llmAgentNamesFromMap", "loopAgentNamesFromMap", "mcpServersFromConfig", "normalizeNameList", "normalizeRetrievalType", "numberFromConfig", "pretty", "reload", "selectAllRootTools", "serializeToolNames", "shouldShowConversationDocs", "shouldShowMaxIterations", "skillCategory", "skillToolName", "toggleRootTool", "withMcpServers"];

function readSource(): string {
  const projectRoot = process.env.PROJECT_ROOT;
  if (!projectRoot) {
    throw new Error("Missing env PROJECT_ROOT");
  }
  return readFileSync(resolve(projectRoot, SOURCE_FILE), "utf-8");
}

function extractFunctionNames(source: string): string[] {
  const patterns = [
    /^\s*(?:export\s+default\s+|export\s+)?(?:async\s+)?function\s+([A-Za-z_$][\w$]*)\s*\(/gm,
    /^\s*(?:export\s+)?(?:const|let|var)\s+([A-Za-z_$][\w$]*)\s*=\s*(?:async\s*)?(?:\([^=]*?\)\s*=>|[A-Za-z_$][\w$]*\s*=>|function\s*\()/gm,
  ];
  const names = new Set<string>();
  for (const pattern of patterns) {
    let match: RegExpExecArray | null = null;
    while ((match = pattern.exec(source)) !== null) {
      names.add(match[1]);
    }
  }
  return [...names].sort();
}

describe(SOURCE_FILE, () => {
  it("source is readable", () => {
    const source = readSource();
    expect(source.length).toBeGreaterThan(0);
  });

  it("function snapshot matches", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toEqual(EXPECTED_FUNCTIONS);
  });

  it("function exists #0001: AgentsPage", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("AgentsPage");
  });

  it("function exists #0002: UnavailableReason", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("UnavailableReason");
  });

  it("function exists #0003: agentAvatarTone", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("agentAvatarTone");
  });

  it("function exists #0004: agentCardDescription", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("agentCardDescription");
  });

  it("function exists #0005: agentCardTags", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("agentCardTags");
  });

  it("function exists #0006: agentCardTitle", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("agentCardTitle");
  });

  it("function exists #0007: agentClassOf", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("agentClassOf");
  });

  it("function exists #0008: agentConfigKey", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("agentConfigKey");
  });

  it("function exists #0009: agentSlotDescription", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("agentSlotDescription");
  });

  it("function exists #0010: agentSlotKeyFromClass", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("agentSlotKeyFromClass");
  });

  it("function exists #0011: agentSlotLabel", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("agentSlotLabel");
  });

  it("function exists #0012: argsFromText", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("argsFromText");
  });

  it("function exists #0013: asRecord", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("asRecord");
  });

  it("function exists #0014: asStringList", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("asStringList");
  });

  it("function exists #0015: clampNumber", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("clampNumber");
  });

  it("function exists #0016: defaultAgentConfigForSlot", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("defaultAgentConfigForSlot");
  });

  it("function exists #0017: defaultMaxIterations", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("defaultMaxIterations");
  });

  it("function exists #0018: discoverMcps", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("discoverMcps");
  });

  it("function exists #0019: findAgentEntry", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("findAgentEntry");
  });

  it("function exists #0020: isAllToolsConfigName", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("isAllToolsConfigName");
  });

  it("function exists #0021: isCurrent", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("isCurrent");
  });

  it("function exists #0022: isHiddenAgentCard", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("isHiddenAgentCard");
  });

  it("function exists #0023: isMcpTool", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("isMcpTool");
  });

  it("function exists #0024: kbSearchConfigFromAgent", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("kbSearchConfigFromAgent");
  });

  it("function exists #0025: llmAgentNamesFromMap", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("llmAgentNamesFromMap");
  });

  it("function exists #0026: loopAgentNamesFromMap", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("loopAgentNamesFromMap");
  });

  it("function exists #0027: mcpServersFromConfig", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("mcpServersFromConfig");
  });

  it("function exists #0028: normalizeNameList", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("normalizeNameList");
  });

  it("function exists #0029: normalizeRetrievalType", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("normalizeRetrievalType");
  });

  it("function exists #0030: numberFromConfig", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("numberFromConfig");
  });

  it("function exists #0031: pretty", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("pretty");
  });

  it("function exists #0032: reload", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("reload");
  });

  it("function exists #0033: selectAllRootTools", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("selectAllRootTools");
  });

  it("function exists #0034: serializeToolNames", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("serializeToolNames");
  });

  it("function exists #0035: shouldShowConversationDocs", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("shouldShowConversationDocs");
  });

  it("function exists #0036: shouldShowMaxIterations", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("shouldShowMaxIterations");
  });

  it("function exists #0037: skillCategory", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("skillCategory");
  });

  it("function exists #0038: skillToolName", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("skillToolName");
  });

  it("function exists #0039: toggleRootTool", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("toggleRootTool");
  });

  it("function exists #0040: withMcpServers", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("withMcpServers");
  });
});
