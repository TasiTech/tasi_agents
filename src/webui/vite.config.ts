import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  build: { rollupOptions: { input: ["index.html", "embed.html"] } },
  server: {
    host: "127.0.0.1",
    port: Number(process.env.WEBUI_PORT || 5173),
    proxy: {
      "/api": {
        target: process.env.TASI_DEV_API_URL || "http://127.0.0.1:10706",
        ws: true,
        rewrite: (path) => path.replace(/^\/api/, ""),
      },
    },
  },
  preview: {
    host: "127.0.0.1",
    proxy: {
      "/api": {
        target: process.env.TASI_DEV_API_URL || "http://127.0.0.1:10706",
        ws: true,
        rewrite: (path) => path.replace(/^\/api/, ""),
      },
    },
  },
});
