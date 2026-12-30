"""Test case generation logic using Groq LLM."""

from __future__ import annotations

import re
from typing import Any

from groq_client import GroqClient, GroqError
from jira_client import JiraStory

FIELDS = [
    "Test Case ID",
    "JIRA Story ID",
    "Test Scenario",
    "Test Case Description",
    "Preconditions",
    "Test Data",
    "Test Steps",
    "Expected Result",
    "Test Type",
]

FIELD_MAP = {
    "Test Case ID": ("test_case_id", "id", "tc_id", "testcase_id", "test_id"),
    "JIRA Story ID": ("jira_story_id", "jira_id", "story_id", "issue_key", "jira_key"),
    "Test Scenario": ("test_scenario", "scenario", "title"),
    "Test Case Description": ("test_case_description", "description"),
    "Preconditions": ("preconditions", "precondition"),
    "Test Data": ("test_data", "data"),
    "Test Steps": ("test_steps", "steps"),
    "Expected Result": ("expected_result", "expected"),
    "Test Type": ("test_type", "type"),
}

SYSTEM_PROMPT = """You are an expert QA engineer and test analyst.
You generate comprehensive functional test cases from JIRA stories.
Return ONLY valid JSON with the following structure:
{
  "test_cases": [
    {
      "Test Case ID": "TC-001",
      "JIRA Story ID": "PROJ-1234",
      "Test Scenario": "...",
      "Test Case Description": "...",
      "Preconditions": "...",
      "Test Data": "...",
      "Test Steps": "1. ...\\n2. ...",
      "Expected Result": "...",
      "Test Type": "Positive | Negative | Boundary | End-to-End"
    }
  ]
}
Rules:
- Derive every test case strictly from the provided JIRA story details.
- Do not invent requirements that are not supported by the story. If information is missing, make reasonable assumptions and mention them in the relevant field or description.
- Avoid duplicate test cases.
- Cover positive, negative, boundary-value, field validation, business rule validation, and end-to-end scenarios wherever applicable.
- Use simple, professional language understandable by both business users and QA testers.
- Test Case IDs must be unique and sequential starting at TC-001.
- Provide at least 8 test cases when the story contains enough detail."""


def build_prompt(story: JiraStory) -> str:
    story_text = story.to_prompt_text()
    missing = []
    if not story.description:
        missing.append("description")
    if not story.acceptance_criteria:
        missing.append("acceptance criteria")
    if not story.business_requirements:
        missing.append("business requirements")

    note = ""
    if missing:
        note = (
            "\n\nImportant: The JIRA story does not include the following: "
            + ", ".join(missing)
            + ". Clearly identify any assumptions you make in the corresponding test case fields, "
            "and do not fabricate requirements."
        )

    return (
        "Generate functional test cases for the following JIRA story.\n\n"
        f"{story_text}{note}\n\n"
        "Return the result as a JSON object with a 'test_cases' array. "
        "Each object must contain the keys: Test Case ID, JIRA Story ID, Test Scenario, "
        "Test Case Description, Preconditions, Test Data, Test Steps, Expected Result, Test Type."
    )


def generate_test_cases(client: GroqClient, story: JiraStory) -> list[dict[str, str]]:
    response = client.chat_json(SYSTEM_PROMPT, build_prompt(story))
    raw_cases = response.get("test_cases") if isinstance(response, dict) else None
    if not isinstance(raw_cases, list) or not raw_cases:
        raise GroqError("Groq did not return any test cases. Please try again.")

    cases: list[dict[str, str]] = []
    seen_signatures: set[str] = set()

    for index, raw in enumerate(raw_cases, start=1):
        if not isinstance(raw, dict):
            continue
        normalized = _normalize_case(raw, story.issue_key, index)
        signature = re.sub(r"\s+", " ", f"{normalized['Test Scenario']}|{normalized['Test Steps']}".lower())
        if signature in seen_signatures:
            continue
        seen_signatures.add(signature)
        normalized["Test Case ID"] = f"TC-{len(cases) + 1:03d}"
        cases.append(normalized)

    if not cases:
        raise GroqError("Groq did not return any usable test cases. Please try again.")
    return cases


def _normalize_case(raw: dict[str, Any], issue_key: str, index: int) -> dict[str, str]:
    result = {}
    lower_map = {re.sub(r"[\s\-]+", "_", str(k).strip().lower()): v for k, v in raw.items()}
    for field in FIELDS:
        value = ""
        for candidate in FIELD_MAP[field]:
            if candidate in lower_map:
                value = _stringify(lower_map[candidate])
                break
        if not value and field == "Test Case ID":
            value = f"TC-{index:03d}"
        if field == "JIRA Story ID" and not value:
            value = issue_key
        result[field] = value
    return result


def _stringify(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, list):
        if all(not isinstance(item, (dict, list)) for item in value):
            return "\n".join(f"{i}. {str(item).strip()}" for i, item in enumerate(value, start=1))
        return "\n".join(_stringify(item) for item in value)
    if isinstance(value, dict):
        return "; ".join(f"{k}: {_stringify(v)}" for k, v in value.items())
    return str(value).strip()
