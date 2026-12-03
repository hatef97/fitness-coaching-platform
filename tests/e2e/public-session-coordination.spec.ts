import { phoneTest } from "./private-phone-test";
import { expect, test } from "@playwright/test";
import { registerPublic, loginPublic, preparePublicLogin } from "./public-account";
import { clearPrivateCodeDOM, freshSyntheticPhone } from "./phone-fixture";

test.afterEach(async ({ context }) => { await clearPrivateCodeDOM(context); });

// The v0.1.3 public-entry guard redirects an already-restored account. These
// transport/generation tests instead arrange an existing guest form using an
// explicit failed-refresh fixture. Only restoration is controlled; OTP issuance,
// verification, cookies, revocation and protected API responses remain real.
async function withUnrestoredGuestForm<T>(page: import("@playwright/test").Page, action: () => Promise<T>): Promise<T> {
  const pattern = "**/api/v1/auth/session/refresh/";
  const handler = async (route: import("@playwright/test").Route) => {
    await route.fulfill({ status: 401, contentType: "application/json",
      body: JSON.stringify({ code: "SESSION_INVALID", message: "Synthetic expired restoration" }) });
  };
  await page.route(pattern, handler);
  try { return await action(); }
  finally { await page.unroute(pattern, handler); }
}


const localTlsBrowser = process.env.FCP_LOCAL_TLS_TEST === "1" && process.env.FCP_BASE_URL === "https://localhost:8085";
test.use({ ignoreHTTPSErrors: localTlsBrowser });

phoneTest("an unresponsive OTP request becomes retryable without an automatic resend loop", async ({ page }) => {
  test.setTimeout(60_000);
  let release!: () => void;
  const held = new Promise<void>(resolve => { release = resolve; });
  let requests = 0;
  await page.route("**/api/v1/auth/login/request/", async route => {
    requests++;
    await held;
    await route.abort();
  });
  try {
    await page.goto("/sign-in");
    await page.getByLabel("شمارهٔ همراه", { exact: true }).fill(freshSyntheticPhone());
    await page.getByRole("button", { name: "دریافت کد ورود", exact: true }).click();
    await expect(page.locator("#request-error")).toContainText("ارتباط با سرویس برقرار نشد", { timeout: 20_000 });
    await expect(page.getByRole("button", { name: "دریافت کد ورود", exact: true })).toBeEnabled();
    expect(requests).toBe(1);
    await expect(page.getByTestId("own-phone")).toHaveCount(0);
  } finally { release(); }
});

phoneTest("an unresponsive OTP verification releases its pending form without retrying the mutation", async ({ page }) => {
  test.setTimeout(60_000);
  let release!: () => void;
  const held = new Promise<void>(resolve => { release = resolve; });
  let verifications = 0;
  await page.route("**/api/v1/auth/session/registration/verify/", async route => {
    verifications++;
    await held;
    await route.abort();
  });
  try {
    await page.goto("/register");
    await page.getByLabel("شمارهٔ همراه", { exact: true }).fill(freshSyntheticPhone());
    const accepted = page.waitForResponse(r => r.url().endsWith("/api/v1/auth/registration/request/"));
    await page.getByRole("button", { name: "دریافت کد ثبت‌نام", exact: true }).click();
    expect((await accepted).status()).toBe(202);
    // A fixed public dummy is sufficient for a pre-backend transport stall;
    // no actual OTP is read, disclosed or sent to backend verification here.
    await page.getByLabel("کد تأیید", { exact: true }).fill("00000000");
    await page.getByRole("button", { name: "تأیید و ساخت حساب", exact: true }).click();
    await expect(page.locator("#verify-error")).not.toBeEmpty({ timeout: 20_000 });
    await expect(page.getByRole("button", { name: "تأیید و ساخت حساب", exact: true })).toBeEnabled();
    expect(verifications).toBe(1);
    await expect(page.getByTestId("own-phone")).toHaveCount(0);
  } finally { release(); }
});

phoneTest("fresh peer identity restoration does not join a held refresh from an older generation", async ({ page, request }) => {
  test.setTimeout(60_000);
  await registerPublic(page, request, "athlete");
  let release!: () => void;
  let observed!: () => void;
  const held = new Promise<void>(resolve => { release = resolve; });
  const requested = new Promise<void>(resolve => { observed = resolve; });
  let refreshes = 0;
  await page.route("**/api/v1/auth/session/refresh/", async route => {
    if (refreshes++ === 0) {
      const response = await route.fetch();
      expect(response.status()).toBe(200);
      observed();
      await held;
      await route.fulfill({ response });
    } else await route.continue();
  });
  const peer = await page.context().newPage();
  try {
    await page.reload();
    await requested;
    const currentPhone = await withUnrestoredGuestForm(peer, () => registerPublic(peer, request, "coach"));
    await expect(page.getByRole("main").getByRole("alert")).toContainText("هویت نشست تغییر کرده است");
    await page.getByRole("main").getByRole("link", { name: "رفتن به صفحهٔ ورود", exact: true }).click();
    // v0.1.3 restores the current identity automatically on public entry.
    // No release yet: this valid generation must use the current cookie instead
    // of waiting for or adopting the older generation's held capability.
    await expect(page.getByTestId("own-phone")).toHaveText(currentPhone);
    expect(refreshes).toBe(2);
    release();
    await expect(page.getByTestId("own-role")).toHaveText("مربی");
  } finally { release(); await peer.close(); }
});

phoneTest("a stalled profile CSRF bootstrap releases the form without sending a mutation", async ({ page, request }) => {
  test.setTimeout(60_000);
  await registerPublic(page, request, "athlete");
  let release!: () => void;
  const held = new Promise<void>(resolve => { release = resolve; });
  await page.route("**/api/v1/auth/csrf/", async route => { await held; await route.abort(); });
  let mutations = 0;
  page.on("request", r => { if (r.method() === "PATCH" && r.url().endsWith("/api/v1/me/profile/")) mutations++; });
  try {
    await page.getByLabel("نام نمایشی", { exact: true }).fill("نام تازه");
    await page.getByRole("button", { name: "ذخیره نام", exact: true }).click();
    await expect(page.locator("#name-error")).toContainText("ذخیره نام انجام نشد", { timeout: 20_000 });
    await expect(page.getByRole("button", { name: "ذخیره نام", exact: true })).toBeEnabled();
    expect(mutations).toBe(0);
    await expect(page.getByTestId("own-name")).toHaveText("هنوز ثبت نشده");
  } finally { release(); }
});

phoneTest("peer logout clears private state through non-secret notifications while an independent session survives", async ({ page, request, browser, baseURL }) => {
  test.setTimeout(60_000);
  const phone = await registerPublic(page, request, "athlete");
  const peer = await page.context().newPage();
  const independent = await browser.newContext({ baseURL, ignoreHTTPSErrors: localTlsBrowser });
  const independentPage = await independent.newPage();
  try {
    await peer.goto("/account/profile");
    await expect(peer.getByTestId("own-phone")).toHaveText(phone);
    await peer.evaluate(() => {
      const summary = { count: 0, safe: true };
      Object.defineProperty(window, "fcpTestNotificationSummary", { value: summary, configurable: true });
      const observer = new BroadcastChannel("fcp-public-identity");
      observer.onmessage = event => {
        summary.count++;
        summary.safe = summary.safe && typeof event.data === "string" && ["identity-changed", "logout-intent", "signed-out"].includes(event.data);
      };
      window.addEventListener("pagehide", () => observer.close(), { once: true });
    });
    await loginPublic(independentPage, request, phone);
    await page.getByRole("button", { name: "خروج", exact: true }).click();
    await expect(page).toHaveURL(/\/sign-in$/);
    await expect(peer.getByTestId("own-phone")).toHaveCount(0);
    await expect(peer.getByRole("main").getByRole("alert")).toContainText("هویت نشست تغییر کرده است");
    const summary = await peer.evaluate(() => Object.getOwnPropertyDescriptor(window, "fcpTestNotificationSummary")!.value as { count: number; safe: boolean });
    expect(summary.count).toBeGreaterThan(0);
    expect(summary.safe).toBe(true);
    expect(await peer.evaluate(() => [Object.keys(localStorage), Object.keys(sessionStorage)])).toEqual([[], []]);
    await independentPage.reload();
    await expect(independentPage.getByTestId("own-phone")).toHaveText(phone);
  } finally { await peer.close(); await independent.close(); }
});

for (const operation of ["read", "write"] as const) {
phoneTest(`an authorized ${operation} response held before logout cannot restore the private view`, async ({ page, request, browser, baseURL }) => {
  test.setTimeout(60_000);
  const phone = await registerPublic(page, request, "athlete");
  let release!: () => void;
  let observed!: () => void;
  let finished!: () => void;
  const held = new Promise<void>(resolve => { release = resolve; });
  const requested = new Promise<void>(resolve => { observed = resolve; });
  const delivered = new Promise<void>(resolve => { finished = resolve; });
  await page.route(operation === "write" ? "**/api/v1/me/profile/" : "**/api/v1/me/", async route => {
    const response = await route.fetch();
    expect(response.status()).toBe(200);
    observed();
    await held;
    await route.fulfill({ response });
    finished();
  });
  const independent = await browser.newContext({ baseURL, ignoreHTTPSErrors: localTlsBrowser });
  try {
    if (operation === "write") {
      await page.getByLabel("نام نمایشی", { exact: true }).fill("نام پیش از خروج");
      await page.getByRole("button", { name: "ذخیره نام", exact: true }).click();
    } else await page.goto("/account/profile");
    await requested;
    await page.getByRole("button", { name: "خروج", exact: true }).click();
    await expect(page).toHaveURL(/\/sign-in$/);
    release();
    await delivered;
    const fresh = await independent.newPage();
    await loginPublic(fresh, request, phone);
    await expect(fresh.getByTestId("own-name")).toHaveText(operation === "write" ? "نام پیش از خروج" : "هنوز ثبت نشده");
    await expect(page).toHaveURL(/\/sign-in$/);
    await expect(page.getByTestId("own-phone")).toHaveCount(0);
  } finally { release(); await independent.close(); }
});
}

phoneTest("a completed login response arriving after a peer logout intent cannot adopt a stale identity", async ({ page, request }) => {
  test.setTimeout(60_000);
  const phone = await registerPublic(page, request, "athlete");
  const peer = await page.context().newPage();
  const peerRefresh = peer.waitForResponse(r => r.url().endsWith("/api/v1/auth/session/refresh/")).catch(() => null);
  await peer.goto("/account/profile");
  await expect(peer.getByTestId("own-phone")).toHaveText(phone);
  const originalAccess = (await (await peerRefresh)!.json()).access_token;
  await withUnrestoredGuestForm(page, () => preparePublicLogin(page, request, phone));
  // Keep live OTP values out of any private failure snapshot; credential and
  // authentication behavior are unchanged, only its input display is masked.
  await page.getByLabel("کد تأیید", { exact: true }).evaluate(input => input.setAttribute("type", "password"));
  let release!: () => void;
  let observed!: () => void;
  const held = new Promise<void>(resolve => { release = resolve; });
  const requested = new Promise<void>(resolve => { observed = resolve; });
  let completedAccess = "";
  await page.route("**/api/v1/auth/session/login/verify/", async route => {
    const response = await route.fetch();
    expect(response.status()).toBe(200);
    completedAccess = (await response.json()).access_token;
    observed();
    await held;
    await route.fulfill({ response });
  });
  try {
    await page.getByRole("button", { name: "تأیید و ورود", exact: true }).click();
    await requested;
    await peer.getByRole("button", { name: "خروج", exact: true }).click();
    release();
    await expect(page.locator("#verify-error")).toContainText("هویت نشست تغییر کرده است");
    await expect(page.getByTestId("own-phone")).toHaveCount(0);
    await expect(page).toHaveURL(/\/sign-in$/);
    await expect(peer.getByRole("main").getByRole("alert")).toContainText("خروج از نشست در سرور تأیید نشد");
    expect((await page.request.get("/api/v1/me/", { headers: { Authorization: `Bearer ${originalAccess}` } })).status()).toBe(401);
    // The completed authentication is not retroactively canceled. Its current
    // cookie is closed through the explicit browser-context cleanup action.
    await page.getByRole("button", { name: "خروج از نشست قبلی", exact: true }).click();
    await expect.poll(async () => (await page.context().cookies()).some(c => c.name === (localTlsBrowser ? "__Secure-fcp_refresh" : "fcp_refresh"))).toBe(false);
    expect((await page.request.get("/api/v1/me/", { headers: { Authorization: `Bearer ${completedAccess}` } })).status()).toBe(401);
  } finally {
    release(); await peer.close();
  }
});

phoneTest("an unconfirmed login transport result clears peer private state without claiming server logout", async ({ page, request }) => {
  test.setTimeout(60_000);
  const phone = await registerPublic(page, request, "athlete");
  const peer = await page.context().newPage();
  try {
    await peer.goto("/account/profile");
    await expect(peer.getByTestId("own-phone")).toHaveText(phone);
    await withUnrestoredGuestForm(page, () => preparePublicLogin(page, request, phone));
    await page.getByLabel("کد تأیید", { exact: true }).evaluate(input => input.setAttribute("type", "password"));
    await page.route("**/api/v1/auth/session/login/verify/", async route => {
      // The actual server authentication completes; transport confirmation is
      // lost. Local invalidation must not pretend to undo the committed work.
      const response = await route.fetch();
      expect(response.status()).toBe(200);
      await route.abort();
    });
    await page.getByRole("button", { name: "تأیید و ورود", exact: true }).click();
    await expect(page.locator("#verify-error")).not.toBeEmpty();
    await expect(page.getByTestId("own-phone")).toHaveCount(0);
    await expect(peer.getByTestId("own-phone")).toHaveCount(0);
    await expect(peer.getByRole("main").getByRole("alert")).toContainText("هویت نشست تغییر کرده است");
  } finally { await peer.close(); }
});

phoneTest("a known rejected OTP preserves the existing peer session and private view", async ({ page, request }) => {
  test.setTimeout(60_000);
  const phone = await registerPublic(page, request, "athlete");
  const peer = await page.context().newPage();
  const refreshed = peer.waitForResponse(r => r.url().endsWith("/api/v1/auth/session/refresh/")).catch(() => null);
  try {
    await peer.goto("/account/profile");
    await expect(peer.getByTestId("own-phone")).toHaveText(phone);
    const existingAccess = (await (await refreshed)!.json()).access_token;
    await withUnrestoredGuestForm(page, () => preparePublicLogin(page, request, phone));
    const actualCode = await page.getByLabel("کد تأیید", { exact: true }).inputValue();
    await page.getByLabel("کد تأیید", { exact: true }).fill(actualCode === "00000000" ? "11111111" : "00000000");
    await page.getByRole("button", { name: "تأیید و ورود", exact: true }).click();
    await expect(page.locator("#verify-error")).toContainText("معتبر نیست");
    expect((await page.request.get("/api/v1/me/", { headers: { Authorization: `Bearer ${existingAccess}` } })).status()).toBe(200);
    await expect(peer.getByTestId("own-phone")).toHaveText(phone);
    await peer.reload();
    await expect(peer.getByTestId("own-phone")).toHaveText(phone);
  } finally { await peer.close(); }
});
