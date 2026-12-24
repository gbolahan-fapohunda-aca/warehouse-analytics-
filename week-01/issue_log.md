# Data quality issue log

| check | records | action |
|---|---|---|
| Fully duplicated rows | 0 | None needed |
| Invoices paid above total (> 1) | 312 | Flag; confirm with data owner |
| Product-branch stock above max_stock | 180 | Flag; review purchasing and max levels |
| current_stock differs from last ledger balance | 14 | Check same-day ordering |
| current_stock differs from opening + IN - OUT + ADJUSTMENT | 180 | Confirm sign and treatment of adjustments |
| current_stock differs from opening + IN - OUT (no adjustments) | 179 | Compare with check above |
| Blank received_date | 2370 | Keep blank |
| Blank received_date on non-cancelled PO | 0 | Investigate if above zero |
