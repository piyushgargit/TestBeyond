import { test, expect } from '@playwright/test';

test.describe.configure({ mode: 'serial' });

async function login(page: import('@playwright/test').Page) {
  await page.goto('/login');
  await page.getByLabel('Email').fill('qa.customer@shopease.test');
  await page.getByLabel('Password').fill('ValidPass1!');
  await page.getByRole('button', { name: 'Login' }).click();
  await expect(page.getByTestId('account-dashboard')).toBeVisible();
}

async function addProduct(page: import('@playwright/test').Page, id: number) {
  await page.goto('/');
  await page.getByTestId(`product-${id}`).getByRole('button', { name: 'Add to Cart' }).click();
}

test.beforeEach(async ({ request, baseURL }) => {
  const target = new URL(baseURL || '');
  expect(target.hostname).toBe('127.0.0.1');
  expect(target.port).toBe('5002'); // Dedicated throwaway demo database only.
  const response = await request.post('/reset-demo');
  expect(response.ok()).toBeTruthy();
});

test('checkout shows item totals and places one COD order', async ({ page }) => {
  await login(page);
  await addProduct(page, 1);
  await addProduct(page, 2);
  await page.goto('/checkout');
  await expect(page.getByTestId('checkout-item-SKU-101')).toContainText('Electronics Product 1');
  await expect(page.getByTestId('checkout-subtotal')).toHaveText('Subtotal ₹809.00');
  await expect(page.getByText('Shipping ₹0.00')).toBeVisible();
  await expect(page.getByText('Discount ₹0.00')).toBeVisible();
  await page.getByLabel('Full Name').fill('John Doe');
  await page.getByLabel('Address').fill('123 Main St');
  await page.getByLabel('City').fill('Mumbai');
  await page.getByLabel('State').fill('MH');
  await page.getByLabel('Postal Code').fill('400050');
  await page.getByLabel('Phone').fill('9876543210');
  await expect(page.getByLabel('Cash on Delivery')).toBeChecked();
  await page.getByRole('button', { name: 'Place Order' }).click();
  await expect(page.getByRole('heading', { name: /^Order #\d+$/ })).toBeVisible();
  await expect(page.getByRole('status')).toContainText('Order placed successfully');
  await page.goto('/cart');
  await expect(page.getByTestId('cart-line-SKU-101')).toHaveCount(0);
  await expect(page.getByTestId('cart-line-SKU-102')).toHaveCount(0);
});

test('invalid postal code preserves the cart and reports an error', async ({ page }) => {
  await login(page);
  await addProduct(page, 1);
  await page.goto('/checkout');
  await page.getByLabel('Full Name').fill('Alice Smith');
  await page.getByLabel('Address').fill('456 Park Ave');
  await page.getByLabel('City').fill('Pune');
  await page.getByLabel('State').fill('MH');
  await page.getByLabel('Postal Code').fill('ABCDE');
  await expect(page.getByLabel('Postal Code')).toHaveAttribute('aria-invalid', 'true');
  await expect(page.locator('#postal-error')).toBeVisible();
  await page.getByLabel('Phone').fill('9123456789');
  await page.getByRole('button', { name: 'Place Order' }).click();
  await expect(page.getByRole('alert')).toContainText('six-digit postal code');
  await page.goto('/cart');
  await expect(page.getByTestId('cart-line-SKU-101')).toBeVisible();
});

test('empty cart cannot enter checkout', async ({ page }) => {
  await login(page);
  await page.goto('/checkout');
  await expect(page).toHaveURL(/\/cart$/);
  await expect(page.getByRole('alert')).toContainText('Cart is empty');
});
