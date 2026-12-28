import { afterEach, expect, it, vi } from "vitest";
import { ApiClient } from "../src/api/client";
import { fileLinkName } from "../src/utils/artifacts";
import { generatedFileFromUrl, generatedFilesInText, normalizeGeneratedLinks } from "../src/utils/generatedFiles";
import { codeLanguageForFile, fileFromRenderUrl, filePreviewKind } from "../src/utils/filePreview";
import { ExternalModelResources, localGltfSource } from "../src/utils/modelPreview";

const base = "https://agents.example.test/api";
const path = `sandbox-artifacts/${"a".repeat(64)}/智能客服（预算）+ 进度.xlsx`;
const link = `/file/download?${new URLSearchParams({ user_id: "alice", path })}`;

afterEach(() => vi.unstubAllGlobals());

it("pairs sandbox links with named files and routes old conversation links through the proxy", () => {
  const reply = `附件如下\n- [预算与进度](${link})\n- [重复](${base}/file/render?${new URLSearchParams({ user_id: "alice", path })})`;
  expect(generatedFilesInText(reply, base, "alice")).toEqual([{ path, filename: "智能客服（预算）+ 进度.xlsx" }]);
  expect(normalizeGeneratedLinks(reply, base, "alice")).toContain(`(https://agents.example.test/api${link})`);
  expect(filePreviewKind(path)).toBe("office");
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
  expect(filePreviewKind("report.docx")).toBe("office");
  expect(filePreviewKind("report.pptx")).toBe("office");
  expect(filePreviewKind("data.pdf")).toBe("pdf");
  expect(filePreviewKind("plot.svg")).toBe("image");
  expect(filePreviewKind("kling-result.MP4")).toBe("video");
  expect(filePreviewKind("demo.html")).toBe("html");
  expect(filePreviewKind("archive.zip")).toBeUndefined();
});

it("recognizes model, code, Markdown and media previews with owner-bound file URLs", () => {
  for (const filename of ["part.stl", "part.OBJ", "scene.glb", "scene.gltf"]) {
    expect(filePreviewKind(filename)).toBe("model");
  }
  expect(filePreviewKind("test.py")).toBe("code");
  expect(codeLanguageForFile("test.py")).toBe("python");
  expect(filePreviewKind("readme.mdx")).toBe("markdown");
  expect(filePreviewKind("recording.m4a")).toBe("audio");
  expect(filePreviewKind("capture.webm")).toBe("video");
  expect(filePreviewKind(".env")).toBeUndefined();
  const url = `${base}/file/render?user_id=alice&path=models%2Fscene.glb`;
  expect(fileFromRenderUrl(base, "alice", url)).toMatchObject({ filename: "scene.glb", path: "models/scene.glb" });
  expect(fileFromRenderUrl(base, "bob", url)).toBeUndefined();
  expect(fileFromRenderUrl(base, "alice", url.replace("agents.example.test", "outside.example"))).toBeUndefined();
});

it("accepts embedded model buffers and rejects external glTF resources", () => {
  const source = (object: object) => new TextEncoder().encode(JSON.stringify(object)).buffer;
  const asset = { version: "2.0" };
  const buffers = [{ uri: "data:application/octet-stream;base64,YQ==", byteLength: 1 }];
  expect(localGltfSource(source({ asset, buffers }), false)).toContain("data:application/octet-stream");
  for (const uri of ["geometry.bin", "/api/file/download", "https://outside.example/texture.png", "blob:opaque/texture"]) {
    expect(() => localGltfSource(source({ asset, images: [{ uri }] }), false)).toThrow(ExternalModelResources);
  }
});

it("loads files by conversation and bounds source previews while retaining the original download URL", async () => {
  vi.stubGlobal("window", { location: { origin: "https://agents.example.test" } });
  vi.stubGlobal("document", { cookie: "" });
  const request = vi.fn()
    .mockResolvedValueOnce(Response.json({ artifacts: [{ filename: "report.html", path, size_bytes: 20 }] }))
    .mockResolvedValueOnce(new Response("文".repeat(180_000)))
    .mockResolvedValueOnce(new Response(Uint8Array.of(0x50, 0x4b, 3, 4, 123)))
    .mockResolvedValueOnce(new Response("<html>Office preview</html>"))
    .mockResolvedValueOnce(new Response(null, { headers: { "Content-Length": String(17 * 1024 * 1024) } }));
  vi.stubGlobal("fetch", request);
  const api = new ApiClient("/api");
  const { signal } = new AbortController();
  const result = await api.sandboxArtifacts("chat & 1", signal);
  expect(result.artifacts[0].path).toBe(path);
  expect(new URL(request.mock.calls[0][0]).searchParams.get("session_id")).toBe("chat & 1");
  const preview = await api.readFilePreview("alice", { path }, signal);
  expect(preview.truncated).toBe(true);
  expect(preview.content).toBe("文".repeat(Math.floor(512 * 1024 / 3)));
  expect(request.mock.calls[1][0]).toBe(api.fileDownloadUrl("alice", { path }));
  const office = await api.readOfficeFile("alice", { path }, signal);
  expect(Array.from(new Uint8Array(office))).toEqual([0x50, 0x4b, 3, 4, 123]);
  expect(request.mock.calls[2][0]).toBe(api.fileDownloadUrl("alice", { path }));
  await expect(api.readOfficeFile("alice", { docId: "doc-1" }, signal)).rejects.toThrow("Invalid Office document");
  expect(request.mock.calls[3][0]).toBe(api.fileDownloadUrl("alice", { docId: "doc-1" }));
  await expect(api.readOfficeFile("alice", { path }, signal)).rejects.toThrow("File preview is too large");
});
