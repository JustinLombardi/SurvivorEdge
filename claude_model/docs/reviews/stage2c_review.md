# Stage 2c review: feature selection

Generated tables (rerun with `python src/stage2c_features.py`):

| File | What |
|---|---|
| `results/tables/stage2c_feature_selection.md` | Every logged comparison (S2c-01 to S2c-20) with 95% intervals |
| `results/tables/stage2c_selection_holdouts.md` | Diagnostic: each forward-selection step on 2013–2022 (not used to decide) |
| `results/decisions/stage2c.json` | Selected features and the final fitted coefficients |

Also changed before 2c: the training window went back to 2010–2022 (S2b-19, your decision;
2023 cost +0.0011 RMSE, +0.013 MAE).

Baseline: OLS on log(share + 0.1) with the within-week standardized win probability
(`wp_week_z`), trained on 2010–2022. RMSE 5.277, top-3 RMSE 14.306, MAE 2.438 on the fixed
2023 tuning rows. Differences are new minus baseline (pp); negative is better. Features
are added as columns; the tuning and test rows themselves are unchanged.

## 1. Candidate features and where they come from

All are known before the week's games. Built in `src/context_features.py` and `src/features.py`.

| Group | Feature | Source |
|---|---|---|
| Line, absolute or relative | `win_prob`, `win_logit`, `wp_minus_week_max`, `wp_rank` | This week's closing moneylines |
| **Availability** | `used_frac`: share of still-alive entrants who already used the team | Earlier weeks' Yahoo shares and earlier weeks' results |
| | `cum_share`: plain sum of the team's earlier weekly shares | Earlier weeks' Yahoo shares |
| | `avail_log`: log(1 − used_frac + 0.01) | As `used_frac` |
| | `alive_frac`: estimated share of entrants still alive | Earlier weeks' shares and results |
| Team | `strength_sofar`: mean pre-game win probability in earlier games this season | Earlier weeks' closing lines |
| Game context | `is_home`, `div_game`, `primetime` (Thu/Mon/Sat or night), `neutral`, `rest_diff` | Schedule |
| Calendar | `week_frac` (week ÷ weeks in season), `n_teams` (teams playing; byes reduce it) | Schedule |

**How `used_frac` works.** It's survivor-weighted. Each week, entrants whose pick lost drop
out, and the survivors' usage is updated. In Week 1 every team is at 0, then:

`used(t) after week k = [s(t)·won(t) + used(t)/(1 − s(t)) · Σ_other teams s·won] / Σ_all teams s·won`

where `s` is that week's share. Earlier weeks' shares come from the *raw* Yahoo file, so
the two dropped weeks (2011 Wk 15, 2017 Wk 4) still count toward usage.

**Interpretations to validate:**
1. **A tie counts as a loss** (the entrant is eliminated). Thirteen games ended tied. If
   Yahoo treats ties as wins, flip one line in `context_features.py`.
2. **A share on a team with no game** (NE 2020 Wk 5, BUF/CIN 2022 Wk 17) counts as a
   survival and as used.
3. **Independence:** `used_frac` assumes an entrant's past picks don't predict whether they
   survive later weeks (beyond not repeating a team). It's an estimate, not a count.
4. **Past shares as features:** using earlier weeks' actual pick shares means the 2026
   test file must include Weeks 1..w−1 to predict Week w. It does if all of Weeks 1–9 come
   as one file, but please confirm with the course staff.

**Sanity check:** in 2023 Week 7, Seattle took 57.6% when only 16% of surviving entrants
had used them, while BUF and SF had been used by 63% and 70%. In Week 8, the Chargers took
36.4% at 8% used, while BAL and DET were near 50%.

## 2. Each candidate added alone (S2c-01 to S2c-16)

| Feature | RMSE | Δ RMSE [95%] | Δ Top-3 | Δ MAE |
|---|---|---|---|---|
| `avail_log` | 4.848 | **−0.429** [−0.548, −0.300] | −0.86 | −0.18 |
| `used_frac` | 4.896 | **−0.381** [−0.469, −0.290] | −0.84 | −0.14 |
| `cum_share` | 4.922 | **−0.355** [−0.431, −0.272] | −0.85 | −0.13 |
| `strength_sofar` | 5.011 | **−0.266** [−0.335, −0.195] | −0.64 | −0.09 |
| `primetime` | 5.257 | −0.020 [−0.054, +0.018] | −0.01 | +0.00 |
| `neutral` | 5.271 | −0.006 | −0.02 | −0.00 |
| `n_teams`, `week_frac`, `wp_rank`, `alive_frac`, `rest_diff`, `div_game` | 5.276–5.281 | ±0.004 | | |
| `wp_minus_week_max`, `win_prob`, `win_logit` | 5.299–5.316 | +0.022 to +0.039 | | |
| `is_home` | 5.596 | **+0.319** [+0.163, +0.478] | +0.90 | +0.13 |

- **Availability dominates.** All three usage measures help a lot. `strength_sofar` helps
  too, partly because strong teams get used early (it correlates 0.6 with `cum_share`).
- **Line features add nothing beyond `wp_week_z`.** The win-probability information is
  already captured.
- **`is_home` hurts a lot.** It fits a coefficient of −0.38 in training (home teams picked
  less at the same `z`), and that doesn't hold in 2023. I'd treat it as unstable and leave
  it out.

## 3. Forward selection (S2c-17 to S2c-20)

Rule: add the best candidate each step; stop when the gain is under 0.01 pp.

| Step | Added | RMSE | Δ RMSE [95%] | Δ Top-3 | Δ MAE |
|---|---|---|---|---|---|
| 1 | `avail_log` | 4.848 | −0.429 [−0.548, −0.300] | −0.86 | −0.18 |
| 2 | `week_frac` | 4.757 | −0.092 [−0.113, −0.068] | −0.19 | −0.04 |
| 3 | `cum_share` | 4.713 | −0.044 [−0.117, +0.022] | −0.25 | +0.00 |
| stop | next best gain < 0.01 | | | | |
| **Selected vs baseline** | `wp_week_z + avail_log + week_frac + cum_share` | **4.713** | **−0.564 [−0.684, −0.428]** | **−1.30** | **−0.22** |

**Earlier-season check:** every step lowers RMSE in **10 of 10** seasons, 2013–2022. Mean
RMSE goes 5.752 → 5.542 → 5.503 → 5.447. Step 3's 2023 interval includes 0, but it helps
every earlier season, so I kept it as the rule says.

**Why `week_frac` only helps alongside availability.** Alone it does nothing, because the
weekly rescale cancels any effect that is the same for every team in a week. With
availability in the model, it lets usage matter differently early and late in the season.

**Fitted model** (log scale):
`log(share + 0.1) = −0.582 + 1.560·z + 0.052·avail_log + 0.336·week_frac − 0.493·cum_share`

## 4. What's still wrong

| | Before 2c | After 2c |
|---|---|---|
| Top-3 rows' share of squared error | 72.6% | 75.6% |
| Mean error on top-3 rows | −9.9 pp | −9.1 pp |
| 2023 Wk 7 SEA (actual 57.6%) | 23.7% | 27.7% |
| 2023 Wk 8 LAC (actual 36.4%) | 11.2% | 14.0% |

Most of the 2c gain comes from the many non-top rows: the model now stops giving share to
teams that most entrants have used. The top pick is still badly under-predicted. Two
reasons, both about the model rather than the features:

1. **OLS on log(share + 0.1) weights every row equally.** Most rows are long shots near 0%,
   so the fit is driven by them, not by the 30–60% favourites that dominate RMSE.
2. **The availability coefficients are weak.** A team used by 60% of entrants is only
   scaled by about 0.7 here. If the 60% who used it can't pick it, it should be closer
   to 0.4. The three usage features are also highly correlated (|r| = 0.85–0.93), which
   makes their individual coefficients hard to read.

## 5. Things you can check yourself

1. `results/predictions/S2c-20.csv`: per-row predictions, before and after.
2. `stage2c_selection_holdouts.md`: improvement in every season.
3. Validate `used_frac` by hand for one team over a few 2023 weeks, using
   `context_features._usage`. The sum of `used_frac` across playing teams is exactly
   w−1 for Weeks 1–3. After that it falls below w−1, because teams on a bye are left out
   of the weekly sum.
4. Confirm the tie and 2026-file points in section 1.

## 6. Can the Stage 2c score be improved further?

| Option | Expected effect | Where |
|---|---|---|
| Fit on the share scale (softmax over the week, fitted by squared error in pp, or weighted log-OLS) | Targets the favourites that dominate RMSE; should strengthen the availability effect | **Stage 3**, biggest lever |
| Hard availability: multiply the predicted share by (1 − used_frac) | Builds in the constraint instead of learning it | Stage 3 |
| Interactions (z × availability, z × week_frac) | Availability may matter more for strong favourites | Stage 3 or 2c |
| Future value: how strong the team looks in its *remaining* games (entrants save strong teams) | Explains why a top favourite sometimes isn't the top pick. Needs future lines, which aren't known before the week; season-to-date strength is the legal proxy (already tested) | Needs a decision on what counts as known |
| Drop `cum_share` (keep only `avail_log`) | Simpler and more readable; costs 0.04 on 2023 | Your call |
