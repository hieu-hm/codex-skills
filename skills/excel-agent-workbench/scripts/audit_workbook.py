#!/usr/bin/env python3
"""Audit an Excel workbook for common formula, security, and data-quality risks."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

from openpyxl import load_workbook

ERROR_RE = re.compile(r"#(?:REF!|DIV/0!|VALUE!|NAME\?|N/A|NULL!|NUM!)")
VOLATILE_RE = re.compile(r"\b(?:INDIRECT|OFFSET|NOW|TODAY|RAND|RANDBETWEEN)\s*\(", re.I)
FORMULA_TEXT_PREFIXES = ("=", "+", "-", "@", "\t", "\r")


def audit_workbook(path: Path, max_findings: int = 200) -> dict:
    keep_vba = path.suffix.lower() == ".xlsm"
    wb = load_workbook(path, data_only=False, read_only=False, keep_vba=keep_vba)
    findings: list[dict] = []

    def add(kind: str, severity: str, location: str, detail: str) -> None:
        if len(findings) < max_findings:
            findings.append(
                {"kind": kind, "severity": severity, "location": location, "detail": detail}
            )

    try:
        if getattr(wb, "vba_archive", None):
            add("macro", "high", "workbook", "Workbook contains VBA/macro archive.")

        if getattr(wb, "_external_links", None):
            add("external_link", "medium", "workbook", "Workbook contains external links.")

        for ws in wb.worksheets:
            if ws.sheet_state != "visible":
                severity = "high" if ws.sheet_state == "veryHidden" else "medium"
                add("hidden_sheet", severity, ws.title, f"Sheet state is {ws.sheet_state}.")

            for row in ws.iter_rows():
                for cell in row:
                    value = cell.value
                    if value is None:
                        continue
                    location = f"{ws.title}!{cell.coordinate}"
                    if cell.data_type == "e" or (isinstance(value, str) and ERROR_RE.search(value)):
                        add("cell_error", "high", location, str(value))
                    if isinstance(value, str) and value.startswith("="):
                        if "[" in value and "]" in value:
                            add("external_formula_ref", "medium", location, value[:300])
                        if ERROR_RE.search(value):
                            add("formula_error_literal", "high", location, value[:300])
                        if VOLATILE_RE.search(value):
                            add("volatile_formula", "low", location, value[:300])
                    elif isinstance(value, str) and value.startswith(FORMULA_TEXT_PREFIXES):
                        add("formula_like_text", "medium", location, value[:300])

        return {
            "file": str(path),
            "finding_count": len(findings),
            "truncated": len(findings) >= max_findings,
            "findings": findings,
        }
    finally:
        wb.close()


def main() -> int:
    if len(sys.argv) not in (2, 3):
        print("Usage: audit_workbook.py <workbook.xlsx|workbook.xlsm> [max_findings]", file=sys.stderr)
        return 2
    path = Path(sys.argv[1]).expanduser().resolve()
    max_findings = int(sys.argv[2]) if len(sys.argv) == 3 else 200
    if not path.exists():
        print(f"File not found: {path}", file=sys.stderr)
        return 1
    print(json.dumps(audit_workbook(path, max_findings=max_findings), indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
