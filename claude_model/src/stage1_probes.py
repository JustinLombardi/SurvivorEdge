"""Stage 1 review: exploratory probes of what could still move the Stage 1 score.

These are NOT adopted changes and are not added to RESULTS.md. Each one is scored
against the Stage 1 model (BaselineOLS on the cleaned training split) on the fixed
2023 tuning rows. Output: results/tables/stage1_probes.md and .csv.

Run from the repository root (after build_dataset.py):
    python src/stage1_probes.py
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from build_dataset import OUT_DIR, BuildConfig, build, load_raw, split
from evaluation import METRICS, paired_week_bootstrap, score, top3_mask
from models import BaselineOLS
from results_log import METRIC_NAMES, TABLE_DIR, _write


def implied(ml):
    ml = np.asarray(ml, float)
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(ml < 0, -ml / (-ml + 100), 100 / (ml + 100))


def to_ml(p):
    return -100 * p / (1 - p) if p >= 0.5 else 100 * (1 - p) / p


def impute_missing_moneylines(games: pd.DataFrame, overround: float = 1.045) -> pd.DataFrame:
    """Fill games with no moneylines from the spread: fit log-odds(no-vig home win prob)
    ~ spread on games that have both, then add a typical bookmaker margin back."""
    g = games.copy()
    have = g.home_moneyline.notna() & g.away_moneyline.notna()
    ph, pa = implied(g.loc[have, "home_moneyline"]), implied(g.loc[have, "away_moneyline"])
    p = ph / (ph + pa)
    b = np.polyfit(g.loc[have, "spread_line"], np.log(p / (1 - p)), 1)
    for i in g.index[~have]:
        q = 1 / (1 + np.exp(-np.polyval(b, g.at[i, "spread_line"])))
        g.at[i, "home_moneyline"] = round(to_ml(q * overround))
        g.at[i, "away_moneyline"] = round(to_ml((1 - q) * overround))
    return g


def main():
    games, picks = load_raw()
    tune = pd.read_csv(OUT_DIR / "tune.csv")
    train = pd.read_csv(OUT_DIR / "train.csv")
    ref_pred = BaselineOLS().fit(train).predict(tune)
    ref = score(tune, ref_pred)

    probes = {
        "A. Impute 2017 Wk 4 CHI-GB moneylines from the spread (recovers that week)":
            split(build(BuildConfig(), impute_missing_moneylines(games), picks)[0])["train"],
        "B. Keep incomplete weeks, dropping only rows that lack a share or moneyline":
            split(build(BuildConfig(drop_incomplete_weeks=False), games, picks)[0])["train"],
        "C1. Train on 2016-2022 only": train[train.season >= 2016],
        "C2. Train on 2019-2022 only": train[train.season >= 2019],
    }

    md = ["# Stage 1 review: exploratory probes\n",
          "Not adopted changes. Baseline for every row: BaselineOLS on the cleaned training split "
          f"({len(train)} rows). Evaluation rows: tune 2023 (cleaned), {len(tune)} rows. "
          "Difference = probe minus baseline (negative is better), percentage points. "
          "95% interval: paired bootstrap over weeks.\n",
          "| Probe | Train rows | Metric | Baseline | Probe | Difference | 95% interval |",
          "|---|---|---|---|---|---|---|"]
    flat = []
    for name, tr in probes.items():
        pred = BaselineOLS().fit(tr).predict(tune)
        s, ci = score(tune, pred), paired_week_bootstrap(tune, ref_pred, pred)
        for m in METRICS:
            dlt = s[m] - ref[m]
            md.append(f"| {name} | {len(tr)} | {METRIC_NAMES[m]} | {ref[m]:.3f} | {s[m]:.3f} "
                      f"| {dlt:+.4f} | [{ci[m][0]:+.4f}, {ci[m][1]:+.4f}] |")
            flat.append({"probe": name, "train_rows": len(tr), "metric": m, "baseline": ref[m],
                         "probe_value": s[m], "diff": dlt, "ci95_low": ci[m][0], "ci95_high": ci[m][1]})
        print(f"{name[:60]:60s} rmse {s['rmse'] - ref['rmse']:+.4f}  top3 {s['top3_rmse'] - ref['top3_rmse']:+.4f}")

    # Where the baseline's error comes from.
    t = tune.assign(pred=ref_pred, err=ref_pred - tune.normalized_pick_pct)
    t3 = top3_mask(tune)
    share_sq = (t.err[t3] ** 2).sum() / (t.err ** 2).sum()
    wk = t.groupby("week").agg(actual_max=("normalized_pick_pct", "max"), predicted_max=("pred", "max"))
    md += ["", "## Where the baseline's error comes from\n",
           f"- Top-3 rows are {t3.sum()} of {len(t)} rows but carry **{share_sq:.1%}** of the squared error.",
           f"- Mean signed error on top-3 rows: **{t.err[t3].mean():+.2f} pp** (systematic under-prediction).",
           f"- Mean signed error on the other rows: {t.err[~t3].mean():+.2f} pp.\n",
           "| Week | " + " | ".join(map(str, wk.index)) + " |",
           "|---|" + "---|" * len(wk),
           "| Actual top share | " + " | ".join(f"{v:.1f}" for v in wk.actual_max) + " |",
           "| Predicted top share | " + " | ".join(f"{v:.1f}" for v in wk.predicted_max) + " |", ""]
    _write(TABLE_DIR / "stage1_probes.md", "\n".join(md))
    pd.DataFrame(flat).to_csv(TABLE_DIR / "stage1_probes.csv", index=False, lineterminator="\n")
    print(f"top-3 share of squared error {share_sq:.1%}")


if __name__ == "__main__":
    main()
