# -*- coding: utf-8 -*-
"""
Work Item Operations for Azure DevOps.
Handles fetching User Stories, parsing Acceptance Criteria, and querying linked items.
"""

import logging
from typing import Dict, Any, List, Optional
from agent.azure_devops.client import AzureDevOpsClient

logger = logging.getLogger(__name__)


def get_work_item(work_item_id: int, client: Optional[AzureDevOpsClient] = None) -> Dict[str, Any]:
    """Retrieve raw work item with all fields and relations."""
    client = client or AzureDevOpsClient()
    endpoint = f"wit/workitems/{work_item_id}?$expand=all&api-version=7.1"
    response = client.request("GET", endpoint)
    return response.json()


def get_user_story(work_item_id: int, client: Optional[AzureDevOpsClient] = None) -> Dict[str, Any]:
    """
    Retrieve and parse a User Story work item from Azure DevOps.
    Extracts title, description, acceptance criteria, board columns, state, and relations.
    """
    data = get_work_item(work_item_id, client=client)
    fields = data.get("fields", {})

    # Detect board column across various standard and process-custom fields
    board_column = (
        fields.get("System.BoardColumn")
        or fields.get("WEF_6D32A752002741549A1F268800BBE25E_Kanban.Column")
        or fields.get("System.State")
    )
    board_column_done = fields.get("System.BoardColumnDone", False)

    # Extract linked items
    relations = data.get("relations", [])
    linked_case_ids = []
    for rel in relations:
        rel_type = rel.get("rel", "")
        url = rel.get("url", "")
        if "TestedBy" in rel_type or "Hierarchy" in rel_type or "Dependency" in rel_type:
            # url format: https://dev.azure.com/.../_apis/wit/workItems/{id}
            if "/" in url:
                try:
                    wid = int(url.split("/")[-1])
                    linked_case_ids.append(wid)
                except ValueError:
                    pass

    return {
        "id": data.get("id"),
        "rev": data.get("rev"),
        "title": fields.get("System.Title", ""),
        "work_item_type": fields.get("System.WorkItemType", "User Story"),
        "state": fields.get("System.State", ""),
        "board_column": board_column,
        "board_column_done": board_column_done,
        "description": fields.get("System.Description", ""),
        "acceptance_criteria": fields.get("Microsoft.VSTS.Common.AcceptanceCriteria", ""),
        "area_path": fields.get("System.AreaPath", ""),
        "iteration_path": fields.get("System.IterationPath", ""),
        "linked_case_ids": linked_case_ids,
        "raw_fields": fields,
    }


def get_test_case_details(test_case_id: int, client: Optional[AzureDevOpsClient] = None) -> Dict[str, Any]:
    """Retrieve a Test Case work item and parse its steps."""
    data = get_work_item(test_case_id, client=client)
    fields = data.get("fields", {})
    return {
        "id": data.get("id"),
        "rev": data.get("rev"),
        "title": fields.get("System.Title", ""),
        "work_item_type": fields.get("System.WorkItemType", ""),
        "state": fields.get("System.State", ""),
        "priority": str(fields.get("Microsoft.VSTS.Common.Priority", "2")),
        "steps_xml": fields.get("Microsoft.VSTS.TCM.Steps", ""),
        "description": fields.get("System.Description", ""),
        "created_by": fields.get("System.CreatedBy", {}).get("displayName", ""),
    }


def get_linked_test_cases_for_story(
    story_id: int, client: Optional[AzureDevOpsClient] = None
) -> List[Dict[str, Any]]:
    """Retrieve all Test Cases linked to a User Story."""
    story = get_user_story(story_id, client=client)
    test_cases = []
    for wid in story.get("linked_case_ids", []):
        try:
            case = get_test_case_details(wid, client=client)
            if case.get("work_item_type") == "Test Case":
                test_cases.append(case)
        except Exception as e:
            logger.warning(f"Failed to fetch linked work item {wid}: {e}")
    return test_cases

