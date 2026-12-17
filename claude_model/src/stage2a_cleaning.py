"""Stage 2a: measure each cleaning rule, then all of them together, then a proposed
training-window rule.

Model: BaselineOLS (raw closing moneylines, clip + rescale). Evaluation rows: the fixed
cleaned 2023 tuning split for every comparison.

1. Each rule (leave-one-out): baseline = trained on the cleaned data with that one rule
   undone; new = trained on the fully cleaned data.
2. All rules together: baseline = trained with every cleaning rule undone (integration
   only); new = trained on the fully cleaned data.
   Supplementary (table file only): each rule added alone to the uncleaned data.
3. Training window (proposed further cleaning): baseline = cleaned 2010-2022;
   new = cleaned data starting at a later season. Chosen on 2023 RMSE only.
   Diagnostic (table file only): the same choice made for earlier holdout seasons
   inside the training years, to show whether it is stable.

Run from the repository root (after build_dataset.py):
    python src/stage2a_cleaning.py
"""
from __future__ import annotations

from dataclasses import replace

import numpy as np
import pandas as pd

from build_dataset import OUT_DIR, BuildConfig, build, load_raw, split
from evaluation import METRICS, paired_week_bootstrap, score
from models import BaselineOLS
from results_log import METRIC_NAMES, TABLE_DIR, _write, save_run

STAGE = "2a Cleaning"
EVAL = "tune 2023 (cleaned), 544 rows"

# Rule name -> (config with that rule undone, description of "undone")
RULES = {
    "Drop whole weeks with a missing share or moneyline": (
        dict(drop_incomplete_weeks=False), "keep those weeks, dropping only rows that lack a share or moneyline"),
    "Weekly reported total must be 98-102%": (
        dict(sum_window=None), "no window check"),
    "Rescale each week's shares to 100%": (
        dict(rescale_to_100=False), "target = raw Yahoo percentage"),
    "Remove projected weeks (2025 Wks 12-18)": (
        dict(drop_projected_weeks=False), "projected weeks kept"),
}
ALL_UNDONE = dict(drop_incomplete_weeks=False, sum_window=None, rescale_to_100=False,
                  drop_projected_weeks=False)
WINDOW_STARTS = [2013, 2016, 2019, 2021]


def train_split(cfg: BuildConfig, games, picks) -> pd.DataFrame:
    return split(build(cfg, games, picks)[0])["train"]


def same_rows(a: pd.DataFrame, b: pd.DataFrame) -> bool:
    k = ["season", "week", "team"]
    if len(a) != len(b):
        return False
    x, y = a.sort_values(k).reset_index(drop=True), b.sort_values(k).reset_index(drop=True)
    return x[k].equals(y[k]) and np.allclose(x.normalized_pick_pct, y.normalized_pick_pct)


def fit_predict(train: pd.DataFrame, evaluate: pd.DataFrame) -> np.ndarray:
    return BaselineOLS().fit(train).predict(evaluate)


def main():
    games, picks = load_raw()
    tune = pd.read_csv(OUT_DIR / "tune.csv")
    clean = pd.read_csv(OUT_DIR / "train.csv")
    pred_clean = fit_predict(clean, tune)
    summary = []

    # 1. Each rule, leave-one-out.
    for i, (rule, (undo, undo_desc)) in enumerate(RULES.items(), start=1):
        tr = train_split(replace(BuildConfig(), **undo), games, picks)
        identical = same_rows(tr, clean)
        rec = save_run(
            f"S2a-{i:02d}", STAGE, f"Rule: {rule} (baseline: rule undone, {undo_desc})", EVAL,
            tune, fit_predict(tr, tune), pred_clean, "Yes (required)",
            baseline_label=f"BaselineOLS on cleaned data with this rule undone ({len(tr)} train rows)",
            new_label=f"BaselineOLS on fully cleaned data ({len(clean)} train rows)",
            details={"undone": undo, "baseline_train_rows": len(tr), "new_train_rows": len(clean),
                     "training_data_identical": identical})
        summary.append(rec)

    # 2. All rules together.
    raw_tr = train_split(replace(BuildConfig(), **ALL_UNDONE), games, picks)
    rec = save_run(
        "S2a-05", STAGE, "All cleaning rules together (baseline: every rule undone)", EVAL,
        tune, fit_predict(raw_tr, tune), pred_clean, "Yes (required)",
        baseline_label=f"BaselineOLS on integrated, uncleaned data ({len(raw_tr)} train rows)",
        new_label=f"BaselineOLS on fully cleaned data ({len(clean)} train rows)",
        details={"undone": ALL_UNDONE, "baseline_train_rows": len(raw_tr), "new_train_rows": len(clean)})
    summary.append(rec)

    # Supplementary: each rule added alone to uncleaned data.
    pred_raw = fit_predict(raw_tr, tune)
    s_raw = score(tune, pred_raw)
    md = ["# Stage 2a supplementary: each rule added alone\n",
          f"Baseline for every row: BaselineOLS on integrated, uncleaned data ({len(raw_tr)} train rows). "
          "New: the same data with only that one rule applied. Shows whether rules interact "
          "(if the add-alone and leave-one-out effects differ). Eval rows: " + EVAL + ".\n",
          "| Rule applied alone | Train rows | Metric | Baseline | New | Difference | 95% interval |",
          "|---|---|---|---|---|---|---|"]
    flat = []
    for rule, (undo, _) in RULES.items():
        cfg = replace(BuildConfig(), **{k: v for k, v in ALL_UNDONE.items() if k not in undo})
        tr = train_split(cfg, games, picks)
        p = fit_predict(tr, tune)
        s, ci = score(tune, p), paired_week_bootstrap(tune, pred_raw, p)
        for m in METRICS:
            md.append(f"| {rule} | {len(tr)} | {METRIC_NAMES[m]} | {s_raw[m]:.3f} | {s[m]:.3f} "
                      f"| {s[m] - s_raw[m]:+.4f} | [{ci[m][0]:+.4f}, {ci[m][1]:+.4f}] |")
            flat.append({"rule": rule, "train_rows": len(tr), "metric": m, "baseline": s_raw[m],
                         "new": s[m], "diff": s[m] - s_raw[m], "ci95_low": ci[m][0], "ci95_high": ci[m][1]})
    _write(TABLE_DIR / "stage2a_rules_added_alone.md", "\n".join(md) + "\n")
    pd.DataFrame(flat).to_csv(TABLE_DIR / "stage2a_rules_added_alone.csv", index=False, lineterminator="\n")

    # 3. Training window, chosen on 2023 RMSE.
    window = {}
    for start in WINDOW_STARTS:
        window[start] = fit_predict(clean[clean.season >= start], tune)
    rmse = {s: score(tune, p)["rmse"] for s, p in window.items()}
    best = min(rmse, key=rmse.get)
    best = best if rmse[best] < score(tune, pred_clean)["rmse"] else None
    for j, start in enumerate(WINDOW_STARTS, start=6):
        tr = clean[clean.season >= start]
        rec = save_run(
            f"S2a-{j:02d}", STAGE, f"Training window: train on {start}-2022 (baseline: 2010-2022)", EVAL,
            tune, pred_clean, window[start],
            "Yes" if start == best else "No",
            baseline_label=f"BaselineOLS on cleaned 2010-2022 ({len(clean)} train rows)",
            new_label=f"BaselineOLS on cleaned {start}-2022 ({len(tr)} train rows)",
            details={"train_start": start, "train_rows": len(tr),
                     "selection_rule": "lowest 2023 overall RMSE among candidates, if below 2010-2022",
                     "candidates_2023_rmse": {str(k): v for k, v in rmse.items()}})
        summary.append(rec)

    # Diagnostic: would the same choice be made for earlier holdout seasons?
    md = ["# Stage 2a diagnostic: training-window choice on earlier holdout seasons\n",
          "Not used for any decision (the decision is made on 2023 only). For each holdout season H "
          "inside the training years, BaselineOLS is trained on cleaned seasons start..H-1 and scored on H. "
          "Shows whether recent-only training helps consistently or only in 2023. Overall RMSE, pp.\n"]
    starts = [2010] + WINDOW_STARTS
    md += ["| Holdout season | " + " | ".join(f"from {s}" for s in starts) + " | Best |",
           "|---|" + "---|" * (len(starts) + 1)]
    flat = []
    for h in range(2017, 2024):
        ev = tune if h == 2023 else clean[clean.season == h]
        src = clean
        cells = {}
        for s in starts:
            tr = src[(src.season >= s) & (src.season < h)]
            if tr.season.nunique() < 2:
                continue
            cells[s] = score(ev, fit_predict(tr, ev))["rmse"]
            flat.append({"holdout": h, "train_start": s, "train_rows": len(tr), "rmse": cells[s]})
        b = min(cells, key=cells.get)
        md.append(f"| {h}{' (tune)' if h == 2023 else ''} | "
                  + " | ".join(f"{cells[s]:.3f}" if s in cells else "–" for s in starts) + f" | from {b} |")
    _write(TABLE_DIR / "stage2a_window_holdouts.md", "\n".join(md) + "\n")
    pd.DataFrame(flat).to_csv(TABLE_DIR / "stage2a_window_holdouts.csv", index=False, lineterminator="\n")

    for r in summary:
        d = r["diff"]
        print(f"{r['id']}  {r['change'][:70]:70s}  dRMSE {d['rmse']:+.4f}  dTop3 {d['top3_rmse']:+.4f}  "
              f"dMAE {d['mae']:+.4f}  kept={r['kept']}  identical={r['details'].get('training_data_identical', '')}")


if __name__ == "__main__":
    main()
