# Stage 1 Integration: RMSE tables

Differences are new minus baseline (negative is better), in percentage points. 95% interval: paired bootstrap over weeks (2,000 resamples, seed 0).

## S1-01: Reconcile team codes (LAR->LA, WSH->WAS) before joining; baseline = naive exact-code join

- Evaluation rows: tune 2023 (cleaned), 544 rows
- Baseline: BaselineOLS trained on naive exact-code join (3236 train rows)
- New: BaselineOLS trained on reconciled join (6654 train rows)
- Kept: Yes (required)

| Metric | Baseline | New | Difference | 95% interval of difference |
|---|---|---|---|---|
| RMSE | 6.345 | 6.314 | -0.0306 | [-0.0588, -0.0016] |
| Top-3 RMSE | 18.277 | 18.102 | -0.1747 | [-0.2418, -0.1078] |
| MAE | 3.275 | 3.238 | -0.0372 | [-0.0569, -0.0195] |
