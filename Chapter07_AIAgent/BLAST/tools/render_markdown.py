"""Presentation layer: test_plan JSON -> Markdown."""
from __future__ import annotations


def _cell(value) -> str:
    text = "" if value is None else str(value)
    return text.replace("|", "\\|").replace("\n", " ").strip()


def _list(items, empty: str = "Not specified in Jira issue.") -> str:
    cleaned = [str(item).strip() for item in (items or []) if str(item).strip()]
    if not cleaned:
        return f"_{empty}_"
    return "\n".join(f"- {item}" for item in cleaned)


def render_test_plan(plan: dict) -> str:
    src = plan.get("source_issue") or {}
    template = plan.get("template") or {}
    areas = plan.get("test_areas") or []
    cases = plan.get("test_cases") or []
    risks = plan.get("risks") or []
    schedule = plan.get("schedule") or {}

    lines: list[str] = []
    lines.append(f"# Test Plan — {src.get('key', '')}: {src.get('summary', '')}")
    lines.append("")
    lines.append("| Field | Value |")
    lines.append("|---|---|")
    lines.append(f"| Jira issue | [{_cell(src.get('key', ''))}]({_cell(src.get('url', ''))}) |")
    lines.append(f"| Issue type | {_cell(src.get('issue_type', ''))} |")
    lines.append(f"| Generated | {_cell(plan.get('generated_at', ''))} |")
    lines.append(f"| Template | {_cell(template.get('name', ''))} |")
    lines.append("")

    lines.append("## 1. Objective")
    lines.append("")
    lines.append(str(plan.get("objective") or "").strip() or "_Not specified in Jira issue._")
    lines.append("")

    scope = plan.get("scope") or {}
    lines.append("## 2. Scope")
    lines.append("")
    lines.append("**In scope**")
    lines.append("")
    lines.append(_list(scope.get("in_scope")))
    lines.append("")
    lines.append("**Out of scope**")
    lines.append("")
    lines.append(_list(scope.get("out_of_scope")))
    lines.append("")

    lines.append("## 3. What We Are Going To Test")
    lines.append("")
    if not areas:
        lines.append("_Not specified in Jira issue._")
        lines.append("")
    for area in areas:
        lines.append(f"### {area.get('id', '')} — {area.get('title', '')} ({area.get('priority', '')})")
        lines.append("")
        if area.get("description"):
            lines.append(str(area["description"]).strip())
            lines.append("")
        if area.get("source"):
            lines.append(f"_Source: `{area['source']}`_")
            lines.append("")
        area_cases = [case for case in cases if case.get("area_id") == area.get("id")]
        if area_cases:
            lines.append("| Case | Title | Type | Priority | Preconditions | Steps | Expected result | Source |")
            lines.append("|---|---|---|---|---|---|---|---|")
            for case in area_cases:
                preconditions = "; ".join(_cell(p) for p in (case.get("preconditions") or []))
                steps = "; ".join(_cell(s) for s in (case.get("steps") or []))
                lines.append(
                    "| {id} | {title} | {ctype} | {priority} | {pre} | {steps} | {expected} | {source} |".format(
                        id=_cell(case.get("id")),
                        title=_cell(case.get("title")),
                        ctype=_cell(case.get("type")),
                        priority=_cell(case.get("priority")),
                        pre=preconditions or "—",
                        steps=steps or "—",
                        expected=_cell(case.get("expected_result")),
                        source=_cell(case.get("source")),
                    )
                )
            lines.append("")
        else:
            lines.append("_No test cases listed for this area._")
            lines.append("")

    lines.append("## 4. Risks")
    lines.append("")
    if risks:
        lines.append("| ID | Risk | Likelihood | Impact | Mitigation | Source |")
        lines.append("|---|---|---|---|---|---|")
        for risk in risks:
            lines.append(
                "| {id} | {desc} | {likelihood} | {impact} | {mitigation} | {source} |".format(
                    id=_cell(risk.get("id")),
                    desc=_cell(risk.get("description")),
                    likelihood=_cell(risk.get("likelihood")),
                    impact=_cell(risk.get("impact")),
                    mitigation=_cell(risk.get("mitigation")),
                    source=_cell(risk.get("source")),
                )
            )
    else:
        lines.append("_Not specified in Jira issue._")
    lines.append("")

    lines.append("## 5. Schedule")
    lines.append("")
    milestones = schedule.get("milestones") or []
    if schedule.get("start_date") or schedule.get("end_date") or milestones:
        lines.append(f"- **Start date:** {schedule.get('start_date') or 'Not specified'}")
        lines.append(f"- **End date:** {schedule.get('end_date') or 'Not specified'}")
        for ms in milestones:
            lines.append(
                f"- **Milestone:** {ms.get('name', '')} — date: {ms.get('date') or 'not set'}, "
                f"owner: {ms.get('owner') or 'not set'}"
            )
    else:
        lines.append("_Not specified in Jira issue._")
    lines.append("")

    lines.append("## 6. Template & Traceability")
    lines.append("")
    lines.append(f"- **Template:** {template.get('name', '')}")
    lines.append(f"- **Sections:** {', '.join(template.get('sections') or [])}")
    sources = sorted(
        {
            str(source)
            for source in (
                [area.get("source") for area in areas]
                + [case.get("source") for case in cases]
                + [risk.get("source") for risk in risks]
            )
            if source
        }
    )
    if sources:
        lines.append("- **Source fields referenced:** " + ", ".join(f"`{s}`" for s in sources))
    lines.append("")

    lines.append("## Assumptions")
    lines.append("")
    lines.append(_list(plan.get("assumptions"), "None"))
    lines.append("")
    lines.append("## Open Questions")
    lines.append("")
    lines.append(_list(plan.get("open_questions"), "None"))
    lines.append("")
    return "\n".join(lines).rstrip() + "\n"
