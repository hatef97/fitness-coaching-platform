import { phoneTest } from "./private-phone-test";
import { expect, test, type Page } from "@playwright/test";
import { strict as assert } from "node:assert";
import { mkdirSync, writeFileSync } from "node:fs";
import { resolve } from "node:path";
import { registerPublic } from "./public-account";
import { execFileSync } from "node:child_process";
import { readFileSync } from "node:fs";

type Observation = { view: string; width: number; zoomScale: number; effectiveCssWidth: number; noOverflow: boolean;
  sampledText: number; lowestContrast: number; reducedMotionViolations: number; unlabeledInputs: number };

async function observe(page: Page, view: string, observations: Observation[]) {
  await page.emulateMedia({ reducedMotion: "reduce" });
  await expect(page.locator("[data-demo-otp]")).toHaveCount(0);
  const metrics = await page.context().newCDPSession(page);
  for (const width of [360, 768, 1440]) {
    for (const zoomScale of [1, 2]) {
      // Model full-page zoom's CSS viewport and pixel scale together. CSS zoom
      // alone does not reevaluate media queries and is not equivalent reflow.
      const effectiveCssWidth = Math.floor(width / zoomScale);
      await page.setViewportSize({ width: effectiveCssWidth, height: Math.floor(1000 / zoomScale) });
      await metrics.send("Emulation.setDeviceMetricsOverride", { width: effectiveCssWidth,
        height: Math.floor(1000 / zoomScale), deviceScaleFactor: zoomScale, mobile: false });
      const values = await page.evaluate(() => {
        function luminance(value: string) {
          const [r, g, b] = value.match(/[\d.]+/g)!.slice(0, 3).map(Number).map(v => {
            const c = v / 255; return c <= .04045 ? c / 12.92 : ((c + .055) / 1.055) ** 2.4;
          });
          return .2126 * r + .7152 * g + .0722 * b;
        }
        function background(element: Element): string {
          for (let node: Element | null = element; node; node = node.parentElement) {
            const color = getComputedStyle(node).backgroundColor;
            if (color !== "transparent" && color !== "rgba(0, 0, 0, 0)") return color;
          }
          return "rgb(255,255,255)";
        }
        const samples = Array.from(document.querySelectorAll("main h1,main h2,main p,main label,main dt,main dd,main a,main button"))
          .filter(element => element.getClientRects().length && element.textContent?.trim() &&
            !element.closest('[aria-hidden="true"]') && !(element instanceof HTMLButtonElement && element.disabled))
          .map(element => {
            const style = getComputedStyle(element);
            const a = luminance(style.color), b = luminance(background(element));
            const ratio = (Math.max(a, b) + .05) / (Math.min(a, b) + .05);
            const large = parseFloat(style.fontSize) >= 24 || parseFloat(style.fontSize) >= 18.66 && Number(style.fontWeight) >= 700;
            return { ratio, required: large ? 3 : 4.5 };
          });
        const motion = Array.from(document.querySelectorAll("main *")).filter(element => {
          const style = getComputedStyle(element);
          return style.animationName !== "none" || style.transitionDuration.split(",").some(v => parseFloat(v) > 0);
        }).length;
        const unlabeled = Array.from(document.querySelectorAll<HTMLInputElement>('main input:not([type="hidden"])'))
          .filter(input => !input.labels?.length && !input.getAttribute("aria-label")).length;
        return { noOverflow: document.documentElement.scrollWidth <= innerWidth,
          viewport: innerWidth, documentWidth: document.documentElement.scrollWidth,
          overflowElements: Array.from(document.querySelectorAll("body *")).filter(element => {
            const rect = element.getBoundingClientRect(); return rect.width && (rect.right > innerWidth + 1 || rect.left < -1);
          }).slice(0, 10).map(element => ({ tag: element.tagName, className: String(element.className),
            width: Math.round(element.getBoundingClientRect().width) })),
          sampledText: samples.length, lowestContrast: Math.min(...samples.map(s => s.ratio)),
          lowContrast: samples.filter(s => s.ratio < s.required).length,
          reducedMotionViolations: motion, unlabeledInputs: unlabeled };
      });
      if (!values.noOverflow || !values.sampledText || values.lowContrast || values.reducedMotionViolations || values.unlabeledInputs) {
        console.log("Safe rendered surface metrics: " + JSON.stringify({ view, width, zoomScale, ...values }));
      }
      assert.ok(values.noOverflow, `Overflow in ${view} at ${width}px / zoom-equivalent${zoomScale}`);
      assert.ok(values.sampledText > 0 && values.lowContrast === 0, `Computed text contrast in ${view}`);
      assert.equal(values.reducedMotionViolations, 0);
      assert.equal(values.unlabeledInputs, 0);
      observations.push({ view, width, zoomScale, effectiveCssWidth, noOverflow: values.noOverflow,
        sampledText: values.sampledText, lowestContrast: values.lowestContrast,
        reducedMotionViolations: values.reducedMotionViolations, unlabeledInputs: values.unlabeledInputs });
    }
  }
  await metrics.detach();
  await page.setViewportSize({ width: 1440, height: 1000 });
  if (view === "profile-saving") return; // Disabled saving controls are not focus targets.
  const mainControls = page.locator('main input:not([type="hidden"]):enabled,main button:enabled,main a[href]');
  const control = await mainControls.count() ? mainControls.first() : page.locator("header a,header button:enabled").first();
  await control.focus();
  await page.keyboard.press("Shift+Tab");
  await page.keyboard.press("Tab");
  const keyboard = await page.evaluate(() => {
    const active = document.activeElement;
    if (!active || active === document.body) return false;
    const style = getComputedStyle(active);
    return style.outlineStyle !== "none" && parseFloat(style.outlineWidth) >= 2;
  });
  if (!keyboard) console.log("Safe keyboard observation: " + view + " focus ring not observed");
  if (view !== "profile-saving") assert.ok(keyboard, `Keyboard focus in ${view}`);
}

for (const role of ["athlete", "coach"] as const) {
  phoneTest(`${role} authenticated completion/profile/dashboard states satisfy rendered accessibility checks`, async ({ page, request }) => {
    test.setTimeout(90_000);
    const observations: Observation[] = [];
    let stage = "session setup";
    const profileOnly = process.env.FCP_LAYOUT_PROFILE_ONLY === "1";
    try {
    if (role === "athlete" && process.env.FCP_LAYOUT_SESSION_FIXTURE === "1") {
      const approval = JSON.parse(readFileSync(resolve("../docs/verification/cp1-01/cumulative/human-review.json"), "utf8"));
      assert.equal(approval.status, "passed-human-review");
      const material = JSON.parse(execFileSync("docker", ["exec", "-i", "-e", "FCP_LAYOUT_TEST_SETUP=1",
        "fcp-p1001-phone-demo-backend-1", "python", "-", "ATHLETE", approval.approval_recorded_utc, profileOnly ? "complete" : "incomplete",
        readFileSync(resolve("../.local/phone-demo/synthetic-phones.json"), "utf8")], {
          input: readFileSync(resolve("../tests/e2e/layout-session-fixture.py"), "utf8"),
          encoding: "utf8", timeout: 10_000, stdio: ["pipe", "pipe", "pipe"] }));
      await page.context().addCookies([{ name: "fcp_refresh", value: material.refresh,
        domain: "localhost", path: "/api/v1/auth/session/", httpOnly: true, sameSite: "Strict", secure: false }]);
      await page.goto(profileOnly ? "/account/profile" : "/complete-profile");
      await expect(page.getByTestId("own-phone")).toBeVisible();
    } else await registerPublic(page, request, role);
    if (!profileOnly) {
    stage = "completion empty";
    await observe(page, "completion-empty", observations);
    await page.getByRole("button", { name: "ذخیره نام", exact: true }).click();
    await expect(page.getByLabel("نام نمایشی", { exact: true })).toHaveAttribute("aria-invalid", "true");
    stage = "completion validation"; await observe(page, "completion-validation", observations);
    await page.getByLabel("نام نمایشی", { exact: true }).fill("کاربر بررسی دسترسی");
    await page.getByRole("button", { name: "ذخیره نام", exact: true }).click();
    await expect(page).toHaveURL(new RegExp(`/${role}/dashboard$`));
    stage = "dashboard"; await observe(page, "dashboard", observations);
    await page.getByRole("link", { name: "ویرایش پروفایل", exact: true }).click();
    await expect(page.getByLabel("نام نمایشی", { exact: true })).toHaveValue("کاربر بررسی دسترسی");
    }
    stage = "profile"; await observe(page, "profile", observations);
    let release!: () => void;
    let observed!: () => void;
    let finished!: () => void;
    const held = new Promise<void>(resolve => { release = resolve; });
    const pending = new Promise<void>(resolve => { observed = resolve; });
    const handled = new Promise<void>(resolve => { finished = resolve; });
    let fulfilled = false;
    await page.route("**/api/v1/me/profile/", async route => {
      try {
        observed(); await held; await route.continue(); fulfilled = true;
      } catch { /* Inspect only the safe boolean below, never route/body details. */ }
      finally { finished(); }
    });
    try {
      stage = "start saving";
      await page.getByLabel("نام نمایشی", { exact: true }).fill("کاربر بررسی پایدار");
      await page.getByRole("button", { name: "ذخیره نام", exact: true }).click();
      await pending;
      await expect(page.locator('form[aria-busy="true"]')).toBeVisible();
      stage = "saving rendered"; await observe(page, "profile-saving", observations);
    } finally { release(); await handled; await page.unroute("**/api/v1/me/profile/"); }
    assert.ok(fulfilled, "Held test response was not delivered");
    stage = "saved feedback"; await expect(page.getByText("نام ذخیره شد.", { exact: true })).toBeVisible();
    await observe(page, "profile-saved", observations);
    let releaseRead!: () => void;
    let readObserved!: () => void;
    let readFinished!: () => void;
    const heldRead = new Promise<void>(resolve => { releaseRead = resolve; });
    const reading = new Promise<void>(resolve => { readObserved = resolve; });
    const readHandled = new Promise<void>(resolve => { readFinished = resolve; });
    await page.route("**/api/v1/me/", async route => {
      try { readObserved(); await heldRead; await route.continue(); }
      finally { readFinished(); }
    });
    try {
      stage = "account loading"; await page.reload(); await reading;
      await expect(page.getByTestId("own-phone")).toHaveCount(0);
      await observe(page, "loading-account", observations);
    } finally { releaseRead(); await readHandled; await page.unroute("**/api/v1/me/"); }
    await expect(page.getByTestId("own-phone")).toBeVisible();
    await page.route("**/api/v1/me/", route => route.fulfill({ status: 503, contentType: "application/json",
      body: JSON.stringify({ code: "SERVICE_UNAVAILABLE", message: "سرویس موقتاً در دسترس نیست." }) }));
    stage = "unavailable error"; await page.reload();
    await expect(page.getByTestId("own-phone")).toHaveCount(0);
    await expect(page.getByRole("button", { name: "تلاش دوباره", exact: true })).toBeVisible();
    await observe(page, "unavailable-error", observations);
    await page.unroute("**/api/v1/me/");
    await page.reload(); await expect(page.getByTestId("own-phone")).toBeVisible();
    await page.getByRole("button", { name: "خروج", exact: true }).click();
    await expect(page).toHaveURL(/\/sign-in$/);
    const output = resolve(process.env.FCP_ACCESSIBILITY_OUTPUT || "../docs/verification/p1-019/authenticated-surfaces");
    mkdirSync(output, { recursive: true });
    writeFileSync(resolve(output, `${role}.json`), JSON.stringify({ role, observedUTC: new Date().toISOString(), observations,
      sessionSetup: role === "athlete" && process.env.FCP_LAYOUT_SESSION_FIXTURE === "1" ?
        "Privileged local fixture for an alreadyOTP-confirmed synthetic account created in019; layout-only, NOTOTP/login evidence; noaccountcreate/reset or ratelimit mutation" : "Real public OTP registration",
      scope: "Actual authenticated pages and empty/validation/saving/saved/loading/unavailable states; full-page200%zoom-equivalent reflow with half CSSviewport/doublepixel scale, computed contrast and keyboard/reducedmotion. Stable enabled controls receive keyboard checks; saving form controls are correctly disabled. Controlled readfailure503 is a negative fixture, not a healthybackend result. Not literalChromeUIzoom, pixel/OCR, assistive-technology or exhaustiveWCAGcertification. OTP/credentials never retained." }, null, 2));
    } catch {
      console.log("Safe layout failure stage: " + stage);
      throw new Error("Layout verification failed; private details omitted");
    }
  });
}
