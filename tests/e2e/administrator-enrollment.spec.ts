import { test } from "@playwright/test";
import { strict as assert } from "node:assert";
import { execFileSync } from "node:child_process";
import { readFileSync, mkdirSync } from "node:fs";
import { resolve } from "node:path";

test("controlled Administrator enrollment requires password, grant and authenticator", async ({ page, context }, testInfo) => {
  assert.equal(process.env.PLAYWRIGHT_NO_COPY_PROMPT, "1");
  assert.equal(process.env.FCP_BASE_URL, "http://localhost:8084");
  const name = process.env.FCP_ADMIN_FIXTURE;
  assert.ok(name && /^[a-f0-9]{32}-fixture\.json$/.test(name));
  const directory = resolve("../.local/admin-tests/admin-output");
  const fixture = JSON.parse(readFileSync(resolve(directory, name), "utf8"));
  const grant = JSON.parse(readFileSync(resolve(directory, fixture.grant_file), "utf8"));
  const screenshots = resolve("../docs/verification/p1-012/screenshots", testInfo.project.name);
  mkdirSync(screenshots, { recursive: true });
  let stage = "password screen";
  try {
    const login = await page.goto("/admin/login/");
    assert.equal(login?.status(), 200);
    await page.locator('[name="username"]').fill(fixture.email);
    await page.locator('[name="password"]').fill(fixture.password);
    await Promise.all([page.waitForURL("**/admin/security/verify/"), page.locator('button[type="submit"]').click()]);
    stage = "password-only denial";
    assert.equal((await page.goto("/admin/"))?.status(), 403);
    await page.goto("/admin/security/enroll/");
    await page.screenshot({ path: resolve(screenshots, "grant-required.png"), fullPage: true });
    stage = "grant submission";
    await page.locator('[name="grant"]').fill(grant.grant);
    await page.locator('button[type="submit"]').click();
    await page.locator("[data-private-secret]").waitFor();
    const manualSecret = (await page.locator("[data-private-secret]").textContent())?.trim();
    assert.ok(manualSecret && /^[A-Z2-7]{32}$/.test(manualSecret));
    assert.ok((await page.locator("[data-private-qr]").getAttribute("src"))?.startsWith("data:image/svg+xml"));
    assert.equal(await page.locator("html").getAttribute("dir"), "rtl");
    await page.screenshot({ path: resolve(screenshots, "pending-authenticator-masked.png"), fullPage: true,
      mask: [page.locator("[data-private-secret]"), page.locator("[data-private-qr]")] });
    stage = "authenticator confirmation";
    const token = execFileSync("uv", ["run", "--project", "../backend", "--frozen", "python", "../tests/e2e/totp-fixture.py"],
      { input: manualSecret, encoding: "utf8", stdio: ["pipe", "pipe", "pipe"] });
    await page.locator('[name="code"]').fill(token);
    await page.locator('button[type="submit"]').click();
    await page.locator("[data-private-recovery]").waitFor();
    const codes = await page.locator("[data-private-recovery] code").allTextContents();
    assert.equal(codes.length, 10);
    assert.equal(new Set(codes).size, 10);
    assert.ok(codes.every(code => /^[a-f0-9]{32}$/.test(code)));
    await page.screenshot({ path: resolve(screenshots, "initial-recovery-masked.png"), fullPage: true,
      mask: [page.locator("[data-private-recovery]")] });
    stage = "verified access and no redisclosure";
    assert.equal((await page.goto("/admin/"))?.status(), 200);
    await page.screenshot({ path: resolve(screenshots, "verified-administration.png"), fullPage: true });
    assert.equal((await page.goto("/admin/security/enroll/"))?.status(), 403);
    const cookies = await context.cookies();
    const session = cookies.find(cookie => cookie.name === "fcp_admin_session");
    assert.ok(session?.httpOnly && session.sameSite === "Strict" && session.path === "/admin/");
    assert.equal(cookies.some(cookie => cookie.name === "fcp_refresh"), false);
  } catch {
    // Locator call logs can contain fill values. Do not attach private DOM or
    // propagate those errors into ordinary test/report artifacts.
    throw new Error("Administrator enrollment failed at safe stage: " + stage);
  } finally {
    await page.goto("about:blank");
  }
});
