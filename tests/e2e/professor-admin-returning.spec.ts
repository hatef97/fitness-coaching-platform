import { expect, test } from "@playwright/test";
import { strict as assert } from "node:assert";
import { execFileSync } from "node:child_process";
import { readFileSync, mkdirSync, writeFileSync } from "node:fs";
import { resolve } from "node:path";

test("retained synthetic professor authenticator supports returning MFA and protected Swagger", async ({ page }) => {
  test.setTimeout(75_000);
  const phoneDemo = process.env.FCP_PHONE_DEMO_E2E === "1";
  assert.equal(process.env.FCP_BASE_URL, phoneDemo ? "http://localhost:8087" : "http://localhost:8086");
  if (!phoneDemo) assert.equal(process.env.FCP_PROFESSOR_DEMO, "1");
  assert.equal(process.env.PLAYWRIGHT_NO_COPY_PROMPT, "1");
  const name = process.env.FCP_ADMIN_FIXTURE;
  assert.ok(name && /^[a-f0-9]{32}-fixture\.json$/.test(name));
  const privateName = name.replace("-fixture.json", "-demo-access.json");
  const material = JSON.parse(readFileSync(resolve(phoneDemo ? "../.local/phone-demo/admin-output" : "../.local/professor-demo/admin-output", privateName), "utf8"));
  let stage = "dedicated password partial session";
  const stageFile = resolve(`../docs/verification/${phoneDemo ? "cp1-01/cumulative" : "p1-017"}/returning-${name.slice(0, 32)}-${Date.now()}-stages.json`);
  const saveStage = (next: string) => {
    stage = next;
    writeFileSync(stageFile, JSON.stringify({ stage, observed_utc: new Date().toISOString() }));
  };
  try {
    saveStage(stage);
    await page.goto("/admin/login/");
    await page.locator('[name="username"]').fill(material.email);
    await page.locator('[name="password"]').fill(material.password);
    await Promise.all([page.waitForURL("**/admin/security/verify/"), page.locator('button[type="submit"]').click()]);
    assert.equal((await page.request.get("/admin/accounts/user/")).status(), 403);
    saveStage("fresh natural authenticator step");
    // Do not replay the enrollment step or advance the server/test clock.
    await new Promise(resolve => setTimeout(resolve, 30_000 - Date.now() % 30_000 + 150));
    const code = execFileSync("uv", ["run", "--project", "../backend", "--frozen", "python", "../tests/e2e/totp-fixture.py"],
      { input: material.totp_secret, encoding: "utf8", stdio: ["pipe", "pipe", "pipe"] });
    await page.locator('[name="code"]').fill(code);
    await Promise.all([page.waitForURL("**/admin/"), page.locator('button[type="submit"]').click()]);
    saveStage("permitted read-only account and protected real API documentation");
    assert.equal((await page.request.get("/admin/accounts/user/")).status(), 200);
    const schema = await page.request.get("/admin/api-schema/");
    assert.equal(schema.status(), 200);
    assert.ok((await schema.json()).paths["/api/v1/auth/session/refresh/"]);
    const screenshots = resolve(process.env.FCP_SCREENSHOT_DIRECTORY || "../docs/verification/p1-017/screenshots/professor-returning");
    mkdirSync(screenshots, { recursive: true });
    // A focused real read-only result is legible on A4; an entire tall list
    // shrinks every row. Capture no factor, password, OTP or session proof.
    await page.setViewportSize({ width: 1000, height: 700 });
    await page.goto(`/admin/accounts/user/?q=${encodeURIComponent(material.email)}`);
    await expect(page.locator("#result_list tbody tr")).toHaveCount(1);
    await page.locator("#result_list tbody tr a").first().click();
    await expect(page).toHaveURL(/\/admin\/accounts\/user\/[^/]+\/change\//);
    await expect(page.locator('input[type="password"]')).toHaveCount(0);
    await page.screenshot({ path: resolve(screenshots, "read-only-synthetic-admin.png"), fullPage: true });
    await page.setViewportSize({ width: 1440, height: 900 });
    assert.equal((await page.goto("/admin/api-docs/"))?.status(), 200);
    await expect(page.locator("#swagger-ui")).toBeVisible();
    await page.screenshot({ path: resolve(screenshots, "permitted-swagger.png"), fullPage: true });
    await page.goto("/admin/");
    await Promise.all([page.waitForURL("**/admin/login/"), page.getByRole("button", { name: "خروج", exact: true }).click()]);
    assert.equal((await page.request.get("/admin/accounts/user/")).status(), 403);
    saveStage("passed");
  } catch {
    saveStage(stage);
    throw new Error("Professor returning Administrator failed at safe stage: " + stage);
  } finally {
    try { if (!page.isClosed()) await page.goto("about:blank"); }
    catch { /* Preserve the original safe failure if the engine was closed. */ }
  }
});
