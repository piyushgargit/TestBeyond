import { test, expect } from '@playwright/test';

test('ShopEase search enforces documented keyword behavior and boundaries', async ({ page }) => {
  await page.goto('/');
  const search = page.getByLabel('Search products');
  await expect(search).toHaveAttribute('minlength', '2');
  await expect(search).toHaveAttribute('maxlength', '100');
  await search.fill('ultrawidget'); await page.getByRole('button', { name: 'Apply Filters' }).click();
  await expect(page.getByRole('heading', { name: 'UltraWidget' })).toBeVisible();
  await search.fill('Wiget'); await page.getByRole('button', { name: 'Apply Filters' }).click();
  await expect(page.getByRole('heading', { name: /Widget/ }).first()).toBeVisible();
  await search.fill('sku 12345'); await page.getByRole('button', { name: 'Apply Filters' }).click();
  await expect(page.getByRole('heading', { name: 'UltraWidget' })).toBeVisible();
  await page.goto('/?q=a'); await expect(page.getByRole('alert')).toContainText('Search term must be between 2 and 100 characters');
  await page.goto(`/?q=${'x'.repeat(101)}`); await expect(page.getByRole('alert')).toContainText('Search term must be between 2 and 100 characters');
  await page.goto('/?q=UnmatchableProduct123'); await expect(page.getByRole('status')).toContainText('No Results Found');
  await page.getByTestId('clear-search').click(); await expect(search).toHaveValue('');
  await expect(page.getByTestId('product-1')).toBeVisible();
});
