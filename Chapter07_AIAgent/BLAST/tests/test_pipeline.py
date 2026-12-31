"""Tests for the Test Plan Creator pipeline (offline — Jira and Groq are mocked)."""
from __future__ import annotations

import copy
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from tools import groq_client  # noqa: E402
from tools.adf import adf_to_markdown  # noqa: E402
from tools.config import (  # noqa: E402
    Settings,
    extract_jira_keys,
    load_settings,
    save_settings,
    validate_jira_url,
)
from tools.normalize_issue import normalize_issue  # noqa: E402
from tools.pipeline import PipelineError, create_test_plan  # noqa: E402
from tools.render_markdown import render_test_plan  # noqa: E402
from tools.test_plan_generator import GenerationError, generate_test_plan  # noqa: E402
from tools.validation import (  # noqa: E402
    validate_jira_issue,
    validate_test_plan,
)

RAW_ISSUE = {
    "id": "10001",
    "key": "ABC-123",
    "fields": {
        "summary": "Add coupon codes to checkout",
        "description": {
            "type": "doc",
            "version": 1,
            "content": [
                {"type": "heading", "attrs": {"level": 2}, "content": [{"type": "text", "text": "Context"}]},
                {
                    "type": "paragraph",
                    "content": [
                        {"type": "text", "text": "Users can "},
                        {"type": "text", "text": "apply coupons", "marks": [{"type": "strong"}]},
                        {"type": "text", "text": " at checkout."},
                    ],
                },
                {
                    "type": "heading",
                    "attrs": {"level": 2},
                    "content": [{"type": "text", "text": "Acceptance Criteria"}],
                },
                {
                    "type": "bulletList",
                    "content": [
                        {
                            "type": "listItem",
                            "content": [
                                {
                                    "type": "paragraph",
                                    "content": [{"type": "text", "text": "Valid coupon reduces the order total"}],
                                }
                            ],
                        },
                        {
                            "type": "listItem",
                            "content": [
                                {
                                    "type": "paragraph",
                                    "content": [{"type": "text", "text": "Expired coupon shows an error"}],
                                }
                            ],
                        },
                    ],
                },
            ],
        },
        "issuetype": {"name": "Story"},
        "status": {"name": "In Progress"},
        "priority": {"name": "High"},
        "labels": ["checkout", "payments"],
        "components": [{"name": "Payments"}],
        "fixVersions": [{"name": "2.4.0"}],
        "versions": [{"name": "2.3.0"}],
        "assignee": {"displayName": "Jane Doe", "emailAddress": "jane@example.com"},
        "reporter": {"displayName": "John Smith", "emailAddress": "john@example.com"},
        "created": "2026-01-02T10:00:00.000+0000",
        "updated": "2026-01-05T08:30:00.000+0000",
        "duedate": None,
        "parent": None,
        "subtasks": [
            {"key": "ABC-124", "fields": {"summary": "Coupon API", "status": {"name": "To Do"}}}
        ],
        "issuelinks": [
            {
                "type": {"name": "Blocks", "outward": "blocks", "inward": "is blocked by"},
                "outwardIssue": {
                    "key": "ABC-130",
                    "fields": {"summary": "Tax calc", "status": {"name": "To Do"}},
                },
            }
        ],
        "attachment": [
            {
                "filename": "mockup.png",
                "mimeType": "image/png",
                "size": 2048,
                "content": "https://example.atlassian.net/rest/api/3/attachment/content/1",
            }
        ],
        "comment": {
            "comments": [
                {
                    "author": {"displayName": "Jane Doe"},
                    "body": {
                        "type": "doc",
                        "version": 1,
                        "content": [
                            {
                                "type": "paragraph",
                                "content": [{"type": "text", "text": "Please cover mobile."}],
                            }
                        ],
                    },
                    "created": "2026-01-03T10:00:00.000+0000",
                }
            ]
        },
        "environment": "",
    },
}

SAMPLE_PLAN = {
    "schema_version": "1.0.0",
    "generated_at": "2026-12-31T14:00:00Z",
    "source_issue": {
        "key": "ABC-123",
        "summary": "Add coupon codes to checkout",
        "issue_type": "Story",
        "url": "https://example.atlassian.net/browse/ABC-123",
    },
    "objective": "Verify coupon codes work at checkout.",
    "scope": {"in_scope": ["Applying valid coupons"], "out_of_scope": ["Refunds"]},
    "test_areas": [
        {
            "id": "TA-01",
            "title": "Apply coupon",
            "description": "Coupon application",
            "priority": "P0",
            "source": "acceptance_criteria[0]",
        }
    ],
    "test_cases": [
        {
            "id": "TC-01",
            "area_id": "TA-01",
            "title": "Valid coupon reduces total",
            "type": "functional",
            "priority": "P0",
            "preconditions": ["User is on checkout"],
            "steps": ["Enter valid code", "Click Apply"],
            "expected_result": "Order total is reduced",
            "source": "acceptance_criteria[0]",
        }
    ],
    "risks": [
        {
            "id": "R-01",
            "description": "Coupon stacking bug",
            "likelihood": "medium",
            "impact": "high",
            "mitigation": "Test stacked coupons",
            "source": "priority",
        }
    ],
    "schedule": {"start_date": None, "end_date": None, "milestones": []},
    "template": {
        "name": "standard-test-plan-v1",
        "sections": ["Objective", "Scope", "What we are going to test", "Risk", "Schedule", "Traceability"],
    },
    "assumptions": ["Acceptance criteria taken from description."],
    "open_questions": ["Is coupon expiry configurable?"],
}

# What a raw LLM answer might look like: messy ids, bad enums, non-list where list expected.
MOCK_LLM_PLAN = {
    "objective": "Verify coupon codes at checkout.",
    "scope": {"in_scope": ["Applying coupons"], "out_of_scope": ["Refunds"]},
    "test_areas": [
        {
            "id": "BAD-ID",
            "title": "Apply coupon",
            "description": "desc",
            "priority": "P9",
            "source": "acceptance_criteria[0]",
        }
    ],
    "test_cases": [
        {
            "id": "x",
            "area_id": "BAD-ID",
            "title": "Valid coupon",
            "type": "weird",
            "priority": "P0",
            "preconditions": [],
            "steps": ["Enter code"],
            "expected_result": "Total reduced",
            "source": "acceptance_criteria[0]",
        }
    ],
    "risks": [
        {
            "id": "1",
            "description": "Stacking bug",
            "likelihood": "MEDIUM",
            "impact": "High",
            "mitigation": "Test",
            "source": "priority",
        }
    ],
    "schedule": {"start_date": None, "end_date": None, "milestones": [{"name": "Kickoff"}]},
    "assumptions": "not a list",
    "open_questions": ["Q?"],
}


class TestExtractJiraKeys(unittest.TestCase):
    def test_simple_prompt(self):
        self.assertEqual(extract_jira_keys("Fetch ABC-123 and create a test plan"), ["ABC-123"])

    def test_lowercase_prompt(self):
        self.assertEqual(extract_jira_keys("fetch abc-123 now"), ["ABC-123"])

    def test_no_false_positive_on_model_name(self):
        self.assertEqual(extract_jira_keys("use gpt-oss-120b model"), [])

    def test_multiple(self):
        self.assertEqual(extract_jira_keys("compare ABC-1 and DEF-22"), ["ABC-1", "DEF-22"])


class TestConfig(unittest.TestCase):
    def test_validate_jira_url(self):
        self.assertEqual(validate_jira_url("https://x.atlassian.net/"), "https://x.atlassian.net")
        with self.assertRaises(ValueError):
            validate_jira_url("javascript:alert(1)")
        with self.assertRaises(ValueError):
            validate_jira_url("not a url")

    def test_save_and_load_roundtrip(self):
        with tempfile.TemporaryDirectory() as tmp:
            env_path = Path(tmp) / ".env"
            with mock.patch("tools.config.ENV_PATH", env_path):
                save_settings(
                    Settings(
                        jira_url="https://x.atlassian.net",
                        jira_email="a@b.c",
                        jira_api_token="tok#1",
                        groq_api_token="gk",
                        groq_model="m",
                    )
                )
                with mock.patch.dict(os.environ, {}, clear=True):
                    loaded = load_settings()
            self.assertEqual(loaded.jira_url, "https://x.atlassian.net")
            self.assertEqual(loaded.jira_email, "a@b.c")
            self.assertEqual(loaded.jira_api_token, "tok#1")
            self.assertEqual(loaded.groq_api_token, "gk")
            self.assertEqual(loaded.groq_model, "m")


class TestAdf(unittest.TestCase):
    def test_blocks_and_inline(self):
        doc = {
            "type": "doc",
            "version": 1,
            "content": [
                {"type": "heading", "attrs": {"level": 2}, "content": [{"type": "text", "text": "Title"}]},
                {
                    "type": "paragraph",
                    "content": [
                        {"type": "text", "text": "bold", "marks": [{"type": "strong"}]},
                        {"type": "text", "text": " and "},
                        {
                            "type": "text",
                            "text": "link",
                            "marks": [{"type": "link", "attrs": {"href": "https://example.com"}}],
                        },
                    ],
                },
                {
                    "type": "bulletList",
                    "content": [
                        {
                            "type": "listItem",
                            "content": [{"type": "paragraph", "content": [{"type": "text", "text": "one"}]}],
                        },
                        {
                            "type": "listItem",
                            "content": [{"type": "paragraph", "content": [{"type": "text", "text": "two"}]}],
                        },
                    ],
                },
                {"type": "codeBlock", "attrs": {"language": "python"}, "content": [{"type": "text", "text": "print(1)"}]},
            ],
        }
        md = adf_to_markdown(doc)
        self.assertIn("## Title", md)
        self.assertIn("**bold**", md)
        self.assertIn("[link](https://example.com)", md)
        self.assertIn("- one", md)
        self.assertIn("```python", md)

    def test_table_and_mention(self):
        doc = {
            "type": "doc",
            "content": [
                {
                    "type": "table",
                    "content": [
                        {
                            "type": "tableRow",
                            "content": [
                                {
                                    "type": "tableHeader",
                                    "content": [{"type": "paragraph", "content": [{"type": "text", "text": "A"}]}],
                                },
                                {
                                    "type": "tableHeader",
                                    "content": [{"type": "paragraph", "content": [{"type": "text", "text": "B"}]}],
                                },
                            ],
                        },
                        {
                            "type": "tableRow",
                            "content": [
                                {
                                    "type": "tableCell",
                                    "content": [{"type": "paragraph", "content": [{"type": "text", "text": "1"}]}],
                                },
                                {
                                    "type": "tableCell",
                                    "content": [{"type": "paragraph", "content": [{"type": "text", "text": "2"}]}],
                                },
                            ],
                        },
                    ],
                },
                {"type": "paragraph", "content": [{"type": "mention", "attrs": {"text": "jane"}}]},
            ],
        }
        md = adf_to_markdown(doc)
        self.assertIn("| A | B |", md)
        self.assertIn("| 1 | 2 |", md)
        self.assertIn("@jane", md)

    def test_plain_string_passthrough(self):
        self.assertEqual(adf_to_markdown("plain"), "plain")
        self.assertEqual(adf_to_markdown(None), "")


class TestNormalize(unittest.TestCase):
    def test_normalize_and_validate(self):
        doc = normalize_issue(RAW_ISSUE, "https://example.atlassian.net/")
        validate_jira_issue(doc)
        issue = doc["issue"]
        self.assertEqual(issue["key"], "ABC-123")
        self.assertIn("## Context", issue["description_md"])
        self.assertEqual(
            issue["acceptance_criteria"],
            ["Valid coupon reduces the order total", "Expired coupon shows an error"],
        )
        self.assertEqual(
            issue["subtasks"],
            [{"key": "ABC-124", "summary": "Coupon API", "status": "To Do"}],
        )
        self.assertEqual(issue["linked_issues"][0]["relation"], "blocks")
        self.assertEqual(issue["comments"][0]["body_md"], "Please cover mobile.")
        self.assertEqual(issue["url"], "https://example.atlassian.net/browse/ABC-123")
        self.assertEqual(issue["components"], ["Payments"])


class TestRender(unittest.TestCase):
    def test_render_contains_all_sections(self):
        validate_test_plan(SAMPLE_PLAN)
        md = render_test_plan(SAMPLE_PLAN)
        self.assertIn("## 1. Objective", md)
        self.assertIn("## 2. Scope", md)
        self.assertIn("## 3. What We Are Going To Test", md)
        self.assertIn("## 4. Risks", md)
        self.assertIn("## 5. Schedule", md)
        self.assertIn("## 6. Template & Traceability", md)
        self.assertIn("TC-01", md)
        self.assertIn("Not specified in Jira issue.", md)


class TestGenerator(unittest.TestCase):
    def _settings(self) -> Settings:
        return Settings(
            jira_url="https://example.atlassian.net",
            jira_email="a@b.c",
            jira_api_token="t",
            groq_api_token="g",
        )

    def _issue_doc(self) -> dict:
        return normalize_issue(RAW_ISSUE, "https://example.atlassian.net")

    def test_generate_postprocesses_and_validates(self):
        with mock.patch(
            "tools.groq_client.chat_json", return_value=copy.deepcopy(MOCK_LLM_PLAN)
        ) as mocked:
            plan = generate_test_plan(self._issue_doc(), self._settings())
        validate_test_plan(plan)
        self.assertEqual(plan["source_issue"]["key"], "ABC-123")
        self.assertEqual(plan["test_areas"][0]["id"], "TA-01")
        self.assertEqual(plan["test_areas"][0]["priority"], "P1")
        self.assertEqual(plan["test_cases"][0]["id"], "TC-01")
        self.assertEqual(plan["test_cases"][0]["area_id"], "TA-01")
        self.assertEqual(plan["test_cases"][0]["type"], "functional")
        self.assertEqual(plan["risks"][0]["id"], "R-01")
        self.assertEqual(plan["risks"][0]["likelihood"], "medium")
        self.assertEqual(
            plan["schedule"]["milestones"][0], {"name": "Kickoff", "date": None, "owner": None}
        )
        self.assertEqual(plan["assumptions"], [])
        self.assertEqual(mocked.call_count, 1)

    def test_retries_after_schema_failure(self):
        bad = {"schema_version": "1.0.0", "unexpected_key": True}
        with mock.patch(
            "tools.groq_client.chat_json",
            side_effect=[copy.deepcopy(bad), copy.deepcopy(MOCK_LLM_PLAN)],
        ) as mocked:
            plan = generate_test_plan(self._issue_doc(), self._settings())
        validate_test_plan(plan)
        self.assertEqual(mocked.call_count, 2)

    def test_raises_after_two_failures(self):
        bad = {"schema_version": "1.0.0", "unexpected_key": True}
        with mock.patch(
            "tools.groq_client.chat_json",
            side_effect=[copy.deepcopy(bad), copy.deepcopy(bad)],
        ):
            with self.assertRaises(GenerationError):
                generate_test_plan(self._issue_doc(), self._settings())

    def test_groq_error_becomes_generation_error(self):
        with mock.patch(
            "tools.groq_client.chat_json",
            side_effect=groq_client.GroqError("Groq authentication failed (401)."),
        ):
            with self.assertRaises(GenerationError) as ctx:
                generate_test_plan(self._issue_doc(), self._settings())
        self.assertIn("401", str(ctx.exception))


class TestPipeline(unittest.TestCase):
    def _settings(self) -> Settings:
        return Settings(
            jira_url="https://example.atlassian.net",
            jira_email="a@b.c",
            jira_api_token="t",
            groq_api_token="g",
            groq_model="openai/gpt-oss-120b",
        )

    def test_create_test_plan_end_to_end_mocked(self):
        with tempfile.TemporaryDirectory() as tmp:
            with mock.patch("tools.jira_client.fetch_issue", return_value=copy.deepcopy(RAW_ISSUE)), mock.patch(
                "tools.groq_client.chat_json", return_value=copy.deepcopy(MOCK_LLM_PLAN)
            ):
                result = create_test_plan("ABC-123", self._settings(), output_root=Path(tmp))
            out_dir = Path(tmp) / "ABC-123"
            for name in ("issue_raw.json", "jira_issue.json", "test_plan.json", "test_plan.md"):
                self.assertTrue((out_dir / name).exists(), name)
            self.assertIn("## 1. Objective", result["markdown"])
            self.assertIn("## 4. Risks", result["markdown"])
            self.assertIn("ABC-123", result["markdown"])
            validate_test_plan(json.loads((out_dir / "test_plan.json").read_text(encoding="utf-8")))
            validate_jira_issue(json.loads((out_dir / "jira_issue.json").read_text(encoding="utf-8")))

    def test_missing_settings(self):
        with self.assertRaises(PipelineError):
            create_test_plan("ABC-123", Settings())

    def test_invalid_key(self):
        with self.assertRaises(ValueError):
            create_test_plan("not-a-key", self._settings())


if __name__ == "__main__":
    unittest.main()
