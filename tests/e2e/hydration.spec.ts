import { expect, test } from "@playwright/test";

for (const scenario of [
  { path: "/", button: "آماده‌سازی مرورگر" },
  { path: "/register", button: "دریافت کد ثبت‌نام" },
  { path: "/sign-in", button: "دریافت کد ورود" },
]) {
  test(`${scenario.path} keeps its action unavailable until delayed JavaScript can handle it`, async ({ page }) => {
    let release = () => {};
    const scriptsReady = new Promise<void>(resolve => { release = resolve; });
    await page.route("**/_next/static/**", async route => {
      if (new URL(route.request().url()).pathname.endsWith(".js")) await scriptsReady;
      await route.continue();
    });
    try {
      await page.goto(scenario.path, { waitUntil: "commit" });
      const action = page.getByRole("button", { name: scenario.button });
      await expect(action).toBeVisible();
      await expect(action).toBeDisabled();
      release();
      await expect(action).toBeEnabled();
    } finally { release(); }
  });
}
