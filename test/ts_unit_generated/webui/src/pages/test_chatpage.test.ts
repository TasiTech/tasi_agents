import { describe, expect, it } from "vitest";
import { readFileSync } from "node:fs";
import { resolve } from "node:path";

const SOURCE_FILE = "src/webui/src/pages/ChatPage.tsx";
const EXPECTED_FUNCTIONS = ["ChatPage", "extractRenderUrls", "isApiSuccess", "toUiMessages", "uuid"];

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

  it("function exists #0001: ChatPage", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("ChatPage");
  });

  it("function exists #0002: extractRenderUrls", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("extractRenderUrls");
  });

  it("function exists #0003: isApiSuccess", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("isApiSuccess");
  });

  it("function exists #0004: toUiMessages", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("toUiMessages");
  });

  it("function exists #0005: uuid", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("uuid");
  });
});
