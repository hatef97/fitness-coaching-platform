import { phoneTest } from "./private-phone-test";
import { expect, test } from "@playwright/test";
import { registerPublic } from "./public-account";

for (const role of ["athlete", "coach"] as const) {
phoneTest(`${role} completes and edits the owned profile through the real dashboard`, async ({ page, request, browserName }) => {
  const phone = await registerPublic(page, request, role);
  await page.getByLabel("نام نمایشی", { exact: true }).fill("  سارا ورزشکار  ");
  await page.getByRole("button", { name: "ذخیره نام" }).click();
  await expect(page).toHaveURL(new RegExp(`/${role}/dashboard$`));
  await expect(page.getByTestId("own-name")).toHaveText("سارا ورزشکار");
  await expect(page.getByTestId("own-phone")).toHaveText(phone);
  if (role === "coach") await expect(page.getByText("صلاحیت مربی هنوز تأیید نشده است.")).toBeVisible();
  for (const width of [360, 768, 1440]) {
    await page.setViewportSize({ width, height: width === 360 ? 800 : 1024 });
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
    const evidenceDirectory = process.env.FCP_SCREENSHOT_DIRECTORY || "../docs/verification/p1-007/screenshots";
    await page.screenshot({ path: `${evidenceDirectory}/${browserName}/${role}-dashboard-${width}.png`, fullPage: true });
  }
  await page.getByRole("link", { name: "ویرایش پروفایل" }).click();
  await page.getByLabel("نام نمایشی", { exact: true }).fill("---");
  await page.getByRole("button", { name: "ذخیره نام" }).click();
  await expect(page.locator("#name-error")).toContainText("۲ تا ۸۰");
  await expect(page.getByTestId("own-name")).toHaveText("سارا ورزشکار");
  await page.getByLabel("نام نمایشی", { exact: true }).fill("𐐀".repeat(80));
  await expect(page.locator("#name-count")).toHaveText("۸۰ از ۸۰ نویسه");
  await page.getByRole("button", { name: "ذخیره نام" }).click();
  await expect(page.getByTestId("own-name")).toHaveText("𐐀".repeat(80));
  await page.getByLabel("نام نمایشی", { exact: true }).fill("سارا ویرایش‌شده");
  await page.getByRole("button", { name: "ذخیره نام" }).click();
  await expect(page.getByTestId("own-name")).toHaveText("سارا ویرایش‌شده");
  await page.getByLabel("نام نمایشی", { exact: true }).fill("<b>سارا</b>");
  await page.getByRole("button", { name: "ذخیره نام" }).click();
  await expect(page.getByTestId("own-name")).toHaveText("<b>سارا</b>");
  await expect(page.getByTestId("own-name").locator("b")).toHaveCount(0);
  expect(await page.evaluate(() => [Object.keys(localStorage), Object.keys(sessionStorage)])).toEqual([[], []]);
});
}
