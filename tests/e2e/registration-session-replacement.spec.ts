import { phoneTest } from "./private-phone-test";
import { expect, test, Page, APIRequestContext } from "@playwright/test";

import { preparePublicRegistration } from "./public-account";
import { clearPrivateCodeDOM } from "./phone-fixture";

test.afterEach(async ({ context }) => { await clearPrivateCodeDOM(context); });

async function register(page: Page, request: APIRequestContext): Promise<string> {
  await preparePublicRegistration(page, "athlete");
  const verified = page.waitForResponse(response => response.url().endsWith("/api/v1/auth/session/registration/verify/") && response.request().method() === "POST");
  await page.getByRole("button", { name: "تأیید و ساخت حساب", exact: true }).click();
  const response = await verified;
  expect(response.status()).toBe(201);
  await expect(page).toHaveURL(/\/complete-profile$/);
  return (await response.json()).access_token;
}

phoneTest("replacing a browser session revokes the previous JWT despite reload", async ({ page, request }) => {
  const firstToken = await register(page, request);
  expect((await page.context().cookies()).some(cookie => cookie.name === "fcp_refresh")).toBe(true);
  let previousCookieSent = false;
  page.on("request", async outgoing => {
    if (outgoing.url().endsWith("/api/v1/auth/session/registration/verify/"))
      previousCookieSent = /(?:^|;\s*)fcp_refresh=/.test((await outgoing.allHeaders())["cookie"] || "");
  });
  // A real navigation/reload loses access memory, retains the scoped HttpOnly cookie.
  await register(page, request);
  expect(previousCookieSent).toBe(true);
  const oldSession = await request.get("/api/v1/me/", { headers: { Authorization: `Bearer ${firstToken}` } });
  expect(oldSession.status()).toBe(401);
});

phoneTest("a peer identity change discards a delayed own-account response", async ({ page, request }) => {
  let release!: () => void;
  let observed!: () => void;
  const held = new Promise<void>(resolve => { release = resolve; });
  const requested = new Promise<void>(resolve => { observed = resolve; });
  await page.route("**/api/v1/me/", async route => {
    const response = await route.fetch();
    observed();
    await held;
    await route.fulfill({ response });
  });
  const firstToken = await register(page, request);
  await requested;
  const peer = await page.context().newPage();
  try {
    await register(peer, request);
    release();
    await expect(page.getByRole("main").getByRole("alert")).toContainText("هویت نشست تغییر کرده است");
    await expect(page.getByTestId("own-phone")).toHaveCount(0);
    expect((await request.get("/api/v1/me/", { headers: { Authorization: `Bearer ${firstToken}` } })).status()).toBe(401);
  } finally { release(); await peer.close(); }
});
