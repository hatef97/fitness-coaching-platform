import { phoneTest } from "./private-phone-test";
﻿import { expect, test } from "@playwright/test";
import { registerPublic } from "./public-account";

phoneTest("reload restores the edited owned dashboard through CSRF, refresh and me", async ({ page, request }) => {
  test.setTimeout(60_000);
  const phone = await registerPublic(page, request, "athlete");
  await page.getByLabel("نام نمایشی", { exact: true }).fill("سارا پایدار");
  await page.getByRole("button", { name: "ذخیره نام" }).click();
  await expect(page).toHaveURL(/\/athlete\/dashboard$/);
  await expect(page.getByTestId("own-name")).toHaveText("سارا پایدار");
  const before = (await page.context().cookies()).find(c => c.name === "fcp_refresh");
  expect(before?.httpOnly).toBe(true);
  const calls: string[] = [];
  page.on("request", r => {
    if (r.url().endsWith("/api/v1/auth/csrf/")) calls.push("csrf");
    if (r.url().endsWith("/api/v1/auth/session/refresh/")) calls.push("refresh");
    if (r.url().endsWith("/api/v1/me/")) calls.push("me");
  });
  await page.reload();
  await expect(page.getByTestId("own-name")).toHaveText("سارا پایدار");
  await expect(page.getByTestId("own-phone")).toHaveText(phone);
  expect(calls.filter(x => x === "refresh")).toHaveLength(1);
  expect(calls.indexOf("csrf")).toBeLessThan(calls.indexOf("refresh"));
  expect(calls.indexOf("refresh")).toBeLessThan(calls.indexOf("me"));
  const after = (await page.context().cookies()).find(c => c.name === "fcp_refresh");
  // Compare privately without printing either credential on failure.
  expect(Boolean(before && after && before.value === after.value && before.expires === after.expires)).toBe(true);
  expect(await page.evaluate(() => [Object.keys(localStorage), Object.keys(sessionStorage)])).toEqual([[], []]);
  expect(await page.evaluate(async () => (await indexedDB.databases()).map(db => db.name))).toEqual([]);
  await page.route("**/api/v1/auth/session/refresh/", route => route.fulfill({
    status: 503, contentType: "application/json",
    body: JSON.stringify({ code: "SERVICE_UNAVAILABLE", message: "سرویس موقتاً در دسترس نیست." }),
  }));
  await page.reload();
  await expect(page.getByRole("main").getByRole("alert")).toContainText("در دسترس نیست");
  await expect(page.getByTestId("own-phone")).toHaveCount(0);
  await expect(page.getByRole("button", { name: "تلاش دوباره" })).toBeVisible();
  await page.unroute("**/api/v1/auth/session/refresh/");
  await page.getByRole("button", { name: "تلاش دوباره" }).click();
  await expect(page.getByTestId("own-name")).toHaveText("سارا پایدار");
  const beforeExpiredRefreshes = calls.filter(x => x === "refresh").length;
  let expiredResponses = 0;
  await page.route("**/api/v1/me/", async route => {
    if (expiredResponses++ === 0) await route.fulfill({ status: 401, contentType: "application/json",
      body: JSON.stringify({ code: "ACCESS_TOKEN_EXPIRED", message: "زمان دسترسی پایان یافته است." }) });
    else await route.continue();
  });
  await page.getByRole("link", { name: "ویرایش پروفایل" }).click();
  await expect.poll(() => calls.filter(x => x === "refresh").length).toBe(beforeExpiredRefreshes + 1);
  await expect(page.getByLabel("نام نمایشی", { exact: true })).toHaveValue("سارا پایدار");
  await page.unroute("**/api/v1/me/");
  const beforeConcurrent = calls.filter(x => x === "refresh").length;
  let release!: () => void;
  const held = new Promise<void>(resolve => { release = resolve; });
  let patchExpired = false;
  let readExpired = false;
  await page.route("**/api/v1/auth/session/refresh/", async route => {
    await held;
    await route.continue();
  });
  await page.route("**/api/v1/me/profile/", async route => {
    if (!patchExpired) {
      patchExpired = true;
      await route.fulfill({ status: 401, contentType: "application/json",
        body: JSON.stringify({ code: "ACCESS_TOKEN_EXPIRED", message: "زمان دسترسی پایان یافته است." }) });
    } else await route.continue();
  });
  await page.route("**/api/v1/me/", async route => {
    if (!readExpired) {
      readExpired = true;
      await route.fulfill({ status: 401, contentType: "application/json",
        body: JSON.stringify({ code: "ACCESS_TOKEN_EXPIRED", message: "زمان دسترسی پایان یافته است." }) });
    } else await route.continue();
  });
  const saved = Promise.race([
    page.waitForResponse(r => r.url().endsWith("/api/v1/me/profile/") && r.status() !== 401).then(r => r.status()),
    page.waitForEvent("requestfailed", { predicate: r => r.url().endsWith("/api/v1/me/profile/") }).then(() => 0),
  ]);
  try {
    await page.getByLabel("نام نمایشی", { exact: true }).fill("سارا همزمان");
    await page.getByRole("button", { name: "ذخیره نام" }).click();
    await expect.poll(() => patchExpired).toBe(true);
    await page.getByRole("link", { name: "بازگشت به داشبورد" }).click();
    await expect.poll(() => readExpired).toBe(true);
    release();
    expect(await saved).toBe(200);
    await expect(page.getByTestId("own-phone")).toHaveText(phone);
    expect(calls.filter(x => x === "refresh")).toHaveLength(beforeConcurrent + 1);
  } finally {
    release();
    await page.unroute("**/api/v1/auth/session/refresh/");
    await page.unroute("**/api/v1/me/profile/");
    await page.unroute("**/api/v1/me/");
  }
  await page.reload();
  await expect(page.getByTestId("own-name")).toHaveText("سارا همزمان");
  await page.getByRole("link", { name: "ویرایش پروفایل" }).click();
  await expect(page.getByLabel("نام نمایشی", { exact: true })).toHaveValue("سارا همزمان");
  const beforeDeniedRefreshes = calls.filter(x => x === "refresh").length;
  await page.route("**/api/v1/me/", route => route.fulfill({ status: 401, contentType: "application/json",
    body: JSON.stringify({ code: "ACCESS_TOKEN_EXPIRED", message: "زمان دسترسی پایان یافته است." }) }));
  await page.getByRole("link", { name: "بازگشت به داشبورد" }).click();
  await expect(page).toHaveURL(/\/sign-in$/);
  expect(calls.filter(x => x === "refresh")).toHaveLength(beforeDeniedRefreshes + 1);
  await expect(page.getByTestId("own-phone")).toHaveCount(0);
});

phoneTest("missing refresh returns an anonymous protected visit to sign-in", async ({ page }) => {
  await page.goto("/account/profile");
  await expect(page).toHaveURL(/\/sign-in$/);
  await expect(page.getByTestId("own-phone")).toHaveCount(0);
});

phoneTest("refresh reacquires rotated CSRF proof once before reporting anonymous", async ({ page }) => {
  let refreshes = 0;
  let bootstraps = 0;
  page.on("request", r => { if (r.url().endsWith("/api/v1/auth/csrf/")) bootstraps++; });
  await page.route("**/api/v1/auth/session/refresh/", async route => {
    if (refreshes++ === 0) await route.fulfill({ status: 403, contentType: "application/json",
      body: JSON.stringify({ code: "CSRF_FAILED", message: "درخواست معتبر نیست." }) });
    else await route.continue();
  });
  await page.goto("/account/profile");
  await expect.poll(() => refreshes, { timeout: 20_000 }).toBe(2);
  await expect(page).toHaveURL(/\/sign-in$/, { timeout: 20_000 });
  expect(bootstraps).toBe(2);
});

phoneTest("repeated CSRF rejection is bounded and exposes a retry without private content", async ({ page }) => {
  let refreshes = 0;
  await page.route("**/api/v1/auth/session/refresh/", route => {
    refreshes++;
    return route.fulfill({ status: 403, contentType: "application/json",
      body: JSON.stringify({ code: "CSRF_FAILED", message: "درخواست معتبر نیست." }) });
  });
  await page.goto("/account/profile");
  await expect(page.getByRole("button", { name: "تلاش دوباره" })).toBeVisible({ timeout: 20_000 });
  expect(refreshes).toBe(2);
  await expect(page.getByTestId("own-phone")).toHaveCount(0);
});

