"""Stage 2c: feature selection.

Baseline (everything kept so far): OLS on log(share + 0.1) with the within-week
standardized win probability, trained on 2010-2022 (pipeline_config). Evaluation rows:
the fixed cleaned 2023 tuning split; the candidate features are added as columns only.

Decision rules, fixed before running:
1. Singles: each candidate is added alone to the baseline feature set.
2. Forward selection: starting from the baseline set, repeatedly add the candidate that
   lowers 2023 overall RMSE the most; stop when the best addition improves it by less
   than 0.01 pp. (The threshold stops the search from adding features whose gain is
   smaller than 2023 week-to-week noise.) Each step is logged against the previous set.
3. Final set vs baseline is logged. A diagnostic scores every step's feature set on the
   earlier seasons 2013-2022 (train on 2010..H-1); it is not used to decide.

Run from the repository root (after build_dataset.py):
    python src/stage2c_features.py
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

from build_dataset import OUT_DIR
from context_features import add_context, build_context
from evaluation import score
from features import add_features
from models import BaselineOLS
from pipeline_config import KEPT_FEATURES, KEPT_LOG_OFFSET, TRAIN_START_SEASON, training_rows
from results_log import RESULTS_DIR, TABLE_DIR, _write, save_run

STAGE = "2c Feature selection"
EVAL = "tune 2023 (cleaned), 544 rows"
MIN_GAIN = 0.01

CANDIDATES = {
    "win_prob": "no-vig win probability (absolute level)",
    "win_logit": "log-odds of no-vig win probability",
    "wp_minus_week_max": "win probability minus the week's highest",
    "wp_rank": "rank of win probability within the week",
    "used_frac": "share of still-alive entrants who already used the team (survivor-weighted)",
    "cum_share": "sum of the team's pick shares in earlier weeks (not survivor-weighted)",
    "avail_log": "log(1 - used_frac + 0.01): availability on the log scale",
    "alive_frac": "estimated share of entrants still alive",
    "strength_sofar": "team's mean pre-game win probability in earlier games this season",
    "is_home": "home team (0 at neutral sites)",
    "div_game": "division game",
    "primetime": "not a Sunday-afternoon game (Thu/Mon/Sat or night)",
    "neutral": "neutral-site game",
    "rest_diff": "rest days minus opponent's rest days",
    "week_frac": "week number / weeks in season",
    "n_teams": "teams playing that week (byes reduce it)",
}


def describe(feats):
    return " + ".join(feats)


def main():
    ctx = build_context()
    tune = add_context(add_features(pd.read_csv(OUT_DIR / "tune.csv")), ctx)
    train_all = add_context(add_features(pd.read_csv(OUT_DIR / "train.csv")), ctx)
    train = training_rows(train_all)

    def fit_pred(feats, tr=train, ev=tune):
        m = BaselineOLS(feats, log_offset=KEPT_LOG_OFFSET).fit(tr)
        return m.predict(ev), m.describe()

    base_feats = list(KEPT_FEATURES)
    pred_base, desc_base = fit_pred(base_feats)
    rmse = lambda p: score(tune, p)["rmse"]
    model_label = lambda f: f"OLS on log(share + {KEPT_LOG_OFFSET}), features {describe(f)}, train {TRAIN_START_SEASON}-2022"

    # 2. Forward selection (run first so singles can be marked).
    current, cur_pred, steps = list(base_feats), pred_base, []
    remaining = list(CANDIDATES)
    while remaining:
        trial = {c: fit_pred(current + [c])[0] for c in remaining}
        best = min(trial, key=lambda c: rmse(trial[c]))
        gain = rmse(cur_pred) - rmse(trial[best])
        if gain < MIN_GAIN:
            break
        steps.append({"added": best, "prev": list(current), "prev_pred": cur_pred,
                      "pred": trial[best], "gain": gain})
        current, cur_pred = current + [best], trial[best]
        remaining.remove(best)
    selected = [s["added"] for s in steps]

    # 1. Singles.
    for i, c in enumerate(CANDIDATES, start=1):
        p, desc = fit_pred(base_feats + [c])
        kept = f"Yes (selected, step {selected.index(c) + 1})" if c in selected else "No"
        save_run(f"S2c-{i:02d}", STAGE, f"Single: add {c} ({CANDIDATES[c]})", EVAL,
                 tune, pred_base, p, kept, baseline_label=model_label(base_feats),
                 new_label=model_label(base_feats + [c]),
                 details={"feature": c, "model": desc, "baseline_model": desc_base})

    n = len(CANDIDATES)
    for k, s in enumerate(steps, start=1):
        save_run(f"S2c-{n + k:02d}", STAGE, f"Forward step {k}: add {s['added']} (gain {s['gain']:.4f})",
                 EVAL, tune, s["prev_pred"], s["pred"], "Yes",
                 baseline_label=model_label(s["prev"]), new_label=model_label(s["prev"] + [s["added"]]),
                 details={"added": s["added"], "rule": f"best addition; stop if gain < {MIN_GAIN}"})
    final_pred, final_desc = fit_pred(current)
    save_run(f"S2c-{n + len(steps) + 1:02d}", STAGE, f"Selected set vs baseline: {describe(current)}", EVAL,
             tune, pred_base, final_pred, "Yes", baseline_label=model_label(base_feats),
             new_label=model_label(current), details={"features": current, "model": final_desc})

    # 3. Earlier-season diagnostic for each step's set.
    sets = [base_feats] + [s["prev"] + [s["added"]] for s in steps]
    md = ["# Stage 2c diagnostic: forward-selection steps on earlier seasons\n",
          f"Not used to decide. For each holdout season H, train on 2010..H-1, score overall RMSE on H. "
          f"Columns: the baseline set and each forward-selection step's set. Same model form "
          f"(OLS on log(share + {KEPT_LOG_OFFSET})).\n",
          "| Holdout | " + " | ".join(describe(s) for s in sets) + " |", "|---|" + "---|" * len(sets)]
    hold = []
    for h in range(2013, 2023):
        tr = train_all[(train_all.season >= TRAIN_START_SEASON) & (train_all.season < h)]
        ev = train_all[train_all.season == h]
        r = [score(ev, fit_pred(s, tr, ev)[0])["rmse"] for s in sets]
        hold.append(r)
        b = int(np.argmin(r))
        md.append(f"| {h} | " + " | ".join(f"**{v:.3f}**" if j == b else f"{v:.3f}" for j, v in enumerate(r)) + " |")
    hold = np.array(hold)
    md.append("| Mean | " + " | ".join(f"{v:.3f}" for v in hold.mean(0)) + " |")
    md.append("| Seasons better than baseline | – | " + " | ".join(
        str(int((hold[:, j] < hold[:, 0]).sum())) + "/10" for j in range(1, len(sets))) + " |")
    md.append("| 2023 (tune) | " + " | ".join(f"{rmse(fit_pred(s)[0]):.3f}" for s in sets) + " |")
    _write(TABLE_DIR / "stage2c_selection_holdouts.md", "\n".join(md) + "\n")
    pd.DataFrame(hold, columns=[describe(s) for s in sets], index=range(2013, 2023)).to_csv(
        TABLE_DIR / "stage2c_selection_holdouts.csv", lineterminator="\n")

    summary = {"baseline_features": base_feats, "baseline_rmse": rmse(pred_base),
               "selected_features": current, "selected_rmse": rmse(final_pred),
               "steps": [{"added": s["added"], "gain": s["gain"]} for s in steps],
               "final_model": final_desc}
    _write(RESULTS_DIR / "decisions" / "stage2c.json", json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
