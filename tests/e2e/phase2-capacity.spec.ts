import { test, expect } from "@playwright/test";
import { readFileSync, mkdirSync } from "node:fs";
import { resolve } from "node:path";
import { randomUUID } from "node:crypto";

type Fixture = { purpose: string; environment: string; base_url: string; package_coach: { refresh: string } };
const location = process.env.FCP_PHASE2_BROWSER_FIXTURE;
const fixture: Fixture | null = location ? JSON.parse(readFileSync(location, "utf8")) : null;
if (fixture && (fixture.purpose !== "phase2-isolated-browser-synthetic" || fixture.environment !== "phase2-test" || fixture.base_url !== "http://localhost:8089"))
  throw new Error("Isolated synthetic fixture required");
test.use({ baseURL: "http://localhost:8089", trace: "off", screenshot: "off" });
test.skip(!fixture, "No private isolated fixture; no acceptance inferred from skip");
test.beforeAll(async ({ request }) => {
  await expect.poll(async () => {
    try { return (await request.get("/api/v1/coaches/")).status(); }
    catch { return 0; }
  }, { timeout: 30000 }).toBe(200);
});

test("coach edits shared capacity using real backend and current revision", async ({ page, context }) => {
  try { await context.addCookies([{ name: "fcp_refresh", value: fixture!.package_coach.refresh, domain: "localhost",
    path: "/api/v1/auth/session/", httpOnly: true, secure: false, sameSite: "Strict" }]); }
  catch { throw new Error("Private session setup failed; credentials omitted"); }
  await page.goto("/coach/capacity");
  await expect(page.getByLabel("ظرفیت کل همکاری", { exact: true })).toBeVisible();
  await page.getByLabel("ظرفیت کل همکاری", { exact: true }).fill("۳");
  await page.getByRole("button", { name: "ذخیرهٔ ظرفیت", exact: true }).click();
  await expect(page.getByText("ظرفیت ذخیره شد.", { exact: true })).toBeVisible();
  await page.getByLabel("ظرفیت کل همکاری", { exact: true }).fill("4");
  await page.getByRole("button", { name: "ذخیرهٔ ظرفیت", exact: true }).click();
  await expect(page.getByText("ظرفیت ذخیره شد.", { exact: true })).toBeVisible();
  await page.reload();
  await expect(page.getByLabel("ظرفیت کل همکاری", { exact: true })).toHaveValue("4");
  await expect(page.getByText("ظرفیت رزروشده و فعال: ۰", { exact: true })).toBeVisible();
  const folder = resolve("../docs/verification/p2-007/screenshots", `run-${Date.now()}-${randomUUID()}`);
  mkdirSync(folder, { recursive: true });
  await page.screenshot({ path: resolve(folder, "real-owned-capacity.png"), fullPage: true });
});
