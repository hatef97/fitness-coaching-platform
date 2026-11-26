import { test, expect, type BrowserContext } from "@playwright/test";
import { readFileSync, mkdirSync } from "node:fs";
import { resolve } from "node:path";
import { randomUUID } from "node:crypto";

type Fixture = { purpose: string; environment: string; base_url: string; package_coach: { refresh: string; offering_id: string } };
const fixturePath = process.env.FCP_PHASE2_BROWSER_FIXTURE;
const fixture: Fixture | null = fixturePath ? JSON.parse(readFileSync(fixturePath, "utf8")) : null;
if (fixture && (fixture.purpose !== "phase2-isolated-browser-synthetic" || fixture.environment !== "phase2-test" || fixture.base_url !== "http://localhost:8089" || !fixture.package_coach))
  throw new Error("Guarded dedicated package fixture required");
test.use({ baseURL: "http://localhost:8089", trace: "off", screenshot: "off" });
test.describe.configure({ mode: "serial" });
test.skip(!fixture, "No isolated package fixture; no acceptance inferred from skip");
const title = `بستهٔ تمرین نمایشی ${Date.now()}`;
const screenshots = resolve("../docs/verification/p2-006/screenshots", `run-${Date.now()}-${randomUUID()}`);

async function authenticate(context: BrowserContext) {
  if (!fixture) throw new Error("Fixture unavailable");
  try { await context.addCookies([{ name: "fcp_refresh", value: fixture.package_coach.refresh, domain: "localhost",
    path: "/api/v1/auth/session/", httpOnly: true, secure: false, sameSite: "Strict" }]); }
  catch { throw new Error("Private session fixture setup failed; secret omitted"); }
}

test.beforeAll(async ({ request }) => {
  await expect.poll(async () => {
    try { return (await request.get(`/api/v1/coaches/${fixture!.package_coach.offering_id}/packages/`)).status(); }
    catch { return 0; }
  }, { timeout: 30000 }).toBe(200);
});

test("coach creates and edits exact-price package and public profile uses persisted terms", async ({ page, context }) => {
  await authenticate(context);
  await page.goto("/coach/packages");
  await expect(page.getByLabel("نام بسته", { exact: true })).toBeVisible();
  await page.getByLabel("نام بسته", { exact: true }).fill(title);
  await page.getByLabel("توضیح بسته", { exact: true }).fill("شرایط مصنوعی و روشن برای نمایش دانشگاهی");
  await page.getByLabel("قیمت (تومان، عدد صحیح)", { exact: true }).fill("۱۰۰۰۰۰");
  await page.getByLabel("برای درخواست‌های جدید در دسترس باشد", { exact: true }).check();
  await page.getByRole("button", { name: "ذخیرهٔ بسته", exact: true }).click();
  await expect(page.getByText("بسته ذخیره شد.", { exact: true })).toBeVisible();
  await expect(page.getByRole("heading", { name: title, exact: true })).toBeVisible();
  await page.getByRole("button", { name: `ویرایش بستهٔ ${title}`, exact: true }).click();
  await page.getByLabel("تعداد اصلاح وعده‌داده‌شده", { exact: true }).fill("2");
  await page.getByRole("button", { name: "ذخیرهٔ بسته", exact: true }).click();
  await expect(page.getByText("بسته ذخیره شد.", { exact: true })).toBeVisible();
  // Saving again tests that the editor has adopted the newly committed revision.
  await page.getByLabel("تعداد اصلاح وعده‌داده‌شده", { exact: true }).fill("3");
  await page.getByRole("button", { name: "ذخیرهٔ بسته", exact: true }).click();
  await expect(page.getByText("بسته ذخیره شد.", { exact: true })).toBeVisible();
  await page.goto(`/coaches/${fixture!.package_coach.offering_id}`);
  const card = page.getByRole("article", { name: title, exact: true });
  await expect(card).toBeVisible();
  await expect(card.getByText("۱۰۰٬۰۰۰ تومان", { exact: true })).toBeVisible();
  await expect(card.getByText("تعداد اصلاح وعده‌داده‌شده: ۳", { exact: true })).toBeVisible();
  mkdirSync(screenshots, { recursive: true });
  await page.screenshot({ path: resolve(screenshots, "real-public-package.png"), fullPage: true });
});

test("a failed package list is unavailable rather than empty and retry preserves the draft", async ({ page, context }) => {
  await authenticate(context);
  const pattern = "**/api/v1/coach/packages/";
  await page.route(pattern, route => route.request().method() === "GET" ? route.abort("connectionfailed") : route.continue());
  await page.goto("/coach/packages");
  await expect(page.getByRole("alert").filter({ hasText: "دریافت بسته‌ها" })).toBeVisible();
  await expect(page.getByText("هنوز بسته‌ای ثبت نکرده‌اید.", { exact: true })).toHaveCount(0);
  await page.getByLabel("نام بسته", { exact: true }).fill("پیش‌نویس ذخیره‌نشده حفظ شود");
  await page.unroute(pattern);
  const reloaded = page.waitForResponse(response => response.url().endsWith("/api/v1/coach/packages/") && response.request().method() === "GET");
  await page.getByRole("button", { name: "دریافت دوبارهٔ بسته‌ها", exact: true }).click();
  expect((await reloaded).status()).toBe(200);
  await expect(page.getByText("در حال دریافت بسته‌ها…", { exact: true })).toHaveCount(0);
  await expect(page.getByLabel("نام بسته", { exact: true })).toHaveValue("پیش‌نویس ذخیره‌نشده حفظ شود");
  await expect(page.getByRole("alert").filter({ hasText: "دریافت بسته‌ها" })).toHaveCount(0);
});
