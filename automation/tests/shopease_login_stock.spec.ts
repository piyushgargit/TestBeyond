import { test, expect } from '@playwright/test';

test('ShopEase login locks temporarily and SKU-106 reports out of stock', async ({ page }) => {
  await page.request.post('/reset-demo');
  await page.goto('/dashboard');
  await expect(page).toHaveURL(/\/login$/);
  for (let attempt = 0; attempt < 5; attempt++) {
    await page.getByLabel('Email').fill('jane.doe@example.com');
    await page.getByLabel('Password', { exact: true }).fill('IncorrectP@ss');
    await page.getByRole('button', { name: 'Login' }).click();
  }
  await expect(page.getByRole('alert')).toContainText('Invalid email or password');
  await page.getByLabel('Email').fill('jane.doe@example.com');
  await page.getByLabel('Password', { exact: true }).fill('SecureP@ss123');
  await page.getByRole('button', { name: 'Login' }).click();
  await expect(page.getByRole('alert')).toContainText('Account is locked');
  await page.setExtraHTTPHeaders({ 'X-ShopEase-Demo-Time': String(Math.floor(Date.now() / 1000) + 901) });
  await page.getByLabel('Email').fill('Jane.Doe@example.com');
  await page.getByLabel('Password', { exact: true }).fill('SecureP@ss123');
  await page.getByRole('button', { name: 'Login' }).click();
  await expect(page.getByTestId('account-dashboard')).toContainText('Welcome, Jane');
  await page.goto('/logout');
  await page.goto('/dashboard');
  await expect(page).toHaveURL(/\/login$/);

  await page.request.post('/reset-demo');
  await page.goto('/login');
  await page.getByLabel('Email').fill('qa.customer@shopease.test');
  await page.getByLabel('Password', { exact: true }).fill('ValidPass1!');
  await page.getByRole('button', { name: 'Login' }).click();
  await page.goto('/');
  await page.getByTestId('product-7').getByRole('button', { name: 'Add to Cart' }).click();
  await expect(page.getByRole('alert')).toContainText('Product is out of stock');
  await expect(page.getByTestId('cart-line-SKU-106')).toHaveCount(0);
});
