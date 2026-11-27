# -*- coding: utf-8 -*-
"""Unit tests for Playwright Code Generator & TypeScript Static Validator."""

import unittest
from pathlib import Path

from agent.services.framework_detector import PlaywrightFrameworkDetector
from agent.services.playwright_generator import PlaywrightCodeGenerator
from agent.services.code_validator import TypeScriptValidator


class TestPlaywrightGenerator(unittest.TestCase):
    def setUp(self):
        self.detector = PlaywrightFrameworkDetector()
        self.detector.scaffold_default_framework()
        self.generator = PlaywrightCodeGenerator(self.detector)

    def test_code_generation_contains_pom_and_traceability(self):
        story = {"id": 88, "title": "User Profile Editing"}
        test_case = {"id": 401, "title": "Change display name successfully"}
        steps = [
            {"action": "Click Edit Profile button", "expected_result": "Profile form opens"},
            {"action": "Enter new display name and click Save", "expected_result": "Name updated"},
        ]

        result = self.generator.generate_test_script(story, test_case, steps)
        content = result["script_content"]

        # Check traceability headers
        self.assertIn("@storyId      88", content)
        self.assertIn("@testCaseId   401", content)
        self.assertIn("@generatedBy  QA_AGENT", content)

        # Check Page Object imports and Playwright constructs
        self.assertIn("import { test, expect } from '@playwright/test';", content)
        self.assertIn("import { BasePage } from '../../pages/base.page';", content)
        self.assertIn('test("Change display name successfully"', content)

        # Static validation
        val_result = TypeScriptValidator.validate_script(result["file_path"])
        self.assertTrue(val_result["valid"])
        self.assertEqual(val_result["status"], "Automation Validation Successful")

    def test_preconditions_and_test_data_in_script_header(self):
        """Verify that Preconditions and structured Test Data are rendered in the script header and beforeEach."""
        story = {"id": 99, "title": "Checkout Workflow"}
        test_case = {
            "id": 501,
            "title": "Apply valid discount coupon",
            "preconditions": [
                "User is logged in as standard customer",
                "Shopping cart has at least 1 item valued over $50",
            ],
            "test_data": [
                {"name": "CouponCode", "value": "SUMMER20", "type": "Required"},
                {"name": "CartTotal", "value": "100.00", "type": "Optional"},
            ],
            "assumptions": [
                "Promotion 'SUMMER20' is active in the promotion engine",
            ],
        }
        steps = [
            {"action": "Enter CouponCode into coupon input", "expected_result": "Discount of 20% is applied"},
            {"action": "Click Apply button", "expected_result": "Message 'Coupon applied' is displayed"},
        ]

        result = self.generator.generate_test_script(story, test_case, steps)
        content = result["script_content"]

        # Verify JSDoc header contains preconditions and test data
        self.assertIn("@preconditions", content)
        self.assertIn("User is logged in as standard customer", content)
        self.assertIn("Shopping cart has at least 1 item valued over $50", content)

        self.assertIn("@testData", content)
        self.assertIn('[Required] CouponCode: "SUMMER20"', content)
        self.assertIn('[Optional] CartTotal: "100.00"', content)

        self.assertIn("@assumptions", content)
        self.assertIn("Promotion 'SUMMER20' is active", content)

        # Verify beforeEach contains precondition comments
        self.assertIn("// Preconditions:", content)
        self.assertIn("//   - User is logged in as standard customer", content)

        # Static validation
        val_result = TypeScriptValidator.validate_script(result["file_path"])
        self.assertTrue(val_result["valid"])

    def test_intelligent_test_data_mapping_and_no_generic_input_fallback(self):
        """
        Verify that:
        1. Test data parameters match step actions intelligently and populate fill() with sample values.
        2. Unmapped input steps generate manual review comments instead of hardcoded 'test_input_value'.
        """
        story = {"id": 105, "title": "User Authentication"}
        test_case = {
            "id": 602,
            "title": "Login with valid credentials and fill notes",
            "test_data": [
                {"name": "Email", "value": "qa_user@example.com", "type": "Required"},
                {"name": "Password", "value": "SecretPass123!", "type": "Required"},
            ],
        }
        steps = [
            {"action": "Enter Email in the email input", "expected_result": "Email field is populated"},
            {"action": "Enter Password in the password input", "expected_result": "Password field is masked"},
            {"action": "Enter unknown parameter in unmapped textbox", "expected_result": "Input accepted"},
        ]

        result = self.generator.generate_test_script(story, test_case, steps)
        content = result["script_content"]

        # 1. Verify specific parameters matched and filled with their sample values
        self.assertIn('await inputField.fill("qa_user@example.com");', content)
        self.assertIn('await inputField.fill("SecretPass123!");', content)

        # 2. Verify that 'test_input_value' is NEVER generated anywhere
        self.assertNotIn("test_input_value", content)

        # 3. Verify unmapped input generated a manual review comment
        self.assertIn("// TODO [Manual Review]: Unable to reliably map test data parameter", content)

        # Static validation
        val_result = TypeScriptValidator.validate_script(result["file_path"])
        self.assertTrue(val_result["valid"])

    def test_meaningful_assertions_and_no_generic_body_locator(self):
        """
        Verify that meaningful assertions are generated for navigation, modals,
        disabled elements, and text messages, and unmapped assertions are flagged for manual review
        WITHOUT generating generic page.locator('body').toBeVisible().
        """
        story = {"id": 110, "title": "Store Navigation and Orders"}
        test_case = {"id": 703, "title": "Order lifecycle actions"}
        steps = [
            {
                "action": "Click Checkout button",
                "expected_result": "User is navigated to /checkout/review",
            },
            {
                "action": "Click Confirm Order button",
                "expected_result": "Confirmation modal appears",
            },
            {
                "action": "Clear all shipping items",
                "expected_result": "Submit button is disabled",
            },
            {
                "action": "Submit invalid promo",
                "expected_result": "Error message 'Invalid coupon code' is displayed",
            },
            {
                "action": "Perform custom system sync",
                "expected_result": "Complex proprietary backend workflow is triggered",
            },
        ]

        result = self.generator.generate_test_script(story, test_case, steps)
        content = result["script_content"]

        # 1. Navigation assertion
        self.assertIn("await expect(page).toHaveURL(new RegExp(\"/checkout/review\"));", content)

        # 2. Modal dialog assertion
        self.assertIn("getByRole('dialog')", content)
        self.assertIn("await expect(dialog.first()).toBeVisible();", content)

        # 3. Disabled state assertion
        self.assertIn("await expect(disabledTarget).toBeDisabled();", content)

        # 4. Message text assertion
        self.assertIn("getByText(new RegExp(\"Invalid coupon code\", 'i'))", content)

        # 5. Generic page.locator('body') must NOT be present anywhere
        self.assertNotIn("page.locator('body')", content)

        # 6. Unmapped assertion flagged for manual review
        self.assertIn("// TODO [Manual Review]: Expected outcome requires specific assertion:", content)
        self.assertIn("Complex proprietary backend workflow is triggered", content)

        # Static validation
        val_result = TypeScriptValidator.validate_script(result["file_path"])
        self.assertTrue(val_result["valid"])


if __name__ == "__main__":
    unittest.main()
