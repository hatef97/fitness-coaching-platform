import type { Page,BrowserContext } from '@playwright/test';
import { expect } from '@playwright/test';
import { readFileSync } from 'node:fs';

type SyntheticFixture={purpose:string;environment:string;base_url:string;request_athlete:{refresh:string};
  request_coach:{refresh:string;offering_id:string;package_id:string}};
export function phase2Fixture():SyntheticFixture|null {
  const location=process.env.FCP_PHASE2_BROWSER_FIXTURE;
  if(!location)return null;
  const fixture:SyntheticFixture=JSON.parse(readFileSync(location,'utf8'));
  if(fixture.purpose!=='phase2-isolated-browser-synthetic'||fixture.environment!=='phase2-test'||fixture.base_url!=='http://localhost:8089')
    throw new Error('Isolated synthetic Phase2 fixture required');
  return fixture;
}

export async function installSyntheticSessions(owner:BrowserContext,coach:BrowserContext,fixture:SyntheticFixture) {
  for(const [context,record] of [[owner,fixture.request_athlete],[coach,fixture.request_coach]] as const)
    await context.addCookies([{name:'fcp_refresh',value:record.refresh,domain:'localhost',path:'/api/v1/auth/session/',httpOnly:true,secure:false,sameSite:'Strict'}]);
}

export async function activateSyntheticEngagement(page:Page,coach:Page,fixture:SyntheticFixture) {
  await page.goto(`/athlete/engagements/new?coach_id=${fixture.request_coach.offering_id}&package_id=${fixture.request_coach.package_id}`);
  for(const [label,value] of [["سن اعلامی (سال)","۲۵"],["قد (سانتی‌متر)","۱۷۵"],["وزن (کیلوگرم)","۷۲"],
    ["هدف از همکاری","هدف مصنوعی آزمون حذف"],["سابقهٔ تمرین","سابقهٔ مصنوعی"],["محل تمرین","خانهٔ نمایشی"],["تجهیزات در دسترس","زیرانداز مصنوعی"]])
    await page.getByLabel(label,{exact:true}).fill(value);
  await page.getByLabel("شنبه",{exact:true}).check();
  await page.getByLabel("با اشتراک همین ارزیابی اولیه با مربی مشخص‌شده موافقم",{exact:true}).check();
  await page.getByRole("button",{name:"ارسال درخواست همکاری",exact:true}).click();
  await expect(page).toHaveURL(/\/athlete\/engagements\/[0-9a-f-]+$/);const id=page.url().split('/').at(-1)!;
  await coach.goto(`http://localhost:8089/coach/engagements/${id}`);
  await coach.getByRole("button",{name:"پذیرش درخواست",exact:true}).click();
  await expect(coach.getByText("پذیرفته‌شده؛ در انتظار پرداخت",{exact:true})).toBeVisible();
  await page.getByRole("button",{name:"به‌روزرسانی وضعیت",exact:true}).click();
  await page.getByRole("button",{name:"شروع پرداخت نمایشی",exact:true}).click();
  await page.getByLabel("نتیجهٔ درگاه نمایشی",{exact:true}).selectOption('SUCCESS');
  await page.getByRole("button",{name:"اجرای سناریوی پرداخت نمایشی",exact:true}).click();
  await expect(page.getByText("همکاری فعال",{exact:true})).toBeVisible();return id;
}
