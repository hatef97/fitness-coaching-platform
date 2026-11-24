import { phoneTest } from "./private-phone-test";
import { expect, test } from "@playwright/test";
import { preparePublicRegistration } from "./public-account";

for (const role of ["athlete", "coach"] as const) {
  phoneTest(`register ${role} through real synthetic phone OTP and reach restricted own account`, async ({ page, request }) => {
    try {
    let csrfCalls = 0;
    await page.route("**/api/v1/auth/csrf/", async route => {
      csrfCalls++;
      // The third bootstrap would be after committed authentication. A failure
      // there must not turn a consumed OTP into a reported verification failure.
      if (csrfCalls >= 3) await route.abort("failed");
      else await route.continue();
    });
    const phone = await preparePublicRegistration(page, role === "athlete" ? "athlete" : "coach");
    const code = await page.getByLabel("کد تأیید", { exact: true }).inputValue();
    await page.getByLabel("کد تأیید", { exact: true }).fill(code.replace(/[0-9]/g, (digit: string) => "۰۱۲۳۴۵۶۷۸۹"[Number(digit)]));
    const verification = page.waitForResponse(response => response.url().endsWith("/api/v1/auth/session/registration/verify/") && response.request().method() === "POST");
    await page.getByRole("button", { name: "تأیید و ساخت حساب" }).click();
    expect((await verification).status()).toBe(201);
    await expect(page).toHaveURL(/\/complete-profile$/);
    await expect(page.getByRole("heading", { name: "تکمیل حساب" })).toBeVisible();
    await expect(page.getByTestId("own-phone")).toHaveText(phone);
    await expect(page.getByTestId("own-role")).toHaveText(role === "athlete" ? "ورزشکار" : "مربی");
    await expect(page.getByText("حساب شما هنوز تکمیل نشده است.")).toBeVisible();
    if (role === "coach") await expect(page.getByText("صلاحیت مربی هنوز تأیید نشده است.")).toBeVisible();
    expect(await page.evaluate(() => [Object.keys(localStorage), Object.keys(sessionStorage)])).toEqual([[], []]);
    const cookies = await page.context().cookies();
    const refresh = cookies.find(cookie => cookie.name === "fcp_refresh");
    expect(refresh?.httpOnly).toBe(true);
    expect(refresh?.sameSite).toBe("Strict");
    } catch {
      throw new Error("Private phone verification regression failed; action details omitted");
    } finally {
      try { if (!page.isClosed()) await page.goto("about:blank"); } catch { /* Preserve failure without capturing a filled OTP. */ }
    }
  });
}
