# Stage 2b review: transformations

Generated tables (rerun with `python src/stage2b_transform.py`):

| File | What |
|---|---|
| `results/tables/stage2b_transformation.md` | Every logged comparison (S2b-01 to S2b-18) with 95% intervals |
| `results/tables/stage2b_pair_grid.md` | All 40 feature × target combinations (baseline included), sorted by 2023 RMSE |
| `results/tables/stage2b_pair_holdouts.md` | Diagnostic: the top pairs on nine earlier seasons (not used to decide) |
| `results/decisions/stage2b.json` | What was chosen and why |

Baseline: BaselineOLS on raw closing moneylines, trained on 2019–2022 (everything kept
through Stage 2a). Evaluation rows: the fixed 2023 tuning split. Differences are new
minus baseline, in pp; negative is better. Transformations use only that week's closing
lines, so there's no leakage.

## 1. Round 1: each transformation alone (rule fixed before running)

| ID | Transformation | RMSE | Δ RMSE | Δ Top-3 | Δ MAE |
|---|---|---|---|---|---|
| — | Baseline (raw moneylines, share target) | 6.281 | | | |
| S2b-01–03 | Winsorize moneylines at ±500 / ±1000 / ±1500 | 6.606 / 6.470 / 6.331 | +0.325 / +0.189 / +0.050 | +1.31 / +0.33 / +0.05 | +0.22 / +0.07 / +0.02 |
| S2b-04 | Implied probabilities (margin left in) | 7.412 | +1.131 | +4.16 | +1.03 |
| S2b-05 | No-vig win probability | 6.538 | +0.257 | +1.28 | +0.22 |
| S2b-06 | Log-odds of win probability | 6.468 | +0.187 | +1.10 | +0.20 |
| S2b-07 | Win probability minus the week's highest | 6.546 | +0.265 | +1.32 | +0.23 |
| S2b-08 | Rank of win probability within the week | 6.671 | +0.390 | +1.58 | +0.25 |
| S2b-09 | Win probability standardized within the week | 6.446 | +0.165 | +0.91 | +0.16 |
| S2b-10–12 | Target log(share + 0.1 / 0.5 / 1) | 7.996 / 7.187 / 6.893 | +1.715 / +0.906 / +0.612 | +3.63 / +2.02 / +1.46 | +0.01 / −0.02 / −0.04 |

**Every transformation alone is worse.** Why: pick share rises *steeply* with win
probability (train 2019–2022):

| Win probability | ≤50% | 50–60% | 60–70% | 70–75% | 75–80% | 80–85% | 85–90% | >90% |
|---|---|---|---|---|---|---|---|---|
| Mean share | 0.1% | 1.0% | 3.4% | 7.7% | 13.9% | 19.6% | 24.1% | 28.2% |
| Mean moneyline | +227 | −132 | −201 | −297 | −400 | −575 | −938 | −1670 |

Raw moneylines also rise steeply as win probability climbs, so a straight line on them
happens to roughly track the share curve. Feature transformations straighten the feature,
so a straight line can no longer follow the curve. A log target alone has the opposite
mismatch: log(share) is close to linear in probability, but raw moneylines are not.

**Under the round 1 rule, nothing would be kept.** That rule ("combine the best of each
group only if each beats the baseline") assumed transformations act independently. They don't.

## 2. Round 2: feature × target pairs (rule added after round 1, declared before running)

I added this round after seeing round 1, so you should know the rule changed.

**Rule:** score all 27 combinations of 9 feature transformations × 3 log targets, and keep
the lowest 2023 RMSE if it beats the baseline.

**Risk:** picking the best of 27 on 18 weeks favours whatever fit 2023 by chance. So I
checked the top pairs on nine earlier seasons.

**Top of the grid** (full grid in `stage2b_pair_grid.md`):

| Features | Target | RMSE | Δ RMSE [95%] | Top-3 RMSE | Δ Top-3 [95%] | MAE | Δ MAE [95%] |
|---|---|---|---|---|---|---|---|
| **Win prob standardized within week** | **log(share + 0.1)** | **5.276** | **−1.005 [−1.86, −0.24]** | **14.266** | **−3.47 [−5.98, −1.20]** | **2.426** | **−0.74 [−1.08, −0.43]** |
| No-vig win probability | log(share + 0.1) | 5.494 | −0.787 | 15.083 | −2.66 | 2.597 | −0.57 |
| Win prob minus week max | log(share + 0.1) | 5.542 | −0.739 | 15.356 | −2.38 | 2.651 | −0.51 |
| Moneylines winsorized ±500 | log(share + 0.1) | 5.543 | −0.738 | 15.197 | −2.54 | 2.637 | −0.53 |
| Win prob standardized within week | log(share + 0.5) | 5.556 | −0.725 | 15.689 | −2.05 | 2.777 | −0.39 |
| Implied probabilities | log(share + 0.1) | 5.650 | −0.631 | 15.756 | −1.99 | 2.740 | −0.43 |

**Kept (S2b-13):** win probability standardized within the week, with target
log(share + 0.1). RMSE improves by 1.005 pp, top-3 RMSE by 3.47, and MAE by 0.74. All three
intervals exclude 0. Against the best round 1 single (S2b-14), it's −1.055.

**Earlier-season check** (`stage2b_pair_holdouts.md`). Each season is predicted from the
four seasons before it:

| | Kept pair | No-vig + log 0.1 | Winsor 500 + log 0.1 | Implied + log 0.1 | Baseline |
|---|---|---|---|---|---|
| Mean RMSE, 2014–2022 | **5.664** | 5.734 | 5.721 | 5.667 | 6.549 |
| Seasons best (of 9) | 4 | 0 | 1 | 4 | 0 |

- **The gain is robust.** Every top pair beats the baseline in all nine earlier seasons,
  by about 0.8–0.9 pp on average. That is close to the 1.0 pp seen on 2023.
- **The choice of *which* pair is not robust.** On earlier seasons the kept pair and
  "implied probabilities + log 0.1" are tied (5.664 vs 5.667). The kept pair's 2023 margin
  over the runner-up (0.22 pp) is partly 2023 luck. Expect its test gain to be nearer
  0.9 than 1.0.

## 3. Round 3: training-window re-test (promised in Stage 2a)

| Train from | 2010 | 2013 | 2016 | **2019** | 2021 |
|---|---|---|---|---|---|
| 2023 RMSE | 5.2769 | 5.2769 | 5.2768 | **5.2758** | 5.2765 |

**After the transformation, the window no longer matters.** All five starts are within
0.0012 pp. This supports the Stage 2a explanation: the old window effect came from extreme
raw moneylines pulling the straight-line fit, and the transformation removes that pull.
By the rule, 2019 stays (S2b-15–18 are all "No").

**Your call:** 2010–2022 scores the same and has three times the rows. For the more flexible
models in Stage 3 it would be the safer default. I'd switch back to 2010–2022 if you agree.
That's a judgement call, not something the 2023 score can decide.

## 4. What the kept model is, and what's still wrong

The fitted model is `share ≈ exp(−0.563 + 1.521 × z) − 0.1`, then rescaled to 100 per week.
Here `z` is the team's win probability standardized within its week. Because each week is
rescaled, the intercept mostly cancels. In effect this is a one-parameter softmax over the
week's standardized win probabilities.

Remaining error on 2023:
- Top-3 rows still carry **72.6%** of squared error (down from 81.6%).
- On those rows the model is too low by **9.7 pp** on average (was 14.6). Other rows are
  1.1 pp too high.
- The highest predicted share per week now ranges 13–47% (was 9–31%). The actual range is
  20–58%.
- Weeks 7 and 8 are the worst misses: actual 57.6% / 36.4%, predicted 24.0% / 13.1%.
  Those are likely weeks where the obvious favourites had already been used by many
  entrants, which pushed picks onto a team that was still available.

## 5. Things you can check yourself

1. The binned share-vs-win-probability table above. Its curvature is the whole story of
   round 1.
2. `stage2b_pair_grid.md`: the log(share + 0.1) rows dominate the top. Smaller offsets help
   consistently.
3. `stage2b_pair_holdouts.md`: check that every pair beats the baseline in every season.
4. `results/predictions/S2b-13.csv`: per-row predictions for the kept model.

## 6. Can the Stage 2b score be improved further?

| Option | Why | Where |
|---|---|---|
| Try smaller offsets (0.01, 0.02, 0.05) | 0.1 is at the edge of the grid and smaller has kept helping. Caution: 29% of shares are exactly 0.0 (Yahoo rounds to 0.1), so very small offsets make the model chase rounding noise. | 2b, now, if you want |
| Fit on the share scale directly (softmax with a fitted temperature, minimizing squared error in pp) | OLS on log(share) estimates the *median* share, which runs low for large shares. Fitting directly on the scale being scored targets the top-3 under-prediction. | Stage 3 (model change) |
| Team availability: how much of each team was already picked in earlier weeks of the season | Explains misses like Weeks 7–8. Built from earlier weeks' shares only. | 2c (new feature) |
| Combine `z` with another feature (win probability, week max, rank) | Two-feature log model; whether it helps is a feature-set question. | 2c |
| Window back to 2010–2022 | Same score, three times the data. | Your call (section 3) |
