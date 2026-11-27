import { test, expect } from '@playwright/test';

test('ShopEase registration, login, search, cart, checkout and coupon flow', async ({ page }) => {
  await page.goto('http://127.0.0.1:5001/');
  await expect(page.getByRole('heading', { name: 'ShopEase Catalog' })).toBeVisible();
  await expect(page.locator('body')).toHaveAttribute('data-ready', 'true');
  await page.screenshot({ path: '../demo_evidence/shopease-home.png', fullPage: true });
  const email = `playwright-${Date.now()}@shopease.test`;
  await page.getByRole('link', { name: 'Register' }).click();
  await page.getByLabel('First Name').fill('Playwright'); await page.getByLabel('Last Name').fill('Demo');
  await page.getByLabel('Email').fill(email); await page.getByLabel('Password', { exact: true }).fill('ValidPass1!'); await page.getByLabel('Confirm Password', { exact: true }).fill('ValidPass1!'); await page.getByLabel('Terms and Conditions').check();
  await page.getByRole('button', { name: 'Register' }).click(); await page.getByLabel('Email').fill(email); await page.getByLabel('Password', { exact: true }).fill('ValidPass1!'); await page.getByRole('button', { name: 'Login' }).click();
  await page.getByLabel('Search products').fill('Product 6'); await page.getByRole('button', { name: 'Search' }).click(); await expect(page.locator('article').first()).toContainText('Product 6');
  await page.getByTestId('product-6').getByRole('button', { name: 'Add to Cart' }).click(); await page.getByRole('link', { name: 'Checkout' }).click();
  for (const [label, value] of [['Full Name','Playwright Demo'],['Address','1 Test Lane'],['City','Bengaluru'],['State','Karnataka'],['Postal Code','560001'],['Phone','9876543210'],['Coupon','SAVE10']] as const) await page.getByLabel(label).fill(value);
  await page.getByRole('button', { name: 'Place Order' }).click(); await expect(page.getByRole('heading', { name: 'Order History' })).toBeVisible();
});
