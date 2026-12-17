# Stage 4 review: testing and the recommendation tool

Generated outputs:

| File | What |
|---|---|
| `models/frozen_model.joblib`, `models/frozen_model.json` | The frozen model and its metadata: spec, training-file hash, library versions, 2023 score |
| `results/tables/stage4_testing.md` | S4-01 to S4-06 with 95% intervals (S4-05/06 = fresh 2026) |
| `results/tables/stage4_summary.md` | Simple baseline, Stage 2 and frozen model on 2023, 2024, 2025 and 2026 side by side |
| `results/tables/stage4_by_week.md` | Per-week errors and most-picked teams on both test sets |
| `results/tables/stage4_recommendation_backtest.md` | Recommendation tool backtest; weekly picks in `..._picks.csv` |

Rerun: `python src/frozen.py && python src/stage4_testing.py && python src/stage4_recommend_backtest.py`.

## 1. Freezing

- **What was frozen:** the Stage 3 final model (S3-14). Gradient boosting with a Poisson
  loss, 7 leaves × 200 trees, recency half-life 3 seasons. Trained once on cleaned
  2010–2022. Nothing was changed after the test sets were scored.
- **Reproducibility:** `frozen.check_reproducible` retrains from scratch and gets identical
  predictions. The metadata stores the `train.csv` hash, and `frozen.load()` refuses to run
  if that file changes.
- **2026 readiness:** `src/predict.py` takes the 2026 rows plus an nflverse-format games
  file. Scores are needed only for weeks *before* the week predicted. The week-of-season
  feature now uses the known season length (17 weeks through 2020, 18 after) rather than
  the last week in the file, which gives identical values on all existing data. Check:
  2025 Weeks 1–9 given alone, with games for those weeks only, gives predictions
  **identical** to the full data (max difference 0).

**For 2026 you'll need** nflverse's 2026 games file, with results through Week 8, next to the
test file. nflverse publishes it, in the same format as the raw file you were given.

## 2. Held-out results (scored once)

| Test set | Model | RMSE | Top-3 RMSE | MAE |
|---|---|---|---|---|
| 2023 (tuning, for reference) | Simple baseline / Stage 2 / **Frozen** | 6.314 / 4.713 / **3.820** | 18.10 / 13.01 / **10.29** | 3.24 / 2.22 / **1.62** |
| **2024** | Simple baseline / Stage 2 / **Frozen** | 5.475 / 3.974 / **3.582** | 15.46 / 11.00 / **8.58** | 2.88 / 1.97 / **1.59** |
| **2025 Wks 1–11** | Simple baseline / Stage 2 / **Frozen** | 5.709 / 4.239 / **3.465** | 16.21 / 11.94 / **9.13** | 3.09 / 2.08 / **1.54** |

| ID | Comparison | Δ RMSE [95%] | Δ Top-3 [95%] | Δ MAE [95%] |
|---|---|---|---|---|
| S4-01 | 2024: frozen vs simple baseline | **−1.893** [−2.52, −1.29] | −6.88 [−8.56, −5.24] | −1.29 [−1.53, −1.05] |
| S4-02 | 2025: frozen vs simple baseline | **−2.244** [−2.88, −1.54] | −7.07 [−9.20, −4.83] | −1.56 [−1.84, −1.23] |
| S4-03 | 2024: frozen vs Stage 2 | −0.392 [−0.81, +0.01] | −2.42 [−3.45, −1.43] | −0.38 [−0.54, −0.20] |
| S4-04 | 2025: frozen vs Stage 2 | −0.775 [−1.34, −0.23] | −2.80 [−4.67, −1.06] | −0.54 [−0.77, −0.32] |

**Reading it:**
- **No sign of overfitting to 2023.** Both test sets score *better* than 2023 (3.58 and
  3.47 vs 3.82). The improvement over the simple baseline is about 35–40% on every set.
- **Stage 3's own gain held up.** It added −0.39 on 2024 and −0.78 on 2025. Stage 3 predicted
  about −0.80 from earlier seasons. On 2024 the overall-RMSE interval just touches 0,
  but top-3 RMSE and MAE clearly improve on both sets.
- **Most-picked team:** the model's top team matched the actual most-picked team in 12 of 18
  weeks in 2024 and 7 of 11 in 2025.
- **Remaining misses** are still under-prediction of a surprise favourite:
  - 2024 Week 3: TB actual 30.0%, predicted 12.6%.
  - 2024 Week 10: LAC actual 31.0%, predicted 8.8%.
  - 2025 Week 10: CAR actual 30.2%, predicted 10.3%.

  These are teams that weren't the strongest on the betting lines but became the crowd's
  pick, probably because of public narratives the lines don't capture.

## 2b. Fresh 2026 test set (Weeks 1–9, given after freezing, scored once)

- **Inputs:** `data/raw/fresh_test_2026_weeks_01_09.csv` (272 rows) and
  `data/raw/nflverse_2026_weeks_01_09.csv` (136 games), both copied unchanged.
- **Checks before scoring:** columns and team codes match the split files, weekly totals
  are 99.8–100.2%, `normalized_pick_pct` follows our rule exactly, and the games file
  matches every `game_id` and moneyline. No cleaning rule changed any row.
- **Results:** Weeks 1–8 results feed the availability features. Week 9's scores are never
  read. One tie (NYG 27, WAS 27 in Week 5; 0.6% of picks) counts as a loss, as in training.

| Model | RMSE | Top-3 RMSE | MAE |
|---|---|---|---|
| Simple baseline | 6.517 | 19.00 | 3.34 |
| End of Stage 2 | 4.373 | 12.50 | 2.13 |
| **Frozen model** | **3.281** | **9.25** | **1.46** |

| ID | Comparison | Δ RMSE [95%] | Δ Top-3 [95%] | Δ MAE [95%] |
|---|---|---|---|---|
| S4-05 | 2026: frozen vs simple baseline | **−3.235** [−4.31, −2.08] | −9.76 [−13.51, −5.67] | −1.88 [−2.31, −1.45] |
| S4-06 | 2026: frozen vs Stage 2 | **−1.092** [−1.83, −0.29] | −3.26 [−5.84, −0.39] | −0.67 [−0.95, −0.38] |

- **Lowest RMSE of any evaluation set:** 2023 3.82, 2024 3.58, 2025 3.47, 2026 3.28. The
  simple baseline was at its worst on 2026 (6.52), so the relative gain is also the
  largest (−50%).
- **Stage 3's gain held on fresh data:** −1.09 over Stage 2, with every interval excluding 0.
- **Most-picked team** matched in 6 of 9 weeks.
- **Largest misses:** 2026 Week 2, TB actual 33.8%, predicted 11.6%. Week 9, KC actual
  25.2%, predicted 12.0%: about 45% of entrants had already taken KC in Week 3, and the
  model under-estimated how many still had them available.
- **Over-prediction:** Week 7 is the one week the top pick was over-predicted (HOU 44.7%
  predicted, 29.3% actual).

## 3. The recommendation tool (`src/recommend.py`)

```
python src/recommend.py --season 2025 --week 9 --pool-size 500 --used BUF,DET,KC
```

**How it decides:**
- It simulates the week 20,000 times. Each game's winner comes from the no-vig closing-line
  win probability, and the other N−1 entrants pick according to the predicted shares.
- If your team wins, your value is N / (1 + other survivors): your share of the pot if the
  pool ended this week, relative to an even split (1.0 = fair). If you lose it's 0, except
  when everyone loses, which most pools treat as everyone surviving (counted as 1.0).
- It recommends the available team with the highest expected value, and also shows the
  safest pick. `--min-win-prob` lets an entrant rule out risky teams.
- **Pool size enters directly:** in a tiny pool your own survival matters more than how many
  others survive.

**Example (2025 Week 9, pool of 500, BUF/DET/KC used):** Green Bay is recommended (87.2% win,
10.8% of picks, EV 1.097) over the Rams (88.7% win, 34.8% of picks, EV 1.051). The Rams are
safer, but when they win about a third of the pool wins with them.

**Limits:**
1. **One-week horizon.** It doesn't save strong teams for later weeks (future value). That
   would need future-week lines, which aren't known before the week.
2. **Games are independent,** and entrants pick independently according to the shares.
3. **Ties count as losses,** the same assumption as in Stage 2c.
4. **Monte Carlo noise:** EV standard errors are about 0.003–0.005 at 20,000 simulations. When two teams are within
   about 0.01, the ranking between them is a toss-up.

## 4. Backtest on the test seasons

One entrant per strategy plays each test season from Week 1, never repeating a team. To
judge every week's decision, it keeps picking after a loss. Each pick is scored by its
**true EV**, computed with the actual pick shares and the closing-line win probabilities. That
measures decision quality, not whether that week's games happened to go its way.

| Test set (pool 100) | EV, frozen shares | EV, simple-baseline shares | Safest available | EV, actual shares (upper bound) |
|---|---|---|---|---|
| 2024, mean true EV | **1.048** | 1.022 | 1.030 | 1.080 |
| 2025, mean true EV | **1.078** | 1.058 | 1.063 | 1.086 |
| 2024, picks won | 14/18 | 13/18 | 13/18 | 14/18 |
| 2025, picks won | 11/11 | 10/11 | 10/11 | 11/11 |

- **Better share predictions lead to better decisions.** With the frozen model's shares, the
  tool beats both "safest available" and the same tool using the simple baseline's shares,
  in both seasons. In 2024 it closes about 35% of the gap between "safest" and the
  actual-shares upper bound (1.030 → 1.048 of 1.080); in 2025, about 65%.
- **With a pool of 10,000,** 2025 ends up identical to the simple-baseline path: the top
  options were within noise of each other in an early week, and the paths merged.
- **The cost of a wrong share prediction is visible.** In 2024 Week 1 the model predicted
  CIN at 26%, but 42% picked them. The tool chose CIN, which lost. With the actual shares
  it would have taken BUF (13% of picks), which won.
- **Caveat:** these are 29 weeks from two seasons, one path per strategy. The EV differences
  are consistent, but "picks won" is too small a sample to compare strategies.

## 5. What's open

| Item | Notes |
|---|---|
| Refit on 2010–2025 before the 2026 test? | The model is frozen as trained on 2010–2022, per the brief. Refitting with 2023–2025 would probably help 2026, but it changes the frozen model. Ask the course staff whether that's allowed. |
| Tie rule | Still assumed to be a loss. |
| Future value in the tool | A multi-week planner would need assumptions about future lines. Out of scope for a one-week tool. |
| Push to main | Everything is on `stage1-data-integration`; nothing is pushed. |
