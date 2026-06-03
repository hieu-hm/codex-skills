# Workbook QA Checks

## Structural Review

- List worksheets, dimensions, hidden state, tables, charts, merged ranges, freeze panes, and defined names.
- Check whether workbook has VBA/macros, external links, workbook connections, or hidden/very hidden sheets.
- Confirm the requested output sheets exist and no default blank sheets remain.

## Formula Review

- Scan for formula errors and broken references.
- Search for external workbook references using `[` in formulas.
- Flag volatile functions such as `INDIRECT`, `OFFSET`, `NOW`, `TODAY`, `RAND`, and `RANDBETWEEN` when they affect important outputs.
- Trace or manually inspect high-impact outputs back to source data and assumptions.

## Data Review

- Validate row counts before and after transformations.
- Check duplicate keys, missing required fields, impossible dates, negative values where invalid, and numeric text in amount fields.
- Confirm long identifiers are stored as text.
- Compare summary totals to source totals.

## Visual Review

- Render or screenshot important sheets.
- Fix clipped headers, unreadable number formats, overlapping charts, blank chart series, tiny labels, and low-contrast styling.
- Make dashboard and report sheets usable at normal zoom without requiring the user to resize every column.
