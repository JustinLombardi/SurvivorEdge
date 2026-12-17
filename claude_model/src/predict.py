"""Predict pick shares for new team-week rows with the frozen model (e.g. the 2026 test file).

    python src/predict.py --rows data/test_2026.csv --games nflverse_2026.csv --out preds.csv

--rows   team-week rows in the split-file format (season, week, game_id, team, opponent,
         side, team_closing_moneyline, opponent_closing_moneyline, yahoo_pick_pct, ...).
         Their yahoo_pick_pct values feed the availability features of LATER weeks only.
--games  nflverse-format games for the same season(s). Scores are used only for weeks
         before the week being predicted (to know which earlier picks survived).
         Defaults to the raw nflverse file in data/raw.
Output: the rows plus `predicted_pick_pct` (sums to 100 each week), and, if the rows have
normalized_pick_pct, the overall RMSE, top-3 RMSE and MAE.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

import frozen
from build_dataset import GAMES_FILE
from context_features import build_context
from evaluation import score


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--rows", type=Path, required=True)
    ap.add_argument("--games", type=Path, default=GAMES_FILE)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()

    rows = pd.read_csv(a.rows)
    games = pd.read_csv(a.games)
    games = games[games.season.isin(rows.season.unique())]
    picks = rows[["season", "week", "team", "yahoo_pick_pct"]]
    ctx = build_context(games, picks)
    out = rows.copy()
    out["predicted_pick_pct"] = frozen.predict(rows, ctx)
    out.to_csv(a.out, index=False, lineterminator="\n")
    print(f"Wrote {len(out)} rows to {a.out}")
    if "normalized_pick_pct" in rows:
        s = score(rows, out.predicted_pick_pct.to_numpy())
        print(f"RMSE {s['rmse']:.3f}  top-3 RMSE {s['top3_rmse']:.3f}  MAE {s['mae']:.3f}  "
              f"({s['n_rows']} rows, {s['n_weeks']} weeks)")


if __name__ == "__main__":
    main()
