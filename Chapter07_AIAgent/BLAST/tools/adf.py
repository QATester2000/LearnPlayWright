"""Minimal Atlassian Document Format (ADF) -> Markdown converter."""
from __future__ import annotations


def adf_to_markdown(node) -> str:
    if node is None:
        return ""
    if isinstance(node, str):
        return node
    if not isinstance(node, dict):
        return ""
    return _block(node).strip()


def _block(node: dict) -> str:
    ntype = node.get("type", "")
    attrs = node.get("attrs") or {}
    children = node.get("content") or []

    if ntype == "doc":
        return "\n\n".join(part for part in (_block(c) for c in children if isinstance(c, dict)) if part)
    if ntype == "paragraph":
        return _inline_children(children)
    if ntype == "heading":
        level = attrs.get("level", 1)
        if not isinstance(level, int) or not 1 <= level <= 6:
            level = 1
        return "#" * level + " " + _inline_children(children)
    if ntype == "bulletList":
        return _render_list(children, ordered=False, start=1)
    if ntype == "orderedList":
        start = attrs.get("order", 1)
        if not isinstance(start, int):
            start = 1
        return _render_list(children, ordered=True, start=start)
    if ntype == "taskList":
        lines = []
        for item in children:
            if not isinstance(item, dict) or item.get("type") != "taskItem":
                continue
            state = (item.get("attrs") or {}).get("state")
            checked = "x" if state == "DONE" else " "
            body = " ".join(part for part in (_block(c) for c in (item.get("content") or [])) if part)
            lines.append(f"- [{checked}] {body}".rstrip())
        return "\n".join(lines)
    if ntype == "codeBlock":
        lang = attrs.get("language") or ""
        code_parts = []
        for c in children:
            if isinstance(c, dict) and c.get("type") == "text":
                code_parts.append(c.get("text") or "")
        return "```" + str(lang) + "\n" + "\n".join(code_parts) + "\n```"
    if ntype == "blockquote":
        inner = "\n\n".join(part for part in (_block(c) for c in children if isinstance(c, dict)) if part)
        return "\n".join("> " + line for line in inner.splitlines())
    if ntype == "rule":
        return "---"
    if ntype == "table":
        return _render_table(children)
    if ntype in ("panel", "expand", "nestedExpand"):
        inner = "\n\n".join(part for part in (_block(c) for c in children if isinstance(c, dict)) if part)
        title = attrs.get("title")
        if ntype != "panel" and title:
            return f"**{title}**\n\n{inner}"
        return inner
    if ntype in ("mediaSingle", "mediaGroup"):
        alts = []
        for c in children:
            if isinstance(c, dict) and c.get("type") == "media":
                alts.append(str((c.get("attrs") or {}).get("alt") or "attachment"))
        return " ".join(f"[{a}]" for a in alts) or "[attachment]"
    if ntype == "media":
        return f"[{(attrs.get('alt') or 'attachment')}]"
    if ntype in ("listItem",):
        return _inline_children(children)
    return _inline_children(children)


def _render_list(items, ordered: bool, start: int) -> str:
    lines: list[str] = []
    for idx, item in enumerate(items):
        if not isinstance(item, dict):
            continue
        prefix = f"{start + idx}. " if ordered else "- "
        content = item.get("content") or []
        text_parts = []
        nested_blocks = []
        for c in content:
            if not isinstance(c, dict):
                continue
            ctype = c.get("type")
            if ctype == "paragraph":
                text_parts.append(_inline_children(c.get("content") or []).strip())
            elif ctype in ("bulletList", "orderedList", "taskList"):
                nested_blocks.append(_block(c))
            else:
                nested_blocks.append(_block(c))
        line = prefix + " ".join(part for part in text_parts if part)
        lines.append(line)
        for nested in nested_blocks:
            for nested_line in nested.splitlines():
                lines.append("  " + nested_line)
    return "\n".join(lines)


def _render_table(children) -> str:
    rows: list[list[str]] = []
    for row in children:
        if not isinstance(row, dict) or row.get("type") != "tableRow":
            continue
        cells = []
        for cell in row.get("content") or []:
            if isinstance(cell, dict) and cell.get("type") in ("tableCell", "tableHeader"):
                content = " ".join(part for part in (_block(c) for c in (cell.get("content") or [])) if part)
                cells.append(" ".join(content.split()))
        if cells:
            rows.append(cells)
    if not rows:
        return ""
    width = max(len(r) for r in rows)
    rows = [r + [""] * (width - len(r)) for r in rows]
    header = "| " + " | ".join(_escape_cell(c) for c in rows[0]) + " |"
    sep = "| " + " | ".join(["---"] * width) + " |"
    body = ["| " + " | ".join(_escape_cell(c) for c in r) + " |" for r in rows[1:]]
    return "\n".join([header, sep] + body)


def _escape_cell(text: str) -> str:
    return text.replace("|", "\\|").replace("\n", " ")


def _inline_children(children) -> str:
    return "".join(_inline(c) for c in (children or []) if isinstance(c, dict))


def _inline(node: dict) -> str:
    ntype = node.get("type", "")
    attrs = node.get("attrs") or {}
    if ntype == "text":
        return _apply_marks(node.get("text") or "", node.get("marks") or [])
    if ntype == "hardBreak":
        return "\n"
    if ntype == "mention":
        return "@" + str(attrs.get("text") or attrs.get("id") or "unknown")
    if ntype == "emoji":
        return str(attrs.get("text") or attrs.get("shortName") or "")
    if ntype == "inlineCard":
        return str(attrs.get("url") or "")
    if ntype == "status":
        return f"[{attrs.get('text', '')}]"
    if ntype == "mediaInline":
        return f"[{(attrs.get('alt') or 'attachment')}]"
    if ntype == "date":
        return str(attrs.get("timestamp", ""))
    if ntype in (
        "paragraph",
        "heading",
        "bulletList",
        "orderedList",
        "taskList",
        "codeBlock",
        "blockquote",
        "table",
        "panel",
        "expand",
        "nestedExpand",
        "rule",
    ):
        return _block(node)
    return _inline_children(node.get("content") or [])


def _apply_marks(text: str, marks) -> str:
    for mark in marks:
        if not isinstance(mark, dict):
            continue
        mtype = mark.get("type")
        attrs = mark.get("attrs") or {}
        if mtype == "strong":
            text = f"**{text}**"
        elif mtype == "em":
            text = f"*{text}*"
        elif mtype == "code":
            text = f"`{text}`"
        elif mtype == "strike":
            text = f"~~{text}~~"
        elif mtype == "link":
            href = attrs.get("href")
            if href:
                text = f"[{text}]({href})"
    return text
