# Results

This page collects every result of the Codex pipeline in one place: the baseline, the final
model, the effect of each change, and the 2026 test. Every number comes from the JSON files in
[`codex/`](codex/), which the scripts in `codex_model/src/models/` write. The method behind each
model is described in [`codex/model-comparison.md`](codex/model-comparison.md).

## Summary

The final model (80% model with prior pick history) has a lower RMSE than the baseline (odds-only
model) in every period, on both measures.

| Period | Baseline overall RMSE | Final overall RMSE | Change | Baseline top-three RMSE | Final top-three RMSE | Change |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2023 (tuning) | 5.7485 | 4.0525 | −1.6960 | 14.7049 | 10.5494 | −4.1555 |
| 2024 (test) | 4.4399 | 3.6490 | −0.7909 | 12.0087 | 9.2392 | −2.7694 |
| 2025 Weeks 1–11 (test) | 4.1677 | 3.4620 | −0.7057 | 11.4263 | 9.4411 | −1.9852 |
| 2026 Weeks 1–9 (frozen-model test) | 3.7938 | 3.2375 | −0.5563 | 10.4435 | 9.1123 | −1.3311 |

*RMSE in percentage points. Lower is better. A negative change means the final model is better.*

2026 is the clean test: both models were frozen before any 2026 week was scored. 2024 and 2025
had already been looked at while the models were being developed, so their results are
exploratory.

## Metric

Every comparison uses root mean squared error (RMSE) in percentage points between the predicted
and the actual Yahoo pick share of each team in each week.

- **Overall RMSE:** every team in every week.
- **Top-three RMSE:** only the three teams with the highest actual pick share each week. These
  are the popular picks, where most of the error and most of the decisions are.

## Data splits

| Use | Seasons | Weeks | Team-week rows |
| --- | --- | ---: | ---: |
| Training (fit the weights) | 2010–2022 | 221 | 6,654 |
| Tuning (choose settings) | 2023 | 18 | 544 |
| Test | 2024 | 18 | 544 |
| Test | 2025 Weeks 1–11 | 11 | 328 |
| Frozen-model test | 2026 Weeks 1–9 | 9 | 272 |

All models are fit on the same training rows and scored on the same rows in each period. How
each data file was made is described in [`../data/README.md`](../data/README.md).

## Baseline model

**Odds-only conditional logit.** The only input is each team's chance of winning its game, taken
from the closing moneylines with the sportsbook margin removed. Each team's score is
11.5051 × win probability. A softmax across the week's teams turns the scores into predicted pick
shares that add up to 100%, so bigger favorites get more of the picks.

Files: [`codex/odds_only_baseline.json`](codex/odds_only_baseline.json) (weight and 2023 RMSE)
and [`codex/held_out_comparison.json`](codex/held_out_comparison.json) (2024 and 2025 RMSE).

## Final model

**80% model with prior pick history.** It keeps the conditional logit form and changes the score
in two ways:

- **Two win-probability slopes:** 14.1984 up to an 80% win probability and 8.2233 for the part
  above 80%. Both slopes are kept at zero or above, so better odds never lower a team's
  predicted share.
- **Prior pick history:** a weight of −2.0489 on the team's total Yahoo pick share from earlier
  weeks of the same season. At the same odds, teams that many entries have already used draw
  fewer new picks.

Files: [`codex/pick_history_experiment.json`](codex/pick_history_experiment.json) (weights, 2023,
2024 and 2025 RMSE) and [`codex/fresh_2026_weeks_01_09.json`](codex/fresh_2026_weeks_01_09.json)
(2026 RMSE).

## Baseline and improvement

### Cumulative preparation against the raw baseline

Every stage was fitted on 2010–2022 with no L2 penalty and scored on the same 272 team-week rows from 2026 Weeks 1–9 using normalized evaluation targets. RMSE and changes are in percentage points.

- **Before preparation.** Join the raw sources, use each team's signed American closing moneyline as the single feature, and fit to the reported Yahoo shares. Keep partial weeks and skip rows missing that team's odds or pick share, since those rows cannot be fitted.
- **After cleaning.** Apply the existing whole-week audit and keep only complete, usable weeks.
- **After transformation.** Convert moneylines to implied probabilities, remove the sportsbook margin, and normalize training pick shares within each week.
- **After feature selection.** Refit the chosen model with the 80% odds cutoff and prior pick history from the same season. The history feature uses only weeks before the prediction week.

| Stage | Training weeks | Training rows | Raw baseline RMSE | Stage RMSE | Change from raw baseline |
| --- | ---: | ---: | ---: | ---: | ---: |
| Before preparation | 223 | 6715 | 5.3896 | 5.3896 | 0.0000 |
| After cleaning | 221 | 6654 | 5.3896 | 5.3920 | +0.0023 |
| After transformation | 221 | 6654 | 5.3896 | 3.7938 | -1.5958 |
| After feature selection | 221 | 6654 | 5.3896 | 3.2375 | -2.1521 |

The transformation and feature selection rows reproduce the saved odds-only and final model scores. The feature selection row measures the combined effect of the 80% odds curve and prior pick history. The comparisons in the next subsection measure changes one at a time.

Run `python codex_model/src/models/compare_preparation_stages.py` from the repo root. See the [saved stage scores and weights](codex/cumulative_preparation_comparison.json).

### Data preparation

Each step was measured by fitting the baseline model with and without that step, keeping the
other steps the same. Every version is scored on the same cleaned and normalized rows.

| Step | 2023 | 2024 | 2025 | 2026 | Kept? |
| --- | ---: | ---: | ---: | ---: | --- |
| Cleaning (drop incomplete weeks) | +0.0010 | +0.0006 | +0.0003 | −0.0012 | Yes |
| Normalization (rescale each week's shares to 100%) | −0.0066 | −0.0039 | −0.0017 | +0.0076 | Yes |
| Transformation (remove the sportsbook margin) | −0.0116 | −0.0001 | −0.0064 | +0.0247 | Yes |

*Change in overall RMSE from adding the step, in percentage points. Negative is better.*

All three effects are smaller than 0.03 points, and their direction changes from period to
period. The steps are kept for correctness rather than accuracy:

- **Cleaning:** removed only two of 223 training weeks (2011 Week 15 had a missing pick share and
  2017 Week 4 had missing moneylines). Keeping only complete weeks means every training week
  includes every team that played.
- **Normalization:** the softmax predicts shares that add up to exactly 100%, so the target has
  to add up to 100% too. Reported weekly totals ranged from 98.4% to 101.4%.
- **Margin removal:** the simulator needs the two teams' win probabilities in each game to add
  up to 100%.

Before and after numbers for each step: [`codex/cleaning_comparison.json`](codex/cleaning_comparison.json),
[`codex/normalization_comparison.json`](codex/normalization_comparison.json) and
[`codex/margin_removal_comparison.json`](codex/margin_removal_comparison.json).

### Feature selection and modeling

| Model | Change from the model before it | 2023 | 2024 | 2025 | 2026 |
| --- | --- | ---: | ---: | ---: | ---: |
| Odds-only (baseline) | | 5.7485 | 4.4399 | 4.1677 | 3.7938 |
| Expanded | Adds home field and team strength (SRS) | 5.9517 | 4.4500 | 4.1899 | |
| Heavy favorite | Adds an extra effect above 90% win probability | 5.7354 | 4.3650 | 4.1684 | |
| 80% | Separate slope above 80% win probability | 5.4345 | 4.1849 | 4.3693 | 3.8660 |
| **80% with prior pick history (final)** | Adds each team's earlier pick share that season | **4.0525** | **3.6490** | **3.4620** | **3.2375** |

*Overall RMSE in percentage points. The expanded and heavy-favorite models were not carried
forward, so they were never scored on 2026.*

Change compared with the baseline:

| Model | 2023 | 2024 | 2025 | 2026 | Result |
| --- | ---: | ---: | ---: | ---: | --- |
| Expanded | +0.2032 | +0.0101 | +0.0222 | | Worse in every period. Dropped. |
| Heavy favorite | −0.0131 | −0.0749 | +0.0008 | | Only one 2023 team was above 90%, too few to judge. Dropped in favor of a lower cutoff. |
| 80% | −0.3140 | −0.2550 | +0.2016 | +0.0722 | Mixed. Kept as the base for the next model. |
| 80% with prior pick history | −1.6960 | −0.7909 | −0.7057 | −0.5563 | Better in every period. **Final model.** |

Adding pick history to the 80% model lowered RMSE by 1.3820 (2023), 0.5359 (2024), 0.9073 (2025)
and 0.6285 (2026) points, the largest improvement of any single change.

Files: [`codex/expanded_pick_share.json`](codex/expanded_pick_share.json),
[`codex/heavy_favorite_experiment.json`](codex/heavy_favorite_experiment.json),
[`codex/monotone_80pct_experiment.json`](codex/monotone_80pct_experiment.json) and
[`codex/pick_history_experiment.json`](codex/pick_history_experiment.json).

## Testing: 2026 Weeks 1–9

The 80% model and the final model were frozen before 2026 was scored. The baseline was already
fitted and was added as a comparison on the same weeks. The final model uses Yahoo shares from
earlier 2026 weeks only.

| Week | Baseline | 80% | Final |
| ---: | ---: | ---: | ---: |
| 1 | 2.5944 | 2.1264 | **1.8141** |
| 2 | 4.4700 | 4.3743 | **3.9731** |
| 3 | 3.8198 | 3.9685 | **2.9368** |
| 4 | 4.3657 | 4.4080 | **3.1199** |
| 5 | 5.2866 | 4.9806 | **3.3963** |
| 6 | 4.1016 | 4.6758 | **1.9184** |
| 7 | **2.5517** | 2.9004 | 4.2030 |
| 8 | **2.0139** | 2.7416 | 2.3346 |
| 9 | **3.5495** | 3.5602 | 4.3078 |
| **All 9 weeks** | 3.7938 | 3.8660 | **3.2375** |

*Overall RMSE in percentage points. Bold marks the lowest in each row.*

The final model was better in six of the nine weeks and over the nine weeks as a whole. The
baseline was better in Weeks 7–9.

## Limits

- **2024 and 2025 are exploratory.** They had already been examined while the models were being
  developed. Only 2026 was scored after the models were frozen.
- **Locked penalty setting.** Every model uses no L2 penalty. That setting was chosen on 2023
  before RMSE became the project's metric and was kept so the fitted weights stay frozen. A
  moderate penalty would have scored slightly lower on 2023 for some models (decisions 22 and 23
  in the [decision log](../codex_model/docs/Survivor%20Pool%20Decision%20Log.md)).
- **One LLM so far.** These are the Codex pipeline's results. A second LLM's results would go in
  a folder next to [`codex/`](codex/).

## Reproduce

From the `codex_model` folder, with NumPy installed:

```
python src/models/train_odds_baseline.py
python src/models/train_expanded_model.py
python src/models/train_heavy_favorite_model.py
python src/models/train_monotone_favorite_model.py
python src/models/train_pick_history_model.py
python src/models/evaluate_fresh_2026.py
python src/models/compare_cleaning.py
python src/models/compare_normalization.py
python src/models/compare_margin_removal.py
```
