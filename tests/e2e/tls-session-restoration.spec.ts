import { phoneTest } from "./private-phone-test";
import { expect, test } from "@playwright/test";
import { registerPublic } from "./public-account";

// Deliberately limited to an isolated local CA. This verifies HTTPS transport
// and Secure cookie behavior, not public CA trust or production deployment.
test.use({ baseURL: "https://localhost:8087", ignoreHTTPSErrors: true });

phoneTest("local TLS delivers narrowly scoped Secure cookies and restores without rotation", async ({ page, request }) => {
  test.setTimeout(60_000);
  expect(process.env.FCP_LOCAL_TLS_TEST).toBe("1");
  expect(process.env.FCP_PHONE_DEMO_E2E).toBe("1");
  expect(process.env.FCP_BASE_URL).toBe("https://localhost:8087");
  const phone = await registerPublic(page, request, "athlete");
  const before = (await page.context().cookies()).find(c => c.name === "__Secure-fcp_refresh");
  expect(Boolean(before && before.secure && before.httpOnly && before.sameSite === "Strict" &&
    before.path === "/api/v1/auth/session/" && before.domain === "localhost")).toBe(true);
  expect(await page.evaluate(() => document.cookie.includes("fcp_refresh"))).toBe(false);
  const sent: { refresh: boolean; me: boolean; csrf: boolean } = { refresh: false, me: false, csrf: false };
  page.on("request", async outgoing => {
    if (!outgoing.url().includes("/api/v1/")) return;
    const headers = await outgoing.allHeaders();
    const hasRefresh = /(?:^|;\s*)__Secure-fcp_refresh=/.test(headers.cookie || "");
    if (outgoing.url().endsWith("/auth/session/refresh/")) sent.refresh = hasRefresh;
    if (outgoing.url().endsWith("/me/")) sent.me = hasRefresh;
    if (outgoing.url().endsWith("/auth/csrf/")) sent.csrf = hasRefresh;
  });
  const response = page.waitForResponse(r => r.url().endsWith("/auth/session/refresh/"));
  await page.reload();
  expect((await response).status()).toBe(200);
  await expect(page.getByTestId("own-phone")).toHaveText(phone);
  expect(sent).toEqual({ refresh: true, me: false, csrf: false });
  const after = (await page.context().cookies()).find(c => c.name === "__Secure-fcp_refresh");
  expect(Boolean(before && after && before.value === after.value && before.expires === after.expires)).toBe(true);
  expect(await page.evaluate(() => [Object.keys(localStorage), Object.keys(sessionStorage)])).toEqual([[], []]);
  const forbidden = await page.evaluate(async () => {
    const r = await fetch("/api/v1/auth/session/refresh/", { method: "POST", credentials: "same-origin",
      headers: { "Content-Type": "application/json" }, body: "{}" });
    return { status: r.status, code: (await r.json()).code };
  });
  expect(forbidden).toEqual({ status: 403, code: "CSRF_FAILED" });
  await page.screenshot({ path: `${process.env.FCP_SCREENSHOT_DIRECTORY || "../docs/verification/p1-009/screenshots/tls"}/secure-restored-account.png`, fullPage: true });
  const ended = page.waitForResponse(r => r.url().endsWith("/api/v1/auth/session/logout/"));
  await page.getByRole("button", { name: "خروج", exact: true }).click();
  const logout = await ended;
  expect(logout.status()).toBe(204);
  const deletion = (await logout.headersArray()).find(h => h.name.toLowerCase() === "set-cookie" && h.value.startsWith("__Secure-fcp_refresh="))?.value || "";
  // Only the fixed deletion attributes are observed; cookie values are never output.
  expect(Boolean(/Max-Age=0/i.test(deletion) && /HttpOnly/i.test(deletion) && /Secure/i.test(deletion) &&
    /SameSite=Strict/i.test(deletion) && /Path=\/api\/v1\/auth\/session\//i.test(deletion))).toBe(true);
  await expect(page).toHaveURL(/\/sign-in$/);
  expect((await page.context().cookies()).some(c => c.name === "__Secure-fcp_refresh")).toBe(false);
});
