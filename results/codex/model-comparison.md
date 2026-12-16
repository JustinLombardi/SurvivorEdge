# Pick-share model comparison

Both models predict the percentage of Yahoo entries that pick each NFL team. The comparison tests whether home field and team strength improve predictions beyond closing odds alone.

## Inputs and fitted weights

| Field | Odds-only baseline | Expanded model | Definition |
| --- | --- | --- | --- |
| `win_probability` | Yes | Yes | Convert both closing moneylines to implied probabilities, then divide each by their sum. The two probabilities add to 100% within the game. |
| `is_home` | | Yes | Home status from the schedule. Use 1 for the home team and 0 for the away team. Use 0 for both teams at a neutral site. |
| `srs_difference` | | Yes | Team SRS minus opponent SRS, in points. Use games played in earlier weeks of the same season. Set the difference to zero in Week 1. |
| `normalized_pick_pct` | Target | Target | Yahoo's reported team pick share after rescaling the week's shares to 100%. |

Fit one weight per input. For each team, multiply each input by its learned weight and sum the results. Apply softmax across the week's teams to produce pick shares that sum to 100%. Fit both models using cross-entropy against the normalized Yahoo shares, with each training week weighted equally.

Use closing odds for this benchmark. Each game's odds come from its own close. See the [data rules](../../codex_model/docs/data-rules.md) for eligibility and normalization.

## Data splits

| Purpose | Seasons | Verified weeks | Team-week rows |
| --- | --- | ---: | ---: |
| Learn the weights | 2010–2022 | 221 | 6,654 |
| Choose regularization | 2023 | 18 | 544 |
| Final test | 2024 | 18 | 544 |
| Final test | 2025 Weeks 1–11 | 11 | 328 |

Use the full 2010–2022 training file. It already includes the initial 2021–2022 batch. Use the same weeks for both models. See the [weekly audit](../../data/audits/weekly_audit_2010_2025.csv) for coverage and exclusions.

## What to record for each run

- **Data.** Record the input files, week and row counts, and any changes to exclusions.
- **Feature definitions.** Record the feature units, neutral-site coding, and any scaling applied. If you scale an input, fit the scaling on the training data and reuse it on tuning and test data.
- **Regularization.** Record the exact penalty type and strengths used for the no, light, and moderate settings. For each model, log the 2023 overall error for every setting and choose the setting with the lowest error. Every saved model uses the no-penalty setting, locked on 2023; see the note under What to report. Freeze the choices before final testing.
- **Fitted model.** Record the learned weights, the optimizer settings, and whether fitting converged. Record a random seed if the fitting procedure uses randomness.

## What to report

Use **root mean squared error (RMSE) in percentage points** across team-week rows as the primary metric. The course requires RMSE for regression, and every model comparison in this project uses it. RMSE squares each error before averaging, so it weighs large misses more heavily. That suits this problem: most teams in a week draw almost no picks and are easy to predict, while the costly errors are on the popular teams that drive the simulator's recommendations. Lower is better.

Also report RMSE restricted to the three teams with the highest observed shares each week. Evaluate all models on the same rows and report each test period separately.

**Penalty selection.** Every model uses the no-penalty setting, which was locked on 2023 before RMSE became the project's only metric. It stays locked so the fitted weights and the frozen 2026 test stay unchanged. Under RMSE, the 2023 tuning season would have favored stronger penalties for most models, but the effect on test error is small. For the best model, 2026 overall RMSE is 3.24 pp with the kept weights and 3.25 pp with RMSE-selected weights.

| Test period | Model | Selected penalty | Overall RMSE (pp) | Top-three RMSE (pp) |
| --- | --- | --- | ---: | ---: |
| 2024 | Odds-only baseline | None | 4.4399 | 12.0087 |
| 2024 | Expanded | None | 4.4500 | 12.1188 |
| 2025 Weeks 1–11 | Odds-only baseline | None | 4.1677 | 11.4263 |
| 2025 Weeks 1–11 | Expanded | None | 4.1899 | 11.5570 |

Keep the 2024 Week 8 demo as an example from the test set. Use the full eligible test periods to compare model performance.

## Run the odds-only baseline

From the `codex_model` folder, run:

```powershell
python src/models/train_odds_baseline.py
```

The script reads the training and tuning rows from the local SQLite database. To use Railway, open the private tunnel described in the [database guide](../../codex_model/docs/database.md), install Psycopg, and pass `--railway`.

The baseline uses win probability as a fraction from 0 to 1. It tries L2 strengths of `0`, `0.0001`, and `0.001` on the single weight, then records 2023 RMSE for every penalty setting and keeps the locked no-penalty setting. The fitted weight and validation results are saved in [odds_only_baseline.json](odds_only_baseline.json). The script reads the 2010–2022 and 2023 splits only.

## Run the expanded model and held-out comparison

With NumPy installed, run from the `codex_model` folder:

```powershell
python src/models/train_expanded_model.py
```

The script reads the same local database as the baseline. Use `--railway` with the private tunnel and Psycopg to read the Railway view. The comparison uses the baseline weight already saved in `results/codex/odds_only_baseline.json`.

The expanded fit divides SRS difference by 10 so the penalty acts on SRS in units of ten points. The saved weights are converted back to the original feature units. The script records 2023 RMSE for every penalty setting and keeps the locked no-penalty setting, writes the [expanded model](expanded_pick_share.json), and then evaluates both locked models on the held-out weeks. See [held-out comparison results](held_out_comparison.json) for the exact scores.

## Exploratory heavy-favorite model

Run `python src/models/train_heavy_favorite_model.py` with NumPy installed. The model adds a second term to the odds-only score. That term is zero at or below 90% estimated game win probability and increases by the amount above 90% before applying its learned weight. The fitted weight can be positive or negative. Softmax still allocates 100% of the picks across the week.

The extra input is divided by 0.05 when fitting so the L2 penalty acts on changes of five percentage points above the cutoff. The saved weights use the original probability units. The script fits on 2010–2022 and records 2023 RMSE for every penalty setting and keeps the locked no-penalty setting. The 2024 and 2025 comparisons reuse previously examined test periods and are exploratory. See [the experiment results](heavy_favorite_experiment.json) for sample counts and errors.

## Exploratory 80% model

Run `python src/models/train_monotone_favorite_model.py` with NumPy installed. The popularity score uses one slope up to an 80% estimated win probability and a separate slope for the portion above 80%. Both slopes are constrained to be nonnegative, so a higher win probability can increase a team's predicted pick share or leave it unchanged when the other teams' inputs stay fixed.

The above-cutoff input is divided by 0.10 when fitting. The saved slopes use the original probability units. The script fits on 2010–2022 and records 2023 RMSE for every penalty setting and keeps the locked no-penalty setting. The 2024 and 2025 results are exploratory because those periods have already been examined. See the [80% experiment results](monotone_80pct_experiment.json) for RMSE and the number of teams above the cutoff.

## Exploratory model with prior pick history

Run `python src/models/train_pick_history_model.py` with NumPy installed. It keeps the nonnegative odds slopes at the 80% cutoff and learns one additional weight for a team's cumulative normalized Yahoo pick share in earlier usable weeks of the same season. The total starts at zero each season. The current week's share enters the history only after that week's inputs have been built.

Prior pick share is a proxy for team usage across Yahoo entries. The model uses the observed history available from the audited data. It estimates popularity for the full weekly slate.

The script fits on 2010–2022, records 2023 RMSE for every penalty setting and keeps the locked no-penalty setting, and compares the result with the saved 80% model. The 2024 and 2025 results are exploratory because those seasons have already been examined. See the [pick-history experiment results](pick_history_experiment.json) for the coefficients and RMSE.

## Fresh test on 2026 Weeks 1–9

The 80% odds-only model and the pick-history model were frozen before scoring 2026. The original odds-only baseline was already fitted and was added later as a comparison on the same weeks. All nine completed weeks as of November 11, 2026 passed the existing audit, covering 136 games and 272 team-week rows. The pick-history model uses Yahoo shares from earlier 2026 weeks only. Each model keeps its own previously fitted odds slopes.

| Model | Overall RMSE (pp) | Top-three RMSE (pp) |
| --- | ---: | ---: |
| Original odds-only | 3.7938 | 10.4435 |
| 80% odds-only | 3.8660 | 10.3960 |
| 80% with prior pick history | 3.2375 | 9.1123 |

Run `python src/models/evaluate_fresh_2026.py` with NumPy installed to reproduce the result from the local CSV. The [results](fresh_2026_weeks_01_09.json) record the model hashes and weekly scores. Adding the RMSE fields to the saved model files changed their hashes on December 1, 2026, but not their weights. Removing the MAE fields on December 16, 2026 changed the hashes again, also without changing the weights. See the [weekly audit](../../data/audits/weekly_audit_2026_weeks_01_09.csv) for coverage.

## Effect of each data-preparation step

Each comparison below fits the odds-only model twice, once without a preparation step (before) and once with it (after), and scores both fits on the same test rows. Both fits use the locked no-penalty setting, and each results file also records 2023 validation RMSE for every penalty setting. In every comparison the "after" fit is the current pipeline, so its scores equal the odds-only baseline above. Differences are calculated before rounding.

### Cleaning incomplete training weeks

From the `codex_model` folder, run `python src/models/compare_cleaning.py` to reproduce the [cleaning comparison](cleaning_comparison.json) from the raw extracts. Before the whole-week audit, keep partial training weeks, drop team rows missing a pick share or a moneyline, and normalize the remaining shares. After the audit, drop the whole incomplete week. Normalization, the 2023 tuning weeks and the test rows are the same for both fits.

| Test period | Before RMSE (pp) | After RMSE (pp) | After minus before (pp) |
| --- | ---: | ---: | ---: |
| 2024 | 4.4393 | 4.4399 | +0.0006 |
| 2025 Weeks 1–11 | 4.1674 | 4.1677 | +0.0003 |
| 2026 Weeks 1–9 | 3.7950 | 3.7938 | −0.0012 |

The audit removed two of 223 training weeks: 2011 Week 15, which was missing one pick share, and 2017 Week 4, which was missing both teams' moneylines for one game. No test RMSE moved by more than 0.0012 percentage points.

### Removing the sportsbook margin

From the `codex_model` folder, run `python src/models/compare_margin_removal.py` to reproduce the [margin-removal comparison](margin_removal_comparison.json). Both fits use the same 221 audited training weeks and normalized Yahoo targets. Before adjustment, the input is the implied probability from each team's closing moneyline. After adjustment, it is divided by the sum of both teams' implied probabilities in that game.

| Test period | Before RMSE (pp) | After RMSE (pp) | After minus before (pp) |
| --- | ---: | ---: | ---: |
| 2024 | 4.4401 | 4.4399 | −0.0001 |
| 2025 Weeks 1–11 | 4.1741 | 4.1677 | −0.0064 |
| 2026 Weeks 1–9 | 3.7691 | 3.7938 | +0.0247 |

The effect is small and mixed: margin removal lowered RMSE slightly in 2024 and 2025 and raised it by 0.0247 percentage points in 2026. The pipeline keeps it because the simulator needs a pair of game win probabilities that sum to 100%.

### Normalizing weekly Yahoo pick shares

From the `codex_model` folder, run `python src/models/compare_normalization.py` to reproduce the [normalization comparison](normalization_comparison.json). Both fits use the same odds input, 221 complete training weeks and normalized evaluation targets. Before normalization, each team's reported percentage enters the cross-entropy fit directly, so weeks with a larger reported total get more weight. After normalization, every training week sums to 100%. Of 221 weeks, 169 needed rescaling, and raw totals ranged from 98.4% to 101.4%.

| Test period | Before RMSE (pp) | After RMSE (pp) | After minus before (pp) |
| --- | ---: | ---: | ---: |
| 2024 | 4.4439 | 4.4399 | −0.0039 |
| 2025 Weeks 1–11 | 4.1694 | 4.1677 | −0.0017 |
| 2026 Weeks 1–9 | 3.7862 | 3.7938 | +0.0076 |

Normalization lowered RMSE slightly in 2024 and 2025 and raised it by 0.0076 percentage points in 2026. Every change is under 0.01 percentage points.

[SurvivorGrid Yahoo pick shares](https://www.survivorgrid.com/picks/2026/1) · [nflverse games data](https://raw.githubusercontent.com/nflverse/nfldata/master/data/games.csv)
