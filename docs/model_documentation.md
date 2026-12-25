# Models
**Demand forecast:** HistGradientBoostingRegressor (depth 3, 200 iterations, seed 42). Inputs: lags 1, 3, 12; 3 and 6 month means; 6 month standard deviation; month. Trained before 2024, tested on 2024 (WAPE 32.4%, against 34.1% for a 6-month average). One-month horizon only.
**Segmentation:** KMeans, 4 clusters on log recency, frequency and monetary value. Tiers are ordered by median spend, so check recency and frequency before acting.
**Safety stock:** 95% service level using demand and lead-time variability.
**Limits:** data ends 2024; stock does not reconcile; no stockout classifier.
