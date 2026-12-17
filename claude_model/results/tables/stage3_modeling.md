# Stage 3 Modeling: RMSE tables

Differences are new minus baseline (negative is better), in percentage points. 95% interval: paired bootstrap over weeks (2,000 resamples, seed 0).

## S3-00: Reference: Stage 2 pipeline vs the simple Stage 1 baseline

- Evaluation rows: tune 2023 (cleaned), 544 rows
- Baseline: BaselineOLS, raw moneylines, train 2010-2022
- New: OLS on log(share + 0.1) [wp_week_z + avail_log + week_frac + cum_share]
- Kept: Reference

| Metric | Baseline | New | Difference | 95% interval of difference |
|---|---|---|---|---|
| RMSE | 6.314 | 4.713 | -1.6017 | [-2.4675, -0.8351] |
| Top-3 RMSE | 18.102 | 13.006 | -5.0965 | [-7.6610, -2.7197] |
| MAE | 3.238 | 2.223 | -1.0152 | [-1.3627, -0.7062] |

## S3-01: Softmax over the week, cross-entropy fit

- Evaluation rows: tune 2023 (cleaned), 544 rows
- Baseline: OLS on log(share + 0.1) [wp_week_z + avail_log + week_frac + cum_share]
- New: Softmax (ce) [wp_week_z + avail_log + week_frac + cum_share]
- Kept: Yes

| Metric | Baseline | New | Difference | 95% interval of difference |
|---|---|---|---|---|
| RMSE | 4.713 | 4.477 | -0.2359 | [-0.9041, +0.3840] |
| Top-3 RMSE | 13.006 | 12.460 | -0.5460 | [-2.7776, +1.6180] |
| MAE | 2.223 | 1.829 | -0.3940 | [-0.6063, -0.1909] |

## S3-02: Softmax fitted by squared error in pp

- Evaluation rows: tune 2023 (cleaned), 544 rows
- Baseline: Softmax (ce) [wp_week_z + avail_log + week_frac + cum_share]
- New: Softmax (mse) [wp_week_z + avail_log + week_frac + cum_share]
- Kept: Yes

| Metric | Baseline | New | Difference | 95% interval of difference |
|---|---|---|---|---|
| RMSE | 4.477 | 4.289 | -0.1877 | [-0.2695, -0.1064] |
| Top-3 RMSE | 12.460 | 11.975 | -0.4847 | [-0.6416, -0.3056] |
| MAE | 1.829 | 1.773 | -0.0556 | [-0.0924, -0.0181] |

## S3-03: Add interactions z x avail, z x week, avail x week

- Evaluation rows: tune 2023 (cleaned), 544 rows
- Baseline: Softmax (mse) [wp_week_z + avail_log + week_frac + cum_share]
- New: Softmax (mse) [wp_week_z + avail_log + week_frac + cum_share + z_x_avail + z_x_week + avail_x_week]
- Kept: Yes

| Metric | Baseline | New | Difference | 95% interval of difference |
|---|---|---|---|---|
| RMSE | 4.289 | 4.202 | -0.0868 | [-0.2145, +0.0395] |
| Top-3 RMSE | 11.975 | 11.930 | -0.0451 | [-0.3923, +0.2614] |
| MAE | 1.773 | 1.742 | -0.0314 | [-0.0895, +0.0236] |

## S3-04: Availability as a fixed offset (coefficient 1)

- Evaluation rows: tune 2023 (cleaned), 544 rows
- Baseline: Softmax (mse) [wp_week_z + avail_log + week_frac + cum_share + z_x_avail + z_x_week + avail_x_week]
- New: Softmax (mse) [wp_week_z + week_frac + cum_share + z_x_avail + z_x_week + avail_x_week], offset avail_log (coef 1)
- Kept: Yes

| Metric | Baseline | New | Difference | 95% interval of difference |
|---|---|---|---|---|
| RMSE | 4.202 | 4.146 | -0.0566 | [-0.1132, -0.0058] |
| Top-3 RMSE | 11.930 | 11.790 | -0.1397 | [-0.3091, +0.0145] |
| MAE | 1.742 | 1.703 | -0.0384 | [-0.0882, +0.0061] |

## S3-05: Recency weights, half-life 3 seasons

- Evaluation rows: tune 2023 (cleaned), 544 rows
- Baseline: Softmax (mse) [wp_week_z + week_frac + cum_share + z_x_avail + z_x_week + avail_x_week], offset avail_log (coef 1)
- New: Softmax (mse) [wp_week_z + week_frac + cum_share + z_x_avail + z_x_week + avail_x_week], offset avail_log (coef 1), weights recency_h3
- Kept: Yes

| Metric | Baseline | New | Difference | 95% interval of difference |
|---|---|---|---|---|
| RMSE | 4.146 | 4.019 | -0.1272 | [-0.1927, -0.0601] |
| Top-3 RMSE | 11.790 | 11.428 | -0.3622 | [-0.5743, -0.1657] |
| MAE | 1.703 | 1.685 | -0.0180 | [-0.0423, +0.0078] |

## S3-06: Recency weights, half-life 6 seasons

- Evaluation rows: tune 2023 (cleaned), 544 rows
- Baseline: Softmax (mse) [wp_week_z + week_frac + cum_share + z_x_avail + z_x_week + avail_x_week], offset avail_log (coef 1)
- New: Softmax (mse) [wp_week_z + week_frac + cum_share + z_x_avail + z_x_week + avail_x_week], offset avail_log (coef 1), weights recency_h6
- Kept: No (not the best half-life)

| Metric | Baseline | New | Difference | 95% interval of difference |
|---|---|---|---|---|
| RMSE | 4.146 | 4.068 | -0.0777 | [-0.1179, -0.0374] |
| Top-3 RMSE | 11.790 | 11.573 | -0.2173 | [-0.3451, -0.0991] |
| MAE | 1.703 | 1.690 | -0.0131 | [-0.0280, +0.0026] |

## S3-07: Recency weights, half-life 10 seasons

- Evaluation rows: tune 2023 (cleaned), 544 rows
- Baseline: Softmax (mse) [wp_week_z + week_frac + cum_share + z_x_avail + z_x_week + avail_x_week], offset avail_log (coef 1)
- New: Softmax (mse) [wp_week_z + week_frac + cum_share + z_x_avail + z_x_week + avail_x_week], offset avail_log (coef 1), weights recency_h10
- Kept: No (not the best half-life)

| Metric | Baseline | New | Difference | 95% interval of difference |
|---|---|---|---|---|
| RMSE | 4.146 | 4.095 | -0.0504 | [-0.0765, -0.0242] |
| Top-3 RMSE | 11.790 | 11.649 | -0.1408 | [-0.2254, -0.0634] |
| MAE | 1.703 | 1.694 | -0.0091 | [-0.0188, +0.0010] |

## S3-08: Gradient boosting, 7 leaves x 200 trees

- Evaluation rows: tune 2023 (cleaned), 544 rows
- Baseline: Softmax (mse) [wp_week_z + week_frac + cum_share + z_x_avail + z_x_week + avail_x_week], offset avail_log (coef 1), weights recency_h3
- New: GBM Poisson 7 leaves x 200 trees [wp_week_z + week_frac + cum_share + z_x_avail + z_x_week + avail_x_week + avail_log], weights recency_h3
- Kept: Yes

| Metric | Baseline | New | Difference | 95% interval of difference |
|---|---|---|---|---|
| RMSE | 4.019 | 3.820 | -0.1991 | [-0.8614, +0.2830] |
| Top-3 RMSE | 11.428 | 10.288 | -1.1397 | [-3.4116, +0.5513] |
| MAE | 1.685 | 1.622 | -0.0638 | [-0.2365, +0.0835] |

## S3-09: Gradient boosting, 7 leaves x 500 trees

- Evaluation rows: tune 2023 (cleaned), 544 rows
- Baseline: Softmax (mse) [wp_week_z + week_frac + cum_share + z_x_avail + z_x_week + avail_x_week], offset avail_log (coef 1), weights recency_h3
- New: GBM Poisson 7 leaves x 500 trees [wp_week_z + week_frac + cum_share + z_x_avail + z_x_week + avail_x_week + avail_log], weights recency_h3
- Kept: No (not the best grid point)

| Metric | Baseline | New | Difference | 95% interval of difference |
|---|---|---|---|---|
| RMSE | 4.019 | 3.929 | -0.0893 | [-0.7293, +0.4349] |
| Top-3 RMSE | 11.428 | 10.424 | -1.0038 | [-3.0723, +0.7875] |
| MAE | 1.685 | 1.662 | -0.0229 | [-0.1905, +0.1438] |

## S3-10: Gradient boosting, 15 leaves x 200 trees

- Evaluation rows: tune 2023 (cleaned), 544 rows
- Baseline: Softmax (mse) [wp_week_z + week_frac + cum_share + z_x_avail + z_x_week + avail_x_week], offset avail_log (coef 1), weights recency_h3
- New: GBM Poisson 15 leaves x 200 trees [wp_week_z + week_frac + cum_share + z_x_avail + z_x_week + avail_x_week + avail_log], weights recency_h3
- Kept: No (not the best grid point)

| Metric | Baseline | New | Difference | 95% interval of difference |
|---|---|---|---|---|
| RMSE | 4.019 | 3.890 | -0.1287 | [-0.6927, +0.3245] |
| Top-3 RMSE | 11.428 | 10.562 | -0.8658 | [-2.7788, +0.6849] |
| MAE | 1.685 | 1.624 | -0.0611 | [-0.2156, +0.0854] |

## S3-11: Gradient boosting, 15 leaves x 500 trees

- Evaluation rows: tune 2023 (cleaned), 544 rows
- Baseline: Softmax (mse) [wp_week_z + week_frac + cum_share + z_x_avail + z_x_week + avail_x_week], offset avail_log (coef 1), weights recency_h3
- New: GBM Poisson 15 leaves x 500 trees [wp_week_z + week_frac + cum_share + z_x_avail + z_x_week + avail_x_week + avail_log], weights recency_h3
- Kept: No (not the best grid point)

| Metric | Baseline | New | Difference | 95% interval of difference |
|---|---|---|---|---|
| RMSE | 4.019 | 3.972 | -0.0467 | [-0.6412, +0.4609] |
| Top-3 RMSE | 11.428 | 10.559 | -0.8689 | [-2.7697, +0.8168] |
| MAE | 1.685 | 1.631 | -0.0544 | [-0.2195, +0.1111] |

## S3-12: Stage 3 model before the recency check vs Stage 2 baseline: GBM Poisson 7 leaves x 200 trees [wp_week_z + week_frac + cum_share + z_x_avail + z_x_week + avail_x_week + avail_log], weights recency_h3

- Evaluation rows: tune 2023 (cleaned), 544 rows
- Baseline: OLS on log(share + 0.1) [wp_week_z + avail_log + week_frac + cum_share]
- New: GBM Poisson 7 leaves x 200 trees [wp_week_z + week_frac + cum_share + z_x_avail + z_x_week + avail_x_week + avail_log], weights recency_h3
- Kept: Reference

| Metric | Baseline | New | Difference | 95% interval of difference |
|---|---|---|---|---|
| RMSE | 4.713 | 3.820 | -0.8932 | [-1.4571, -0.4247] |
| Top-3 RMSE | 13.006 | 10.288 | -2.7173 | [-4.7056, -1.1414] |
| MAE | 2.223 | 1.622 | -0.6013 | [-0.8031, -0.4060] |

## S3-13: Recency check: refit without recency weights (drop if within 0.05 RMSE)

- Evaluation rows: tune 2023 (cleaned), 544 rows
- Baseline: GBM Poisson 7 leaves x 200 trees [wp_week_z + week_frac + cum_share + z_x_avail + z_x_week + avail_x_week + avail_log], weights recency_h3
- New: GBM Poisson 7 leaves x 200 trees [wp_week_z + week_frac + cum_share + z_x_avail + z_x_week + avail_x_week + avail_log]
- Kept: No (weights kept)

| Metric | Baseline | New | Difference | 95% interval of difference |
|---|---|---|---|---|
| RMSE | 3.820 | 3.994 | +0.1742 | [+0.0335, +0.3263] |
| Top-3 RMSE | 10.288 | 10.756 | +0.4682 | [-0.1202, +1.0513] |
| MAE | 1.622 | 1.640 | +0.0188 | [-0.0276, +0.0671] |

## S3-14: Final Stage 3 model vs Stage 2 baseline: GBM Poisson 7 leaves x 200 trees [wp_week_z + week_frac + cum_share + z_x_avail + z_x_week + avail_x_week + avail_log], weights recency_h3

- Evaluation rows: tune 2023 (cleaned), 544 rows
- Baseline: OLS on log(share + 0.1) [wp_week_z + avail_log + week_frac + cum_share]
- New: GBM Poisson 7 leaves x 200 trees [wp_week_z + week_frac + cum_share + z_x_avail + z_x_week + avail_x_week + avail_log], weights recency_h3
- Kept: Yes

| Metric | Baseline | New | Difference | 95% interval of difference |
|---|---|---|---|---|
| RMSE | 4.713 | 3.820 | -0.8932 | [-1.4571, -0.4247] |
| Top-3 RMSE | 13.006 | 10.288 | -2.7173 | [-4.7056, -1.1414] |
| MAE | 2.223 | 1.622 | -0.6013 | [-0.8031, -0.4060] |
