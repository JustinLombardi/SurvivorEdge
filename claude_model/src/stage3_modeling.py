"""Stage 3: modeling. Baseline first, then one change at a time.

Baseline (end of Stage 2): OLS on log(share + 0.1) with features
wp_week_z + avail_log + week_frac + cum_share, trained on 2010-2022, clip + rescale.
Evaluation rows: the fixed cleaned 2023 tuning split.

Decision rules, fixed before running. Changes are tried in this order; each is compared
with the best model so far ("current") and kept if it lowers 2023 overall RMSE. The next
change builds on whatever is current.
  S3-01  Softmax over the week, fitted by cross-entropy (fractional multinomial logit).
         Same features. Predictions sum to 100 by construction. week_frac is constant
         within a week, so it cancels in a softmax (kept in the list, gets no weight).
  S3-02  Softmax fitted by squared error in pp (the scale RMSE scores), started from S3-01.
  S3-03  Interactions: wp_week_z x avail_log, wp_week_z x week_frac, avail_log x week_frac.
  S3-04  Availability as a fixed offset: avail_log enters with coefficient 1 instead of
         a fitted one (softmax only; skipped if the current model isn't a softmax).
  S3-05..07  Recency weights 0.5 ** ((2022 - season) / h), h in {3, 6, 10} seasons. The
         best h is kept if it beats current.
  S3-08..11  Gradient boosting (Poisson loss) on the current feature list, grid
         {7, 15} leaves x {200, 500} trees. The best is kept if it beats current.
  S3-12  Reference: the model at this point vs the Stage 2 baseline.
  S3-13  Added after the Stage 3 review, rule declared before running: refit without the
         recency weights; drop them if the unweighted 2023 RMSE is within 0.05 of the
         weighted one (or better).
  S3-14  Final model vs the Stage 2 baseline.
A diagnostic scores the baseline and every kept model on 2013-2022 (train on 2010..H-1).
It is not used to decide.

Run from the repository root (after build_dataset.py):
    python src/stage3_modeling.py
"""
from __future__ import annotations

import json
from copy import deepcopy

import numpy as np
import pandas as pd

from build_dataset import OUT_DIR
from context_features import add_context, build_context
from evaluation import score
from features import add_features
from models import BaselineOLS, GBMShare, SoftmaxShare
from pipeline_config import KEPT_FEATURES_2C, KEPT_LOG_OFFSET, TRAIN_START_SEASON, training_rows
from results_log import RESULTS_DIR, TABLE_DIR, _write, save_run

STAGE = "3 Modeling"
EVAL = "tune 2023 (cleaned), 544 rows"
INTERACTIONS = ["z_x_avail", "z_x_week", "avail_x_week"]
HALF_LIVES = [3, 6, 10]
GBM_GRID = [(7, 200), (7, 500), (15, 200), (15, 500)]


def prepare(df: pd.DataFrame, ctx) -> pd.DataFrame:
    d = add_context(add_features(df), ctx)
    d["z_x_avail"] = d.wp_week_z * d.avail_log
    d["z_x_week"] = d.wp_week_z * d.week_frac
    d["avail_x_week"] = d.avail_log * d.week_frac
    for h in HALF_LIVES:
        d[f"recency_h{h}"] = 0.5 ** ((2022 - d.season) / h)
    return d


def build(spec: dict):
    k = spec["kind"]
    if k == "ols":
        return BaselineOLS(spec["features"], log_offset=KEPT_LOG_OFFSET)
    if k == "softmax":
        return SoftmaxShare(spec["features"], loss=spec["loss"], offset_col=spec.get("offset"),
                            weight_col=spec.get("weight"))
    return GBMShare(spec["features"], max_leaf_nodes=spec["leaves"], max_iter=spec["trees"],
                    weight_col=spec.get("weight"))


def describe(spec: dict) -> str:
    k = spec["kind"]
    feats = " + ".join(spec["features"])
    extra = ""
    if spec.get("offset"):
        extra += f", offset {spec['offset']} (coef 1)"
    if spec.get("weight"):
        extra += f", weights {spec['weight']}"
    if k == "ols":
        return f"OLS on log(share + {KEPT_LOG_OFFSET}) [{feats}]{extra}"
    if k == "softmax":
        return f"Softmax ({spec['loss']}) [{feats}]{extra}"
    return f"GBM Poisson {spec['leaves']} leaves x {spec['trees']} trees [{feats}]{extra}"


def main():
    ctx = build_context()
    tune = prepare(pd.read_csv(OUT_DIR / "tune.csv"), ctx)
    train_all = prepare(pd.read_csv(OUT_DIR / "train.csv"), ctx)
    train = training_rows(train_all)

    fitted = {}

    def fit_pred(spec, tr=train, ev=tune, init=None):
        m = build(spec)
        m.fit(tr, init=init) if (spec["kind"] == "softmax" and init is not None) else m.fit(tr)
        return m.predict(ev), m

    rmse = lambda p: score(tune, p)["rmse"]
    current = {"kind": "ols", "features": list(KEPT_FEATURES_2C)}
    cur_pred, cur_model = fit_pred(current)
    kept_specs = [("Baseline (end of Stage 2)", deepcopy(current))]
    log = []

    def record(run_id, change, spec, pred, model, details=None):
        nonlocal current, cur_pred, cur_model
        keep = rmse(pred) < rmse(cur_pred)
        rec = save_run(run_id, STAGE, change, EVAL, tune, cur_pred, pred, "Yes" if keep else "No",
                       baseline_label=describe(current), new_label=describe(spec),
                       details={"spec": spec, "model": model.describe(), **(details or {})})
        log.append(rec)
        if keep:
            current, cur_pred, cur_model = deepcopy(spec), pred, model
            kept_specs.append((f"{run_id}: {change}", deepcopy(spec)))
        return keep

    # Reference row: how far Stage 2 moved the simple Stage 1 baseline.
    simple = {"kind": "ols_raw"}
    simple_pred = BaselineOLS().fit(train).predict(tune)
    save_run("S3-00", STAGE, "Reference: Stage 2 pipeline vs the simple Stage 1 baseline", EVAL,
             tune, simple_pred, cur_pred, "Reference",
             baseline_label=f"BaselineOLS, raw moneylines, train {TRAIN_START_SEASON}-2022",
             new_label=describe(current), details={"note": "summary of Stage 2, not a Stage 3 change"})

    # S3-01 softmax CE
    spec = {"kind": "softmax", "loss": "ce", "features": list(current["features"])}
    p, m = fit_pred(spec)
    ce_model = m
    record("S3-01", "Softmax over the week, cross-entropy fit", spec, p, m)

    # S3-02 softmax MSE (start from CE solution)
    spec = {"kind": "softmax", "loss": "mse", "features": list(spec["features"])}
    p, m = fit_pred(spec, init=ce_model.coef_)
    record("S3-02", "Softmax fitted by squared error in pp", spec, p, m)

    # S3-03 interactions
    spec = deepcopy(current)
    spec["features"] = spec["features"] + INTERACTIONS
    init = None
    if spec["kind"] == "softmax":
        init = np.concatenate([cur_model.coef_, np.zeros(len(INTERACTIONS))])
    p, m = fit_pred(spec, init=init)
    record("S3-03", "Add interactions z x avail, z x week, avail x week", spec, p, m)

    # S3-04 availability as fixed offset
    if current["kind"] == "softmax":
        spec = deepcopy(current)
        spec["features"] = [f for f in spec["features"] if f != "avail_log"]
        spec["offset"] = "avail_log"
        p, m = fit_pred(spec)
        record("S3-04", "Availability as a fixed offset (coefficient 1)", spec, p, m)

    # S3-05..07 recency weights: compare each with current, keep the best if it beats current.
    base_for_weights = deepcopy(current)
    trials = {}
    for h in HALF_LIVES:
        spec = deepcopy(base_for_weights)
        spec["weight"] = f"recency_h{h}"
        trials[h] = (spec, *fit_pred(spec))
    best_h = min(trials, key=lambda h: rmse(trials[h][1]))
    w_base_pred = cur_pred
    for i, h in enumerate(HALF_LIVES, start=5):
        spec, p, m = trials[h]
        if h == best_h:
            record(f"S3-{i:02d}", f"Recency weights, half-life {h} seasons", spec, p, m,
                   {"candidates": {str(k): rmse(v[1]) for k, v in trials.items()}})
        else:
            save_run(f"S3-{i:02d}", STAGE, f"Recency weights, half-life {h} seasons", EVAL, tune,
                     w_base_pred, p, "No (not the best half-life)",
                     baseline_label=describe(base_for_weights), new_label=describe(spec),
                     details={"spec": spec, "model": m.describe()})

    # S3-08..11 gradient boosting on the current feature list.
    base_feats = [f for f in current["features"]] + ([current["offset"]] if current.get("offset") else [])
    trials = {}
    for leaves, trees in GBM_GRID:
        spec = {"kind": "gbm", "features": base_feats, "leaves": leaves, "trees": trees,
                "weight": current.get("weight")}
        trials[(leaves, trees)] = (spec, *fit_pred(spec))
    best_g = min(trials, key=lambda k: rmse(trials[k][1]))
    gbm_baseline_pred, gbm_baseline_spec = cur_pred, deepcopy(current)
    for i, k in enumerate(GBM_GRID, start=8):
        spec, p, m = trials[k]
        if k == best_g:
            record(f"S3-{i:02d}", f"Gradient boosting, {k[0]} leaves x {k[1]} trees", spec, p, m,
                   {"candidates": {f"{a}x{b}": rmse(v[1]) for (a, b), v in trials.items()}})
        else:
            save_run(f"S3-{i:02d}", STAGE, f"Gradient boosting, {k[0]} leaves x {k[1]} trees", EVAL,
                     tune, gbm_baseline_pred, p, "No (not the best grid point)",
                     baseline_label=describe(gbm_baseline_spec), new_label=describe(spec),
                     details={"spec": spec, "model": m.describe()})

    stage2_pred = fit_pred(kept_specs[0][1])[0]
    save_run("S3-12", STAGE, f"Stage 3 model before the recency check vs Stage 2 baseline: {describe(current)}",
             EVAL, tune, stage2_pred, cur_pred, "Reference",
             baseline_label=describe(kept_specs[0][1]), new_label=describe(current),
             details={"spec": current, "model": cur_model.describe()})

    # S3-13 (added after the Stage 3 review, rule declared before running): recency weights
    # had weak support on earlier seasons (3/10). Refit the current model without them and
    # drop the weights if the unweighted 2023 RMSE is within NEAR_TIE of the weighted one
    # (or better). NEAR_TIE ~ 2023 week-to-week noise; a near-tie favours the simpler model.
    NEAR_TIE = 0.05
    extra_diag = []
    if current.get("weight"):
        spec = deepcopy(current)
        spec["weight"] = None
        p, m = fit_pred(spec)
        drop = rmse(p) <= rmse(cur_pred) + NEAR_TIE
        save_run("S3-13", STAGE, f"Recency check: refit without recency weights (drop if within {NEAR_TIE} RMSE)",
                 EVAL, tune, cur_pred, p,
                 "Yes (weights dropped)" if drop else "No (weights kept)",
                 baseline_label=describe(current), new_label=describe(spec),
                 details={"spec": spec, "model": m.describe(), "near_tie": NEAR_TIE,
                          "rule": "drop weights if unweighted RMSE <= weighted RMSE + near_tie"})
        if drop:
            current, cur_pred, cur_model = spec, p, m
            kept_specs.append(("S3-13: no recency weights", deepcopy(spec)))
        else:
            extra_diag.append(("S3-13 check: no recency weights (not kept)", deepcopy(spec)))

    final_rec = save_run("S3-14", STAGE, f"Final Stage 3 model vs Stage 2 baseline: {describe(current)}",
                         EVAL, tune, stage2_pred, cur_pred, "Yes",
                         baseline_label=describe(kept_specs[0][1]), new_label=describe(current),
                         details={"spec": current, "model": cur_model.describe()})

    # Diagnostic on earlier seasons.
    diag = kept_specs + extra_diag
    md = ["# Stage 3 diagnostic: kept models on earlier seasons\n",
          "Not used to decide. For each holdout season H, train on 2010..H-1 and score overall RMSE on H. "
          "Columns: the Stage 2 baseline and each model kept in Stage 3, in order "
          "(plus the S3-13 check if it was not kept).\n",
          "| Holdout | " + " | ".join(name for name, _ in diag) + " |",
          "|---|" + "---|" * len(diag)]
    hold = []
    for h in range(2013, 2023):
        tr = train_all[(train_all.season >= TRAIN_START_SEASON) & (train_all.season < h)]
        ev = train_all[train_all.season == h]
        r = [score(ev, fit_pred(s, tr, ev)[0])["rmse"] for _, s in diag]
        hold.append(r)
        b = int(np.argmin(r))
        md.append(f"| {h} | " + " | ".join(f"**{v:.3f}**" if j == b else f"{v:.3f}" for j, v in enumerate(r)) + " |")
    hold = np.array(hold)
    md.append("| Mean | " + " | ".join(f"{v:.3f}" for v in hold.mean(0)) + " |")
    md.append("| Seasons better than previous column | – | " + " | ".join(
        f"{int((hold[:, j] < hold[:, j - 1]).sum())}/10" for j in range(1, len(diag))) + " |")
    md.append("| 2023 (tune) | " + " | ".join(f"{rmse(fit_pred(s)[0]):.3f}" for _, s in diag) + " |")
    _write(TABLE_DIR / "stage3_kept_holdouts.md", "\n".join(md) + "\n")
    pd.DataFrame(hold, columns=[n for n, _ in diag], index=range(2013, 2023)).to_csv(
        TABLE_DIR / "stage3_kept_holdouts.csv", lineterminator="\n")

    summary = {"final_spec": current, "final_model": cur_model.describe(),
               "final_2023": final_rec["new"], "stage2_baseline_2023": final_rec["baseline"],
               "kept_steps": [n for n, _ in kept_specs]}
    _write(RESULTS_DIR / "decisions" / "stage3.json", json.dumps(summary, indent=2, default=str) + "\n")
    print(json.dumps(summary, indent=2, default=str))


if __name__ == "__main__":
    main()
