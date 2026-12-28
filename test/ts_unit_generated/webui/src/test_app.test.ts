import { describe, expect, it } from "vitest";
import { readFileSync } from "node:fs";
import { resolve } from "node:path";

const SOURCE_FILE = "src/webui/src/App.tsx";
const EXPECTED_FUNCTIONS = ["App", "AuthPage", "BrandLogo", "brandTagline", "defaultApiHost", "loadBrand", "loadConnection", "loadPage", "makeAntDesignTheme", "navIcon", "nextTheme", "normalizeBrandConfig", "saveAuth", "saveBrand", "saveConnection", "savePage"];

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

  it("function exists #0001: App", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("App");
  });

  it("function exists #0002: AuthPage", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("AuthPage");
  });

  it("function exists #0003: BrandLogo", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("BrandLogo");
  });

  it("function exists #0004: brandTagline", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("brandTagline");
  });

  it("function exists #0005: defaultApiHost", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("defaultApiHost");
  });

  it("function exists #0006: loadBrand", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("loadBrand");
  });

  it("function exists #0007: loadConnection", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("loadConnection");
  });

  it("function exists #0008: loadPage", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("loadPage");
  });

  it("function exists #0009: makeAntDesignTheme", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("makeAntDesignTheme");
  });

  it("function exists #0010: navIcon", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("navIcon");
  });

  it("function exists #0011: nextTheme", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("nextTheme");
  });

  it("function exists #0012: normalizeBrandConfig", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("normalizeBrandConfig");
  });

  it("function exists #0013: saveAuth", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("saveAuth");
  });

  it("function exists #0014: saveBrand", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("saveBrand");
  });

  it("function exists #0015: saveConnection", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("saveConnection");
  });

  it("function exists #0016: savePage", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("savePage");
  });
});
