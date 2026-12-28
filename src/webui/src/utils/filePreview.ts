export interface PreviewFile {
  filename: string;
  path?: string;
  docId?: string;
}

export type PreviewKind = "office" | "image" | "video" | "audio" | "pdf" | "text" | "code" | "markdown" | "html" | "model";

const codeLanguages: Record<string, string> = {
  py: "python", js: "javascript", jsx: "javascript", ts: "typescript", tsx: "typescript",
  json: "json", jsonl: "json", xml: "xml", css: "css", yaml: "yaml", yml: "yaml",
  java: "java", go: "go", rs: "rust", c: "c", h: "c", cpp: "cpp", hpp: "cpp",
  cs: "csharp", php: "php", rb: "ruby", sh: "bash", bash: "bash", sql: "sql",
  toml: "ini", ini: "ini", r: "r", lua: "lua", ps1: "powershell", kt: "kotlin",
};

export function fileExtension(filename: string): string {
  const name = filename.split(/[\\/]/).pop() || "";
  const dot = name.lastIndexOf(".");
  return dot > 0 ? name.slice(dot + 1).toLowerCase() : "";
}

export function codeLanguageForFile(filename: string): string | undefined {
  const ext = fileExtension(filename);
  return Object.prototype.hasOwnProperty.call(codeLanguages, ext) ? codeLanguages[ext] : undefined;
}

export function filePreviewKind(filename: string): PreviewKind | undefined {
  const ext = fileExtension(filename);
  if (["docx", "pptx", "xlsx"].includes(ext)) return "office";
  if (["png", "jpg", "jpeg", "gif", "webp", "svg", "bmp", "avif", "ico"].includes(ext)) return "image";
  if (ext === "pdf") return "pdf";
  if (["stl", "obj", "glb", "gltf"].includes(ext)) return "model";
  if (["mp4", "webm", "mov"].includes(ext)) return "video";
  if (["mp3", "wav", "ogg", "oga", "m4a", "flac"].includes(ext)) return "audio";
  if (["md", "markdown", "mdx"].includes(ext)) return "markdown";
  if (["html", "htm"].includes(ext)) return "html";
  if (codeLanguageForFile(filename)) return "code";
  if (["txt", "log", "csv", "tsv", "text"].includes(ext)) return "text";
}

export function fileFromRenderUrl(baseUrl: string, userId: string, href: string, filename?: string): PreviewFile | undefined {
  try {
    const base = new URL(baseUrl);
    const url = new URL(href, base);
    const route = base.pathname.replace(/\/$/, "") + "/file/render";
    if (url.origin !== base.origin || url.pathname !== route || url.searchParams.get("user_id") !== userId) return;
    const path = url.searchParams.get("path") || undefined;
    const docId = url.searchParams.get("doc_id") || undefined;
    const name = filename || path?.split(/[\\/]/).pop() || "";
    if (Boolean(path) !== Boolean(docId) && filePreviewKind(name)) return { filename: name, path, docId };
  } catch {
    return;
  }
}
