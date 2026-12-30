"""Export generated test cases to CSV, Excel, and copyable text."""

from __future__ import annotations

from io import BytesIO

import pandas as pd

COLUMNS = [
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


def to_dataframe(test_cases: list[dict[str, str]]) -> pd.DataFrame:
    return pd.DataFrame(test_cases, columns=COLUMNS)


def to_csv_bytes(test_cases: list[dict[str, str]]) -> bytes:
    return to_dataframe(test_cases).to_csv(index=False).encode("utf-8-sig")


def to_excel_bytes(test_cases: list[dict[str, str]]) -> bytes:
    buffer = BytesIO()
    df = to_dataframe(test_cases)
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Test Cases")
        worksheet = writer.sheets["Test Cases"]
        for column_cells in worksheet.columns:
            width = max(
                (len(str(cell.value or "")) for cell in column_cells),
                default=10,
            )
            worksheet.column_dimensions[column_cells[0].column_letter].width = min(max(width + 2, 12), 60)
    return buffer.getvalue()


def to_copy_text(test_cases: list[dict[str, str]]) -> str:
    blocks = []
    for case in test_cases:
        lines = [f"{key}: {case.get(key, '')}" for key in COLUMNS]
        blocks.append("\n".join(lines))
    return "\n\n" + ("-" * 60 + "\n\n").join(blocks)
