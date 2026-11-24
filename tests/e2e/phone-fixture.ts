import { strict as assert } from "node:assert";
import { execFileSync } from "node:child_process";
import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { expect, type Page, type BrowserContext } from "@playwright/test";

const reserved = new Set<string>();

export function requirePhoneDemo() {
  assert.equal(process.env.PLAYWRIGHT_NO_COPY_PROMPT, "1", "Automatic private page snapshots must be disabled");
  assert.equal(process.env.FCP_PHONE_DEMO_E2E, "1");
  const origin = new URL(process.env.FCP_BASE_URL || "http://localhost:8087");
  assert.ok(["localhost", "127.0.0.1"].includes(origin.hostname) && origin.port === "8087");
  assert.ok(origin.protocol === "http:" || origin.protocol === "https:" && process.env.FCP_LOCAL_TLS_TEST === "1");
}

export function freshSyntheticPhone(): string {
  requirePhoneDemo();
  const manifest = JSON.parse(readFileSync(resolve("../.local/phone-demo/synthetic-phones.json"), "utf8"));
  assert.equal(manifest.purpose, "local-university-demo-synthetic-only");
  const used = execFileSync("docker", ["exec", "-e", "PGOPTIONS=-c default_transaction_read_only=on",
    "fcp-p1001-phone-demo-postgres-1", "psql", "-X", "-q", "-t", "-A", "-U", "fcp_app", "-d", "fcp_phone_demo",
    "-c", "SELECT phone FROM accounts_user WHERE phone IS NOT NULL UNION SELECT phone FROM public_auth_otpchallenge WHERE channel='PHONE_DEMO'"],
  { encoding: "utf8", timeout: 10_000, stdio: ["ignore", "pipe", "pipe"] }).split(/\r?\n/).map(value => value.trim());
  const phone = manifest.synthetic_numbers.find((value: unknown) => typeof value === "string" && /^\+989[0-9]{9}$/.test(value) && !used.includes(value) && !reserved.has(value));
  assert.equal(typeof phone, "string", "A fresh explicitly allowlisted synthetic identity is required");
  reserved.add(phone);
  return phone;
}

export async function prepareDemoCode(page: Page) {
  try {
    await expect(page.locator("[data-demo-otp]")).toBeVisible();
    const code = (await page.locator("[data-demo-otp]").textContent())?.trim();
    if (typeof code !== "string" || !/^[0-9]{8}$/.test(code)) throw new Error("Missing challenge");
    await page.getByLabel("کد تأیید", { exact: true }).fill(code);
  } catch {
    await clearPrivateCodeDOM(page.context());
    throw new Error("Private demo-code entry failed; secret values omitted");
  }
}

export async function clearPrivateCodeDOM(context: BrowserContext) {
  for (const page of context.pages()) {
    await page.evaluate(() => {
      document.querySelectorAll("[data-private-otp]").forEach(element => element.remove());
      document.querySelectorAll<HTMLInputElement>('input[autocomplete="one-time-code"]').forEach(input => { input.value = ""; });
    }).catch(() => {});
  }
}
