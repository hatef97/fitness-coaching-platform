import { request as apiRequest } from "@playwright/test";
import { test } from "./browser-fixture";
import { strict as assert } from "node:assert";
import { readFileSync, writeFileSync } from "node:fs";
import { resolve } from "node:path";

test("Administrator Strict cookie is withheld on a real cross-site navigation", async ({ page, context }, testInfo) => {
  assert.equal(process.env.PLAYWRIGHT_NO_COPY_PROMPT, "1");
  assert.equal(process.env.FCP_BASE_URL, "http://localhost:8084");
  const name = process.env.FCP_ADMIN_FIXTURE;
  assert.ok(name && /^[a-f0-9]{32}-fixture\.json$/.test(name));
  const fixture = JSON.parse(readFileSync(resolve("../.local/admin-tests/admin-output", name), "utf8"));
  const target = "http://localhost:8084/admin/security/verify/";
  const independent = await apiRequest.newContext({ baseURL: "http://localhost:8084" });
  const observation: Record<string, unknown> = { browser: testInfo.project.name, stage: "login page" };
  const evidencePath = resolve(`../docs/verification/p1-015/${testInfo.project.name}-${name.slice(0, 32)}-cookie-enforcement-${Date.now()}.json`);
  const save = (stage: string) => { observation.stage = stage; writeFileSync(evidencePath, JSON.stringify(observation, null, 2)); };
  save("login page");
  try {
    observation.loginGetStatus = (await page.goto("/admin/login/"))?.status();
    save("password form");
    await page.locator('[name="username"]').fill(fixture.email);
    await page.locator('[name="password"]').fill(fixture.password);
    save("password submit and verification navigation");
    await Promise.all([page.waitForURL("**/admin/security/verify/"), page.locator('button[type="submit"]').click()]);
    const sameSiteStatus = (await page.goto(target))?.status();
    observation.sameSiteStatus = sameSiteStatus;
    save("native cookie metadata");
    const cookies = (await context.cookies()).map(({ name, path, httpOnly, secure, sameSite }) => ({ name, path, httpOnly, secure, sameSite }));
    const scriptCanSeeAdminCookie = await page.evaluate(() => document.cookie.includes("fcp_admin_session="));
    observation.cookies = cookies;
    observation.scriptCanSeeAdminCookie = scriptCanSeeAdminCookie;
    // Same-site authorization before and after the actual cross-site link is
    // the positive control. Do not modify the native browser's cookie jar.
    save("cross-site source navigation");
    observation.sourceGetStatus = (await page.goto("http://127.0.0.1:8084/"))?.status();
    save("cross-site script navigation");
    const navigating = page.waitForResponse(response => response.url() === target && response.request().isNavigationRequest());
    const [crossSite] = await Promise.all([navigating, page.evaluate(url => { location.assign(url); }, target)]);
    const headers = await crossSite.request().allHeaders();
    const crossSiteStatus = crossSite.status();
    observation.crossSiteStatus = crossSiteStatus;
    save("same-site return control");
    const returnedSameSiteStatus = (await page.goto(target))?.status();
    observation.returnedSameSiteStatus = returnedSameSiteStatus;
    save("independent wire login");
    // A separate HTTP context observes actual wire attributes without changing
    // the browser context whose policy was just exercised.
    const loginPage = await independent.get("/admin/login/");
    const csrf = (await loginPage.text()).match(/name="csrfmiddlewaretoken" value="([^"]+)"/)?.[1];
    assert.ok(csrf);
    const wireLogin = await independent.post("/admin/login/", { maxRedirects: 0,
      form: { username: fixture.email, password: fixture.password, csrfmiddlewaretoken: csrf } });
    const wire = (await wireLogin.headersArray()).filter(header => header.name.toLowerCase() === "set-cookie")
      .map(header => ({ administrator: header.value.startsWith("fcp_admin_session="),
        httpOnly: /HttpOnly/i.test(header.value), strict: /SameSite=Strict/i.test(header.value),
        narrowPath: /Path=\/admin\//i.test(header.value), hostOnly: !/Domain=/i.test(header.value) }));
    const evidence = { browser: testInfo.project.name, cookies, scriptCanSeeAdminCookie,
      sameSiteStatus, crossSiteStatus, returnedSameSiteStatus,
      crossSiteAdminCookiePresent: /(?:^|;\s*)fcp_admin_session=/.test(headers.cookie || ""),
      wireLoginStatus: wireLogin.status(), wire };
    Object.assign(observation, evidence);
    save("security assertions");
    assert.equal(sameSiteStatus, 200);
    assert.equal(returnedSameSiteStatus, 200);
    assert.equal(wireLogin.status(), 302);
    assert.ok(wire.some(cookie => cookie.administrator && cookie.httpOnly && cookie.strict && cookie.narrowPath && cookie.hostOnly));
    assert.equal(scriptCanSeeAdminCookie, false);
    assert.equal(crossSiteStatus, 403);
    assert.equal(evidence.crossSiteAdminCookiePresent, false);
    save("passed");
  } catch (error) {
    observation.errorType = error instanceof Error && ["Error", "AssertionError", "TimeoutError", "TypeError"].includes(error.name) ? error.name : "Other";
    observation.networkError = error instanceof Error ? error.message.match(/net::[A-Z0-9_]+/)?.[0] : undefined;
    if (observation.stage === "login page" && error instanceof Error && error.message.startsWith("page.goto:"))
      observation.precredentialNavigationError = error.message.split("\n")[0].replace(/wss?:\/\/\S+/g, "[private-driver]").replace(/https?:\/\/\S+/g, "[local-url]");
    if (observation.stage === "cross-site script navigation" && error instanceof Error)
      observation.navigationError = error.message.split("\n")[0].replace(/wss?:\/\/\S+/g, "[private-driver]").replace(/https?:\/\/\S+/g, "[local-url]");
    save(String(observation.stage));
    throw new Error("Administrator cookie enforcement check failed at safe stage: " + observation.stage);
  } finally {
    try { if (!page.isClosed()) await page.goto("about:blank"); } catch { /* Closed engine has no DOM to capture. */ }
    await independent.dispose();
  }
});
