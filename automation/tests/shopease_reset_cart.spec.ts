import { test, expect } from '@playwright/test';

test('ShopEase local password reset is single-use and cart quantities are validated', async ({ page }) => {
  await page.goto('/forgot-password');
  await page.getByLabel('Email').fill('registered_user@test.com');
  await page.getByRole('button', { name: 'Submit' }).click();
  await expect(page.getByRole('status')).toContainText('If your email address is registered');
  const outbox = await page.request.get('/demo/local-reset-link?email=registered_user%40test.com');
  const { reset_url } = await outbox.json();
  await page.goto(reset_url);
  await page.getByLabel('New Password').fill('SecureP@ssw0rd');
  await page.getByLabel('Password Confirmation').fill('SecureP@ssw0rd');
  await page.getByRole('button', { name: 'Reset Password' }).click();
  await expect(page.getByRole('status')).toContainText('Password reset successful');
  await page.goto(reset_url);
  await expect(page.getByRole('alert')).toContainText('This reset link is invalid or expired');

  await page.goto('/login');
  await page.getByLabel('Email').fill('qa.customer@shopease.test');
  await page.getByLabel('Password', { exact: true }).fill('ValidPass1!');
  await page.getByRole('button', { name: 'Login' }).click();
  await page.goto('/');
  await page.getByTestId('product-1').getByRole('button', { name: 'Add to Cart' }).click();
  await page.goto('/');
  await page.getByTestId('product-1').getByRole('button', { name: 'Add to Cart' }).click();
  await expect(page.getByTestId('cart-quantity-SKU-101')).toHaveValue('2');
  await page.getByTestId('cart-quantity-SKU-101').fill('3');
  await page.getByRole('button', { name: 'Update Quantity' }).click();
  await expect(page.getByTestId('cart-quantity-SKU-101')).toHaveValue('3');
  await page.getByTestId('cart-quantity-SKU-101').fill('-1');
  await page.getByRole('button', { name: 'Update Quantity' }).click();
  await expect(page.getByRole('alert')).toContainText('Invalid quantity');
});
