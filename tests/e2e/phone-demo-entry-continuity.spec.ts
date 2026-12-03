import { phoneTest } from './private-phone-test';
import { expect } from '@playwright/test';
import { registerPublic } from './public-account';

phoneTest('authenticated public entry cannot expose an obsolete duplicate login form', async ({page,request})=>{
  await registerPublic(page,request,'athlete');
  await page.goto('/sign-in');
  await expect(page.getByTestId('own-role')).toBeVisible();
  await expect(page).toHaveURL(/\/complete-profile$/);
  await expect(page.getByLabel('شمارهٔ همراه',{exact:true})).toHaveCount(0);
});
