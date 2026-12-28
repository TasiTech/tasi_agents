import { buildFileUrl } from "./artifacts";

export interface GeneratedFile {
  path: string;
  filename: string;
  size?: number;
}

const ARTIFACT_PATH = /^sandbox-artifacts\/[a-f0-9]{64}\/([^/\\\u0000-\u001f]+)$/;
const FILE_URL = /(?:https?:\/\/[^\s()[\]<>]+(?=\/file\/)|(?:\/[^\s()[\]<>/?]+)*)(?:\/file\/(?:download|render)\?[^\s()[\]<>"'`]+)/g;
const STANDALONE_FILE_LINK = /^[ \t]*[-*][ \t]+\[(?:\\.|[^\]\\])+\]\(([^\s)]+)\)(?:[ \t]+\(workspace: [^\n]*\))?[ \t]*$/gm;

export function generatedFile(path: string, filename?: string, size?: number): GeneratedFile | undefined {
  const match = ARTIFACT_PATH.exec(path);
  if (!match || match[1] === "." || match[1] === "..") return;
  return { path, filename: filename || match[1], size };
}

export function generatedFileFromUrl(raw: string, baseUrl: string, userId: string): GeneratedFile | undefined {
  try {
    const base = new URL(baseUrl);
    const url = new URL(raw, base);
    const prefix = base.pathname.replace(/\/$/, "");
    if (url.origin !== base.origin ||
      !["/file/download", "/file/render", `${prefix}/file/download`, `${prefix}/file/render`].includes(url.pathname) ||
      url.searchParams.get("user_id") !== userId || url.searchParams.has("doc_id")) return;
    return generatedFile(url.searchParams.get("path") || "");
  } catch {
    return;
  }
}

export function generatedFilesInText(text: string, baseUrl: string, userId: string): GeneratedFile[] {
  if (!text.includes("sandbox-artifacts")) return [];
  const found = new Map<string, GeneratedFile>();
  for (const match of text.matchAll(FILE_URL)) {
    const file = generatedFileFromUrl(match[0], baseUrl, userId);
    if (file) found.set(file.path, file);
  }
  return [...found.values()];
}

export function normalizeGeneratedLinks(text: string, baseUrl: string, userId: string, showFileCards = false): string {
  if (!text.includes("sandbox-artifacts")) return text;
  if (showFileCards) {
    text = text.replace(STANDALONE_FILE_LINK, (line, url) =>
      generatedFileFromUrl(url, baseUrl, userId) ? "" : line);
  }
  return text.replace(FILE_URL, (url) => {
    const file = generatedFileFromUrl(url, baseUrl, userId);
    return file ? buildFileUrl(baseUrl, userId, "download", { path: file.path }) : url;
  });
}
