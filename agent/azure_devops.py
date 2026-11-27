# -*- coding: utf-8 -*-
"""
Azure DevOps Legacy Facade.
Re-exports modular components from agent.azure_devops for backward compatibility.
"""

from agent.azure_devops.client import AzureDevOpsClient, ipv4_getaddrinfo
from agent.azure_devops.work_items import get_user_story, get_work_item
from agent.azure_devops.test_cases import create_test_case, link_test_case_to_story

__all__ = [
    "AzureDevOpsClient",
    "ipv4_getaddrinfo",
    "get_user_story",
    "get_work_item",
    "create_test_case",
    "link_test_case_to_story",
]
