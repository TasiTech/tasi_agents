import { describe, expect, it } from "vitest";
import { readFileSync } from "node:fs";
import { resolve } from "node:path";

const SOURCE_FILE = "src/webui/src/utils/audio.ts";
const EXPECTED_FUNCTIONS = ["base64ToBytes", "bytesToBase64", "concatBytes", "downsampleTo16k", "int16ToBytes", "pcm16StatsFromChunks", "pcm16ToWavBlob", "playWavBlob"];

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

  it("function exists #0001: base64ToBytes", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("base64ToBytes");
  });

  it("function exists #0002: bytesToBase64", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("bytesToBase64");
  });

  it("function exists #0003: concatBytes", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("concatBytes");
  });

  it("function exists #0004: downsampleTo16k", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("downsampleTo16k");
  });

  it("function exists #0005: int16ToBytes", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("int16ToBytes");
  });

  it("function exists #0006: pcm16StatsFromChunks", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("pcm16StatsFromChunks");
  });

  it("function exists #0007: pcm16ToWavBlob", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("pcm16ToWavBlob");
  });

  it("function exists #0008: playWavBlob", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("playWavBlob");
  });
});
