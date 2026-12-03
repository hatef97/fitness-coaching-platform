import { test, expect } from "@playwright/test";
import { phase2Fixture, installSyntheticSessions } from "./phase2Synthetic";

const fixture = phase2Fixture();
test.use({ baseURL: "http://localhost:8089", trace: "off", screenshot: "off", reducedMotion: "reduce" });
test.skip(!fixture, "An isolated synthetic fixture is required; a skip is not acceptance");

test("Phase2 request and capacity forms preserve RTL, reflow, keyboard focus and readable actions", async ({ page, context, browser }) => {
  const coachContext = await browser.newContext({ reducedMotion: "reduce" });
  try {
    await installSyntheticSessions(context, coachContext, fixture!);
    const coach = await coachContext.newPage();
    for (const [view, route, label] of [
      [page, `/athlete/engagements/new?coach_id=${fixture!.request_coach.offering_id}&package_id=${fixture!.request_coach.package_id}`, "سن اعلامی (سال)"],
      [coach, "http://localhost:8089/coach/capacity", "ظرفیت کل همکاری"],
    ] as const) {
      await view.goto(route);
      const input = view.getByLabel(label, { exact: true });
      await expect(input).toBeVisible();
      await expect(view.locator("html")).toHaveAttribute("lang", "fa");
      await expect(view.locator("html")).toHaveAttribute("dir", "rtl");
      for (const width of [360, 768, 1440]) {
        await view.setViewportSize({ width, height: 1000 });
        await expect.poll(() => view.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
      }
      await view.locator("body").evaluate(body => { body.style.zoom = "2"; });
      await expect.poll(() => view.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
      await view.locator("body").evaluate(body => { body.style.zoom = ""; });
      await input.focus();
      await view.keyboard.press("Tab");
      const focus = await view.evaluate(() => {
        const element = document.activeElement!;
        const style = getComputedStyle(element);
        return { interactive: element.matches("input,select,textarea,button,a[href]"),
          outline: style.outlineStyle, width: parseFloat(style.outlineWidth), transition: style.transitionDuration };
      });
      expect(focus.interactive).toBe(true);
      expect(focus.outline).not.toBe("none");
      expect(focus.width).toBeGreaterThanOrEqual(2);
      expect(focus.transition).toBe("0s");
      const contrast = await view.locator('button[type="submit"]').evaluate(button => {
        const luminance = (color: string) => {
          const [r, g, b] = color.match(/[\d.]+/g)!.slice(0, 3).map(Number).map(channel => {
            const value = channel / 255;
            return value <= .04045 ? value / 12.92 : ((value + .055) / 1.055) ** 2.4;
          });
          return .2126 * r + .7152 * g + .0722 * b;
        };
        const style = getComputedStyle(button);
        const a = luminance(style.color), b = luminance(style.backgroundColor);
        return (Math.max(a, b) + .05) / (Math.min(a, b) + .05);
      });
      expect(contrast).toBeGreaterThanOrEqual(4.5);
    }
  } finally { await coachContext.close(); }
});
