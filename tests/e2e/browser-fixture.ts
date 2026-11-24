import { test as base } from "@playwright/test";
import type { Browser } from "@playwright/test";
import { readFileSync } from "node:fs";
import { isAbsolute, relative, resolve } from "node:path";

// Keep the host controller (operator commands/private fixtures) while allowing
// the exact locked Linux WebKit engine to use the local-only driver bridge.
export const test = base.extend({
  browser: [async ({ browser, browserName, playwright }, use) => {
    const file = process.env.FCP_LINUX_WEBKIT_ENDPOINT_FILE;
    if (!file || browserName !== "webkit") return use(browser);
    let remote: Browser;
    try {
      const path = resolve(file);
      const within = relative(resolve("../.local/browser-tests"), path);
      if (within.startsWith("..") || isAbsolute(within)) throw new Error("Invalid local driver path");
      const { endpoint } = JSON.parse(readFileSync(path, "utf8"));
      const url = new URL(endpoint);
      if (url.protocol !== "ws:" || url.hostname !== "127.0.0.1" || url.port !== "9345" || url.username || url.password)
        throw new Error("Invalid local driver endpoint");
      remote = await playwright.webkit.connect(endpoint, { timeout: 30_000 });
    } catch {
      throw new Error("Local locked Linux WebKit connection unavailable; private endpoint omitted.");
    }
    try { await use(remote); }
    finally {
      try { await remote.close(); }
      catch { throw new Error("Local Linux WebKit cleanup did not finish; private endpoint omitted."); }
    }
  }, { scope: "worker" }],
});

export { expect } from "@playwright/test";
