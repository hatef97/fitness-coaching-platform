import { phoneTest } from "./private-phone-test";
import { expect, test } from "@playwright/test";
import { registerPublic, preparePublicLogin } from "./public-account";
import { clearPrivateCodeDOM } from "./phone-fixture";

test.afterEach(async ({ context }) => { await clearPrivateCodeDOM(context); });

for (const role of ["athlete", "coach"] as const) {
  phoneTest(`existing ${role} requests a real synthetic phone challenge through the Persian form`, async ({ page, request }) => {
    const phone = await registerPublic(page, request, role);
    await preparePublicLogin(page, request, phone);
    await expect(page.locator("html")).toHaveAttribute("dir", "rtl");
    await expect(page.getByRole("radio")).toHaveCount(0);
    await expect(page.locator('p[role="status"]')).toContainText("اگر درخواست واجد شرایط باشد");
    await expect(page.locator("[data-demo-otp]")).toBeVisible();
    expect(await page.evaluate(() => Object.keys(localStorage))).toEqual([]);
    expect(await page.evaluate(() => Object.keys(sessionStorage))).toEqual([]);
  });
}

for (const width of [360, 768, 1440]) {
  phoneTest(`login request form is Persian RTL and fits ${width}px`, async ({ page }) => {
    await page.setViewportSize({ width, height: width === 360 ? 800 : 1024 });
    await page.goto("/sign-in");
    await expect(page.getByRole("heading", { name: "ورود به حساب شما", exact: true })).toBeVisible();
    await expect(page.getByRole("button", { name: "دریافت کد ورود" })).toBeEnabled();
    await page.evaluate(() => document.fonts.ready);
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
    const directory = process.env.FCP_EVIDENCE_DIR || "../docs/verification/p1-005/screenshots/gateway";
    await page.screenshot({ path: `${directory}/login-${width}.png`, fullPage: true });
  });
}
