import { test, expect } from "@playwright/test";
import { readFileSync, mkdirSync } from "node:fs";
import { resolve } from "node:path";
import { randomUUID } from "node:crypto";

type Fixture={purpose:string;environment:string;base_url:string;request_athlete:{refresh:string};
  request_coach:{refresh:string;offering_id:string;package_id:string}};
const location=process.env.FCP_PHASE2_BROWSER_FIXTURE;
const fixture:Fixture|null=location?JSON.parse(readFileSync(location,"utf8")):null;
if(fixture&&(fixture.purpose!=="phase2-isolated-browser-synthetic"||fixture.environment!=="phase2-test"||fixture.base_url!=="http://localhost:8089"))
  throw new Error("Isolated synthetic consent fixture required");
test.use({baseURL:"http://localhost:8089",trace:"off",screenshot:"off"});
test.skip(!fixture,"No isolated fixture; no acceptance inferred from skip");

test("athlete knowingly withdraws initial consent; accepted cooperation closes and coach loses assessment",async({page,context,browser})=>{
  try{await context.addCookies([{name:"fcp_refresh",value:fixture!.request_athlete.refresh,domain:"localhost",
    path:"/api/v1/auth/session/",httpOnly:true,secure:false,sameSite:"Strict"}]);}
  catch{throw new Error("Private session setup failed; credentials omitted");}
  await page.setViewportSize({width:390,height:844});
  await page.goto(`/athlete/engagements/new?coach_id=${fixture!.request_coach.offering_id}&package_id=${fixture!.request_coach.package_id}`);
  for(const [label,value] of [["سن اعلامی (سال)","۲۵"],["قد (سانتی‌متر)","۱۷۵"],["وزن (کیلوگرم)","۷۲"],
    ["هدف از همکاری","هدف مصنوعی برای آزمون پس‌گرفتن رضایت"],["سابقهٔ تمرین","سابقهٔ کاملاً مصنوعی"],["محل تمرین","خانهٔ نمایشی"],
    ["تجهیزات در دسترس","زیرانداز مصنوعی"]])await page.getByLabel(label,{exact:true}).fill(value);
  await page.getByLabel("شنبه",{exact:true}).check();
  await page.getByLabel("با اشتراک همین ارزیابی اولیه با مربی مشخص‌شده موافقم",{exact:true}).check();
  await page.getByRole("button",{name:"ارسال درخواست همکاری",exact:true}).click();
  await expect(page).toHaveURL(/\/athlete\/engagements\/[0-9a-f-]+$/);
  const id=page.url().split("/").at(-1)!;const coachContext=await browser.newContext();
  try{
    try{await coachContext.addCookies([{name:"fcp_refresh",value:fixture!.request_coach.refresh,domain:"localhost",
      path:"/api/v1/auth/session/",httpOnly:true,secure:false,sameSite:"Strict"}]);}
    catch{throw new Error("Private coach session setup failed; credentials omitted");}
    const coach=await coachContext.newPage();await coach.goto(`http://localhost:8089/coach/engagements/${id}`);
    await expect(coach.getByText("هدف مصنوعی برای آزمون پس‌گرفتن رضایت",{exact:true})).toBeVisible();
    await coach.getByRole("button",{name:"پذیرش درخواست",exact:true}).click();
    await expect(coach.getByText("پذیرفته‌شده؛ در انتظار پرداخت",{exact:true})).toBeVisible();
    await page.getByRole("button",{name:"به‌روزرسانی وضعیت",exact:true}).click();
    await expect(page.getByText("پذیرفته‌شده؛ در انتظار پرداخت",{exact:true})).toBeVisible();
    let releaseOldRead:()=>void=()=>{};
    let capturedRead:()=>void=()=>{};
    let deliveredRead:()=>void=()=>{};
    const hold=new Promise<void>(resolve=>{releaseOldRead=resolve;});
    const captured=new Promise<void>(resolve=>{capturedRead=resolve;});
    const delivered=new Promise<void>(resolve=>{deliveredRead=resolve;});
    let reads=0;
    await coach.route(`**/api/v1/engagements/${id}/assessment/`,async route=>{
      if(reads++>0)return route.continue();
      const response=await route.fetch(); // Actual authorized content, only transport delayed.
      expect(response.status()).toBe(200);capturedRead();await hold;
      await route.fulfill({response});deliveredRead();
    });
    await coach.getByRole("button",{name:"به‌روزرسانی وضعیت",exact:true}).click();await captured;
    await page.getByRole("button",{name:"پس‌گرفتن رضایت ارزیابی اولیه",exact:true}).click();
    const confirm=page.getByRole("button",{name:"تأیید پس‌گرفتن رضایت",exact:true});
    await expect(confirm).toBeDisabled();
    await expect(page.getByRole('group',{name:'تأیید پس‌گرفتن رضایت اولیه',exact:true}).getByText(/نسخه‌های قبلاً دریافت‌شده/)).toBeVisible();
    await page.getByLabel("پیامد بستن همکاری و بازپرداخت را می‌پذیرم",{exact:true}).check();
    const folder=resolve("../docs/verification/p2-012/screenshots",`run-${Date.now()}-${randomUUID()}`);mkdirSync(folder,{recursive:true});
    await page.screenshot({path:resolve(folder,"initial-consent-withdrawal-confirmation.png"),fullPage:true});
    await confirm.click();
    await expect(page.getByText("همکاری لغو شده",{exact:true})).toBeVisible();
    await expect(page.getByText("هدف مصنوعی برای آزمون پس‌گرفتن رضایت",{exact:true})).toBeVisible();
    expect(await page.evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth)).toBe(true);
    await coach.evaluate(()=>window.dispatchEvent(new Event("focus")));
    await expect(coach.getByText("همکاری لغو شده",{exact:true})).toBeVisible();
    await expect(coach.getByText("هدف مصنوعی برای آزمون پس‌گرفتن رضایت",{exact:true})).toHaveCount(0);
    await expect(coach.getByText("دسترسی اشتراک ارزیابی پایان یافته است.",{exact:true})).toBeVisible();
    releaseOldRead();await delivered;
    await expect(coach.getByText("هدف مصنوعی برای آزمون پس‌گرفتن رضایت",{exact:true})).toHaveCount(0);
    await page.screenshot({path:resolve(folder,"closed-owner-retained-assessment.png"),fullPage:true});
  }finally{await coachContext.close();}
});
