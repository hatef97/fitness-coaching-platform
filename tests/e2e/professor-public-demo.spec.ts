import { phoneTest } from "./private-phone-test";
import { expect, test } from "./browser-fixture";
import { strict as assert } from "node:assert";
import { mkdirSync, writeFileSync } from "node:fs";
import { resolve } from "node:path";
import { registerPublic, loginPublic } from "./public-account";

for (const role of ["athlete", "coach"] as const) {
  phoneTest(`professor demonstration preserves the real ${role} account through completion, edit, reload and login/logout`, async ({ page, request, browser, baseURL }, testInfo) => {
    test.setTimeout(90_000);
    assert.equal(process.env.FCP_PHONE_DEMO_E2E, "1");
    assert.equal(baseURL, "http://localhost:8087");
    assert.equal(process.env.PLAYWRIGHT_NO_COPY_PROMPT, "1");
    const privateDirectory = resolve("../.local/phone-demo/admin-output");
    const screenshots = resolve(process.env.FCP_SCREENSHOT_DIRECTORY || "../docs/verification/p1-017/screenshots/professor-public", testInfo.project.name);
    mkdirSync(screenshots, { recursive: true });
    let stage = "real synthetic phone registration and transient demo code";
    const other = await browser.newContext({ baseURL });
    const returning = await other.newPage();
    try {
      const authenticated = page.waitForResponse(r => r.url().endsWith("/api/v1/auth/session/registration/verify/"));
      const phone = await registerPublic(page, request, role);
      const first = await authenticated;
      assert.equal(first.status(), 201);
      const original = await first.json();
      const displayName = role === "athlete" ? "سارا ورزشکار نمایشی" : "مربی نمونهٔ نمایشی";
      stage = "owned completion and correct dashboard";
      await page.getByLabel("نام نمایشی", { exact: true }).fill(displayName);
      await page.getByRole("button", { name: "ذخیره نام", exact: true }).click();
      await expect(page).toHaveURL(new RegExp(`/${role}/dashboard$`));
      await expect(page.getByTestId("own-phone")).toHaveText(phone);
      if (role === "coach") await expect(page.getByText("صلاحیت مربی هنوز تأیید نشده است.")).toBeVisible();
      for (const width of [360, 768, 1440]) {
        await page.setViewportSize({ width, height: width === 360 ? 800 : 1024 });
        await expect.poll(() => page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
        await page.screenshot({ path: resolve(screenshots, `${role}-dashboard-${width}.png`), fullPage: true });
      }
      stage = "persisted profile edit and restoration";
      await page.getByRole("link", { name: "ویرایش پروفایل", exact: true }).click();
      const editedName = displayName + " ویرایش‌شده";
      await page.getByLabel("نام نمایشی", { exact: true }).fill(editedName);
      await page.getByRole("button", { name: "ذخیره نام", exact: true }).click();
      await expect(page.getByTestId("own-name")).toHaveText(editedName);
      await page.reload();
      await expect(page.getByTestId("own-name")).toHaveText(editedName);
      assert.deepEqual(await page.evaluate(() => [Object.keys(localStorage), Object.keys(sessionStorage)]), [[], []]);
      const cookie = (await page.context().cookies()).find(c => c.name === "fcp_refresh");
      assert.ok(cookie?.httpOnly && cookie.sameSite === "Strict" && cookie.path === "/api/v1/auth/session/");
      await page.screenshot({ path: resolve(screenshots, `${role}-persisted-profile.png`), fullPage: true });
      stage = "independent returning phone login";
      await loginPublic(returning, request, phone);
      await expect(returning.getByTestId("own-name")).toHaveText(editedName);
      await expect(returning).toHaveURL(new RegExp(`/${role}/dashboard$`));
      stage = "current-session logout and independent session isolation";
      await page.getByRole("button", { name: "خروج", exact: true }).click();
      await expect(page).toHaveURL(/\/sign-in$/);
      assert.equal((await request.get("/api/v1/me/", { headers: { Authorization: `Bearer ${original.access_token}` } })).status(), 401);
      await returning.reload();
      await expect(returning.getByTestId("own-phone")).toHaveText(phone);
      await returning.getByRole("button", { name: "خروج", exact: true }).click();
      await expect(returning).toHaveURL(/\/sign-in$/);
      await page.screenshot({ path: resolve(screenshots, `${role}-signed-out.png`), fullPage: true });
      writeFileSync(resolve(privateDirectory, `${role}-${crypto.randomUUID()}-public-demo.json`), JSON.stringify({
        purpose: "Allowlisted local synthetic phone demonstration; not proof of phone ownership",
        phone, role: role.toUpperCase(), display_name: editedName, verification_method: "DEMO_OTP", phone_verified: false,
      }), { flag: "wx", mode: 0o600 });
    } catch {
      throw new Error(`Professor public ${role} demonstration failed at safe stage: ${stage}`);
    } finally {
      await page.goto("about:blank");
      await returning.goto("about:blank");
      await other.close();
    }
  });
}
