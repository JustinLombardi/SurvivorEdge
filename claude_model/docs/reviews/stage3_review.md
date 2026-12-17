# Stage 3 review: modeling

Generated tables (rerun with `python src/stage3_modeling.py`, about 15 seconds):

| File | What |
|---|---|
| `results/tables/stage3_modeling.md` | Every logged comparison (S3-00 to S3-14) with 95% intervals |
| `results/tables/stage3_kept_holdouts.md` | Diagnostic: each kept model on 2013–2022 (not used to decide) |
| `results/decisions/stage3.json` | Final model spec and 2023 scores |

Baseline: the end of Stage 2, OLS on log(share + 0.1) with `wp_week_z + avail_log +
week_frac + cum_share`, trained on 2010–2022. Evaluation rows: the fixed 2023 tuning split.
Each change is compared with the best model so far and kept if it lowers 2023 RMSE. The
order and the rule were fixed in the script header before running.

New model code (`src/models.py`):
- **`SoftmaxShare`:** within each week, share = 100 · exp(x·β) / Σ exp(x·β) over that
  week's teams. It sums to 100 by construction, so no clipping is needed. It can be fitted
  by cross-entropy or by squared error, and supports a fixed offset and row weights. I
  checked the gradients numerically.
- **`GBMShare`:** histogram gradient boosting with a Poisson loss, followed by the shared
  clip-and-rescale step.

Both are regression models: one continuous share per team-week, and each week sums to 100.

## 1. Results, one change at a time

| ID | Change (vs current best) | RMSE | Δ RMSE [95%] | Top-3 RMSE (Δ) | MAE (Δ) | Kept |
|---|---|---|---|---|---|---|
| — | Stage 2 baseline | 4.713 | | 13.006 | 2.223 | |
| S3-01 | Softmax, cross-entropy fit | 4.477 | −0.236 [−0.904, +0.384] | 12.460 (−0.55) | 1.829 (−0.39) | Yes |
| S3-02 | Softmax, squared-error fit | 4.289 | −0.188 [−0.269, −0.106] | 11.975 (−0.48) | 1.773 (−0.06) | Yes |
| S3-03 | + interactions (z×avail, z×week, avail×week) | 4.202 | −0.087 [−0.214, +0.039] | 11.930 (−0.05) | 1.742 (−0.03) | Yes |
| S3-04 | Availability as a fixed offset (coef 1) | 4.146 | −0.057 [−0.113, −0.006] | 11.790 (−0.14) | 1.703 (−0.04) | Yes |
| S3-05 | Recency weights, half-life 3 seasons (best of 3, 6, 10) | 4.019 | −0.127 [−0.193, −0.060] | 11.428 (−0.36) | 1.685 (−0.02) | Yes |
| S3-08 | Gradient boosting, 7 leaves × 200 trees (best of 4) | **3.820** | −0.199 [−0.861, +0.283] | **10.288** (−1.14) | **1.622** (−0.06) | Yes |
| S3-13 | Recency check: same model without recency weights (drop if within 0.05) | 3.994 | +0.174 [+0.033, +0.326] | 10.756 (+0.47) | 1.640 (+0.02) | No (weights kept) |
| **S3-14** | **Final vs Stage 2 baseline** | **3.820** | **−0.893 [−1.457, −0.425]** | **10.288 (−2.72)** | **1.622 (−0.60)** | |

S3-06/07 (half-lives 6 and 10) and S3-09 to 11 (other boosting settings) are in the table
file. They also beat the model before them, just by less than the winner.

**Reference (S3-00):** Stage 2 as a whole took the simple baseline from 6.314 to 4.713
(−1.60). Stages 2 and 3 together: **6.314 → 3.820 (−2.49, −40%)**. Top-3 RMSE: 18.10 → 10.29.

## 2. How much to trust each step

The intervals only reflect week-to-week noise within 2023. The earlier-season check refits
each kept model on 2010..H−1 for every season H from 2013 to 2022:

| | Stage 2 | S3-01 CE | S3-02 MSE | S3-03 inter. | S3-04 offset | S3-05 recency | S3-08 GBM |
|---|---|---|---|---|---|---|---|
| Mean RMSE, 2013–2022 | 5.447 | 4.783 | 4.768 | 4.755 | 4.757 | 4.765 | **4.646** |
| Seasons better than the previous column | – | **9/10** | **8/10** | 7/10 | 5/10 | 3/10 | 5/10 |

| Step | Verdict |
|---|---|
| Softmax (S3-01) | **Solid.** The largest gain on earlier seasons (−0.66 on average) and better in 9 of 10. Its 2023 interval is wide, but the earlier seasons settle it. |
| Squared-error fit (S3-02) | **Solid.** Better in 8 of 10, and the 2023 interval excludes 0. |
| Interactions (S3-03) | **Probably real, small.** 7 of 10. |
| Offset (S3-04) | **Neutral.** 5 of 10, and the mean is unchanged. Harmless, and it builds in a sensible constraint. |
| Recency half-life 3 (S3-05) | **Doubtful.** It helps 2023 (interval excludes 0) but only 3 of 10 earlier seasons. 2023 may simply resemble 2022 more than usual. |
| Gradient boosting (S3-08) | **Mixed but best on average.** Lowest mean of any model (4.646). It wins some seasons by a lot (2014, 2017) and loses others (2016, 2022). Its 2023 interval includes 0, and the grid point was chosen on 2023. |

**Bottom line:** the move to a softmax fitted on the share scale is the real Stage 3 gain.
Boosting looks better on average, but by less than 2023 suggests. Expect the test-set gain
over Stage 2 to be closer to the earlier-season average (5.447 → 4.646, −0.80) than to
2023's −0.89. That is still a large improvement.

## 3. What changed in the predictions

| | Stage 2 | Stage 3 |
|---|---|---|
| Mean error on top-3 rows | −9.1 pp | **−5.0 pp** |
| Mean error on other rows | +1.0 pp | +0.55 pp |
| 2023 Wk 7, SEA (actual 57.6%) | 27.7% | **48.7%** |
| 2023 Wk 8, LAC (actual 36.4%) | 14.0% | **32.2%** |
| Top-3 rows' share of squared error | 75.6% | 72.0% |

The model now concentrates picks on the best available favourite. Under-prediction at the
top is halved, but it still accounts for most of the remaining error.

**Sanity checks you can verify** in `results/S3-02.json` and `S3-04.json` (`coef_raw_units`):
- `week_frac` gets a coefficient of about 1e-15. It's constant within a week, so it has to
  cancel in a softmax.
- `wp_week_z` is positive and `cum_share` is negative, the expected signs.

## 4. Things to decide or check

1. **Recency weights: resolved by S3-13.** After this review we ran one more comparison,
   with the rule set before running: refit the final boosting model without the recency
   weights, and drop them if the result is within 0.05 RMSE on 2023 (about the size of
   2023's week-to-week noise).
   - **On 2023:** without weights, RMSE is 3.994 vs 3.820, worse by 0.174, and the
     interval [+0.033, +0.326] excludes 0. **The weights are kept.**
   - **On earlier seasons** (last column of `stage3_kept_holdouts.md`): the two versions
     have the same mean (4.646 vs 4.647), and the weighted one is better in 7 of 10 seasons.
     Inside the boosting model the weights are better supported than they were in the
     softmax (3 of 10). The final model is unchanged.
2. **Boosting vs the simpler softmax.** If you value interpretability (coefficients you can
   explain in a report), softmax S3-04 is 0.33 worse on 2023 and 0.11 worse on average
   over earlier seasons. Boosting wins on score.
3. **Nothing has touched the test sets.** Stage 4 scores 2024 and 2025 Weeks 1–11 once,
   with the frozen model.

## 5. Can the Stage 3 score be improved further?

| Option | Why | Risk |
|---|---|---|
| Boosting with a softmax objective (for example, LightGBM ranking or custom loss) | Combines boosting's flexibility with the week-level structure that drove the biggest gain | New dependency; more tuning on 2023 |
| Average the softmax and boosting predictions | They make different errors in different seasons (see the holdout table). An average is usually steadier than either. | One more choice on 2023 (the weight); 50/50 avoids tuning |
| Stage 2c round 2 features ("best available favourite", future schedule) | Aimed at the remaining top-pick misses | Feature-selection overfitting; keep the holdout check |
| Tune boosting more (learning rate, leaf size) | Small gains | Highest risk of fitting 2023 noise; I'd avoid it |
