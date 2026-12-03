import { test,expect } from "@playwright/test";
import { readFileSync,mkdirSync } from "node:fs";
import { resolve } from "node:path";

const location=process.env.FCP_PHASE2_BROWSER_FIXTURE;
const fixture=location?JSON.parse(readFileSync(location,"utf8")):null;
if(fixture&&(fixture.purpose!=="phase2-isolated-browser-synthetic"||fixture.environment!=="phase2-test"||fixture.base_url!=="http://localhost:8089"))
  throw new Error("Isolated synthetic access fixture required");
test.use({baseURL:"http://localhost:8089",trace:"off",screenshot:"off"});
test.skip(!fixture,"No isolated fixture; skipped is not acceptance");

test("owner explicitly shares a real private file; coach downloads only while current consent permits",async({page,context,browser})=>{
  test.setTimeout(90_000);let stage="real synthetic sessions";
  const coachContext=await browser.newContext();const coach=await coachContext.newPage();
  try{
    for(const [target,record] of [[context,fixture.request_athlete],[coachContext,fixture.request_coach]] as const)
      await target.addCookies([{name:"fcp_refresh",value:record.refresh,domain:"localhost",path:"/api/v1/auth/session/",httpOnly:true,secure:false,sameSite:"Strict"}]);
    await page.setViewportSize({width:390,height:844});
    await page.goto(`/athlete/engagements/new?coach_id=${fixture.request_coach.offering_id}&package_id=${fixture.request_coach.package_id}`);
    stage="request form and real activation";
    for(const [label,value] of [["سن اعلامی (سال)","۲۵"],["قد (سانتی‌متر)","۱۷۵"],["وزن (کیلوگرم)","۷۲"],
      ["هدف از همکاری","هدف مصنوعی اشتراک فایل"],["سابقهٔ تمرین","سابقهٔ مصنوعی"],["محل تمرین","خانهٔ نمایشی"],["تجهیزات در دسترس","زیرانداز مصنوعی"]])
      await page.getByLabel(label,{exact:true}).fill(value);
    await page.getByLabel("شنبه",{exact:true}).check();
    await page.getByLabel("با اشتراک همین ارزیابی اولیه با مربی مشخص‌شده موافقم",{exact:true}).check();
    await page.getByRole("button",{name:"ارسال درخواست همکاری",exact:true}).click();
    await expect(page).toHaveURL(/\/athlete\/engagements\/[0-9a-f-]+$/);const id=page.url().split("/").at(-1)!;
    await coach.goto(`http://localhost:8089/coach/engagements/${id}`);
    await coach.getByRole("button",{name:"پذیرش درخواست",exact:true}).click();
    await expect(coach.getByText("پذیرفته‌شده؛ در انتظار پرداخت",{exact:true})).toBeVisible();
    await page.getByRole("button",{name:"به‌روزرسانی وضعیت",exact:true}).click();
    await page.getByRole("button",{name:"شروع پرداخت نمایشی",exact:true}).click();
    await page.getByLabel("نتیجهٔ درگاه نمایشی",{exact:true}).selectOption("SUCCESS");
    await page.getByRole("button",{name:"اجرای سناریوی پرداخت نمایشی",exact:true}).click();
    await expect(page.getByText("همکاری فعال",{exact:true})).toBeVisible();
    const sensitive=page.getByRole("region",{name:"ارزیابی حساس اختیاری",exact:true});
    await sensitive.getByRole("button",{name:"ذخیرهٔ پیش‌نویس خصوصی",exact:true}).click();
    await expect(sensitive.getByText("پیش‌نویس خصوصی ذخیره شد؛ هنوز با مربی به اشتراک گذاشته نشده است.",{exact:true})).toBeVisible();
    const files=page.getByRole("region",{name:"فایل‌های خصوصی ارزیابی",exact:true});
    await files.getByLabel("فایل خصوصی JPEG، PNG یا PDF",{exact:true}).setInputFiles({name:"synthetic.png",mimeType:"image/png",
      buffer:Buffer.from("iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAIAAACQkWg2AAAAI0lEQVR4nGPUqAhgIAUwkaSaYVQDcYCJSHVwMKqBGEByKAEAETUBEMc464QAAAAASUVORK5CYII=","base64")});
    await files.getByRole("button",{name:"بارگذاری فایل خصوصی",exact:true}).click();
    await expect(files.getByText("آماده و خصوصی",{exact:true})).toBeVisible();
    stage="owner protected download";
    await expect(files.getByRole("button",{name:"دریافت فایل خصوصی",exact:true})).toBeVisible();
    const ownerDownload=page.waitForEvent("download").catch(()=>null);
    const ownerResponse=page.waitForResponse(response=>new URL(response.url()).pathname.endsWith('/content/'));
    await files.getByRole("button",{name:"دریافت فایل خصوصی",exact:true}).click();
    const ownerStatus=(await ownerResponse).status();stage=`owner protected download HTTP ${ownerStatus}`;expect(ownerStatus).toBe(200);
    expect((await ownerDownload)?.suggestedFilename()).toMatch(/^assessment-[0-9a-f-]+\.png$/);
    stage="fresh selected-file consent";
    await files.getByLabel("اشتراک فایل ۱ با مربی در نسخهٔ تازه",{exact:true}).check();
    await sensitive.getByLabel("با اشتراک همین نسخهٔ ذخیره‌شده با مربی مشخص‌شده موافقم",{exact:true}).check();
    await sensitive.getByRole("button",{name:"اشتراک نسخهٔ تازه",exact:true}).click();
    await expect(sensitive.getByText("نسخهٔ مشترک ثبت‌شده: ۱",{exact:true})).toBeVisible();
    await coach.getByRole("button",{name:"به‌روزرسانی وضعیت",exact:true}).click();
    stage="current Coach protected download";
    const coachDownload=coach.waitForEvent("download");
    await coach.getByRole("button",{name:"دریافت فایل خصوصی",exact:true}).click();
    expect((await coachDownload).suggestedFilename()).toMatch(/^assessment-[0-9a-f-]+\.png$/);
    const folder=resolve("../docs/verification/p2-018/screenshots",`run-${Date.now()}`);mkdirSync(folder,{recursive:true});
    await coach.screenshot({path:resolve(folder,"coach-current-authorized-file.png"),fullPage:true});
    stage="optional withdrawal removes Coach access";
    await sensitive.getByRole("button",{name:"پس‌گرفتن رضایت ارزیابی حساس",exact:true}).click();
    const withdrawalResponse=page.waitForResponse(response=>new URL(response.url()).pathname===`/api/v1/engagements/${id}/assessment/SENSITIVE/withdraw-consent/`&&response.request().method()==='POST');
    await sensitive.getByRole("button",{name:"تأیید قطع اشتراک بخش حساس",exact:true}).click();
    const withdrawalStatus=(await withdrawalResponse).status();expect(withdrawalStatus).toBe(200);
    await expect(sensitive.getByRole("button",{name:"تأیید قطع اشتراک بخش حساس",exact:true})).toHaveCount(0);
    await expect(page.getByText("این اشتراک پایان یافته است؛ نمایش محتوا به مالک به‌معنای دسترسی فعلی مربی نیست.",{exact:true})).toBeVisible();
    await expect(sensitive.getByRole("button",{name:"پس‌گرفتن رضایت ارزیابی حساس",exact:true})).toHaveCount(0);
    await coach.getByRole("button",{name:"به‌روزرسانی وضعیت",exact:true}).click();
    await expect(coach.getByRole("button",{name:"دریافت فایل خصوصی",exact:true})).toHaveCount(0);
    await expect(page.getByText("همکاری فعال",{exact:true})).toBeVisible();
    expect(await page.evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth)).toBe(true);
    await page.screenshot({path:resolve(folder,"owner-withdrawn-file-sharing-mobile.png"),fullPage:true});
    stage="owner verified optional cleanup";
    await files.getByRole("button",{name:"حذف فایل خصوصی",exact:true}).click();
    await files.getByRole("button",{name:"تأیید حذف فایل",exact:true}).click();
    await expect(files.getByText("حذف فیزیکی فایل تأیید شد.",{exact:true})).toBeVisible();
    await page.getByRole("button",{name:"پس‌گرفتن رضایت ارزیابی اولیه",exact:true}).click();
    await page.getByLabel("پیامد بستن همکاری و بازپرداخت را می‌پذیرم",{exact:true}).check();
    await page.getByRole("button",{name:"تأیید پس‌گرفتن رضایت",exact:true}).click();
    await expect(page.getByText("همکاری لغو شده",{exact:true})).toBeVisible();
  }catch{throw new Error(`File-access browser failed during ${stage}; credentials and grants omitted`);}
  finally{await coachContext.close();}
});
