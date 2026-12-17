"""Stage 2b: measure each transformation, then feature x target pairs, then re-test the
training window.

Baseline (everything kept so far): BaselineOLS on the raw closing moneylines, trained on
cleaned 2019-2022 (pipeline_config). Evaluation rows: the fixed cleaned 2023 tuning split.

Round 1 (rule fixed before running): each transformation changes one thing relative to
  the baseline. Feature transformations replace the two raw moneyline features; target
  transformations keep the raw features and change the target. The original plan was to
  combine the best of each group only if each beat the baseline. None did, so that rule
  would have stopped here.

Round 2 (added after round 1, declared before running): a feature transformation and a
  target transformation can help together even when neither helps alone (log share is
  close to linear in probability-scale features; raw moneylines are not). So every
  feature transformation (and raw) x every log target is scored. Kept: the pair with
  the lowest 2023 overall RMSE, if it beats the baseline. Because 27 pairs are compared
  on 18 weeks, a diagnostic scores the top pairs on nine earlier seasons (train on the
  four seasons before each). It is not used to decide; it shows whether the 2023 winner
  is a fluke.

Round 3: training-window re-test with the kept pipeline (start 2010/2013/2016/2019/2021,
  chosen on 2023 overall RMSE), as promised in the Stage 2a review. After review the team
  switched back to 2010-2022 (S2b-19), a judgement call recorded as its own row.

Run from the repository root (after build_dataset.py):
    python src/stage2b_transform.py
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

from build_dataset import OUT_DIR
from evaluation import METRICS, paired_week_bootstrap, score
from features import add_features
from models import BASELINE_FEATURES, BaselineOLS
from pipeline_config import STAGE2B_TRAIN_START as TRAIN_START_SEASON
from results_log import METRIC_NAMES, RESULTS_DIR, TABLE_DIR, _write, save_run

STAGE = "2b Transformation"
EVAL = "tune 2023 (cleaned), 544 rows"
BASE_DESC = f"BaselineOLS, raw moneylines, train {TRAIN_START_SEASON}-2022"

FEATURES = {  # name -> (columns, description)
    "raw": (BASELINE_FEATURES, "raw moneylines"),
    "winsor500": (["ml_w500_team", "ml_w500_opp"], "moneylines winsorized to +/-500"),
    "winsor1000": (["ml_w1000_team", "ml_w1000_opp"], "moneylines winsorized to +/-1000"),
    "winsor1500": (["ml_w1500_team", "ml_w1500_opp"], "moneylines winsorized to +/-1500"),
    "implied": (["implied_team", "implied_opp"], "implied probabilities (margin left in)"),
    "win_prob": (["win_prob"], "no-vig win probability"),
    "win_logit": (["win_logit"], "log-odds of no-vig win probability"),
    "wp_minus_max": (["wp_minus_week_max"], "no-vig win probability minus the week's highest"),
    "wp_rank": (["wp_rank"], "rank of no-vig win probability within the week"),
    "wp_z": (["wp_week_z"], "no-vig win probability standardized within the week"),
}
TARGETS = {None: "share", 0.1: "log(share + 0.1)", 0.5: "log(share + 0.5)", 1.0: "log(share + 1)"}
WINDOW_STARTS = [2010, 2013, 2016, 2019, 2021]
HOLDOUTS = range(2014, 2023)


def label(f, c):
    return f"{FEATURES[f][1]}, target {TARGETS[c]}"


def main():
    tune = add_features(pd.read_csv(OUT_DIR / "tune.csv"))
    train_all = add_features(pd.read_csv(OUT_DIR / "train.csv"))
    train = train_all[train_all.season >= TRAIN_START_SEASON]

    def fit_pred(f, c, tr, ev):
        m = BaselineOLS(FEATURES[f][0], log_offset=c).fit(tr)
        return m.predict(ev), m.describe()

    grid = {}
    for f in FEATURES:
        for c in TARGETS:
            p, desc = fit_pred(f, c, train, tune)
            grid[(f, c)] = {"pred": p, "score": score(tune, p), "model": desc}
    base = grid[("raw", None)]
    rmse = lambda k: grid[k]["score"]["rmse"]

    # Round 1: singles.
    singles = [(f, None) for f in FEATURES if f != "raw"] + [("raw", c) for c in TARGETS if c is not None]
    # Round 2: pairs.
    pairs = [(f, c) for f in FEATURES if f != "raw" for c in TARGETS if c is not None]
    best_pair = min(pairs, key=rmse)
    best_pair = best_pair if rmse(best_pair) < rmse(("raw", None)) else None
    best_single = min(singles, key=rmse)

    for i, k in enumerate(singles, start=1):
        f, c = k
        kind = "feature" if c is None else "target"
        in_pair = best_pair is not None and ((kind == "feature" and f == best_pair[0]) or
                                             (kind == "target" and c == best_pair[1]))
        save_run(f"S2b-{i:02d}", STAGE, f"Round 1, {kind} transformation alone: {label(f, c)}", EVAL,
                 tune, base["pred"], grid[k]["pred"], "No (used in pair S2b-13)" if in_pair else "No",
                 baseline_label=BASE_DESC,
                 new_label=f"BaselineOLS, {label(f, c)}, train {TRAIN_START_SEASON}-2022",
                 details={"features": FEATURES[f][0], "log_offset": c, "model": grid[k]["model"],
                          "baseline_model": base["model"]})

    # Pair grid table (all 27 pairs + singles), with intervals vs baseline.
    md = ["# Stage 2b round 2: every feature x target pair\n",
          f"Baseline: {BASE_DESC} (RMSE {rmse(('raw', None)):.3f}). Eval rows: {EVAL}. "
          "Difference = pair minus baseline (negative is better), pp. 95% interval: paired bootstrap over weeks. "
          "Sorted by RMSE. Rows with target `share` or features `raw moneylines` are the round 1 singles.\n",
          "| Features | Target | RMSE | Δ RMSE [95%] | Top-3 RMSE | Δ Top-3 [95%] | MAE | Δ MAE [95%] |",
          "|---|---|---|---|---|---|---|---|"]
    flat = []
    for k in sorted(grid, key=rmse):
        s = grid[k]["score"]
        ci = paired_week_bootstrap(tune, base["pred"], grid[k]["pred"])
        cells = []
        for m in METRICS:
            dlt = s[m] - base["score"][m]
            cells.append(f"{s[m]:.3f} | {dlt:+.4f} [{ci[m][0]:+.3f}, {ci[m][1]:+.3f}]")
            flat.append({"features": k[0], "target": TARGETS[k[1]], "metric": m, "value": s[m],
                         "diff": dlt, "ci95_low": ci[m][0], "ci95_high": ci[m][1]})
        md.append(f"| {FEATURES[k[0]][1]} | {TARGETS[k[1]]} | " + " | ".join(cells) + " |")
    _write(TABLE_DIR / "stage2b_pair_grid.md", "\n".join(md) + "\n")
    pd.DataFrame(flat).to_csv(TABLE_DIR / "stage2b_pair_grid.csv", index=False, lineterminator="\n")

    # Earlier-season diagnostic for the top pairs.
    top = sorted(pairs, key=rmse)[:6] + [("raw", None)]
    rows, wins = [], {k: 0 for k in top}
    for h in HOLDOUTS:
        tr = train_all[train_all.season.between(h - 4, h - 1)]
        ev = train_all[train_all.season == h]
        r = {k: score(ev, fit_pred(*k, tr, ev)[0])["rmse"] for k in top}
        wins[min(r, key=r.get)] += 1
        rows.append((h, r))
    md = ["# Stage 2b diagnostic: top pairs on earlier seasons\n",
          "Not used to decide. For each holdout season H, train on cleaned seasons H-4..H-1 (same length as the "
          "kept 2019-2022 window), score overall RMSE on H. The six best pairs on 2023, plus the baseline.\n",
          "| Holdout | " + " | ".join(label(*k) for k in top) + " |",
          "|---|" + "---|" * len(top)]
    for h, r in rows:
        b = min(r, key=r.get)
        md.append(f"| {h} | " + " | ".join(f"**{r[k]:.3f}**" if k == b else f"{r[k]:.3f}" for k in top) + " |")
    md.append("| Mean | " + " | ".join(f"{np.mean([r[k] for _, r in rows]):.3f}" for k in top) + " |")
    md.append("| Seasons best | " + " | ".join(str(wins[k]) for k in top) + " |")
    md.append(f"| 2023 (tune) | " + " | ".join(f"{rmse(k):.3f}" for k in top) + " |")
    _write(TABLE_DIR / "stage2b_pair_holdouts.md", "\n".join(md) + "\n")

    if best_pair:
        f, c = best_pair
        new_label = f"BaselineOLS, {label(f, c)}, train {TRAIN_START_SEASON}-2022"
        save_run("S2b-13", STAGE, f"Round 2, best pair: {label(f, c)}", EVAL, tune, base["pred"],
                 grid[best_pair]["pred"], "Yes", baseline_label=BASE_DESC, new_label=new_label,
                 details={"features": FEATURES[f][0], "log_offset": c, "model": grid[best_pair]["model"],
                          "selection_rule": "lowest 2023 RMSE of 27 pairs, if below baseline",
                          "pairs_compared": len(pairs)})
        save_run("S2b-14", STAGE, f"Round 2 pair vs best round 1 single ({label(*best_single)})", EVAL,
                 tune, grid[best_single]["pred"], grid[best_pair]["pred"], "Yes",
                 baseline_label=f"BaselineOLS, {label(*best_single)}, train {TRAIN_START_SEASON}-2022",
                 new_label=new_label, details={"best_single": list(best_single)})
        kept = best_pair
    else:
        kept = ("raw", None)

    # Round 3: window re-test with the kept pipeline.
    win = {s: fit_pred(*kept, train_all[train_all.season >= s], tune)[0] for s in WINDOW_STARTS}
    win_rmse = {s: score(tune, p)["rmse"] for s, p in win.items()}
    best_start = min(win_rmse, key=win_rmse.get)
    for j, s in enumerate([x for x in WINDOW_STARTS if x != TRAIN_START_SEASON], start=15):
        save_run(f"S2b-{j:02d}", STAGE,
                 f"Window re-test, kept pipeline: train {s}-2022 (baseline: {TRAIN_START_SEASON}-2022)",
                 EVAL, tune, win[TRAIN_START_SEASON], win[s], "Yes" if s == best_start else "No",
                 baseline_label=f"BaselineOLS, {label(*kept)}, train {TRAIN_START_SEASON}-2022",
                 new_label=f"BaselineOLS, {label(*kept)}, train {s}-2022",
                 details={"train_start": s, "candidates_2023_rmse": {str(k): v for k, v in win_rmse.items()}})

    # Decision approved after review: switch back to the full window (see pipeline_config).
    save_run("S2b-19", STAGE,
             f"Decision: switch training window back to 2010-2022 (judgement call overriding the "
             f"rule's {best_start}; all starts within 0.0012 RMSE, 3x the training rows)",
             EVAL, tune, win[TRAIN_START_SEASON], win[2010], "Yes (team decision)",
             baseline_label=f"BaselineOLS, {label(*kept)}, train {TRAIN_START_SEASON}-2022",
             new_label=f"BaselineOLS, {label(*kept)}, train 2010-2022",
             details={"reason": "2023 cannot separate the windows after the 2b transformation; more data "
                                "for 2c/3 features and models; rare heavy-favourite cases",
                      "train_rows": int((train_all.season >= 2010).sum())})

    summary = {"baseline_rmse": rmse(("raw", None)), "best_single": list(best_single),
               "best_single_rmse": rmse(best_single), "kept_pair": list(kept), "kept_rmse": rmse(kept),
               "holdout_wins": {label(*k): v for k, v in wins.items()},
               "window_2023_rmse": win_rmse, "best_window_start": best_start}
    _write(RESULTS_DIR / "decisions" / "stage2b.json", json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
