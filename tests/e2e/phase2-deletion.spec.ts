import { test,expect } from '@playwright/test';
import { execFileSync } from 'node:child_process';
import { mkdirSync } from 'node:fs';
import { resolve } from 'node:path';
import { phase2Fixture,installSyntheticSessions,activateSyntheticEngagement } from './phase2Synthetic';

const fixture=phase2Fixture();test.use({baseURL:'http://localhost:8089',trace:'off',screenshot:'off'});
test.skip(!fixture,'No isolated synthetic fixture; skipped is not acceptance');

function runMarkedDeletionWorker(engagementId:string) {
  try{execFileSync('docker',['exec','fcp-p2-test-backend_browser-1','python','-c',[
    'import os,sys,django; django.setup()',
    "assert os.environ.get('FCP_ENVIRONMENT')=='test' and os.environ.get('FCP_PHASE2_PROFILE')=='phase2-test'",
    'from django.db import connection',
    "with connection.cursor() as c:\n c.execute(\"SELECT current_database(),current_user,shobj_description(oid,'pg_database') FROM pg_database WHERE datname=current_database()\"); assert c.fetchone()==('fcp_phase2_test','fcp_app','fcp-phase2-isolated-v1')",
    'from uuid import UUID',
    'from apps.assessments.models import AssessmentSection',
    "assert AssessmentSection.objects.filter(engagement_id=UUID(sys.argv[1]),kind='SENSITIVE',deletion_effective_at__isnull=False).exists()",
    'from django.core.management import call_command',
    "call_command('run_phase2_work',once=True,max_items=100)",
  ].join('\n'),engagementId],{stdio:'pipe',timeout:60_000});}
  catch{throw new Error('Marked synthetic deletion worker did not confirm execution; private diagnostics omitted');}
}

test('owner erases an optional field, then the whole sensitive section with truthful worker-confirmed cleanup',async({page,context,browser})=>{
  test.setTimeout(120_000);const coachContext=await browser.newContext();const coach=await coachContext.newPage();let stage='real synthetic cooperation';
  let releaseRetainedRead=()=>{};
  try{
    await installSyntheticSessions(context,coachContext,fixture!);await page.setViewportSize({width:390,height:844});
    const id=await activateSyntheticEngagement(page,coach,fixture!);
    const sensitive=page.getByRole('region',{name:'ارزیابی حساس اختیاری',exact:true});
    await sensitive.getByLabel('آسیب‌های مرتبط (اختیاری)',{exact:true}).fill('آسیب کاملاً مصنوعی برای حذف');
    await sensitive.getByLabel('محدودیت‌های پزشکی مرتبط (اختیاری)',{exact:true}).fill('متن کاملاً مصنوعی باقی‌مانده');
    await sensitive.getByRole('button',{name:'ذخیرهٔ پیش‌نویس خصوصی',exact:true}).click();
    await expect(sensitive.getByText('پیش‌نویس خصوصی ذخیره شد؛ هنوز با مربی به اشتراک گذاشته نشده است.',{exact:true})).toBeVisible();
    const files=page.getByRole('region',{name:'فایل‌های خصوصی ارزیابی',exact:true});
    await files.getByLabel('فایل خصوصی JPEG، PNG یا PDF',{exact:true}).setInputFiles({name:'synthetic.png',mimeType:'image/png',
      buffer:Buffer.from('iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAIAAACQkWg2AAAAI0lEQVR4nGPUqAhgIAUwkaSaYVQDcYCJSHVwMKqBGEByKAEAETUBEMc464QAAAAASUVORK5CYII=','base64')});
    await files.getByRole('button',{name:'بارگذاری فایل خصوصی',exact:true}).click();
    await expect(files.getByText('آماده و خصوصی',{exact:true})).toBeVisible();
    await files.getByLabel('اشتراک فایل ۱ با مربی در نسخهٔ تازه',{exact:true}).check();
    await sensitive.getByLabel('با اشتراک همین نسخهٔ ذخیره‌شده با مربی مشخص‌شده موافقم',{exact:true}).check();
    await sensitive.getByRole('button',{name:'اشتراک نسخهٔ تازه',exact:true}).click();
    await expect(sensitive.getByText('نسخهٔ مشترک ثبت‌شده: ۱',{exact:true})).toBeVisible();
    stage='optional field deletion controls';
    const privacy=page.getByRole('region',{name:'مدیریت حریم ارزیابی حساس',exact:true});
    await expect(privacy).toBeVisible();
    await privacy.getByLabel('فیلد اختیاری برای حذف',{exact:true}).selectOption('injuries');
    await privacy.getByRole('button',{name:'حذف فقط این فیلد',exact:true}).click();
    await privacy.getByRole('button',{name:'تأیید حذف فیلد',exact:true}).click();
    await expect(sensitive.getByLabel('آسیب‌های مرتبط (اختیاری)',{exact:true})).toHaveValue('');
    await expect(sensitive.getByLabel('محدودیت‌های پزشکی مرتبط (اختیاری)',{exact:true})).toHaveValue('متن کاملاً مصنوعی باقی‌مانده');
    await expect(page.getByText('همکاری فعال',{exact:true})).toBeVisible();
    await coach.getByRole('button',{name:'به‌روزرسانی وضعیت',exact:true}).click();
    await expect(coach.getByRole('button',{name:'دریافت فایل خصوصی',exact:true})).toHaveCount(0);
    stage='whole optional assessment logical deletion';
    await page.clock.install();
    await privacy.getByRole('button',{name:'حذف کامل این ارزیابی',exact:true}).click();
    await privacy.getByRole('button',{name:'تأیید حذف ارزیابی حساس',exact:true}).click();
    const status=page.getByRole('region',{name:'وضعیت حذف ارزیابی',exact:true});
    await expect(status.getByText('حذف فیزیکی در انتظار تأیید است.',{exact:true})).toBeVisible();
    await expect(sensitive).toHaveCount(0);
    stage='hidden-tab deletion polling pause and visible refresh';
    let hiddenReads=0;
    const trackRead=(request:import('@playwright/test').Request)=>{if(new URL(request.url()).pathname.endsWith('/deletion-status/'))hiddenReads++;};
    page.on('request',trackRead);
    const visiblePoll=page.waitForResponse(response=>new URL(response.url()).pathname.endsWith('/deletion-status/'));
    await page.clock.runFor(6000);expect((await visiblePoll).status()).toBe(200);
    await expect(status.getByText('حذف فیزیکی در انتظار تأیید است.',{exact:true})).toBeVisible();hiddenReads=0;
    await page.evaluate(()=>{Object.defineProperty(document,'visibilityState',{configurable:true,value:'hidden'});document.dispatchEvent(new Event('visibilitychange'));});
    await page.clock.runFor(11000);
    // Observe the real network turn as well as advancing the browser clock;
    // an immediate count assertion can miss a queued React/fetch callback.
    await page.waitForResponse(response=>new URL(response.url()).pathname.endsWith('/deletion-status/'),{timeout:1000}).catch(()=>null);
    stage=`hidden-tab polling observed ${hiddenReads} requests`;
    expect(hiddenReads).toBe(0);
    const resumed=page.waitForResponse(response=>new URL(response.url()).pathname.endsWith('/deletion-status/'));
    await page.evaluate(()=>{Object.defineProperty(document,'visibilityState',{configurable:true,value:'visible'});document.dispatchEvent(new Event('visibilitychange'));});
    expect((await resumed).status()).toBe(200);page.off('request',trackRead);await page.clock.resume();
    stage='actual isolated worker verification';runMarkedDeletionWorker(id);
    await status.getByRole('button',{name:'دریافت دوبارهٔ وضعیت حذف',exact:true}).click();
    await expect(status.getByText('حذف فیزیکی در انتظار تأیید است.',{exact:true})).toHaveCount(0);
    await expect(status.getByText('حذف تأیید شده است.',{exact:true})).toHaveCount(2);
    await expect(page.getByText('همکاری فعال',{exact:true})).toBeVisible();
    expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth)).toBe(true);
    const folder=resolve('../docs/verification/p2-019/screenshots',`run-${Date.now()}`);mkdirSync(folder,{recursive:true});
    await page.screenshot({path:resolve(folder,'verified-assessment-deletion-mobile.png'),fullPage:true});
    stage='retained cutoff display and fresh-authorization timer';
    let retainedReads=0;let markRetainedRefresh=()=>{};
    const retainedRefresh=new Promise<void>(resolve=>{markRetainedRefresh=resolve;});
    const allowRetainedResponse=new Promise<void>(resolve=>{releaseRetainedRead=resolve;});
    await page.route(`**/api/v1/engagements/${id}/assessment/`,async route=>{
      const actual=await route.fetch();retainedReads++;
      if(retainedReads===1){
        const body=await actual.json();
        // Complementary frontend timer seam only: preserve the actual clinical
        // body/status and shorten just the server deadline metadata. Real API
        // before/exact/after30day denial is verified separately on PostgreSQL.
        body.retention_due_at=new Date(Date.parse(body.server_now)+2000).toISOString();
        await route.fulfill({response:actual,json:body});
      }else{markRetainedRefresh();await allowRetainedResponse;await route.fulfill({response:actual});}
    });
    await page.getByRole('button',{name:'پس‌گرفتن رضایت ارزیابی اولیه',exact:true}).click();
    await page.getByLabel('پیامد بستن همکاری و بازپرداخت را می‌پذیرم',{exact:true}).check();
    await page.getByRole('button',{name:'تأیید پس‌گرفتن رضایت',exact:true}).click();
    await expect(page.getByText('همکاری لغو شده',{exact:true})).toBeVisible();
    await expect(page.getByText(/^مهلت نگهداری ارزیابی:/)).toBeVisible();
    await expect(page.getByText('هدف مصنوعی آزمون حذف',{exact:true})).toBeVisible();
    await Promise.race([retainedRefresh,page.waitForTimeout(7000).then(()=>{throw new Error('Retained cutoff did not refetch');})]);
    await expect(page.getByText('هدف مصنوعی آزمون حذف',{exact:true})).toHaveCount(0);
    releaseRetainedRead();
  }catch{throw new Error('Assessment deletion browser failed during '+stage+'; private credentials omitted');}
  finally{releaseRetainedRead();await coachContext.close();}
});
