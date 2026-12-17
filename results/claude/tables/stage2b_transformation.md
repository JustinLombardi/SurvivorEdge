# Stage 2b Transformation: RMSE tables

Differences are new minus baseline (negative is better), in percentage points. 95% interval: paired bootstrap over weeks (2,000 resamples, seed 0).

## S2b-01: Round 1, feature transformation alone: moneylines winsorized to +/-500, target share

- Evaluation rows: tune 2023 (cleaned), 544 rows
- Baseline: BaselineOLS, raw moneylines, train 2019-2022
- New: BaselineOLS, moneylines winsorized to +/-500, target share, train 2019-2022
- Kept: No

| Metric | Baseline | New | Difference | 95% interval of difference |
|---|---|---|---|---|
| RMSE | 6.281 | 6.606 | +0.3249 | [-0.0375, +0.7309] |
| Top-3 RMSE | 17.741 | 19.054 | +1.3131 | [+0.3016, +2.4771] |
| MAE | 3.165 | 3.387 | +0.2223 | [+0.0300, +0.4401] |

## S2b-02: Round 1, feature transformation alone: moneylines winsorized to +/-1000, target share

- Evaluation rows: tune 2023 (cleaned), 544 rows
- Baseline: BaselineOLS, raw moneylines, train 2019-2022
- New: BaselineOLS, moneylines winsorized to +/-1000, target share, train 2019-2022
- Kept: No

| Metric | Baseline | New | Difference | 95% interval of difference |
|---|---|---|---|---|
| RMSE | 6.281 | 6.470 | +0.1893 | [+0.0062, +0.5111] |
| Top-3 RMSE | 17.741 | 18.067 | +0.3266 | [-0.2125, +1.3031] |
| MAE | 3.165 | 3.231 | +0.0658 | [-0.0220, +0.2147] |

## S2b-03: Round 1, feature transformation alone: moneylines winsorized to +/-1500, target share

- Evaluation rows: tune 2023 (cleaned), 544 rows
- Baseline: BaselineOLS, raw moneylines, train 2019-2022
- New: BaselineOLS, moneylines winsorized to +/-1500, target share, train 2019-2022
- Kept: No

| Metric | Baseline | New | Difference | 95% interval of difference |
|---|---|---|---|---|
| RMSE | 6.281 | 6.331 | +0.0496 | [-0.0081, +0.1503] |
| Top-3 RMSE | 17.741 | 17.796 | +0.0548 | [-0.1087, +0.3392] |
| MAE | 3.165 | 3.187 | +0.0217 | [-0.0159, +0.0807] |

## S2b-04: Round 1, feature transformation alone: implied probabilities (margin left in), target share

- Evaluation rows: tune 2023 (cleaned), 544 rows
- Baseline: BaselineOLS, raw moneylines, train 2019-2022
- New: BaselineOLS, implied probabilities (margin left in), target share, train 2019-2022
- Kept: No

| Metric | Baseline | New | Difference | 95% interval of difference |
|---|---|---|---|---|
| RMSE | 6.281 | 7.412 | +1.1306 | [+0.7232, +1.5634] |
| Top-3 RMSE | 17.741 | 21.901 | +4.1601 | [+3.0169, +5.3577] |
| MAE | 3.165 | 4.197 | +1.0322 | [+0.8254, +1.2483] |

## S2b-05: Round 1, feature transformation alone: no-vig win probability, target share

- Evaluation rows: tune 2023 (cleaned), 544 rows
- Baseline: BaselineOLS, raw moneylines, train 2019-2022
- New: BaselineOLS, no-vig win probability, target share, train 2019-2022
- Kept: No

| Metric | Baseline | New | Difference | 95% interval of difference |
|---|---|---|---|---|
| RMSE | 6.281 | 6.538 | +0.2571 | [-0.0745, +0.6175] |
| Top-3 RMSE | 17.741 | 19.019 | +1.2779 | [+0.4225, +2.2520] |
| MAE | 3.165 | 3.387 | +0.2216 | [+0.0372, +0.4178] |

## S2b-06: Round 1, feature transformation alone: log-odds of no-vig win probability, target share

- Evaluation rows: tune 2023 (cleaned), 544 rows
- Baseline: BaselineOLS, raw moneylines, train 2019-2022
- New: BaselineOLS, log-odds of no-vig win probability, target share, train 2019-2022
- Kept: No

| Metric | Baseline | New | Difference | 95% interval of difference |
|---|---|---|---|---|
| RMSE | 6.281 | 6.468 | +0.1865 | [-0.0959, +0.4968] |
| Top-3 RMSE | 17.741 | 18.843 | +1.1018 | [+0.3916, +1.9295] |
| MAE | 3.165 | 3.368 | +0.2027 | [+0.0412, +0.3767] |

## S2b-07: Round 1, feature transformation alone: no-vig win probability minus the week's highest, target share

- Evaluation rows: tune 2023 (cleaned), 544 rows
- Baseline: BaselineOLS, raw moneylines, train 2019-2022
- New: BaselineOLS, no-vig win probability minus the week's highest, target share, train 2019-2022
- Kept: No

| Metric | Baseline | New | Difference | 95% interval of difference |
|---|---|---|---|---|
| RMSE | 6.281 | 6.546 | +0.2646 | [-0.0222, +0.5469] |
| Top-3 RMSE | 17.741 | 19.056 | +1.3153 | [+0.6291, +2.0200] |
| MAE | 3.165 | 3.397 | +0.2318 | [+0.0781, +0.3846] |

## S2b-08: Round 1, feature transformation alone: rank of no-vig win probability within the week, target share

- Evaluation rows: tune 2023 (cleaned), 544 rows
- Baseline: BaselineOLS, raw moneylines, train 2019-2022
- New: BaselineOLS, rank of no-vig win probability within the week, target share, train 2019-2022
- Kept: No

| Metric | Baseline | New | Difference | 95% interval of difference |
|---|---|---|---|---|
| RMSE | 6.281 | 6.671 | +0.3899 | [-0.0289, +0.8305] |
| Top-3 RMSE | 17.741 | 19.325 | +1.5840 | [+0.4185, +2.8221] |
| MAE | 3.165 | 3.420 | +0.2547 | [+0.0366, +0.4887] |

## S2b-09: Round 1, feature transformation alone: no-vig win probability standardized within the week, target share

- Evaluation rows: tune 2023 (cleaned), 544 rows
- Baseline: BaselineOLS, raw moneylines, train 2019-2022
- New: BaselineOLS, no-vig win probability standardized within the week, target share, train 2019-2022
- Kept: No (used in pair S2b-13)

| Metric | Baseline | New | Difference | 95% interval of difference |
|---|---|---|---|---|
| RMSE | 6.281 | 6.446 | +0.1648 | [-0.1543, +0.5252] |
| Top-3 RMSE | 17.741 | 18.656 | +0.9148 | [+0.0898, +1.8964] |
| MAE | 3.165 | 3.329 | +0.1636 | [-0.0235, +0.3644] |

## S2b-10: Round 1, target transformation alone: raw moneylines, target log(share + 0.1)

- Evaluation rows: tune 2023 (cleaned), 544 rows
- Baseline: BaselineOLS, raw moneylines, train 2019-2022
- New: BaselineOLS, raw moneylines, target log(share + 0.1), train 2019-2022
- Kept: No (used in pair S2b-13)

| Metric | Baseline | New | Difference | 95% interval of difference |
|---|---|---|---|---|
| RMSE | 6.281 | 7.996 | +1.7147 | [+0.1647, +3.1509] |
| Top-3 RMSE | 17.741 | 21.368 | +3.6270 | [-0.7735, +8.2316] |
| MAE | 3.165 | 3.175 | +0.0100 | [-0.4690, +0.4711] |

## S2b-11: Round 1, target transformation alone: raw moneylines, target log(share + 0.5)

- Evaluation rows: tune 2023 (cleaned), 544 rows
- Baseline: BaselineOLS, raw moneylines, train 2019-2022
- New: BaselineOLS, raw moneylines, target log(share + 0.5), train 2019-2022
- Kept: No

| Metric | Baseline | New | Difference | 95% interval of difference |
|---|---|---|---|---|
| RMSE | 6.281 | 7.187 | +0.9063 | [-0.1475, +2.0289] |
| Top-3 RMSE | 17.741 | 19.758 | +2.0169 | [-0.9557, +5.5446] |
| MAE | 3.165 | 3.143 | -0.0219 | [-0.3250, +0.2746] |

## S2b-12: Round 1, target transformation alone: raw moneylines, target log(share + 1)

- Evaluation rows: tune 2023 (cleaned), 544 rows
- Baseline: BaselineOLS, raw moneylines, train 2019-2022
- New: BaselineOLS, raw moneylines, target log(share + 1), train 2019-2022
- Kept: No

| Metric | Baseline | New | Difference | 95% interval of difference |
|---|---|---|---|---|
| RMSE | 6.281 | 6.893 | +0.6120 | [-0.2195, +1.5732] |
| Top-3 RMSE | 17.741 | 19.204 | +1.4634 | [-0.9760, +4.5250] |
| MAE | 3.165 | 3.122 | -0.0430 | [-0.2770, +0.1902] |

## S2b-13: Round 2, best pair: no-vig win probability standardized within the week, target log(share + 0.1)

- Evaluation rows: tune 2023 (cleaned), 544 rows
- Baseline: BaselineOLS, raw moneylines, train 2019-2022
- New: BaselineOLS, no-vig win probability standardized within the week, target log(share + 0.1), train 2019-2022
- Kept: Yes

| Metric | Baseline | New | Difference | 95% interval of difference |
|---|---|---|---|---|
| RMSE | 6.281 | 5.276 | -1.0054 | [-1.8641, -0.2436] |
| Top-3 RMSE | 17.741 | 14.266 | -3.4745 | [-5.9827, -1.2008] |
| MAE | 3.165 | 2.426 | -0.7396 | [-1.0838, -0.4306] |

## S2b-14: Round 2 pair vs best round 1 single (moneylines winsorized to +/-1500, target share)

- Evaluation rows: tune 2023 (cleaned), 544 rows
- Baseline: BaselineOLS, moneylines winsorized to +/-1500, target share, train 2019-2022
- New: BaselineOLS, no-vig win probability standardized within the week, target log(share + 0.1), train 2019-2022
- Kept: Yes

| Metric | Baseline | New | Difference | 95% interval of difference |
|---|---|---|---|---|
| RMSE | 6.331 | 5.276 | -1.0550 | [-1.8938, -0.3021] |
| Top-3 RMSE | 17.796 | 14.266 | -3.5293 | [-5.9569, -1.2937] |
| MAE | 3.187 | 2.426 | -0.7613 | [-1.1063, -0.4458] |

## S2b-15: Window re-test, kept pipeline: train 2010-2022 (baseline: 2019-2022)

- Evaluation rows: tune 2023 (cleaned), 544 rows
- Baseline: BaselineOLS, no-vig win probability standardized within the week, target log(share + 0.1), train 2019-2022
- New: BaselineOLS, no-vig win probability standardized within the week, target log(share + 0.1), train 2010-2022
- Kept: No

| Metric | Baseline | New | Difference | 95% interval of difference |
|---|---|---|---|---|
| RMSE | 5.276 | 5.277 | +0.0011 | [-0.0187, +0.0240] |
| Top-3 RMSE | 14.266 | 14.306 | +0.0394 | [-0.0201, +0.1050] |
| MAE | 2.426 | 2.438 | +0.0128 | [+0.0038, +0.0223] |

## S2b-16: Window re-test, kept pipeline: train 2013-2022 (baseline: 2019-2022)

- Evaluation rows: tune 2023 (cleaned), 544 rows
- Baseline: BaselineOLS, no-vig win probability standardized within the week, target log(share + 0.1), train 2019-2022
- New: BaselineOLS, no-vig win probability standardized within the week, target log(share + 0.1), train 2013-2022
- Kept: No

| Metric | Baseline | New | Difference | 95% interval of difference |
|---|---|---|---|---|
| RMSE | 5.276 | 5.277 | +0.0012 | [-0.0204, +0.0262] |
| Top-3 RMSE | 14.266 | 14.308 | +0.0420 | [-0.0228, +0.1136] |
| MAE | 2.426 | 2.439 | +0.0138 | [+0.0039, +0.0241] |

## S2b-17: Window re-test, kept pipeline: train 2016-2022 (baseline: 2019-2022)

- Evaluation rows: tune 2023 (cleaned), 544 rows
- Baseline: BaselineOLS, no-vig win probability standardized within the week, target log(share + 0.1), train 2019-2022
- New: BaselineOLS, no-vig win probability standardized within the week, target log(share + 0.1), train 2016-2022
- Kept: No

| Metric | Baseline | New | Difference | 95% interval of difference |
|---|---|---|---|---|
| RMSE | 5.276 | 5.277 | +0.0011 | [-0.0185, +0.0238] |
| Top-3 RMSE | 14.266 | 14.305 | +0.0389 | [-0.0199, +0.1037] |
| MAE | 2.426 | 2.438 | +0.0127 | [+0.0037, +0.0220] |

## S2b-18: Window re-test, kept pipeline: train 2021-2022 (baseline: 2019-2022)

- Evaluation rows: tune 2023 (cleaned), 544 rows
- Baseline: BaselineOLS, no-vig win probability standardized within the week, target log(share + 0.1), train 2019-2022
- New: BaselineOLS, no-vig win probability standardized within the week, target log(share + 0.1), train 2021-2022
- Kept: No

| Metric | Baseline | New | Difference | 95% interval of difference |
|---|---|---|---|---|
| RMSE | 5.276 | 5.276 | +0.0007 | [-0.0006, +0.0019] |
| Top-3 RMSE | 14.266 | 14.273 | +0.0069 | [+0.0032, +0.0105] |
| MAE | 2.426 | 2.426 | +0.0009 | [-0.0000, +0.0017] |

## S2b-19: Decision: switch training window back to 2010-2022 (judgement call overriding the rule's 2019; all starts within 0.0012 RMSE, 3x the training rows)

- Evaluation rows: tune 2023 (cleaned), 544 rows
- Baseline: BaselineOLS, no-vig win probability standardized within the week, target log(share + 0.1), train 2019-2022
- New: BaselineOLS, no-vig win probability standardized within the week, target log(share + 0.1), train 2010-2022
- Kept: Yes (team decision)

| Metric | Baseline | New | Difference | 95% interval of difference |
|---|---|---|---|---|
| RMSE | 5.276 | 5.277 | +0.0011 | [-0.0187, +0.0240] |
| Top-3 RMSE | 14.266 | 14.306 | +0.0394 | [-0.0201, +0.1050] |
| MAE | 2.426 | 2.438 | +0.0128 | [+0.0038, +0.0223] |
