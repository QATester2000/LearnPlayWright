"""Schema validation for normalized issue and test plan artifacts."""
from __future__ import annotations

import json
from pathlib import Path

from jsonschema import Draft202012Validator

BASE_DIR = Path(__file__).resolve().parent.parent
SCHEMA_DIR = BASE_DIR / "schemas"


class ValidationError(Exception):
    """Raised when an artifact fails schema validation."""


def _validator(filename: str) -> Draft202012Validator:
    schema = json.loads((SCHEMA_DIR / filename).read_text(encoding="utf-8"))
    return Draft202012Validator(schema)


def _check(validator: Draft202012Validator, data: dict, label: str) -> None:
    errors = sorted(validator.iter_errors(data), key=lambda e: list(e.absolute_path))
    if not errors:
        return
    parts = []
    for error in errors[:10]:
        path = "/".join(str(p) for p in error.absolute_path) or "(root)"
        parts.append(f"{path}: {error.message}")
    raise ValidationError(f"{label} failed schema validation: " + "; ".join(parts))


def validate_jira_issue(data: dict) -> None:
    _check(_validator("jira_issue.schema.json"), data, "jira_issue")


def validate_test_plan(data: dict) -> None:
    _check(_validator("test_plan.schema.json"), data, "test_plan")
