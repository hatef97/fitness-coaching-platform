import { test } from "@playwright/test";
import { strict as assert } from "node:assert";
import { execFileSync } from "node:child_process";
import { readFileSync, mkdirSync } from "node:fs";
import { resolve } from "node:path";

test("Administrator recovery requires password, consumes once and keeps the shared gate", async ({ page }, testInfo) => {
  test.setTimeout(90_000);
  assert.equal(process.env.PLAYWRIGHT_NO_COPY_PROMPT, "1");
  assert.equal(process.env.FCP_BASE_URL, "http://localhost:8084");
  const name = process.env.FCP_ADMIN_FIXTURE;
  assert.ok(name && /^[a-f0-9]{32}-fixture\.json$/.test(name));
  const directory = resolve("../.local/admin-tests/admin-output");
  const fixture = JSON.parse(readFileSync(resolve(directory, name), "utf8"));
  const grant = JSON.parse(readFileSync(resolve(directory, fixture.grant_file), "utf8"));
  const screenshots = resolve(process.env.FCP_SCREENSHOT_DIRECTORY || "../docs/verification/p1-014/screenshots", testInfo.project.name);
  mkdirSync(screenshots, { recursive: true });
  let stage = "password and controlled enrollment";
  const passwordLogin = async () => {
    await page.goto("/admin/login/");
    await page.locator('[name="username"]').fill(fixture.email);
    await page.locator('[name="password"]').fill(fixture.password);
    await Promise.all([page.waitForURL("**/admin/security/verify/"), page.locator('button[type="submit"]').click()]);
  };
  const logout = async () => {
    await page.goto("/admin/");
    await Promise.all([page.waitForURL("**/admin/login/"), page.getByRole("button", { name: "خروج", exact: true }).click()]);
  };
  try {
    assert.equal((await page.goto("/admin/security/verify/?factor=recovery"))?.status(), 403);
    await passwordLogin();
    await page.goto("/admin/security/enroll/");
    await page.locator('[name="grant"]').fill(grant.grant);
    await page.locator('button[type="submit"]').click();
    const secret = (await page.locator("[data-private-secret]").textContent())?.trim();
    assert.ok(secret && /^[A-Z2-7]{32}$/.test(secret));
    const token = execFileSync("uv", ["run", "--project", "../backend", "--frozen", "python", "../tests/e2e/totp-fixture.py"],
      { input: secret, encoding: "utf8", stdio: ["pipe", "pipe", "pipe"] });
    await page.locator('[name="code"]').fill(token);
    await page.locator('button[type="submit"]').click();
    await page.locator("[data-private-recovery]").waitFor();
    const codes = await page.locator("[data-private-recovery] code").allTextContents();
    assert.ok(codes.length === 10 && codes.every(code => /^[a-f0-9]{32}$/.test(code)));
    await logout();
    stage = "password then emergency factor";
    await passwordLogin();
    await page.getByRole("link", { name: "استفاده از کد بازیابی اضطراری", exact: true }).click();
    assert.equal(await page.locator('[name="code"]').getAttribute("type"), "password");
    assert.equal(await page.locator("html").getAttribute("dir"), "rtl");
    assert.equal(await page.locator("html").getAttribute("lang"), "fa");
    assert.equal((await page.request.post("/admin/security/verify/", { form: { factor: "recovery", code: codes[0] } })).status(), 403);
    for (const width of [360, 768, 1440]) {
      await page.setViewportSize({ width, height: width === 360 ? 800 : 1024 });
      assert.equal(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), true);
      // Capture before entering any recovery credential; no mask substitutes
      // for evidence of the public, empty emergency-factor screen.
      await page.screenshot({ path: resolve(screenshots, `recovery-empty-${width}.png`), fullPage: true });
    }
    await page.locator('[name="code"]').fill(codes[0]);
    await Promise.all([page.waitForURL("**/admin/"), page.locator('button[type="submit"]').click()]);
    stage = "permitted read-only access and no redisclosure";
    assert.equal((await page.goto("/admin/accounts/user/"))?.status(), 200);
    assert.equal((await page.request.get("/admin/api-docs/")).status(), 200);
    assert.equal((await page.request.get("/api/v1/me/")).status(), 401);
    assert.equal((await page.request.get("/admin/security/enroll/")).status(), 403);
    const html = await page.content();
    assert.ok(codes.every(code => !html.includes(code)));
    await logout();
    stage = "reuse rejection and another unused code";
    await passwordLogin();
    await page.getByRole("link", { name: "استفاده از کد بازیابی اضطراری", exact: true }).click();
    await page.locator('[name="code"]').fill(codes[0]);
    await page.locator('button[type="submit"]').click();
    await page.getByRole("alert").waitFor();
    assert.equal(await page.locator('[name="code"]').inputValue(), "");
    assert.equal(await page.locator('[name="code"]').getAttribute("aria-invalid"), "true");
    const errorId = await page.locator('[name="code"]').getAttribute("aria-describedby");
    assert.ok(errorId && await page.locator(`[id="${errorId}"][role="alert"]`).isVisible());
    assert.equal((await page.request.get("/admin/accounts/user/")).status(), 403);
    await page.screenshot({ path: resolve(screenshots, "reused-code-rejected.png"), fullPage: true });
    // Honor the real device throttle without changing clocks or limiter keys.
    await new Promise(resolveWait => setTimeout(resolveWait, 1100));
    await page.locator('[name="code"]').fill(codes[1]);
    await Promise.all([page.waitForURL("**/admin/"), page.locator('button[type="submit"]').click()]);
    assert.equal((await page.request.get("/admin/accounts/user/")).status(), 200);
    await logout();
  } catch {
    // Locator call logs may include fill values. Keep all secrets in private
    // memory, suppress private DOM/errors and publish only a safe stage.
    throw new Error("Administrator recovery failed at safe stage: " + stage);
  } finally { await page.goto("about:blank"); }
});
