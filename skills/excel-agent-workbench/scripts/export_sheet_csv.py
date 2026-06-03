#!/usr/bin/env python3
"""Export one worksheet from an Excel workbook to CSV."""

from __future__ import annotations

import csv
import sys
from pathlib import Path

from openpyxl import load_workbook


def export_sheet(workbook_path: Path, sheet_name: str, output_path: Path) -> None:
    wb = load_workbook(workbook_path, data_only=True, read_only=True)
    try:
        if sheet_name not in wb.sheetnames:
            available = ", ".join(wb.sheetnames)
            raise ValueError(f"Sheet not found: {sheet_name}. Available sheets: {available}")
        ws = wb[sheet_name]
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with output_path.open("w", newline="", encoding="utf-8-sig") as handle:
            writer = csv.writer(handle)
            for row in ws.iter_rows(values_only=True):
                writer.writerow(["" if value is None else value for value in row])
    finally:
        wb.close()


def main() -> int:
    if len(sys.argv) != 4:
        print(
            "Usage: export_sheet_csv.py <workbook.xlsx|workbook.xlsm> <sheet_name> <output.csv>",
            file=sys.stderr,
        )
        return 2
    workbook_path = Path(sys.argv[1]).expanduser().resolve()
    output_path = Path(sys.argv[3]).expanduser().resolve()
    if not workbook_path.exists():
        print(f"File not found: {workbook_path}", file=sys.stderr)
        return 1
    export_sheet(workbook_path, sys.argv[2], output_path)
    print(str(output_path))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
