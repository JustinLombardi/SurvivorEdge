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

Use closing odds for this benchmark. Each game's odds come from its own close. See the [data rules](data-rules.md) for eligibility and normalization.

## Data splits

| Purpose | Seasons | Verified weeks | Team-week rows |
| --- | --- | ---: | ---: |
| Learn the weights | 2010–2022 | 221 | 6,654 |
| Choose regularization | 2023 | 18 | 544 |
| Final test | 2024 | 18 | 544 |
| Final test | 2025 Weeks 1–11 | 11 | 328 |

Use the full 2010–2022 training file. It already includes the initial 2021–2022 batch. Use the same weeks for both models. See the [weekly audit](../data/audits/weekly_audit_2010_2025.csv) for coverage and exclusions.

## What to record for each run

- **Data.** Record the input files, week and row counts, and any changes to exclusions.
- **Feature definitions.** Record the feature units, neutral-site coding, and any scaling applied. If you scale an input, fit the scaling on the training data and reuse it on tuning and test data.
- **Regularization.** Record the exact penalty type and strengths used for the no, light, and moderate settings. For each model, log the 2023 overall error for every setting and choose the setting with the lowest error. Freeze the choices before final testing.
- **Fitted model.** Record the learned weights, the optimizer settings, and whether fitting converged. Record a random seed if the fitting procedure uses randomness.

## What to report

Use **mean absolute error in percentage points** across team-week rows as the primary metric. A prediction of 20% against an observed share of 25% has an error of 5 percentage points. Also report mean absolute error restricted to the three teams with the highest observed shares each week. Evaluate both models on the same rows and report each test period separately.

| Test period | Model | Selected penalty | Overall MAE (pp) | Top-three MAE (pp) |
| --- | --- | --- | ---: | ---: |
| 2024 | Odds-only baseline | | | |
| 2024 | Expanded | | | |
| 2025 Weeks 1–11 | Odds-only baseline | | | |
| 2025 Weeks 1–11 | Expanded | | | |

Keep the 2024 Week 8 demo as an example from the test set. Use the full eligible test periods to compare model performance.
