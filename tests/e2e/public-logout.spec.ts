import { phoneTest } from "./private-phone-test";
import { expect, test } from "@playwright/test";
import { registerPublic, loginPublic } from "./public-account";

const localTlsBrowser = process.env.FCP_LOCAL_TLS_TEST === "1" && process.env.FCP_BASE_URL === "https://localhost:8085";
test.use({ ignoreHTTPSErrors: localTlsBrowser });
const refreshCookieName = localTlsBrowser ? "__Secure-fcp_refresh" : "fcp_refresh";

phoneTest("public logout revokes unexpired credentials and clears the scoped browser cookie", async ({ page, request, browser, baseURL, browserName }) => {
  test.setTimeout(60_000);
  const authenticated = page.waitForResponse(r => r.url().endsWith("/api/v1/auth/session/registration/verify/")).catch(() => null);
  await registerPublic(page, request, "athlete");
  const authentication = await authenticated;
  expect(Boolean(authentication)).toBe(true);
  const oldAccess = (await authentication!.json()).access_token;
  const oldCookie = (await page.context().cookies()).find(c => c.name === refreshCookieName);
  expect(Boolean(oldCookie)).toBe(true);
  const independent = await browser.newContext({ baseURL, ignoreHTTPSErrors: localTlsBrowser });
  const peer = await independent.newPage();
  try {
    const otherPhone = await registerPublic(peer, request, "coach");
    await page.getByRole("button", { name: "خروج", exact: true }).click();
    await expect(page).toHaveURL(/\/sign-in$/);
    for (const width of [360, 1440]) {
      await page.setViewportSize({ width, height: width === 360 ? 800 : 1024 });
      expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
      await page.screenshot({ path: `${process.env.FCP_SCREENSHOT_DIRECTORY || "../docs/verification/p1-010/screenshots"}/${browserName}/signed-out-${width}.png`, fullPage: true });
    }
    expect((await page.context().cookies()).some(c => c.name === refreshCookieName)).toBe(false);
    await expect(page.getByTestId("own-phone")).toHaveCount(0);
    expect((await request.get("/api/v1/me/", { headers: { Authorization: `Bearer ${oldAccess}` } })).status()).toBe(401);
    await page.reload();
    await page.goto("/account/profile");
    await expect(page).toHaveURL(/\/sign-in$/);
    await peer.reload();
    await expect(peer.getByTestId("own-phone")).toHaveText(otherPhone);
    const replay = await browser.newContext({ baseURL, ignoreHTTPSErrors: localTlsBrowser });
    try {
      await replay.addCookies([oldCookie!]);
      const csrf = (await (await replay.request.get("/api/v1/auth/csrf/")).json()).csrfToken;
      const rejected = await replay.request.post("/api/v1/auth/session/refresh/", {
        data: {}, headers: { "X-CSRFToken": csrf, Origin: baseURL! },
      });
      expect(rejected.status()).toBe(401);
    } finally { await replay.close(); }
  } finally { await independent.close(); }
});

phoneTest("logout reacquires rotated CSRF proof once before confirming success", async ({ page, request }) => {
  await registerPublic(page, request, "coach");
  let attempts = 0;
  await page.route("**/api/v1/auth/session/logout/", async route => {
    if (attempts++ === 0) await route.fulfill({ status: 403, contentType: "application/json",
      body: JSON.stringify({ code: "CSRF_FAILED", message: "درخواست معتبر نیست." }) });
    else await route.continue();
  });
  await page.getByRole("button", { name: "خروج", exact: true }).click();
  await expect(page).toHaveURL(/\/sign-in$/);
  expect(attempts).toBe(2);
});

phoneTest("unconfirmed logout hides private content and allows an explicit safe retry", async ({ page, request }) => {
  const authenticated = page.waitForResponse(r => r.url().endsWith("/api/v1/auth/session/registration/verify/")).catch(() => null);
  await registerPublic(page, request, "athlete");
  const authentication = await authenticated;
  const oldAccess = (await authentication!.json()).access_token;
  let attempts = 0;
  await page.route("**/api/v1/auth/session/logout/", route => {
    attempts++;
    return route.fulfill({ status: 503, contentType: "application/json",
      body: JSON.stringify({ code: "SERVICE_UNAVAILABLE", message: "سرویس موقتاً در دسترس نیست." }) });
  });
  await page.getByRole("button", { name: "خروج", exact: true }).click();
  await expect(page.getByRole("main").getByRole("alert")).toContainText("خروج از نشست در سرور تأیید نشد");
  await expect(page.getByTestId("own-phone")).toHaveCount(0);
  await expect(page).toHaveURL(/\/complete-profile$/);
  expect(attempts).toBe(1);
  await page.setViewportSize({ width: 360, height: 800 });
  await page.screenshot({ path: `${process.env.FCP_SCREENSHOT_DIRECTORY || "../docs/verification/p1-010/screenshots"}/unconfirmed-private-hidden-360.png`, fullPage: true });
  expect((await request.get("/api/v1/me/", { headers: { Authorization: `Bearer ${oldAccess}` } })).status()).toBe(200);
  await page.unroute("**/api/v1/auth/session/logout/");
  await page.getByRole("button", { name: "خروج", exact: true }).click();
  await expect(page).toHaveURL(/\/sign-in$/);
  expect((await request.get("/api/v1/me/", { headers: { Authorization: `Bearer ${oldAccess}` } })).status()).toBe(401);
});

phoneTest("a refresh response held before confirmed logout cannot restore the ended identity", async ({ page, request }) => {
  await registerPublic(page, request, "coach");
  let release!: () => void;
  let observed!: () => void;
  const held = new Promise<void>(resolve => { release = resolve; });
  const requested = new Promise<void>(resolve => { observed = resolve; });
  let lateAccess = "";
  await page.route("**/api/v1/auth/session/refresh/", async route => {
    const response = await route.fetch();
    expect(response.status()).toBe(200);
    lateAccess = (await response.json()).access_token;
    observed();
    await held;
    await route.fulfill({ response });
  });
  try {
    await page.reload();
    await requested;
    await page.getByRole("button", { name: "خروج", exact: true }).click();
    await expect(page).toHaveURL(/\/sign-in$/);
    release();
    expect((await request.get("/api/v1/me/", { headers: { Authorization: `Bearer ${lateAccess}` } })).status()).toBe(401);
    await page.unroute("**/api/v1/auth/session/refresh/");
    await page.goto("/account/profile");
    await expect(page).toHaveURL(/\/sign-in$/);
    await expect(page.getByTestId("own-phone")).toHaveCount(0);
  } finally { release(); }
});

phoneTest("sign-in can explicitly close an identified ended browser session", async ({ page, request, baseURL }) => {
  const authenticated = page.waitForResponse(r => r.url().endsWith("/api/v1/auth/session/registration/verify/")).catch(() => null);
  await registerPublic(page, request, "athlete");
  const authentication = await authenticated;
  const bearer = (await authentication!.json()).access_token;
  // A separate API client revokes the row while this real browser retains its
  // now-ended HttpOnly cookie, modeling a lost browser response.
  const proof = (await (await request.get("/api/v1/auth/csrf/")).json()).csrfToken;
  expect((await request.post("/api/v1/auth/session/logout/", { data: {},
    headers: { Authorization: `Bearer ${bearer}`, "X-CSRFToken": proof, Origin: baseURL! } })).status()).toBe(204);
  expect((await page.context().cookies()).some(c => c.name === refreshCookieName)).toBe(true);
  await page.goto("/sign-in");
  await expect(page.getByRole("button", { name: "خروج از نشست قبلی", exact: true })).toBeVisible();
  await page.getByRole("button", { name: "خروج از نشست قبلی", exact: true }).click();
  await expect.poll(async () => (await page.context().cookies()).some(c => c.name === refreshCookieName)).toBe(false);
  await expect(page).toHaveURL(/\/sign-in$/);
});

phoneTest("expired access allows one identity-bound refresh before logout", async ({ page, request }) => {
  await registerPublic(page, request, "coach");
  let attempts = 0;
  let refreshes = 0;
  page.on("request", r => { if (r.url().endsWith("/api/v1/auth/session/refresh/")) refreshes++; });
  await page.route("**/api/v1/auth/session/logout/", async route => {
    if (attempts++ === 0) await route.fulfill({ status: 401, contentType: "application/json",
      body: JSON.stringify({ code: "ACCESS_TOKEN_EXPIRED", message: "زمان دسترسی پایان یافته است." }) });
    else await route.continue();
  });
  await page.getByRole("button", { name: "خروج", exact: true }).click();
  await expect(page).toHaveURL(/\/sign-in$/);
  expect(attempts).toBe(2);
  expect(refreshes).toBe(1);
});

phoneTest("expired logout cannot revoke an independently switched cookie identity", async ({ page, request, browser, baseURL }) => {
  await registerPublic(page, request, "athlete");
  const independent = await browser.newContext({ baseURL, ignoreHTTPSErrors: localTlsBrowser });
  const peer = await independent.newPage();
  try {
    const otherPhone = await registerPublic(peer, request, "coach");
    const otherCookie = (await independent.cookies()).find(c => c.name === refreshCookieName);
    // Simulate an identity change without a BroadcastChannel notification.
    // No token/cookie enters output or persistent test storage.
    await page.context().addCookies([otherCookie!]);
    let attempts = 0;
    await page.route("**/api/v1/auth/session/logout/", route => {
      attempts++;
      return route.fulfill({ status: 401, contentType: "application/json",
        body: JSON.stringify({ code: "ACCESS_TOKEN_EXPIRED", message: "زمان دسترسی پایان یافته است." }) });
    });
    await page.getByRole("button", { name: "خروج", exact: true }).click();
    await expect(page.getByRole("main").getByRole("alert")).toContainText("خروج از نشست در سرور تأیید نشد");
    await expect(page.getByTestId("own-phone")).toHaveCount(0);
    expect(attempts).toBe(1);
    await page.unroute("**/api/v1/auth/session/logout/");
    const retry = page.waitForResponse(r => r.url().endsWith("/api/v1/auth/session/refresh/") || r.url().endsWith("/api/v1/auth/session/logout/"));
    await page.getByRole("button", { name: "خروج", exact: true }).click();
    expect((await retry).url().endsWith("/api/v1/auth/session/refresh/")).toBe(true);
    await expect(page.getByRole("main").getByRole("alert")).toContainText("هویت نشست تغییر کرده است");
    await peer.reload();
    await expect(peer.getByTestId("own-phone")).toHaveText(otherPhone);
  } finally { await independent.close(); }
});

phoneTest("repeated logout CSRF rejection stops after one reacquisition", async ({ page, request }) => {
  await registerPublic(page, request, "coach");
  let attempts = 0;
  await page.route("**/api/v1/auth/session/logout/", route => {
    attempts++;
    return route.fulfill({ status: 403, contentType: "application/json",
      body: JSON.stringify({ code: "CSRF_FAILED", message: "درخواست معتبر نیست." }) });
  });
  await page.getByRole("button", { name: "خروج", exact: true }).click();
  await expect(page.getByRole("main").getByRole("alert")).toContainText("خروج از نشست در سرور تأیید نشد");
  await expect(page.getByTestId("own-phone")).toHaveCount(0);
  expect(attempts).toBe(2);
});

phoneTest("logout waiting for a peer browser lock becomes retryable within its network budget", async ({ page, request }) => {
  test.setTimeout(60_000);
  await registerPublic(page, request, "athlete");
  const peer = await page.context().newPage();
  await peer.goto("/sign-in");
  await peer.evaluate(async () => {
    const held = new Promise<void>(resolve => window.addEventListener("fcp-test-release-lock", () => resolve(), { once: true }));
    await new Promise<void>(resolve => {
      void navigator.locks.request("fcp-public-session-change", async () => { resolve(); await held; });
    });
  });
  let logoutRequests = 0;
  page.on("request", r => { if (r.url().endsWith("/api/v1/auth/session/logout/")) logoutRequests++; });
  try {
    await page.getByRole("button", { name: "خروج", exact: true }).click();
    await expect(page.getByTestId("own-phone")).toHaveCount(0);
    await expect(page.getByRole("main").getByRole("alert")).toContainText("خروج از نشست در سرور تأیید نشد", { timeout: 20_000 });
    await expect(page.getByRole("button", { name: "خروج", exact: true })).toBeEnabled();
    expect(logoutRequests).toBe(0);
  } finally {
    await peer.evaluate(() => window.dispatchEvent(new Event("fcp-test-release-lock")));
    await peer.close();
  }
  await page.getByRole("button", { name: "خروج", exact: true }).click();
  await expect(page).toHaveURL(/\/sign-in$/);
  expect(logoutRequests).toBe(1);
});

phoneTest("expired logout and its retry preserve an independent session for the same account", async ({ page, request, browser, baseURL }) => {
  test.setTimeout(60_000);
  const phone = await registerPublic(page, request, "athlete");
  const independent = await browser.newContext({ baseURL, ignoreHTTPSErrors: localTlsBrowser });
  const peer = await independent.newPage();
  try {
    await loginPublic(peer, request, phone);
    const otherCookie = (await independent.cookies()).find(c => c.name === refreshCookieName);
    await page.context().addCookies([otherCookie!]);
    let attempts = 0;
    await page.route("**/api/v1/auth/session/logout/", async route => {
      if (attempts++ === 0) await route.fulfill({ status: 401, contentType: "application/json",
        body: JSON.stringify({ code: "ACCESS_TOKEN_EXPIRED", message: "زمان دسترسی پایان یافته است." }) });
      else await route.continue();
    });
    await page.getByRole("button", { name: "خروج", exact: true }).click();
    await expect(page.getByRole("main").getByRole("alert")).toContainText("خروج از نشست در سرور تأیید نشد");
    expect(attempts).toBe(1);
    await page.unroute("**/api/v1/auth/session/logout/");
    const retry = page.waitForResponse(r => r.url().endsWith("/api/v1/auth/session/refresh/") || r.url().endsWith("/api/v1/auth/session/logout/"));
    await page.getByRole("button", { name: "خروج", exact: true }).click();
    expect((await retry).url().endsWith("/api/v1/auth/session/refresh/")).toBe(true);
    await expect(page.getByRole("main").getByRole("alert")).toContainText("هویت نشست تغییر کرده است");
    await peer.reload();
    await expect(peer.getByTestId("own-phone")).toHaveText(phone);
  } finally { await independent.close(); }
});
