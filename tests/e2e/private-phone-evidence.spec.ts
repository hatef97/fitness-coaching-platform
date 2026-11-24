import { expect, test } from "@playwright/test";
import { strict as assert } from "node:assert";
import { runPrivatePhoneFlow } from "./private-phone-test";

test("strict locator diagnostics cannot escape a private phone-flow boundary", async ({ page }) => {
  // Nonsecret sentinel, not an OTP/challenge. This deliberately exercises the
  // real Playwright strict-locator error that can include matching DOM text.
  await page.setContent('<p role="status">message</p><aside data-private-otp><output data-demo-otp>PRIVATE_EVIDENCE_SENTINEL</output></aside>');
  let error: unknown;
  try {
    await runPrivatePhoneFlow(page, async () => { await expect(page.getByRole("status")).toContainText("message"); });
  } catch (failure) { error = failure; }
  const safe = error instanceof Error && error.message === "Private phone browser regression failed; action details omitted" &&
    !error.stack?.includes("PRIVATE_EVIDENCE_SENTINEL");
  assert.ok(safe, "Only a generic error may reach ordinary evidence");
  await expect(page.locator("[data-private-otp]")).toHaveCount(0);
  assert.equal(page.url(), "about:blank");
});

test("a closed private page still returns only the safe failure", async ({ page }) => {
  await page.close();
  let safe = false;
  try { await runPrivatePhoneFlow(page, async () => { throw new Error("PRIVATE_EVIDENCE_SENTINEL"); }); }
  catch (error) { safe = error instanceof Error && error.message === "Private phone browser regression failed; action details omitted"; }
  assert.ok(safe);
});
