import { expect, Page, APIRequestContext } from "@playwright/test";
import { freshSyntheticPhone, prepareDemoCode, requirePhoneDemo, clearPrivateCodeDOM } from "./phone-fixture";

async function privatePhoneFixture<T>(page: Page, action: () => Promise<T>): Promise<T> {
  try {
    return await action();
  } catch {
    await clearPrivateCodeDOM(page.context());
    // End pending component work as well as clearing the currently rendered code.
    await page.goto("about:blank").catch(() => {});
    throw new Error("Private phone fixture failed; action details omitted");
  }
}

// Real isolated synthetic phone fixture. Credentials remain in test memory;
// callers receive only the synthetic phone, never a token or OTP.
export async function preparePublicRegistration(page: Page, role: "athlete" | "coach") {
  const phone = freshSyntheticPhone();
  await page.goto("/register");
  await page.getByLabel("شمارهٔ همراه", { exact: true }).fill(phone);
  await page.getByRole("radio", { name: role === "coach" ? /مربی/ : /ورزشکار/ }).check();
  const accepted = page.waitForResponse(r => r.url().endsWith("/api/v1/auth/registration/request/"));
  await page.getByRole("button", { name: "دریافت کد ثبت‌نام" }).click();
  const registrationStatus = (await accepted).status();
  if (registrationStatus !== 202) console.log("Safe HTTP status: registration request " + registrationStatus);
  expect(registrationStatus).toBe(202);
  await prepareDemoCode(page);
  return phone;
}

export async function registerPublic(page: Page, _request: APIRequestContext, role: "athlete" | "coach") {
  return privatePhoneFixture(page, async () => {
    const phone = await preparePublicRegistration(page, role);
    await page.getByRole("button", { name: "تأیید و ساخت حساب" }).click();
    await expect(page).toHaveURL(/\/complete-profile$/);
    await expect(page.getByTestId("own-phone")).toHaveText(phone);
    await expect(page.locator("[data-demo-otp]")).toHaveCount(0);
    return phone;
  });
}

export async function preparePublicLogin(page: Page, _request: APIRequestContext, phone: string) {
  requirePhoneDemo();
  await page.goto("/sign-in");
  await page.getByLabel("شمارهٔ همراه", { exact: true }).fill(phone);
  const accepted = page.waitForResponse(r => r.url().endsWith("/api/v1/auth/login/request/"));
  await page.getByRole("button", { name: "دریافت کد ورود", exact: true }).click();
  const loginStatus = (await accepted).status();
  if (loginStatus !== 202) console.log("Safe HTTP status: login request " + loginStatus);
  expect(loginStatus).toBe(202);
  await prepareDemoCode(page);
}

export async function loginPublic(page: Page, request: APIRequestContext, phone: string) {
  return privatePhoneFixture(page, async () => {
    await preparePublicLogin(page, request, phone);
    await page.getByRole("button", { name: "تأیید و ورود", exact: true }).click();
    await expect(page.getByTestId("own-phone")).toHaveText(phone);
    await expect(page.locator("[data-demo-otp]")).toHaveCount(0);
  });
}
