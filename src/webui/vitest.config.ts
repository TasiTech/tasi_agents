import { defineConfig } from "vitest/config";

export default defineConfig({
  test: {
    environment: "node",
    include: ["test/**/*.test.ts", "../../test/ts_unit_generated/**/*.test.ts", "../../test/webui_api_security.test.ts", "../../test/webui_runtime.test.ts", "../../test/webui_reply_timeline.test.ts"],
    passWithNoTests: true,
  },
});
