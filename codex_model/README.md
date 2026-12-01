# SurvivorEdge · Codex model

SurvivorEdge predicts weekly NFL survivor pick shares (a regression task scored by RMSE, with MAE as a secondary metric) and uses a one-week simulation to compare safe and strategic picks.

| Folder | Purpose |
| --- | --- |
| `data/raw/` | Source extracts from nflverse and Yahoo's reported pick shares on SurvivorGrid. |
| `data/processed/` | Joined team-week tables and separate folders for training, tuning, testing, and the demo. |
| `data/audits/` | Weekly coverage checks and exclusion reasons. |
| `src/data/` | Data joining and validation. |
| `src/models/` | Pick-share model fitting, tuning, and evaluation. |
| `src/simulation/` | One-week pool simulation and recommendation rules. |
| `notebooks/` | Held-out demo and results. |
| `docs/` | Project decisions and scope. |

Use Python 3.12 or later. Install the dependencies from the `codex_model` folder.

```powershell
python -m pip install -r requirements.txt
```

NumPy is the only required package. The Railway loader and the `--railway` flag also need Psycopg, as described in the [database guide](docs/database.md).

Run the Week 8 join from the `codex_model` folder.

```powershell
python src/data/join_team_weeks.py
```

See the [data rules](docs/data-rules.md) for source, filtering, and split details.

See the [model comparison guide](docs/model-comparison.md) for features, tuning settings, and evaluation metrics (RMSE primary, MAE secondary).

Build the feature files with NumPy installed.

```powershell
python src/data/build_features.py
```

The script writes one CSV per split to `data/processed/features/`.

See the [database guide](docs/database.md) for the SQL schema, rebuild command, and example queries.

See the [simulator guide](docs/simulator.md) for the Week 8 demo and 2026 recommendation benchmark.
