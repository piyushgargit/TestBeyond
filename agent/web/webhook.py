# -*- coding: utf-8 -*-
"""
Azure DevOps Webhook Receiver.
Validates secret token, checks Kanban column transitions,
and dispatches asynchronous background jobs for Code Review or QA Done.
"""

from concurrent.futures import ThreadPoolExecutor
import hmac
import json
import logging
from typing import Dict, Any
import re

from flask import Blueprint, request, jsonify

from agent.config import settings
from agent.database import SessionLocal, WebhookEvent, log_audit
from agent.services.orchestrator import WorkflowOrchestrator

logger = logging.getLogger(__name__)

webhook_bp = Blueprint("webhook", __name__)
executor = ThreadPoolExecutor(max_workers=4)


def _async_process_event(work_item_id: int, target_column: str, rev: int):
    """Background task handler."""
    logger.info(f"Background worker processing Story #{work_item_id} transition to '{target_column}' (rev: {rev})")
    orch = WorkflowOrchestrator()
    orch.process_transition(work_item_id, target_column, rev)


@webhook_bp.route("/api/webhooks/azure-devops", methods=["POST"])
def azure_devops_webhook():
    """
    Handle Azure DevOps workitem.updated service hook event.
    Returns HTTP 202 immediately to prevent webhook timeout.
    """
    # 1. Validate Secret Token
    secret = (
        request.headers.get("X-Webhook-Secret")
        or request.args.get("secret")
        or request.headers.get("Authorization", "").replace("Bearer ", "")
    )
    if not settings.WEBHOOK_SECRET or not hmac.compare_digest(str(secret or ""), settings.WEBHOOK_SECRET):
        logger.warning("Unauthorized webhook request rejected: Invalid or missing secret token.")
        return jsonify({"error": "Unauthorized: Invalid webhook secret token."}), 401

    payload = request.get_json(silent=True)
    if not payload:
        return jsonify({"error": "Invalid or missing JSON payload."}), 400

    event_id = payload.get("id") or str(payload.get("createdDate", ""))
    event_type = payload.get("eventType", "unknown")
    resource = payload.get("resource", {})
    logger.info(
    "WEBHOOK DEBUG | Event ID: %s | Resource ID: %s | Title: %s | Revision: %s",
    payload.get("id"),
    resource.get("id"),
    resource.get("fields", {}).get("System.Title"),
    resource.get("rev")
)
  #  work_item_id = resource.get("id") or payload.get("resourceContainers", {}).get("project", {}).get("id")
 #   rev = resource.get("rev", 1)
    resource_url = resource.get("url", "")

    match = re.search(
    r"/workItems/(\d+)(?:/|$)",
    resource_url,
    re.IGNORECASE
)

    work_item_id = (
        resource.get("workItemId")
        or resource.get("id")
        or (int(match.group(1)) if match else None)
    )

    rev = resource.get("rev", 1)

    if not work_item_id:
        return jsonify({"error": "No work item ID found in webhook payload."}), 400

    # 2. Check for duplicate event (idempotency)
    db = SessionLocal()
    try:
        if event_id:
            existing_event = db.query(WebhookEvent).filter(WebhookEvent.event_id == event_id).first()
            if existing_event:
                logger.info(f"Duplicate webhook event ID {event_id} received. Skipping.")
                return jsonify({"status": "DUPLICATE_SKIPPED", "message": "Event already processed."}), 200

        # Save event audit log
        event_record = WebhookEvent(
            event_id=event_id,
            work_item_id=int(work_item_id),
            event_type=event_type,
            status="RECEIVED",
            payload_json=json.dumps(payload),
        )
        db.add(event_record)
        db.commit()
    except Exception as e:
        db.rollback()
        logger.warning(f"Failed to record webhook event in database: {e}")
    finally:
        db.close()

    # 3. Analyze Column Transitions
    fields = resource.get("fields", {})
    logger.info(
    "BOARD DEBUG | Resource ID=%s | Revision=%s | "
    "BoardColumn=%s | State=%s | Resource URL=%s",
    resource.get("id"),
    resource.get("rev"),
    fields.get("System.BoardColumn"),
    fields.get("System.State"),
    resource.get("url")
)
    board_column_change = fields.get("System.BoardColumn", {})
    new_column = None
    if isinstance(board_column_change, dict):
        new_column = board_column_change.get("newValue")
    elif isinstance(board_column_change, str):
        new_column = board_column_change

    # Workflows intentionally use Kanban movement only; System.State is not a trigger.

    target_trigger = None
    if new_column:
        if new_column.lower() == settings.ADO_COLUMN_CODE_REVIEW.lower():
            target_trigger = settings.ADO_COLUMN_CODE_REVIEW
        elif new_column.lower() == settings.ADO_COLUMN_QA.lower():
            target_trigger = settings.ADO_COLUMN_QA
        elif new_column.lower() == settings.ADO_COLUMN_QA_DONE.lower():
            target_trigger = settings.ADO_COLUMN_QA_DONE

    if not target_trigger:
        logger.info(
            f"Webhook update for Work Item #{work_item_id} did not transition into Code Review or QA Done. Current column/state: '{new_column}'"
        )
        return (
            jsonify(
                {
                    "status": "IGNORED",
                    "work_item_id": work_item_id,
                    "message": f"Transition '{new_column}' is not an automated trigger.",
                }
            ),
            200,
        )

    # 4. Enqueue background execution (HTTP 202 Accepted)
    executor.submit(_async_process_event, int(work_item_id), target_trigger, int(rev))

    return (
        jsonify(
            {
                "status": "ACCEPTED",
                "work_item_id": work_item_id,
                "target_trigger": target_trigger,
                "revision": rev,
                "message": f"Enqueued autonomous workflow for {target_trigger}.",
            }
        ),
        202,
    )

