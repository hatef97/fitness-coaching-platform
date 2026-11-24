import { phoneTest } from "./private-phone-test";
import { expect, test, type Page } from "@playwright/test";
import { strict as assert } from "node:assert";
import { execFileSync } from "node:child_process";
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { resolve } from "node:path";

function freshSyntheticPhone(): string {
  const manifest = JSON.parse(readFileSync(resolve("../.local/phone-demo/synthetic-phones.json"), "utf8"));
  assert.equal(manifest.purpose, "local-university-demo-synthetic-only");
  const used = execFileSync("docker", ["exec", "-e", "PGOPTIONS=-c default_transaction_read_only=on",
    "fcp-p1001-phone-demo-postgres-1", "psql", "-X", "-q", "-t", "-A", "-U", "fcp_app", "-d", "fcp_phone_demo",
    "-c", "SELECT phone FROM accounts_user WHERE identity_kind='PHONE_DEMO'"],
    { encoding: "utf8", stdio: ["ignore", "pipe", "pipe"] }).split(/\r?\n/).map(value => value.trim());
  const phone = manifest.synthetic_numbers.find((value: unknown) => typeof value === "string" && /^\+989[0-9]{9}$/.test(value) && !used.includes(value));
  assert.equal(typeof phone, "string", "A new explicitly allowlisted synthetic identity is required");
  return phone;
}

async function enterRealDemoCode(page: Page, action: string) {
  // Never pass the original Playwright error to a reporter: its action log can
  // include an input value. No screenshot/trace/video is taken while code shows.
  try {
    const raw = (await page.locator("[data-demo-otp]").textContent())?.trim();
    const valid = typeof raw === "string" && /^[0-9]{8}$/.test(raw);
    if (!valid) throw new Error("Missing real synthetic challenge");
    await page.getByLabel("کد تأیید", { exact: true }).fill(raw);
    await page.getByRole("button", { name: action, exact: true }).click();
  } catch {
    throw new Error("Private demo verification action failed; code omitted");
  }
}

for (const role of ["ATHLETE", "COACH"] as const) {
  phoneTest(`real phone demo ${role} registration, polished account, reload, logout and returning login`, async ({ browser }) => {
    test.setTimeout(120_000);
    assert.equal(process.env.FCP_PHONE_DEMO_E2E, "1");
    assert.equal(process.env.PLAYWRIGHT_NO_COPY_PROMPT, "1");
    const origin = process.env.FCP_BASE_URL || "http://localhost:8087";
    const parsed = new URL(origin);
    assert.ok(["localhost", "127.0.0.1"].includes(parsed.hostname) && parsed.port === "8087");
    const run = process.env.FCP_PHONE_SCREENSHOT_DIRECTORY || `../docs/verification/cp1-01/registration/screenshots/${new Date().toISOString().replace(/[:.]/g, "-")}`;
    const output = resolve(run, role.toLowerCase());
    mkdirSync(output, { recursive: true });
    const context = await browser.newContext({ baseURL: origin, viewport: { width: 1440, height: 1000 } });
    const page = await context.newPage();
    const network: { method: string; path: string; status: number }[] = [];
    page.on("response", response => {
      const path = new URL(response.url()).pathname;
      if (path.startsWith("/api/")) network.push({ method: response.request().method(), path, status: response.status() });
    });
    let stage = "new synthetic fixture";
    try {
      const phone = freshSyntheticPhone();
      stage = "phone registration form";
      await page.goto("/register");
      await expect(page.locator("html")).toHaveAttribute("dir", "rtl");
      await expect(page.locator("html")).toHaveAttribute("lang", "fa");
      const phoneField = page.getByLabel("شمارهٔ همراه", { exact: true });
      await expect(phoneField).toBeEnabled();
      await expect(phoneField).toHaveAttribute("autocomplete", "tel");
      await expect(page.locator('input[autocomplete="email"]')).toHaveCount(0);
      await phoneField.fill("0" + phone.slice(3));
      await page.getByRole("radio", { name: role === "ATHLETE" ? /ورزشکار/ : /مربی/ }).check();
      await page.getByRole("button", { name: "دریافت کد ثبت‌نام", exact: true }).click();
      stage = "actual transient demo code";
      await expect(page.locator("[data-demo-otp]")).toBeVisible();
      await enterRealDemoCode(page, "تأیید و ساخت حساب");
      stage = "persisted profile completion";
      await expect(page).toHaveURL(/\/complete-profile$/);
      await expect(page.locator("[data-demo-otp]")).toHaveCount(0);
      await page.screenshot({ path: resolve(output, "profile-completion.png"), fullPage: true });
      const name = role === "ATHLETE" ? "سارا هم‌قدم" : "مربی نمایشی هم‌قدم";
      await page.getByLabel("نام نمایشی", { exact: true }).fill(name);
      await page.getByRole("button", { name: "ذخیره نام", exact: true }).click();
      await expect(page).toHaveURL(new RegExp(`/${role.toLowerCase()}/dashboard$`));
      await expect(page.getByTestId("own-phone")).toHaveText(phone);
      await expect(page.getByTestId("own-name")).toHaveText(name);
      await expect(page.getByText("تأیید نشده؛ نمایش دانشگاهی", { exact: true })).toBeVisible();
      stage = "responsive actual account screenshots";
      const layouts = [];
      for (const width of [360, 768, 1440]) {
        await page.setViewportSize({ width, height: width === 360 ? 820 : 1000 });
        await expect.poll(() => page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
        await expect(page.locator("[data-demo-otp]")).toHaveCount(0);
        await page.screenshot({ path: resolve(output, `dashboard-${width}.png`), fullPage: true });
        layouts.push({ width, noHorizontalOverflow: true });
      }
      stage = "owned profile edit and restoration";
      await page.getByRole("link", { name: "ویرایش پروفایل", exact: true }).click();
      const updated = name + " ویرایش‌شده";
      await page.getByLabel("نام نمایشی", { exact: true }).fill(updated);
      await page.getByRole("button", { name: "ذخیره نام", exact: true }).click();
      await expect(page.getByTestId("own-name")).toHaveText(updated);
      await page.reload();
      await expect(page.getByTestId("own-name")).toHaveText(updated);
      await page.screenshot({ path: resolve(output, "persisted-profile.png"), fullPage: true });
      const persistent = await page.evaluate(async () => ({ local: localStorage.length, session: sessionStorage.length,
        indexed: typeof indexedDB.databases === "function" ? (await indexedDB.databases()).length : 0 }));
      assert.deepEqual(persistent, { local: 0, session: 0, indexed: 0 });
      const cookieMetadata = (await context.cookies()).map(({ name, path, httpOnly, sameSite, secure }) => ({ name, path, httpOnly, sameSite, secure }));
      const refreshCookie = cookieMetadata.find(cookie => cookie.name === "fcp_refresh");
      assert.ok(refreshCookie?.httpOnly && refreshCookie.sameSite === "Strict" && refreshCookie.path === "/api/v1/auth/session/");
      stage = "logout and returning real phone login";
      await page.getByRole("button", { name: "خروج", exact: true }).click();
      await expect(page).toHaveURL(/\/sign-in$/);
      await page.getByLabel("شمارهٔ همراه", { exact: true }).fill(phone);
      await page.getByRole("button", { name: "دریافت کد ورود", exact: true }).click();
      await expect(page.locator("[data-demo-otp]")).toBeVisible();
      await enterRealDemoCode(page, "تأیید و ورود");
      await expect(page).toHaveURL(new RegExp(`/${role.toLowerCase()}/dashboard$`));
      await expect(page.getByTestId("own-name")).toHaveText(updated);
      await expect(page.locator("[data-demo-otp]")).toHaveCount(0);
      await page.screenshot({ path: resolve(output, "returning-dashboard.png"), fullPage: true });
      await page.getByRole("button", { name: "خروج", exact: true }).click();
      await expect(page).toHaveURL(/\/sign-in$/);
      writeFileSync(resolve(output, "observations.json"), JSON.stringify({ role, canonicalSyntheticPhone: phone,
        actualDemoChallengeValidated: true, phoneOwnershipVerified: false, layouts,
        persistentStorage: persistent, cookieMetadata, network, observedUTC: new Date().toISOString() }, null, 2));
    } catch {
      await page.locator("[data-private-otp]").evaluateAll(nodes => nodes.forEach(node => node.remove())).catch(() => {});
      throw new Error(`Phone demo ${role} failed at safe stage: ${stage}; private values omitted`);
    } finally {
      await page.goto("about:blank").catch(() => {});
      await context.close().catch(() => {});
    }
  });
}
