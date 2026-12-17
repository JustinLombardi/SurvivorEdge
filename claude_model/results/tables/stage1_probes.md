# Stage 1 review: exploratory probes

Not adopted changes. Baseline for every row: BaselineOLS on the cleaned training split (6654 rows). Evaluation rows: tune 2023 (cleaned), 544 rows. Difference = probe minus baseline (negative is better), percentage points. 95% interval: paired bootstrap over weeks.

| Probe | Train rows | Metric | Baseline | Probe | Difference | 95% interval |
|---|---|---|---|---|---|---|
| A. Impute 2017 Wk 4 CHI-GB moneylines from the spread (recovers that week) | 6686 | RMSE | 6.314 | 6.314 | -0.0009 | [-0.0015, -0.0002] |
| A. Impute 2017 Wk 4 CHI-GB moneylines from the spread (recovers that week) | 6686 | Top-3 RMSE | 18.102 | 18.097 | -0.0049 | [-0.0065, -0.0034] |
| A. Impute 2017 Wk 4 CHI-GB moneylines from the spread (recovers that week) | 6686 | MAE | 3.238 | 3.237 | -0.0011 | [-0.0015, -0.0007] |
| B. Keep incomplete weeks, dropping only rows that lack a share or moneyline | 6715 | RMSE | 6.314 | 6.314 | -0.0006 | [-0.0009, -0.0002] |
| B. Keep incomplete weeks, dropping only rows that lack a share or moneyline | 6715 | Top-3 RMSE | 18.102 | 18.099 | -0.0028 | [-0.0036, -0.0021] |
| B. Keep incomplete weeks, dropping only rows that lack a share or moneyline | 6715 | MAE | 3.238 | 3.237 | -0.0007 | [-0.0009, -0.0005] |
| C1. Train on 2016-2022 only | 3614 | RMSE | 6.314 | 6.289 | -0.0259 | [-0.0788, +0.0306] |
| C1. Train on 2016-2022 only | 3614 | Top-3 RMSE | 18.102 | 17.824 | -0.2777 | [-0.4029, -0.1559] |
| C1. Train on 2016-2022 only | 3614 | MAE | 3.238 | 3.181 | -0.0567 | [-0.0919, -0.0244] |
| C2. Train on 2019-2022 only | 2110 | RMSE | 6.314 | 6.281 | -0.0333 | [-0.0985, +0.0385] |
| C2. Train on 2019-2022 only | 2110 | Top-3 RMSE | 18.102 | 17.741 | -0.3612 | [-0.5208, -0.2076] |
| C2. Train on 2019-2022 only | 2110 | MAE | 3.238 | 3.165 | -0.0729 | [-0.1149, -0.0327] |

## Where the baseline's error comes from

- Top-3 rows are 54 of 544 rows but carry **81.6%** of the squared error.
- Mean signed error on top-3 rows: **-14.64 pp** (systematic under-prediction).
- Mean signed error on the other rows: +1.61 pp.

| Week | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Actual top share | 35.8 | 27.0 | 24.3 | 30.0 | 42.4 | 27.8 | 57.6 | 36.4 | 57.3 | 45.6 | 32.9 | 27.3 | 33.0 | 29.1 | 30.8 | 27.1 | 20.2 | 29.9 |
| Predicted top share | 9.3 | 7.9 | 11.8 | 17.3 | 14.8 | 17.6 | 10.7 | 8.7 | 13.9 | 31.2 | 17.1 | 13.0 | 12.5 | 17.0 | 13.6 | 14.4 | 16.0 | 15.9 |
