import { phoneTest } from "./private-phone-test";
import { expect, test, type Page } from "@playwright/test";
import { strict as assert } from "node:assert";
import { execFileSync } from "node:child_process";
import { readFileSync, mkdirSync, writeFileSync } from "node:fs";
import { resolve } from "node:path";

function freshOutsideOldSamples(): string {
  const samples = JSON.parse(readFileSync(resolve("../.local/phone-demo/synthetic-phones.json"), "utf8"));
  assert.equal(samples.purpose, "local-university-demo-synthetic-only");
  const used = execFileSync("docker", ["exec", "-e", "PGOPTIONS=-c default_transaction_read_only=on",
    "fcp-p1001-phone-demo-postgres-1", "psql", "-X", "-q", "-t", "-A", "-U", "fcp_app", "-d", "fcp_phone_demo",
    "-c", "SELECT phone FROM accounts_user WHERE phone IS NOT NULL UNION SELECT phone FROM public_auth_otpchallenge WHERE channel='PHONE_DEMO'"],
    { encoding: "utf8", timeout: 10_000, stdio: ["ignore", "pipe", "pipe"] }).split(/\r?\n/);
  // Controlled logical test inputs only; no allocation/ownership claim and no SMS.
  for (let index = 1; index <= 1000; index++) {
    const phone = "+989009" + String(index).padStart(6, "0");
    if (!used.includes(phone) && !samples.synthetic_numbers.includes(phone)) return phone;
  }
  throw new Error("No unused controlled out-of-sample demo phone available");
}

async function enterDisplayedCode(page: Page) {
  const code = (await page.locator("[data-demo-otp]").textContent())?.trim();
  assert.ok(typeof code === "string" && /^[0-9]{8}$/.test(code), "Real backend challenge required; value omitted");
  await page.getByLabel("کد تأیید", { exact: true }).fill(code);
}

for (const role of ["ATHLETE", "COACH"] as const) {
  phoneTest(`any valid out-of-sample demo number requires manual OTP for ${role} registration and login`, async ({ page }) => {
    test.setTimeout(90_000);
    const output = resolve(process.env.FCP_PHONE_SCREENSHOT_DIRECTORY || "../docs/verification/v0.1.2/screenshots");
    mkdirSync(output, { recursive: true });
    const phone = freshOutsideOldSamples();
    const title = "تست برای نسخه دمو";
    const explanation = "در نسخهٔ دمو، کد یک‌بارمصرف همین‌جا نمایش داده می‌شود. کد را خودتان وارد کنید؛ این روش مالکیت واقعی شمارهٔ همراه را تأیید نمی‌کند.";
    let verifications = 0;
    const network: { path: string; status: number }[] = [];
    page.on("request", request => { if (/\/auth\/session\/(registration|login)\/verify\/$/.test(new URL(request.url()).pathname)) verifications++; });
    page.on("response", response => {
      const path = new URL(response.url()).pathname;
      if (/\/auth\/(?:session\/)?(?:registration|login)\/(?:request|verify)\/$/.test(path)) network.push({ path, status: response.status() });
    });
    const rendered = [];
    for (const mode of ["registration", "login"] as const) {
      await page.goto(mode === "registration" ? "/register" : "/sign-in");
      await expect(page.getByText(title, { exact: true })).toBeVisible();
      await expect(page.getByText(explanation, { exact: true })).toBeVisible();
      await expect(page.locator("body")).not.toContainText("نمایش دانشگاهی");
      for (const width of [360, 768, 1440]) {
        await page.setViewportSize({ width, height: 1000 });
        await expect.poll(() => page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
        await expect(page.locator("[data-demo-otp]")).toHaveCount(0);
        await page.screenshot({ path: resolve(output, `${role.toLowerCase()}-${mode}-${width}.png`), fullPage: true });
        rendered.push({ mode, width, rtl: await page.locator("html").getAttribute("dir") });
      }
      const national = "0" + phone.slice(3);
      const input = mode === "registration" ? national.replace(/[0-9]/g, digit => "۰۱۲۳۴۵۶۷۸۹"[Number(digit)]) : phone;
      await page.getByLabel("شمارهٔ همراه", { exact: true }).fill(input);
      if (mode === "registration") await page.getByRole("radio", { name: role === "COACH" ? /مربی/ : /ورزشکار/ }).check();
      const before = verifications;
      await page.getByRole("button", { name: mode === "registration" ? "دریافت کد ثبت‌نام" : "دریافت کد ورود", exact: true }).click();
      await expect(page.locator("[data-demo-otp]")).toBeVisible();
      await expect(page.getByText(title, { exact: true })).toBeVisible();
      await expect(page.getByText(explanation, { exact: true })).toBeVisible();
      await expect(page.getByLabel("کد تأیید", { exact: true })).toHaveValue("");
      assert.equal(verifications, before, "Issuing a challenge must not auto-submit verification");
      assert.equal(await page.evaluate(async () => (await fetch("/api/v1/me/", { cache: "no-store", credentials: "same-origin" })).status), 401);
      const confirm = page.getByRole("button", { name: mode === "registration" ? "تأیید و ساخت حساب" : "تأیید و ورود", exact: true });
      await confirm.click(); // Native required-input validation must not authenticate.
      assert.equal(await page.getByLabel("کد تأیید", { exact: true }).evaluate(input => (input as HTMLInputElement).validity.valueMissing), true);
      assert.equal(verifications, before);
      // Numeric reflow checks only; never screenshot a page displaying the code.
      for (const width of [360, 768, 1440]) {
        await page.setViewportSize({ width, height: 1000 });
        await expect.poll(() => page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
      }
      await enterDisplayedCode(page); // Explicit human-equivalent entry; app itself never autofills.
      await confirm.click();
      await expect(page).toHaveURL(mode === "registration" ? /\/complete-profile$/ : new RegExp(`/${role.toLowerCase()}/dashboard$`));
      await expect(page.locator("[data-demo-otp]")).toHaveCount(0);
      assert.equal(verifications, before + 1);
      if (mode === "registration") {
        await page.getByLabel("نام نمایشی", { exact: true }).fill(role === "COACH" ? "مربی تست دمو" : "ورزشکار تست دمو");
        await page.getByRole("button", { name: "ذخیره نام", exact: true }).click();
        await expect(page).toHaveURL(new RegExp(`/${role.toLowerCase()}/dashboard$`));
      }
      await expect(page.getByTestId("own-phone")).toHaveText(phone);
      await expect(page.getByText("تأیید نشده؛ فقط تست نسخهٔ دمو", { exact: true })).toBeVisible();
      await page.screenshot({ path: resolve(output, `${role.toLowerCase()}-${mode}-verified.png`), fullPage: true });
      await page.getByRole("button", { name: "خروج", exact: true }).click();
      await expect(page).toHaveURL(/\/sign-in$/);
    }
    writeFileSync(resolve(output, `${role.toLowerCase()}-observations.json`), JSON.stringify({ role,
      outsideFormerSampleSet: true, actualBackendOtpEnteredForBothFlows: true, otpInputInitiallyEmpty: true,
      noVerificationBeforeEntry: true, anonymousUntilVerified: true, phoneOwnershipVerified: false,
      syntheticTestDataOnly: true, network, rendered, observedUTC: new Date().toISOString() }, null, 2));
  });
}
