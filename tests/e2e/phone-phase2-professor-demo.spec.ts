import { expect, test } from "@playwright/test";
import { phoneTest } from "./private-phone-test";
import { registerPublic } from "./public-account";
import { clearPrivateCodeDOM } from "./phone-fixture";
import { execFileSync } from "node:child_process";
import { mkdirSync, writeFileSync } from "node:fs";
import { resolve } from "node:path";

phoneTest("cumulative professor journey uses entered phone OTP, actual offerings, payment, private SILO and full refund", async ({ page, request, browser, baseURL }) => {
  test.setTimeout(180_000);
  const coachContext = await browser.newContext({ baseURL });
  const coach = await coachContext.newPage();
  const folder = resolve("../docs/verification/p2-024/screenshots", `primary-${Date.now()}`);
  mkdirSync(folder, { recursive: true });
  let stage = "real Coach registration";
  try {
    const coachPhone = await registerPublic(coach, request, "coach");
    await coach.getByLabel("نام نمایشی", { exact: true }).fill("مربی مصنوعی نمایش فاز دوم");
    await coach.getByRole("button", { name: "ذخیره نام", exact: true }).click();
    await expect(coach).toHaveURL(/\/coach\/dashboard$/);
    await expect(coach.locator("[data-demo-otp]")).toHaveCount(0);
    await coach.goto("/coach/professional-profile");
    await coach.getByLabel("معرفی حرفه‌ای", { exact: true }).fill("مربی کاملاً مصنوعی برای نمایش دانشگاهی هم‌قدم؛ مدارک حرفه‌ای بررسی نشده‌اند.");
    await coach.getByLabel("مربیگری آنلاین تمرینی", { exact: true }).check();
    await coach.getByLabel("شرایط همکاری", { exact: true }).fill("همکاری آنلاین نمایشی؛ اطلاعات این نمایش کاملاً مصنوعی است.");
    const profileSaved = coach.waitForResponse(response => new URL(response.url()).pathname === "/api/v1/coach/professional-profile/" && response.request().method() === "PATCH");
    await coach.getByRole("button", { name: "ذخیرهٔ معرفی حرفه‌ای", exact: true }).click();
    const profile = await (await profileSaved).json();
    expect(typeof profile.id).toBe("string");
    stage = "explicit controlled eligibility and real packages";
    execFileSync("docker", ["compose", "--env-file", "../.local/phone-demo/phase2-compose.env",
      "-f", "../infra/compose.yaml", "-f", "../infra/compose.phone-demo.yaml", "-f", "../infra/compose.admin.yaml",
      "-f", "../infra/compose.phone-admin.yaml", "-f", "../infra/compose.phase2-phone-demo.yaml",
      "run", "--rm", "--no-deps", "operations", "python", "/probe/provision-phase2-phone-coach.py",
      "--phone", coachPhone, "--confirm-synthetic"], { stdio: "pipe", timeout: 45000 });
    await coach.goto("/coach/capacity");
    await coach.getByLabel("ظرفیت کل همکاری", { exact: true }).fill("۲");
    await coach.getByRole("button", { name: "ذخیرهٔ ظرفیت", exact: true }).click();
    await expect(coach.getByText("ظرفیت ذخیره شد.", { exact: true })).toBeVisible();
    await coach.goto("/coach/packages");
    const packageTitle = "بستهٔ تمرینی مصنوعی نمایش دانشگاهی";
    await coach.getByLabel("نام بسته", { exact: true }).fill(packageTitle);
    await coach.getByLabel("توضیح بسته", { exact: true }).fill("قرارداد تمرینی آنلاین نمایشی؛ تحویل برنامه در فاز سوم پیاده‌سازی می‌شود.");
    await coach.getByLabel("مدت دوره (روزِ ۲۴ ساعته)", { exact: true }).fill("۳۰");
    await coach.getByLabel("قیمت (تومان، عدد صحیح)", { exact: true }).fill("۱۰۰۰۰۰");
    await coach.getByLabel("تعداد اصلاح وعده‌داده‌شده", { exact: true }).fill("۲");
    await coach.getByLabel("برای درخواست‌های جدید در دسترس باشد", { exact: true }).check();
    await coach.getByRole("button", { name: "ذخیرهٔ بسته", exact: true }).click();
    await expect(coach.getByText("بسته ذخیره شد.", { exact: true })).toBeVisible();
    await coach.screenshot({ path: resolve(folder, "coach-real-package-management.png"), fullPage: true });
    stage = "guest discovery and existing entered-OTP authentication";
    await page.goto(`/coaches/${profile.id}`);
    await expect(page.getByText("مربی مصنوعی دمو؛ بدون بررسی مدارک حرفه‌ای", { exact: true })).toBeVisible();
    const card = page.getByRole("article", { name: packageTitle, exact: true });
    await card.getByRole("link").click();
    await page.getByRole("link", { name: "ورود یا تکمیل حساب", exact: true }).click();
    await expect(page).toHaveURL(/\/sign-in$/);
    const athletePhone = await registerPublic(page, request, "athlete");
    await page.getByLabel("نام نمایشی", { exact: true }).fill("ورزشکار مصنوعی نمایش فاز دوم");
    await page.getByRole("button", { name: "ذخیره نام", exact: true }).click();
    await expect(page).toHaveURL(/\/athlete\/dashboard$/);
    await expect(page.locator("[data-demo-otp]")).toHaveCount(0);
    await page.goto(`/coaches/${profile.id}`);
    await page.screenshot({ path: resolve(folder, "public-real-coach-and-package.png"), fullPage: true });
    await page.getByRole("article", { name: packageTitle, exact: true }).getByRole("link").click();
    stage = "initial assessment and informed request";
    await page.setViewportSize({ width: 390, height: 844 });
    for (const [label, value] of [["سن اعلامی (سال)", "۲۵"], ["قد (سانتی‌متر)", "۱۷۵"], ["وزن (کیلوگرم)", "۷۲"],
      ["هدف از همکاری", "هدف کاملاً مصنوعی نمایش دانشگاهی"], ["سابقهٔ تمرین", "سابقهٔ مصنوعی"],
      ["محل تمرین", "خانهٔ نمایشی"], ["تجهیزات در دسترس", "زیرانداز مصنوعی"]])
      await page.getByLabel(label, { exact: true }).fill(value);
    await page.getByLabel("شنبه", { exact: true }).check();
    await page.getByLabel("با اشتراک همین ارزیابی اولیه با مربی مشخص‌شده موافقم", { exact: true }).check();
    await page.screenshot({ path: resolve(folder, "initial-commercial-consent-mobile.png"), fullPage: true });
    await page.getByRole("button", { name: "ارسال درخواست همکاری", exact: true }).click();
    await expect(page).toHaveURL(/\/athlete\/engagements\/[0-9a-f-]+$/);
    const id = page.url().split("/").at(-1)!;
    await coach.goto(`/coach/engagements/${id}`);
    await expect(coach.getByText("هدف کاملاً مصنوعی نمایش دانشگاهی", { exact: true })).toBeVisible();
    await coach.getByRole("button", { name: "پذیرش درخواست", exact: true }).click();
    await expect(coach.getByText("پذیرفته‌شده؛ در انتظار پرداخت", { exact: true })).toBeVisible();
    await coach.screenshot({ path: resolve(folder, "coach-real-initial-review-and-invoice.png"), fullPage: true });
    stage = "authoritative Mock payment and activation";
    await page.getByRole("button", { name: "به‌روزرسانی وضعیت", exact: true }).click();
    await page.getByRole("button", { name: "شروع پرداخت نمایشی", exact: true }).click();
    await page.getByLabel("نتیجهٔ درگاه نمایشی", { exact: true }).selectOption("SUCCESS");
    await page.getByRole("button", { name: "اجرای سناریوی پرداخت نمایشی", exact: true }).click();
    await expect(page.getByText("همکاری فعال", { exact: true })).toBeVisible();
    await page.screenshot({ path: resolve(folder, "real-active-coaching-and-escrow-mobile.png"), fullPage: true });
    stage = "encrypted upload and version-specific file consent";
    const sensitive = page.getByRole("region", { name: "ارزیابی حساس اختیاری", exact: true });
    await sensitive.getByLabel("محدودیت‌های پزشکی مرتبط (اختیاری)", { exact: true }).fill("اطلاعات کاملاً مصنوعی؛ فاقد دادهٔ پزشکی واقعی.");
    await sensitive.getByRole("button", { name: "ذخیرهٔ پیش‌نویس خصوصی", exact: true }).click();
    await expect(sensitive.getByText("پیش‌نویس خصوصی ذخیره شد؛ هنوز با مربی به اشتراک گذاشته نشده است.", { exact: true })).toBeVisible();
    const files = page.getByRole("region", { name: "فایل‌های خصوصی ارزیابی", exact: true });
    await files.getByLabel("فایل خصوصی JPEG، PNG یا PDF", { exact: true }).setInputFiles({ name: "synthetic.png", mimeType: "image/png",
      buffer: Buffer.from("iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAIAAACQkWg2AAAAI0lEQVR4nGPUqAhgIAUwkaSaYVQDcYCJSHVwMKqBGEByKAEAETUBEMc464QAAAAASUVORK5CYII=", "base64") });
    await files.getByRole("button", { name: "بارگذاری فایل خصوصی", exact: true }).click();
    await expect(files.getByText("آماده و خصوصی", { exact: true })).toBeVisible();
    await files.getByLabel("اشتراک فایل ۱ با مربی در نسخهٔ تازه", { exact: true }).check();
    await sensitive.getByLabel("با اشتراک همین نسخهٔ ذخیره‌شده با مربی مشخص‌شده موافقم", { exact: true }).check();
    await sensitive.getByRole("button", { name: "اشتراک نسخهٔ تازه", exact: true }).click();
    await expect(sensitive.getByText("نسخهٔ مشترک ثبت‌شده: ۱", { exact: true })).toBeVisible();
    await page.screenshot({ path: resolve(folder, "real-encrypted-private-file-and-consent-mobile.png"), fullPage: true });
    await coach.getByRole("button", { name: "به‌روزرسانی وضعیت", exact: true }).click();
    let signedPath = "", authorization = "";
    coach.on("request", outgoing => {
      const url = new URL(outgoing.url());
      if (url.pathname.endsWith("/content/")) { signedPath = url.pathname + url.search; authorization = outgoing.headers().authorization || ""; }
    });
    const download = coach.waitForEvent("download");
    await coach.getByRole("button", { name: "دریافت فایل خصوصی", exact: true }).click();
    expect((await download).suggestedFilename()).toMatch(/^assessment-[0-9a-f-]+\.png$/);
    await coach.screenshot({ path: resolve(folder, "coach-current-consented-assessment.png"), fullPage: true });
    stage = "current authorization after consent withdrawal";
    await sensitive.getByRole("button", { name: "پس‌گرفتن رضایت ارزیابی حساس", exact: true }).click();
    await sensitive.getByRole("button", { name: "تأیید قطع اشتراک بخش حساس", exact: true }).click();
    await expect(sensitive.getByRole("button", { name: "تأیید قطع اشتراک بخش حساس", exact: true })).toHaveCount(0);
    expect(signedPath.includes("?grant=") && authorization.startsWith("Bearer ")).toBe(true);
    expect((await coach.request.get("/api/v1/me/", { headers: { Authorization: authorization } })).status()).toBe(200);
    expect([403, 404]).toContain((await coach.request.get(signedPath, { headers: { Authorization: authorization } })).status());
    await expect(page.getByText("همکاری فعال", { exact: true })).toBeVisible();
    await files.getByRole("button", { name: "حذف فایل خصوصی", exact: true }).click();
    await files.getByRole("button", { name: "تأیید حذف فایل", exact: true }).click();
    await expect(files.getByText("حذف فیزیکی فایل تأیید شد.", { exact: true })).toBeVisible();
    stage = "terminal cancellation and actual worker-confirmed full refund";
    await page.getByRole("button", { name: "لغو همکاری", exact: true }).click();
    await page.getByRole("button", { name: "تأیید لغو همکاری", exact: true }).click();
    await expect(page.getByText("همکاری لغو شده", { exact: true })).toBeVisible();
    await page.getByRole("button", { name: "نمایش تاریخچهٔ مالی", exact: true }).click();
    await expect(page.getByText("نگهداری وجه امانی", { exact: true })).toBeVisible();
    // Aggregate status refresh can remount/collapse the lazy history panel.
    // Wait for actual provider confirmation, then read a fresh owned history.
    await expect(page.getByText("بازپرداخت تأییدشده در تاریخچه ثبت شده است.", { exact: true })).toBeVisible({ timeout: 45000 });
    await page.reload();
    await expect(page.getByText("همکاری لغو شده", { exact: true })).toBeVisible();
    await page.getByRole("button", { name: "نمایش تاریخچهٔ مالی", exact: true }).click();
    await expect(page.getByText("وضعیت بازپرداخت: تأیید شده", { exact: true })).toBeVisible({ timeout: 45000 });
    await page.screenshot({ path: resolve(folder, "real-terminal-history-and-confirmed-refund-mobile.png"), fullPage: true });
    writeFileSync(resolve(folder, "journey-observations.json"), JSON.stringify({ observedUTC: new Date().toISOString(),
      origin: baseURL, enteredActualPhoneOtp: true, controlledCoachProvisioning: true, realBackendAndStorage: true,
      coachPhone, athletePhone, coachOfferingId: profile.id, engagementId: id, snapshotToman: "100000", durationDays: 30,
      privateFileDownloadedThenOldGrantDenied: true, deletionPhysicallyVerified: true, refundProviderConfirmed: true,
      phoneOwnershipVerified: false, credentialsProfessionallyReviewed: false, syntheticOnly: true }, null, 2));
  } catch {
    console.log(`P2024 safe demonstration stage: ${stage}`);
    throw new Error("Cumulative phone demonstration failed; private diagnostics omitted");
  }
  finally { await clearPrivateCodeDOM(coachContext); await coachContext.close(); }
});
