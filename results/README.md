# Results

This page collects the results for both LLM pipelines in one place: the Codex pipeline in
[`codex/`](codex/) and the Claude pipeline in [`../claude_model/`](../claude_model/). It opens
with the Codex versus Claude recommendation comparison, then covers the reported Codex pipeline
in detail: the baseline, the final model, the effect of each change, and the 2026 test. Codex
numbers come from the JSON files in [`codex/`](codex/), which the scripts in
`codex_model/src/models/` write. Claude numbers come from
[`../claude_model/RESULTS.md`](../claude_model/RESULTS.md) and the records in [`claude/`](claude/).
The method behind each Codex model is described in [`codex/model-comparison.md`](codex/model-comparison.md).

## LLM recommendation comparison

**Short answer.** Codex gave the stronger plan. Starting from the raw baseline of 5.3896 RMSE,
the Codex pipeline finishes at 3.2375 on the frozen 2026 Weeks 1-9 test, a gain of 2.1521 points.
The Claude path finishes at 3.9819, a gain of 1.4077 points. Codex wins by 0.7444 points and keeps
the simpler final model with three learned numbers. Claude's feature-selection step had the larger
incremental gain and its recommendations were used as checks, but the final pipeline follows
Codex.

The table builds both recommendation paths from the same 5.3896 baseline. Delta values are
cumulative changes versus that baseline, and negative values are better. The final column names
the lower score and its margin.

| Stage | Baseline | Codex score | Codex delta vs base | Claude score | Claude delta vs base | Better score |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| 2a Cleaning | 5.3896 | 5.3920 | +0.0023 | 5.3898 | +0.0002 | Claude by 0.0022 |
| 2b Transformation | 5.3896 | 3.7938 | -1.5958 | 4.7861 | -0.6035 | Codex by 0.9923 |
| 2c Feature selection | 5.3896 | 3.2375 | -2.1521 | 3.9819 | -1.4077 | Codex by 0.7444 |

Codex after cleaning is 5.3920, after transformation 3.7938, and after feature selection 3.2375.
Claude after cleaning is 5.3898, after transformation 4.7861, and after feature selection 3.9819.
Claude is lower by 0.0022 after cleaning. Codex is lower by 0.9923 after transformation and by
0.7444 after feature selection. Codex wins the final comparison with 3.2375 versus 3.9819.

### Top-three RMSE by period

The table shows top-three RMSE for the baseline and the final model at each period, the same
breakdown the Summary section reports, with Claude's model added. The baseline is the odds-only
model, the final model is the 80% model with prior pick history, and the Claude model is its
frozen Stage 3 model.

| Period | Baseline top-three | Final top-three | Claude top-three |
| --- | ---: | ---: | ---: |
| 2023 (tuning) | 14.7049 | 10.5494 | 10.2882 |
| 2024 (test) | 12.0087 | 9.2392 | 8.5781 |
| 2025 Weeks 1-11 (test) | 11.4263 | 9.4411 | 9.1337 |
| 2026 Weeks 1-9 (frozen-model test) | 10.4435 | 9.1123 | 9.2482 |

*RMSE in percentage points. Lower is better.*

On the clean 2026 test Codex is lower at 9.1123 versus 9.2482. Claude's frozen model is lower in
the earlier periods, but 2023 was its tuning period, so 2026 is the only clean comparison.

### Stage choices

- **2a Cleaning.** Both effects are negligible and slightly worse than baseline. Claude's score is
  0.0022 lower, but Codex was kept because its rule is stricter and fully audited. Every training
  week is a complete slate and the 277-week audit records each cut.
- **2b Transformation.** Codex gave the largest stage gain in either path at -1.5982 points. Its
  approach is simpler and matches the simulator because margin-adjusted probabilities and shares
  sit on the same 0-100% scale.
- **2c Feature selection.** Claude's step had the larger incremental gain at -0.8042 versus
  -0.5563, but it uses six features. Codex's simpler 80% cutoff plus one prior-history feature
  still finishes lower with the larger cumulative gain.

### Why Codex was selected

- **Larger total improvement.** From the 5.3896 baseline, Codex gains 2.1521 points versus
  Claude at 1.4077 points, a 0.7444 advantage.
- **Lower final score.** Codex finishes at 3.2375 versus Claude at 3.9819. Codex also reports
  9.1123 top-three RMSE on the 2026 test.
- **Simpler final model.** Codex learns three numbers, two slopes for the 80% odds curve and one
  prior-history weight. Claude documents six features plus interaction, recency, and
  gradient-boosting work.
- **Stronger data integrity.** Codex uses whole-week cleaning, separates a reported 0% share from
  a blank, audits 277 weeks and keeps 268 with each cut recorded, removes margin explicitly, and
  uses same-season lagged history.
- **Claude contribution.** Claude's feature-selection step had the larger incremental gain at
  0.8042 versus 0.5563, and its reporting added confidence intervals and independent
  verification. These were adopted as checks rather than as the base plan.

### Claude pipeline

Claude's pipeline lives in [`../claude_model/`](../claude_model/). Its frozen model is a
gradient-boosted Poisson model with 7 leaves and 200 trees and recency weights with a 3-season
half-life, built on within-week win probability, week, prior pick share, availability, and
interaction features. Its result log records each preparation and modeling step with 95%
intervals in [`../claude_model/RESULTS.md`](../claude_model/RESULTS.md). On the 2026 Weeks 1-9
rows its frozen model scores 3.2815 overall and 9.2482 top-three, against Codex at 3.2375 and
9.1123. Codex is lower on both measures. The stage table above tracks each recommendation path
from the 5.3896 baseline, while the frozen model includes the later modeling stages, so the two
figures answer different questions.

Comparison sources are [`codex/cumulative_preparation_comparison.json`](codex/cumulative_preparation_comparison.json),
[`codex/fresh_2026_weeks_01_09.json`](codex/fresh_2026_weeks_01_09.json),
[`../claude_model/RESULTS.md`](../claude_model/RESULTS.md), and [`claude/`](claude/).

## Summary

The final model (80% model with prior pick history) has a lower RMSE than the baseline (odds-only
model) in every period, on both measures.

| Period | Baseline overall RMSE | Final overall RMSE | Change | Baseline top-three RMSE | Final top-three RMSE | Change |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2023 (tuning) | 5.7485 | 4.0525 | -1.6960 | 14.7049 | 10.5494 | -4.1555 |
| 2024 (test) | 4.4399 | 3.6490 | -0.7909 | 12.0087 | 9.2392 | -2.7694 |
| 2025 Weeks 1-11 (test) | 4.1677 | 3.4620 | -0.7057 | 11.4263 | 9.4411 | -1.9852 |
| 2026 Weeks 1-9 (frozen-model test) | 3.7938 | 3.2375 | -0.5563 | 10.4435 | 9.1123 | -1.3311 |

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
| Training (fit the weights) | 2010-2022 | 221 | 6,654 |
| Tuning (choose settings) | 2023 | 18 | 544 |
| Test | 2024 | 18 | 544 |
| Test | 2025 Weeks 1-11 | 11 | 328 |
| Frozen-model test | 2026 Weeks 1-9 | 9 | 272 |

All models are fit on the same training rows and scored on the same rows in each period. Both
pipelines are scored on the same rows: 544 for 2023, 544 for 2024, 328 for 2025 Weeks 1-11, and
272 for 2026 Weeks 1-9. How each data file was made is described in
[`../data/README.md`](../data/README.md).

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
- **Prior pick history:** a weight of -2.0489 on the team's total Yahoo pick share from earlier
  weeks of the same season. At the same odds, teams that many entries have already used draw
  fewer new picks.

Files: [`codex/pick_history_experiment.json`](codex/pick_history_experiment.json) (weights, 2023,
2024 and 2025 RMSE) and [`codex/fresh_2026_weeks_01_09.json`](codex/fresh_2026_weeks_01_09.json)
(2026 RMSE).

## Baseline and improvement

### Cumulative preparation against the raw baseline

Every stage was fitted on 2010-2022 with no L2 penalty and scored on the same 272 team-week rows from 2026 Weeks 1-9 using normalized evaluation targets. RMSE and changes are in percentage points.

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
| Cleaning (drop incomplete weeks) | +0.0010 | +0.0006 | +0.0003 | -0.0012 | Yes |
| Normalization (rescale each week's shares to 100%) | -0.0066 | -0.0039 | -0.0017 | +0.0076 | Yes |
| Transformation (remove the sportsbook margin) | -0.0116 | -0.0001 | -0.0064 | +0.0247 | Yes |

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
| Heavy favorite | -0.0131 | -0.0749 | +0.0008 | | Only one 2023 team was above 90%, too few to judge. Dropped in favor of a lower cutoff. |
| 80% | -0.3140 | -0.2550 | +0.2016 | +0.0722 | Mixed. Kept as the base for the next model. |
| 80% with prior pick history | -1.6960 | -0.7909 | -0.7057 | -0.5563 | Better in every period. **Final model.** |

Adding pick history to the 80% model lowered RMSE by 1.3820 (2023), 0.5359 (2024), 0.9073 (2025)
and 0.6285 (2026) points, the largest improvement of any single change.

Files: [`codex/expanded_pick_share.json`](codex/expanded_pick_share.json),
[`codex/heavy_favorite_experiment.json`](codex/heavy_favorite_experiment.json),
[`codex/monotone_80pct_experiment.json`](codex/monotone_80pct_experiment.json) and
[`codex/pick_history_experiment.json`](codex/pick_history_experiment.json).

## Testing: 2026 Weeks 1-9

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
baseline was better in Weeks 7-9.

## Verification

The reported scores trace back to saved records and can be recomputed.

- **Data checks.** The weekly audit keeps only complete weeks and records every cut. For training it removed two of 223 weeks, 2011 Week 15 and 2017 Week 4. Each week's shares are checked against the 98-102% window and rescaled to 100%, and the sportsbook margin is removed within each game so both sides of a matchup add to 100%.
- **Saved records.** Each model and comparison run is saved as JSON with its scores, and the model files also record weights and row counts. [`codex/fresh_2026_weeks_01_09.json`](codex/fresh_2026_weeks_01_09.json) also stores a SHA256 hash of each model, so the exact model behind each 2026 score can be checked.
- **Recomputed scores.** The submission notebook [`../notebooks/SurvivorEdge_Codex.ipynb`](../notebooks/SurvivorEdge_Codex.ipynb) reloads the saved records and recomputes every cumulative stage score, asserting a match to 1e-7. It also checks that the direct prediction file covers all 272 held-out rows exactly once, stays within 0-100, and sums to 100% each week, then recomputes its RMSE.
- **Held-out discipline.** Weights were frozen before 2026 was scored. 2023 was used only for tuning and 2024-2025 were examined during development, so 2026 Weeks 1-9 is the clean comparison.
- **Second LLM.** The Claude pipeline saves one JSON record per run with scores, 95% intervals, and configs, and its stage reviews list the checks behind each kept change.

### LLM familiarity

ChatGPT and Claude were asked to describe the SurvivorGrid Yahoo dataset before seeing any project files. Neither claimed to recall specific team-week shares.

| LLM | Recognition | Shares recalled | Hidden rows |
| --- | --- | --- | --- |
| ChatGPT | Conceptual only | None claimed | 5 of 5 labeled estimates |
| Claude | Conceptual only | None claimed | 5 of 5 labeled estimates |

The two LLMs' estimates for the five hidden rows, against the actual shares.

| Season | Week | Team | ChatGPT | Claude | Actual |
| ---: | ---: | --- | ---: | ---: | ---: |
| 2023 | 7 | SEA | 24 | 22 | 57.6 |
| 2023 | 1 | BUF | 18 | 3 | 0.8 |
| 2024 | 8 | DET | 42 | 30 | 35.2 |
| 2026 | 1 | BAL | 21 | 6 | 0.8 |
| 2026 | 6 | CHI | 9 | 1 | 0.2 |

A self-report cannot prove what was in a model's training data, but neither LLM claimed knowledge of specific values.

## Limits

- **2024 and 2025 are exploratory.** They had already been examined while the models were being
  developed. Only 2026 was scored after the models were frozen.
- **Locked penalty setting.** Every model uses no L2 penalty. That setting was chosen on 2023
  before RMSE became the project's metric and was kept so the fitted weights stay frozen. A
  moderate penalty would have scored slightly lower on 2023 for some models (decisions 22 and 23
  in the [decision log](../codex_model/docs/Survivor%20Pool%20Decision%20Log.md)).
- **Two LLMs are compared.** The Codex pipeline is in [`codex/`](codex/) and the Claude pipeline
  is in [`../claude_model/`](../claude_model/). The comparison above uses the same 5.3896
  baseline.

## Reproduce

These commands run the Codex pipeline. From the `codex_model` folder, with NumPy installed:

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
