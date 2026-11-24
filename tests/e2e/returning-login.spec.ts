import { phoneTest } from "./private-phone-test";
import { expect, test } from "@playwright/test";
import { registerPublic, preparePublicLogin } from "./public-account";
import { clearPrivateCodeDOM } from "./phone-fixture";

test.afterEach(async ({ context }) => { await clearPrivateCodeDOM(context); });

const screenshots = process.env.FCP_SCREENSHOT_DIRECTORY || "../docs/verification/p1-008/screenshots";


for (const role of ["athlete", "coach"] as const) {
for (const complete of [true, false]) {
phoneTest(`${role} returns from a fresh browser with ${complete ? "complete" : "incomplete"} profile intact`, async ({ page, request, browser, baseURL, browserName }) => {
  test.setTimeout(60_000);
  const registeredResponse = page.waitForResponse(r => r.url().endsWith("/api/v1/auth/session/registration/verify/") && r.request().method() === "POST").catch(() => null);
  const phone = await registerPublic(page, request, role);
  const registrationResponse = await registeredResponse;
  if (!registrationResponse) throw new Error("Registration response unavailable");
  expect(registrationResponse.status()).toBe(201);
  const original = (await registrationResponse.json()).account;
  if (complete) {
    await page.getByLabel("نام نمایشی", { exact: true }).fill("سارا بازگشته");
    await page.getByRole("button", { name: "ذخیره نام" }).click();
    await expect(page).toHaveURL(new RegExp(`/${role}/dashboard$`));
  }
  const fresh = await browser.newContext({ baseURL });
  const returning = await fresh.newPage();
  try {
    await preparePublicLogin(returning, request, "0" + phone.slice(3));
    if (role === "athlete" && complete) {
      for (const width of [360, 768, 1440]) {
        await returning.setViewportSize({ width, height: 900 });
        expect(await returning.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
        // Real code is present: measure responsive state without capturing it.
      }
    }
    const verifiedResponse = returning.waitForResponse(r => r.url().endsWith("/api/v1/auth/session/login/verify/") && r.request().method() === "POST");
    await returning.getByRole("button", { name: "تأیید و ورود" }).click();
    const response = await verifiedResponse;
    expect(response.status()).toBe(200);
    const account = (await response.json()).account;
    expect(account.id).toBe(original.id);
    expect(account.role).toBe(role.toUpperCase());
    expect(account.profile_complete).toBe(complete);
    expect(account.profile.display_name).toBe(complete ? "سارا بازگشته" : "");
    await expect(returning).toHaveURL(complete ? new RegExp(`/${role}/dashboard$`) : /\/complete-profile$/);
    await expect(returning.getByTestId("own-phone")).toHaveText(phone);
    if (role === "coach") expect(account.coach_verification_status).toBe("UNVERIFIED");
    expect(await returning.evaluate(() => [Object.keys(localStorage), Object.keys(sessionStorage)])).toEqual([[], []]);
    for (const width of [360, 768, 1440]) {
      await returning.setViewportSize({ width, height: 900 });
      expect(await returning.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
      await returning.screenshot({ path: `${screenshots}/${browserName}/${role}-${complete ? "complete" : "incomplete"}-${width}.png`, fullPage: true });
    }
  } finally { await fresh.close(); }
});
}
}

phoneTest("login receives the scoped browser cookie and revokes the replaced JWT", async ({ page, request }) => {
  const registered = page.waitForResponse(r => r.url().endsWith("/api/v1/auth/session/registration/verify/") && r.request().method() === "POST").catch(() => null);
  const phone = await registerPublic(page, request, "athlete");
  const registrationResponse = await registered;
  if (!registrationResponse) throw new Error("Registration response unavailable");
  const old = (await registrationResponse.json()).access_token as string;
  // Full navigation loses memory but retains the narrow HttpOnly proof.
  await preparePublicLogin(page, request, phone);
  const sent = page.waitForRequest(r => r.url().endsWith("/api/v1/auth/session/login/verify/") && r.method() === "POST");
  await page.getByRole("button", { name: "تأیید و ورود" }).click();
  const headers = await (await sent).allHeaders();
  expect(/(?:^|;\s*)fcp_refresh=/.test(headers.cookie || "")).toBe(true);
  await expect(page).toHaveURL(/\/complete-profile$/);
  await expect(page.getByTestId("own-phone")).toHaveText(phone);
  expect((await request.get("/api/v1/me/", { headers: { Authorization: `Bearer ${old}` } })).status()).toBe(401);
});
