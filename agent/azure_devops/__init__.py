# -*- coding: utf-8 -*-
"""Azure DevOps Integration Package."""

from agent.azure_devops.client import AzureDevOpsClient
from agent.azure_devops.work_items import (
    get_user_story,
    get_work_item,
    get_test_case_details,
    get_linked_test_cases_for_story,
)
from agent.azure_devops.test_cases import (
    format_steps_to_xml,
    parse_xml_to_steps,
    create_test_case,
    link_test_case_to_story,
)
from agent.azure_devops.bugs import create_bug, failure_fingerprint

__all__ = [
    "AzureDevOpsClient",
    "get_user_story",
    "get_work_item",
    "get_test_case_details",
    "get_linked_test_cases_for_story",
    "format_steps_to_xml",
    "parse_xml_to_steps",
    "create_test_case",
    "link_test_case_to_story",
    "create_bug",
    "failure_fingerprint",
]

