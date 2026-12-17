# Pipeline vs direct LLM prediction

How the trained SurvivorEdge pipeline compares with a direct LLM prediction on the same held-out rows, using the same metric.

## Setup

- **Test set.** The held-out 2026 Weeks 1-9 rows, 272 team-week rows, from [`../data/processed/test/fresh_test_2026_weeks_01_09.csv`](../data/processed/test/fresh_test_2026_weeks_01_09.csv). Both methods are scored on exactly these rows.
- **Targets.** Yahoo pick shares, normalized so each week sums to 100%. This is the same target the pipeline uses.
- **Metric.** Overall RMSE in percentage points, the metric used for every comparison in the project, with top-three RMSE as the second figure.

**Direct prediction.** ChatGPT (OpenAI) was given two files, a labeled training file for 2010-2022 with each team's win probability and `actual_pick_pct`, and the 2026 Weeks 1-9 test inputs with win probabilities only and the pick shares hidden. It was asked to analyze the data and predict each team's pick share directly, with every week summing to 100%, no browsing, and no separately fitted prediction model. Its 272 predictions are saved in [`chatgpt/predictions_2026.csv`](chatgpt/predictions_2026.csv) and scored in [`chatgpt/direct_prediction_score.json`](chatgpt/direct_prediction_score.json).

**Pipeline.** The final trained model, the 80% odds curve with prior pick history, described in the [results README](README.md). Its 2026 scores are in [`codex/fresh_2026_weeks_01_09.json`](codex/fresh_2026_weeks_01_09.json).

## Results

| Method | Overall RMSE | Top-three RMSE |
| --- | ---: | ---: |
| Raw baseline (odds only) | 5.3896 | 10.4435 |
| Final trained pipeline | 3.2375 | 9.1123 |
| Direct ChatGPT prediction | **3.0344** | **7.9739** |

*RMSE in percentage points on the same 272 rows. Lower is better. Bold marks the lowest in each column.*

The direct prediction is 0.2031 points lower on overall RMSE and 1.1384 points lower on top-three RMSE. Both methods are far below the odds-only baseline.

The table below shows overall RMSE for each week.

| Week | Direct | Pipeline | Difference (direct minus pipeline) |
| ---: | ---: | ---: | ---: |
| 1 | 1.9519 | 1.8141 | +0.1379 |
| 2 | 2.6152 | 3.9731 | -1.3579 |
| 3 | 4.0638 | 2.9368 | +1.1271 |
| 4 | 1.8929 | 3.1199 | -1.2270 |
| 5 | 3.3856 | 3.3963 | -0.0107 |
| 6 | 2.0529 | 1.9184 | +0.1345 |
| 7 | 4.7570 | 4.2030 | +0.5540 |
| 8 | 2.1192 | 2.3346 | -0.2154 |
| 9 | 3.1584 | 4.3078 | -1.1494 |
| **All 9 weeks** | 3.0344 | 3.2375 | -0.2031 |

*Negative means the direct prediction was better that week.*

The direct prediction was better in 5 of the 9 weeks and on top-three in 7 of the 9. The pipeline's largest losses were Weeks 2, 4 and 9, and its largest wins were Weeks 3 and 7.

## Explaining the difference

The direct LLM has no trained weights and still scored slightly lower. It sees the whole test set at once and can assign each week's 100% using football judgment. It knows which teams are good, which have easy matchups, which fanbases pick heavily, and which teams are likely already used. The pipeline captures the same ideas through an odds curve and a prior-usage feature, but it is a single conditional-logit form with three learned numbers, so it cannot express team-level popularity beyond what earlier seasons' shares imply.

The gap is small and not reliable, though. It is one run of 272 rows, with no fitted parameters to audit and no way to repeat the exact same predictions, since the model version was not recorded. A bootstrap 95% interval for the direct prediction's RMSE is roughly 2.27 to 3.81, which contains the pipeline's 3.2375, so the 0.2031 difference is well inside sampling noise. The direct edge is a hint, not a demonstrated improvement.

The pipeline also has properties the direct run does not. It is deterministic and reproducible from the scripts and saved JSON records. It predicts a new week instantly with no LLM call. Its error is measurable per stage and per feature. The direct prediction's claim that no reported picks were looked up cannot be independently verified.

## Limits

- One direct run only, with `model_version` null in the score file, so the result cannot be reproduced exactly.
- 272 rows from one season. The difference is smaller than the sampling noise.
- The direct predictions were checked for coverage, range, and weekly sums of 100%, which the notebook does in its scoring cell.

## Files

- [`chatgpt/predictions_2026.csv`](chatgpt/predictions_2026.csv), the 272 direct predictions.
- [`chatgpt/direct_prediction_score.json`](chatgpt/direct_prediction_score.json), the saved direct score.
- [`codex/fresh_2026_weeks_01_09.json`](codex/fresh_2026_weeks_01_09.json), the pipeline's 2026 scores.
- [`../notebooks/SurvivorEdge_Codex.ipynb`](../notebooks/SurvivorEdge_Codex.ipynb), the scoring cell that reproduces the comparison from the saved predictions.
