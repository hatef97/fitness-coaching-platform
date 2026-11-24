import { test } from "@playwright/test";
import { strict as assert } from "node:assert";
import { execFileSync } from "node:child_process";
import { readFileSync, mkdirSync } from "node:fs";
import { resolve } from "node:path";

test("returning Administrator uses password and a fresh authenticator step for read-only access", async ({ page, context }, testInfo) => {
  test.setTimeout(90_000);
  assert.equal(process.env.PLAYWRIGHT_NO_COPY_PROMPT, "1");
  assert.equal(process.env.FCP_BASE_URL, "http://localhost:8084");
  const name = process.env.FCP_ADMIN_FIXTURE;
  assert.ok(name && /^[a-f0-9]{32}-fixture\.json$/.test(name));
  const directory = resolve("../.local/admin-tests/admin-output");
  const fixture = JSON.parse(readFileSync(resolve(directory, name), "utf8"));
  const grant = JSON.parse(readFileSync(resolve(directory, fixture.grant_file), "utf8"));
  const screenshots = resolve(process.env.FCP_SCREENSHOT_DIRECTORY || "../docs/verification/p1-013/screenshots", testInfo.project.name);
  mkdirSync(screenshots, { recursive: true });
  let stage = "controlled initial enrollment";
  const passwordLogin = async () => {
    await page.goto("/admin/login/");
    await page.locator('[name="username"]').fill(fixture.email);
    await page.locator('[name="password"]').fill(fixture.password);
    await Promise.all([page.waitForURL("**/admin/security/verify/"), page.locator('button[type="submit"]').click()]);
  };
  const tokenFor = (secret: string) => execFileSync("uv",
    ["run", "--project", "../backend", "--frozen", "python", "../tests/e2e/totp-fixture.py"],
    { input: secret, encoding: "utf8", stdio: ["pipe", "pipe", "pipe"] });
  try {
    await passwordLogin();
    await page.goto("/admin/security/enroll/");
    await page.locator('[name="grant"]').fill(grant.grant);
    await page.locator('button[type="submit"]').click();
    const secret = (await page.locator("[data-private-secret]").textContent())?.trim();
    assert.ok(secret && /^[A-Z2-7]{32}$/.test(secret));
    const firstCode = tokenFor(secret);
    await page.locator('[name="code"]').fill(firstCode);
    await page.locator('button[type="submit"]').click();
    await page.locator("[data-private-recovery]").waitFor();
    await page.goto("/admin/");
    await Promise.all([page.waitForURL("**/admin/login/"), page.getByRole("button", { name: "خروج", exact: true }).click()]);
    stage = "returning partial session";
    await passwordLogin();
    assert.equal((await page.goto("/admin/accounts/user/"))?.status(), 403);
    assert.equal((await page.goto("/admin/api-schema/"))?.status(), 403);
    await page.goto("/admin/security/verify/");
    await page.locator('[name="code"]').fill(firstCode);
    await page.locator('button[type="submit"]').click();
    assert.ok(page.url().endsWith("/admin/security/verify/"));
    stage = "fresh authenticator step";
    // Real server time and django-otp; no clock/token bypass or limiter reset.
    await new Promise(resolveWait => setTimeout(resolveWait, 31_000 - Date.now() % 30_000));
    await page.locator('[name="code"]').fill(tokenFor(secret));
    await Promise.all([page.waitForURL("**/admin/"), page.locator('button[type="submit"]').click()]);
    stage = "read-only accounts and gated documentation";
    assert.equal((await page.goto("/admin/accounts/user/"))?.status(), 200);
    for (const width of [360, 768, 1440]) {
      await page.setViewportSize({ width, height: width === 360 ? 800 : 1024 });
      assert.equal(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), true);
      await page.screenshot({ path: resolve(screenshots, `read-only-accounts-${width}.png`), fullPage: true });
    }
    assert.equal((await page.goto(`/admin/accounts/user/${grant.user_id}/change/`))?.status(), 200);
    assert.equal(await page.locator('[name="password"], [name="is_superuser"], [name="user_permissions"]').count(), 0);
    const cookies = await context.cookies();
    const csrf = cookies.find(cookie => cookie.name === "fcp_csrf")?.value;
    assert.ok(csrf);
    assert.equal((await page.request.post(`/admin/accounts/user/${grant.user_id}/change/`,
      { form: { email: "forbidden@example.test", is_superuser: "on" }, headers: { "X-CSRFToken": csrf } })).status(), 403);
    const schema = await page.request.get("/admin/api-schema/");
    assert.equal(schema.status(), 200);
    assert.ok((await schema.json()).paths["/api/v1/me/"]);
    assert.equal((await page.request.get("/admin/api-docs/")).status(), 200);
    assert.equal((await page.request.get("/api/v1/me/")).status(), 401);
    stage = "logout invalidates the previous browser proof";
    const session = cookies.find(cookie => cookie.name === "fcp_admin_session");
    assert.ok(session?.httpOnly && session.path === "/admin/" && session.sameSite === "Strict");
    await page.goto("/admin/");
    await Promise.all([page.waitForURL("**/admin/login/"), page.getByRole("button", { name: "خروج", exact: true }).click()]);
    assert.equal((await page.request.get("/admin/accounts/user/", { headers: { Cookie: `fcp_admin_session=${session.value}` } })).status(), 403);
    await page.screenshot({ path: resolve(screenshots, "signed-out.png"), fullPage: true });
  } catch {
    throw new Error("Returning Administration failed at safe stage: " + stage);
  } finally {
    await page.goto("about:blank");
  }
});
