# SurvivorEdge · Codex model

SurvivorEdge predicts weekly NFL survivor pick shares (a regression task scored by RMSE in percentage points) and uses a one-week simulation to compare safe and strategic picks.

| Path | Purpose |
| --- | --- |
| `src/data/` | Data joining and validation. |
| `src/models/` | Pick-share model fitting, tuning, and evaluation. |
| `src/simulation/` | One-week pool simulation and recommendation rules. |
| `sql/` | Database schema. |
| `docs/` | Project decisions, data rules, database, and simulator guides. |

The scripts read the shared [data](../data/) at the repository root and save their results to [results/codex/](../results/codex/). The demo notebook is in [notebooks/](../notebooks/).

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

See the [model comparison guide](../results/codex/model-comparison.md) for features, tuning settings, and evaluation metrics (RMSE only).

Build the feature files with NumPy installed.

```powershell
python src/data/build_features.py
```

The script writes one CSV per split to `data/processed/features/` at the repository root.

See the [database guide](docs/database.md) for the SQL schema, rebuild command, and example queries.

See the [simulator guide](docs/simulator.md) for the Week 8 demo and 2026 recommendation benchmark.
