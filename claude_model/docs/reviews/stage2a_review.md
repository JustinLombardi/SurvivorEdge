# Stage 2a review: cleaning

Generated tables (rerun with `python src/stage2a_cleaning.py`):

| File | What |
|---|---|
| `results/tables/stage2a_cleaning.md` | Every Stage 2a comparison (S2a-01 to S2a-09) with 95% intervals |
| `results/tables/stage2a_rules_added_alone.md` | Supplementary: each rule added alone to uncleaned data |
| `results/tables/stage2a_window_holdouts.md` | Diagnostic: training-window choice on earlier seasons (not used to decide) |

Model throughout: BaselineOLS on raw closing moneylines (clip + rescale to 100). Evaluation
rows: the fixed cleaned 2023 tuning split (544 rows, 18 weeks). Differences are new minus
baseline, in percentage points (pp); negative is better.

## 1. How each rule was measured

- **Each rule:** the baseline is trained on the cleaned data *with that one rule undone*;
  "new" is trained on the fully cleaned data. This is what your brief asked for ("a step
  undone vs the cleaned data").
- **All together:** the baseline is trained with *every* rule undone (integration only).
- **Supplementary:** each rule applied alone to the uncleaned data. If this matched the
  leave-one-out result, the rules don't interact. They match here.

## 2. Results: the specified rules

| ID | Rule | Train rows (undone → cleaned) | Δ RMSE | Δ Top-3 RMSE | Δ MAE |
|---|---|---|---|---|---|
| S2a-01 | Drop whole weeks with a missing share or moneyline | 6,715 → 6,654 | +0.0006 | +0.0028 | +0.0007 |
| S2a-02 | Weekly total must be 98–102% | 6,654 → 6,654 (identical) | 0 | 0 | 0 |
| S2a-03 | Rescale each week to 100% | 6,654 → 6,654 (target changes) | −0.0001 | −0.0005 | −0.0001 |
| S2a-04 | Remove projected weeks | 6,654 → 6,654 (identical) | 0 | 0 | 0 |
| S2a-05 | **All together** | 6,715 → 6,654 | **+0.0004** | **+0.0022** | **+0.0005** |

**Why these are so small:**
- **98–102% and projected weeks:** do nothing on these files. Every week already totals
  99.6–101.6%, and the projected weeks aren't in the Yahoo file. Exactly 0, as expected.
- **Rescaling:** changes each target by a factor of 0.984–1.004, so a 40% share moves by
  at most 0.6 pp. The model barely notices.
- **Whole-week drop:** removes 61 good rows: the 31 other teams in 2011 Week 15 and the
  30 rows of 2017 Week 4 other than CHI–GB. Less data, slightly worse score. The effect is
  consistent across weeks (the interval excludes 0) but tiny: 0.003 pp of top-3 RMSE.

**Kept?** All four rules are kept because they're your fixed cleaning rules. The
numbers say they're harmless on this data, not that they help. They matter for
*correctness*: rescaling is what makes the target a share that sums to 100, and the
window and projected-week rules protect against bad data if the file changes (for
example, the 2026 test file).

## 3. Results: proposed rule, training window

Your brief allows proposing further cleaning. Stage 1's probe suggested recent seasons
fit 2023 better, so I tested the training start season as a training-row rule. The split
files stay as given (`train.csv` = 2010–2022). The rule is applied only when fitting, via
`src/pipeline_config.py`. Tuning and test rows are untouched.

**Decision rule (fixed before looking at results):** pick the start season with the
lowest 2023 overall RMSE, if it beats 2010.

| ID | Train on | Rows | Δ RMSE [95%] | Δ Top-3 RMSE [95%] | Δ MAE [95%] | Kept? |
|---|---|---|---|---|---|---|
| S2a-06 | 2013–2022 | 5,150 | +0.010 [−0.001, +0.021] | +0.065 [+0.039, +0.091] | +0.014 [+0.007, +0.022] | No |
| S2a-07 | 2016–2022 | 3,614 | −0.026 [−0.079, +0.031] | −0.278 [−0.403, −0.156] | −0.057 [−0.092, −0.024] | No |
| **S2a-08** | **2019–2022** | **2,110** | **−0.033 [−0.099, +0.039]** | **−0.361 [−0.521, −0.208]** | **−0.073 [−0.115, −0.033]** | **Yes** |
| S2a-09 | 2021–2022 | 1,086 | −0.013 [−0.055, +0.031] | −0.190 [−0.291, −0.092] | −0.038 [−0.067, −0.011] | No |

**How strong is this evidence?**
- **Overall RMSE (the primary metric):** the 2023 gain is small and its interval includes 0.
- **Top-3 RMSE and MAE:** the gains are consistent across 2023 weeks.
- **The diagnostic** (`stage2a_window_holdouts.md`) repeats the choice for each earlier
  season inside the training years. Starting in 2016 beat starting in 2010 in all six
  holdout seasons 2018–2023. Starting in 2019 beat both in all three seasons where it could
  be tested (2021–2023). So the direction is stable; it isn't a 2023 accident.
- **Why it helps is less clear.** Pick concentration hasn't trended. The average top share
  per season moves between 32% and 44% with no direction. A likelier cause is that a
  straight line on *raw* moneylines is pulled around by extreme lines (for example −5000 in
  2013, −2540 in 2019). Which seasons are included then changes the fit.

**Recommendation:** keep 2019–2022 for now, as S2a-08. **Re-test the window after the
moneyline transformation in 2b and again in Stage 3.** If extreme raw lines are the cause,
the advantage may shrink once moneylines become win probabilities (bounded 0–1). A more
flexible model may also want more rows than 2,110. Every later stage measures its baseline
on top of this window.

## 4. Things you can check yourself

1. In `results/S2a-02.json` and `S2a-04.json`, `training_data_identical` is `true`. Those
   rules changed no training rows.
2. `results/predictions/S2a-*.csv` have the per-row predictions for every comparison.
3. The leave-one-out table and the added-alone table give the same sign and size for every
   rule, so the rules don't interact.
4. In `stage2a_window_holdouts.md`, check that recent starts win each season, not only
   on average.

## 5. Can the Stage 2a score be improved further?

| Option | Expected effect | Recommendation |
|---|---|---|
| Recency *weighting* instead of a hard cut (for example, halve a season's weight every N years) | Keeps old data, favours new. Likely at least as good as the cut, with less variance. | Stage 3 (it's a fitting choice). |
| Re-choose the window after 2b | May change the choice. | Yes, as noted above. |
| Drop or down-weight extreme weeks (for example 2020's COVID-rescheduled weeks) | Few rows; small effect expected. | Optional, can test in 2a if you want. |
| Cap extreme moneylines (winsorize at, say, ±1500) | Reduces their pull on OLS. It's really a transformation. | Stage 2b. |
| Relax the whole-week rule | +0.001 pp; breaks your rule. | No. |

Bigger gains are still in 2b/2c: the top-3 rows carry over 80% of the squared error, and
no cleaning rule addresses that.
