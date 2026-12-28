import { describe, expect, it } from "vitest";
import { readFileSync } from "node:fs";
import { resolve } from "node:path";

const SOURCE_FILE = "src/webui/src/pages/KnowledgeBasePage.tsx";
const EXPECTED_FUNCTIONS = ["KnowledgeBasePage", "docTaskKey", "docTaskLabel", "isRecord", "metadataString", "normalizeKbTaskInfos", "normalizeSnapshotChunks", "previewChunkKey", "previewChunkPageLabel", "previewChunkTypeLabel", "stringifyUnknown", "task"];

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

  it("function exists #0001: KnowledgeBasePage", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("KnowledgeBasePage");
  });

  it("function exists #0002: docTaskKey", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("docTaskKey");
  });

  it("function exists #0003: docTaskLabel", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("docTaskLabel");
  });

  it("function exists #0004: isRecord", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("isRecord");
  });

  it("function exists #0005: metadataString", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("metadataString");
  });

  it("function exists #0006: normalizeKbTaskInfos", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("normalizeKbTaskInfos");
  });

  it("function exists #0007: normalizeSnapshotChunks", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("normalizeSnapshotChunks");
  });

  it("function exists #0008: previewChunkKey", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("previewChunkKey");
  });

  it("function exists #0009: previewChunkPageLabel", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("previewChunkPageLabel");
  });

  it("function exists #0010: previewChunkTypeLabel", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("previewChunkTypeLabel");
  });

  it("function exists #0011: stringifyUnknown", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("stringifyUnknown");
  });

  it("function exists #0012: task", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("task");
  });
});
