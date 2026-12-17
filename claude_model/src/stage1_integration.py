"""Stage 1: measure what team-code reconciliation does to the baseline.

Baseline: BaselineOLS trained on a naive join (exact team codes, no mapping).
New:      BaselineOLS trained on the reconciled join (official cleaned train split).
Both are scored on the same rows: the official cleaned 2023 tuning split.

Run from the repository root (after build_dataset.py):
    python src/stage1_integration.py
"""
from __future__ import annotations

import pandas as pd

from build_dataset import OUT_DIR, BuildConfig, build, load_raw, split

from models import BaselineOLS
from results_log import save_run


def main():
    games, picks = load_raw()
    tune = pd.read_csv(OUT_DIR / "tune.csv")
    train_clean = pd.read_csv(OUT_DIR / "train.csv")

    naive_df, naive_drops = build(BuildConfig(reconcile_team_codes=False), games, picks)
    train_naive = split(naive_df)["train"]

    base_model = BaselineOLS().fit(train_naive)
    new_model = BaselineOLS().fit(train_clean)
    pred_base, pred_new = base_model.predict(tune), new_model.predict(tune)

    seasons = lambda d: d.groupby("season").size().to_dict()
    details = {
        "baseline_train_rows": len(train_naive), "new_train_rows": len(train_clean),
        "baseline_train_rows_by_season": seasons(train_naive),
        "new_train_rows_by_season": seasons(train_clean),
        "naive_join_drops_by_reason": naive_drops.groupby("reason").size().to_dict(),
        "baseline_model": base_model.describe(), "new_model": new_model.describe(),
        "postprocess": "clip negatives to 0, rescale each week to 100",
    }
    rec = save_run("S1-01", "1 Integration",
                   "Reconcile team codes (LAR->LA, WSH->WAS) before joining; baseline = naive exact-code join",
                   "tune 2023 (cleaned), 544 rows", tune, pred_base, pred_new, "Yes (required)",
                   baseline_label=f"BaselineOLS trained on naive exact-code join ({len(train_naive)} train rows)",
                   new_label=f"BaselineOLS trained on reconciled join ({len(train_clean)} train rows)",
                   details=details)

    print(f"Train rows  naive: {len(train_naive)}  reconciled: {len(train_clean)}")
    print("Naive train rows by season:", seasons(train_naive))
    for k in ("rmse", "top3_rmse", "mae"):
        lo, hi = rec["diff_ci95"][k]
        print(f"{k:10s} baseline {rec['baseline'][k]:7.3f}  new {rec['new'][k]:7.3f}  "
              f"diff {rec['diff'][k]:+7.3f}  95% [{lo:+.3f}, {hi:+.3f}]")
    print("Baseline coef:", base_model.describe())
    print("New coef:     ", new_model.describe())


if __name__ == "__main__":
    main()
