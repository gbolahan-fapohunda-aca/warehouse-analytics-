# Week 9: Forecasting and stock risk

Holdout test on 2024, weighted absolute percentage error (lower is better):


| model | WAPE_pct |
|---|---|
| Last month | 44.65 |
| 6-month average | 34.05 |
| Gradient boosting | 32.44 |


Used for forecast (January 2025): Gradient boosting.

Product-branch records at risk: 0. Lowest months of cover, surge case: 459.

Stockout classifier: not trained. The ledger has 0 rows at or below zero balance, so there are too few stockout events to learn from. Risk is assessed from cover and lead time instead.
