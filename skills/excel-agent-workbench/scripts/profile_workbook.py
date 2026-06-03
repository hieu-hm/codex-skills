#!/usr/bin/env python3
"""Print a compact JSON profile for an Excel workbook."""

from __future__ import annotations

import json
import sys
from pathlib import Path

from openpyxl import load_workbook


def workbook_profile(path: Path) -> dict:
    keep_vba = path.suffix.lower() == ".xlsm"
    wb = load_workbook(path, data_only=False, read_only=False, keep_vba=keep_vba)
    try:
        sheets = []
        for ws in wb.worksheets:
            formula_count = 0
            error_count = 0
            nonempty_count = 0
            for row in ws.iter_rows():
                for cell in row:
                    if cell.value is None:
                        continue
                    nonempty_count += 1
                    if isinstance(cell.value, str) and cell.value.startswith("="):
                        formula_count += 1
                    if cell.data_type == "e":
                        error_count += 1

            sheets.append(
                {
                    "name": ws.title,
                    "state": ws.sheet_state,
                    "max_row": ws.max_row,
                    "max_column": ws.max_column,
                    "nonempty_cells": nonempty_count,
                    "formula_cells": formula_count,
                    "error_cells": error_count,
                    "tables": list(ws.tables.keys()),
                    "charts": len(ws._charts),
                    "merged_ranges": [str(rng) for rng in list(ws.merged_cells.ranges)[:25]],
                    "freeze_panes": str(ws.freeze_panes) if ws.freeze_panes else None,
                }
            )

        return {
            "file": str(path),
            "format": path.suffix.lower().lstrip("."),
            "has_vba": bool(getattr(wb, "vba_archive", None)),
            "sheet_count": len(wb.worksheets),
            "sheets": sheets,
            "defined_names": [name.name for name in wb.defined_names.values()],
            "external_links": len(getattr(wb, "_external_links", []) or []),
        }
    finally:
        wb.close()


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: profile_workbook.py <workbook.xlsx|workbook.xlsm>", file=sys.stderr)
        return 2
    path = Path(sys.argv[1]).expanduser().resolve()
    if not path.exists():
        print(f"File not found: {path}", file=sys.stderr)
        return 1
    print(json.dumps(workbook_profile(path), indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
