# SurvivorEdge-DirectLLM

Predicts each NFL team's weekly share of survivor-pool picks (Yahoo, 2010–2025) and,
on top of that, recommends a one-week pick that balances win probability against
how many opponents are on the same team.

## Layout

| Path | What |
|---|---|
| `data/raw/` | The two provided source files, unchanged |
| `data/processed/` | Cleaned splits (`train`, `tune`, `test_2024`, `test_2025_w1_11`) and `dropped_rows.csv` |
| `src/build_dataset.py` | Builds the splits from the raw files; every cleaning rule is a switch on `BuildConfig` |
| `src/evaluation.py` | Fixed metrics: RMSE, top-3 RMSE, MAE |
| `src/features.py` | Feature transformations (pre-game information only) |
| `src/context_features.py` | Availability, schedule and season-to-date features (earlier weeks only) |
| `src/models.py` | Models (OLS, week-level softmax, gradient boosting) and the shared sum-to-100 step |
| `src/stage*_*.py` | One script per stage's experiments |
| `src/pipeline_config.py` | Decisions carried forward (e.g. training window) |
| `results/*.json` | Full record of each run (scores, 95% intervals, configs) |
| `results/tables/` | The RMSE table(s) for each stage, as `.md` and `.csv`, regenerated on every run |
| `results/predictions/` | Per-row actual and predicted shares for each run |
| `docs/reviews/` | Per-stage review: decisions, alternatives, checks, ways to improve |
| `models/` | The frozen model (`frozen_model.joblib`) and its metadata |
| `src/frozen.py`, `src/predict.py` | Train/save/load the frozen model; predict new rows |
| `src/recommend.py` | One-week pick recommendation from predicted shares and win probabilities |
| `RESULTS.md` | Results log, one row per change (rebuilt from `results/`) |
| `docs/DATA_NOTES.md` | Integration and cleaning decisions |
| `notebooks/pipeline.ipynb` | Colab entry point |
| `docs/conversation_transcript.txt` | Transcript of the design conversation that built the pipeline (local paths replaced with placeholders) |

## Run

Colab: open `notebooks/pipeline.ipynb`. Locally, from the repo root:

```
pip install -r requirements.txt
python src/build_dataset.py
python src/stage1_integration.py
python src/stage1_probes.py
python src/stage2a_cleaning.py
python src/stage2b_transform.py
python src/stage2c_features.py
python src/stage3_modeling.py
python src/frozen.py
python src/stage4_testing.py
python src/stage4_recommend_backtest.py
```

Recommendation tool (one week): `python src/recommend.py --season 2025 --week 9 --pool-size 500 --used BUF,DET,KC`

New data (e.g. 2026): `python src/predict.py --rows <rows.csv> --games <nflverse games.csv> --out <preds.csv>`

Splits: train 2010–2022, tune 2023, test 2024, test 2025 Weeks 1–11. All tuning choices use 2023 only.
The fresh 2026 Weeks 1–9 test set (and its nflverse games file) is in `data/raw/`; it was given after the model was frozen and is scored by `src/stage4_testing.py` (S4-05/06).
