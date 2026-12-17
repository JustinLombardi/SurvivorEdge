# Stage 2a Cleaning: RMSE tables

Differences are new minus baseline (negative is better), in percentage points. 95% interval: paired bootstrap over weeks (2,000 resamples, seed 0).

## S2a-01: Rule: Drop whole weeks with a missing share or moneyline (baseline: rule undone, keep those weeks, dropping only rows that lack a share or moneyline)

- Evaluation rows: tune 2023 (cleaned), 544 rows
- Baseline: BaselineOLS on cleaned data with this rule undone (6715 train rows)
- New: BaselineOLS on fully cleaned data (6654 train rows)
- Kept: Yes (required)

| Metric | Baseline | New | Difference | 95% interval of difference |
|---|---|---|---|---|
| RMSE | 6.314 | 6.314 | +0.0006 | [+0.0002, +0.0009] |
| Top-3 RMSE | 18.099 | 18.102 | +0.0028 | [+0.0021, +0.0036] |
| MAE | 3.237 | 3.238 | +0.0007 | [+0.0005, +0.0009] |

## S2a-02: Rule: Weekly reported total must be 98-102% (baseline: rule undone, no window check)

- Evaluation rows: tune 2023 (cleaned), 544 rows
- Baseline: BaselineOLS on cleaned data with this rule undone (6654 train rows)
- New: BaselineOLS on fully cleaned data (6654 train rows)
- Kept: Yes (required)

| Metric | Baseline | New | Difference | 95% interval of difference |
|---|---|---|---|---|
| RMSE | 6.314 | 6.314 | -0.0000 | [-0.0000, +0.0000] |
| Top-3 RMSE | 18.102 | 18.102 | -0.0000 | [-0.0000, +0.0000] |
| MAE | 3.238 | 3.238 | +0.0000 | [-0.0000, +0.0000] |

## S2a-03: Rule: Rescale each week's shares to 100% (baseline: rule undone, target = raw Yahoo percentage)

- Evaluation rows: tune 2023 (cleaned), 544 rows
- Baseline: BaselineOLS on cleaned data with this rule undone (6654 train rows)
- New: BaselineOLS on fully cleaned data (6654 train rows)
- Kept: Yes (required)

| Metric | Baseline | New | Difference | 95% interval of difference |
|---|---|---|---|---|
| RMSE | 6.315 | 6.314 | -0.0001 | [-0.0002, -0.0000] |
| Top-3 RMSE | 18.103 | 18.102 | -0.0005 | [-0.0007, -0.0003] |
| MAE | 3.238 | 3.238 | -0.0001 | [-0.0002, -0.0001] |

## S2a-04: Rule: Remove projected weeks (2025 Wks 12-18) (baseline: rule undone, projected weeks kept)

- Evaluation rows: tune 2023 (cleaned), 544 rows
- Baseline: BaselineOLS on cleaned data with this rule undone (6654 train rows)
- New: BaselineOLS on fully cleaned data (6654 train rows)
- Kept: Yes (required)

| Metric | Baseline | New | Difference | 95% interval of difference |
|---|---|---|---|---|
| RMSE | 6.314 | 6.314 | -0.0000 | [-0.0000, +0.0000] |
| Top-3 RMSE | 18.102 | 18.102 | -0.0000 | [-0.0000, +0.0000] |
| MAE | 3.238 | 3.238 | +0.0000 | [-0.0000, +0.0000] |

## S2a-05: All cleaning rules together (baseline: every rule undone)

- Evaluation rows: tune 2023 (cleaned), 544 rows
- Baseline: BaselineOLS on integrated, uncleaned data (6715 train rows)
- New: BaselineOLS on fully cleaned data (6654 train rows)
- Kept: Yes (required)

| Metric | Baseline | New | Difference | 95% interval of difference |
|---|---|---|---|---|
| RMSE | 6.314 | 6.314 | +0.0004 | [+0.0002, +0.0007] |
| Top-3 RMSE | 18.100 | 18.102 | +0.0022 | [+0.0016, +0.0028] |
| MAE | 3.238 | 3.238 | +0.0005 | [+0.0004, +0.0007] |

## S2a-06: Training window: train on 2013-2022 (baseline: 2010-2022)

- Evaluation rows: tune 2023 (cleaned), 544 rows
- Baseline: BaselineOLS on cleaned 2010-2022 (6654 train rows)
- New: BaselineOLS on cleaned 2013-2022 (5150 train rows)
- Kept: No

| Metric | Baseline | New | Difference | 95% interval of difference |
|---|---|---|---|---|
| RMSE | 6.314 | 6.325 | +0.0103 | [-0.0012, +0.0213] |
| Top-3 RMSE | 18.102 | 18.167 | +0.0647 | [+0.0386, +0.0908] |
| MAE | 3.238 | 3.252 | +0.0138 | [+0.0068, +0.0215] |

## S2a-07: Training window: train on 2016-2022 (baseline: 2010-2022)

- Evaluation rows: tune 2023 (cleaned), 544 rows
- Baseline: BaselineOLS on cleaned 2010-2022 (6654 train rows)
- New: BaselineOLS on cleaned 2016-2022 (3614 train rows)
- Kept: No

| Metric | Baseline | New | Difference | 95% interval of difference |
|---|---|---|---|---|
| RMSE | 6.314 | 6.289 | -0.0259 | [-0.0788, +0.0306] |
| Top-3 RMSE | 18.102 | 17.824 | -0.2777 | [-0.4029, -0.1559] |
| MAE | 3.238 | 3.181 | -0.0567 | [-0.0919, -0.0244] |

## S2a-08: Training window: train on 2019-2022 (baseline: 2010-2022)

- Evaluation rows: tune 2023 (cleaned), 544 rows
- Baseline: BaselineOLS on cleaned 2010-2022 (6654 train rows)
- New: BaselineOLS on cleaned 2019-2022 (2110 train rows)
- Kept: Yes

| Metric | Baseline | New | Difference | 95% interval of difference |
|---|---|---|---|---|
| RMSE | 6.314 | 6.281 | -0.0333 | [-0.0985, +0.0385] |
| Top-3 RMSE | 18.102 | 17.741 | -0.3612 | [-0.5208, -0.2076] |
| MAE | 3.238 | 3.165 | -0.0729 | [-0.1149, -0.0327] |

## S2a-09: Training window: train on 2021-2022 (baseline: 2010-2022)

- Evaluation rows: tune 2023 (cleaned), 544 rows
- Baseline: BaselineOLS on cleaned 2010-2022 (6654 train rows)
- New: BaselineOLS on cleaned 2021-2022 (1086 train rows)
- Kept: No

| Metric | Baseline | New | Difference | 95% interval of difference |
|---|---|---|---|---|
| RMSE | 6.314 | 6.302 | -0.0128 | [-0.0554, +0.0314] |
| Top-3 RMSE | 18.102 | 17.912 | -0.1901 | [-0.2909, -0.0915] |
| MAE | 3.238 | 3.201 | -0.0375 | [-0.0674, -0.0106] |
