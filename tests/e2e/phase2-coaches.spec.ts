import { test, expect, type BrowserContext } from "@playwright/test";
import { readFileSync, mkdirSync } from "node:fs";
import { resolve } from "node:path";
import { randomUUID } from "node:crypto";

const screenshots = resolve("../docs/verification/p2-005/screenshots", `run-${Date.now()}-${randomUUID()}`);

const fixturePath = process.env.FCP_PHASE2_BROWSER_FIXTURE;
type Fixture = { purpose: string; environment: string; base_url: string;
  coach: { refresh: string; offering_id: string }; athlete: { refresh: string } };
const fixture: Fixture | null = fixturePath ? JSON.parse(readFileSync(fixturePath, "utf8")) : null;
if (fixture && (fixture.purpose !== "phase2-isolated-browser-synthetic" || fixture.environment !== "phase2-test" || fixture.base_url !== "http://localhost:8089"))
  throw new Error("Refusing unrecognized Phase2 browser fixture");
test.use({ baseURL: "http://localhost:8089", trace: "off", screenshot: "off" });
test.describe.configure({ mode: "serial" });
test.skip(!fixture, "Guarded isolated Phase2 browser fixture required; no acceptance inferred from a skip");
test.beforeAll(async ({ request }) => {
  await expect.poll(async () => {
    try { return (await request.get("/api/v1/coaches/")).status(); }
    catch { return 0; }
  }, { timeout: 30000, message: "Isolated backend must be ready before browser assertions" }).toBe(200);
});

async function authenticateFixture(context: BrowserContext, role: "coach" | "athlete") {
  if (!fixture) throw new Error("Fixture unavailable");
  try {
    await context.addCookies([{ name: "fcp_refresh", value: fixture[role].refresh,
      domain: "localhost", path: "/api/v1/auth/session/", httpOnly: true, secure: false, sameSite: "Strict" }]);
  } catch { throw new Error("Private fixture cookie setup failed; secret omitted"); }
}

test("guest sees real eligible coach, honest provenance and responsive Persian profile", async ({ page }) => {
  await page.goto("/coaches");
  await expect(page.getByRole("heading", { name: "همراه مناسب خود را پیدا کنید" })).toBeVisible();
  await expect(page.getByRole("heading", { name: "مربی نمایشی هم‌قدم", exact: true }).first()).toBeVisible();
  await page.goto(`/coaches/${fixture!.coach.offering_id}`);
  await expect(page.getByText("مربی مصنوعی دمو؛ بدون بررسی مدارک حرفه‌ای", { exact: true })).toBeVisible();
  await expect(page.getByText("هنوز بستهٔ قابل خریدی ارائه نشده است.")).toBeVisible();
  await page.setViewportSize({ width: 390, height: 844 });
  expect(await page.locator("html").getAttribute("dir")).toBe("rtl");
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBe(true);
  const directory = screenshots; mkdirSync(directory, { recursive: true });
  await page.screenshot({ path: resolve(directory, "public-coach-mobile.png"), fullPage: true });
});

test("coach edits owned profile through real session restoration and persisted backend", async ({ page, context }) => {
  await authenticateFixture(context, "coach");
  await page.goto("/coach/professional-profile");
  await expect(page.getByLabel("معرفی حرفه‌ای", { exact: true })).toBeVisible();
  await page.getByLabel("معرفی حرفه‌ای", { exact: true }).focus();
  await page.keyboard.press("Tab");
  await expect(page.getByLabel("مربیگری آنلاین تمرینی", { exact: true })).toBeFocused();
  await page.getByLabel("معرفی حرفه‌ای", { exact: true }).fill("معرفی مصنوعی ذخیره‌شده از مسیر واقعی مرورگر");
  await page.getByLabel("شرایط همکاری", { exact: true }).fill("شرایط نمایشی روشن برای همکاری آنلاین");
  await page.getByRole("button", { name: "ذخیرهٔ معرفی حرفه‌ای", exact: true }).click();
  await expect(page.getByRole("status").filter({ hasText: "معرفی حرفه‌ای ذخیره شد." })).toBeVisible();
  await page.reload();
  await expect(page.getByLabel("معرفی حرفه‌ای", { exact: true })).toHaveValue("معرفی مصنوعی ذخیره‌شده از مسیر واقعی مرورگر");
  const directory = screenshots; mkdirSync(directory, { recursive: true });
  await page.screenshot({ path: resolve(directory, "owned-professional-profile.png"), fullPage: true });
  await page.goto(`/coaches/${fixture!.coach.offering_id}`);
  await expect(page.getByText("معرفی مصنوعی ذخیره‌شده از مسیر واقعی مرورگر", { exact: true })).toBeVisible();
});

test("athlete receives no coach editing controls", async ({ browser }) => {
  const context = await browser.newContext();
  try {
    await authenticateFixture(context, "athlete");
    const page = await context.newPage();
    await page.goto("http://localhost:8089/coach/professional-profile");
    await expect(page.getByText("این بخش برای حساب مربی است.", { exact: true })).toBeVisible();
    await expect(page.getByLabel("معرفی حرفه‌ای", { exact: true })).toHaveCount(0);
  } finally { await context.close(); }
});

test("a retired StrictMode profile load cannot overwrite current unsaved input", async ({ page, context }) => {
  await authenticateFixture(context, "coach");
  const release = Promise.withResolvers<void>();
  let reads = 0;
  await page.route("**/api/v1/coach/professional-profile/", async route => {
    if (route.request().method() !== "GET") return route.continue();
    const current = ++reads;
    const response = await route.fetch();
    if (current === 1) {
      await release.promise;
      await route.fulfill({ response, headers: { ...response.headers(), "X-Phase2-Delayed-Test": "1" } });
    } else await route.fulfill({ response });
  });
  await page.goto("/coach/professional-profile");
  const field = page.getByLabel("معرفی حرفه‌ای", { exact: true });
  await expect(field).toBeVisible();
  await field.fill("پیش‌نویس ذخیره‌نشدهٔ فعلی");
  const received = page.waitForResponse(response => response.headers()["x-phase2-delayed-test"] === "1");
  release.resolve();
  await (await received).finished();
  await page.evaluate(() => new Promise<void>(done => requestAnimationFrame(() => requestAnimationFrame(() => done()))));
  await expect(field).toHaveValue("پیش‌نویس ذخیره‌نشدهٔ فعلی");
});

test("catalog network failure has Persian feedback and retry returns real backend data", async ({ page }) => {
  const path = "**/api/v1/coaches/";
  await page.route(path, route => route.abort("connectionfailed"));
  await page.goto("/coaches");
  await expect(page.getByText("دریافت اطلاعات انجام نشد. دوباره تلاش کنید.", { exact: true })).toBeVisible();
  await page.unroute(path);
  await page.getByRole("button", { name: "تلاش دوباره", exact: true }).click();
  await expect(page.getByRole("heading", { name: "مربی نمایشی هم‌قدم", exact: true }).first()).toBeVisible();
});
