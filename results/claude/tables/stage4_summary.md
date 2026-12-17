# Stage 4 summary: same three models on the tuning set and both test sets

2023 was used for every tuning choice; 2024 and 2025 Wks 1-11 were scored once, after freezing. All models trained on cleaned 2010-2022. pp.

| Evaluation set | Model | RMSE | Top-3 RMSE | MAE | Rows | Weeks |
|---|---|---|---|---|---|---|
| tune 2023 (cleaned, used for tuning) | Simple baseline: OLS on raw moneylines, train 2010-2022 | 6.314 | 18.102 | 3.238 | 544 | 18 |
| tune 2023 (cleaned, used for tuning) | End of Stage 2: OLS on log(share + 0.1) [wp_week_z + avail_log + week_frac + cum_share] | 4.713 | 13.006 | 2.223 | 544 | 18 |
| tune 2023 (cleaned, used for tuning) | Frozen Stage 3 model: GBM Poisson 7 leaves x 200 trees, recency half-life 3 | 3.820 | 10.288 | 1.622 | 544 | 18 |
| test 2024 | Simple baseline: OLS on raw moneylines, train 2010-2022 | 5.475 | 15.456 | 2.884 | 544 | 18 |
| test 2024 | End of Stage 2: OLS on log(share + 0.1) [wp_week_z + avail_log + week_frac + cum_share] | 3.974 | 11.002 | 1.969 | 544 | 18 |
| test 2024 | Frozen Stage 3 model: GBM Poisson 7 leaves x 200 trees, recency half-life 3 | 3.582 | 8.578 | 1.594 | 544 | 18 |
| test 2025 Wks 1-11 | Simple baseline: OLS on raw moneylines, train 2010-2022 | 5.709 | 16.205 | 3.092 | 328 | 11 |
| test 2025 Wks 1-11 | End of Stage 2: OLS on log(share + 0.1) [wp_week_z + avail_log + week_frac + cum_share] | 4.239 | 11.936 | 2.075 | 328 | 11 |
| test 2025 Wks 1-11 | Frozen Stage 3 model: GBM Poisson 7 leaves x 200 trees, recency half-life 3 | 3.465 | 9.134 | 1.536 | 328 | 11 |
| test 2026 Wks 1-9 (fresh) | Simple baseline: OLS on raw moneylines, train 2010-2022 | 6.517 | 19.004 | 3.338 | 272 | 9 |
| test 2026 Wks 1-9 (fresh) | End of Stage 2: OLS on log(share + 0.1) [wp_week_z + avail_log + week_frac + cum_share] | 4.373 | 12.503 | 2.128 | 272 | 9 |
| test 2026 Wks 1-9 (fresh) | Frozen Stage 3 model: GBM Poisson 7 leaves x 200 trees, recency half-life 3 | 3.281 | 9.248 | 1.463 | 272 | 9 |
