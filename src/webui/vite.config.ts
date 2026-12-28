import { fileURLToPath } from "node:url";
import { ServerResponse } from "node:http";
import { readFileSync } from "node:fs";
import { build } from "esbuild";
import { defineConfig, type Plugin, type ProxyOptions } from "vite";
import react from "@vitejs/plugin-react";

const wslWindowsMount = process.platform === "linux"
  && Boolean(process.env.WSL_DISTRO_NAME || process.env.WSL_INTEROP)
  && /^\/mnt\/[a-z]\//i.test(fileURLToPath(new URL(".", import.meta.url)));

function devStartupValue(key: "API_PORT" | "WEBUI_PORT" | "WEBUI_BIND_HOST"): unknown {
  try {
    const file = new URL("../../workspace/.tasi-startup.json", import.meta.url);
    return JSON.parse(readFileSync(file, "utf8"))[key];
  } catch { /* The development service can start without saved preferences. */ }
}

function devStartupPort(key: "API_PORT" | "WEBUI_PORT"): number | undefined {
  const port = Number(devStartupValue(key));
  return Number.isInteger(port) && port >= 1 && port <= 65535 ? port : undefined;
}

const webuiBind = devStartupValue("WEBUI_BIND_HOST");

// The document runs in an opaque iframe. Supply a self-contained classic
// script so the frame needs no same-origin privilege or module requests.
function officePreviewScripts(): Plugin {
  const query = "?office-script";
  return {
    name: "office-preview-scripts",
    enforce: "pre",
    async load(id) {
      if (!id.endsWith(query)) return;
      const source = id.slice(0, -query.length);
      this.addWatchFile(source);
      const result = await build({
        entryPoints: [source],
        bundle: true,
        write: false,
        minify: true,
        platform: "browser",
        format: "iife",
        target: "es2020",
        define: { "process.env.NODE_ENV": '"production"' },
      });
      return `export default ${JSON.stringify(result.outputFiles[0].text)};`;
    },
  };
}

const apiProxy: ProxyOptions = {
  target: process.env.TASI_DEV_API_URL || `http://127.0.0.1:${devStartupPort("API_PORT") || 10706}`,
  ws: true,
  rewrite: (path) => path.replace(/^\/api/, ""),
  configure(proxy) {
    proxy.on("error", (_error, _request, response) => {
      if (response instanceof ServerResponse && !response.headersSent && !response.writableEnded) {
        response.writeHead(503, { "Content-Type": "application/json", "Cache-Control": "no-store" })
          .end(JSON.stringify({ detail: "API unavailable" }));
      }
    });
  },
};

export default defineConfig({
  plugins: [officePreviewScripts(), react()],
  build: { rollupOptions: { input: ["index.html", "embed.html"] } },
  server: {
    host: typeof webuiBind === "string" && /^[a-z0-9.:-]+$/i.test(webuiBind) ? webuiBind : "127.0.0.1",
    port: Number(process.env.WEBUI_PORT || devStartupPort("WEBUI_PORT") || 5173),
    // Windows edits on a WSL drive mount may not emit inotify events.
    watch: wslWindowsMount ? { usePolling: true, interval: 300 } : undefined,
    proxy: { "/api": apiProxy },
  },
  preview: {
    host: "127.0.0.1",
    proxy: { "/api": apiProxy },
  },
});
