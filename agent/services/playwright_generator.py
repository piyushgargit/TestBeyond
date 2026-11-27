# -*- coding: utf-8 -*-
"""
Playwright TypeScript Automation Code Generator.
Generates maintainable, typed Playwright tests conforming to Page Object Models.
STRICTLY GENERATION ONLY - DOES NOT EXECUTE TESTS.
"""

import json
import hashlib
import logging
import os
import re
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple

from agent.config import settings
from agent.services.framework_detector import PlaywrightFrameworkDetector
from agent.services.application_context import load_application_context
from agent.services.context_workflow import compile_fixture

logger = logging.getLogger(__name__)

try:
    from openai import OpenAI
except ImportError:
    OpenAI = None


class PlaywrightCodeGenerator:
    def __init__(self, detector: Optional[PlaywrightFrameworkDetector] = None):
        self.detector = detector or PlaywrightFrameworkDetector()
        self.application_context = load_application_context()

    def _route_for_story(self, story: Dict[str, Any]) -> str:
        title = story.get("title", "").lower()
        routes = self.application_context.get("routes", {})
        for keyword, route_name in (("registration", "register"), ("login", "login"), ("password", "login"), ("cart", "cart"), ("checkout", "checkout"), ("order", "orders")):
            if keyword in title and routes.get(route_name):
                return routes[route_name]
        return routes.get("catalog", "/")

    def generate_test_script(
        self,
        story: Dict[str, Any],
        test_case: Dict[str, Any],
        steps: List[Dict[str, str]],
    ) -> Dict[str, Any]:
        """
        Generate Playwright TypeScript test file for a given User Story and Test Case.
        Writes the script to the framework's tests/generated/ folder.
        """
        story_id = story.get("id", "0")
        case_id = test_case.get("id", "0")
        case_title = test_case.get("title", f"Test Case #{case_id}")

        clean_slug = re.sub(r"[^a-zA-Z0-9_]", "_", case_title)[:40].lower().strip("_")
        file_name = f"story_{story_id}_case_{case_id}_{clean_slug}.spec.ts"
        target_dir = self.detector.get_generated_tests_dir()
        file_path = target_dir / file_name

        script_code = self._build_context_workflow_script(story, test_case) or self._build_typescript_code(story, test_case, steps)
        # Never overwrite a prior artifact. A content-addressed filename also
        # means a database rollback cannot destroy the old current source.
        digest = hashlib.sha256(script_code.encode("utf-8")).hexdigest()
        file_name = f"story_{story_id}_case_{case_id}_{clean_slug}_{digest}.spec.ts"
        file_path = target_dir / file_name
        try:
            with file_path.open("x", encoding="utf-8", newline="") as output:
                output.write(script_code)
        except FileExistsError:
            if file_path.read_text(encoding="utf-8") != script_code:
                raise RuntimeError(f"Content-addressed script artifact has unexpected contents: {file_path}")

        logger.info(f"Generated Playwright test script: {file_path}")

        return {
            "story_id": story_id,
            "test_case_id": case_id,
            "file_name": file_name,
            "file_path": str(file_path.resolve()),
            "script_content": script_code,
        }

    def _build_context_workflow_script(self, story: Dict[str, Any], test_case: Dict[str, Any]) -> Optional[str]:
        """Render only a verified workflow declared by the administrator context."""
        title = f"{story.get('title', '')} {test_case.get('title', '')}".lower()
        workflows = self.application_context.get("workflows", {})
        story_title=str(story.get('title','')).lower()
        if 'catalog' in story_title and ('search' in title or 'keyword' in story_title) and workflows.get('catalog_search',{}).get('supported'):
            return self._build_catalog_search_script(story,test_case)
        if "user login" in title:
            return self._build_login_script(story, test_case)
        if "product search" in title:
            return self._build_search_script(story, test_case)
        if "filtering and sorting" in title:
            return self._build_filtering_script(story, test_case)
        if "forgot password" in title and workflows.get("password_reset", {}).get("supported"):
            return self._build_password_reset_script(story, test_case)
        if "shopping cart" in title and workflows.get("cart_quantity_update", {}).get("supported"):
            return self._build_cart_script(story, test_case)
        if "checkout and order placement" in title and workflows.get("checkout", {}).get("supported"):
            return self._build_checkout_script(story, test_case)
        if "discount coupon application" in title and workflows.get("coupons", {}).get("supported"):
            return self._build_coupon_script(story, test_case)
        if "order history and order details" in title and workflows.get("order_history", {}).get("supported"):
            return self._build_order_script(story, test_case)
        if "order cancellation" in title and workflows.get("order_cancellation", {}).get("supported"):
            return self._build_order_script(story, test_case)
        workflow = self.application_context.get("workflows", {}).get("registration", {})
        if "registration" not in title or not workflow.get("supported"):
            return None
        pages = self.application_context.get("pages", {}); reg = pages.get("register", {}); fields = reg.get("fields", {}); outcomes = reg.get("outcomes", {})
        route = self.application_context.get("routes", {}).get("register")
        if not route or not all(fields.get(k) for k in ("first", "last", "email", "password", "confirm", "terms")):
            return None
        case_title = json.dumps(test_case.get("title", "Registration")); sid = story.get("id"); cid = test_case.get("id")
        unique = f"qa-{sid}-{cid}-${{Date.now()}}-${{Math.random().toString(36).slice(2,6)}}@shopease.test"
        fields_check = f"""await expect(page.getByLabel({json.dumps(fields['first'])})).toBeVisible();
    await expect(page.getByLabel({json.dumps(fields['last'])})).toBeVisible();
    await expect(page.getByLabel({json.dumps(fields['email'])})).toBeVisible();
    await expect(page.getByLabel({json.dumps(fields['password'])}, {{ exact: true }})).toHaveAttribute('type', 'password');
    await expect(page.getByLabel({json.dumps(fields['confirm'])}, {{ exact: true }})).toHaveAttribute('type', 'password');
    await expect(page.getByLabel({json.dumps(fields['terms'])})).toBeVisible();"""
        setup = f"""const email = `{unique}`;
    await page.goto({json.dumps(route)});
    {fields_check}
    await page.getByLabel({json.dumps(fields['first'])}).fill('Ada');
    await page.getByLabel({json.dumps(fields['last'])}).fill('Lovelace');
    await page.getByLabel({json.dumps(fields['email'])}).fill(email);
    await page.getByLabel({json.dumps(fields['password'])}, {{ exact: true }}).fill('ValidPass1!');
    await page.getByLabel({json.dumps(fields['confirm'])}, {{ exact: true }}).fill('ValidPass1!');"""
        if "duplicate" in title:
            body = setup + f"""
    await page.getByLabel({json.dumps(fields['terms'])}).check();
    await page.getByRole('button', {{ name: {json.dumps(reg.get('buttons',{}).get('submit','Register'))} }}).click();
    await expect(page.getByRole('status')).toContainText({json.dumps(outcomes.get('success'))});
    await page.goto({json.dumps(route)});
    await page.getByLabel({json.dumps(fields['first'])}).fill('Ada');
    await page.getByLabel({json.dumps(fields['last'])}).fill('Lovelace');
    await page.getByLabel({json.dumps(fields['email'])}).fill(email.toUpperCase());
    await page.getByLabel({json.dumps(fields['password'])}, {{ exact: true }}).fill('ValidPass1!');
    await page.getByLabel({json.dumps(fields['confirm'])}, {{ exact: true }}).fill('ValidPass1!');
    await page.getByLabel({json.dumps(fields['terms'])}).check();
    await page.getByRole('button', {{ name: 'Register' }}).click();
    await expect(page.getByRole('alert')).toContainText({json.dumps(outcomes.get('duplicate'))});
    await expect(page).toHaveURL(/\\/register$/);"""
        elif "invalid email" in title:
            body = setup.replace("fill(email)", "fill('ada@')") + f"""
    await page.getByLabel({json.dumps(fields['terms'])}).check();
    await page.getByRole('button', {{ name: 'Register' }}).click();
    // ShopEase declares Email as type=email, so Chromium native validation rejects 'ada@'
    // before form submission and keeps the user on /register without creating a partial account.
    await expect.poll(() => page.getByLabel({json.dumps(fields['email'])}).evaluate((element: HTMLInputElement) => element.validity.valid)).toBe(false);
    await expect(page).toHaveURL(/\\/register$/);"""
        elif "mismatched" in title:
            body = setup.replace(
                f"await page.getByLabel({json.dumps(fields['confirm'])}, {{ exact: true }}).fill('ValidPass1!');",
                f"await page.getByLabel({json.dumps(fields['confirm'])}, {{ exact: true }}).fill('DifferentPass1!');",
            ) + f"""
    await page.getByLabel({json.dumps(fields['terms'])}).check(); await page.getByRole('button', {{ name: 'Register' }}).click();
    await expect(page.getByRole('alert')).toContainText({json.dumps(outcomes.get('mismatch'))});
    await expect(page).toHaveURL(/\\/register$/);"""
        elif "terms" in title:
            body = setup + f"""
    await expect(page.getByLabel({json.dumps(fields['terms'])})).not.toBeChecked();
    await page.getByRole('button', {{ name: 'Register' }}).click();
    await expect(page.getByLabel({json.dumps(fields['terms'])})).not.toBeChecked();
    await expect(page.getByRole('alert')).toContainText({json.dumps(outcomes.get('terms'))});
    await expect(page).toHaveURL(/\\/register$/);"""
        else:
            body = f"""const email = `{unique}`;
    await page.goto({json.dumps(route)});
    {fields_check}
    await page.getByLabel({json.dumps(fields['first'])}).fill('  Ada  ');
    await page.getByLabel({json.dumps(fields['last'])}).fill('  Lovelace  ');
    await page.getByLabel({json.dumps(fields['email'])}).fill(email);
    await page.getByLabel({json.dumps(fields['password'])}, {{ exact: true }}).fill('ValidPass1!');
    await page.getByLabel({json.dumps(fields['confirm'])}, {{ exact: true }}).fill('ValidPass1!');
    await page.getByLabel({json.dumps(fields['terms'])}).check(); await expect(page.getByLabel({json.dumps(fields['terms'])})).toBeChecked();
    await page.getByRole('button', {{ name: 'Register' }}).click();
    await expect(page).toHaveURL(/\\/login$/); await expect(page.getByRole('status')).toContainText({json.dumps(outcomes.get('success'))});
    await page.getByLabel('Email').fill(email); await page.getByLabel('Password', {{ exact: true }}).fill('ValidPass1!'); await page.getByRole('button', {{ name: 'Login' }}).click();
    await expect(page.getByTestId('account-dashboard')).toContainText('Welcome, Ada');"""
        return f"""/** Context-verified {self.application_context.get('application_name','AUT')} registration workflow. */
import {{ test, expect }} from '@playwright/test';
test({case_title}, async ({{ page }}) => {{
    {body}
}});\n"""

    def _context_test_wrapper(self, title: str, body: str, workflow: str) -> str:
        application=self._sanitize_comment(self.application_context.get('application_name','application'))
        return f'''/** Context-verified {application} {workflow} workflow. */
import {{ test, expect }} from '@playwright/test';
test({json.dumps(title)}, async ({{ page }}) => {{
{body}
}});
'''

    def _build_catalog_search_script(self,story: Dict[str,Any],test_case: Dict[str,Any]) -> str:
        """Generate only case intents explicitly supported by the application context."""
        title=str(test_case.get('title','Catalog search'));lowered=title.lower()
        workflow=self.application_context.get('workflows',{}).get('catalog_search',{})
        def blocked(reason):
            return "import { test } from '@playwright/test';\n" + f"test.skip({json.dumps(title)}, async () => {{ /* {self._sanitize_comment(reason)} */ }});\n"
        required=('route','search_label','submit_button','clear_test_id','known_match','empty_message','first_product_test_id','product_selector')
        if not all(isinstance(workflow.get(key),str) and workflow[key] for key in required):return blocked('Verified catalog context is incomplete')
        steps=test_case.get('steps') or []
        step_text=' '.join(str(step.get('action',''))+' '+str(step.get('expected_result','')) for step in steps if isinstance(step,dict)).lower()
        if 'cart modal' in step_text and workflow.get('cart_interaction')!='modal':
            return blocked('Generated test case assumes a cart modal that is not supported by the verified application context')
        preconditions=' '.join(str(item) for item in (test_case.get('preconditions') or [])).lower()
        setup=''
        if 'cart' in preconditions and ('item' in preconditions or 'session' in preconditions):
            fixture=self.application_context.get('fixtures',{}).get('authenticated_cart',{})
            try:setup=compile_fixture(fixture.get('steps'),fixture.get('email_domain'))+'\n'
            except (ValueError,TypeError):return blocked('A verified authenticated cart fixture is required')
        route=workflow['route']
        if not route.startswith('/') or route.startswith('//'):return blocked('Catalog route is not a local path')
        data=self._normalize_test_data(test_case.get('test_data') or [])
        keyword=next((item['value'] for item in data if 'search' in item['name'].lower() and item['value']),None)
        goto=f"  await page.goto({json.dumps(route)}); const search = page.getByLabel({json.dumps(workflow['search_label'])}, {{ exact: true }});"
        submit=f"await page.getByRole('button', {{ name: {json.dumps(workflow['submit_button'])}, exact: true }}).click();"
        if ('invalid' in lowered or 'no results' in lowered or 'no match' in lowered):
            if not keyword:return blocked('An explicit no-match search value is required')
            body=setup+goto+f"\n  await search.fill({json.dumps(keyword)}); {submit} await expect(page.getByRole('status')).toContainText({json.dumps(workflow['empty_message'])});\n  await expect(page.locator({json.dumps(workflow['product_selector'])})).toHaveCount(0);"
        elif 'clear' in lowered:
            body=setup+goto+f"\n  await search.fill({json.dumps(workflow['known_match'])}); {submit} await page.getByTestId({json.dumps(workflow['clear_test_id'])}).click();\n  await expect(search).toHaveValue(''); await expect(page.getByTestId({json.dumps(workflow['first_product_test_id'])})).toBeVisible();"
        elif ('valid' in lowered or 'match' in lowered) and keyword==workflow['known_match']:
            body=setup+goto+f"\n  await search.fill({json.dumps(keyword)}); {submit} await expect(page.getByRole('heading', {{ name: {json.dumps(workflow['known_match'])}, exact: true }})).toBeVisible();"
        else:return blocked('The case intent or search fixture is not covered by the verified context')
        return self._context_test_wrapper(title,body,'context-backed catalog search')

    def _build_checkout_script(self, story: Dict[str, Any], test_case: Dict[str, Any]) -> Optional[str]:
        """Use a new customer per case; never reset shared demo application data."""
        title = test_case.get("title", "Checkout")
        lowered = title.lower()
        setup = '''  const email = `qa-checkout-${Date.now()}-${Math.random().toString(36).slice(2)}@shopease.test`;
  await page.goto('/register'); await page.getByLabel('First Name').fill('QA'); await page.getByLabel('Last Name').fill('Checkout');
  await page.getByLabel('Email').fill(email); await page.getByLabel('Password', { exact: true }).fill('ValidPass1!'); await page.getByLabel('Confirm Password').fill('ValidPass1!');
  await page.getByLabel('Terms and Conditions').check(); await page.getByRole('button', { name: 'Register' }).click();
  await page.getByLabel('Email').fill(email); await page.getByLabel('Password', { exact: true }).fill('ValidPass1!'); await page.getByRole('button', { name: 'Login' }).click();
  await expect(page.getByTestId('account-dashboard')).toBeVisible();'''
        add = '''
  await page.goto('/'); const firstStock = Number(await page.getByTestId('product-1').getAttribute('data-stock'));
  expect(firstStock).toBeGreaterThanOrEqual(1); await page.getByTestId('product-1').getByRole('button', { name: 'Add to Cart' }).click();'''
        add_second = '''
  await page.goto('/'); const secondStock = Number(await page.getByTestId('product-2').getAttribute('data-stock'));
  expect(secondStock).toBeGreaterThanOrEqual(1); await page.getByTestId('product-2').getByRole('button', { name: 'Add to Cart' }).click();'''
        form = '''
  await page.goto('/checkout'); await page.getByLabel('Full Name').fill('John Doe'); await page.getByLabel('Address').fill('123 Main St');
  await page.getByLabel('City').fill('Mumbai'); await page.getByLabel('State').fill('MH'); await page.getByLabel('Postal Code').fill('400050');
  await page.getByLabel('Phone').fill('9876543210');'''
        if "successful checkout" in lowered:
            body = setup + add + add_second + form + '''
  await expect(page.getByTestId('checkout-item-SKU-101')).toBeVisible(); await expect(page.getByTestId('checkout-item-SKU-102')).toBeVisible();
  await expect(page.getByLabel('Cash on Delivery')).toBeChecked();
  const token = await page.locator('[name=checkout_token]').inputValue();
  await page.locator('form[data-checkout]').evaluate(form => form.addEventListener('submit', () => {
    const indicator = document.querySelector<HTMLElement>('[data-testid="checkout-loading"]');
    sessionStorage.setItem('checkout-loading-observed', String(!!indicator && !indicator.hidden && indicator.offsetParent !== null));
  }));
  let placedOrderUrl = '';
  try {
  await page.getByRole('button', { name: 'Place Order' }).click();
  placedOrderUrl = page.url();
  await expect(page.getByRole('heading', { name: /^Order #\\d+$/ })).toBeVisible(); await expect(page.getByRole('status')).toContainText('Order placed successfully');
  expect(await page.evaluate(() => sessionStorage.getItem('checkout-loading-observed'))).toBe('true');
  const orderUrl = page.url();
  const retry = await page.request.post('/checkout', { form: { checkout_token: token } }); expect(retry.url()).toBe(orderUrl);
  await page.goto('/cart'); await expect(page.getByTestId('cart-line-SKU-101')).toHaveCount(0); await expect(page.getByTestId('cart-line-SKU-102')).toHaveCount(0);
  await page.goto('/'); await expect(page.getByTestId('product-1')).toHaveAttribute('data-stock', String(firstStock - 1));
  await expect(page.getByTestId('product-2')).toHaveAttribute('data-stock', String(secondStock - 1));
  } finally {
    const cleanupUrl = /\\/orders\\/\\d+$/.test(placedOrderUrl) ? placedOrderUrl : (/\\/orders\\/\\d+$/.test(page.url()) ? page.url() : '');
    if (cleanupUrl) {
      const cleanup = await page.request.post(cleanupUrl, { form: { reason:'Automated demo cleanup', confirm:'yes' } });
      expect(await cleanup.text(), 'Demo order cleanup must succeed').toContain('Order cancelled');
      await page.goto('/'); await expect(page.getByTestId('product-1')).toHaveAttribute('data-stock', String(firstStock));
      await expect(page.getByTestId('product-2')).toHaveAttribute('data-stock', String(secondStock));
    }
  }'''
        elif "invalid postal" in lowered:
            body = setup + add + form + '''
  let unexpectedOrderUrl = '';
  try {
    await page.getByLabel('Postal Code').fill('ABCDE');
    await expect(page.getByLabel('Postal Code')).toHaveAttribute('aria-invalid', 'true');
    await expect(page.locator('#postal-error')).toBeVisible();
    await expect(page.locator('#postal-error')).toContainText('Enter a valid six-digit postal code');
    await page.getByRole('button', { name: 'Place Order' }).click();
    unexpectedOrderUrl = /\\/orders\\/\\d+$/.test(page.url()) ? page.url() : '';
    await expect(page).toHaveURL(/\\/checkout$/);
    await expect(page.getByRole('alert')).toContainText('six-digit postal code');
    await page.goto('/cart');
    await expect(page.getByTestId('cart-line-SKU-101')).toBeVisible();
    await page.goto('/');
    await expect(page.getByTestId('product-1')).toHaveAttribute('data-stock', String(firstStock));
  } finally {
    const cleanupUrl = /\\/orders\\/\\d+$/.test(unexpectedOrderUrl) ? unexpectedOrderUrl : (/\\/orders\\/\\d+$/.test(page.url()) ? page.url() : '');
    if (cleanupUrl) {
      await page.request.post(cleanupUrl, { form: { reason: 'Automated demo cleanup', confirm: 'yes' } });
      await page.goto('/');
      await expect(page.getByTestId('product-1')).toHaveAttribute('data-stock', String(firstStock));
    }
  }'''
        elif "empty cart" in lowered:
            body = setup + "\n  await page.goto('/checkout'); await expect(page).toHaveURL(/\\/cart$/); await expect(page.getByRole('alert')).toContainText('Cart is empty');"
        elif "order summary" in lowered:
            body = setup + '''
  await page.goto('/');
  const firstStock = Number(await page.getByTestId('product-1').getAttribute('data-stock'));
  const secondStock = Number(await page.getByTestId('product-2').getAttribute('data-stock'));
  const price1 = Number(((await page.getByTestId('product-price-1').innerText()).match(/₹([\\d.]+)/) || [])[1]);
  const price2 = Number(((await page.getByTestId('product-price-2').innerText()).match(/₹([\\d.]+)/) || [])[1]);
  expect(firstStock).toBeGreaterThanOrEqual(1);
  await page.getByTestId('product-1').getByRole('button', { name: 'Add to Cart' }).click();
  await page.goto('/');
  expect(secondStock).toBeGreaterThanOrEqual(2);
  await page.getByTestId('product-2').getByRole('button', { name: 'Add to Cart' }).click();
  await page.getByTestId('cart-quantity-SKU-102').fill('2');
  await page.getByTestId('cart-line-SKU-102').getByRole('button', { name: 'Update Quantity' }).click();
  const expectedSubtotal = price1 * 1 + price2 * 2;
  const expectedShipping = 0; // ShopEase COD shipping is free (₹0.00).
  const expectedDiscount = 0; // No coupon applied in this case.
  const expectedTotal = expectedSubtotal + expectedShipping - expectedDiscount;
  await page.goto('/checkout');
  await expect(page.getByTestId('checkout-item-SKU-101')).toContainText('× 1');
  await expect(page.getByTestId('checkout-item-SKU-102')).toContainText('× 2');
  await expect(page.getByTestId('checkout-subtotal')).toHaveText(`Subtotal ₹${expectedSubtotal.toFixed(2)}`);
  await expect(page.getByTestId('checkout-subtotal')).toHaveText('Subtotal ₹1282.00');
  await expect(page.getByText(`Shipping ₹${expectedShipping.toFixed(2)}`)).toBeVisible();
  await expect(page.getByTestId('checkout-discount')).toHaveText(`Discount ₹${expectedDiscount.toFixed(2)}`);
  await expect(page.getByTestId('checkout-total')).toHaveText(`Total ₹${expectedTotal.toFixed(2)}`);'''
        else:
            return None
        return self._context_test_wrapper(title, body, "checkout")

    def _build_coupon_script(self, story: Dict[str, Any], test_case: Dict[str, Any]) -> Optional[str]:
        """Exercise exact coupon boundaries with a fresh, isolated customer cart."""
        title = test_case.get("title", "Coupon")
        lowered = title.lower()
        setup = '''  const email = `qa-coupon-${Date.now()}-${Math.random().toString(36).slice(2)}@shopease.test`;
  await page.goto('/register'); await page.getByLabel('First Name').fill('QA'); await page.getByLabel('Last Name').fill('Coupon');
  await page.getByLabel('Email').fill(email); await page.getByLabel('Password', { exact: true }).fill('ValidPass1!'); await page.getByLabel('Confirm Password').fill('ValidPass1!');
  await page.getByLabel('Terms and Conditions').check(); await page.getByRole('button', { name: 'Register' }).click();
  await page.getByLabel('Email').fill(email); await page.getByLabel('Password', { exact: true }).fill('ValidPass1!'); await page.getByRole('button', { name: 'Login' }).click();
  await expect(page.getByTestId('account-dashboard')).toBeVisible();'''
        def add(sku):
            return f'''\n  await page.goto('/'); await page.locator('[data-sku="{sku}"]').getByRole('button', {{ name: 'Add to Cart' }}).click();'''
        apply = '''\n  await page.getByLabel('Coupon Code').fill('SAVE10'); await page.getByRole('button', { name: 'Apply Coupon' }).click();'''
        if 'apply valid' in lowered:
            body = setup + add('SAVE1000') + '''
  await expect(page.getByTestId('cart-subtotal')).toContainText('1000'); await expect(page.getByTestId('cart-total')).toHaveText('Final total ₹1000.00');''' + apply + '''
  await expect(page.getByRole('alert')).toHaveCount(0); await expect(page.getByTestId('active-coupon')).toContainText('SAVE10');
  await expect(page.getByTestId('cart-discount')).toHaveText('Discount ₹100.00'); await expect(page.getByTestId('cart-total')).toHaveText('Final total ₹900.00');
  await page.goto('/checkout'); await expect(page.getByTestId('checkout-discount')).toHaveText('Discount ₹100.00'); await expect(page.getByTestId('checkout-total')).toHaveText('Total ₹900.00');'''
        elif 'non-qualification' in lowered:
            body = setup + add('SAVE999') + apply + '''
  await expect(page.getByRole('alert')).toContainText('at least ₹1000'); await expect(page.getByTestId('cart-discount')).toHaveText('Discount ₹0.00');
  await expect(page.getByTestId('cart-total')).toHaveText('Final total ₹999.00');'''
        elif 'invalid or expired' in lowered:
            body = setup + add('SAVE1000') + '''
  await expect(page.getByTestId('cart-subtotal')).toContainText('1000'); await expect(page.getByTestId('cart-total')).toHaveText('Final total ₹1000.00');
  await page.getByLabel('Coupon Code').fill('EXPIRED500'); await expect(page.getByLabel('Coupon Code')).toHaveValue('EXPIRED500');
  await page.getByRole('button', { name: 'Apply Coupon' }).click();
  await expect(page.getByRole('alert')).toContainText('invalid or expired');
  await expect(page.getByTestId('cart-discount')).toHaveText('Discount ₹0.00'); await expect(page.getByTestId('cart-total')).toHaveText('Final total ₹1000.00');'''
        elif 'multiple applications' in lowered:
            body = setup + add('SAVE1500') + '''
  await expect(page.getByTestId('cart-subtotal')).toContainText('1500'); await expect(page.getByTestId('cart-total')).toHaveText('Final total ₹1500.00');''' + apply + '''
  await expect(page.getByRole('alert')).toHaveCount(0); await expect(page.getByTestId('cart-discount')).toHaveText('Discount ₹150.00'); await expect(page.getByTestId('cart-total')).toHaveText('Final total ₹1350.00');''' + apply + '''
  await expect(page.getByRole('alert')).toHaveCount(0); await expect(page.getByTestId('cart-discount')).toHaveText('Discount ₹150.00'); await expect(page.getByTestId('cart-total')).toHaveText('Final total ₹1350.00');'''
        elif 'remove applied coupon' in lowered:
            body = setup + add('SAVE1500') + apply + '''
  await expect(page.getByTestId('cart-total')).toHaveText('Final total ₹1350.00');
  await page.getByRole('button', { name: 'Remove Coupon' }).click(); await expect(page.getByTestId('cart-total')).toHaveText('Final total ₹1500.00');''' + add('SAVE500') + '''
  await expect(page.getByTestId('cart-discount')).toHaveText('Discount ₹0.00'); await expect(page.getByTestId('cart-total')).toHaveText('Final total ₹2000.00');'''
        elif 'negative' in lowered:
            body = setup + add('SAVE1000') + add('SAVE4000') + apply + '''
  await expect(page.getByTestId('cart-discount')).toHaveText('Discount ₹500.00'); await expect(page.getByTestId('cart-total')).toHaveText('Final total ₹4500.00');
  await page.getByLabel('Coupon Code').fill('INVALID'); await page.getByRole('button', { name: 'Apply Coupon' }).click();
  await expect(page.getByTestId('cart-total')).toHaveText('Final total ₹4500.00'); await page.getByTestId('remove-SAVE4000').click();
  await expect(page.getByTestId('cart-total')).toHaveText('Final total ₹900.00');
  const total = await page.getByTestId('cart-total').textContent(); expect(Number(total?.match(/₹([\\d.]+)/)?.[1])).toBeGreaterThanOrEqual(0);'''
        else:
            return None
        return self._context_test_wrapper(title, body, "coupon")

    def _build_order_script(self, story: Dict[str, Any], test_case: Dict[str, Any]) -> Optional[str]:
        """Create owned orders through the explicitly enabled local fixture endpoint."""
        title = test_case.get("title", "Order")
        lowered = title.lower()
        setup = '''  const createdFixtures: Array<{id: number, cookie: string}> = [];
  async function newCustomer() {
    const email = `qa-order-${Date.now()}-${Math.random().toString(36).slice(2)}@shopease.test`;
    await page.goto('/register'); await page.getByLabel('First Name').fill('QA'); await page.getByLabel('Last Name').fill('Orders');
    await page.getByLabel('Email').fill(email); await page.getByLabel('Password', { exact: true }).fill('ValidPass1!'); await page.getByLabel('Confirm Password').fill('ValidPass1!');
    await page.getByLabel('Terms and Conditions').check(); await page.getByRole('button', { name: 'Register' }).click();
    await page.getByLabel('Email').fill(email); await page.getByLabel('Password', { exact: true }).fill('ValidPass1!'); await page.getByRole('button', { name: 'Login' }).click();
    await expect(page.getByTestId('account-dashboard')).toBeVisible();
  }
  async function fixture(status: string, created: string): Promise<number> {
    const response = await page.request.post('/demo/fixtures/order', { data: { status, created } });
    expect(response.status(), 'Opt-in local order fixture must be available').toBe(201);
    const id: number = (await response.json()).order_id;
    const cookie = (await page.context().cookies()).map(c => `${c.name}=${c.value}`).join('; ');
    createdFixtures.push({id, cookie}); return id;
  }
  try {
  await newCustomer();'''
        cancel = '''
  await page.getByRole('button', { name: 'Cancel Order' }).click(); await expect(page.getByRole('dialog')).toBeVisible();
  await page.getByLabel('Cancellation Reason').fill('Accidental order'); await page.getByRole('checkbox', { name: 'Confirm cancellation' }).check();
  await page.getByRole('button', { name: 'Confirm Cancellation' }).click();'''
        if 'authenticated customers' in lowered:
            body = setup + '''
  const older = await fixture('Pending','2023-01-01'); const newer = await fixture('Pending','2023-12-31');
  await page.goto('/orders'); const cards = page.locator('[data-testid^="order-"]');
  await expect(cards.nth(0)).toHaveAttribute('data-testid', `order-${newer}`); await expect(cards.nth(1)).toHaveAttribute('data-testid', `order-${older}`);
  await page.goto('/logout'); await page.goto('/orders'); await expect(page).toHaveURL(/\\/login$/);'''
        elif 'detailed order information' in lowered:
            body = setup + '''
  const order = await fixture('Pending','2023-06-01'); await page.goto('/orders');
  await expect(page.getByTestId(`order-${order}`)).toContainText('2023-06-01'); await expect(page.getByTestId(`order-${order}`)).toContainText('Pending');
  await expect(page.getByTestId(`order-${order}`)).toContainText('₹336.00'); await page.getByRole('link', { name: `Order #${order}` }).click();
  await expect(page.getByTestId('order-item-SKU-101')).toContainText('Electronics Product 1 × 1 at ₹336.00'); await expect(page.getByText('Shipping ₹0.00')).toBeVisible();'''
        elif 'status and date filtering' in lowered:
            body = setup + '''
  const inside = await fixture('Shipped','2023-12-31'); const outside = await fixture('Shipped','2024-01-01');
  await page.goto('/orders'); await page.getByLabel('Status').selectOption('Shipped'); await page.getByLabel('From date').fill('2023-01-01');
  await page.getByLabel('To date').fill('2023-12-31'); await page.getByRole('button', { name: 'Filter Orders' }).click();
  await expect(page.getByTestId(`order-${inside}`)).toBeVisible(); await expect(page.getByTestId(`order-${outside}`)).toHaveCount(0);'''
        elif 'invalid order id' in lowered:
            body = setup + '''
  const otherOrder = await fixture('Pending','2023-06-01'); const invalid = await page.request.get('/orders/WRONGID123'); expect(invalid.status()).toBe(404);
  await page.goto('/logout'); await newCustomer(); const unauthorized = await page.request.get(`/orders/${otherOrder}`); expect(unauthorized.status()).toBe(404);'''
        elif 'cancel pending' in lowered:
            body = setup + '''
  const order = await fixture('Pending','2023-06-01'); await page.goto('/');
  const before = Number(await page.getByTestId('product-1').getAttribute('data-stock')); await page.goto('/orders');
  await expect(page.getByTestId(`order-${order}`)).toContainText('Pending'); await page.getByRole('link', { name: `Order #${order}` }).click();''' + cancel + '''
  await expect(page.getByRole('status')).toContainText('Order cancelled'); await expect(page.getByText(/Status: Cancelled/)).toBeVisible();
  await page.goto('/'); await expect(page.getByTestId('product-1')).toHaveAttribute('data-stock', String(before + 1));'''
        elif 'shipped order' in lowered:
            body = setup + '''
  const order = await fixture('Shipped','2023-06-01'); await page.goto('/'); const before = await page.getByTestId('product-1').getAttribute('data-stock');
  await page.goto(`/orders/${order}`); await expect(page.getByRole('button', { name: 'Cancel Order' })).toHaveCount(0);
  const response = await page.request.post(`/orders/${order}`, { form: { reason:'test', confirm:'yes' } }); expect(await response.text()).toContain('not eligible');
  await page.goto('/'); await expect(page.getByTestId('product-1')).toHaveAttribute('data-stock', before!);'''
        elif 'missing reason' in lowered:
            body = setup + '''
  const order = await fixture('Confirmed','2023-06-01'); await page.goto(`/orders/${order}`); await page.getByRole('button', { name: 'Cancel Order' }).click();
  await expect(page.getByRole('dialog')).toBeVisible(); await page.getByRole('checkbox', { name: 'Confirm cancellation' }).check(); await page.getByRole('button', { name: 'Confirm Cancellation' }).click();
  await expect.poll(() => page.getByLabel('Cancellation Reason').evaluate((element: HTMLInputElement) => element.validity.valueMissing)).toBe(true);
  const response = await page.request.post(`/orders/${order}`, { form: { reason:'', confirm:'yes' } }); expect(await response.text()).toContain('reason and confirmation are required');'''
        elif 'repeated cancellation' in lowered:
            body = setup + '''
  const order = await fixture('Pending','2023-06-01'); await page.goto('/'); const before = Number(await page.getByTestId('product-1').getAttribute('data-stock'));
  await page.goto(`/orders/${order}`);''' + cancel + '''
  await expect(page.getByRole('status')).toContainText('Order cancelled'); const retry = await page.request.post(`/orders/${order}`, { form: { reason:'again', confirm:'yes' } });
  expect(await retry.text()).toContain('not eligible'); await page.goto('/'); await expect(page.getByTestId('product-1')).toHaveAttribute('data-stock', String(before + 1));
  await page.goto('/orders'); await expect(page.getByTestId(`order-${order}`)).toContainText('Cancelled');'''
        else:
            return None
        body += '''
  } finally {
    const cleanupErrors: string[] = [];
    for (const item of createdFixtures.reverse()) {
      try {
        const cleanup = await page.request.delete(`/demo/fixtures/order/${item.id}`, { headers: { Cookie: item.cookie } });
        if (cleanup.status() !== 204) cleanupErrors.push(`Fixture ${item.id}: HTTP ${cleanup.status()}`);
      } catch (error) { cleanupErrors.push(`Fixture ${item.id}: ${String(error)}`); }
    }
    expect(cleanupErrors, 'Every fixture order must be cleaned up').toEqual([]);
  }'''
        return self._context_test_wrapper(title, body, "order")

    @staticmethod
    def _isolated_customer_setup(prefix: str, first: str, password: str) -> str:
        return f'''  // A unique demo customer preserves shared account state across runs.
  const email = `{prefix}-${{Date.now()}}-${{Math.random().toString(36).slice(2)}}@shopease.test`;
  await page.goto('/register'); await page.getByLabel('First Name').fill({json.dumps(first)}); await page.getByLabel('Last Name').fill('Fixture');
  await page.getByLabel('Email').fill(email); await page.getByLabel('Password', {{ exact: true }}).fill({json.dumps(password)});
  await page.getByLabel('Confirm Password').fill({json.dumps(password)}); await page.getByLabel('Terms and Conditions').check();
  await page.getByRole('button', {{ name: 'Register' }}).click(); await expect(page.getByRole('status')).toContainText('Registration successful');'''

    def _build_password_reset_script(self, story: Dict[str, Any], test_case: Dict[str, Any]) -> Optional[str]:
        """Generate only reset flows that can be verified through the local-only outbox."""
        title = test_case.get("title", "Password reset")
        lowered = title.lower()
        pages = self.application_context.get("pages", {}).get("password_reset", {})
        request_page, reset_page = pages.get("request", {}), pages.get("reset", {})
        routes = self.application_context.get("routes", {})
        if not request_page or not reset_page or not routes.get("forgot_password"):
            return None
        generic = json.dumps(request_page["outcomes"]["generic_confirmation"])
        setup=self._isolated_customer_setup('qa-reset','Reset','OldPass123!') if 'unregistered' not in lowered else "  const email = `qa-unregistered-${Date.now()}-${Math.random().toString(36).slice(2)}@shopease.test`;"
        request_reset = setup + f'''
  await page.goto({json.dumps(routes['forgot_password'])});
  await page.getByLabel({json.dumps(request_page['fields']['email'])}).fill(email);
  await page.getByRole('button', {{ name: {json.dumps(request_page['buttons']['submit'])} }}).click();
  await expect(page.getByRole('status')).toContainText({generic});'''
        if "unregistered" in lowered:
            body = request_reset + "\n  const outbox = await page.request.get(`/demo/local-reset-link?email=${encodeURIComponent(email)}`);\n  expect(outbox.status()).toBe(404);"
        elif "new password" in lowered:
            body = request_reset + f'''
  const outbox = await page.request.get(`/demo/local-reset-link?email=${{encodeURIComponent(email)}}`);
  expect(outbox.ok()).toBeTruthy(); const {{ reset_url }} = await outbox.json();
  await page.goto(reset_url); await page.getByLabel({json.dumps(reset_page['fields']['password'])}).fill('SecureP@ssw0rd');
  await page.getByLabel({json.dumps(reset_page['fields']['confirm'])}).fill('SecureP@ssw0rd'); await page.getByRole('button', {{ name: {json.dumps(reset_page['buttons']['submit'])} }}).click();
  await expect(page.getByRole('status')).toContainText({json.dumps(reset_page['outcomes']['success'])});
  await page.getByLabel('Email').fill(email); await page.getByLabel('Password', {{ exact: true }}).fill('SecureP@ssw0rd'); await page.getByRole('button', {{ name: 'Login' }}).click();
  await expect(page.getByTestId('nav-catalog')).toBeVisible();'''
        elif "old password" in lowered:
            body = request_reset + f'''
  const outbox = await page.request.get(`/demo/local-reset-link?email=${{encodeURIComponent(email)}}`); const {{ reset_url }} = await outbox.json();
  await page.goto(reset_url); await page.getByLabel({json.dumps(reset_page['fields']['password'])}).fill('SecureP@ssw0rd'); await page.getByLabel({json.dumps(reset_page['fields']['confirm'])}).fill('SecureP@ssw0rd'); await page.getByRole('button', {{ name: {json.dumps(reset_page['buttons']['submit'])} }}).click();
  await page.getByLabel('Email').fill(email); await page.getByLabel('Password', {{ exact: true }}).fill('OldPass123!'); await page.getByRole('button', {{ name: 'Login' }}).click(); await expect(page.getByRole('alert')).toContainText('Invalid email or password');'''
        elif "expiration" in lowered or "single-use" in lowered:
            body = request_reset + f'''
  const outbox = await page.request.get(`/demo/local-reset-link?email=${{encodeURIComponent(email)}}`); const {{ reset_url }} = await outbox.json();
  await page.goto(reset_url); await page.getByLabel({json.dumps(reset_page['fields']['password'])}).fill('NewPass123!'); await page.getByLabel({json.dumps(reset_page['fields']['confirm'])}).fill('NewPass123!'); await page.getByRole('button', {{ name: {json.dumps(reset_page['buttons']['submit'])} }}).click();
  await page.goto(reset_url); await expect(page.getByRole('alert')).toContainText({json.dumps(reset_page['outcomes']['invalid_token'])});
  await page.goto({json.dumps(routes['forgot_password'])}); await page.getByLabel({json.dumps(request_page['fields']['email'])}).fill(email); await page.getByRole('button', {{ name: {json.dumps(request_page['buttons']['submit'])} }}).click();
  const expiryOutbox = await page.request.get(`/demo/local-reset-link?email=${{encodeURIComponent(email)}}`); const {{ reset_url: expiry_url }} = await expiryOutbox.json();
  await page.setExtraHTTPHeaders({{ 'X-ShopEase-Demo-Time': String(Math.floor(Date.now() / 1000) + 1801) }}); await page.goto(expiry_url); await expect(page.getByRole('alert')).toContainText({json.dumps(reset_page['outcomes']['invalid_token'])});'''
        else:
            body = request_reset + "\n  const outbox = await page.request.get(`/demo/local-reset-link?email=${encodeURIComponent(email)}`); expect(outbox.ok()).toBeTruthy();"
        return self._context_test_wrapper(title, body, "password-reset")

    def _build_cart_script(self, story: Dict[str, Any], test_case: Dict[str, Any]) -> Optional[str]:
        title = test_case.get("title", "Cart")
        lowered = title.lower(); cart = self.application_context.get("pages", {}).get("cart", {})
        if not cart:
            return None
        login = self._isolated_customer_setup('qa-cart','Cart','ValidPass1!') + """\n  await page.getByLabel('Email').fill(email); await page.getByLabel('Password', { exact: true }).fill('ValidPass1!'); await page.getByRole('button', { name: 'Login' }).click(); await expect(page.getByTestId('account-dashboard')).toBeVisible();"""
        def add(product_id: int) -> str:
            return f"\n  await page.goto('/'); await page.getByTestId('product-{product_id}').getByRole('button', {{ name: 'Add to Cart' }}).click();"
        if "increment" in lowered:
            body = login + "\n  await page.goto('/'); const sku101 = page.locator('[data-testid=\"product-1\"][data-sku=\"SKU-101\"]'); await expect(sku101).toBeVisible(); expect(Number(await sku101.getAttribute('data-stock'))).toBeGreaterThanOrEqual(2); await expect(sku101.getByRole('button', { name: 'Add to Cart' })).toBeVisible(); await sku101.getByRole('button', { name: 'Add to Cart' }).click();\n  await expect(page.getByTestId('cart-count')).toHaveText('1');\n  await page.goto('/'); await sku101.getByRole('button', { name: 'Add to Cart' }).click();\n  await expect(page.getByTestId('cart-count')).toHaveText('2'); await expect(page.getByTestId('cart-quantity-SKU-101')).toHaveValue('2');"
        elif "stock availability" in lowered:
            body = login + "\n  await page.goto('/'); const stock = Number(await page.getByTestId('product-2').getAttribute('data-stock')); expect(stock, 'Case 75 requires the specified stock fixture of five').toBe(5); for (let i = 0; i < stock; i++) { await page.goto('/'); await page.getByTestId('product-2').getByRole('button', { name: 'Add to Cart' }).click(); }" + add(2) + "\n  await expect(page.getByRole('alert')).toContainText('Cannot add more than available stock'); await expect(page.getByTestId('cart-quantity-SKU-102')).toHaveValue('5');"
        elif "non-numeric" in lowered:
            body = login + add(3) + "\n  const line = page.getByTestId('cart-line-SKU-103'); await page.getByTestId('cart-quantity-SKU-103').fill('-1'); await line.getByRole('button', { name: 'Update Quantity' }).click(); await expect(page.getByRole('alert')).toContainText('Invalid quantity'); await expect(page.getByTestId('cart-quantity-SKU-103')).toHaveValue('1'); await page.getByTestId('cart-quantity-SKU-103').fill('abc'); await line.getByRole('button', { name: 'Update Quantity' }).click(); await expect(page.getByRole('alert')).toContainText('Invalid quantity'); await expect(page.getByTestId('cart-quantity-SKU-103')).toHaveValue('1');"
        elif "remove" in lowered:
            body = login + add(4) + add(5) + "\n  await expect(page.getByTestId('cart-line-SKU-104')).toBeVisible(); const money = async (id: string) => Number((await page.getByTestId(id).innerText()).replace(/[^0-9.]/g, '')); const removed = await money('line-total-SKU-104'); const remaining = await money('line-total-SKU-105'); expect(await money('cart-subtotal')).toBeCloseTo(removed + remaining, 2); await page.getByTestId('remove-SKU-104').click(); await expect(page.getByTestId('cart-line-SKU-104')).toHaveCount(0); await expect(page.getByTestId('cart-line-SKU-105')).toBeVisible(); expect(await money('cart-subtotal')).toBeCloseTo(remaining, 2);"
        elif "out-of-stock" in lowered:
            body = login + "\n  await page.goto('/'); await expect(page.getByTestId('product-7')).toContainText('Out of stock'); await page.getByTestId('product-7').getByRole('button', { name: 'Add to Cart' }).click(); await expect(page.getByRole('alert')).toContainText('Product is out of stock'); await expect(page.getByTestId('cart-line-SKU-106')).toHaveCount(0);"
        else:
            return None
        return self._context_test_wrapper(title, body, "cart-management")

    def _build_login_script(self, story: Dict[str, Any], test_case: Dict[str, Any]) -> Optional[str]:
        """Context-backed login flows using a fresh customer for each case."""
        title = test_case.get("title", "Login")
        lowered = title.lower()
        setup = self._isolated_customer_setup('qa-login','Jane','SecureP@ss123')
        login = """  await page.getByLabel('Email').fill(email); await page.getByLabel('Password', { exact: true }).fill('SecureP@ss123'); await page.getByRole('button', { name: 'Login' }).click();"""
        if "invalid credentials" in lowered:
            body = setup + """
  await page.goto('/login');
  await expect(page.getByLabel('Email')).toBeVisible();
  await expect(page.getByLabel('Password', { exact: true })).toHaveAttribute('type', 'password');
  await page.getByLabel('Email').fill(email);
  await page.getByLabel('Password', { exact: true }).fill('WrongP@ss123');
  await page.getByRole('button', { name: 'Login' }).click();
  const errorAlert = page.getByRole('alert');
  await expect(errorAlert).toContainText('Invalid email or password');
  await expect(errorAlert).not.toContainText(/not found|user does not exist/i);
  await expect(page).toHaveURL(/\\/login$/);
  await expect(page.getByTestId('account-dashboard')).toHaveCount(0);"""
        elif "valid credentials" in lowered:
            body = setup + """
  await expect(page.getByLabel('Email')).toBeVisible();
  await expect(page.getByLabel('Password', { exact: true })).toHaveAttribute('type','password');
  for (let i = 0; i < 2; i++) {
    await page.getByLabel('Email').fill(email); await page.getByLabel('Password', { exact: true }).fill('WrongP@ss123');
    await page.getByRole('button', { name: 'Login' }).click(); await expect(page.getByRole('alert')).toContainText('Invalid email or password');
  }
  await page.locator('form[data-loading]').evaluate(form => form.addEventListener('submit', () => {
    const indicator = document.querySelector<HTMLElement>('[data-testid="login-loading"]');
    sessionStorage.setItem('login-loading-observed', String(!!indicator && !indicator.hidden));
  }));""" + login + """
  await expect(page.getByTestId('account-dashboard')).toContainText('Welcome, Jane');
  await expect(page.getByRole('alert')).toHaveCount(0);
  expect(await page.evaluate(() => sessionStorage.getItem('login-loading-observed'))).toBe('true');
  await page.goto('/logout'); await page.goto('/login');
  // Valid login reset prior 2 failed attempts to 0; 3 additional failures must stay below 5-attempt lock threshold.
  for (let i = 0; i < 3; i++) {
    await page.getByLabel('Email').fill(email); await page.getByLabel('Password', { exact: true }).fill('WrongP@ss123');
    await page.getByRole('button', { name: 'Login' }).click(); await expect(page.getByRole('alert')).toContainText('Invalid email or password');
  }""" + login + "\n  await expect(page.getByTestId('account-dashboard')).toBeVisible();"
        elif "case sensitivity" in lowered:
            body = setup + "\n  await page.getByLabel('Email').fill(email.toUpperCase()); await page.getByLabel('Password', { exact: true }).fill('secureP@ss123'); await page.getByRole('button', { name: 'Login' }).click(); await expect(page.getByRole('alert')).toContainText('Invalid email or password'); await page.getByLabel('Email').fill(email.toUpperCase()); await page.getByLabel('Password', { exact: true }).fill('SecureP@ss123'); await page.getByRole('button', { name: 'Login' }).click(); await expect(page.getByTestId('account-dashboard')).toBeVisible();"
        elif "lock" in lowered:
            body = setup + "\n  const lockedAt = Math.floor(Date.now() / 1000); await page.setExtraHTTPHeaders({ 'X-ShopEase-Demo-Time': String(lockedAt) }); for (let i = 0; i < 5; i++) { await page.getByLabel('Email').fill(email); await page.getByLabel('Password', { exact: true }).fill('IncorrectP@ss'); await page.getByRole('button', { name: 'Login' }).click(); await expect(page.getByRole('alert')).toContainText('Invalid email or password'); } await page.getByLabel('Email').fill(email); await page.getByLabel('Password', { exact: true }).fill('SecureP@ss123'); await page.getByRole('button', { name: 'Login' }).click(); await expect(page.getByRole('alert')).toContainText('Account is locked'); await page.setExtraHTTPHeaders({ 'X-ShopEase-Demo-Time': String(lockedAt + 600) });" + login + "\n  await expect(page.getByRole('alert')).toContainText('Account is locked'); await page.setExtraHTTPHeaders({ 'X-ShopEase-Demo-Time': String(lockedAt + 901) });" + login + "\n  await expect(page.getByTestId('account-dashboard')).toBeVisible();"
        elif "protected" in lowered:
            body = "  await page.goto('/dashboard'); await expect(page).toHaveURL(/\\/login$/);"
        elif "logout" in lowered:
            body = setup + login + "\n  await expect(page.getByTestId('account-dashboard')).toBeVisible(); await page.getByRole('link', { name: 'Logout' }).click(); await expect(page.getByRole('status')).toContainText('Logged out'); await expect(page.getByRole('link', { name: 'Login' })).toBeVisible(); await page.goto('/dashboard'); await expect(page).toHaveURL(/\\/login$/); await page.goBack(); await expect(page.getByTestId('account-dashboard')).toHaveCount(0);"
        else:
            return None
        return self._context_test_wrapper(title, body, "login")

    def _build_search_script(self, story: Dict[str, Any], test_case: Dict[str, Any]) -> Optional[str]:
        title = test_case.get("title", "Product Search")
        lowered = title.lower()
        setup = "  await page.goto('/'); const search = page.getByLabel('Search products'); await expect(search).toBeVisible();"
        if "complete product" in lowered:
            body = setup + "\n  await search.fill('ultrawidget'); await expect(search).toHaveValue('ultrawidget'); await page.getByRole('button', { name: 'Apply Filters' }).click(); await expect(page.locator('article[data-testid^=\"product-\"]')).toHaveCount(1); await expect(page.locator('[data-sku=\"SKU12345\"]')).toContainText('UltraWidget'); await expect(page.locator('[data-sku=\"SKU12345\"]')).toContainText('₹1299'); await expect(page.locator('[data-sku=\"SKU12345\"]')).toContainText('In stock');"
        elif "partial product" in lowered:
            body = setup + "\n  await search.fill('Wiget'); await expect(search).toHaveValue('Wiget'); await page.getByRole('button', { name: 'Apply Filters' }).click(); await expect(page.getByTestId('product-1')).toHaveCount(0); await expect(page.locator('article[data-testid^=\"product-\"]')).toHaveCount(2); await expect(page.locator('[data-sku=\"SKU12345\"]')).toContainText('UltraWidget'); await expect(page.locator('[data-sku=\"SKU54321\"]')).toContainText('Widget Pro');"
        elif "sku" in lowered:
            body = setup + "\n  await search.fill('sku 12345'); await expect(search).toHaveValue('sku 12345'); await page.getByRole('button', { name: 'Apply Filters' }).click(); await expect(page.locator('article[data-testid^=\"product-\"]')).toHaveCount(1); const skuCard = page.locator('[data-sku=\"SKU12345\"]'); await expect(skuCard).toBeVisible(); await expect(skuCard).toContainText('UltraWidget'); await expect(skuCard).toContainText('In stock');"
        elif "length" in lowered:
            body = setup + "\n  await expect(search).toHaveAttribute('minlength', '2'); await expect(search).toHaveAttribute('maxlength', '100'); await page.goto('/?q=a'); await expect(page.getByRole('alert')).toContainText('Search term must be between 2 and 100 characters'); await page.goto(`/?q=${'x'.repeat(101)}`); await expect(page.getByRole('alert')).toContainText('Search term must be between 2 and 100 characters');"
        elif "empty state" in lowered:
            body = setup + "\n  await search.fill('UnmatchableProduct123'); await expect(search).toHaveValue('UnmatchableProduct123'); await page.getByRole('button', { name: 'Apply Filters' }).click(); await expect(page.getByRole('status')).toContainText('No Results Found'); await expect(page.locator('article[data-testid^=\"product-\"]')).toHaveCount(0);"
        elif "clearing" in lowered:
            body = setup + "\n  const initialCount = await page.locator('article[data-testid^=\"product-\"]').count(); expect(initialCount).toBeGreaterThan(5); await search.fill('UltraWidget'); await page.getByRole('button', { name: 'Apply Filters' }).click(); await expect(page.locator('article[data-testid^=\"product-\"]')).toHaveCount(1); await page.getByTestId('clear-search').click(); await expect(search).toHaveValue(''); await expect(page.locator('article[data-testid^=\"product-\"]')).toHaveCount(initialCount);"
        else:
            return None
        return self._context_test_wrapper(title, body, "product-search")

    def _build_filtering_script(self, story: Dict[str, Any], test_case: Dict[str, Any]) -> Optional[str]:
        title = test_case.get("title", "Filtering and Sorting")
        lowered = title.lower(); setup = "  await page.goto('/');"
        if "category" in lowered:
            body = setup + """
  const initialCount = await page.locator('article[data-testid^="product-"]').count();
  expect(initialCount).toBeGreaterThan(5);
  await page.getByLabel('Category').selectOption('Electronics');
  await expect(page.getByLabel('Category')).toHaveValue('Electronics');
  await page.getByRole('button', { name: 'Apply Filters' }).click();
  await expect(page.getByLabel('Category')).toHaveValue('Electronics');
  const filteredCount = await page.locator('article[data-testid^="product-"]').count();
  expect(filteredCount).toBeGreaterThan(0);
  expect(filteredCount).toBeLessThan(initialCount);
  await expect(page.getByTestId('product-1')).toBeVisible();
  await expect(page.getByTestId('product-2')).toHaveCount(0);
  await expect(page.getByTestId('product-3')).toHaveCount(0);
  const titles = await page.locator('article[data-testid^="product-"] h2').allTextContents();
  expect(titles.every(t => /Electronics|UltraWidget|Filter Boundary/i.test(t))).toBe(true);
  expect(titles.filter(t => /Books|Home|Fashion|Coupon/i.test(t))).toEqual([]);"""
        elif "inclusive" in lowered:
            body = setup + """
  await page.getByLabel('Minimum Price').fill('50');
  await expect(page.getByLabel('Minimum Price')).toHaveValue('50');
  await page.getByLabel('Maximum Price').fill('200');
  await expect(page.getByLabel('Maximum Price')).toHaveValue('200');
  await page.getByRole('button', { name: 'Apply Filters' }).click();
  await expect(page.getByRole('heading', { name: 'Filter Boundary Low' })).toBeVisible();
  await expect(page.getByRole('heading', { name: 'Filter Boundary High' })).toBeVisible();
  await expect(page.getByTestId('product-1')).toHaveCount(0);
  const prices = await page.locator('[data-testid^="product-price-"]').allTextContents();
  const numericPrices = prices.map(x => Number(x.match(/₹([\\d.]+)/)?.[1]));
  expect(numericPrices.length).toBeGreaterThanOrEqual(2);
  expect(numericPrices).toContain(50);
  expect(numericPrices).toContain(200);
  expect(numericPrices.every(p => p >= 50 && p <= 200)).toBe(true);"""
        elif "invalid price" in lowered:
            body = setup + "\n  await page.getByLabel('Minimum Price').fill('300'); await page.getByLabel('Maximum Price').fill('100'); await page.getByRole('button', { name: 'Apply Filters' }).click(); await expect(page.getByRole('alert')).toContainText('Minimum price cannot exceed maximum price'); await page.goto('/?min_price=-1'); await expect(page.getByRole('alert')).toContainText('Price filters must be non-negative numbers');"
        elif "ascending" in lowered:
            body = "  await page.goto('/?min_price=50&max_price=200&sort=price_asc');\n  const prices = await page.locator('[data-testid^=\"product-price-\"]').allTextContents(); const values = prices.map(x => Number(x.match(/₹([\\d.]+)/)?.[1])); expect(values).toEqual([...values].sort((a,b) => a-b));"
        elif "no products" in lowered:
            body = "  await page.goto('/?category=Unicorn%20Electronics&min_price=10000&max_price=20000'); await expect(page.getByRole('status')).toContainText('No Results Found');"
        elif "clearing" in lowered:
            body = setup + "\n  const initialCount = await page.locator('article[data-testid^=\"product-\"]').count(); expect(initialCount).toBeGreaterThan(5); await page.getByLabel('Category').selectOption('Electronics'); await page.getByLabel('Availability').selectOption('in_stock'); await page.getByLabel('Minimum Price').fill('50'); await page.getByLabel('Maximum Price').fill('200'); await page.getByRole('button', { name: 'Apply Filters' }).click(); expect(await page.locator('article[data-testid^=\"product-\"]').count()).toBeLessThan(initialCount); await page.getByTestId('clear-filters').click(); await expect(page.getByLabel('Category')).toHaveValue(''); await expect(page.getByLabel('Minimum Price')).toHaveValue(''); await expect(page.getByLabel('Maximum Price')).toHaveValue(''); await expect(page.locator('article[data-testid^=\"product-\"]')).toHaveCount(initialCount);"
        else:
            return None
        return self._context_test_wrapper(title, body, "filtering-and-sorting")

    @staticmethod
    def _sanitize_comment(text: str) -> str:
        """Escape text so it is safe inside JavaScript/TypeScript block and line comments."""
        if not text:
            return ""
        return str(text).replace("*/", "* /").replace("/*", "/ *").strip()

    @staticmethod
    def _normalize_test_data(test_data: Optional[List[Any]]) -> List[Dict[str, str]]:
        """Normalize various test_data input representations into a uniform list of dicts."""
        if not test_data:
            return []
        normalized = []
        for item in test_data:
            if isinstance(item, dict):
                name = str(item.get("name", "")).strip()
                val = str(item.get("value", "")).strip()
                t_type = str(item.get("type", "Required")).strip()
                if name or val:
                    normalized.append({"name": name, "value": val, "type": t_type})
            elif isinstance(item, str) and item.strip():
                raw = item.strip()
                if ":" in raw:
                    k, v = raw.split(":", 1)
                    normalized.append({"name": k.strip(), "value": v.strip(), "type": "Required"})
                elif "=" in raw:
                    k, v = raw.split("=", 1)
                    normalized.append({"name": k.strip(), "value": v.strip(), "type": "Required"})
                else:
                    normalized.append({"name": raw, "value": "", "type": "Required"})
        return normalized

    def _build_typescript_code(
        self,
        story: Dict[str, Any],
        test_case: Dict[str, Any],
        steps: List[Dict[str, str]],
    ) -> str:
        """Construct TypeScript test file with Page Object imports, preconditions, test data, and assertions."""
        story_id = story.get("id", "0")
        case_id = test_case.get("id", "0")
        case_title = test_case.get("title", "Test Case")
        initial_route = self._route_for_story(story)

        preconditions = test_case.get("preconditions") or []
        raw_test_data = test_case.get("test_data") or []
        normalized_test_data = self._normalize_test_data(raw_test_data)
        assumptions = test_case.get("assumptions") or []

        # Build Preconditions block for JSDoc
        pre_comment_lines = [" * @preconditions"]
        if preconditions:
            for p in preconditions:
                pre_comment_lines.append(f" *   - {self._sanitize_comment(p)}")
        else:
            pre_comment_lines.append(" *   - None explicitly specified in User Story")

        # Build Test Data block for JSDoc
        td_comment_lines = [" * @testData"]
        if normalized_test_data:
            for td in normalized_test_data:
                p_name = self._sanitize_comment(td.get("name", "Param"))
                p_val = self._sanitize_comment(td.get("value", ""))
                p_type = self._sanitize_comment(td.get("type", "Required"))
                td_comment_lines.append(f' *   - [{p_type}] {p_name}: "{p_val}"')
        else:
            td_comment_lines.append(" *   - None explicitly specified in User Story")

        # Build Assumptions block if any
        assump_comment_lines = []
        if assumptions:
            assump_comment_lines.append(" * @assumptions")
            for a in assumptions:
                assump_comment_lines.append(f" *   - {self._sanitize_comment(a)}")

        meta_sections = "\n".join(
            pre_comment_lines
            + [" *"]
            + td_comment_lines
            + (([" *"] + assump_comment_lines) if assumptions else [])
        )

        escaped_title = json.dumps(case_title)
        escaped_story_title = self._sanitize_comment(story.get("title", "User Story"))

        # Precondition comments for beforeEach
        setup_precondition_comments = []
        if preconditions:
            setup_precondition_comments.append("    // Preconditions:")
            for p in preconditions:
                setup_precondition_comments.append(f"    //   - {self._sanitize_comment(p)}")
        setup_notes = ("\n" + "\n".join(setup_precondition_comments)) if setup_precondition_comments else ""

        header = f"""/**
 * ============================================================================
 * @storyId      {story_id} - {escaped_story_title}
 * @testCaseId   {case_id}
 * @title        {self._sanitize_comment(case_title)}
 * @generatedBy  QA_AGENT (Autonomous Azure DevOps Lifecycle Integration)
 * @notice       Automation Script Only - Intended for CI/CD or Manual Runner
 *
{meta_sections}
 * ============================================================================
 */

import {{ test, expect }} from '@playwright/test';
import {{ BasePage }} from '../../pages/base.page';

test.describe('Story #{story_id}: {escaped_story_title}', () => {{
  let basePage: BasePage;

  test.beforeEach(async ({{ page }}) => {{{setup_notes}
    basePage = new BasePage(page);
    await basePage.navigate({json.dumps(initial_route)});
  }});

  test({escaped_title}, async ({{ page }}) => {{
"""

        # Generate test body steps
        body_lines = []
        for idx, step in enumerate(steps, start=1):
            act = step.get("action", "")
            exp = step.get("expected_result", "")
            step_code = self._synthesize_step_code(
                action=act,
                expected=exp,
                step_number=idx,
                test_data=normalized_test_data,
            )
            body_lines.append(step_code)

        footer = """  });
});
"""

        return header + "\n".join(body_lines) + footer

    def _find_matching_test_data(
        self, action: str, test_data: List[Dict[str, str]]
    ) -> Tuple[Optional[str], Optional[str]]:
        """
        Intelligently match an action description to a test-data parameter and sample value.
        Returns (parameter_name, sample_value).
        """
        if not test_data:
            return None, None

        act_lower = action.lower()

        # 1. Direct name match (e.g. "email" or "password" in action)
        for item in test_data:
            name = item.get("name", "").strip()
            if name and name.lower() in act_lower:
                return name, item.get("value", "")

        # 2. Tokenized word match (e.g. "first_name" -> "first")
        for item in test_data:
            name = item.get("name", "").strip()
            tokens = re.split(r"[_\s\-]+", name.lower())
            for token in tokens:
                if len(token) >= 3 and token in act_lower:
                    return name, item.get("value", "")

        # 3. Match if the sample value itself is cited in the action
        for item in test_data:
            val = item.get("value", "").strip()
            if val and len(val) >= 2 and val.lower() in act_lower:
                return item.get("name", "Input"), val

        # 4. If exactly one parameter exists for the test case, associate it
        if len(test_data) == 1:
            return test_data[0].get("name", "Input"), test_data[0].get("value", "")

        return None, None

    def _synthesize_step_code(
        self,
        action: str,
        expected: str,
        step_number: int,
        test_data: Optional[List[Dict[str, str]]] = None,
    ) -> str:
        """Convert a natural-language QA step pair into robust, meaningful Playwright actions & assertions."""
        test_data = test_data or []
        clean_act = self._sanitize_comment(action.replace("\n", " ").strip())
        clean_exp = self._sanitize_comment(expected.replace("\n", " ").strip())

        step_title = json.dumps(f"Step {step_number}: {clean_act[:120]}")
        step_block = f"""    // Step {step_number}: {clean_act}
    // Expected: {clean_exp}
    await test.step({step_title}, async () => {{"""

        act_lower = action.lower()

        # Navigation Action
        if "navigate" in act_lower or "open" in act_lower or "visit" in act_lower:
            step_block += """
      await basePage.navigate('/');"""

        # Click / Button / Link Action
        elif "click" in act_lower or "select" in act_lower or "press" in act_lower:
            btn_match = re.search(
                r"(?:click|select|press)\s+(?:on\s+)?(?:the\s+)?['\"]?([a-zA-Z0-9\-_]+)['\"]?",
                action,
                re.IGNORECASE,
            )
            raw_target = btn_match.group(1) if btn_match else "submit"
            # Avoid generic filler words
            btn_text = raw_target if raw_target.lower() not in {"button", "the", "on", "a", "an"} else "submit"
            step_block += f"""
      const actionElement = page.getByRole('button', {{ name: /{btn_text}/i }})
        .or(page.getByRole('link', {{ name: /{btn_text}/i }}))
        .or(page.locator('[data-testid="{btn_text}"]'));
      await actionElement.first().waitFor({{ state: 'visible', timeout: 5000 }});
      await actionElement.first().click();"""

        # Input / Fill Action
        elif "enter" in act_lower or "type" in act_lower or "input" in act_lower or "fill" in act_lower:
            matched_name, sample_val = self._find_matching_test_data(action, test_data)

            # Check if action explicitly contains a quoted value (e.g. 'Standard_Valid_Value_100')
            quoted_match = re.search(r"['\"]([^'\"]+)['\"]", action)
            if quoted_match and not sample_val:
                sample_val = quoted_match.group(1)
                matched_name = matched_name or "field"

            if sample_val is not None and sample_val != "":
                # We have a concrete test data value
                field_label = matched_name or "input"
                clean_field_pattern = re.sub(r"[^a-zA-Z0-9]", "", field_label) or "input"
                step_block += f"""
      // Test data mapping: {field_label} = {json.dumps(sample_val)}
      const inputField = page.getByRole('textbox', {{ name: /{clean_field_pattern}/i }})
        .or(page.getByLabel(/{clean_field_pattern}/i))
        .or(page.locator('input[name*="{clean_field_pattern.lower()}" i], input[id*="{clean_field_pattern.lower()}" i]'))
        .first();
      await inputField.waitFor({{ state: 'visible', timeout: 5000 }});
      await inputField.fill({json.dumps(sample_val)});"""
            else:
                # No test data mapped and no explicit literal: flag for manual review
                step_block += f"""
      // TODO [Manual Review]: Unable to reliably map test data parameter for this input action.
      // Action: {clean_act}
      // Please map appropriate test data value and field locator.
      const inputField = page.getByRole('textbox').first();
      await inputField.waitFor({{ state: 'visible', timeout: 5000 }});
      // await inputField.fill('/* TODO: Provide test data value */');"""

        else:
            step_block += f"""
      // Perform action: {clean_act}
      await page.waitForLoadState('domcontentloaded');"""

        # Synthesize meaningful assertion from expected result
        if expected and clean_exp:
            assertion_code = self._synthesize_assertion(expected, clean_exp)
            step_block += assertion_code

        step_block += """
    });
"""
        return step_block

    def _synthesize_assertion(self, expected: str, clean_exp: str) -> str:
        """
        Derive meaningful Playwright assertions reflecting the expected outcome.
        Never generates generic page.locator('body').toBeVisible() assertions.
        """
        exp_lower = expected.lower()

        # 1. Navigation / URL verification
        if any(k in exp_lower for k in ["navigate", "redirect", "url", "route"]):
            path_match = re.search(r"(/[a-zA-Z0-9_\-/]+)", expected)
            if path_match:
                url_path = path_match.group(1)
                return f"""
      // Validate navigation URL: {clean_exp}
      await expect(page).toHaveURL(new RegExp({json.dumps(url_path)}));"""
            dest_match = re.search(r"(?:to|at)\s+(?:the\s+)?([a-zA-Z0-9_\-]+)\s+page", exp_lower)
            if dest_match:
                dest = dest_match.group(1)
                return f"""
      // Validate navigation to {dest} page: {clean_exp}
      await expect(page).toHaveURL(new RegExp({json.dumps(dest)}, 'i'));"""
            return f"""
      // Validate navigation occurred: {clean_exp}
      await expect(page).not.toHaveURL(/about:blank/);"""

        # 2. Dialog / Modal / Popup appearance
        if any(k in exp_lower for k in ["modal", "dialog", "popup"]):
            return f"""
      // Validate dialog/modal: {clean_exp}
      const dialog = page.getByRole('dialog').or(page.locator('[role="dialog"], .modal, .dialog'));
      await expect(dialog.first()).toBeVisible();"""

        # 3. Element state: Disabled / Enabled / Hidden
        if "disabled" in exp_lower:
            return f"""
      // Validate element is disabled: {clean_exp}
      const disabledTarget = page.getByRole('button').or(page.locator('button, input[type="submit"]')).first();
      await expect(disabledTarget).toBeDisabled();"""
        if "enabled" in exp_lower:
            return f"""
      // Validate element is enabled: {clean_exp}
      const enabledTarget = page.getByRole('button').or(page.locator('button, input[type="submit"]')).first();
      await expect(enabledTarget).toBeEnabled();"""
        if "hidden" in exp_lower or "not visible" in exp_lower or "disappears" in exp_lower:
            return f"""
      // Validate element is hidden: {clean_exp}
      const hiddenTarget = page.locator('.hidden, [aria-hidden="true"]').first();
      await expect(hiddenTarget).toBeHidden();"""

        # 4. Explicit message / text confirmation
        quoted_text = re.search(r"['\"]([^'\"]{3,})['\"]", expected)
        if quoted_text:
            msg = quoted_text.group(1)
            return f"""
      // Validate message text: {clean_exp}
      const textLocator = page.getByText(new RegExp({json.dumps(msg)}, 'i')).first();
      await expect(textLocator).toBeVisible();"""

        if "error" in exp_lower or "alert" in exp_lower or "validation" in exp_lower:
            return f"""
      // Validate error/alert notification: {clean_exp}
      const alertElement = page.getByRole('alert')
        .or(page.locator('.alert, .error, .error-message, [aria-live="assertive"]'))
        .first();
      await expect(alertElement).toBeVisible();"""

        if "success" in exp_lower or "confirmation" in exp_lower or "confirmed" in exp_lower:
            return f"""
      // Validate success status: {clean_exp}
      const successElement = page.getByRole('status')
        .or(page.locator('.alert-success, .success, .confirmation, [aria-live="polite"]'))
        .first();
      await expect(successElement).toBeVisible();"""

        # 5. Semantic elements: Table, Heading
        if "table" in exp_lower:
            return f"""
      // Validate table visibility: {clean_exp}
      const tableElement = page.getByRole('table').first();
      await expect(tableElement).toBeVisible();"""
        if "heading" in exp_lower or "header" in exp_lower:
            return f"""
      // Validate heading visibility: {clean_exp}
      const headingElement = page.getByRole('heading').first();
      await expect(headingElement).toBeVisible();"""

        # 6. Unmapped / Ambiguous Expected Result: Flag for manual review rather than false-positive body check
        return f"""
      // TODO [Manual Review]: Expected outcome requires specific assertion:
      // Expected: "{clean_exp}"
      // Note: Generic body assertion was omitted to prevent false positive passes."""
