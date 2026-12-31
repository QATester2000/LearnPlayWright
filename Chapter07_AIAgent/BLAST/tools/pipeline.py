"""Orchestrator: Jira ID -> fetch -> normalize -> generate -> validate -> render -> save."""
from __future__ import annotations

import json
from pathlib import Path

from . import jira_client, normalize_issue, render_markdown, test_plan_generator, validation
from .config import BASE_DIR, Settings, validate_jira_key, validate_jira_url

OUTPUT_DIR = BASE_DIR / "output"


class PipelineError(Exception):
    """User-facing pipeline error."""


def _write_json(path: Path, data) -> None:
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def create_test_plan(jira_key: str, settings: Settings, output_root: Path | None = None) -> dict:
    key = validate_jira_key(jira_key)

    if not settings.jira_configured:
        raise PipelineError("Jira settings are missing. Open Settings and add the Jira URL, email and API token.")
    if not settings.groq_configured:
        raise PipelineError("Groq settings are missing. Open Settings and add your Groq API key.")
    try:
        jira_url = validate_jira_url(settings.jira_url)
    except ValueError as exc:
        raise PipelineError(str(exc)) from exc

    try:
        raw = jira_client.fetch_issue(key, settings)
    except jira_client.JiraError as exc:
        raise PipelineError(str(exc)) from exc

    out_dir = (output_root or OUTPUT_DIR) / key
    out_dir.mkdir(parents=True, exist_ok=True)
    _write_json(out_dir / "issue_raw.json", raw)

    normalized = normalize_issue.normalize_issue(raw, jira_url)
    try:
        validation.validate_jira_issue(normalized)
    except validation.ValidationError as exc:
        raise PipelineError(f"Normalized issue failed validation: {exc}") from exc
    _write_json(out_dir / "jira_issue.json", normalized)

    try:
        plan = test_plan_generator.generate_test_plan(normalized, settings)
    except test_plan_generator.GenerationError as exc:
        raise PipelineError(str(exc)) from exc
    _write_json(out_dir / "test_plan.json", plan)

    markdown = render_markdown.render_test_plan(plan)
    md_path = out_dir / "test_plan.md"
    md_path.write_text(markdown, encoding="utf-8")

    return {
        "key": key,
        "issue": normalized["issue"],
        "plan": plan,
        "markdown": markdown,
        "output_dir": str(out_dir),
        "files": {
            "issue_raw": str(out_dir / "issue_raw.json"),
            "jira_issue": str(out_dir / "jira_issue.json"),
            "test_plan_json": str(out_dir / "test_plan.json"),
            "test_plan_md": str(md_path),
        },
    }
