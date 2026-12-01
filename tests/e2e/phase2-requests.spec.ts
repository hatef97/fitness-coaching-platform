import { test, expect } from "@playwright/test";
import { readFileSync, mkdirSync } from "node:fs";
import { resolve } from "node:path";
import { randomUUID } from "node:crypto";

type Fixture = { purpose: string; environment: string; base_url: string;
  request_athlete: { refresh: string }; request_coach: { refresh: string; offering_id: string; package_id: string; nutrition_package_id: string } };
const location = process.env.FCP_PHASE2_BROWSER_FIXTURE;
const fixture: Fixture | null = location ? JSON.parse(readFileSync(location, "utf8")) : null;
if (fixture && (fixture.purpose !== "phase2-isolated-browser-synthetic" || fixture.environment !== "phase2-test" || fixture.base_url !== "http://localhost:8089" || !fixture.request_athlete || !fixture.request_coach))
  throw new Error("Isolated synthetic request fixture required");
test.use({ baseURL: "http://localhost:8089", trace: "off", screenshot: "off" });
test.skip(!fixture, "No isolated request fixture; no acceptance inferred from skip");

test("athlete submits reviewed terms and initial consent; associated coach reads real initial assessment", async ({ page, context, browser }) => {
  try { await context.addCookies([{ name: "fcp_refresh", value: fixture!.request_athlete.refresh, domain: "localhost",
    path: "/api/v1/auth/session/", httpOnly: true, secure: false, sameSite: "Strict" }]); }
  catch { throw new Error("Private session setup failed; credentials omitted"); }
  await page.setViewportSize({width:390,height:844});
  await page.goto(`/athlete/engagements/new?coach_id=${fixture!.request_coach.offering_id}&package_id=${fixture!.request_coach.package_id}`);
  await expect(page.getByLabel("سن اعلامی (سال)", { exact: true })).toBeVisible();
  await page.getByLabel("سن اعلامی (سال)", { exact: true }).fill("۲۵");
  await page.getByLabel("قد (سانتی‌متر)", { exact: true }).fill("۱۷۵٫۵");
  await page.getByLabel("وزن (کیلوگرم)", { exact: true }).fill("۷۲");
  await page.getByLabel("هدف از همکاری", { exact: true }).fill("هدف مصنوعی برای آزمون دانشگاهی");
  await page.getByLabel("سابقهٔ تمرین", { exact: true }).fill("تازه‌کار؛ اطلاعات کاملاً مصنوعی");
  await page.getByLabel("محل تمرین", { exact: true }).fill("خانهٔ نمایشی");
  await page.getByLabel("تجهیزات در دسترس", { exact: true }).fill("زیرانداز مصنوعی");
  await page.getByLabel("شنبه", { exact: true }).check();
  await page.getByLabel("با اشتراک همین ارزیابی اولیه با مربی مشخص‌شده موافقم", { exact: true }).check();
  const folder=resolve("../docs/verification/p2-009/screenshots",`run-${Date.now()}-${randomUUID()}`);
  mkdirSync(folder,{recursive:true});
  await page.screenshot({path:resolve(folder,"real-initial-consent-mobile.png"),fullPage:true});
  expect(await page.evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth)).toBe(true);
  const commandKeys:string[]=[];
  await page.route("**/api/v1/athlete/engagements/",route=>{
    if(route.request().method()!=="POST")return route.continue();
    commandKeys.push(route.request().headers()["idempotency-key"]??"");
    return commandKeys.length===1?route.abort("connectionfailed"):route.continue();
  });
  await page.getByRole("button", { name: "ارسال درخواست همکاری", exact: true }).click();
  await expect(page.getByRole("button",{name:"دریافت دوبارهٔ شرایط",exact:true})).toBeVisible();
  await expect(page.getByLabel("سن اعلامی (سال)",{exact:true})).toHaveValue("۲۵");
  await page.getByRole("button", { name: "ارسال درخواست همکاری", exact: true }).click();
  await expect(page).toHaveURL(/\/athlete\/engagements\/[0-9a-f-]+$/);
  await expect(page.getByText("در انتظار پاسخ مربی", { exact: true })).toBeVisible();
  await expect(page.getByText("۱۰۰٬۰۰۰ تومان", { exact: true })).toBeVisible();
  expect(commandKeys).toHaveLength(2);
  expect(commandKeys[0]).toBeTruthy();
  expect(commandKeys[1]).toBe(commandKeys[0]);
  const id=page.url().split("/").at(-1)!;
  await page.screenshot({path:resolve(folder,"real-athlete-request.png"),fullPage:true});
  const coachContext=await browser.newContext();
  try {
    try { await coachContext.addCookies([{name:"fcp_refresh",value:fixture!.request_coach.refresh,domain:"localhost",
      path:"/api/v1/auth/session/",httpOnly:true,secure:false,sameSite:"Strict"}]); }
    catch { throw new Error("Private coach session setup failed; credentials omitted"); }
    const coach=await coachContext.newPage();
    await coach.goto(`http://localhost:8089/coach/engagements/${id}`);
    await expect(coach.getByText("هدف مصنوعی برای آزمون دانشگاهی",{exact:true})).toBeVisible();
    await expect(coach.getByText("اطلاعات حساس اختیاری فقط پس از فعال‌شدن همکاری و رضایت جداگانه در دسترس قرار می‌گیرد.",{exact:true})).toBeVisible();
    await coach.screenshot({path:resolve(folder,"real-coach-initial-review.png"),fullPage:true});
    const acceptanceKeys:string[]=[];
    await coach.route(`**/api/v1/engagements/${id}/accept/`,route=>{
      acceptanceKeys.push(route.request().headers()["idempotency-key"]??"");
      return acceptanceKeys.length===1?route.abort("connectionfailed"):route.continue();
    });
    await coach.getByRole("button",{name:"پذیرش درخواست",exact:true}).click();
    await expect(coach.getByRole("alert")).toBeVisible();
    await coach.getByRole("button",{name:"پذیرش درخواست",exact:true}).click();
    await expect(coach.getByText("پذیرفته‌شده؛ در انتظار پرداخت",{exact:true})).toBeVisible();
    await expect(coach.getByText("مبلغ صورتحساب: ۱۰۰٬۰۰۰ تومان",{exact:true})).toBeVisible();
    expect(acceptanceKeys).toHaveLength(2);
    expect(acceptanceKeys[0]).toBeTruthy();
    expect(acceptanceKeys[0]).toBe(acceptanceKeys[1]);
    await expect(coach.getByRole("button",{name:"پرداخت",exact:true})).toHaveCount(0);
    await coach.screenshot({path:resolve(folder,"real-coach-accepted-invoice.png"),fullPage:true});
    await page.reload();
    await expect(page.getByText("پذیرفته‌شده؛ در انتظار پرداخت",{exact:true})).toBeVisible();
    let releaseOldRead:()=>void=()=>{};
    let authorizedReadCaptured:()=>void=()=>{};
    let oldReadDelivered:()=>void=()=>{};
    const hold=new Promise<void>(resolve=>{releaseOldRead=resolve;});
    const captured=new Promise<void>(resolve=>{authorizedReadCaptured=resolve;});
    const delivered=new Promise<void>(resolve=>{oldReadDelivered=resolve;});
    let assessmentReads=0;
    await coach.route(`**/api/v1/engagements/${id}/assessment/`,async route=>{
      if(assessmentReads++>0)return route.continue();
      const response=await route.fetch(); // Real authorized response; delay transport only.
      expect(response.status()).toBe(200);
      authorizedReadCaptured();await hold;
      await route.fulfill({response});oldReadDelivered();
    });
    await coach.getByRole("button",{name:"به‌روزرسانی وضعیت",exact:true}).click();
    await captured;
    await page.getByLabel("دلیل لغو یا رد (اختیاری)",{exact:true}).fill("لغو مصنوعی برای آزمون دانشگاهی");
    await page.getByRole("button",{name:"لغو همکاری",exact:true}).click();
    await expect(page.getByText("با لغو، همکاری بسته و دسترسی مربی به ارزیابی قطع می‌شود. صورتحساب در تاریخچه باقی می‌ماند.",{exact:true})).toBeVisible();
    await expect(page.getByText("پذیرفته‌شده؛ در انتظار پرداخت",{exact:true})).toBeVisible();
    await page.getByRole("button",{name:"تأیید لغو همکاری",exact:true}).click();
    await expect(page.getByText("همکاری لغو شده",{exact:true})).toBeVisible();
    await expect(page.getByText("مبلغ صورتحساب: ۱۰۰٬۰۰۰ تومان",{exact:true})).toBeVisible();
    expect(await page.evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth)).toBe(true);
    await page.screenshot({path:resolve(folder,"real-athlete-unpaid-cancellation.png"),fullPage:true});
    await coach.evaluate(()=>window.dispatchEvent(new Event("focus")));
    await expect(coach.getByText("هدف مصنوعی برای آزمون دانشگاهی",{exact:true})).toHaveCount(0);
    await expect(coach.getByText("دسترسی اشتراک ارزیابی پایان یافته است.",{exact:true})).toBeVisible();
    releaseOldRead();await delivered;
    await expect(coach.getByText("هدف مصنوعی برای آزمون دانشگاهی",{exact:true})).toHaveCount(0);
  } finally { await coachContext.close().catch(()=>{}); }
});

test("nutrition requests use their own schema and remain independent of training",async({page,context})=>{
  try { await context.addCookies([{name:"fcp_refresh",value:fixture!.request_athlete.refresh,domain:"localhost",
    path:"/api/v1/auth/session/",httpOnly:true,secure:false,sameSite:"Strict"}]); }
  catch { throw new Error("Private session setup failed; credentials omitted"); }
  await page.goto(`/athlete/engagements/new?coach_id=${fixture!.request_coach.offering_id}&package_id=${fixture!.request_coach.nutrition_package_id}`);
  await page.getByLabel("سن اعلامی (سال)",{exact:true}).fill("25");
  await page.getByLabel("قد (سانتی‌متر)",{exact:true}).fill("175");
  await page.getByLabel("وزن (کیلوگرم)",{exact:true}).fill("72");
  await page.getByLabel("هدف از همکاری",{exact:true}).fill("هدف مصنوعی تغذیه برای دانشگاه");
  await page.getByLabel("سابقهٔ تمرین",{exact:true}).fill("اطلاعات مصنوعی تازه‌کار");
  await page.getByLabel("سطح فعالیت روزانه",{exact:true}).selectOption("SEDENTARY");
  await expect(page.getByLabel("محل تمرین",{exact:true})).toHaveCount(0);
  await page.getByLabel("بودجهٔ غذا (تومان، اختیاری)",{exact:true}).fill("0");
  await page.getByLabel("با اشتراک همین ارزیابی اولیه با مربی مشخص‌شده موافقم",{exact:true}).check();
  await page.getByRole("button",{name:"ارسال درخواست همکاری",exact:true}).click();
  await expect(page).toHaveURL(/\/athlete\/engagements\/[0-9a-f-]+$/);
  await expect(page.getByText("در انتظار پاسخ مربی",{exact:true})).toBeVisible();
  await expect(page.getByText("۲۰۰٬۰۰۰ تومان",{exact:true})).toBeVisible();
  await expect(page.getByText("کم‌تحرک",{exact:true})).toBeVisible();
  await page.getByRole("button",{name:"انصراف از درخواست",exact:true}).click();
  await expect(page.getByText("همکاری لغو شده",{exact:true})).toBeVisible();
});
