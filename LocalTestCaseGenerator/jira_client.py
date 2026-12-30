"""Atlassian JIRA REST API integration."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import requests
from requests.auth import HTTPBasicAuth

from config import Settings

REQUEST_TIMEOUT = 30
REST_API_V3 = "/rest/api/3"


class JiraError(Exception):
    """User-facing JIRA integration error."""


@dataclass
class JiraStory:
    issue_key: str
    title: str = ""
    description: str = ""
    business_requirements: list[str] = field(default_factory=list)
    acceptance_criteria: list[str] = field(default_factory=list)
    comments: list[str] = field(default_factory=list)
    business_rules: list[str] = field(default_factory=list)
    assumptions: list[str] = field(default_factory=list)

    def to_prompt_text(self) -> str:
        lines = [
            f"JIRA ID: {self.issue_key}",
            f"Story Title: {self.title or 'Not provided'}",
            "",
            "Description:",
            self.description or "Not provided",
            "",
            "Business Requirements:",
            _bullet_list(self.business_requirements, "Not explicitly provided in the JIRA story."),
            "",
            "Acceptance Criteria:",
            _bullet_list(self.acceptance_criteria, "Not provided in the JIRA story."),
            "",
            "Business Rules:",
            _bullet_list(self.business_rules, "Not explicitly provided in the JIRA story."),
            "",
            "Additional Comments:",
            _bullet_list(self.comments, "No comments available."),
        ]
        if self.assumptions:
            lines.extend(["", "Notes / Assumptions:", _bullet_list(self.assumptions, "")])
        return "\n".join(lines)


def _bullet_list(items: list[str], empty_text: str) -> str:
    if not items:
        return empty_text
    return "\n".join(f"- {item}" for item in items)


def adf_to_text(node: Any) -> str:
    """Recursively convert JIRA Atlassian Document Format to plain text."""
    if node is None:
        return ""
    if isinstance(node, str):
        return node
    if isinstance(node, list):
        return "".join(adf_to_text(child) for child in node)
    if not isinstance(node, dict):
        return str(node)

    node_type = node.get("type")
    content = node.get("content", [])
    text = node.get("text", "")

    if node_type == "text":
        return text
    if node_type == "hardBreak":
        return "\n"
    if node_type in ("paragraph", "heading"):
        return adf_to_text(content) + "\n"
    if node_type == "listItem":
        return "- " + adf_to_text(content).strip() + "\n"
    if node_type in ("bulletList", "orderedList"):
        return adf_to_text(content)
    if node_type == "codeBlock":
        return adf_to_text(content) + "\n"
    if node_type == "table":
        rows = []
        for row in content:
            cells = [adf_to_text(cell).strip().replace("\n", " ") for cell in row.get("content", [])]
            rows.append(" | ".join(cells))
        return "\n".join(rows) + "\n"
    if node_type == "tableRow":
        return adf_to_text(content)
    return adf_to_text(content)


def _normalize_text(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, str):
        return value.strip()
    if isinstance(value, dict) and value.get("type") == "doc":
        return adf_to_text(value).strip()
    if isinstance(value, list):
        parts = []
        for item in value:
            text = _normalize_text(item)
            if text:
                parts.append(text)
        return "\n".join(parts)
    if isinstance(value, dict) and "content" in value:
        return adf_to_text(value).strip()
    return str(value).strip()


def _extract_section(text: str, keywords: tuple[str, ...]) -> list[str]:
    """Extract lines belonging to a section whose heading matches keywords."""
    if not text:
        return []
    lines = [line.rstrip() for line in text.splitlines()]
    collected: list[str] = []
    capturing = False

    for line in lines:
        stripped = line.strip()
        lower = stripped.lower()
        is_heading = bool(stripped) and len(stripped) < 80 and not stripped.endswith(".")

        if is_heading and any(kw in lower for kw in keywords):
            capturing = True
            tail = stripped.split(":", 1)[1].strip() if ":" in stripped else ""
            if tail:
                collected.append(tail)
            continue

        if capturing:
            if is_heading and stripped and stripped.lower().endswith((":", "")) and (
                stripped.startswith(("#", "-", "*"))
                or stripped.isupper()
                or (len(stripped.split()) <= 6 and stripped.endswith(":"))
            ):
                if not stripped.startswith(("-", "*")) and ":" in stripped:
                    break
                if stripped.isupper():
                    break
            if stripped:
                cleaned = stripped.lstrip("-*•1234567890. ").strip()
                if cleaned:
                    collected.append(cleaned)
    return collected


class JiraClient:
    def __init__(self, settings: Settings):
        self.base_url = settings.jira_url.strip().rstrip("/")
        self.email = settings.jira_email.strip()
        self.token = settings.jira_api_token.strip()
        self.project_key = settings.jira_project_key.strip().upper()

    def _auth(self) -> HTTPBasicAuth:
        return HTTPBasicAuth(self.email, self.token)

    def _get(self, path: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        url = f"{self.base_url}{path}"
        try:
            response = requests.get(
                url,
                auth=self._auth(),
                headers={"Accept": "application/json"},
                params=params,
                timeout=REQUEST_TIMEOUT,
            )
        except requests.exceptions.Timeout as exc:
            raise JiraError("The JIRA request timed out. Please check your network and try again.") from exc
        except requests.exceptions.ConnectionError as exc:
            raise JiraError(
                "Could not connect to JIRA. Please verify the JIRA URL and your network connectivity."
            ) from exc
        except requests.exceptions.RequestException as exc:
            raise JiraError("An unexpected error occurred while contacting JIRA.") from exc

        if response.status_code == 401:
            raise JiraError("JIRA authentication failed. Please verify your JIRA email and API token.")
        if response.status_code == 403:
            raise JiraError("You do not have permission to access this JIRA resource.")
        if response.status_code == 404:
            raise JiraError("JIRA story not found. Please verify the story ID/key and JIRA URL.")
        if response.status_code >= 500:
            raise JiraError("JIRA is currently unavailable. Please try again later.")
        if not response.ok:
            raise JiraError(f"JIRA returned an unexpected response (HTTP {response.status_code}).")

        try:
            return response.json()
        except ValueError as exc:
            raise JiraError("JIRA returned an unexpected response that could not be read.") from exc

    def _field_names(self) -> dict[str, str]:
        try:
            fields = self._get(f"{REST_API_V3}/field")
            return {f["id"]: f.get("name", "") for f in fields if isinstance(f, dict)}
        except JiraError:
            return {}

    def get_story(self, issue_key: str) -> JiraStory:
        issue = self._get(f"{REST_API_V3}/issue/{issue_key}")
        fields = issue.get("fields", {})

        story = JiraStory(
            issue_key=issue.get("key", issue_key),
            title=_normalize_text(fields.get("summary")),
            description=_normalize_text(fields.get("description")),
        )

        # Acceptance criteria / business requirements may live in custom fields.
        field_names = self._field_names()
        for field_id, value in fields.items():
            if not field_id.startswith("customfield_"):
                continue
            name = field_names.get(field_id, "").lower()
            text = _normalize_text(value)
            if not text:
                continue
            if "acceptance" in name:
                story.acceptance_criteria.extend(
                    line.strip().lstrip("-*• ").strip() for line in text.splitlines() if line.strip()
                )
            elif "business requirement" in name or "requirement" in name:
                story.business_requirements.extend(
                    line.strip().lstrip("-*• ").strip() for line in text.splitlines() if line.strip()
                )
            elif "business rule" in name:
                story.business_rules.extend(
                    line.strip().lstrip("-*• ").strip() for line in text.splitlines() if line.strip()
                )

        description = story.description
        if not story.acceptance_criteria:
            story.acceptance_criteria.extend(
                _extract_section(description, ("acceptance criteria", "acceptance criterion", "definition of done"))
            )
        if not story.business_requirements:
            story.business_requirements.extend(
                _extract_section(description, ("business requirement", "requirements", "user story"))
            )
        if not story.business_rules:
            story.business_rules.extend(_extract_section(description, ("business rule", "business rules")))

        # Comments
        try:
            comments_response = self._get(
                f"{REST_API_V3}/issue/{issue_key}/comment", params={"maxResults": 50}
            )
            for comment in comments_response.get("comments", []):
                text = _normalize_text(comment.get("body"))
                if text:
                    story.comments.append(text)
        except JiraError:
            story.assumptions.append("Comments could not be retrieved from JIRA.")

        if not story.description:
            story.assumptions.append("The JIRA story did not include a description.")
        if not story.acceptance_criteria:
            story.assumptions.append("The JIRA story did not include explicit acceptance criteria.")

        story.business_requirements = _dedupe(story.business_requirements)
        story.acceptance_criteria = _dedupe(story.acceptance_criteria)
        story.business_rules = _dedupe(story.business_rules)
        return story


def _dedupe(items: list[str]) -> list[str]:
    seen: set[str] = set()
    result: list[str] = []
    for item in items:
        cleaned = item.strip()
        key = cleaned.lower()
        if cleaned and key not in seen:
            seen.add(key)
            result.append(cleaned)
    return result


def extract_jira_key(user_input: str, default_project_key: str = "") -> str:
    """Extract a JIRA issue key from natural language input."""
    import re

    text = (user_input or "").strip()
    if not text:
        raise JiraError("Please enter a request such as 'Create test cases for JIRA ID-1234'.")

    match = re.search(r"\b([A-Za-z][A-Za-z0-9]+)-(\d+)\b", text)
    if match:
        prefix, number = match.group(1).upper(), match.group(2)
        if prefix == "ID":
            if default_project_key:
                return f"{default_project_key}-{number}"
            return f"JIRA-{number}"
        if prefix == "JIRA":
            if default_project_key:
                return f"{default_project_key}-{number}"
            return f"JIRA-{number}"
        return f"{prefix}-{number}"

    number_match = re.search(r"\b(\d+)\b", text)
    if number_match:
        if default_project_key:
            return f"{default_project_key}-{number_match.group(1)}"
        raise JiraError(
            "Could not determine the JIRA project key. "
            "Please use a full issue key like PROJ-1234 or set a Default Project Key in Settings."
        )

    raise JiraError("No JIRA story ID was found in your request. Example: 'Create test cases for PROJ-1234'.")
