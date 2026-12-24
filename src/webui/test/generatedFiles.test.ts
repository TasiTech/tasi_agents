import { afterEach, expect, it, vi } from "vitest";
import { ApiClient } from "../src/api/client";
import { fileLinkName } from "../src/utils/artifacts";
import { generatedFileFromUrl, generatedFilesInText, generatedPreviewKind, normalizeGeneratedLinks } from "../src/utils/generatedFiles";

const base = "https://agents.example.test/api";
const path = `sandbox-artifacts/${"a".repeat(64)}/智能客服（预算）+ 进度.xlsx`;
const link = `/file/download?${new URLSearchParams({ user_id: "alice", path })}`;

afterEach(() => vi.unstubAllGlobals());

it("pairs sandbox links with named files and routes old conversation links through the proxy", () => {
  const reply = `附件如下\n- [预算与进度](${link})\n- [重复](${base}/file/render?${new URLSearchParams({ user_id: "alice", path })})`;
  expect(generatedFilesInText(reply, base, "alice")).toEqual([{ path, filename: "智能客服（预算）+ 进度.xlsx" }]);
  expect(normalizeGeneratedLinks(reply, base, "alice")).toContain(`(https://agents.example.test/api${link})`);
  expect(generatedPreviewKind(path)).toBe("office");
});

it("replaces standalone generated links with cards without hiding explanatory text or legacy downloads", () => {
  const legacy = "/file/download?user_id=alice&path=docs%2F%E6%B5%8B%E8%AF%95%2520.pdf";
  const reply = `报告已生成\n- [预算\\[最终\\]](${link}) (workspace: /workspace/report.xlsx)\n- [旧文件](${legacy})\n可从[这里](${link})下载。`;
  const displayed = normalizeGeneratedLinks(reply, base, "alice", true);
  expect(displayed).not.toContain("workspace:");
  expect(displayed).toContain("报告已生成");
  expect(displayed).toContain(`[旧文件](${legacy})`);
  expect(displayed).toContain(`[这里](https://agents.example.test/api${link})`);
  expect(fileLinkName(legacy, base, "文件")).toBe("测试%20.pdf");
});

it("recognizes only the current owner's sandbox artifacts on the API origin", () => {
  expect(generatedFileFromUrl(link, base, "bob")).toBeUndefined();
  expect(generatedFilesInText(`https://elsewhere.example${link}`, base, "alice")).toEqual([]);
  expect(generatedFileFromUrl("/file/download?user_id=alice&path=config.yml", base, "alice")).toBeUndefined();
  expect(generatedFileFromUrl(`${link}&doc_id=other`, base, "alice")).toBeUndefined();
  expect(generatedFileFromUrl(`/file/render?user_id=alice&path=${encodeURIComponent(path + "/../secret")}`, base, "alice")).toBeUndefined();
  expect(generatedPreviewKind("report.docx")).toBe("office");
  expect(generatedPreviewKind("report.pptx")).toBe("office");
  expect(generatedPreviewKind("data.pdf")).toBe("pdf");
  expect(generatedPreviewKind("plot.svg")).toBe("image");
  expect(generatedPreviewKind("kling-result.MP4")).toBe("video");
  expect(generatedPreviewKind("demo.html")).toBe("text");
  expect(generatedPreviewKind("archive.zip")).toBeUndefined();
});

it("loads files by conversation and bounds source previews while retaining the original download URL", async () => {
  vi.stubGlobal("window", { location: { origin: "https://agents.example.test" } });
  vi.stubGlobal("document", { cookie: "" });
  const request = vi.fn()
    .mockResolvedValueOnce(Response.json({ artifacts: [{ filename: "report.html", path, size_bytes: 20 }] }))
    .mockResolvedValueOnce(new Response("文".repeat(180_000)))
    .mockResolvedValueOnce(new Response("wrong response", { headers: { "Content-Type": "text/plain" } }))
    .mockResolvedValueOnce(new Response("%PDF-1.7", { headers: { "Content-Type": "application/pdf" } }))
    .mockResolvedValueOnce(new Response("<html>Office preview</html>", { headers: { "Content-Type": "text/html" } }));
  vi.stubGlobal("fetch", request);
  const api = new ApiClient("/api");
  const { signal } = new AbortController();
  const result = await api.sandboxArtifacts("chat & 1", signal);
  expect(result.artifacts[0].path).toBe(path);
  expect(new URL(request.mock.calls[0][0]).searchParams.get("session_id")).toBe("chat & 1");
  const preview = await api.readFilePreview("alice", path, false, signal);
  if (preview.kind === "pdf") throw new Error("Unexpected PDF");
  expect(preview.truncated).toBe(true);
  expect(preview.content).toBe("文".repeat(Math.floor(512 * 1024 / 3)));
  expect(request.mock.calls[1][0]).toBe(api.fileDownloadUrl("alice", { path }));
  await expect(api.readFilePreview("alice", path, true, signal)).rejects.toThrow("Invalid Office preview");
  expect(request.mock.calls[2][0]).toBe(api.fileRenderUrl("alice", { path, layout: true }));
  const layout = await api.readFilePreview("alice", path, true, signal);
  expect(layout.kind).toBe("pdf");
  if (layout.kind === "pdf") expect(await layout.blob.text()).toBe("%PDF-1.7");
  await expect(api.readFilePreview("alice", path, true, signal)).resolves.toMatchObject({ kind: "html" });
});
