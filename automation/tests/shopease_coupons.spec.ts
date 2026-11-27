import { test, expect } from '@playwright/test';

test('SAVE10 applies once and recalculates when the cart changes', async ({ page, request, baseURL }) => {
  const target = new URL(baseURL || '');
  expect(target.hostname).toBe('127.0.0.1');
  expect(target.port).toBe('5002'); // Dedicated throwaway demo database only.
  expect((await request.post('/reset-demo')).ok()).toBeTruthy();
  await page.goto('/login');
  await page.getByLabel('Email').fill('qa.customer@shopease.test');
  await page.getByLabel('Password').fill('ValidPass1!');
  await page.getByRole('button', { name: 'Login' }).click();
  for (const id of [1, 2]) {
    await page.goto('/');
    await page.getByTestId(`product-${id}`).getByRole('button', { name: 'Add to Cart' }).click();
  }
  await page.getByLabel('Coupon Code').fill('SAVE10');
  await page.getByRole('button', { name: 'Apply Coupon' }).click();
  await expect(page.getByRole('alert')).toContainText('at least ₹1000');
  await expect(page.getByTestId('cart-discount')).toHaveText('Discount ₹0.00');
  await page.goto('/');
  await page.getByTestId('product-3').getByRole('button', { name: 'Add to Cart' }).click();
  for (let i = 0; i < 2; i++) {
    await page.getByLabel('Coupon Code').fill('SAVE10');
    await page.getByRole('button', { name: 'Apply Coupon' }).click();
    await expect(page.getByTestId('cart-discount')).toHaveText('Discount ₹141.90');
    await expect(page.getByTestId('cart-total')).toHaveText('Final total ₹1277.10');
  }
  await page.goto('/checkout');
  await expect(page.getByTestId('checkout-discount')).toHaveText('Discount ₹141.90');
  await expect(page.getByTestId('checkout-total')).toHaveText('Total ₹1277.10');
  await page.goto('/cart');
  await page.getByTestId('remove-SKU-103').click();
  await expect(page.getByTestId('cart-discount')).toHaveText('Discount ₹0.00');
  await expect(page.getByTestId('active-coupon')).toContainText('not eligible');
  await page.getByRole('button', { name: 'Remove Coupon' }).click();
  await expect(page.getByTestId('active-coupon')).toHaveCount(0);
  await expect(page.getByTestId('cart-total')).toHaveText('Final total ₹809.00');
});

test('a coupon entered at checkout updates the summary before the order is placed', async ({ page, request, baseURL }) => {
  const target = new URL(baseURL || '');
  expect(target.hostname).toBe('127.0.0.1'); expect(target.port).toBe('5002');
  expect((await request.post('/reset-demo')).ok()).toBeTruthy();
  await page.goto('/login'); await page.getByLabel('Email').fill('qa.customer@shopease.test');
  await page.getByLabel('Password').fill('ValidPass1!'); await page.getByRole('button', { name: 'Login' }).click();
  await page.goto('/'); await page.locator('[data-sku="SAVE1000"]').getByRole('button', { name: 'Add to Cart' }).click();
  await page.goto('/checkout'); await page.getByLabel('Coupon', { exact: true }).fill('SAVE10');
  await expect(page.getByTestId('checkout-discount')).toHaveText('Discount ₹100.00');
  await expect(page.getByTestId('checkout-total')).toHaveText('Total ₹900.00');
  await page.getByLabel('Full Name').fill('John Doe'); await page.getByLabel('Address').fill('123 Main St');
  await page.getByLabel('City').fill('Mumbai'); await page.getByLabel('State').fill('MH');
  await page.getByLabel('Postal Code').fill('400050'); await page.getByLabel('Phone').fill('9876543210');
  await page.getByRole('button', { name: 'Place Order' }).click();
  await expect(page.getByRole('heading', { name: /^Order #\d+$/ })).toBeVisible();
  await expect(page.getByText(/Total ₹900\.00/)).toBeVisible();
});
