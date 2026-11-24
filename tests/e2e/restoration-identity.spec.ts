import { phoneTest } from "./private-phone-test";
import { expect, test } from "@playwright/test";
import { registerPublic } from "./public-account";

for (const role of ["athlete", "coach"] as const) {
  phoneTest(`${role} retains incomplete and completed gates after cookie restoration`, async ({ page, request }) => {
    test.setTimeout(60_000);
    const phone = await registerPublic(page, request, role);
    await page.reload();
    await expect(page.getByTestId("own-phone")).toHaveText(phone);
    await expect(page.getByText("حساب شما هنوز تکمیل نشده است.")).toBeVisible();
    await page.goto(`/${role}/dashboard`);
    await expect(page).toHaveURL(/\/complete-profile$/);
    await page.getByLabel("نام نمایشی", { exact: true }).fill("کاربر پایدار");
    await page.getByRole("button", { name: "ذخیره نام" }).click();
    await expect(page).toHaveURL(new RegExp(`/${role}/dashboard$`));
    await expect(page.getByTestId("own-name")).toHaveText("کاربر پایدار");
    await page.reload();
    await expect(page.getByTestId("own-phone")).toHaveText(phone);
    await expect(page.getByTestId("own-name")).toHaveText("کاربر پایدار");
    if (role === "coach") await expect(page.getByText("صلاحیت مربی هنوز تأیید نشده است.")).toBeVisible();
    for (const width of [360, 768, 1440]) {
      await page.setViewportSize({ width, height: width === 360 ? 800 : 1024 });
      expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
      await page.screenshot({ path: `${process.env.FCP_SCREENSHOT_DIRECTORY || "../docs/verification/p1-009/screenshots"}/${role}-restored-${width}.png`, fullPage: true });
    }
  });
}

phoneTest("a held refresh response cannot adopt identity after a peer replacement", async ({ page, request }) => {
  test.setTimeout(60_000);
  await registerPublic(page, request, "athlete");
  let release!: () => void;
  let observed!: () => void;
  const held = new Promise<void>(resolve => { release = resolve; });
  const requested = new Promise<void>(resolve => { observed = resolve; });
  await page.route("**/api/v1/auth/session/refresh/", async route => {
    const response = await route.fetch();
    expect(response.status()).toBe(200);
    observed();
    await held;
    await route.fulfill({ response });
  });
  await page.reload();
  await requested;
  const peer = await page.context().newPage();
  let safeStage = "peer registration";
  try {
    await registerPublic(peer, request, "coach");
    safeStage = "old response released; identity notification";
    release();
    await expect(page.getByRole("main").getByRole("alert")).toContainText("هویت نشست تغییر کرده است");
    await expect(page.getByTestId("own-phone")).toHaveCount(0);
    safeStage = "remove interception and reload current cookie";
    await page.unroute("**/api/v1/auth/session/refresh/");
    await page.reload();
    await expect(page.getByTestId("own-role")).toHaveText("مربی");
  } catch {
    console.log("Safe restoration failure stage: " + safeStage);
    throw new Error("Restoration fixture failed; private action details omitted");
  } finally { release(); await peer.close(); }
});
