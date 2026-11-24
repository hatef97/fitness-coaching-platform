import { test } from "./browser-fixture";
import { strict as assert } from "node:assert";
import { readFileSync, writeFileSync } from "node:fs";
import { resolve } from "node:path";

test("Administrator password bootstrap preserves scoped HttpOnly Strict cookie attributes", async ({ page, context }, testInfo) => {
  assert.equal(process.env.PLAYWRIGHT_NO_COPY_PROMPT, "1");
  assert.equal(process.env.FCP_BASE_URL, "http://localhost:8084");
  const name = process.env.FCP_ADMIN_FIXTURE;
  assert.ok(name && /^[a-f0-9]{32}-fixture\.json$/.test(name));
  const fixture = JSON.parse(readFileSync(resolve("../.local/admin-tests/admin-output", name), "utf8"));
  try {
    await page.goto("/admin/login/");
    await page.locator('[name="username"]').fill(fixture.email);
    await page.locator('[name="password"]').fill(fixture.password);
    const submitted = page.waitForResponse(r => r.request().method() === "POST" && r.url().endsWith("/admin/login/"));
    await page.locator('button[type="submit"]').click();
    const response = await submitted;
    assert.equal(response.status(), 302);
    await page.waitForURL("**/admin/security/verify/");
    const cookies = (await context.cookies()).map(({ name, path, domain, httpOnly, secure, sameSite }) => ({ name, path, domain, httpOnly, secure, sameSite }));
    const header = (await response.headersArray()).find(h => h.name.toLowerCase() === "set-cookie" && h.value.startsWith("fcp_admin_session="))?.value || "";
    const record = { browser: testInfo.project.name, cookies,
      cookieHeader: { present: Boolean(header), httpOnly: /HttpOnly/i.test(header), strict: /SameSite=Strict/i.test(header), narrowPath: /Path=\/admin\//i.test(header), hostOnly: !/Domain=/i.test(header) },
      scriptCanSeeAdminCookie: await page.evaluate(() => document.cookie.includes("fcp_admin_session=")) };
    writeFileSync(resolve(`../docs/verification/p1-015/${testInfo.project.name}-${name.slice(0, 32)}-cookie-attributes.json`), JSON.stringify(record, null, 2));
    assert.ok(record.cookieHeader.present && record.cookieHeader.httpOnly && record.cookieHeader.strict && record.cookieHeader.narrowPath && record.cookieHeader.hostOnly);
    assert.equal(record.scriptCanSeeAdminCookie, false);
    const cookie = cookies.find(value => value.name === "fcp_admin_session");
    assert.ok(cookie?.httpOnly && cookie.sameSite === "Strict" && cookie.path === "/admin/");
  } catch {
    throw new Error("Administrator cookie attribute check failed; only secret-free metadata retained.");
  } finally { await page.goto("about:blank"); }
});
