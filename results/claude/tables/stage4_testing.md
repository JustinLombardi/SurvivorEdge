# Stage 4 Testing: RMSE tables

Differences are new minus baseline (negative is better), in percentage points. 95% interval: paired bootstrap over weeks (2,000 resamples, seed 0).

## S4-01: Held-out test 2024: frozen model vs simple baseline

- Evaluation rows: test 2024 (544 rows, 18 weeks)
- Baseline: Simple baseline: OLS on raw moneylines, train 2010-2022
- New: Frozen Stage 3 model: GBM Poisson 7 leaves x 200 trees, recency half-life 3
- Kept: Final (frozen)

| Metric | Baseline | New | Difference | 95% interval of difference |
|---|---|---|---|---|
| RMSE | 5.475 | 3.582 | -1.8929 | [-2.5248, -1.2872] |
| Top-3 RMSE | 15.456 | 8.578 | -6.8780 | [-8.5623, -5.2370] |
| MAE | 2.884 | 1.594 | -1.2901 | [-1.5337, -1.0457] |

## S4-02: Held-out test 2025 Wks 1-11: frozen model vs simple baseline

- Evaluation rows: test 2025 Wks 1-11 (328 rows, 11 weeks)
- Baseline: Simple baseline: OLS on raw moneylines, train 2010-2022
- New: Frozen Stage 3 model: GBM Poisson 7 leaves x 200 trees, recency half-life 3
- Kept: Final (frozen)

| Metric | Baseline | New | Difference | 95% interval of difference |
|---|---|---|---|---|
| RMSE | 5.709 | 3.465 | -2.2443 | [-2.8762, -1.5390] |
| Top-3 RMSE | 16.205 | 9.134 | -7.0717 | [-9.2011, -4.8251] |
| MAE | 3.092 | 1.536 | -1.5557 | [-1.8431, -1.2316] |

## S4-03: Held-out test 2024: frozen model vs end-of-Stage-2 model

- Evaluation rows: test 2024 (544 rows, 18 weeks)
- Baseline: End of Stage 2: OLS on log(share + 0.1) [wp_week_z + avail_log + week_frac + cum_share]
- New: Frozen Stage 3 model: GBM Poisson 7 leaves x 200 trees, recency half-life 3
- Kept: Final (frozen)

| Metric | Baseline | New | Difference | 95% interval of difference |
|---|---|---|---|---|
| RMSE | 3.974 | 3.582 | -0.3920 | [-0.8089, +0.0070] |
| Top-3 RMSE | 11.002 | 8.578 | -2.4244 | [-3.4469, -1.4256] |
| MAE | 1.969 | 1.594 | -0.3751 | [-0.5391, -0.2049] |

## S4-04: Held-out test 2025 Wks 1-11: frozen model vs end-of-Stage-2 model

- Evaluation rows: test 2025 Wks 1-11 (328 rows, 11 weeks)
- Baseline: End of Stage 2: OLS on log(share + 0.1) [wp_week_z + avail_log + week_frac + cum_share]
- New: Frozen Stage 3 model: GBM Poisson 7 leaves x 200 trees, recency half-life 3
- Kept: Final (frozen)

| Metric | Baseline | New | Difference | 95% interval of difference |
|---|---|---|---|---|
| RMSE | 4.239 | 3.465 | -0.7746 | [-1.3413, -0.2281] |
| Top-3 RMSE | 11.936 | 9.134 | -2.8019 | [-4.6707, -1.0593] |
| MAE | 2.075 | 1.536 | -0.5391 | [-0.7709, -0.3218] |

## S4-05: Held-out test 2026 Wks 1-9 (fresh): frozen model vs simple baseline

- Evaluation rows: test 2026 Wks 1-9 (fresh) (272 rows, 9 weeks)
- Baseline: Simple baseline: OLS on raw moneylines, train 2010-2022
- New: Frozen Stage 3 model: GBM Poisson 7 leaves x 200 trees, recency half-life 3
- Kept: Final (frozen)

| Metric | Baseline | New | Difference | 95% interval of difference |
|---|---|---|---|---|
| RMSE | 6.517 | 3.281 | -3.2352 | [-4.3138, -2.0766] |
| Top-3 RMSE | 19.004 | 9.248 | -9.7560 | [-13.5111, -5.6685] |
| MAE | 3.338 | 1.463 | -1.8754 | [-2.3113, -1.4475] |

## S4-06: Held-out test 2026 Wks 1-9 (fresh): frozen model vs end-of-Stage-2 model

- Evaluation rows: test 2026 Wks 1-9 (fresh) (272 rows, 9 weeks)
- Baseline: End of Stage 2: OLS on log(share + 0.1) [wp_week_z + avail_log + week_frac + cum_share]
- New: Frozen Stage 3 model: GBM Poisson 7 leaves x 200 trees, recency half-life 3
- Kept: Final (frozen)

| Metric | Baseline | New | Difference | 95% interval of difference |
|---|---|---|---|---|
| RMSE | 4.373 | 3.281 | -1.0919 | [-1.8267, -0.2871] |
| Top-3 RMSE | 12.503 | 9.248 | -3.2547 | [-5.8424, -0.3873] |
| MAE | 2.128 | 1.463 | -0.6645 | [-0.9526, -0.3783] |
