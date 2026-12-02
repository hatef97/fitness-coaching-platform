import { test } from "@playwright/test";
import { strict as assert } from "node:assert";
import { execFileSync } from "node:child_process";
import { readFileSync, mkdirSync } from "node:fs";
import { basename, resolve } from "node:path";

test("Phase2 Administrator uses password and MFA for explicit read-only commercial projections", async ({ page, context }) => {
  test.skip(!process.env.FCP_PHASE2_ADMIN_FIXTURE, "Requires isolated synthetic Administrator fixture");
  test.setTimeout(90_000);
  let stage = "isolated fixture validation";
  try {
    assert.equal(process.env.FCP_BASE_URL, "http://localhost:8089");
    const fixturePath = resolve(process.env.FCP_PHASE2_ADMIN_FIXTURE!);
    const fixture = JSON.parse(readFileSync(fixturePath, "utf8"));
    assert.equal(fixture.purpose, "phase2-isolated-browser-synthetic");
    assert.equal(fixture.environment, "phase2-test");
    assert.equal(fixture.base_url, "http://localhost:8089");
    assert.ok(fixture.administrator && fixture.admin_proof);
    stage = "real password and partial-MFA denial";
    await page.goto("/admin/login/");
    await page.locator('[name="username"]').fill(fixture.administrator.email);
    await page.locator('[name="password"]').fill(fixture.administrator.password);
    await Promise.all([page.waitForURL("**/admin/security/verify/"), page.locator('button[type="submit"]').click()]);
    assert.equal((await page.goto("/admin/finance/invoice/"))?.status(), 403);
    await page.goto("/admin/security/verify/");
    stage = "actual fresh TOTP verification";
    const code = execFileSync("docker", ["exec", "-i", "fcp-p2-test-backend_browser-1", "python", "-c",
      "import sys,base64; from django_otp.oath import totp; sys.stdout.write(f'{totp(base64.b32decode(sys.stdin.read().strip())):06d}')"],
      { input: fixture.administrator.totp_secret, encoding: "utf8", stdio: ["pipe", "pipe", "pipe"] });
    await page.locator('[name="code"]').fill(code);
    await Promise.all([page.waitForURL("**/admin/"), page.locator('button[type="submit"]').click()]);
    stage = "permission-controlled read-only lists";
    for (const route of ["engagements/engagement", "finance/invoice", "finance/paymentattempt", "finance/providerevent",
      "finance/ledgerposting", "finance/refundobligation", "engagements/workitem", "security_audit/businessauditevent"]) {
      assert.equal((await page.goto(`/admin/${route}/`))?.status(), 200);
      assert.equal(await page.locator('[name="action"], .addlink').count(), 0);
    }
    stage = "commercial and financial detail privacy";
    const screenshots = resolve("../docs/verification/p2-015/screenshots", `run-${Date.now()}`);
    mkdirSync(screenshots, { recursive: true });
    for (const [kind, route] of [
      ["commercial", `/admin/engagements/engagement/${fixture.admin_proof.engagement_id}/change/`],
      ["invoice", `/admin/finance/invoice/${fixture.admin_proof.invoice_id}/change/`],
    ]) {
      assert.equal((await page.goto(route))?.status(), 200);
      assert.equal(await page.locator('[name="_save"], [name="state"], [name="amount_irr"], [name="private_reason"]').count(), 0);
      const body = await page.locator("body").innerText();
      assert.equal(body.includes("ارزیابی مصنوعی خصوصی برای آزمون مدیریت"), false);
      assert.equal(body.includes("جزئیات مصنوعی محرمانهٔ لغو"), false);
      await page.screenshot({ path: resolve(screenshots, `${kind}.png`), fullPage: true });
    }
    stage = "private models, static boundary and mutation denial";
    for (const route of ["assessments/assessmentsection", "assessments/consentgrant", "security_audit/event",
      "finance/mocktransaction", "admin_security/admintotpdevice"]) {
      assert.equal((await page.request.get(`/admin/${route}/`)).status(), 404);
    }
    const stylesheet = await page.request.get("/django-static/admin/css/base.css");
    assert.equal(stylesheet.status(), 200);
    assert.ok(stylesheet.headers()["content-type"]?.includes("text/css"));
    assert.equal(await page.locator('link[rel="stylesheet"][href="/django-static/admin/css/base.css"]').count(), 1);
    assert.equal(await page.locator("body").evaluate(body => getComputedStyle(body).fontFamily.includes("sans-serif")), true);
    assert.equal((await page.request.get(`/django-static/${basename(fixturePath)}`)).status(), 404);
    assert.equal((await page.request.get("/api/v1/me/")).status(), 401);
    const cookies = await context.cookies();
    const csrf = cookies.find(cookie => cookie.name === "fcp_csrf")?.value;
    assert.ok(csrf);
    assert.equal((await page.request.post(`/admin/finance/invoice/${fixture.admin_proof.invoice_id}/change/`,
      { form: { amount_irr: "1" }, headers: { "X-CSRFToken": csrf } })).status(), 403);
    stage = "real logout invalidates Administrator access";
    await page.goto("/admin/");
    await Promise.all([page.waitForURL("**/admin/login/"), page.getByRole("button", { name: "خروج", exact: true }).click()]);
    assert.equal((await page.request.get("/admin/finance/invoice/")).status(), 403);
  } catch {
    // Never let passwords, TOTP values or private response bodies reach reporters.
    throw new Error("Phase2 Administration failed at safe stage: " + stage);
  } finally {
    await page.goto("about:blank");
  }
});
