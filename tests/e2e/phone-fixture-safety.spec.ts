import { test, expect } from "@playwright/test";
import { strict as assert } from "node:assert";
import { freshSyntheticPhone, clearPrivateCodeDOM, requirePhoneDemo } from "./phone-fixture";
import { registerPublic, loginPublic } from "./public-account";

test.afterEach(async ({ context }) => { await clearPrivateCodeDOM(context); });

test("phone fixtures refuse automatic failure-snapshot capture before any request", async () => {
  const previous = process.env.PLAYWRIGHT_NO_COPY_PROMPT;
  try {
    delete process.env.PLAYWRIGHT_NO_COPY_PROMPT;
    let rejected = false;
    try { requirePhoneDemo(); } catch { rejected = true; }
    assert.ok(rejected, "Private browser fixtures must require disabled automatic snapshots");
  } finally { process.env.PLAYWRIGHT_NO_COPY_PROMPT = previous; }
});

for (const mode of ["registration", "login"] as const) {
  test(`${mode} helper failure removes private DOM and omits original action details`, async ({ page, request }) => {
    requirePhoneDemo();
    // Privacy/transport fixture only: this public dummy is not a real backend
    // challenge and cannot authenticate. Real flows are verified separately.
    await page.route(`**/api/v1/auth/${mode}/request/`, route => route.fulfill({ status: 202,
      contentType: "application/json", body: JSON.stringify({ message: "Privacy fixture only",
        challenge_id: crypto.randomUUID(), expires_in: 300, demo_mode: true, demo_otp: "00000000" }) }));
    await page.route(`**/api/v1/auth/session/${mode}/verify/`, route => route.fulfill({ status: 400,
      contentType: "application/json", body: JSON.stringify({ code: "OTP_INVALID_OR_EXPIRED", message: "Privacy fixture rejection" }) }));
    let rejected = false;
    let safe = false;
    try {
      if (mode === "registration") await registerPublic(page, request, "athlete");
      else await loginPublic(page, request, freshSyntheticPhone());
    } catch (error) {
      rejected = true;
      safe = error instanceof Error && error.message === "Private phone fixture failed; action details omitted";
    }
    assert.ok(rejected);
    await expect(page.locator("[data-demo-otp]")).toHaveCount(0);
    assert.ok(safe, "Only the safe fixture error may reach ordinary reporters");
  });
}
