# Task 1 - Clean transaction records

Simulated retail profitability practice project (fictional data, not a real client).

## Files
| File | Purpose |
|---|---|
| `retail-sales-raw.csv` | Original input, 525 rows x 8 fields. Never modified. |
| `clean_data.py` | Script that reproduces every step. |
| `retail-sales-clean.csv` | Clean output (483 rows). |
| `quarantine.csv` | Rows set aside with a reason (17 rows). |
| `quality-log.csv` | Counts of every change. |
| `validation-tests.csv` | 7 tests (same columns as validation-template.csv): expected, observed, pass_fail, evidence. |

## Workflow (original to output)
1. Read the raw CSV with every column as text, so nothing is silently converted.
2. Remove exact duplicate rows (all 8 fields identical), keeping the first copy. Rows were not removed merely because amounts matched.
3. Trim spaces in text fields and standardise category labels to Electronics, Home, Office, Accessories (the raw file had lowercase variants such as `home`).
4. Quarantine (do not delete) rows with an invalid date or a missing unit_price. Valid dates are real calendar dates in `YYYY-MM-DD`.
5. For clean rows that were not returned, calculate `revenue = quantity x unit_price`. Returned rows (returned = 1) have a blank revenue.
6. Reconcile: clean + duplicates + quarantined = raw row count.

## Results
- Raw rows: 525
- Exact duplicate rows removed: 25
- Quarantined: 17 (10 invalid date, 8 missing unit_price, 1 row has both)
- Category labels standardised: 9
- Clean rows: 483 (483 + 25 + 17 = 525)

## Assumptions and decisions
- A duplicate means all 8 fields are identical. In this file every repeated order_id was also an exact duplicate row.
- Duplicates are removed before quarantine, so a bad row that is also a duplicate is counted once, as a duplicate.
- Missing unit_price rows are quarantined and not filled in, because guessing a price would invent data.
- Invalid dates (the text `invalid-date`) are quarantined, not guessed.
- unit_cost, quantity and returned had no blank or non-numeric values.

## Limitations
- Revenue ignores unit_cost; profit was not asked for in this task.
- Quarantined rows could be recovered if the true price or date becomes available.
- Only the supplied practice file was used; no outside data.

## How to reproduce
Place `clean_data.py` next to `retail-sales-raw.csv` and run `python clean_data.py` (needs pandas).
README (2).md