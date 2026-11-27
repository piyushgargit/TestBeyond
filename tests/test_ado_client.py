# -*- coding: utf-8 -*-
"""Unit tests for Azure DevOps Client & XML step operations."""

import unittest
from unittest.mock import patch, MagicMock

from agent.azure_devops.client import AzureDevOpsClient
from agent.azure_devops.test_cases import format_steps_to_xml, parse_xml_to_steps, build_rich_description


class TestAzureDevOpsClient(unittest.TestCase):
    def test_client_initialization_and_auth_header(self):
        client = AzureDevOpsClient(org="testorg", project="testproj", pat="testpat123")
        self.assertEqual(client.org, "testorg")
        self.assertEqual(client.project, "testproj")
        self.assertTrue(client._auth_header.startswith("Basic "))

    def test_missing_env_variables_raise_value_error(self):
        with self.assertRaises(ValueError):
            AzureDevOpsClient(org="", project="testproj", pat="testpat")

    def test_build_rich_description(self):
        desc = "Verify product filter functionality"
        pre = ["User is logged in", "Product catalog is populated"]
        data = [{"name": "Category", "value": "Electronics", "type": "Required"}]
        assump = ["Category exists in database"]
        html_out = build_rich_description(
            description=desc,
            preconditions=pre,
            test_data=data,
            assumptions=assump,
            source="Acceptance Criteria #1"
        )
        self.assertIn("Objective:", html_out)
        self.assertIn("Preconditions:", html_out)
        self.assertIn("User is logged in", html_out)
        self.assertIn("Test Data:", html_out)
        self.assertIn("Electronics", html_out)
        self.assertIn("Assumptions:", html_out)
        self.assertIn("Category exists in database", html_out)
        self.assertIn("Traceability Source:", html_out)

    def test_format_steps_to_xml(self):
        steps = [
            {"action": "Navigate to login", "expected_result": "Login screen is visible"},
            {"action": "Enter <VALID_USER> and click Submit", "expected_result": "Dashboard is displayed"},
        ]
        xml_output = format_steps_to_xml(steps)
        self.assertIn("<steps id=\"0\" last=\"2\">", xml_output)
        self.assertIn("Navigate to login", xml_output)
        self.assertIn("&lt;VALID_USER&gt;", xml_output)

    def test_parse_xml_to_steps(self):
        xml_input = (
            '<steps id="0" last="2">'
            '<step id="1" type="ValidateStep">'
            '<parameterizedString isformatted="true">Navigate to login</parameterizedString>'
            '<parameterizedString isformatted="true">Login screen is visible</parameterizedString>'
            '<description/></step>'
            '<step id="2" type="ValidateStep">'
            '<parameterizedString isformatted="true">Enter &lt;VALID_USER&gt; and click Submit</parameterizedString>'
            '<parameterizedString isformatted="true">Dashboard is displayed</parameterizedString>'
            '<description/></step></steps>'
        )
        parsed = parse_xml_to_steps(xml_input)
        self.assertEqual(len(parsed), 2)
        self.assertEqual(parsed[0]["action"], "Navigate to login")
        self.assertEqual(parsed[1]["action"], "Enter <VALID_USER> and click Submit")
        self.assertEqual(parsed[1]["expected_result"], "Dashboard is displayed")


if __name__ == "__main__":
    unittest.main()

