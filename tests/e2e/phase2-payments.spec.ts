import { test, expect, type Page, type BrowserContext, type Browser } from "@playwright/test";
import { readFileSync, mkdirSync } from "node:fs";
import { resolve } from "node:path";
import { randomUUID } from "node:crypto";
import { execFileSync } from "node:child_process";

type Fixture={purpose:string;environment:string;base_url:string;request_athlete:{refresh:string};
  request_coach:{refresh:string;offering_id:string;package_id:string}};
const location=process.env.FCP_PHASE2_BROWSER_FIXTURE;
const fixture:Fixture|null=location?JSON.parse(readFileSync(location,"utf8")):null;
if(fixture&&(fixture.purpose!=="phase2-isolated-browser-synthetic"||fixture.environment!=="phase2-test"||fixture.base_url!=="http://localhost:8089"))
  throw new Error("Isolated synthetic payment fixture required");
test.use({baseURL:"http://localhost:8089",trace:"off",screenshot:"off"});
test.skip(!fixture,"No isolated fixture; no acceptance inferred from skip");

function runMarkedFinancialOperation(engagementId:string,mode:"worker"|"off-page") {
  try{
    execFileSync("docker",["exec","fcp-p2-test-backend_browser-1","python","-c",[
      "import os,sys,django; django.setup()",
      "assert os.environ.get('FCP_ENVIRONMENT')=='test' and os.environ.get('FCP_PHASE2_PROFILE')=='phase2-test'",
      "from django.db import connection",
      "with connection.cursor() as c:\n c.execute(\"SELECT current_database(),current_user,shobj_description(oid,'pg_database') FROM pg_database WHERE datname=current_database()\"); assert c.fetchone()==('fcp_phase2_test','fcp_app','fcp-phase2-isolated-v1')",
      "from uuid import UUID,uuid4",
      "from apps.finance.models import Invoice,RefundObligation",
      "invoice=Invoice.objects.get(engagement_id=UUID(sys.argv[1])); assert invoice.engagement.state=='CANCELLED'",
      "if sys.argv[2]=='worker':\n from django.core.management import call_command\n call_command('run_phase2_work',once=True,max_items=100)",
      "elif sys.argv[2]=='off-page':\n from apps.finance.mock_gateway import start_charge\n from apps.finance.services import reconcile_mock_charge\n from apps.finance.refunds import process_refund\n assert RefundObligation.objects.filter(invoice=invoice,state='CONFIRMED').count()==1\n for index in range(20):\n  fact=start_charge(merchant_request_key='off-page:'+uuid4().hex,invoice_reference=invoice.pk,amount_irr=1000000)\n  event=reconcile_mock_charge(invoice_id=invoice.pk,provider_transaction_id=fact.transaction_id)\n  if index<19: assert process_refund(RefundObligation.objects.get(charge_event=event).pk) is True\n assert RefundObligation.objects.filter(invoice=invoice,state='CONFIRMED').count()==20\n assert RefundObligation.objects.filter(invoice=invoice,state='PENDING').count()==1",
      "else: raise RuntimeError('Invalid synthetic operation')",
    ].join("\n"),engagementId,mode],{encoding:"utf8",timeout:20_000,stdio:"pipe"});
  }catch{throw new Error("Marked isolated financial operation failed; private output omitted");}
}

async function acceptedCheckout(page:Page,context:BrowserContext,browser:Browser) {
  try{await context.addCookies([{name:"fcp_refresh",value:fixture!.request_athlete.refresh,domain:"localhost",
    path:"/api/v1/auth/session/",httpOnly:true,secure:false,sameSite:"Strict"}]);}
  catch{throw new Error("Private session setup failed; credentials omitted");}
  await page.setViewportSize({width:390,height:844});
  await page.goto(`/athlete/engagements/new?coach_id=${fixture!.request_coach.offering_id}&package_id=${fixture!.request_coach.package_id}`);
  for(const [label,value] of [["سن اعلامی (سال)","۲۵"],["قد (سانتی‌متر)","۱۷۵"],["وزن (کیلوگرم)","۷۲"],
    ["هدف از همکاری","هدف مصنوعی برای آزمون پرداخت"],["سابقهٔ تمرین","سابقهٔ کاملاً مصنوعی"],["محل تمرین","خانهٔ نمایشی"],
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
    await coach.getByRole("button",{name:"پذیرش درخواست",exact:true}).click();
    await expect(coach.getByText("پذیرفته‌شده؛ در انتظار پرداخت",{exact:true})).toBeVisible();
    return {coachContext,coach,id};
  }catch(error){await coachContext.close();throw error;}
}

test("real Mock failure retry and pending reload lead to activation, then truthful full-refund cancellation",async({page,context,browser})=>{
  test.setTimeout(90_000);
  const {coachContext,coach,id}=await acceptedCheckout(page,context,browser);
  try{
    await page.getByRole("button",{name:"به‌روزرسانی وضعیت",exact:true}).click();
    await expect(page.getByRole("button",{name:"شروع پرداخت نمایشی",exact:true})).toBeVisible();
    const creationKeys:string[]=[];
    await page.route("**/api/v1/engagements/*/payment-attempts/",route=>{
      if(route.request().method()!=="POST")return route.continue();
      creationKeys.push(route.request().headers()["idempotency-key"]??"");
      return creationKeys.length===1?route.abort("connectionfailed"):route.continue();
    });
    await page.getByRole("button",{name:"شروع پرداخت نمایشی",exact:true}).click();
    await expect(page.getByRole("alert")).toBeVisible();
    await page.getByRole("button",{name:"شروع پرداخت نمایشی",exact:true}).click();
    await expect.poll(()=>creationKeys.length).toBe(2);expect(creationKeys[0]).toBeTruthy();expect(creationKeys[1]).toBe(creationKeys[0]);
    await page.getByLabel("نتیجهٔ درگاه نمایشی",{exact:true}).selectOption("FAILURE");
    const outcomeKeys:string[]=[];
    await page.route("**/api/v1/payment-attempts/*/mock-outcome/",route=>{
      outcomeKeys.push(route.request().headers()["idempotency-key"]??"");
      return outcomeKeys.length===1?route.abort("connectionfailed"):route.continue();
    });
    await page.getByRole("button",{name:"اجرای سناریوی پرداخت نمایشی",exact:true}).click();
    await expect(page.getByRole("alert")).toBeVisible();
    await expect(page.getByLabel("نتیجهٔ درگاه نمایشی",{exact:true})).toHaveValue("FAILURE");
    await page.getByRole("button",{name:"اجرای سناریوی پرداخت نمایشی",exact:true}).click();
    await expect.poll(()=>outcomeKeys.length).toBe(2);expect(outcomeKeys[0]).toBeTruthy();expect(outcomeKeys[1]).toBe(outcomeKeys[0]);
    await expect(page.getByText("تلاش پرداخت ناموفق بود.",{exact:true})).toBeVisible();
    await page.reload();
    await page.getByRole("button",{name:"تلاش تازهٔ پرداخت نمایشی",exact:true}).click();
    await page.getByLabel("نتیجهٔ درگاه نمایشی",{exact:true}).selectOption("PENDING");
    await page.getByRole("button",{name:"اجرای سناریوی پرداخت نمایشی",exact:true}).click();
    await expect(page.getByText("تا تعیین نتیجهٔ این تلاش، تلاش تازه‌ای ساخته نمی‌شود.",{exact:true})).toBeVisible();
    await page.reload();
    await expect(page.getByRole("button",{name:"بررسی نتیجهٔ پرداخت",exact:true})).toBeVisible();
    await expect(page.getByRole("button",{name:"تلاش تازهٔ پرداخت نمایشی",exact:true})).toHaveCount(0);
    const folder=resolve("../docs/verification/p2-013/screenshots",`run-${Date.now()}-${randomUUID()}`);mkdirSync(folder,{recursive:true});
    await page.screenshot({path:resolve(folder,"pending-payment-after-reload.png"),fullPage:true});
    await page.waitForTimeout(5100); // Actual documented synthetic provider delay, no forged response/clock.
    await page.getByRole("button",{name:"بررسی نتیجهٔ پرداخت",exact:true}).click();
    await expect(page.getByText("همکاری فعال",{exact:true})).toBeVisible();
    await expect(page.getByText("پرداخت نمایشی تأیید شده است.",{exact:true})).toBeVisible();
    await page.screenshot({path:resolve(folder,"actual-activated-engagement.png"),fullPage:true});
    await page.getByRole("button",{name:"لغو همکاری",exact:true}).click();
    await page.getByRole("button",{name:"تأیید لغو همکاری",exact:true}).click();
    await expect(page.getByText("همکاری لغو شده",{exact:true})).toBeVisible();
    await expect(page.getByText("بازپرداخت وجه در انتظار تأیید درگاه نمایشی است. ثبت تعهد به‌معنای برگشت تأییدشدهٔ وجه نیست.",{exact:true})).toBeVisible();
    await expect(page.getByText("بازپرداخت تأییدشده در تاریخچه ثبت شده است.",{exact:true})).toHaveCount(0);
    expect(await page.evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth)).toBe(true);
    await page.screenshot({path:resolve(folder,"closed-with-actual-refund-pending.png"),fullPage:true});
    await expect(page.getByRole("button",{name:"نمایش تاریخچهٔ مالی",exact:true})).toBeVisible();
    let allowHistory=false;
    await page.route("**/api/v1/engagements/*/financial-history/",route=>{
      return allowHistory?route.continue():route.abort("connectionfailed");
    });
    await page.getByRole("button",{name:"نمایش تاریخچهٔ مالی",exact:true}).click();
    await expect(page.getByRole("button",{name:"دریافت دوبارهٔ تاریخچه",exact:true})).toBeVisible();
    allowHistory=true;
    await page.getByRole("button",{name:"دریافت دوبارهٔ تاریخچه",exact:true}).click();
    await expect(page.getByText("نگهداری وجه امانی",{exact:true})).toBeVisible();
    await expect(page.getByText("ثبت تعهد بازپرداخت کامل",{exact:true})).toBeVisible();
    await expect(page.getByText("وضعیت بازپرداخت: در انتظار تأیید",{exact:true})).toBeVisible();
    const historyFolder=resolve("../docs/verification/p2-014/screenshots",`run-${Date.now()}-${randomUUID()}`);mkdirSync(historyFolder,{recursive:true});
    await page.screenshot({path:resolve(historyFolder,"real-athlete-financial-history.png"),fullPage:true});
    await coach.reload();
    await coach.getByRole("button",{name:"نمایش تاریخچهٔ مالی",exact:true}).click();
    await expect(coach.getByText("ثبت تعهد بازپرداخت کامل",{exact:true})).toBeVisible();
    await expect(coach.getByRole("button",{name:"شروع پرداخت نمایشی",exact:true})).toHaveCount(0);
    let refundReads=0;
    await page.route("**/api/v1/engagements/*/refunds/",route=>{refundReads+=1;return route.continue();});
    await expect.poll(()=>refundReads,{timeout:12_000}).toBeGreaterThan(0);
    runMarkedFinancialOperation(id,"worker");
    await expect(page.getByText("بازپرداخت تأییدشده در تاریخچه ثبت شده است.",{exact:true})).toBeVisible({timeout:20_000});
    await page.getByRole("button",{name:"نمایش تاریخچهٔ مالی",exact:true}).click();
    await expect(page.getByText("بازگشت تأییدشدهٔ وجه",{exact:true})).toBeVisible();
    await expect(page.getByText("وضعیت بازپرداخت: تأیید شده",{exact:true})).toBeVisible();
    await page.screenshot({path:resolve(historyFolder,"actual-worker-confirmed-refund-history.png"),fullPage:true});
    runMarkedFinancialOperation(id,"off-page");
    await page.getByRole("button",{name:"به‌روزرسانی وضعیت",exact:true}).click();
    await expect(page.getByText("بازپرداخت وجه در انتظار تأیید درگاه نمایشی است. ثبت تعهد به‌معنای برگشت تأییدشدهٔ وجه نیست.",{exact:true})).toBeVisible();
    await page.getByRole("button",{name:"نمایش تاریخچهٔ مالی",exact:true}).click();
    await expect(page.getByText("وضعیت بازپرداخت: تأیید شده",{exact:true})).toHaveCount(20);
    await expect(page.getByText("وضعیت بازپرداخت: در انتظار تأیید",{exact:true})).toHaveCount(0);
    runMarkedFinancialOperation(id,"worker");
    await expect(page.getByText("بازپرداخت تأییدشده در تاریخچه ثبت شده است.",{exact:true})).toBeVisible({timeout:15_000});
  }finally{await coachContext.close();}
});

test("delayed genuine activation response cannot restore state after concurrent coach cancellation",async({page,context,browser})=>{
  test.setTimeout(60_000);
  const {coachContext,coach}=await acceptedCheckout(page,context,browser);
  let release:()=>void=()=>{};
  const hold=new Promise<void>(resolve=>{release=resolve;});
  try{
    await page.getByRole("button",{name:"به‌روزرسانی وضعیت",exact:true}).click();
    await page.getByRole("button",{name:"شروع پرداخت نمایشی",exact:true}).click();
    let captured:()=>void=()=>{},delivered:()=>void=()=>{};
    const ready=new Promise<void>(resolve=>{captured=resolve;});
    const done=new Promise<void>(resolve=>{delivered=resolve;});
    await page.route("**/api/v1/payment-attempts/*/mock-outcome/",async route=>{
      const response=await route.fetch(); // Real successful provider/API result, only transport delayed.
      expect(response.status()).toBe(200);
      expect((await response.json()).engagement.effective_state).toBe("ACTIVE");
      captured();await hold;await route.fulfill({response});delivered();
    });
    await page.getByRole("button",{name:"اجرای سناریوی پرداخت نمایشی",exact:true}).click();await ready;
    await coach.reload();await expect(coach.getByText("همکاری فعال",{exact:true})).toBeVisible();
    await coach.getByRole("button",{name:"لغو همکاری",exact:true}).click();
    await coach.getByRole("button",{name:"تأیید لغو همکاری",exact:true}).click();
    await expect(coach.getByText("همکاری لغو شده",{exact:true})).toBeVisible();
    await page.evaluate(()=>window.dispatchEvent(new Event("focus")));
    await expect(page.getByText("همکاری لغو شده",{exact:true})).toBeVisible();
    release();await done;
    await expect(page.getByText("همکاری فعال",{exact:true})).toHaveCount(0);
    await expect(page.getByText("همکاری لغو شده",{exact:true})).toBeVisible();
    await expect(page.getByRole("button",{name:"شروع پرداخت نمایشی",exact:true})).toHaveCount(0);
  }finally{release();await coachContext.close();}
});

test("first history read refreshes a pending header after actual refund while history was closed",async({page,context,browser})=>{
  test.setTimeout(60_000);
  const {coachContext,id}=await acceptedCheckout(page,context,browser);
  try{
    await page.getByRole("button",{name:"به‌روزرسانی وضعیت",exact:true}).click();
    await page.getByRole("button",{name:"شروع پرداخت نمایشی",exact:true}).click();
    await page.getByRole("button",{name:"اجرای سناریوی پرداخت نمایشی",exact:true}).click();
    await expect(page.getByText("همکاری فعال",{exact:true})).toBeVisible();
    await page.getByRole("button",{name:"لغو همکاری",exact:true}).click();
    await page.getByRole("button",{name:"تأیید لغو همکاری",exact:true}).click();
    await expect(page.getByText("بازپرداخت وجه در انتظار تأیید درگاه نمایشی است. ثبت تعهد به‌معنای برگشت تأییدشدهٔ وجه نیست.",{exact:true})).toBeVisible();
    runMarkedFinancialOperation(id,"worker");
    await page.getByRole("button",{name:"نمایش تاریخچهٔ مالی",exact:true}).click();
    await expect(page.getByText("بازپرداخت تأییدشده در تاریخچه ثبت شده است.",{exact:true})).toBeVisible({timeout:15_000});
  }finally{await coachContext.close();}
});
