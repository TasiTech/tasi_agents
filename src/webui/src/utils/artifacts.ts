export interface ArtifactLinks {
  renderUrls: string[];
  downloadUrls: string[];
  tencentRouteUrls: string[];
}

const FILE_RENDER_URL_RE = /(https?:\/\/[^\s)]+\/file\/render\?[^\s)]+|\/file\/render\?[^\s)]+)/g;
const FILE_DOWNLOAD_URL_RE = /(https?:\/\/[^\s)]+\/file\/download\?[^\s)]+|\/file\/download\?[^\s)]+)/g;
const TENCENT_ROUTE_URL_RE = /(https?:\/\/apis\.map\.qq\.com\/uri\/v1\/routeplan\?[^\s)]+|qqmap:\/\/map\/routeplan\?[^\s)]+)/gi;
const WORKSPACE_FILE_PATH_RE =
  /(?<![A-Za-z0-9_./=&?-])((?:travel\/maps|docs|travel|output|workspace)\/[A-Za-z0-9._/\- ]+\.(?:html|htm|pdf|md|markdown|txt|json|svg|png|jpg|jpeg|gif|webp))(?![A-Za-z0-9_./-])/gi;
const WORKSPACE_DIR_PATH_RE =
  /(?<![A-Za-z0-9_./=&?-])((?:travel\/maps|docs|travel|output|workspace)\/[A-Za-z0-9._/\- ]+\/)(?![A-Za-z0-9_./-])/gi;
const WINDOWS_PATH_RE = /[A-Za-z]:[\\/][^\n\r`"'<>|]+/g;
const BARE_RENDERABLE_FILE_RE =
  /(?<![A-Za-z0-9_.\\/\-])([A-Za-z0-9][A-Za-z0-9._ \-]*\.(?:html|htm|pdf|md|markdown|txt|json|svg|png|jpg|jpeg|gif|webp))(?![A-Za-z0-9_.\\/\-])/gi;

const RENDERABLE_SUFFIXES = [
  ".html",
  ".htm",
  ".pdf",
  ".md",
  ".markdown",
  ".txt",
  ".json",
  ".svg",
  ".png",
  ".jpg",
  ".jpeg",
  ".gif",
  ".webp",
];

function addUnique(items: string[], candidate: unknown): void {
  const value = String(candidate ?? "").trim();
  if (value && !items.includes(value)) {
    items.push(value);
  }
}

function sanitizePathText(value: string): string {
  return String(value || "")
    .trim()
    .replace(/^[`"']+/, "")
    .replace(/[`"')\].,;:!?，。；：！？]+$/u, "")
    .trim()
    .replace(/\\/g, "/");
}

function stripWorkspaceOwner(path: string, userId: string): string {
  const normalized = sanitizePathText(path).replace(/^\/+/, "");
  const lower = normalized.toLowerCase();
  const userPrefix = `workspace/${String(userId || "").toLowerCase()}/`;
  if (userId && lower.startsWith(userPrefix)) {
    return normalized.slice(userPrefix.length);
  }
  if (lower.startsWith("workspace/")) {
    return normalized.slice("workspace/".length);
  }
  return normalized;
}

function workspaceRelativeFromTextPath(path: string, userId: string): string {
  const normalized = sanitizePathText(path);
  const lower = normalized.toLowerCase();
  const marker = "/workspace/";
  const markerIndex = lower.lastIndexOf(marker);
  if (markerIndex >= 0) {
    const tail = normalized.slice(markerIndex + marker.length).replace(/^\/+/, "");
    const slashIndex = tail.indexOf("/");
    if (slashIndex >= 0) {
      const owner = tail.slice(0, slashIndex);
      const rest = tail.slice(slashIndex + 1);
      if (!userId || owner.toLowerCase() === userId.toLowerCase()) {
        return rest;
      }
    }
  }
  if (/^[A-Za-z]:\//.test(normalized)) {
    return "";
  }
  return stripWorkspaceOwner(normalized, userId);
}

function isDirectoryLikePath(path: string): boolean {
  const normalized = sanitizePathText(path);
  const lastSegment = normalized.split("/").pop() || "";
  return normalized.endsWith("/") || !/\.[A-Za-z0-9]+$/.test(lastSegment);
}

function normalizeDirectoryPath(path: string): string {
  const normalized = sanitizePathText(path).replace(/^\/+/, "");
  if (!normalized) {
    return "";
  }
  return normalized.endsWith("/") ? normalized : `${normalized}/`;
}

export function normalizeFileUrl(rawUrl: string, baseUrl: string): string {
  const value = String(rawUrl || "").trim();
  if (!value) {
    return "";
  }
  if (value.startsWith("/file/")) {
    return `${baseUrl.replace(/\/$/, "")}${value}`;
  }
  return value;
}

export function buildFileUrl(baseUrl: string, userId: string, kind: "render" | "download", options: { path?: string; docId?: string }): string {
  const url = new URL(`${baseUrl.replace(/\/$/, "")}/file/${kind}`);
  url.searchParams.set("user_id", userId);
  if (options.path) {
    url.searchParams.set("path", options.path);
  }
  if (options.docId) {
    url.searchParams.set("doc_id", options.docId);
  }
  return url.toString();
}

export function deriveDownloadUrl(renderUrl: string, baseUrl: string): string {
  return normalizeFileUrl(renderUrl, baseUrl).replace("/file/render?", "/file/download?");
}

export function fileLinkName(rawUrl: string, baseUrl: string, fallback: string): string {
  try {
    const url = new URL(rawUrl, baseUrl);
    return url.searchParams.get("path")?.split(/[\\/]/).filter(Boolean).pop() ||
      url.searchParams.get("doc_id") || fallback;
  } catch {
    return fallback;
  }
}

export function isRenderableName(name: string): boolean {
  const lower = String(name || "").toLowerCase();
  return RENDERABLE_SUFFIXES.some((suffix) => lower.endsWith(suffix));
}

export function extractArtifactLinks(
  text: string,
  options: { baseUrl: string; userId: string; extra?: Record<string, unknown> | null },
): ArtifactLinks {
  const renderUrls: string[] = [];
  const downloadUrls: string[] = [];
  const tencentRouteUrls: string[] = [];
  const source = String(text || "");
  const baseUrl = options.baseUrl;
  const userId = options.userId;

  for (const match of source.matchAll(FILE_RENDER_URL_RE)) {
    addUnique(renderUrls, normalizeFileUrl(match[1], baseUrl));
  }
  for (const match of source.matchAll(FILE_DOWNLOAD_URL_RE)) {
    addUnique(downloadUrls, normalizeFileUrl(match[1], baseUrl));
  }
  for (const match of source.matchAll(TENCENT_ROUTE_URL_RE)) {
    addUnique(tencentRouteUrls, match[1]);
  }
  if (userId) {
    const workspaceDirs: string[] = [];
    const addWorkspaceFile = (path: string): void => {
      const normalizedPath = sanitizePathText(path).replace(/^\/+/, "");
      if (isRenderableName(normalizedPath)) {
        addUnique(renderUrls, buildFileUrl(baseUrl, userId, "render", { path: normalizedPath }));
        addUnique(downloadUrls, buildFileUrl(baseUrl, userId, "download", { path: normalizedPath }));
      }
    };
    const addWorkspaceDir = (path: string): void => {
      const normalizedDir = normalizeDirectoryPath(stripWorkspaceOwner(path, userId));
      if (normalizedDir && isDirectoryLikePath(normalizedDir)) {
        addUnique(workspaceDirs, normalizedDir);
      }
    };

    for (const match of source.matchAll(WORKSPACE_FILE_PATH_RE)) {
      const path = String(match[1] || "").trim();
      addWorkspaceFile(path);
    }
    for (const match of source.matchAll(WORKSPACE_DIR_PATH_RE)) {
      addWorkspaceDir(String(match[1] || ""));
    }
    for (const match of source.matchAll(WINDOWS_PATH_RE)) {
      const path = workspaceRelativeFromTextPath(String(match[0] || ""), userId);
      if (!path) {
        continue;
      }
      if (isRenderableName(path)) {
        addWorkspaceFile(path);
      } else if (isDirectoryLikePath(path)) {
        addWorkspaceDir(path);
      }
    }
    if (workspaceDirs.length) {
      for (const match of source.matchAll(BARE_RENDERABLE_FILE_RE)) {
        const filename = sanitizePathText(String(match[1] || ""));
        if (!filename || filename.includes("/")) {
          continue;
        }
        for (const directory of workspaceDirs) {
          addWorkspaceFile(`${directory}${filename}`);
        }
      }
    }
  }

  const extra = options.extra && typeof options.extra === "object" ? options.extra : {};
  if (extra.tencent_route_url) {
    addUnique(tencentRouteUrls, extra.tencent_route_url);
  }

  const attachments = Array.isArray(extra.attachments) ? extra.attachments : [];
  for (const attachment of attachments) {
    if (!attachment || typeof attachment !== "object") {
      continue;
    }
    const item = attachment as Record<string, unknown>;
    if (item.tencent_route_url) {
      addUnique(tencentRouteUrls, item.tencent_route_url);
    }
    if (item.download_url) {
      addUnique(downloadUrls, normalizeFileUrl(String(item.download_url), baseUrl));
    }
    if (item.render_url) {
      addUnique(renderUrls, normalizeFileUrl(String(item.render_url), baseUrl));
      continue;
    }
    const path = String(item.path || "").trim();
    if (path && userId && isRenderableName(path)) {
      addUnique(renderUrls, buildFileUrl(baseUrl, userId, "render", { path }));
      addUnique(downloadUrls, buildFileUrl(baseUrl, userId, "download", { path }));
      continue;
    }
    const docId = String(item.doc_id || "").trim();
    if (docId && userId) {
      addUnique(renderUrls, buildFileUrl(baseUrl, userId, "render", { docId }));
      addUnique(downloadUrls, buildFileUrl(baseUrl, userId, "download", { docId }));
    }
  }

  for (const renderUrl of renderUrls) {
    addUnique(downloadUrls, deriveDownloadUrl(renderUrl, baseUrl));
  }

  return { renderUrls, downloadUrls, tencentRouteUrls };
}
