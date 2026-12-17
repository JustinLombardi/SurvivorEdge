# Stage 2a supplementary: each rule added alone

Baseline for every row: BaselineOLS on integrated, uncleaned data (6715 train rows). New: the same data with only that one rule applied. Shows whether rules interact (if the add-alone and leave-one-out effects differ). Eval rows: tune 2023 (cleaned), 544 rows.

| Rule applied alone | Train rows | Metric | Baseline | New | Difference | 95% interval |
|---|---|---|---|---|---|---|
| Drop whole weeks with a missing share or moneyline | 6654 | RMSE | 6.314 | 6.315 | +0.0005 | [+0.0002, +0.0008] |
| Drop whole weeks with a missing share or moneyline | 6654 | Top-3 RMSE | 18.100 | 18.103 | +0.0027 | [+0.0020, +0.0035] |
| Drop whole weeks with a missing share or moneyline | 6654 | MAE | 3.238 | 3.238 | +0.0006 | [+0.0005, +0.0008] |
| Weekly reported total must be 98-102% | 6715 | RMSE | 6.314 | 6.314 | +0.0000 | [+0.0000, +0.0000] |
| Weekly reported total must be 98-102% | 6715 | Top-3 RMSE | 18.100 | 18.100 | +0.0000 | [+0.0000, +0.0000] |
| Weekly reported total must be 98-102% | 6715 | MAE | 3.238 | 3.238 | +0.0000 | [+0.0000, +0.0000] |
| Rescale each week's shares to 100% | 6715 | RMSE | 6.314 | 6.314 | -0.0001 | [-0.0002, -0.0000] |
| Rescale each week's shares to 100% | 6715 | Top-3 RMSE | 18.100 | 18.099 | -0.0007 | [-0.0008, -0.0005] |
| Rescale each week's shares to 100% | 6715 | MAE | 3.238 | 3.237 | -0.0001 | [-0.0002, -0.0001] |
| Remove projected weeks (2025 Wks 12-18) | 6715 | RMSE | 6.314 | 6.314 | +0.0000 | [+0.0000, +0.0000] |
| Remove projected weeks (2025 Wks 12-18) | 6715 | Top-3 RMSE | 18.100 | 18.100 | +0.0000 | [+0.0000, +0.0000] |
| Remove projected weeks (2025 Wks 12-18) | 6715 | MAE | 3.238 | 3.238 | +0.0000 | [+0.0000, +0.0000] |
