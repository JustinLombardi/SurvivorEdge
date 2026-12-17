# Data

The data goes through three processing steps, in this order: cleaning, normalization, then
transformation. For each step, this page lists the files that hold the data before (pre) and
after (post) the step, and the command that recreates the post files.

Run every command from the repository root. The `scratch/` output paths are examples; any
folder works. Rebuilding from the raw files reproduces every saved file exactly.

## Raw inputs

| Data | 2010–2025 | 2026 Weeks 1–9 |
| --- | --- | --- |
| Games and closing moneylines (nflverse) | `raw/nflverse_regular_season_2010_2025.csv` | `raw/nflverse_2026_weeks_01_09.csv` |
| Yahoo reported pick shares | `raw/yahoo_reported_pick_shares_2010_2025.csv` | `raw/yahoo_2026_weeks_01_09.csv` |

## 1. Cleaning

Joins each game to its Yahoo pick shares, one row per team per week, then keeps only complete
weeks. A week is dropped if any team is missing a pick share or a moneyline, or if its reported
pick shares add up to less than 98% or more than 102%. 2025 Weeks 12–18 are also left out.

| | Files |
| --- | --- |
| **Cleaning pre** | The joined team-week table, before any week is dropped (8,350 rows for 2010–2025). It is not saved in the repository: the command below writes it to its `--output` file. |
| **Cleaning post** | `processed/training/verified_training_data_2010_2022.csv`, `processed/tuning/verified_tuning_data_2023.csv`, `processed/test/verified_test_data_2024.csv`, `processed/test/verified_test_data_2025_weeks_01_11.csv` and `processed/test/fresh_test_2026_weeks_01_09.csv` |
| **Audit** | `audits/weekly_audit_2010_2025.csv` and `audits/weekly_audit_2026_weeks_01_09.csv` list every week, its missing counts and whether it was kept |

```
python codex_model/src/data/join_team_weeks.py --games data/raw/nflverse_regular_season_2010_2025.csv --picks data/raw/yahoo_reported_pick_shares_2010_2025.csv --output scratch/cleaning_pre_2010_2025.csv --audit scratch/weekly_audit_2010_2025.csv --usable-output scratch/cleaning_post_2010_2025.csv
python codex_model/src/data/join_team_weeks.py --games data/raw/nflverse_2026_weeks_01_09.csv --picks data/raw/yahoo_2026_weeks_01_09.csv --output scratch/cleaning_pre_2026.csv --audit scratch/weekly_audit_2026.csv --usable-output scratch/cleaning_post_2026.csv
```

The `--usable-output` file holds every kept season in one file. The saved training, tuning and
test files are that file filtered by season: 2010–2022, 2023, 2024 and 2025.

## 2. Normalization

Rescales each week's Yahoo pick shares so they add up to exactly 100%.

| | Files |
| --- | --- |
| **Normalization pre** | The `yahoo_pick_pct` column of the cleaning post files |
| **Normalization post** | The `normalized_pick_pct` column of the same files |

The cleaning commands above write both columns, so there is no separate command.

## 3. Transformation

Turns the two closing moneylines of each game into a win probability with the sportsbook margin
removed, and adds the home-field and pre-week team strength (SRS) features.

| | Files |
| --- | --- |
| **Transformation pre** | The cleaning post files for 2010–2025 (`team_closing_moneyline` and `opponent_closing_moneyline` columns), plus `raw/nflverse_regular_season_2010_2025.csv` for the game scores |
| **Transformation post** | `processed/features/training_2010_2022_features.csv`, `processed/features/tuning_2023_features.csv`, `processed/features/test_2024_features.csv` and `processed/features/test_2025_weeks_01_11_features.csv` (new columns: `win_probability`, `is_home` and `srs_difference`) |

```
python codex_model/src/data/build_features.py --output-dir scratch/features
```

The 2026 test file has no features file: the 2026 scripts compute the win probability from its
moneylines when they load it.

## Effect of each step on RMSE

`codex_model/src/models/compare_cleaning.py`, `compare_normalization.py` and
`compare_margin_removal.py` fit the model on each step's pre and post data and compare the RMSE.
The results are in [`results/codex/model-comparison.md`](../results/codex/model-comparison.md#effect-of-each-data-preparation-step).

## Other files

- `processed/demo/demo_week_data_2024_week_08.csv`: one week (2024 Week 8) for the demo, built
  from `raw/nflverse_2024_week8.csv` and `raw/yahoo_2024_week8.csv`.
- `processed/joined/joined_team_data_2021_2022.csv`, `processed/training/verified_training_data_2021_2022.csv`
  and `audits/weekly_audit_2021_2022.csv`: the first 2021–2022 sample, built from
  `raw/nflverse_2021_2022.csv` and `raw/yahoo_2021_2022.csv`.
- `survivoredge.sqlite3`: the same data loaded into SQLite (see `codex_model/docs/database.md`).
