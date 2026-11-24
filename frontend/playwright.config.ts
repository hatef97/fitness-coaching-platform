import { defineConfig } from "@playwright/test";

export default defineConfig({
  tsconfig: "./tsconfig.json",
  testDir: "../tests/e2e",
  use: { baseURL: process.env.FCP_BASE_URL || "http://localhost:8082", trace: "off" },
  reporter: [["list"], ["json", { outputFile: process.env.PLAYWRIGHT_JSON_OUTPUT_NAME || "test-results/foundation.json" }]],
  projects: process.env.FCP_CROSS_BROWSER === "1"
    ? [{ name: "firefox", use: { browserName: "firefox" } }, { name: "webkit", use: { browserName: "webkit" } }]
    : [{ name: "chromium", use: { browserName: "chromium" } }],
});
