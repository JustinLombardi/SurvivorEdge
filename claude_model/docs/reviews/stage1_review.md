# Stage 1 review: data integration

Tables referenced here are generated, not typed:
`results/tables/stage1_integration.md` (the Stage 1 result) and
`results/tables/stage1_probes.md` (exploratory probes). Rerun with
`python src/build_dataset.py && python src/stage1_integration.py && python src/stage1_probes.py`.

## 1. Result

Baseline: BaselineOLS trained on a naive exact-code join. New: the same model trained on
the reconciled join. Both scored on the fixed 2023 tuning rows (544 rows, 18 weeks).

| Metric | Baseline | New | Difference | 95% interval |
|---|---|---|---|---|
| RMSE | 6.345 | 6.314 | −0.031 | [−0.059, −0.002] |
| Top-3 RMSE | 18.277 | 18.102 | −0.175 | [−0.242, −0.108] |
| MAE | 3.275 | 3.238 | −0.037 | [−0.057, −0.019] |

**What the interval means.** It resamples the 18 tuning weeks with replacement and scores
both fitted models on the same resampled weeks. It shows how much the difference depends on
which weeks happen to be in 2023. It does *not* show whether the difference would hold in
another season, or how much it depends on the training data. So "the interval excludes 0"
means "consistent across 2023 weeks", not "large" or "will generalize".

## 2. Decisions to validate

| Decision | What I did | Alternatives | Why |
|---|---|---|---|
| Canonical codes | Map Yahoo → nflverse (`LAR→LA`, `WSH→WAS`) | Map nflverse → Yahoo; a franchise ID across relocations | `game_id` is built from nflverse codes. A franchise ID only matters if we add team-history features (Stage 2c). |
| 98–102% check | On the full Yahoo week total, bye teams included, before removals | After removing bye/no-game rows | That is the total Yahoo actually reported. Both give the same result here (all weeks are 99.6–101.6%). |
| Teams with a share but no game (NE 2020 Wk 5, BUF/CIN 2022 Wk 17) | Drop the row, rescale the week over teams that played | Drop the whole week | Those picks are on teams with no game, so they can't be predicted from games. Dropping 2 more weeks loses data for 1.8 pp of shares. |
| Incomplete weeks (2011 Wk 15, 2017 Wk 4) | Drop the whole week | Drop only the bad rows; impute | Your rule says whole weeks. Probes A and B show the alternatives change nothing that matters. |
| Neutral-site games | Keep nominal home/away in `side` | Add a third `neutral` value | The spec says keep labels. The raw `location` column is still available for a feature. |
| Sum-to-100 for predictions | Clip negatives to 0, rescale each week | Shift every team by the same amount; softmax | Simple and keeps zeros. Softmax changes the model, so it is a Stage 3 candidate. |
| Top-3 rows | Highest actual share each week, ties by team code | Ranked by prediction | Your decision. The scored rows don't depend on the model. |

## 3. Things you can check yourself

1. **Row accounting:** `data/processed/dropped_rows.csv` lists every removed row with a
   reason. 8,134 playing team-weeks − 64 rows in the two dropped weeks = 8,070 output rows.
2. **Team codes:** in `data/processed/*.csv`, check that no `LAR`/`WSH` remain and that every
   week has an even number of rows, two per `game_id`.
3. **Weekly sums:** `normalized_pick_pct` sums to 100 every week (`build_dataset.validate`
   asserts this).
4. **Predictions:** `results/predictions/S1-01.csv` has the actual share and both models'
   predictions for each tuning row, so you can recompute any metric by hand.
5. **Reproducibility:** in Colab, rebuilding the splits must leave `git status` clean for
   `data/processed/`.

## 4. Can the Stage 1 score be improved?

Short answer: **not much from integration itself. The error comes from the model's form.**

### Probes (exploratory, not adopted; `results/tables/stage1_probes.md`)

| Probe | Train rows | Δ RMSE | Δ Top-3 RMSE | Δ MAE |
|---|---|---|---|---|
| A. Impute the missing 2017 Wk 4 moneylines from the spread | 6,686 | −0.001 | −0.005 | −0.001 |
| B. Keep incomplete weeks (drop only the bad rows) | 6,715 | −0.001 | −0.003 | −0.001 |
| C1. Train on 2016–2022 only | 3,614 | −0.026 | −0.278 | −0.057 |
| C2. Train on 2019–2022 only | 2,110 | −0.033 | −0.361 | −0.073 |

- **A and B: recovering the two dropped weeks changes nothing that matters.** One or two
  weeks out of 221 can't move a two-coefficient model. Both would also break your stated
  cleaning rule, so I don't recommend them.
- **C: more recent training data helps a little.** Overall RMSE: the interval includes 0.
  Top-3 RMSE and MAE: it does not. This suggests pick behaviour has drifted (more
  concentration on favourites, an 18-week season since 2021). The training window isn't an
  integration choice, though. I'd test it properly in Stage 2a (training-row selection) or
  Stage 3 (recency weighting), with the choice made on 2023 only.

### Where the error comes from

- The top-3 rows are 54 of 544 rows, but carry **81.6%** of the squared error.
- On those rows, the model is too low by **14.6 pp** on average.
- The actual top share in 2023 ranged from 20% to 58%. The model's highest prediction was
  usually 9–18%.

A straight line on raw moneylines can't produce one team at 50% and the rest near 0. Pick
shares are very skewed: they depend on a team being the *week's* clear favourite, not just
on its own odds.

**Levers that will move the score, in the stages where they belong:**

| Lever | Stage | Why it should help |
|---|---|---|
| Moneyline → no-vig win probability | 2b | Raw moneylines are nonlinear and unbounded (−5000 to +1000). Probability is the scale entrants think on. |
| Within-week features: rank of the team's win probability, gap to the week's best favourite | 2b/2c | Shares depend on where a team sits in *that* week's slate. |
| Log or softmax-style target | 2b/3 | Fits the skew: one large share and many near 0. |
| Team availability: the team's pick shares in earlier weeks of the season | 2c | A team that many entrants already used can't be picked again. Uses only earlier weeks, so no leakage. |
| Training window or recency weighting | 2a/3 | Probe C. |

### What you could do differently in Stage 1 (lower value)

- **Carry more columns through the join** (spread, rest days, `div_game`, `location`,
  weekday, home/away team history) so feature work later doesn't redo the join. I left
  the split files at exactly your columns. Features can be joined back from the raw file by
  `game_id`.
- **Check a few weeks against SurvivorGrid by hand** (for example 2023 Wk 7, where one team
  had 57.6%), to confirm the Yahoo file was scraped correctly. I can't verify the source
  itself from the data alone.

## 5. Recommendation

Keep Stage 1 as built: code mapping on, whole-week drops as specified. Don't adopt probes A
or B. Carry probe C into Stage 2a as a candidate rule for selecting training rows.
