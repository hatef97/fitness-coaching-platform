import { phoneTest } from "./private-phone-test";
import { test, expect } from "@playwright/test";
import { strict as assert } from "node:assert";
import { mkdirSync, writeFileSync } from "node:fs";
import { resolve } from "node:path";

phoneTest("redesigned entry pages are responsive, keyboard usable and contrast-readable without a disclosed code", async ({ page }) => {
  test.setTimeout(90_000);
  assert.equal(process.env.FCP_PHONE_DEMO_E2E, "1");
  const origin = process.env.FCP_BASE_URL || "http://localhost:8087";
  const output = resolve(process.env.FCP_PHONE_SCREENSHOT_DIRECTORY || "../docs/verification/cp1-01/registration/screenshots/surfaces");
  mkdirSync(output, { recursive: true });
  const observations = [];
  let phoneChallengeRequests = 0;
  page.on("request", request => { if (/\/auth\/(?:registration|login)\/request\/$/.test(new URL(request.url()).pathname)) phoneChallengeRequests++; });
  for (const path of ["/", "/register", "/sign-in"]) {
    await page.goto(origin + path);
    await expect(page.locator("html")).toHaveAttribute("lang", "fa");
    await expect(page.locator("html")).toHaveAttribute("dir", "rtl");
    for (const width of [360, 768, 1440]) {
      await page.setViewportSize({ width, height: width === 360 ? 820 : 1000 });
      await expect.poll(() => page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
      await expect(page.locator("[data-demo-otp]")).toHaveCount(0);
      await page.screenshot({ path: resolve(output, `${path === "/" ? "home" : path.slice(1)}-${width}.png`), fullPage: true });
      observations.push({ path, width, noHorizontalOverflow: true });
    }
    if (path === "/") continue;
    const phone = page.getByLabel("شمارهٔ همراه", { exact: true });
    await expect(phone).toBeEnabled();
    await phone.focus();
    const focus = await phone.evaluate(element => ({ active: element === document.activeElement,
      outlineStyle: getComputedStyle(element).outlineStyle, outlineWidth: getComputedStyle(element).outlineWidth }));
    assert.ok(focus.active && focus.outlineStyle !== "none" && parseFloat(focus.outlineWidth) >= 2);
    await page.keyboard.press("Tab");
    assert.equal(await page.evaluate(() => document.activeElement !== document.body), true);
    const contrast = await page.evaluate(() => {
      function channels(value: string) { return value.match(/[\d.]+/g)!.slice(0, 3).map(Number).map(v => { const x = v / 255; return x <= .04045 ? x / 12.92 : ((x + .055) / 1.055) ** 2.4; }); }
      function luminance(value: string) { const [r, g, b] = channels(value); return .2126 * r + .7152 * g + .0722 * b; }
      function ratio(foreground: string, background: string) { const a = luminance(foreground), b = luminance(background); return (Math.max(a, b) + .05) / (Math.min(a, b) + .05); }
      function background(element: Element) { let node: Element | null = element; while (node) { const color = getComputedStyle(node).backgroundColor; if (color !== "rgba(0, 0, 0, 0)" && color !== "transparent") return color; node = node.parentElement; } return "rgb(255,255,255)"; }
      const button = document.querySelector('button[type="submit"]')!;
      const buttonStyle = getComputedStyle(button);
      const guidance = document.querySelector("#phone-guidance")!;
      const heading = document.querySelector("h1")!;
      return { button: ratio(buttonStyle.color, buttonStyle.backgroundColor), guidance: ratio(getComputedStyle(guidance).color, background(guidance)),
        heading: ratio(getComputedStyle(heading).color, background(heading)) };
    });
    assert.ok(contrast.button >= 4.5 && contrast.guidance >= 4.5 && contrast.heading >= 4.5);
    observations.push({ path, keyboardFocus: focus, measuredContrast: contrast });
    await phone.fill("invalid-number");
    await page.getByRole("button", { name: path === "/register" ? "دریافت کد ثبت‌نام" : "دریافت کد ورود", exact: true }).click();
    await expect(phone).toHaveAttribute("aria-invalid", "true");
    await expect(page.locator("#request-error")).not.toBeEmpty();
    await expect(page.locator("[data-demo-otp]")).toHaveCount(0);
    await page.screenshot({ path: resolve(output, `${path.slice(1)}-validation.png`), fullPage: true });
    await page.locator("body").evaluate(body => { body.style.zoom = "2"; });
    await expect.poll(() => page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
    await page.locator("body").evaluate(body => { body.style.zoom = ""; });
  }
  assert.equal(phoneChallengeRequests, 0);
  writeFileSync(resolve(output, "surface-observations.json"), JSON.stringify({ observations, actualNetworkPhoneChallengesRequested: phoneChallengeRequests,
    scope: "Entry pages only; authenticated layouts tested separately; text/button samples, not comprehensive WCAG certification", observedUTC: new Date().toISOString() }, null, 2));
});
