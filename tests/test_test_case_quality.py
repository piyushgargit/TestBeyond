# -*- coding: utf-8 -*-
"""Unit tests verifying AI Test Case quality, step-level detail, preconditions, and test data mapping."""

import json
import unittest
from unittest.mock import patch

from agent.agent import generate_story_test_cases, TEST_CASE_GENERATION_SCHEMA
from agent.azure_devops.test_cases import build_rich_description, create_test_case
from agent.database import init_db, SessionLocal, UserStory, TestCase
from agent.services.orchestrator import WorkflowOrchestrator


class TestTestCaseQualityAndDetail(unittest.TestCase):
    def setUp(self):
        init_db()
        self.db = SessionLocal()
        self.db.query(UserStory).filter(UserStory.work_item_id == 999).delete(synchronize_session=False)
        self.db.query(TestCase).filter(TestCase.story_id == 999).delete(synchronize_session=False)
        self.db.commit()

    def tearDown(self):
        self.db.close()

    def test_schema_includes_description_preconditions_testdata_and_steps(self):
        item_props = TEST_CASE_GENERATION_SCHEMA["properties"]["test_cases"]["items"]["properties"]
        self.assertIn("description", item_props)
        self.assertIn("preconditions", item_props)
        self.assertIn("test_data", item_props)
        self.assertIn("steps", item_props)
        self.assertIn("step_number", item_props["steps"]["items"]["properties"])
        self.assertIn("action", item_props["steps"]["items"]["properties"])
        self.assertIn("expected_result", item_props["steps"]["items"]["properties"])

    def test_generated_test_cases_have_granular_steps_and_rich_metadata(self):
        story = {
            "id": 999,
            "title": "User checkout and payment processing",
            "description": "As a shopper I want to enter my billing address and credit card to purchase items.",
            "acceptance_criteria": "1. Card number must be 16 digits. 2. Expiry date must be valid. 3. Confirmation banner displays on success.",
        }

        result = generate_story_test_cases(story)
        self.assertIn("test_cases", result)
        cases = result["test_cases"]
        self.assertGreaterEqual(len(cases), 3)

        for tc in cases:
            # A. Title
            self.assertTrue(len(tc["title"]) > 10, "Title must be meaningful")
            # B. Preconditions
            self.assertGreater(len(tc["preconditions"]), 0, "Preconditions must be specified")
            # C. Test Data
            self.assertGreater(len(tc["test_data"]), 0, "Test data items must be specified")
            for td in tc["test_data"]:
                self.assertIn("name", td)
                self.assertIn("value", td)
                self.assertIn("type", td)
            # D. Detailed Steps
            steps = tc["steps"]
            self.assertGreaterEqual(len(steps), 4, "Every test case must have at least 4 detailed steps")
            for s in steps:
                self.assertTrue(len(s["action"]) > 15, f"Step action too brief: {s['action']}")
                self.assertFalse("enter details" in s["action"].lower(), "Vague 'enter details' forbidden")
                self.assertFalse("check result" in s["action"].lower(), "Vague 'check result' forbidden")
                # E. Expected Results
                self.assertTrue(len(s["expected_result"]) > 15, f"Expected result too brief: {s['expected_result']}")

    def test_orchestrator_passes_preconditions_and_test_data_without_dropping(self):
        story = {
            "id": 999,
            "rev": 1,
            "title": "User checkout and payment processing",
            "description": "Checkout requirement",
            "acceptance_criteria": "1. Valid card proceeds. 2. Invalid card fails.",
        }

        captured_kwargs = []
        def mock_create(*args, **kwargs):
            captured_kwargs.append(kwargs)
            return len(captured_kwargs) + 9000

        orch = WorkflowOrchestrator()
        with patch("agent.services.orchestrator.get_user_story", return_value=story), \
             patch("agent.services.orchestrator.create_test_case", side_effect=mock_create), \
             patch("agent.services.orchestrator.link_test_case_to_story", return_value=True):

            res = orch.handle_code_review(999, rev=1, human_authorization=True)
            self.assertEqual(res["status"], "SUCCESS")

            # Verify orchestrator passed preconditions and test_data to create_test_case
            self.assertGreater(len(captured_kwargs), 0)
            for call_args in captured_kwargs:
                self.assertIn("preconditions", call_args)
                self.assertIn("test_data", call_args)
                self.assertGreater(len(call_args["preconditions"]), 0)
                self.assertGreater(len(call_args["test_data"]), 0)

            # Verify database stored preconditions and test_data
            saved_cases = self.db.query(TestCase).filter(TestCase.story_id == 999).all()
            self.assertGreater(len(saved_cases), 0)
            for sc in saved_cases:
                self.assertIsNotNone(sc.preconditions_json)
                self.assertIsNotNone(sc.test_data_json)
                pre_list = json.loads(sc.preconditions_json)
                data_list = json.loads(sc.test_data_json)
                self.assertGreater(len(pre_list), 0)
                self.assertGreater(len(data_list), 0)


if __name__ == "__main__":
    unittest.main()

