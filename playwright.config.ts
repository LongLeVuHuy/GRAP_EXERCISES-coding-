import { tmpdir } from "node:os";
import { defineConfig } from "@playwright/test";
export default defineConfig({
  testDir: "./tests",
  workers: 1,
  timeout: 90000,
  expect: { timeout: 10000 },
  use: {
    baseURL: "http://127.0.0.1:8791",
    channel: "chrome",
    viewport: { width: 1366, height: 768 },
    permissions: ["clipboard-read", "clipboard-write"],
    screenshot: "only-on-failure",
  },
  webServer: {
    command:
      ".venv\\Scripts\\python.exe -m uvicorn backend.api:app --port 8791",
    env: { GJ_DB: tmpdir() + "/gj-qa-" + Date.now() + ".db" },
    url: "http://127.0.0.1:8791/api/problems",
  },
});
