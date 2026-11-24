import { expect, test } from "@playwright/test";
import { mkdirSync } from "node:fs";
import { resolve } from "node:path";

test("professor public and Admin entry surfaces retain Persian RTL, readable identifiers and safe validation", async ({ page }) => {
  test.setTimeout(60_000);
  expect(process.env.FCP_BASE_URL).toBe("http://localhost:8086");
  const screenshots = resolve(process.env.FCP_SCREENSHOT_DIRECTORY || "../docs/verification/p1-017/screenshots/surface-review");
  mkdirSync(screenshots, { recursive: true });
  for (const path of ["/", "/register", "/sign-in"]) {
    await page.goto(path);
    await expect(page.locator("html")).toHaveAttribute("lang", "fa");
    await expect(page.locator("html")).toHaveAttribute("dir", "rtl");
    for (const width of [360, 768, 1440]) {
      await page.setViewportSize({ width, height: width === 360 ? 800 : 1024 });
      await expect.poll(() => page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
      await page.screenshot({ path: resolve(screenshots, `${path.replaceAll("/", "") || "entry"}-${width}.png`), fullPage: true });
    }
    if (path !== "/") {
      await expect(page.getByLabel("ایمیل", { exact: true })).toHaveAttribute("dir", "ltr");
      await page.getByLabel("ایمیل", { exact: true }).fill("invalid-address");
      await page.getByRole("button", { name: path === "/register" ? "دریافت کد ثبت‌نام" : "دریافت کد ورود", exact: true }).click();
      await expect(page.locator("#request-error")).toContainText("ایمیل");
      await page.screenshot({ path: resolve(screenshots, `${path.slice(1)}-persian-validation.png`), fullPage: true });
    }
  }
  await page.goto("/sign-in");
  await expect(page.getByRole("complementary", { name: "راهنمای دسترسی به ایمیل", exact: true })).toContainText("بازیابی");
  await page.goto("/admin/login/");
  await expect(page.locator("html")).toHaveAttribute("lang", "fa");
  await expect(page.locator("html")).toHaveAttribute("dir", "rtl");
  await page.screenshot({ path: resolve(screenshots, "administrator-login-empty.png"), fullPage: true });
});
