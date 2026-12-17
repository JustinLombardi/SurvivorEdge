# Stage 2c Feature selection: RMSE tables

Differences are new minus baseline (negative is better), in percentage points. 95% interval: paired bootstrap over weeks (2,000 resamples, seed 0).

## S2c-01: Single: add win_prob (no-vig win probability (absolute level))

- Evaluation rows: tune 2023 (cleaned), 544 rows
- Baseline: OLS on log(share + 0.1), features wp_week_z, train 2010-2022
- New: OLS on log(share + 0.1), features wp_week_z + win_prob, train 2010-2022
- Kept: No

| Metric | Baseline | New | Difference | 95% interval of difference |
|---|---|---|---|---|
| RMSE | 5.277 | 5.314 | +0.0366 | [-0.0211, +0.1027] |
| Top-3 RMSE | 14.306 | 14.425 | +0.1190 | [-0.0820, +0.3403] |
| MAE | 2.438 | 2.467 | +0.0282 | [+0.0001, +0.0604] |

## S2c-02: Single: add win_logit (log-odds of no-vig win probability)

- Evaluation rows: tune 2023 (cleaned), 544 rows
- Baseline: OLS on log(share + 0.1), features wp_week_z, train 2010-2022
- New: OLS on log(share + 0.1), features wp_week_z + win_logit, train 2010-2022
- Kept: No

| Metric | Baseline | New | Difference | 95% interval of difference |
|---|---|---|---|---|
| RMSE | 5.277 | 5.316 | +0.0390 | [+0.0111, +0.0668] |
| Top-3 RMSE | 14.306 | 14.389 | +0.0832 | [+0.0260, +0.1381] |
| MAE | 2.438 | 2.445 | +0.0066 | [-0.0126, +0.0253] |

## S2c-03: Single: add wp_minus_week_max (win probability minus the week's highest)

- Evaluation rows: tune 2023 (cleaned), 544 rows
- Baseline: OLS on log(share + 0.1), features wp_week_z, train 2010-2022
- New: OLS on log(share + 0.1), features wp_week_z + wp_minus_week_max, train 2010-2022
- Kept: No

| Metric | Baseline | New | Difference | 95% interval of difference |
|---|---|---|---|---|
| RMSE | 5.277 | 5.299 | +0.0220 | [-0.0115, +0.0608] |
| Top-3 RMSE | 14.306 | 14.375 | +0.0697 | [-0.0508, +0.2015] |
| MAE | 2.438 | 2.453 | +0.0149 | [-0.0017, +0.0341] |

## S2c-04: Single: add wp_rank (rank of win probability within the week)

- Evaluation rows: tune 2023 (cleaned), 544 rows
- Baseline: OLS on log(share + 0.1), features wp_week_z, train 2010-2022
- New: OLS on log(share + 0.1), features wp_week_z + wp_rank, train 2010-2022
- Kept: No

| Metric | Baseline | New | Difference | 95% interval of difference |
|---|---|---|---|---|
| RMSE | 5.277 | 5.277 | +0.0001 | [-0.0025, +0.0025] |
| Top-3 RMSE | 14.306 | 14.305 | -0.0010 | [-0.0088, +0.0064] |
| MAE | 2.438 | 2.438 | -0.0005 | [-0.0016, +0.0004] |

## S2c-05: Single: add used_frac (share of still-alive entrants who already used the team (survivor-weighted))

- Evaluation rows: tune 2023 (cleaned), 544 rows
- Baseline: OLS on log(share + 0.1), features wp_week_z, train 2010-2022
- New: OLS on log(share + 0.1), features wp_week_z + used_frac, train 2010-2022
- Kept: No

| Metric | Baseline | New | Difference | 95% interval of difference |
|---|---|---|---|---|
| RMSE | 5.277 | 4.896 | -0.3812 | [-0.4687, -0.2898] |
| Top-3 RMSE | 14.306 | 13.461 | -0.8443 | [-1.0560, -0.6277] |
| MAE | 2.438 | 2.300 | -0.1383 | [-0.1927, -0.0880] |

## S2c-06: Single: add cum_share (sum of the team's pick shares in earlier weeks (not survivor-weighted))

- Evaluation rows: tune 2023 (cleaned), 544 rows
- Baseline: OLS on log(share + 0.1), features wp_week_z, train 2010-2022
- New: OLS on log(share + 0.1), features wp_week_z + cum_share, train 2010-2022
- Kept: Yes (selected, step 3)

| Metric | Baseline | New | Difference | 95% interval of difference |
|---|---|---|---|---|
| RMSE | 5.277 | 4.922 | -0.3548 | [-0.4309, -0.2724] |
| Top-3 RMSE | 14.306 | 13.456 | -0.8497 | [-1.0548, -0.6376] |
| MAE | 2.438 | 2.306 | -0.1326 | [-0.1741, -0.0940] |

## S2c-07: Single: add avail_log (log(1 - used_frac + 0.01): availability on the log scale)

- Evaluation rows: tune 2023 (cleaned), 544 rows
- Baseline: OLS on log(share + 0.1), features wp_week_z, train 2010-2022
- New: OLS on log(share + 0.1), features wp_week_z + avail_log, train 2010-2022
- Kept: Yes (selected, step 1)

| Metric | Baseline | New | Difference | 95% interval of difference |
|---|---|---|---|---|
| RMSE | 5.277 | 4.848 | -0.4285 | [-0.5480, -0.3003] |
| Top-3 RMSE | 14.306 | 13.446 | -0.8594 | [-1.1077, -0.6122] |
| MAE | 2.438 | 2.262 | -0.1768 | [-0.2492, -0.1119] |

## S2c-08: Single: add alive_frac (estimated share of entrants still alive)

- Evaluation rows: tune 2023 (cleaned), 544 rows
- Baseline: OLS on log(share + 0.1), features wp_week_z, train 2010-2022
- New: OLS on log(share + 0.1), features wp_week_z + alive_frac, train 2010-2022
- Kept: No

| Metric | Baseline | New | Difference | 95% interval of difference |
|---|---|---|---|---|
| RMSE | 5.277 | 5.278 | +0.0012 | [+0.0005, +0.0021] |
| Top-3 RMSE | 14.306 | 14.308 | +0.0025 | [-0.0002, +0.0064] |
| MAE | 2.438 | 2.439 | +0.0006 | [-0.0001, +0.0013] |

## S2c-09: Single: add strength_sofar (team's mean pre-game win probability in earlier games this season)

- Evaluation rows: tune 2023 (cleaned), 544 rows
- Baseline: OLS on log(share + 0.1), features wp_week_z, train 2010-2022
- New: OLS on log(share + 0.1), features wp_week_z + strength_sofar, train 2010-2022
- Kept: No

| Metric | Baseline | New | Difference | 95% interval of difference |
|---|---|---|---|---|
| RMSE | 5.277 | 5.011 | -0.2658 | [-0.3347, -0.1948] |
| Top-3 RMSE | 14.306 | 13.663 | -0.6425 | [-0.8333, -0.4545] |
| MAE | 2.438 | 2.347 | -0.0909 | [-0.1321, -0.0511] |

## S2c-10: Single: add is_home (home team (0 at neutral sites))

- Evaluation rows: tune 2023 (cleaned), 544 rows
- Baseline: OLS on log(share + 0.1), features wp_week_z, train 2010-2022
- New: OLS on log(share + 0.1), features wp_week_z + is_home, train 2010-2022
- Kept: No

| Metric | Baseline | New | Difference | 95% interval of difference |
|---|---|---|---|---|
| RMSE | 5.277 | 5.596 | +0.3187 | [+0.1630, +0.4776] |
| Top-3 RMSE | 14.306 | 15.206 | +0.9003 | [+0.4838, +1.3296] |
| MAE | 2.438 | 2.566 | +0.1271 | [+0.0686, +0.1850] |

## S2c-11: Single: add div_game (division game)

- Evaluation rows: tune 2023 (cleaned), 544 rows
- Baseline: OLS on log(share + 0.1), features wp_week_z, train 2010-2022
- New: OLS on log(share + 0.1), features wp_week_z + div_game, train 2010-2022
- Kept: No

| Metric | Baseline | New | Difference | 95% interval of difference |
|---|---|---|---|---|
| RMSE | 5.277 | 5.281 | +0.0040 | [-0.0188, +0.0249] |
| Top-3 RMSE | 14.306 | 14.308 | +0.0027 | [-0.0548, +0.0573] |
| MAE | 2.438 | 2.446 | +0.0078 | [-0.0014, +0.0165] |

## S2c-12: Single: add primetime (not a Sunday-afternoon game (Thu/Mon/Sat or night))

- Evaluation rows: tune 2023 (cleaned), 544 rows
- Baseline: OLS on log(share + 0.1), features wp_week_z, train 2010-2022
- New: OLS on log(share + 0.1), features wp_week_z + primetime, train 2010-2022
- Kept: No

| Metric | Baseline | New | Difference | 95% interval of difference |
|---|---|---|---|---|
| RMSE | 5.277 | 5.257 | -0.0200 | [-0.0540, +0.0175] |
| Top-3 RMSE | 14.306 | 14.294 | -0.0118 | [-0.1165, +0.1040] |
| MAE | 2.438 | 2.440 | +0.0013 | [-0.0165, +0.0195] |

## S2c-13: Single: add neutral (neutral-site game)

- Evaluation rows: tune 2023 (cleaned), 544 rows
- Baseline: OLS on log(share + 0.1), features wp_week_z, train 2010-2022
- New: OLS on log(share + 0.1), features wp_week_z + neutral, train 2010-2022
- Kept: No

| Metric | Baseline | New | Difference | 95% interval of difference |
|---|---|---|---|---|
| RMSE | 5.277 | 5.271 | -0.0056 | [-0.0136, -0.0007] |
| Top-3 RMSE | 14.306 | 14.290 | -0.0157 | [-0.0365, -0.0016] |
| MAE | 2.438 | 2.434 | -0.0043 | [-0.0088, -0.0008] |

## S2c-14: Single: add rest_diff (rest days minus opponent's rest days)

- Evaluation rows: tune 2023 (cleaned), 544 rows
- Baseline: OLS on log(share + 0.1), features wp_week_z, train 2010-2022
- New: OLS on log(share + 0.1), features wp_week_z + rest_diff, train 2010-2022
- Kept: No

| Metric | Baseline | New | Difference | 95% interval of difference |
|---|---|---|---|---|
| RMSE | 5.277 | 5.280 | +0.0028 | [-0.0116, +0.0183] |
| Top-3 RMSE | 14.306 | 14.290 | -0.0155 | [-0.0591, +0.0361] |
| MAE | 2.438 | 2.439 | +0.0003 | [-0.0074, +0.0089] |

## S2c-15: Single: add week_frac (week number / weeks in season)

- Evaluation rows: tune 2023 (cleaned), 544 rows
- Baseline: OLS on log(share + 0.1), features wp_week_z, train 2010-2022
- New: OLS on log(share + 0.1), features wp_week_z + week_frac, train 2010-2022
- Kept: Yes (selected, step 2)

| Metric | Baseline | New | Difference | 95% interval of difference |
|---|---|---|---|---|
| RMSE | 5.277 | 5.277 | -0.0001 | [-0.0002, -0.0001] |
| Top-3 RMSE | 14.306 | 14.305 | -0.0003 | [-0.0007, -0.0001] |
| MAE | 2.438 | 2.438 | -0.0001 | [-0.0001, -0.0000] |

## S2c-16: Single: add n_teams (teams playing that week (byes reduce it))

- Evaluation rows: tune 2023 (cleaned), 544 rows
- Baseline: OLS on log(share + 0.1), features wp_week_z, train 2010-2022
- New: OLS on log(share + 0.1), features wp_week_z + n_teams, train 2010-2022
- Kept: No

| Metric | Baseline | New | Difference | 95% interval of difference |
|---|---|---|---|---|
| RMSE | 5.277 | 5.276 | -0.0013 | [-0.0033, +0.0005] |
| Top-3 RMSE | 14.306 | 14.300 | -0.0058 | [-0.0128, +0.0011] |
| MAE | 2.438 | 2.438 | -0.0002 | [-0.0015, +0.0010] |

## S2c-17: Forward step 1: add avail_log (gain 0.4285)

- Evaluation rows: tune 2023 (cleaned), 544 rows
- Baseline: OLS on log(share + 0.1), features wp_week_z, train 2010-2022
- New: OLS on log(share + 0.1), features wp_week_z + avail_log, train 2010-2022
- Kept: Yes

| Metric | Baseline | New | Difference | 95% interval of difference |
|---|---|---|---|---|
| RMSE | 5.277 | 4.848 | -0.4285 | [-0.5480, -0.3003] |
| Top-3 RMSE | 14.306 | 13.446 | -0.8594 | [-1.1077, -0.6122] |
| MAE | 2.438 | 2.262 | -0.1768 | [-0.2492, -0.1119] |

## S2c-18: Forward step 2: add week_frac (gain 0.0915)

- Evaluation rows: tune 2023 (cleaned), 544 rows
- Baseline: OLS on log(share + 0.1), features wp_week_z + avail_log, train 2010-2022
- New: OLS on log(share + 0.1), features wp_week_z + avail_log + week_frac, train 2010-2022
- Kept: Yes

| Metric | Baseline | New | Difference | 95% interval of difference |
|---|---|---|---|---|
| RMSE | 4.848 | 4.757 | -0.0915 | [-0.1133, -0.0676] |
| Top-3 RMSE | 13.446 | 13.254 | -0.1921 | [-0.2366, -0.1441] |
| MAE | 2.262 | 2.223 | -0.0391 | [-0.0526, -0.0273] |

## S2c-19: Forward step 3: add cum_share (gain 0.0441)

- Evaluation rows: tune 2023 (cleaned), 544 rows
- Baseline: OLS on log(share + 0.1), features wp_week_z + avail_log + week_frac, train 2010-2022
- New: OLS on log(share + 0.1), features wp_week_z + avail_log + week_frac + cum_share, train 2010-2022
- Kept: Yes

| Metric | Baseline | New | Difference | 95% interval of difference |
|---|---|---|---|---|
| RMSE | 4.757 | 4.713 | -0.0441 | [-0.1165, +0.0216] |
| Top-3 RMSE | 13.254 | 13.006 | -0.2487 | [-0.4201, -0.0861] |
| MAE | 2.223 | 2.223 | +0.0002 | [-0.0374, +0.0387] |

## S2c-20: Selected set vs baseline: wp_week_z + avail_log + week_frac + cum_share

- Evaluation rows: tune 2023 (cleaned), 544 rows
- Baseline: OLS on log(share + 0.1), features wp_week_z, train 2010-2022
- New: OLS on log(share + 0.1), features wp_week_z + avail_log + week_frac + cum_share, train 2010-2022
- Kept: Yes

| Metric | Baseline | New | Difference | 95% interval of difference |
|---|---|---|---|---|
| RMSE | 5.277 | 4.713 | -0.5641 | [-0.6839, -0.4279] |
| Top-3 RMSE | 14.306 | 13.006 | -1.3001 | [-1.5953, -0.9769] |
| MAE | 2.438 | 2.223 | -0.2156 | [-0.2817, -0.1537] |
