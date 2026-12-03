// Operator-only academic fixture entry, never a public authentication endpoint.
// The separate phone-demo demonstrates real entered-OTP authentication. This
// existing isolated Phase2 fixture contains synthetic legacy-email sessions.
import { lstat, readFile, realpath } from "node:fs/promises";
import { createRequire } from "node:module";
import { resolve } from "node:path";
import { fileURLToPath } from "node:url";

const root = fileURLToPath(new URL("..", import.meta.url));
const origin = "http://localhost:8089";

async function main() {
  const options = { role: "guest", fixture: null, check: false };
  const args = process.argv.slice(2);
  while (args.length) {
    const name = args.shift();
    if (name === "--check") options.check = true;
    else if (name === "--role" || name === "--fixture") {
      const value = args.shift();
      if (!value || value.startsWith("--")) throw new Error();
      options[name.slice(2)] = value;
    } else throw new Error();
  }
  if (!["guest", "athlete", "coach"].includes(options.role)) throw new Error();
  if (options.fixture !== null && !/^fixture-[0-9a-f]{32}\.json$/.test(options.fixture)) throw new Error();
  let refresh = null;
  if (options.role !== "guest") {
    if (!options.fixture) throw new Error();
    let current = root;
    for (const segment of [".local", "phase2-test", "browser", options.fixture]) {
      current = resolve(current, segment);
      const info = await lstat(current);
      if (info.isSymbolicLink() || (!info.isDirectory() && !info.isFile())) throw new Error();
    }
    const info = await lstat(current);
    if (!info.isFile() || info.size > 65536 || await realpath(current) !== current) throw new Error();
    const fixture = JSON.parse(await readFile(current, "utf8"));
    if (fixture.purpose !== "phase2-isolated-browser-synthetic" || fixture.environment !== "phase2-test" ||
        fixture.base_url !== origin) throw new Error();
    const record = fixture[options.role === "athlete" ? "request_athlete" : "request_coach"];
    if (!record || typeof record.refresh !== "string" || !/^[A-Za-z0-9_.-]{30,512}$/.test(record.refresh)) throw new Error();
    refresh = record.refresh;
  }
  const { chromium } = createRequire(new URL("../frontend/package.json", import.meta.url))("@playwright/test");
  const browser = await chromium.launch({ headless: options.check });
  try {
    const context = await browser.newContext({ baseURL: origin, viewport: { width: 1440, height: 1000 } });
    if (refresh) await context.addCookies([{ name: "fcp_refresh", value: refresh, domain: "localhost",
      path: "/api/v1/auth/session/", httpOnly: true, secure: false, sameSite: "Strict" }]);
    const page = await context.newPage();
    const path = options.role === "guest" ? "/coaches" : `/${options.role}/dashboard`;
    await page.goto(path);
    await page.locator(options.role === "guest" ? "h1" : '[data-testid="own-role"]').waitFor({ timeout: 20000 });
    if (new URL(page.url()).pathname !== path) throw new Error();
    console.log(JSON.stringify({ purpose: "isolated-synthetic-academic-fixture", role: options.role, path,
      backend_session_restored: Boolean(refresh), phone_authentication_demonstrated: false }));
    if (!options.check) {
      console.log("Academic browser is open. Close it to end this operator tool; use the app to log out.");
      await new Promise(resolveClosed => browser.once("disconnected", resolveClosed));
    }
  } finally { if (browser.isConnected()) await browser.close(); }
}

main().catch(() => {
  console.error("DEMO_ENTRY_REFUSED: verify the named local profile, private fixture and browser installation; private diagnostics omitted.");
  process.exitCode = 1;
});
