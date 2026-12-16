# SurvivorEdge database

The populated SQLite database is `data/survivoredge.sqlite3` at the repository root. Its schema is in `codex_model/sql/schema.sql`. From the `codex_model` folder, run:

```powershell
python src/data/build_database.py
```

The builder uses Python's standard library and loads the existing CSVs. Use `--replace` to rebuild the database from those files. The schema uses standard SQL types and constraints. The builder and populated database were verified with SQLite.

| Table | Contents |
| --- | --- |
| `teams` | Team codes used by the source data, including historical codes. |
| `games` | One row per game with the two teams, schedule, result, venue, and both closing moneylines. |
| `survivor_picks` | Yahoo's original reported pick shares, keyed by season, week, and team. |
| `weekly_audit` | Keep or cut status, source coverage counts, raw weekly total, and an exclusion reason. |
| `team_week_features` | Normalized pick shares, win probability, home status, and SRS difference for usable weeks. |

Closing odds live on `games` because this dataset has one pair of closing moneylines per game. The pick-share benchmark uses the audited team-week features.

Query the keep-or-cut record:

```sql
SELECT season, week, status, exclusion_reason
FROM weekly_audit
WHERE status <> 'usable'
ORDER BY season, week;
```

Read the model inputs and target from the `model_team_weeks` view:

```sql
SELECT season, week, team_code, win_probability, is_home,
       srs_difference, normalized_pick_pct
FROM model_team_weeks
WHERE data_split = 'training'
ORDER BY season, week, team_code;
```

The view also exposes the `tuning` and `test` splits. Use the season to distinguish the 2024 and 2025 test periods. See the [data rules](data-rules.md) for the filters.

## Populate Railway PostgreSQL

Create the tables and view on Railway using `codex_model/sql/schema.sql` first. For a private PostgreSQL service, open a tunnel from the local SurvivorEdge checkout linked to your Railway project and environment.

```powershell
railway connect --tunnel-only
```

Select the PostgreSQL service if prompted and leave that terminal open. In a second terminal in the same checkout, run:

```powershell
python -m pip install "psycopg[binary]"
python src/data/populate_railway.py
```

Paste the local connection URL printed by the tunnel command at the hidden prompt. You can also pass that URL through the `DATABASE_URL` environment variable. The script reads the verified local `data/survivoredge.sqlite3` file and imports all five tables in one transaction.

The loader can also run inside a Railway service in the same project environment if that service contains the loader and SQLite file and has the private PostgreSQL `DATABASE_URL` set.

Rerunning the script skips rows that already match. If an existing row has the same key but different values, the entire import rolls back so you can inspect the conflict.

Verify the import on Railway:

```sql
SELECT data_split, COUNT(*) AS team_week_rows
FROM model_team_weeks
GROUP BY data_split
ORDER BY data_split;
```

The current dataset has 6,654 training rows, 544 tuning rows, and 872 test rows.
