import { createElement } from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { ApiClient } from "../src/api/client";
import type { SandboxStatus } from "../src/api/sandboxTypes";
import VmSandboxPage from "../src/pages/VmSandboxPage";

describe("Docker image management tab", () => {
  beforeEach(() => vi.stubGlobal("window", { location: { origin: "https://agents.test" } }));
  afterEach(() => vi.unstubAllGlobals());

  it.each(["docker", "kata"] as const)("shows the image library in %s mode", docker_runtime => {
    const initial = {
      settings: { mode: "vm" },
      execution_backend: "docker",
      docker_runtime,
      vm_configured: false,
      vm_execution: { runtime: "docker", revision: "0".repeat(32), resources: null },
    } as SandboxStatus;
    const html = renderToStaticMarkup(createElement(VmSandboxPage, {
      initial, api: new ApiClient("/api"), tr: (_, zh) => zh, onModeChange: () => {}, tab: "execution", onTabChange: () => {},
    }));
    expect(html).toContain("Docker 镜像管理");
    expect(html).toContain('for="vm-archive"');
  });

  it("offers the archive catalog in source development without a Docker controller", () => {
    const initial = {
      settings: { mode: "vm" },
      vm_configured: false,
      vm_execution: { runtime: "docker", revision: "0".repeat(32), resources: null },
    } as SandboxStatus;
    const html = renderToStaticMarkup(createElement(VmSandboxPage, {
      initial, api: new ApiClient("/api"), tr: (_, zh) => zh, onModeChange: () => {}, tab: "execution", onTabChange: () => {},
    }));
    expect(html).toContain("虚拟机内的 Docker");
    expect(html).toContain("已上传的 Docker 镜像");
    expect(html).toContain('for="vm-archive"');
    expect(html).toContain("连接 Docker 执行控制器后可启用镜像");
  });
});
