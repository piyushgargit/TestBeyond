# -*- coding: utf-8 -*-
"""
AI Test Case Generation Engine.
Grounded in Azure DevOps User Stories and Acceptance Criteria using OpenAI Structured Outputs.
Generates granular, independently executable test steps with comprehensive preconditions and test data.
"""

import json
import logging
from typing import Dict, Any, List, Optional
try:
    from openai import OpenAI
except ImportError:
    OpenAI = None

from agent.config import settings

logger = logging.getLogger(__name__)

# Strict JSON Schema for OpenAI Structured Outputs
TEST_CASE_GENERATION_SCHEMA = {
    "type": "object",
    "properties": {
        "analysis_summary": {
            "type": "string",
            "description": "High-level QA analysis summary of functional rules, edge cases, scope, and preconditions.",
        },
        "test_cases": {
            "type": "array",
            "description": "List of comprehensive, requirement-grounded test cases with granular step-level detail.",
            "items": {
                "type": "object",
                "properties": {
                    "id": {"type": "string", "description": "Unique identifier, e.g. TC-001"},
                    "title": {
                        "type": "string",
                        "description": "Concise, meaningful, scenario-specific title avoiding generic names.",
                    },
                    "description": {
                        "type": "string",
                        "description": "Clear scenario objective explaining what is being verified and why.",
                    },
                    "type": {
                        "type": "string",
                        "description": "Positive, Negative, Boundary, Validation, BusinessRule, or EdgeCase",
                    },
                    "priority": {
                        "type": "string",
                        "description": "1 (Critical), 2 (High/Medium), 3 (Low)",
                    },
                    "source": {
                        "type": "string",
                        "description": "Explicit Acceptance Criteria or Inferred Assumption",
                    },
                    "assumptions": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Explicit assumptions made for this test case, if any.",
                    },
                    "preconditions": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Prerequisite state, user role, permissions, and account configuration required before execution.",
                    },
                    "test_data": {
                        "type": "array",
                        "description": "Specific, realistic test data items required for this test case.",
                        "items": {
                            "type": "object",
                            "properties": {
                                "name": {
                                    "type": "string",
                                    "description": "Field or parameter name, e.g. Email Address, Password, Quantity",
                                },
                                "value": {
                                    "type": "string",
                                    "description": "Realistic sample value, e.g. sarah.connor@testcorp.com, SecureP@ss123, 5",
                                },
                                "type": {
                                    "type": "string",
                                    "description": "Required or Optional",
                                },
                            },
                            "required": ["name", "value", "type"],
                            "additionalProperties": False,
                        },
                    },
                    "steps": {
                        "type": "array",
                        "description": "Granular, chronological actions with paired observable expected results.",
                        "items": {
                            "type": "object",
                            "properties": {
                                "step_number": {
                                    "type": "integer",
                                    "description": "Sequential step index starting from 1.",
                                },
                                "action": {
                                    "type": "string",
                                    "description": "Single specific action identifying page/screen, control/field, and input value. Never combine multiple unrelated actions.",
                                },
                                "expected_result": {
                                    "type": "string",
                                    "description": "Specific observable application behaviour, validation message, navigation, status update, or visual confirmation.",
                                },
                            },
                            "required": ["step_number", "action", "expected_result"],
                            "additionalProperties": False,
                        },
                    },
                    "expected_results": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Overall expected outcome summary for this test case.",
                    },
                },
                "required": [
                    "id",
                    "title",
                    "description",
                    "type",
                    "priority",
                    "source",
                    "assumptions",
                    "preconditions",
                    "test_data",
                    "steps",
                    "expected_results",
                ],
                "additionalProperties": False,
            },
        },
    },
    "required": ["analysis_summary", "test_cases"],
    "additionalProperties": False,
}

QA_SYSTEM_PROMPT = """You are a Principal QA Automation Architect and Requirements Engineering Specialist.

Your mission is to analyze an Azure DevOps User Story and its Acceptance Criteria to generate comprehensive, highly detailed, production-grade test cases suitable for immediate manual execution by any QA tester or automation engineer.

CRITICAL QUALITY STANDARDS:

1. ATOMIC, HIGH-GRANULARITY TEST STEPS:
   - Break actions down into sequential, single-action steps.
   - Clearly identify the page, screen, modal, field, button, link, or table column.
   - Specify the exact input value or selection required in the step.
   - Do NOT combine multiple unrelated actions into one step (e.g. do not say "Enter email, password, and click submit").
   - NEVER use vague phrases like "Enter details", "Verify functionality", "Check result", or "Submit form".
   - Every single action step MUST have a corresponding specific, observable expected result.

   CONTRAST EXAMPLE:
   [WEAK STEPS - UNACCEPTABLE]:
   Step 1: Open the application. -> App opens.
   Step 2: Enter login details. -> Details accepted.
   Step 3: Click Login. -> Logged in.
   Step 4: Verify successful login. -> Dashboard displayed.

   [IMPROVED STEPS - REQUIRED]:
   Step 1: Navigate to the application's login URL. -> The login page loads successfully and displays the email field, password field, and Login button.
   Step 2: Enter a registered user's email address in the Email field (e.g. sarah.connor@testcorp.com). -> The email field accepts the supplied value without formatting errors.
   Step 3: Enter the valid password in the Password field (e.g. SecureP@ss123!). -> The password field accepts the input and masks the characters with bullet points.
   Step 4: Click the Login button. -> The application processes the login request, displays a brief loading spinner, and disables the Login button to prevent duplicate submissions.
   Step 5: Observe the resulting page after authentication. -> The user is redirected to the main dashboard URL (/dashboard) and the user profile greeting displays 'Welcome, Sarah Connor'.

2. PRECONDITIONS:
   - Explicitly define the initial application state (e.g. "User is logged in as a Standard Customer", "Shopping cart is empty", "Target item SKU-9012 is in stock with inventory > 10").
   - Specify required user roles, permissions, active feature flags, and environment prerequisites.

3. REALISTIC TEST DATA:
   - Provide concrete, realistic sample values for every test case.
   - Identify each item with name, sample value, and whether it is 'Required' or 'Optional'.
   - Ground data in the context of the story. Do not invent arbitrary business logic not implied by the requirement.

4. EXPECTED RESULTS:
   - Must describe observable application behaviour: UI updates, validation badges, error text, modal closure, navigation, status changes, or data persistence.
   - Must be independently verifiable by a tester without guessing.

5. SCENARIO COVERAGE:
   - Positive / Happy-path scenarios
   - Negative / Error handling scenarios
   - Boundary-value and format validation scenarios
   - Business rules explicitly mentioned in the story
   - Relevant edge cases and alternate user journeys
   - Do NOT reduce the number of scenarios to produce detail; maintain comprehensive coverage!

6. TRACEABILITY & INTEGRITY:
   - Ground all scenarios strictly in the User Story and Acceptance Criteria.
   - Do NOT invent unstated features. If Acceptance Criteria is missing or incomplete, explicitly document assumptions.
"""


def _resolve_default_llm_config():
    """Return the persisted default LLMConfiguration row if available, without switching providers."""
    try:
        from agent.database import SessionLocal, LLMConfiguration
        db = SessionLocal()
        try:
            return db.query(LLMConfiguration).filter_by(is_default=1).first()
        finally:
            db.close()
    except Exception:
        return None


def _generate_with_configured_provider(config, story_id: Any, user_prompt: str) -> Dict[str, Any]:
    """Invoke the explicitly configured default LLM provider with strict no-silent-switch guarantees."""
    from cryptography.fernet import Fernet
    from agent.services.llm_provider import LLMProvider, LLMProviderError

    api_key = ""
    if config.encrypted_api_key:
        if not settings.QA_AGENT_ENCRYPTION_KEY:
            raise LLMProviderError("QA_AGENT_ENCRYPTION_KEY is required to decrypt stored provider credentials.")
        api_key = Fernet(settings.QA_AGENT_ENCRYPTION_KEY.encode()).decrypt(config.encrypted_api_key.encode()).decode()
    elif config.provider == "openai":
        api_key = settings.OPENAI_API_KEY
    if config.provider in {"openai", "custom_openai"} and not api_key:
        raise LLMProviderError(f"API key is not configured for provider '{config.provider}'.")

    provider = LLMProvider(
        config.provider,
        config.model,
        api_key,
        config.base_url,
        min(300, max(1, int(config.timeout_seconds or 60))),
        config.deployment,
        config.api_version,
    )
    try:
        temperature = float(config.temperature) if config.temperature is not None else 0.2
    except (TypeError, ValueError):
        temperature = 0.2
    max_tokens = min(16000, max(256, int(config.max_tokens or 2000)))
    schema_hint = (
        "\nReturn ONLY valid JSON matching the schema with top-level keys "
        '"analysis_summary" (string) and "test_cases" (array of test case objects).'
    )
    response_format = None
    if config.provider == "openai":
        response_format = {
            "type": "json_schema",
            "json_schema": {
                "name": "azure_devops_qa_test_cases",
                "strict": True,
                "schema": TEST_CASE_GENERATION_SCHEMA,
            },
        }
    raw = provider.generate(
        user_prompt + schema_hint,
        temperature=temperature,
        max_tokens=max_tokens,
        system_prompt=QA_SYSTEM_PROMPT,
        response_format=response_format,
        json_mode=True,
    )
    parsed = json.loads(raw)
    if not isinstance(parsed, dict) or not isinstance(parsed.get("test_cases"), list):
        raise LLMProviderError(f"Provider '{config.provider}' returned invalid test-case JSON structure.")
    parsed["provider_used"] = f"{config.provider}:{config.model}"
    return parsed


def generate_story_test_cases(story_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Generate structured test cases from Azure DevOps User Story data using the configured LLM.
    Never silently switches to another provider; uses deterministic baseline fallback on unavailability.
    """
    story_id = story_data.get("id", "Unknown")
    title = story_data.get("title", "")
    description = story_data.get("description", "")
    acceptance_criteria = story_data.get("acceptance_criteria", "")

    user_prompt = f"""Analyze the following Azure DevOps User Story and generate comprehensive, highly detailed test cases with step-level granularity:

Work Item ID: #{story_id}
Title: {title}

Description:
{description if description else "[No description provided]"}

Acceptance Criteria:
{acceptance_criteria if acceptance_criteria else "[No acceptance criteria specified]"}

IMPORTANT: Ensure every test step is atomic, identifies specific controls/elements and inputs, and provides verifiable expected results. Provide concrete Preconditions and realistic Test Data for each test case.
"""

    configured = _resolve_default_llm_config()
    if configured is not None:
        try:
            return _generate_with_configured_provider(configured, story_id, user_prompt)
        except Exception as e:
            logger.error(f"Configured LLM provider '{configured.provider}' failed for Story #{story_id}: {e}")
            return _generate_fallback_test_cases(
                story_data,
                error_context=f"{configured.provider}/{configured.model}: {e}",
            )

    if OpenAI is None or not settings.OPENAI_API_KEY:
        logger.warning("OpenAI package or OPENAI_API_KEY is not available. Generating baseline deterministic test cases.")
        return _generate_fallback_test_cases(story_data)

    try:
        client = OpenAI(api_key=settings.OPENAI_API_KEY)
        response = client.responses.create(
            model=settings.OPENAI_MODEL,
            instructions=QA_SYSTEM_PROMPT,
            input=user_prompt,
            text={
                "format": {
                    "type": "json_schema",
                    "name": "azure_devops_qa_test_cases",
                    "strict": True,
                    "schema": TEST_CASE_GENERATION_SCHEMA,
                }
            },
        )
        output_json = json.loads(response.output_text)
        output_json["provider_used"] = f"openai:{settings.OPENAI_MODEL}"
        return output_json
    except Exception as e:
        logger.error(f"OpenAI test generation failed for Story #{story_id}: {e}")
        return _generate_fallback_test_cases(story_data, error_context=str(e))


def _generate_fallback_test_cases(story_data: Dict[str, Any], error_context: Optional[str] = None) -> Dict[str, Any]:
    """Generate high-quality, granular baseline test cases when LLM is unavailable or offline."""
    story_id = story_data.get("id", "0")
    title = story_data.get("title", "User Story")
    ac = story_data.get("acceptance_criteria", "")

    summary = f"Granular, grounded test suite generated for Story #{story_id}: {title}."
    if error_context:
        summary += f" (Note: Generated via baseline fallback due to API status: {error_context})"

    test_cases = [
        {
            "id": f"TC-{story_id}-001",
            "title": f"Verify successful positive execution of {title}",
            "description": f"Validate that an authorized user can successfully execute the primary workflow for '{title}' with valid inputs.",
            "type": "Positive",
            "priority": "1",
            "source": "Explicit Acceptance Criteria",
            "assumptions": [
                "Target environment is online and seeded with valid test data.",
                "User account has active privileges for this feature.",
            ],
            "preconditions": [
                "Application is accessible at the base environment URL.",
                "User is authenticated with a valid registered account (Role: Standard User).",
                "User is navigated to the main dashboard.",
            ],
            "test_data": [
                {"name": "User Account", "value": "qa.tester@company.com", "type": "Required"},
                {"name": "Feature Input Parameter", "value": "Standard_Valid_Value_100", "type": "Required"},
                {"name": "Optional Notes", "value": "Automated regression verification", "type": "Optional"},
            ],
            "steps": [
                {
                    "step_number": 1,
                    "action": f"Navigate to the main module screen corresponding to '{title}'.",
                    "expected_result": "The screen loads completely, displaying the primary header, input forms, and action controls without UI artifacts.",
                },
                {
                    "step_number": 2,
                    "action": "Locate the primary input field and enter the required valid test data ('Standard_Valid_Value_100').",
                    "expected_result": "The input field accepts the value and displays it clearly without inline validation warnings.",
                },
                {
                    "step_number": 3,
                    "action": "Select any applicable options or dropdown selections as specified in the acceptance criteria.",
                    "expected_result": "The selection updates immediately and reflects the chosen option in the active view.",
                },
                {
                    "step_number": 4,
                    "action": "Click the primary confirmation button (e.g. 'Submit', 'Save', or 'Apply').",
                    "expected_result": "The system processes the request, displays a transient loading indicator, and momentarily disables the button to prevent duplicate clicks.",
                },
                {
                    "step_number": 5,
                    "action": "Observe the resulting page state and system feedback.",
                    "expected_result": "A success notification banner is displayed confirming the operation, and the updated record is visible in the view.",
                },
            ],
            "expected_results": [
                "The feature executes smoothly according to explicit acceptance criteria.",
                "Confirmation message is displayed and data is persisted.",
            ],
        },
        {
            "id": f"TC-{story_id}-002",
            "title": f"Verify field validation and error messaging for {title} with invalid or missing inputs",
            "description": f"Verify that the system properly prevents submission when mandatory fields are omitted or populated with invalid formats in '{title}'.",
            "type": "Negative",
            "priority": "2",
            "source": "Inferred Assumption",
            "assumptions": [
                "System performs client-side and server-side validation on mandatory fields."
            ],
            "preconditions": [
                "User is authenticated and on the input screen for the feature.",
            ],
            "test_data": [
                {"name": "Invalid Form Field", "value": "###$$$INVALID_CHARS", "type": "Required"},
                {"name": "Blank Mandatory Field", "value": "EMPTY_STRING", "type": "Required"},
            ],
            "steps": [
                {
                    "step_number": 1,
                    "action": f"Navigate to the feature screen for '{title}'.",
                    "expected_result": "The form screen is displayed with all input controls visible.",
                },
                {
                    "step_number": 2,
                    "action": "Leave the mandatory input field blank or clear any default values.",
                    "expected_result": "The input field is empty.",
                },
                {
                    "step_number": 3,
                    "action": "Click the primary confirmation or submit button.",
                    "expected_result": "The form submission is prevented, the focus jumps to the invalid field, and an inline error message states that the field is required.",
                },
                {
                    "step_number": 4,
                    "action": "Enter invalid character format '###$$$INVALID_CHARS' into the input field and attempt submission.",
                    "expected_result": "The system rejects the input, highlights the field border in red, and displays a format validation error message.",
                },
                {
                    "step_number": 5,
                    "action": "Verify that no unintended backend records were created or modified.",
                    "expected_result": "The system maintains data integrity; no orphaned or invalid records are saved.",
                },
            ],
            "expected_results": [
                "System rejects invalid submissions cleanly with informative error messages.",
                "No invalid data is persisted.",
            ],
        },
        {
            "id": f"TC-{story_id}-003",
            "title": f"Verify boundary value limits and edge cases for {title}",
            "description": f"Verify that the system correctly enforces maximum and minimum allowable boundaries for '{title}'.",
            "type": "Boundary",
            "priority": "2",
            "source": "Inferred Assumption",
            "assumptions": [
                "System defines finite limits on input lengths, quantities, or numeric thresholds."
            ],
            "preconditions": [
                "User is authenticated and navigated to the feature form.",
            ],
            "test_data": [
                {"name": "Lower Boundary Value", "value": "1", "type": "Required"},
                {"name": "Upper Boundary Limit", "value": "255_CHARACTERS_STRING", "type": "Required"},
                {"name": "Exceeding Limit Value", "value": "256_CHARACTERS_STRING", "type": "Required"},
            ],
            "steps": [
                {
                    "step_number": 1,
                    "action": f"Navigate to the input form for '{title}'.",
                    "expected_result": "Input form is loaded and ready for interaction.",
                },
                {
                    "step_number": 2,
                    "action": "Enter the exact minimum allowable boundary value ('1') into the field and submit.",
                    "expected_result": "The value is accepted successfully at the lower boundary.",
                },
                {
                    "step_number": 3,
                    "action": "Clear the field and enter the exact maximum allowable boundary limit ('255_CHARACTERS_STRING').",
                    "expected_result": "The field accepts the maximum length without truncation or errors.",
                },
                {
                    "step_number": 4,
                    "action": "Attempt to append additional characters exceeding the maximum allowable threshold.",
                    "expected_result": "The input field either prevents additional character entry (hard cap) or displays a validation warning that the character limit has been reached.",
                },
                {
                    "step_number": 5,
                    "action": "Confirm submission at the boundary limit.",
                    "expected_result": "System successfully processes the maximum valid input without UI degradation or backend errors.",
                },
            ],
            "expected_results": [
                "System strictly enforces minimum and maximum boundary thresholds.",
                "User is clearly informed when exceeding allowable parameters.",
            ],
        },
    ]

    return {
        "analysis_summary": summary,
        "test_cases": test_cases,
    }
