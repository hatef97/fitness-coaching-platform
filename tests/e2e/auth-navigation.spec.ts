import { phoneTest } from "./private-phone-test";
import { expect, test } from "@playwright/test";
import { registerPublic } from "./public-account";
import { mkdirSync, writeFileSync } from "node:fs";
import { resolve } from "node:path";

declare global { interface Window { navigationGuestSeen: boolean } }

for (const role of ["athlete", "coach"] as const) {
  phoneTest(`${role} profile logo returns to its dashboard without replacing the session`, async ({ page, request }) => {
    test.setTimeout(60_000);
    await registerPublic(page, request, role);
    const original = (await page.context().cookies()).find(c => c.name === "fcp_refresh")?.value;
    for (const path of ["/", "/sign-in", "/register"]) {
      await page.goto(path);
      await expect(page).toHaveURL(/\/complete-profile$/);
      await expect(page.getByTestId("own-role")).toBeVisible();
    }
    await page.goto("/account/profile");
    await page.getByRole("link", { name: "هم‌قدم، صفحهٔ نخست", exact: true }).click();
    await expect(page).toHaveURL(/\/complete-profile$/);
    await page.getByLabel("نام نمایشی", { exact: true }).fill("کاربر آزمون ناوبری");
    await page.getByRole("button", { name: "ذخیره نام", exact: true }).click();
    await expect(page).toHaveURL(new RegExp(`/${role}/dashboard$`));
    await page.goto("/account/profile");
    await expect(page.getByTestId("own-role")).toBeVisible();
    const before = (await page.context().cookies()).find(c => c.name === "fcp_refresh")?.value;
    await page.getByRole("link", { name: "هم‌قدم، صفحهٔ نخست", exact: true }).click();
    const correct = await page.waitForURL(new RegExp(`/${role}/dashboard$`), { timeout: 5000 }).then(() => true, () => false);
    if (!correct) {
      console.log("Safe navigation diagnostic: profile logo expected /" + role + "/dashboard; reached " + new URL(page.url()).pathname);
      throw new Error("Profile logo reached public landing instead of authenticated dashboard; private data omitted");
    }
    const after = (await page.context().cookies()).find(c => c.name === "fcp_refresh")?.value;
    expect(Boolean(before) && before === after).toBe(true);
    await page.goBack();
    await expect(page).toHaveURL(/\/account\/profile$/);
    await expect(page.getByTestId("own-role")).toBeVisible();
    await page.goForward();
    await expect(page).toHaveURL(new RegExp(`/${role}/dashboard$`));
    await page.addInitScript(() => {
      window.navigationGuestSeen = false;
      new MutationObserver(() => {
        if (document.querySelector('input#phone, nav[aria-label="ورود به هم‌قدم"]')) window.navigationGuestSeen = true;
      }).observe(document, { childList: true, subtree: true });
    });
    let authMutations = 0;
    let refreshes = 0;
    page.on("request", r => {
      if (/\/auth\/session\/(registration|login)\/verify\/|\/auth\/session\/logout\//.test(r.url())) authMutations++;
      if (r.url().endsWith("/auth/session/refresh/")) refreshes++;
    });
    for (const path of ["/", "/sign-in", "/register"]) {
      await page.goto(path);
      await expect(page).toHaveURL(new RegExp(`/${role}/dashboard$`));
      await expect(page.getByTestId("own-role")).toBeVisible();
      expect(await page.evaluate(() => window.navigationGuestSeen)).toBe(false);
    }
    await page.goto("/account/profile");
    await page.reload();
    await expect(page.getByTestId("own-role")).toBeVisible();
    expect(await page.evaluate(() => window.navigationGuestSeen)).toBe(false);
    expect(authMutations).toBe(0);
    expect(refreshes).toBeLessThan(12); // Finite restoration, no redirect/refresh loop.
    expect(original === (await page.context().cookies()).find(c => c.name === "fcp_refresh")?.value).toBe(true);
    const output = resolve(process.env.FCP_PHONE_SCREENSHOT_DIRECTORY || "../docs/verification/v0.1.3/screenshots");
    mkdirSync(output, { recursive: true });
    await page.screenshot({ path: resolve(output, `${role}-profile.png`), fullPage: true });
    await page.getByRole("button", { name: "خروج", exact: true }).click();
    await expect(page).toHaveURL(/\/sign-in$/);
    await expect(page.getByLabel("شمارهٔ همراه", { exact: true })).toBeVisible();
    await page.goBack();
    await expect(page).toHaveURL(/\/sign-in$/);
    await expect(page.getByTestId("own-role")).toHaveCount(0);
    writeFileSync(resolve(output, `${role}-navigation.json`), JSON.stringify({ role, incompletePublicRoutes: true,
      completePublicRoutes: true, logo: true, hardRefresh: true, backForward: true, noGuestFlash: true,
      sameSessionCookie: true, noAuthenticationMutationsDuringNavigation: true, logoutBackDenied: true,
      boundedRefreshes: refreshes, observedUTC: new Date().toISOString() }, null, 2));
  });
}

phoneTest("guest waits for restoration, then logo navigates to public home", async ({ page }) => {
  let release!: () => void;
  let observed!: () => void;
  const held = new Promise<void>(resolve => { release = resolve; });
  const requested = new Promise<void>(resolve => { observed = resolve; });
  await page.route("**/api/v1/auth/session/refresh/", async route => {
    const response = await route.fetch(); observed(); await held; await route.fulfill({ response });
  });
  try {
    await page.goto("/sign-in"); await requested;
    await expect(page.getByRole("main").getByRole("status")).toContainText("در حال بررسی نشست");
    await expect(page.locator("input#phone")).toHaveCount(0);
    await expect(page.getByRole("link", { name: "هم‌قدم، صفحهٔ نخست", exact: true })).toHaveCount(0);
    release();
    await expect(page.getByLabel("شمارهٔ همراه", { exact: true })).toBeVisible();
    await page.unroute("**/api/v1/auth/session/refresh/");
    await page.getByRole("link", { name: "هم‌قدم، صفحهٔ نخست", exact: true }).click();
    await expect(page).toHaveURL(/:8087\/$/);
    await expect(page.getByRole("navigation", { name: "ورود به هم‌قدم" })).toBeVisible();
  } finally { release(); }
});

for (const condition of ["expired-cookie", "revoked-session"] as const) {
  phoneTest(`${condition} cannot restore private or public authenticated routes`, async ({ page, request }) => {
    await registerPublic(page, request, "athlete");
    const cookies = (await page.context().cookies()).filter(c => c.name === "fcp_refresh");
    if (condition === "expired-cookie") {
      await page.context().addCookies(cookies.map(c => ({ ...c, expires: Math.floor(Date.now() / 1000) - 10 })));
    } else {
      const csrf = (await (await page.context().request.get("/api/v1/auth/csrf/")).json()).csrfToken;
      const ended = await page.context().request.post("/api/v1/auth/session/logout/", { data: {}, headers: { "X-CSRFToken": csrf } });
      expect(ended.status()).toBe(204);
      await page.context().addCookies(cookies); // Deliberately replay this fixture's revoked credential; never persisted.
    }
    await page.goto("/account/profile");
    await expect(page).toHaveURL(/\/sign-in$/);
    await expect(page.getByLabel("شمارهٔ همراه", { exact: true })).toBeVisible();
    for (const path of ["/", "/register", "/sign-in"]) {
      await page.goto(path);
      await expect(page).toHaveURL(new RegExp(path === "/" ? "/$" : path + "$"));
      await expect(page.getByTestId("own-role")).toHaveCount(0);
    }
  });
}

phoneTest("restoration outage presents retry without assuming guest identity", async ({ page }) => {
  await page.route("**/api/v1/auth/session/refresh/", route => route.fulfill({ status: 503,
    contentType: "application/json", body: JSON.stringify({ code: "SERVICE_UNAVAILABLE", message: "سرویس موقتاً در دسترس نیست." }) }));
  await page.goto("/register");
  await expect(page.getByRole("main").getByRole("alert")).toContainText("سرویس موقتاً");
  await expect(page.locator("input#phone")).toHaveCount(0);
  await page.unroute("**/api/v1/auth/session/refresh/");
  await page.getByRole("button", { name: "تلاش دوباره", exact: true }).click();
  await expect(page.getByLabel("شمارهٔ همراه", { exact: true })).toBeVisible();
});

phoneTest("obsolete profile restoration cannot overwrite a newer dashboard", async ({ page, request }) => {
  test.setTimeout(45_000);
  await registerPublic(page, request, "athlete");
  await page.getByLabel("نام نمایشی", { exact: true }).fill("آزمون ترتیب نشست");
  await page.getByRole("button", { name: "ذخیره نام", exact: true }).click();
  await expect(page).toHaveURL(/\/athlete\/dashboard$/);
  await expect(page.getByTestId("own-role")).toBeVisible();
  let first = true;
  let release!: () => void;
  let observed!: () => void;
  const held = new Promise<void>(resolve => { release = resolve; });
  const requested = new Promise<void>(resolve => { observed = resolve; });
  await page.route("**/api/v1/me/", async route => {
    if (!first) { await route.continue(); return; }
    first = false; observed(); await held;
    await route.fulfill({ status: 503, contentType: "application/json", body: JSON.stringify({ code: "SERVICE_UNAVAILABLE", message: "سرویس موقتاً در دسترس نیست." }) });
  });
  try {
    await page.getByRole("link", { name: "ویرایش پروفایل", exact: true }).click(); await requested;
    await expect(page.getByRole("link", { name: "هم‌قدم، صفحهٔ نخست", exact: true })).toHaveCount(0);
    await page.goBack();
    await expect(page.getByTestId("own-role")).toBeVisible();
    const response = page.waitForResponse(r => r.url().endsWith("/api/v1/me/") && r.status() === 503);
    release(); await response;
    await page.evaluate(() => new Promise<void>(resolve => requestAnimationFrame(() => requestAnimationFrame(() => resolve()))));
    console.log("Safe obsolete-response diagnostic: dashboard identity visible=" + await page.getByTestId("own-role").isVisible());
    await expect(page.getByTestId("own-role")).toBeVisible();
    await expect(page.getByRole("link", { name: "هم‌قدم، صفحهٔ نخست", exact: true })).toHaveAttribute("href", "/athlete/dashboard");
  } finally { release(); }
});

phoneTest("a guest public tab rechecks after real authentication in a peer tab", async ({ page, request }) => {
  await page.goto("/sign-in");
  await expect(page.getByLabel("شمارهٔ همراه", { exact: true })).toBeVisible();
  const peer = await page.context().newPage();
  try {
    await registerPublic(peer, request, "coach");
    await expect(page).toHaveURL(/\/complete-profile$/, { timeout: 5000 });
    await expect(page.getByTestId("own-role")).toHaveText("مربی");
    await expect(page.locator("input#phone")).toHaveCount(0);
  } finally { await peer.close(); }
});

phoneTest("unmounted profile save cannot replace a later saved name", async ({ page, request }) => {
  await registerPublic(page, request, "athlete");
  await page.getByLabel("نام نمایشی", { exact: true }).fill("نام اولیه آزمون");
  await page.getByRole("button", { name: "ذخیره نام", exact: true }).click();
  await expect(page).toHaveURL(/\/athlete\/dashboard$/);
  await page.getByRole("link", { name: "ویرایش پروفایل", exact: true }).click();
  await expect(page.getByLabel("نام نمایشی", { exact: true })).toBeVisible();
  let first = true;
  let release!: () => void;
  let observed!: () => void;
  const held = new Promise<void>(resolve => { release = resolve; });
  const requested = new Promise<void>(resolve => { observed = resolve; });
  await page.route("**/api/v1/me/profile/", async route => {
    if (!first) { await route.continue(); return; }
    first = false;
    const response = await route.fetch(); observed(); await held; await route.fulfill({ response });
  });
  try {
    await page.getByLabel("نام نمایشی", { exact: true }).fill("نام نخست آزمون");
    await page.getByRole("button", { name: "ذخیره نام", exact: true }).click(); await requested;
    await page.getByRole("link", { name: "هم‌قدم، صفحهٔ نخست", exact: true }).click();
    await expect(page).toHaveURL(/\/athlete\/dashboard$/);
    await page.getByRole("link", { name: "ویرایش پروفایل", exact: true }).click();
    await page.getByLabel("نام نمایشی", { exact: true }).fill("نام نهایی آزمون");
    await page.getByRole("button", { name: "ذخیره نام", exact: true }).click();
    await expect(page.getByTestId("own-name")).toHaveText("نام نهایی آزمون");
    const response = page.waitForResponse(r => r.url().endsWith("/api/v1/me/profile/") && r.status() === 200);
    release(); await response;
    await page.evaluate(() => new Promise<void>(resolve => requestAnimationFrame(() => requestAnimationFrame(() => resolve()))));
    await expect(page.getByTestId("own-name")).toHaveText("نام نهایی آزمون");
    await page.reload();
    await expect(page.getByTestId("own-name")).toHaveText("نام نهایی آزمون");
  } finally { release(); }
});
