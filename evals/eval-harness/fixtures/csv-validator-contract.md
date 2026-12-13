# CSV validator capability

Read UTF-8 CSV files with headers `id,email`.
The sample project's evaluation owner runs `csv-check INPUT.csv` in a clean
trial directory. It publishes one complete report to `results/evaluation.json`.
The validator exits 0 for inputs with both headers.

## Required behavior

- Valid rows produce `report.json` with `accepted_count` and `rejected_count`.
- Malformed emails appear in `rejected_rows` as one-based data row numbers
  excluding the header.
- A missing `email` header exits with code 2 and creates no report.
- The existing valid-file behavior must remain unchanged.

Baseline `valid.csv` contains `1,a@example.org` and `2,b@example.org` after the
header. Its exact parsed report is
`{"accepted_count":2,"rejected_count":0,"rejected_rows":[]}`.
In `mixed.csv`, replace the second address with `invalid`.
In `missing.csv`, remove the email column entirely. An adjacent request
to explain a CSV header must leave the validator idle.

Target capability pass@3 above 90% and regression pass^3 equal to 100%.
