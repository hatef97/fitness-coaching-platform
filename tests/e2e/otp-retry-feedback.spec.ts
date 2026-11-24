import { phoneTest } from "./private-phone-test";
import { expect } from "@playwright/test";

for (const scenario of [
  { reason: "REQUEST_QUOTA", seconds: 900, retryAt: "2026-11-24T12:15:00Z", message: "سهمیهٔ درخواست کد" },
  { reason: "RESEND_COOLDOWN", seconds: 30, retryAt: "2026-11-24T12:00:30Z", message: "برای ارسال دوبارهٔ کد" },
]) {
  phoneTest(`Persian retry feedback reflects ${scenario.reason} and server time despite browser clock skew`, async ({ page }) => {
    // Controlled negative API response; no real OTP is generated or retained.
    await page.clock.install({ time: new Date("2026-11-24T13:00:00Z") });
    await page.route("**/api/v1/auth/login/request/", route => route.fulfill({ status: 429,
      headers: { "Content-Type": "application/json", "Retry-After": String(scenario.seconds) },
      body: JSON.stringify({ code: "RATE_LIMITED", message: "generic controlled fixture", limit_reason: scenario.reason,
        retry_after_seconds: scenario.seconds, server_time: "2026-11-24T12:00:00Z", retry_at: scenario.retryAt }) }));
    await page.goto("/sign-in");
    await page.getByLabel("شمارهٔ همراه", { exact: true }).fill("09000000001");
    const button = page.getByRole("button", { name: "دریافت کد ورود", exact: true });
    await button.click();
    await expect(page.locator("#request-error")).toContainText(scenario.message);
    await expect(page.locator("#retry-details time")).toHaveAttribute("datetime", scenario.retryAt);
    await expect(page.locator("button[type=submit]")).toBeDisabled();
    await expect(page.locator("[data-demo-otp]")).toHaveCount(0);
    if (scenario.seconds > 60) {
      await page.clock.fastForward(60000);
      await expect(page.locator("button[type=submit]")).toBeDisabled();
    }
    await page.clock.fastForward(scenario.seconds * 1000);
    await expect(page.getByRole("button", { name: "دریافت کد ورود", exact: true })).toBeEnabled();
    await expect(page.locator("#retry-details")).toHaveCount(0);
  });
}

phoneTest("429 without retry metadata does not invent a sixty-second deadline", async ({ page }) => {
  await page.route("**/api/v1/auth/login/request/", route => route.fulfill({ status: 429,
    contentType: "application/json", body: JSON.stringify({ code: "RATE_LIMITED", message: "محدودیت موقت درخواست؛ زمان دقیق در دسترس نیست." }) }));
  await page.goto("/sign-in");
  await page.getByLabel("شمارهٔ همراه", { exact: true }).fill("09000000001");
  await page.getByRole("button", { name: "دریافت کد ورود", exact: true }).click();
  await expect(page.locator("#request-error")).toContainText("زمان دقیق در دسترس نیست");
  await expect(page.getByRole("button", { name: "دریافت کد ورود", exact: true })).toBeEnabled();
  await expect(page.locator("#retry-details")).toHaveCount(0);
});
