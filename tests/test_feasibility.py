# -*- coding: utf-8 -*-
"""Unit tests for Automation Feasibility Analyzer."""

import unittest
from agent.services.feasibility import FeasibilityAnalyzer


class TestFeasibilityAnalyzer(unittest.TestCase):
    def test_automatable_case(self):
        case = {
            "id": 101,
            "title": "Verify user can add product to cart",
            "steps": [
                {"action": "Click Add to Cart button", "expected_result": "Cart badge updates to 1"},
            ],
        }
        status, reason = FeasibilityAnalyzer.evaluate(case, {"id": 1})
        self.assertEqual(status, "Automatable")

    def test_hardware_blocked_case(self):
        case = {
            "id": 102,
            "title": "Verify user biometric authentication",
            "steps": [
                {"action": "Scan fingerprint on physical sensor", "expected_result": "System unlocks"},
            ],
        }
        status, reason = FeasibilityAnalyzer.evaluate(case, {"id": 1})
        self.assertEqual(status, "Automation Blocked")
        self.assertTrue("fingerprint" in reason or "physical" in reason)

    def test_missing_data_blocked_case(self):
        case = {
            "id": 103,
            "title": "Verify loan approval calculation",
            "steps": [
                {"action": "Enter specific credit card number and live SSN", "expected_result": "Approval displayed"},
            ],
        }
        status, reason = FeasibilityAnalyzer.evaluate(case, {"id": 1})
        self.assertEqual(status, "Requires Test Data")

    def test_empty_steps_blocked_case(self):
        case = {"id": 104, "title": "Verify something undefined", "steps": []}
        status, reason = FeasibilityAnalyzer.evaluate(case, {"id": 1})
        self.assertEqual(status, "Requires Additional Information")


if __name__ == "__main__":
    unittest.main()
