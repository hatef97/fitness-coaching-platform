import type { Page, APIRequestContext, BrowserContext, Browser, TestInfo } from "@playwright/test";
import { test } from "./browser-fixture";
import { clearPrivateCodeDOM, requirePhoneDemo } from "./phone-fixture";

type PhoneFixtures = {
  page: Page; request: APIRequestContext; context: BrowserContext; browser: Browser;
  browserName: "chromium" | "firefox" | "webkit"; baseURL: string | undefined;
};

export async function runPrivatePhoneFlow<T>(page: Page, action: () => Promise<T>): Promise<T> {
  try {
    return await action();
  } catch {
    await clearPrivateCodeDOM(page.context());
    await page.goto("about:blank").catch(() => {});
    // Playwright strict locator diagnostics can embed matching DOM, even with
    // automatic page snapshots disabled. Never propagate the original error.
    throw new Error("Private phone browser regression failed; action details omitted");
  }
}

export function phoneTest(title: string, body: (fixtures: PhoneFixtures, info: TestInfo) => Promise<void>) {
  test(title, async ({ page, request, context, browser, browserName, baseURL }, info) => {
    await runPrivatePhoneFlow(page, async () => {
      requirePhoneDemo();
      await body({ page, request, context, browser, browserName, baseURL }, info);
    });
  });
}
