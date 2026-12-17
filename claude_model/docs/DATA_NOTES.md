# Data notes: integration and cleaning decisions

Built by `src/build_dataset.py` from the two files in `data/raw/`. The dropped-row
log with a reason for every row is `data/processed/dropped_rows.csv`.

## Raw sources

| File | Rows | Notes |
|---|---|---|
| `nflverse_regular_season_2010_2025.csv` | 4,175 games | All `REG`. 256 games/season 2010–20, 272 from 2021, except 2022 = 271 (BUF–CIN Week 17 cancelled). 60 `Neutral` location games. `game_id` unique. |
| `yahoo_reported_pick_shares_2010_2025.csv` | 8,293 team-weeks, 270 weeks | No missing values or duplicates. One decimal place; 28.8% of rows are 0.0. Includes rows for teams on a bye. 2025 ends at Week 11. |

## Team code reconciliation

Yahoo codes are mapped to nflverse codes (nflverse is canonical because `game_id` uses it):

| Yahoo | nflverse | Seasons affected |
|---|---|---|
| `LAR` | `LA` | 2016–2025 |
| `WSH` | `WAS` | 2024–2025 (Yahoo uses `WAS` through 2023) |

Relocations (STL→LA 2016, SD→LAC 2017, OAK→LV 2020) use matching codes in both sources.

## Rules and how they were interpreted

Applied in this order:

1. **Map team codes** (above).
2. **Weekly total window 98–102%.** Checked on the *full* reported Yahoo total for the
   week, bye-team rows included, before anything is removed. Weeks outside the window
   are dropped. *Effect on these files: none* — every week totals 99.6–101.6%.
3. **Projected weeks (2025 Weeks 12–18) removed.** *Effect on the Yahoo file: none* —
   those weeks aren't in it. The 216 nflverse team-rows for those weeks are removed by
   this rule.
4. **Join on (season, week, team)**, outer join so both sides' unmatched rows are counted.
   - Yahoo rows with no game that week are dropped: 157 bye teams at 0.0%, and 3 with a
     nonzero share: NE 2020 Wk 5 (1.6%, game postponed for COVID), BUF and CIN 2022 Wk 17
     (0.1% each, game cancelled). These entrants picked a team that didn't play; that
     share is removed and the week is rescaled over teams that played.
5. **Keep only weeks where every playing team has a reported share and both closing
   moneylines** (whole week dropped, not just the row):
   - 2011 Week 15 — CLE has no Yahoo share (31 of 32 teams listed). 32 rows.
   - 2017 Week 4 — `2017_04_CHI_GB` has no moneylines (spread is present). 32 rows.
6. **Rescale to 100%**: `normalized_pick_pct = yahoo_pick_pct / week total of playing teams × 100`.

## Row accounting

8,133 matched + 1 playing team without a share (CLE 2011 Wk 15) = 8,134 playing team-weeks
in reported weeks. Minus 64 rows in the two dropped weeks = **8,070 rows**.

| Split | Seasons | Rows | Weeks |
|---|---|---|---|
| `train.csv` | 2010–2022 | 6,654 | 221 |
| `tune.csv` | 2023 | 544 | 18 |
| `test_2024.csv` | 2024 | 544 | 18 |
| `test_2025_w1_11.csv` | 2025 Wks 1–11 | 328 | 11 |

The tuning and test files are the fixed evaluation rows: later stages must not change them.

## Checked and left alone

- 118 games with both moneylines negative and 20 where the moneyline and spread
  disagree on the favourite: all within one point of even, not errors.
- Neutral-site games keep nominal home/away labels (`side`); the raw `location` column
  identifies them if a feature is wanted later.
- Closing moneylines are allowed features, but are set just before kickoff, after most
  entrants make their picks.

## Evaluation definitions

- RMSE and MAE in percentage points over all team-week rows.
- Top-3 RMSE: the three teams with the highest **actual** `normalized_pick_pct` each week,
  ties broken alphabetically by team code.
- Every model's raw predictions are turned into shares the same way: negatives clipped
  to 0, then each week rescaled to 100.
