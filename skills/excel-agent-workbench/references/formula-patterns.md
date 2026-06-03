# Formula Patterns

## Safer Defaults

- Use bounded ranges, Excel tables, or named ranges instead of full-column references.
- Wrap optional-input formulas with guards:
  - `=IF(COUNTA(A2:C2)=0,"",calculation)`
  - `=IFERROR(calculation,"Check inputs")` only when the error is user-facing; do not hide errors in audit/check sheets.
- Use `XLOOKUP` with explicit fallback text for modern workbooks:
  - `=XLOOKUP(key,lookup_col,return_col,"Not found")`
- Use `INDEX`/`MATCH` for wider compatibility:
  - `=INDEX(return_col,MATCH(key,lookup_col,0))`
- Use `SUMIFS`, `COUNTIFS`, and `AVERAGEIFS` for auditable summary tables.

## Model Structure

- Inputs: assumptions, scenario toggles, source controls.
- Calculations: formulas only, grouped by business logic.
- Outputs: KPIs, charts, and user-facing summaries.
- Checks: balance checks, row counts, source totals, duplicate keys, missing mappings, negative/invalid value checks.

## Common Checks

- Source total reconciliation: `=SUM(source_range)-SUM(model_range)`
- Duplicate keys: `=COUNTIF(key_range,key_cell)>1`
- Missing lookup: `=COUNTIF(lookup_range,key_cell)=0`
- Date sequence: `=next_date>EOMONTH(prior_date,0)`
- Margin sanity: `=AND(margin>=0,margin<=1)`

## Formula Injection Guard

When writing user-provided or external text into Excel/CSV, write it as text and prefix a single quote if it begins with:

```text
=-@<tab><carriage return>
```

Do this only for untrusted text fields. Do not escape intentional formulas created by the agent.
