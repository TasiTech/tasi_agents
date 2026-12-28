import { describe, expect, it } from "vitest";
import { readFileSync } from "node:fs";
import { resolve } from "node:path";

const SOURCE_FILE = "src/webui/src/pages/SettingsPage.tsx";
const EXPECTED_FUNCTIONS = ["SettingsPage", "applyProviderPreset", "asBoolean", "asDocumentChunkMode", "asDocumentParserType", "asMinerUBackend", "asNumber", "asPaddleOcrMode", "asRecord", "asString", "canonicalProviderValue", "edit", "firstNonEmptyString", "formatExtraArgs", "generationSettings", "imageEmbeddingApiFormatFor", "inferPaddleOcrMode", "inferProviderFromConfig", "normalizeThemePresetKey", "positiveNumber", "providerOptionsFor", "providerPreset", "secretInput", "sectionOf", "splitConfiguredUrl", "supportedProviderValue", "withoutLegacyModelFields"];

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

  it("function exists #0001: SettingsPage", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("SettingsPage");
  });

  it("function exists #0002: applyProviderPreset", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("applyProviderPreset");
  });

  it("function exists #0003: asBoolean", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("asBoolean");
  });

  it("function exists #0004: asDocumentChunkMode", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("asDocumentChunkMode");
  });

  it("function exists #0005: asDocumentParserType", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("asDocumentParserType");
  });

  it("function exists #0006: asMinerUBackend", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("asMinerUBackend");
  });

  it("function exists #0007: asNumber", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("asNumber");
  });

  it("function exists #0008: asPaddleOcrMode", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("asPaddleOcrMode");
  });

  it("function exists #0009: asRecord", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("asRecord");
  });

  it("function exists #0010: asString", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("asString");
  });

  it("function exists #0011: canonicalProviderValue", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("canonicalProviderValue");
  });

  it("function exists #0012: edit", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("edit");
  });

  it("function exists #0013: firstNonEmptyString", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("firstNonEmptyString");
  });

  it("function exists #0014: formatExtraArgs", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("formatExtraArgs");
  });

  it("function exists #0015: generationSettings", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("generationSettings");
  });

  it("function exists #0016: imageEmbeddingApiFormatFor", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("imageEmbeddingApiFormatFor");
  });

  it("function exists #0017: inferPaddleOcrMode", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("inferPaddleOcrMode");
  });

  it("function exists #0018: inferProviderFromConfig", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("inferProviderFromConfig");
  });

  it("function exists #0019: normalizeThemePresetKey", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("normalizeThemePresetKey");
  });

  it("function exists #0020: positiveNumber", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("positiveNumber");
  });

  it("function exists #0021: providerOptionsFor", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("providerOptionsFor");
  });

  it("function exists #0022: providerPreset", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("providerPreset");
  });

  it("function exists #0023: secretInput", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("secretInput");
  });

  it("function exists #0024: sectionOf", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("sectionOf");
  });

  it("function exists #0025: splitConfiguredUrl", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("splitConfiguredUrl");
  });

  it("function exists #0026: supportedProviderValue", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("supportedProviderValue");
  });

  it("function exists #0027: withoutLegacyModelFields", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("withoutLegacyModelFields");
  });
});
