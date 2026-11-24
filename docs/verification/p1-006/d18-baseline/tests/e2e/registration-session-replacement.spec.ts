import { expect, test, Page, APIRequestContext } from "@playwright/test";

async function register(page: Page, request: APIRequestContext): Promise<string> {
  await page.goto("/register");
  const email = `replace-${crypto.randomUUID()}@example.test`;
  await page.getByLabel("ایمیل", { exact: true }).fill(email);
  await page.getByRole("button", { name: "دریافت کد ثبت‌نام" }).click();
  let id = "";
  await expect.poll(async () => {
    const response = await request.get(`/_dev/mail/api/v1/search?query=${encodeURIComponent(`to:${email}`)}`);
    const messages = (await response.json()).messages || [];
    id = messages[0]?.ID || "";
    return messages.length;
  }, { timeout: 20000 }).toBe(1);
  const mail = await request.get(`/_dev/mail/api/v1/message/${id}`);
  const code = (await mail.json()).Text.match(/(?<![0-9])[0-9]{8}(?![0-9])/)[0];
  await page.getByLabel("کد تأیید", { exact: true }).fill(code);
  const verified = page.waitForResponse(response => response.url().endsWith("/api/v1/auth/registration/verify/") && response.request().method() === "POST");
  await page.getByRole("button", { name: "تأیید و ساخت حساب" }).click();
  const response = await verified;
  expect(response.status()).toBe(201);
  const token = (await response.json()).access_token;
  await expect(page).toHaveURL(/\/complete-profile$/);
  return token;
}

test("replacing a browser session revokes the previous JWT despite reload", async ({ page, request }) => {
  const firstToken = await register(page, request);
  expect((await page.context().cookies()).some(cookie => cookie.name === "fcp_refresh")).toBe(true);
  let previousCookieSent = false;
  page.on("request", outgoing => {
    if (outgoing.url().endsWith("/api/v1/auth/registration/verify/"))
      previousCookieSent = /(?:^|;\s*)fcp_refresh=/.test(outgoing.headers()["cookie"] || "");
  });
  // A real navigation/reload loses access memory, retains the scoped HttpOnly cookie.
  await register(page, request);
  expect(previousCookieSent).toBe(false);
  const oldSession = await request.get("/api/v1/me/", { headers: { Authorization: `Bearer ${firstToken}` } });
  expect(oldSession.status()).toBe(401);
});
