import { test,expect,type Page } from "@playwright/test";
import { readFileSync,mkdirSync } from "node:fs";
import { resolve } from "node:path";

const location=process.env.FCP_PHASE2_BROWSER_FIXTURE;
const fixture=location?JSON.parse(readFileSync(location,"utf8")):null;
if(fixture&&(fixture.purpose!=="phase2-isolated-browser-synthetic"||fixture.environment!=="phase2-test"||fixture.base_url!=="http://localhost:8089"))
  throw new Error("Isolated synthetic file fixture required");
test.use({baseURL:"http://localhost:8089",trace:"off",screenshot:"off"});
test.skip(!fixture,"No isolated fixture; skipped is not acceptance");

const samplePng="iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAIAAACQkWg2AAAAI0lEQVR4nGPUqAhgIAUwkaSaYVQDcYCJSHVwMKqBGEByKAEAETUBEMc464QAAAAASUVORK5CYII=";

/** Setup/cleanup uses ordinary authenticated application APIs, only for the
 * new synthetic engagement created by this test. Capability stays in-page. */
async function syntheticFileFixture(page:Page,engagementId:string,action:"seed-nine"|"cleanup"|"close-engagement") {
  return page.evaluate(async({engagementId,action,png})=>{
    const csrf=await (await fetch("/api/v1/auth/csrf/",{credentials:"same-origin",cache:"no-store"})).json();
    const refresh=await fetch("/api/v1/auth/session/refresh/",{method:"POST",credentials:"same-origin",cache:"no-store",
      headers:{"Content-Type":"application/json","X-CSRFToken":csrf.csrfToken},body:"{}"});
    if(!refresh.ok)throw new Error("Synthetic file fixture session unavailable; credentials omitted");
    const capability=await refresh.json();
    const token=await (await fetch("/api/v1/auth/csrf/",{credentials:"same-origin",cache:"no-store"})).json();
    const headers={Authorization:`Bearer ${capability.access_token}`,"X-CSRFToken":token.csrfToken};
    const route=`/api/v1/engagements/${engagementId}/assessment-files/`;
    if(action==="seed-nine")for(let i=0;i<9;i++) {
      const body=new FormData();body.set("draft_revision","1");body.set("media_type","image/png");
      body.set("file",new File([Uint8Array.from(atob(png),character=>character.charCodeAt(0))],"synthetic-seed.png",{type:"image/png"}));
      const response=await fetch(route,{method:"POST",credentials:"same-origin",cache:"no-store",headers:{...headers,"Idempotency-Key":crypto.randomUUID()},body});
      if(response.status!==201)throw new Error("Synthetic seed upload failed; credentials omitted");
    }
    if(action==="cleanup") {
      const listed=await fetch(route,{credentials:"same-origin",cache:"no-store",headers});
      if(!listed.ok)throw new Error("Synthetic cleanup listing unavailable");
      for(const file of (await listed.json()).items) {
        const response=await fetch(`/api/v1/assessment-files/${file.id}/`,{method:"DELETE",credentials:"same-origin",cache:"no-store",
          headers:{...headers,"Content-Type":"application/json","Idempotency-Key":crypto.randomUUID()},body:JSON.stringify({expected_revision:file.revision})});
        if(response.status!==200)throw new Error("Synthetic cleanup not physically verified");
      }
    }
    if(action==="close-engagement") {
      const detail=await fetch(`/api/v1/engagements/${engagementId}/`,{credentials:"same-origin",cache:"no-store",headers});
      if(!detail.ok)throw new Error("Synthetic engagement cleanup unavailable");
      const current=await detail.json();
      const transition=current.available_actions.includes("cancel")?"cancel":current.available_actions.includes("withdraw")?"withdraw":null;
      if(transition) {
        const response=await fetch(`/api/v1/engagements/${engagementId}/${transition}/`,{method:"POST",credentials:"same-origin",cache:"no-store",
          headers:{...headers,"Content-Type":"application/json","Idempotency-Key":crypto.randomUUID()},
          body:JSON.stringify({expected_revision:current.revision,...(transition==="cancel"?{reason_code:"USER_REASON"}:{})})});
        if(response.status!==200)throw new Error("Synthetic engagement closure not confirmed");
      }
    }
    const listed=await fetch(route,{credentials:"same-origin",cache:"no-store",headers});
    if(!listed.ok)throw new Error("Synthetic file quota unavailable");
    return (await listed.json()).quota.retained_count as number;
  },{engagementId,action,png:samplePng});
}

test("active athlete uploads a real private image and deletes it without cancelling coaching",async({page,context,browser})=>{
  test.setTimeout(120_000);
  const coachContext=await browser.newContext();const coach=await coachContext.newPage();let stage="isolated sessions";
  let createdEngagement:string|undefined;
  try {
    await context.addCookies([{name:"fcp_refresh",value:fixture.request_athlete.refresh,domain:"localhost",path:"/api/v1/auth/session/",httpOnly:true,secure:false,sameSite:"Strict"}]);
    await coachContext.addCookies([{name:"fcp_refresh",value:fixture.request_coach.refresh,domain:"localhost",path:"/api/v1/auth/session/",httpOnly:true,secure:false,sameSite:"Strict"}]);
    await page.setViewportSize({width:390,height:844});
    await page.goto(`/athlete/engagements/new?coach_id=${fixture.request_coach.offering_id}&package_id=${fixture.request_coach.package_id}`);
    stage="request and initial consent";
    for(const [label,value] of [["سن اعلامی (سال)","۲۵"],["قد (سانتی‌متر)","۱۷۵"],["وزن (کیلوگرم)","۷۲"],
      ["هدف از همکاری","هدف مصنوعی فایل خصوصی"],["سابقهٔ تمرین","سابقهٔ مصنوعی"],["محل تمرین","خانهٔ نمایشی"],["تجهیزات در دسترس","زیرانداز مصنوعی"]])
      await page.getByLabel(label,{exact:true}).fill(value);
    await page.getByLabel("شنبه",{exact:true}).check();
    await page.getByLabel("با اشتراک همین ارزیابی اولیه با مربی مشخص‌شده موافقم",{exact:true}).check();
    await page.getByRole("button",{name:"ارسال درخواست همکاری",exact:true}).click();
    await expect(page).toHaveURL(/\/athlete\/engagements\/[0-9a-f-]+$/);const id=page.url().split("/").at(-1)!;createdEngagement=id;
    await coach.goto(`http://localhost:8089/coach/engagements/${id}`);
    await coach.getByRole("button",{name:"پذیرش درخواست",exact:true}).click();
    await expect(coach.getByText("پذیرفته‌شده؛ در انتظار پرداخت",{exact:true})).toBeVisible();
    stage="actual payment and optional empty draft";
    await page.getByRole("button",{name:"به‌روزرسانی وضعیت",exact:true}).click();
    await page.getByRole("button",{name:"شروع پرداخت نمایشی",exact:true}).click();
    await page.getByLabel("نتیجهٔ درگاه نمایشی",{exact:true}).selectOption("SUCCESS");
    await page.getByRole("button",{name:"اجرای سناریوی پرداخت نمایشی",exact:true}).click();
    await expect(page.getByText("همکاری فعال",{exact:true})).toBeVisible();
    const sensitive=page.getByRole("region",{name:"ارزیابی حساس اختیاری",exact:true});
    await sensitive.getByRole("button",{name:"ذخیرهٔ پیش‌نویس خصوصی",exact:true}).click();
    await expect(sensitive.getByText("پیش‌نویس خصوصی ذخیره شد؛ هنوز با مربی به اشتراک گذاشته نشده است.",{exact:true})).toBeVisible();
    stage="real multipart upload and private metadata";
    const files=page.getByRole("region",{name:"فایل‌های خصوصی ارزیابی",exact:true});
    await files.getByLabel("فایل خصوصی JPEG، PNG یا PDF",{exact:true}).setInputFiles({name:"synthetic-invalid.png",mimeType:"image/png",buffer:Buffer.from("not an image")});
    await files.getByRole("button",{name:"بارگذاری فایل خصوصی",exact:true}).click();
    await expect(files.getByRole("alert")).toContainText("فایل معتبر");
    await expect(files.getByText("فایل خصوصی ندارید.",{exact:true})).toBeVisible();
    expect(await syntheticFileFixture(page,id,"seed-nine")).toBe(9);
    await files.getByRole("button",{name:"دریافت دوبارهٔ فایل‌ها",exact:true}).click();
    await expect(files.getByText(/نگهداری‌شده: ۹ از ۱۰/)).toBeVisible();
    const chooserReady=page.waitForEvent("filechooser");
    await files.getByRole("button",{name:"انتخاب فایل خصوصی",exact:true}).click();
    await (await chooserReady).setFiles({name:"synthetic.png",mimeType:"image/png",
      buffer:Buffer.from(samplePng,"base64")});
    let firstUpload=true;
    await page.route(`**/api/v1/engagements/${id}/assessment-files/`,async route=>{
      if(route.request().method()!=="POST"||!firstUpload)return route.continue();
      firstUpload=false;
      try {const committed=await route.fetch();expect(committed.status()).toBe(201);}
      finally {await route.abort("connectionfailed");}
    });
    await files.getByRole("button",{name:"بارگذاری فایل خصوصی",exact:true}).click();
    await expect(files.getByRole("alert")).toContainText("نتیجهٔ بارگذاری مشخص نیست");
    stage="last-slot committed upload replay after lost response";
    await expect(files.getByText(/نگهداری‌شده: ۱۰ از ۱۰/)).toBeVisible();
    await expect(files.getByRole("button",{name:"بارگذاری فایل خصوصی",exact:true})).toBeEnabled();
    await files.getByRole("button",{name:"بارگذاری فایل خصوصی",exact:true}).click();
    await expect(files.getByText("فایل خصوصی آماده است؛ بارگذاری به‌معنای اشتراک نیست.",{exact:true})).toBeVisible();
    await expect(files.getByText("آماده و خصوصی",{exact:true})).toHaveCount(10);
    const folder=resolve("../docs/verification/p2-017/screenshots",`run-${Date.now()}`);mkdirSync(folder,{recursive:true});
    await files.screenshot({path:resolve(folder,"owner-private-file-mobile.png")});
    stage="verified optional deletion";
    const uploaded=files.getByRole("listitem").last();
    await uploaded.getByRole("button",{name:"حذف فایل خصوصی",exact:true}).click();
    await uploaded.getByRole("button",{name:"تأیید حذف فایل",exact:true}).click();
    await expect(files.getByText("حذف فیزیکی فایل تأیید شد.",{exact:true})).toBeVisible();
    expect(await syntheticFileFixture(page,id,"cleanup")).toBe(0);
    await files.getByRole("button",{name:"دریافت دوبارهٔ فایل‌ها",exact:true}).click();
    await expect(files.getByText("فایل خصوصی ندارید.",{exact:true})).toBeVisible();
    await expect(page.getByText("همکاری فعال",{exact:true})).toBeVisible();
    await files.screenshot({path:resolve(folder,"verified-file-deletion-mobile.png")});
    expect(await page.evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth)).toBe(true);
  }catch {throw new Error(`Private-file browser verification failed during ${stage}; private credentials omitted`);}
  finally {
    try {if(createdEngagement)expect(await syntheticFileFixture(page,createdEngagement,"cleanup")).toBe(0);}
    finally {
      try {if(createdEngagement)expect(await syntheticFileFixture(page,createdEngagement,"close-engagement")).toBe(0);}
      finally {await coachContext.close();}
    }
  }
});
