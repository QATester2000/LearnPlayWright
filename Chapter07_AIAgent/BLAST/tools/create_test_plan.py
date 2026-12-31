#!/usr/bin/env python3
"""CLI entry point: python tools/create_test_plan.py PROJ-123"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from tools.config import extract_jira_keys, load_settings, validate_jira_key  # noqa: E402
from tools.pipeline import PipelineError, create_test_plan  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Create a test plan from a Jira issue ID (or a free-text prompt)."
    )
    parser.add_argument(
        "input",
        nargs="?",
        help="Jira ID (e.g. PROJ-123) or a prompt like 'fetch PROJ-123 and create a test plan'",
    )
    args = parser.parse_args()
    text = (args.input or "").strip()
    if not text:
        print("Usage: python tools/create_test_plan.py <JIRA-ID | prompt>", file=sys.stderr)
        return 2

    try:
        key = validate_jira_key(text)
    except ValueError:
        keys = extract_jira_keys(text)
        if not keys:
            print("Could not find a Jira ID in the input. Example: PROJ-123", file=sys.stderr)
            return 2
        key = keys[0]

    try:
        result = create_test_plan(key, load_settings())
    except PipelineError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    print(f"Test plan created for {result['key']}")
    for name, path in result["files"].items():
        print(f"  {name}: {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
