import { test, expect } from '@playwright/test';

test('ShopEase filters compose, validate ranges, sort, and clear', async ({ page }) => {
  await page.goto('/');
  await page.getByLabel('Category').selectOption('Electronics');
  await page.getByRole('button', { name: 'Apply Filters' }).click();
  await expect(page.getByTestId('product-1')).toBeVisible();
  await expect(page.getByTestId('product-2')).toHaveCount(0);

  await page.goto('/');
  await page.getByLabel('Minimum Price').fill('50'); await page.getByLabel('Maximum Price').fill('200');
  await page.getByRole('button', { name: 'Apply Filters' }).click();
  await expect(page.getByRole('heading', { name: 'Filter Boundary Low' })).toBeVisible();
  await expect(page.getByRole('heading', { name: 'Filter Boundary High' })).toBeVisible();

  await page.goto('/'); await page.getByLabel('Minimum Price').fill('300'); await page.getByLabel('Maximum Price').fill('100'); await page.getByRole('button', { name: 'Apply Filters' }).click();
  await expect(page.getByRole('alert')).toContainText('Minimum price cannot exceed maximum price');
  await page.goto('/?min_price=-1'); await expect(page.getByRole('alert')).toContainText('Price filters must be non-negative numbers');

  await page.goto('/?min_price=50&max_price=200&sort=price_asc');
  const prices = await page.locator('[data-testid^="product-price-"]').allTextContents();
  const values = prices.map(x => Number(x.match(/₹([\d.]+)/)?.[1]));
  expect(values).toEqual([...values].sort((a,b) => a-b));

  await page.goto('/?category=Unicorn%20Electronics&min_price=10000&max_price=20000'); await expect(page.getByRole('status')).toContainText('No Results Found');
  await page.goto('/?category=Electronics&availability=in_stock&min_price=50&max_price=200');
  await expect(page.getByRole('heading', { name: 'Filter Boundary Low' })).toBeVisible(); await expect(page.getByRole('heading', { name: 'Filter Boundary High' })).toHaveCount(0);
  await page.getByTestId('clear-filters').click(); await expect(page.getByTestId('product-1')).toBeVisible();
});
