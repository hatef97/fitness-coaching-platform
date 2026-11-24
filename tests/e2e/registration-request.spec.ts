import { phoneTest } from "./private-phone-test";
import { expect, test } from "@playwright/test";
import { preparePublicRegistration } from "./public-account";
import { clearPrivateCodeDOM } from "./phone-fixture";

test.afterEach(async ({ context }) => { await clearPrivateCodeDOM(context); });

for (const role of ["athlete", "coach"] as const) {
phoneTest(`registration request displays a real synthetic challenge for ${role} before account creation`, async ({ page }) => {
  await preparePublicRegistration(page, role);
  await expect(page.locator("html")).toHaveAttribute("dir", "rtl");
  await expect(page.locator('p[role="status"]')).toContainText("اگر درخواست واجد شرایط باشد");
  await expect(page.locator("[data-demo-otp]")).toBeVisible();
  await expect(page).toHaveURL(/\/register$/);
  await expect(page.getByTestId("own-phone")).toHaveCount(0);
  expect(await page.evaluate(() => Object.keys(localStorage))).toEqual([]);
  expect(await page.evaluate(() => Object.keys(sessionStorage))).toEqual([]);
});
}

for (const size of [{ width: 360, height: 800 }, { width: 768, height: 1024 }, { width: 1440, height: 900 }]) {
  phoneTest(`registration form fits ${size.width}px with real Persian RTL controls`, async ({ page }) => {
    await page.setViewportSize(size);
    await page.goto("/register");
    await expect(page.getByRole("heading", { name: "حساب خودتان را بسازید", exact: true })).toBeVisible();
    await expect(page.getByRole("button", { name: "دریافت کد ثبت‌نام" })).toBeEnabled();
    await page.evaluate(() => document.fonts.ready);
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
    const directory = process.env.FCP_EVIDENCE_DIR || "../docs/verification/p1-004/screenshots/test";
    await page.screenshot({ path: `${directory}/registration-${size.width}.png`, fullPage: true });
  });
}

phoneTest("phone format feedback is Persian and leaves the request form usable", async ({ page }) => {
  await page.goto("/register");
  await page.getByLabel("شمارهٔ همراه", { exact: true }).fill("0912 3456789");
  await page.getByRole("button", { name: "دریافت کد ثبت‌نام" }).click();
  await expect(page.locator("#request-error")).toContainText("شماره");
  await expect(page.getByRole("button", { name: "دریافت کد ثبت‌نام" })).toBeEnabled();
});

phoneTest("local Swagger loads its actual schema and assets through the shared origin", async ({ page }) => {
  const failures: string[] = [];
  page.on("requestfailed", request => failures.push(new URL(request.url()).pathname));
  await page.goto("/api/docs/");
  await expect(page.locator(".swagger-ui .info .title")).toContainText("Fitness Coaching Platform");
  await expect(page.getByText("/api/v1/auth/registration/request/", { exact: true })).toBeVisible();
  expect(failures).toEqual([]);
});
