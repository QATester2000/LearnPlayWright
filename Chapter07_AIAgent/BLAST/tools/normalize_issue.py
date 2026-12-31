"""Turn a raw Jira issue response into the normalized jira_issue schema (v1)."""
from __future__ import annotations

import re
from datetime import datetime, timezone

from .adf import adf_to_markdown

SCHEMA_VERSION = "1.0.0"

_AC_HEADING_RE = re.compile(
    r"^\s*(?:#{1,6}\s*|\*\*)?\s*acceptance\s+criteria\s*(?:\*\*)?\s*:?\s*$",
    re.IGNORECASE,
)
_HEADING_RE = re.compile(r"^\s*#{1,6}\s+")


def _names(items) -> list[str]:
    names: list[str] = []
    for item in items or []:
        if isinstance(item, dict):
            name = item.get("name")
            if isinstance(name, str) and name.strip():
                names.append(name.strip())
    return names


def _person(person) -> dict | None:
    if not isinstance(person, dict):
        return None
    return {
        "name": person.get("displayName") or person.get("name") or "",
        "email": person.get("emailAddress") or "",
    }


def _as_doc_text(value) -> str:
    if isinstance(value, dict):
        return adf_to_markdown(value)
    if isinstance(value, str):
        return value
    return ""


def extract_acceptance_criteria(description_md: str, custom_value=None) -> list[str]:
    custom_text = _as_doc_text(custom_value)
    if custom_text.strip():
        items = [line.strip(" -*\t").strip() for line in custom_text.splitlines()]
        cleaned = [item for item in items if item]
        if cleaned:
            return cleaned

    lines = (description_md or "").splitlines()
    for idx, line in enumerate(lines):
        if not _AC_HEADING_RE.match(line):
            continue
        collected: list[str] = []
        for follow in lines[idx + 1 :]:
            if _HEADING_RE.match(follow):
                break
            stripped = follow.strip()
            if not stripped:
                continue
            cleaned = re.sub(r"^\s*(?:[-*\u2022]|\d+[.)])\s*", "", stripped).strip()
            if cleaned:
                collected.append(cleaned)
        if collected:
            return collected
    return []


def _subtasks(items) -> list[dict]:
    out = []
    for item in items or []:
        if not isinstance(item, dict):
            continue
        fields = item.get("fields") or {}
        out.append(
            {
                "key": item.get("key") or "",
                "summary": fields.get("summary") or "",
                "status": (fields.get("status") or {}).get("name") or "",
            }
        )
    return out


def _linked_issues(links) -> list[dict]:
    out = []
    for link in links or []:
        if not isinstance(link, dict):
            continue
        link_type = link.get("type") or {}
        for direction, other in (("outward", link.get("outwardIssue")), ("inward", link.get("inwardIssue"))):
            if not isinstance(other, dict):
                continue
            relation = (
                link_type.get(direction)
                or link_type.get(f"{direction}Description")
                or link_type.get("name")
                or "relates to"
            )
            fields = other.get("fields") or {}
            out.append(
                {
                    "key": other.get("key") or "",
                    "relation": relation,
                    "summary": fields.get("summary") or "",
                    "status": (fields.get("status") or {}).get("name") or "",
                }
            )
    return out


def _comments(comment_block) -> list[dict]:
    if not isinstance(comment_block, dict):
        return []
    out = []
    for comment in comment_block.get("comments") or []:
        if not isinstance(comment, dict):
            continue
        author = comment.get("author") or {}
        out.append(
            {
                "author": author.get("displayName") or "",
                "body_md": adf_to_markdown(comment.get("body")),
                "created": comment.get("created") or "",
            }
        )
    return out


def _attachments(items) -> list[dict]:
    out = []
    for item in items or []:
        if not isinstance(item, dict):
            continue
        try:
            size = int(item.get("size") or 0)
        except (TypeError, ValueError):
            size = 0
        out.append(
            {
                "filename": item.get("filename") or "",
                "mime_type": item.get("mimeType") or "",
                "size_bytes": size,
                "url": item.get("content") or "",
            }
        )
    return out


def normalize_issue(
    raw: dict,
    base_url: str,
    api_version: str = "3",
    fetched_at: str | None = None,
) -> dict:
    fields = raw.get("fields") or {}
    key = str(raw.get("key") or "")
    base = base_url.rstrip("/")
    description_md = adf_to_markdown(fields.get("description"))
    parent = fields.get("parent") if isinstance(fields.get("parent"), dict) else None

    return {
        "schema_version": SCHEMA_VERSION,
        "fetched_at": fetched_at or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "source": {
            "platform": "jira-cloud",
            "base_url": base,
            "api_version": str(api_version),
        },
        "issue": {
            "key": key,
            "id": str(raw.get("id") or ""),
            "url": f"{base}/browse/{key}",
            "summary": fields.get("summary") or "",
            "issue_type": (fields.get("issuetype") or {}).get("name") or "",
            "status": (fields.get("status") or {}).get("name") or "",
            "priority": (fields.get("priority") or {}).get("name"),
            "description_md": description_md,
            "acceptance_criteria": extract_acceptance_criteria(description_md),
            "labels": [label for label in (fields.get("labels") or []) if isinstance(label, str)],
            "components": _names(fields.get("components")),
            "fix_versions": _names(fields.get("fixVersions")),
            "affects_versions": _names(fields.get("versions")),
            "assignee": _person(fields.get("assignee")),
            "reporter": _person(fields.get("reporter")),
            "created": fields.get("created") or "",
            "updated": fields.get("updated") or "",
            "due_date": fields.get("duedate"),
            "parent": parent.get("key") if parent else None,
            "subtasks": _subtasks(fields.get("subtasks")),
            "linked_issues": _linked_issues(fields.get("issuelinks")),
            "attachments": _attachments(fields.get("attachment")),
            "comments": _comments(fields.get("comment")),
            "environment": adf_to_markdown(fields.get("environment")),
        },
    }
