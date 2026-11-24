import { expect, test } from "./browser-fixture";
import { strict as assert } from "node:assert";
import { execFileSync } from "node:child_process";
import { readFileSync, mkdirSync, writeFileSync } from "node:fs";
import { resolve } from "node:path";

test("operator resets revoke old Administrator sessions and require the correct second factor", async ({ page, context }, testInfo) => {
  test.setTimeout(120_000);
  assert.equal(process.env.PLAYWRIGHT_NO_COPY_PROMPT, "1");
  const professorDemo = process.env.FCP_PROFESSOR_DEMO === "1";
  const phoneDemo = process.env.FCP_PHONE_DEMO_E2E === "1";
  assert.ok(!(professorDemo && phoneDemo));
  assert.equal(process.env.FCP_BASE_URL, phoneDemo ? "http://localhost:8087" : professorDemo ? "http://localhost:8086" : "http://localhost:8084");
  const name = process.env.FCP_ADMIN_FIXTURE;
  assert.ok(name && /^[a-f0-9]{32}-fixture\.json$/.test(name));
  const root = resolve("..");
  const environment = phoneDemo ? "phone-demo" : professorDemo ? "professor-demo" : "admin-tests";
  const directory = resolve(root, `.local/${environment}/admin-output`);
  const evidence = resolve(root, phoneDemo ? "docs/verification/cp1-01/cumulative" : professorDemo ? "docs/verification/p1-017" : "docs/verification/p1-015");
  const fixture = JSON.parse(readFileSync(resolve(directory, name), "utf8"));
  const initial = JSON.parse(readFileSync(resolve(directory, fixture.grant_file), "utf8"));
  assert.ok(fixture.reset_operator_store_file && fixture.replacement_password);
  const screenshots = resolve(process.env.FCP_SCREENSHOT_DIRECTORY || "../docs/verification/p1-015/screenshots", testInfo.project.name);
  mkdirSync(screenshots, { recursive: true });
  let stage = "new synthetic enrollment";
  const layouts: unknown[] = [];
  let presentedMaterial: { totp_secret: string; recovery_codes: string[] } | undefined;
  const passwordLogin = async (password: string) => {
    await page.goto("/admin/login/");
    await page.locator('[name="username"]').fill(fixture.email);
    await page.locator('[name="password"]').fill(password);
    await Promise.all([page.waitForURL("**/admin/security/verify/"), page.locator('button[type="submit"]').click()]);
  };
  const tokenFor = (secret: string) => execFileSync("uv",
    ["run", "--project", "../backend", "--frozen", "python", "../tests/e2e/totp-fixture.py"],
    { input: secret, encoding: "utf8", stdio: ["pipe", "pipe", "pipe"] });
  const enroll = async (grant: string) => {
    await page.goto("/admin/security/enroll/");
    await page.locator('[name="grant"]').fill(grant);
    await page.locator('button[type="submit"]').click();
    const secret = (await page.locator("[data-private-secret]").textContent())?.trim();
    assert.ok(secret && /^[A-Z2-7]{32}$/.test(secret));
    await page.locator('[name="code"]').fill(tokenFor(secret));
    await page.locator('button[type="submit"]').click();
    await page.locator("[data-private-recovery]").waitFor();
    const codes = await page.locator("[data-private-recovery] code").allTextContents();
    assert.ok(codes.length === 10 && codes.every(code => /^[a-f0-9]{32}$/.test(code)));
    // Only the newly created isolated professor fixture retains its own initial
    // presentation for subsequent human authenticator/demo participation.
    if (professorDemo || phoneDemo) presentedMaterial = { totp_secret: secret, recovery_codes: codes };
    await page.goto("/admin/");
    return codes;
  };
  const reset = (action: "password" | "mfa") => {
    const mounted = resolve(root, "tests/e2e/reset-admin-fixture.py").replaceAll("\\", "/");
    execFileSync("uv", ["run", "--project", "backend", "--frozen", "python", "scripts/record-verification.py",
      resolve(evidence, `${testInfo.project.name}-${name.slice(0, 32)}-${action}-browser-command.json`), "--",
      "docker", "compose", "--env-file", `.local/${environment}/compose.env`, "-f", "infra/compose.yaml",
      ...(phoneDemo ? ["-f", "infra/compose.phone-demo.yaml"] : []), "-f", "infra/compose.admin.yaml",
      ...(phoneDemo ? ["-f", "infra/compose.phone-admin.yaml"] : []), "-f", "infra/compose.operator-store.yaml", "--profile", "operations",
      "run", "--rm", ...(professorDemo ? ["--env", "FCP_DEMO_FIXTURES_ENABLED=1"] : []), "--volume", `${mounted}:/checks/reset-admin-fixture.py:ro`, "operations", "python",
      "/checks/reset-admin-fixture.py", name, action], { cwd: root, encoding: "utf8", timeout: 45_000,
        env: { ...process.env, FCP_OPERATOR_STORE_FILE: fixture.reset_operator_store_file.replaceAll("\\", "/") },
        stdio: ["ignore", "pipe", "pipe"] });
  };
  const currentCookie = async () => {
    const cookie = (await context.cookies()).find(value => value.name === "fcp_admin_session");
    assert.ok(cookie?.httpOnly && cookie.sameSite === "Strict" && cookie.path === "/admin/");
    return cookie.value;
  };
  try {
    await passwordLogin(fixture.password);
    const oldCodes = await enroll(initial.grant);
    const originalCookie = await currentCookie();
    stage = "operator password reset and old-session rejection";
    reset("password");
    assert.equal((await page.request.get("/admin/accounts/user/", { headers: { Cookie: `fcp_admin_session=${originalCookie}` } })).status(), 403);
    await passwordLogin(fixture.replacement_password);
    assert.equal((await page.request.get("/admin/accounts/user/")).status(), 403);
    await page.screenshot({ path: resolve(screenshots, "password-reset-factor-required.png"), fullPage: true });
    await page.getByRole("link", { name: "استفاده از کد بازیابی اضطراری", exact: true }).click();
    await page.locator('[name="code"]').fill(oldCodes[0]);
    await Promise.all([page.waitForURL("**/admin/"), page.locator('button[type="submit"]').click()]);
    assert.equal((await page.request.get("/admin/accounts/user/")).status(), 200);
    const passwordResetCookie = await currentCookie();
    stage = "operator MFA reset and old-factor rejection";
    reset("mfa");
    for (const cookie of [originalCookie, passwordResetCookie]) {
      assert.equal((await page.request.get("/admin/accounts/user/", { headers: { Cookie: `fcp_admin_session=${cookie}` } })).status(), 403);
    }
    await passwordLogin(fixture.replacement_password);
    await page.getByRole("link", { name: "راه‌اندازی برنامهٔ رمزساز با مجوز اپراتور", exact: true }).waitFor();
    await page.screenshot({ path: resolve(screenshots, "mfa-reset-enrollment-required.png"), fullPage: true });
    await page.goto("/admin/security/verify/?factor=recovery");
    await page.locator('[name="code"]').fill(oldCodes[1]);
    await page.locator('button[type="submit"]').click();
    await page.getByRole("alert").waitFor();
    assert.equal(await page.locator('[name="code"]').inputValue(), "");
    assert.equal((await page.request.get("/admin/accounts/user/")).status(), 403);
    stage = "controlled new enrollment and real permitted access";
    const replacementGrant = JSON.parse(readFileSync(resolve(directory, fixture.reset_grant_file), "utf8"));
    await enroll(replacementGrant.grant);
    stage = "recovered Administration and public boundary statuses";
    assert.equal((await page.goto("/admin/accounts/user/"))?.status(), 200);
    assert.equal((await page.request.get("/api/v1/me/")).status(), 401);
    assert.equal((await page.request.get("/admin/security/enroll/")).status(), 403);
    for (const width of [360, 768, 1440]) {
      stage = `recovered read-only responsive layout ${width}`;
      await page.setViewportSize({ width, height: width === 360 ? 800 : 1024 });
      layouts.push(await page.evaluate(() => ({ viewport: innerWidth, documentWidth: document.documentElement.scrollWidth,
        boxes: ["body", "#container", "#main", "#content", "#content-main", "#changelist", "#changelist-form", "#result_list", ".results", ".paginator", "#header", "#nav-sidebar", "#changelist-filter"].flatMap(selector => {
          const element = document.querySelector(selector);
          if (!element) return [];
          const box = element.getBoundingClientRect();
          return [{ selector, left: box.left, right: box.right, width: box.width, scrollWidth: element.scrollWidth,
            clientWidth: element.clientWidth, overflowX: getComputedStyle(element).overflowX }];
        }) })));
      writeFileSync(resolve(evidence, `${testInfo.project.name}-${name.slice(0, 32)}-layout.json`), JSON.stringify(layouts, null, 2));
      // Resize rendering can settle after the viewport command. Preserve the
      // same no-page-overflow invariant, with an observable bounded wait.
      await expect.poll(() => page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
      await page.screenshot({ path: resolve(screenshots, `recovered-read-only-${width}.png`), fullPage: true });
    }
    stage = "final verified-session logout";
    await page.goto("/admin/");
    await Promise.all([page.waitForURL("**/admin/login/"), page.getByRole("button", { name: "خروج", exact: true }).click()]);
    if (professorDemo || phoneDemo) {
      assert.ok(presentedMaterial);
      writeFileSync(resolve(directory, name.replace("-fixture.json", "-demo-access.json")), JSON.stringify({
        purpose: "New isolated synthetic professor demonstration only; never publish these secrets",
        email: fixture.email, password: fixture.replacement_password, ...presentedMaterial,
      }), { flag: "wx", mode: 0o600 });
    }
  } catch {
    throw new Error("Operator recovery failed at safe stage: " + stage);
  } finally { await page.goto("about:blank"); }
});
