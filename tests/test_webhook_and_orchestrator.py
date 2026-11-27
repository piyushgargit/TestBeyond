# -*- coding: utf-8 -*-
"""Integration tests for Webhook handling and Orchestrator state transitions."""

import json
import unittest
from unittest.mock import patch

from agent.config import settings
from agent.database import init_db, SessionLocal, UserStory, TestCase, WebhookEvent
from agent.web.app import create_app
from agent.services.orchestrator import WorkflowOrchestrator


class TestWebhookAndOrchestrator(unittest.TestCase):
    def setUp(self):
        init_db()
        db = SessionLocal()
        # Clean up test IDs to ensure idempotency across test runs
        db.query(UserStory).filter(UserStory.work_item_id.in_([777, 99])).delete(synchronize_session=False)
        db.query(TestCase).filter(TestCase.story_id.in_([777, 99])).delete(synchronize_session=False)
        db.query(WebhookEvent).filter(WebhookEvent.event_id.in_(["evt-unrelated-1", "evt-1"])).delete(synchronize_session=False)
        db.commit()
        db.close()

        self.app = create_app()
        self.client = self.app.test_client()
        self.orch = WorkflowOrchestrator()

    def test_webhook_secret_validation(self):
        # 1. Missing secret -> 401
        res = self.client.post("/api/webhooks/azure-devops", json={"id": "evt-1"})
        self.assertEqual(res.status_code, 401)

        # 2. Valid secret but unrelated column -> 200 IGNORED
        headers = {"X-Webhook-Secret": settings.WEBHOOK_SECRET}
        payload = {
            "id": "evt-unrelated-1",
            "eventType": "workitem.updated",
            "resource": {
                "id": 99,
                "fields": {
                    "System.BoardColumn": {"newValue": "In Development"}
                }
            }
        }
        res2 = self.client.post("/api/webhooks/azure-devops", json=payload, headers=headers)
        self.assertEqual(res2.status_code, 200)
        self.assertEqual(res2.get_json()["status"], "IGNORED")

    def test_orchestrator_code_review_workflow_end_to_end(self):
        mock_story = {
            "id": 777,
            "rev": 1,
            "title": "Search product catalog by keyword",
            "state": "Active",
            "board_column": "Code Review",
            "acceptance_criteria": "1. Search returns matching products. 2. Displays zero results message on empty match.",
        }

        mock_id_counter = [5000]
        def mock_create(*args, **kwargs):
            mock_id_counter[0] += 1
            return mock_id_counter[0]

        with patch("agent.services.orchestrator.get_user_story", return_value=mock_story), \
             patch("agent.services.orchestrator.create_test_case", side_effect=mock_create), \
             patch("agent.services.orchestrator.link_test_case_to_story", return_value=True):

            # Trigger Code Review
            cr_res = self.orch.handle_code_review(777, rev=1, human_authorization=True)
            self.assertEqual(cr_res["status"], "SUCCESS")
            self.assertGreater(cr_res["total_cases_generated"], 0)

            # QA Done queues configured approved regression execution asynchronously.
            qd_res = self.orch.handle_qa_done(777, rev=1)
            self.assertEqual(qd_res["status"], "QUEUED")
            self.assertIn("execution_run_id", qd_res)

            # Verify in DB
            db = SessionLocal()
            story = db.query(UserStory).filter(UserStory.work_item_id == 777).first()
            self.assertIsNotNone(story)
            self.assertEqual(story.current_stage, "AUTOMATION_READY")
            self.assertGreater(len(story.test_cases), 0)
            self.assertGreater(len(story.scripts), 0)

            # Verify preconditions, test data, and granular steps are preserved
            first_case = story.test_cases[0]
            self.assertIsNotNone(first_case.description)
            self.assertIsNotNone(first_case.preconditions_json)
            self.assertIsNotNone(first_case.test_data_json)
            parsed_pre = json.loads(first_case.preconditions_json)
            self.assertIsInstance(parsed_pre, list)
            self.assertGreater(len(parsed_pre), 0)
            parsed_steps = json.loads(first_case.steps_json)
            self.assertIsInstance(parsed_steps, list)
            self.assertGreaterEqual(len(parsed_steps), 5)  # Granular steps
            db.close()


if __name__ == "__main__":
    unittest.main()
