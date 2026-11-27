# -*- coding: utf-8 -*-
"""
Automation Feasibility Evaluation Service.
Classifies whether an Azure DevOps Test Case can be automated via Playwright
or requires data, application access, or is blocked.
"""

import logging
import re
from typing import Dict, Any, Tuple, List

from agent.config import settings

logger = logging.getLogger(__name__)

# Keywords indicating human intervention or hardware dependencies
HARDWARE_OR_MANUAL_TRIGGERS = [
    "physical",
    "smart card",
    "hardware token",
    "sms otp",
    "phone call",
    "biometric",
    "fingerprint",
    "face id",
    "captcha",
    "recaptcha",
    "turnstile",
    "print receipt",
    "scan barcode physically",
]

MISSING_DATA_TRIGGERS = [
    "specific credit card number",
    "live ssn",
    "government id",
    "real bank account",
    "customer account id not provided",
]


class FeasibilityAnalyzer:
    @classmethod
    def evaluate(cls, test_case: Dict[str, Any], story_context: Dict[str, Any]) -> Tuple[str, str]:
        """
        Evaluate feasibility of automating a test case.
        Returns: (status, reason)
        Statuses:
          - Automatable
          - Requires Test Data
          - Requires Application Access
          - Requires Additional Information
          - Automation Blocked
        """
        title = test_case.get("title", "").lower()
        steps = test_case.get("steps", [])
        raw_xml = test_case.get("steps_xml", "").lower()
        combined_text = f"{title} {raw_xml}"

        for step in steps:
            act = step.get("action", "").lower()
            exp = step.get("expected_result", "").lower()
            combined_text += f" {act} {exp}"

        # 1. Check for physical / hardware / human-in-the-loop triggers (Automation Blocked)
        for trigger in HARDWARE_OR_MANUAL_TRIGGERS:
            if trigger in combined_text:
                reason = f"Step requires external human intervention or hardware dependency ({trigger}). Cannot be automated reliably via Playwright."
                logger.info(f"Test case #{test_case.get('id')} classified as Automation Blocked: {reason}")
                return "Automation Blocked", reason

        # 2. Check for missing application URL / environment access
        base_url = settings.TEST_BASE_URL
        if not base_url or "localhost" in base_url and not cls._is_local_environment_configured():
            # If no real application environment is defined
            pass  # We still permit automation code generation using parameterized baseURL

        # 3. Check for missing test data triggers
        for trigger in MISSING_DATA_TRIGGERS:
            if trigger in combined_text:
                reason = f"Requires non-reproducible test data ({trigger}) not defined in acceptance criteria."
                return "Requires Test Data", reason

        # 4. Check for ambiguous steps (Requires Additional Information)
        if not steps and not raw_xml:
            reason = "Test Case contains no executable steps or expected results."
            return "Requires Additional Information", reason

        if len(steps) == 1 and len(steps[0].get("action", "")) < 10:
            reason = "Step description is too brief or ambiguous to generate concrete Playwright locators."
            return "Requires Additional Information", reason

        # Otherwise, the test is automatable!
        return "Automatable", "Test case contains clear, actionable steps suitable for Playwright automation."

    @staticmethod
    def _is_local_environment_configured() -> bool:
        return bool(settings.TEST_BASE_URL)

