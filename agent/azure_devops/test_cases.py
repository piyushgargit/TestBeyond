# -*- coding: utf-8 -*-
"""
Test Case Management for Azure DevOps.
Handles creating Test Case work items with XML steps, rich descriptions,
preconditions, test data, and linking them to User Stories.
"""

import html
import logging
import re
import xml.etree.ElementTree as ET
from typing import Dict, Any, List, Optional
from agent.azure_devops.client import AzureDevOpsClient

logger = logging.getLogger(__name__)


def format_steps_to_xml(steps: List[Dict[str, str]]) -> str:
    """
    Format a list of test steps into Azure DevOps XML format for Microsoft.VSTS.TCM.Steps.
    Each step must contain 'action' and 'expected_result'.
    """
    if not steps:
        return '<steps id="0" last="0"></steps>'

    root = ET.Element("steps", id="0", last=str(len(steps)))
    for idx, s in enumerate(steps, start=1):
        step_elem = ET.SubElement(root, "step", id=str(idx), type="ValidateStep")

        # Action parameterizedString
        action_str = s.get("action", "")
        act_elem = ET.SubElement(step_elem, "parameterizedString", isformatted="true")
        act_elem.text = action_str

        # Expected Result parameterizedString
        exp_str = s.get("expected_result", "")
        exp_elem = ET.SubElement(step_elem, "parameterizedString", isformatted="true")
        exp_elem.text = exp_str

        # Description placeholder
        ET.SubElement(step_elem, "description")

    xml_bytes = ET.tostring(root, encoding="utf-8")
    return xml_bytes.decode("utf-8")


def _strip_html_markup(text: str) -> str:
    """Strip basic HTML tags like <p>, <b>, <br> while preserving placeholders like <VALID_USER>."""
    if not text:
        return ""
    cleaned = re.sub(r"</?(?:p|div|span|b|strong|i|em|br|ul|ol|li)\b[^>]*>", " ", text, flags=re.IGNORECASE)
    return " ".join(cleaned.split())


def parse_xml_to_steps(xml_str: str) -> List[Dict[str, str]]:
    """
    Parse an Azure DevOps Microsoft.VSTS.TCM.Steps XML string into a structured list.
    """
    if not xml_str or not xml_str.strip():
        return []

    steps = []
    try:
        root = ET.fromstring(xml_str.strip())
        for idx, step in enumerate(root.findall("step"), start=1):
            param_strings = step.findall("parameterizedString")
            action = ""
            expected = ""
            if len(param_strings) >= 1:
                action = _strip_html_markup("".join(param_strings[0].itertext()))
            if len(param_strings) >= 2:
                expected = _strip_html_markup("".join(param_strings[1].itertext()))

            if action or expected:
                steps.append({
                    "step_number": idx,
                    "action": action,
                    "expected_result": expected,
                })
        return steps
    except Exception as e:
        logger.warning(f"Failed to parse XML test steps with ElementTree: {e}. Falling back to regex.")

    matches = re.findall(
        r"<parameterizedString[^>]*>(.*?)</parameterizedString>", xml_str, re.DOTALL
    )
    for i in range(0, len(matches), 2):
        act = _strip_html_markup(matches[i])
        exp = _strip_html_markup(matches[i + 1]) if i + 1 < len(matches) else ""
        if act or exp:
            steps.append({
                "step_number": (i // 2) + 1,
                "action": html.unescape(act),
                "expected_result": html.unescape(exp),
            })

    return steps


def build_rich_description(
    description: str = "",
    preconditions: Optional[List[str]] = None,
    test_data: Optional[List[Any]] = None,
    assumptions: Optional[List[str]] = None,
    source: str = "Explicit Requirement",
) -> str:
    """
    Construct a formatted HTML description block for Azure DevOps System.Description.
    Renders Preconditions, Test Data, and Assumptions clearly in the Test Case work item.
    """
    parts = []

    if description:
        parts.append(f"<div><strong>Objective:</strong><br/>{html.escape(description)}</div>")

    if preconditions:
        pre_items = "".join([f"<li>{html.escape(str(p))}</li>" for p in preconditions])
        parts.append(f"<div style='margin-top: 10px;'><strong>Preconditions:</strong><ul>{pre_items}</ul></div>")

    if test_data:
        data_rows = []
        for item in test_data:
            if isinstance(item, dict):
                d_name = html.escape(str(item.get("name", "")))
                d_val = html.escape(str(item.get("value", "")))
                d_type = html.escape(str(item.get("type", "Required")))
                data_rows.append(f"<tr><td style='border: 1px solid #ccc; padding: 4px 8px;'>{d_name}</td><td style='border: 1px solid #ccc; padding: 4px 8px;'><code>{d_val}</code></td><td style='border: 1px solid #ccc; padding: 4px 8px;'>{d_type}</td></tr>")
            else:
                data_rows.append(f"<tr><td colspan='3' style='border: 1px solid #ccc; padding: 4px 8px;'>{html.escape(str(item))}</td></tr>")

        table_html = (
            "<div style='margin-top: 10px;'><strong>Test Data:</strong>"
            "<table style='border-collapse: collapse; width: 100%; margin-top: 4px; font-size: 12px;'>"
            "<thead><tr style='background-color: #f2f2f2;'><th style='border: 1px solid #ccc; padding: 4px 8px; text-align: left;'>Parameter</th><th style='border: 1px solid #ccc; padding: 4px 8px; text-align: left;'>Sample Value</th><th style='border: 1px solid #ccc; padding: 4px 8px; text-align: left;'>Type</th></tr></thead>"
            f"<tbody>{''.join(data_rows)}</tbody>"
            "</table></div>"
        )
        parts.append(table_html)

    if assumptions:
        assump_items = "".join([f"<li>{html.escape(str(a))}</li>" for a in assumptions])
        parts.append(f"<div style='margin-top: 10px;'><strong>Assumptions:</strong><ul>{assump_items}</ul></div>")

    if source:
        parts.append(f"<div style='margin-top: 10px; font-size: 11px; color: #666;'><strong>Traceability Source:</strong> {html.escape(source)}</div>")

    return "".join(parts)


def create_test_case(
    title: str,
    steps: List[Dict[str, str]],
    priority: str = "2",
    source: str = "Explicit Requirement",
    assumptions: Optional[List[str]] = None,
    preconditions: Optional[List[str]] = None,
    test_data: Optional[List[Any]] = None,
    description: str = "",
    area_path: Optional[str] = None,
    iteration_path: Optional[str] = None,
    client: Optional[AzureDevOpsClient] = None,
    *, human_authorization: bool = False,
) -> int:
    """
    Create a native Test Case work item in Azure DevOps.
    Preserves and formats preconditions, test data, and detailed steps.
    Returns the newly created Work Item ID.
    """
    if human_authorization is not True:
        raise PermissionError('Creating an Azure DevOps test case requires explicit human authorization.')
    client = client or AzureDevOpsClient()
    endpoint = "wit/workitems/$Test%20Case?api-version=7.1"

    xml_steps = format_steps_to_xml(steps)
    full_description = build_rich_description(
        description=description,
        preconditions=preconditions,
        test_data=test_data,
        assumptions=assumptions,
        source=source,
    )

    patch_doc = [
        {"op": "add", "path": "/fields/System.Title", "value": title},
        {"op": "add", "path": "/fields/Microsoft.VSTS.TCM.Steps", "value": xml_steps},
        {
            "op": "add",
            "path": "/fields/Microsoft.VSTS.Common.Priority",
            "value": int(priority) if str(priority).isdigit() else 2,
        },
        {"op": "add", "path": "/fields/System.Description", "value": full_description},
        {"op": "add", "path": "/fields/System.Tags", "value": "QA_AGENT; AutomatedGen"},
    ]

    if area_path:
        patch_doc.append({"op": "add", "path": "/fields/System.AreaPath", "value": area_path})
    if iteration_path:
        patch_doc.append({"op": "add", "path": "/fields/System.IterationPath", "value": iteration_path})

    response = client.request(
        method="POST",
        endpoint=endpoint,
        json_data=patch_doc,
        content_type="application/json-patch+json",
    )
    result = response.json()
    created_id = result["id"]
    logger.info(f"Created Test Case ID {created_id}: {title} (with {len(steps)} granular steps)")
    return created_id


def link_test_case_to_story(
    story_id: int,
    test_case_id: int,
    client: Optional[AzureDevOpsClient] = None,
    *, human_authorization: bool = False,
) -> bool:
    """
    Link a Test Case to a User Story using the TestedBy relationship.
    """
    if human_authorization is not True:
        raise PermissionError('Changing Azure DevOps test case links requires explicit human authorization.')
    client = client or AzureDevOpsClient()
    endpoint = f"wit/workitems/{story_id}?api-version=7.1"

    test_case_url = f"{client.base_url}/wit/workItems/{test_case_id}"

    patch_doc = [
        {
            "op": "add",
            "path": "/relations/-",
            "value": {
                "rel": "Microsoft.VSTS.Common.TestedBy-Forward",
                "url": test_case_url,
                "attributes": {
                    "comment": "Generated and linked automatically by QA_AGENT",
                },
            },
        }
    ]

    try:
        client.request(
            method="PATCH",
            endpoint=endpoint,
            json_data=patch_doc,
            content_type="application/json-patch+json",
        )
        logger.info(f"Linked Story #{story_id} -(TestedBy)-> Test Case #{test_case_id}")
        return True
    except Exception as e:
        logger.error(f"Failed to link Test Case #{test_case_id} to Story #{story_id}: {e}")
        raise
