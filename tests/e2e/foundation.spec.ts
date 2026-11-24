import { expect, test } from "@playwright/test";

test("Persian browser shell calls real same-origin Django CSRF", async ({ page }) => {
  await page.goto("/register");
  await expect(page.locator("html")).toHaveAttribute("lang", "fa");
  await expect(page.locator("html")).toHaveAttribute("dir", "rtl");
  // The redesigned form bootstraps CSRF on demand, not on page mount.
  // Exercise a real browser request without issuing another OTP challenge.
  const response = await page.evaluate(async () => {
    const result = await fetch("/api/v1/auth/csrf/", { credentials: "same-origin" });
    return { status: result.status, origin: new URL(result.url).origin };
  });
  expect(response.status).toBe(200);
  expect(response.origin).toBe(new URL(page.url()).origin);
  await expect(page.getByRole("button", { name: "دریافت کد ثبت‌نام" })).toBeEnabled();
  expect(await page.evaluate(() => Object.keys(localStorage))).toEqual([]);
  expect(await page.evaluate(() => Object.keys(sessionStorage))).toEqual([]);
});

test("gateway rejects hostile Host before forwarding the local inbox", async ({ request }) => {
  const response = await request.get("/_dev/mail/", { headers: { Host: "attacker.invalid" } });
  expect(response.status()).toBe(400);
});

test("unknown public pages remain Persian", async ({ page }) => {
  const response = await page.goto("/this-page-does-not-exist");
  expect(response?.status()).toBe(404);
  await expect(page.getByRole("heading", { name: "این صفحه پیدا نشد" })).toBeVisible();
  await expect(page.getByRole("link", { name: "بازگشت به خانه" })).toBeVisible();
});

test("real routing, cookies and CSRF safeguards hold through Caddy", async ({ request }) => {
  const bootstrap = await request.get("/api/v1/auth/csrf/", { headers: {
    "X-FCP-Client-IP": "forged-not-an-ip", "X-Forwarded-Proto": "https,http",
    "X-Forwarded-For": "203.0.113.9", "Forwarded": "for=203.0.113.9",
  } });
  expect(bootstrap.status()).toBe(200);
  expect(bootstrap.headers()["cache-control"]).toContain("no-store");
  const flags = (bootstrap.headers()["set-cookie"] || "").replace(/fcp_csrf=[^;]+/, "fcp_csrf=[redacted]");
  expect(flags.toLowerCase()).toContain("httponly");
  expect(flags).toContain("SameSite=Strict");
  expect((await request.post("/api/v1/auth/csrf/", { data: {} })).status()).toBe(403);
  expect((await request.get("/admin/login/")).status()).toBe(200);
  expect((await request.get("/admin/accounts/user/", { maxRedirects: 0 })).status()).toBe(403);
  expect((await request.get("/django-static/admin/css/base.css")).status()).toBe(200);
  // CP1-01 deliberately removes inbox access from the phone-demo gateway.
  expect((await request.get("/_dev/mail/" )).status()).toBe(404);
});

for (const size of [{ width: 360, height: 800 }, { width: 768, height: 1024 }, { width: 1440, height: 900 }]) {
  test(`Persian shell fits ${size.width}px and captures real evidence`, async ({ page }) => {
    await page.setViewportSize(size);
    await page.goto("/");
    await expect(page.getByRole("heading", { level: 1 })).toBeVisible();
    await page.evaluate(() => document.fonts.ready);
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBe(true);
    const evidenceDirectory = process.env.FCP_EVIDENCE_DIR || "../docs/verification/p1-001/screenshots";
    await page.screenshot({ path: `${evidenceDirectory}/foundation-${size.width}.png`, fullPage: true });
  });
}
