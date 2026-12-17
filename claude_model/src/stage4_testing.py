"""Stage 4a: held-out evaluation of the frozen model.

The frozen model (Stage 3 final, trained on 2010-2022) is scored on the two test sets,
separately, with no changes made after seeing these scores. For each test set:
  S4-01 / S4-02  simple Stage 1 baseline  vs frozen model   (the headline comparison)
  S4-03 / S4-04  end-of-Stage-2 model     vs frozen model   (what Stage 3 added)
Tables: results/tables/stage4_testing.md (all rows, with intervals),
        results/tables/stage4_summary.md (2023 tune vs 2024 vs 2025 side by side),
        results/tables/stage4_by_week.md (per-week errors on the test sets).

Also checks that a partial-season file (2025 Weeks 1-9 only, with games for those weeks
only) gives exactly the same predictions as the full data, which is how the 2026 file
will arrive.

Run from the repository root (after build_dataset.py and frozen.py):
    python src/stage4_testing.py
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

import frozen
from build_dataset import OUT_DIR, load_raw
from context_features import build_context
from evaluation import METRICS, score, top3_mask
from models import BaselineOLS
from pipeline_config import KEPT_FEATURES_2C, KEPT_LOG_OFFSET, training_rows
from results_log import TABLE_DIR, _write, save_run
from stage3_modeling import prepare

STAGE = "4 Testing"
SETS = {"test_2024": "test 2024", "test_2025_w1_11": "test 2025 Wks 1-11"}
# Run IDs per test set: (vs simple baseline, vs end-of-Stage-2 model)
RUN_IDS = {"test_2024": ("S4-01", "S4-03"), "test_2025_w1_11": ("S4-02", "S4-04"),
           "test_2026_w1_9": ("S4-05", "S4-06")}
# Fresh 2026 test set, given after the model was frozen; scored once. Copied unchanged
# into data/raw. Its games file supplies Weeks 1-8 results for the availability features.
RAW = Path(__file__).resolve().parents[1] / "data" / "raw"
TEST_2026 = RAW / "fresh_test_2026_weeks_01_09.csv"
GAMES_2026 = RAW / "nflverse_2026_weeks_01_09.csv"


def main():
    ctx = build_context()
    train = training_rows(prepare(pd.read_csv(OUT_DIR / "train.csv"), ctx))
    simple = BaselineOLS().fit(train)
    stage2 = BaselineOLS(KEPT_FEATURES_2C, log_offset=KEPT_LOG_OFFSET).fit(train)
    model, meta = frozen.load()

    labels = {"simple": "Simple baseline: OLS on raw moneylines, train 2010-2022",
              "stage2": f"End of Stage 2: OLS on log(share + 0.1) [{' + '.join(KEPT_FEATURES_2C)}]",
              "final": "Frozen Stage 3 model: GBM Poisson 7 leaves x 200 trees, recency half-life 3"}
    summary, by_week = [], []
    evals = {"tune": ("tune 2023 (cleaned, used for tuning)", pd.read_csv(OUT_DIR / "tune.csv"), ctx)}
    evals.update({k: (v, pd.read_csv(OUT_DIR / f"{k}.csv"), ctx) for k, v in SETS.items()})
    if TEST_2026.exists():
        rows26 = pd.read_csv(TEST_2026)
        ctx26 = build_context(pd.read_csv(GAMES_2026), rows26[["season", "week", "team", "yahoo_pick_pct"]])
        evals["test_2026_w1_9"] = ("test 2026 Wks 1-9 (fresh)", rows26, ctx26)

    for key, (name, rows, ectx) in evals.items():
        d = prepare(rows, ectx)
        preds = {"simple": simple.predict(d), "stage2": stage2.predict(d), "final": model.predict(d)}
        scores = {k: score(d, p) for k, p in preds.items()}
        for k, s in scores.items():
            summary.append({"eval": name, "model": k, **{m: s[m] for m in METRICS},
                            "rows": s["n_rows"], "weeks": s["n_weeks"]})
        if key == "tune":
            continue
        ev = f"{name} ({len(d)} rows, {d.groupby(['season', 'week']).ngroups} weeks)"
        id_simple, id_stage2 = RUN_IDS[key]
        save_run(id_simple, STAGE, f"Held-out {name}: frozen model vs simple baseline", ev, d,
                 preds["simple"], preds["final"], "Final (frozen)",
                 baseline_label=labels["simple"], new_label=labels["final"],
                 details={"frozen_meta": meta})
        save_run(id_stage2, STAGE, f"Held-out {name}: frozen model vs end-of-Stage-2 model", ev, d,
                 preds["stage2"], preds["final"], "Final (frozen)",
                 baseline_label=labels["stage2"], new_label=labels["final"],
                 details={"frozen_meta": meta})
        t3 = top3_mask(d)
        for w, g in d.assign(**{f"p_{k}": v for k, v in preds.items()}).groupby("week"):
            y = g.normalized_pick_pct
            by_week.append({"eval": name, "week": w,
                            "rmse_simple": float(np.sqrt(((g.p_simple - y) ** 2).mean())),
                            "rmse_final": float(np.sqrt(((g.p_final - y) ** 2).mean())),
                            "top_team": g.loc[y.idxmax(), "team"], "top_actual": float(y.max()),
                            "top_pred_final": float(g.loc[y.idxmax(), "p_final"]),
                            "final_pred_max_team": g.loc[g.p_final.idxmax(), "team"],
                            "top3_mean_err_final": float((g.p_final - y)[t3[g.index]].mean())})

    s = pd.DataFrame(summary)
    md = ["# Stage 4 summary: same three models on the tuning set and both test sets\n",
          "2023 was used for every tuning choice; 2024 and 2025 Wks 1-11 were scored once, after freezing. "
          "All models trained on cleaned 2010-2022. pp.\n",
          "| Evaluation set | Model | RMSE | Top-3 RMSE | MAE | Rows | Weeks |", "|---|---|---|---|---|---|---|"]
    for _, r in s.iterrows():
        md.append(f"| {r['eval']} | {labels[r['model']]} | {r.rmse:.3f} | {r.top3_rmse:.3f} | {r.mae:.3f} "
                  f"| {r.rows} | {r.weeks} |")
    _write(TABLE_DIR / "stage4_summary.md", "\n".join(md) + "\n")
    s.to_csv(TABLE_DIR / "stage4_summary.csv", index=False, lineterminator="\n")

    w = pd.DataFrame(by_week)
    md = ["# Stage 4: per-week results on the test sets (frozen model)\n",
          "RMSE per week for the simple baseline and the frozen model; the week's most-picked team, its actual "
          "and predicted share; the team the model predicted as most-picked; mean error on the week's top-3 rows.\n",
          "| Set | Week | RMSE simple | RMSE final | Most-picked (actual) | Actual % | Predicted % | Model's top team | Top-3 mean error |",
          "|---|---|---|---|---|---|---|---|---|"]
    for _, r in w.iterrows():
        md.append(f"| {r['eval']} | {r.week} | {r.rmse_simple:.2f} | {r.rmse_final:.2f} | {r.top_team} "
                  f"| {r.top_actual:.1f} | {r.top_pred_final:.1f} | {r.final_pred_max_team} | {r.top3_mean_err_final:+.1f} |")
    agree = (w.top_team == w.final_pred_max_team).groupby(w["eval"]).agg(["sum", "size"])
    md += ["", "Model's top team = actual most-picked team: " + "; ".join(
        f"{k}: {int(v['sum'])}/{int(v['size'])} weeks" for k, v in agree.iterrows())]
    _write(TABLE_DIR / "stage4_by_week.md", "\n".join(md) + "\n")
    w.to_csv(TABLE_DIR / "stage4_by_week.csv", index=False, lineterminator="\n")

    # 2026-readiness: partial-season inputs must give identical predictions.
    games, picks = load_raw()
    rows = pd.read_csv(OUT_DIR / "test_2025_w1_11.csv")
    part = rows[rows.week <= 9]
    ctx_part = build_context(games[(games.season == 2025) & (games.week <= 9)],
                             part[["season", "week", "team", "yahoo_pick_pct"]])
    p_part = model.predict(prepare(part, ctx_part))
    p_full = model.predict(prepare(part, ctx))
    same = np.allclose(p_part, p_full, atol=1e-9)
    print(s.to_string())
    print(agree)
    print(f"partial-season check (2025 Wks 1-9 only): identical predictions = {same}, "
          f"max abs diff = {np.abs(p_part - p_full).max():.2e}")
    assert same, "partial-season inputs change predictions"


if __name__ == "__main__":
    main()
