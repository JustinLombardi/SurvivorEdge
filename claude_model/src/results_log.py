"""Record every experiment and keep the results files in step.

For each run, `save_run` writes:
  results/<id>.json                  full record (scores, CI, configs, coefficients)
  results/predictions/<id>.csv       eval rows with actual, baseline and new predictions
and then rebuilds, from all JSON records:
  RESULTS.md                         the running results log, one row per change
  results/tables/<stage>.md / .csv   the RMSE table for each stage
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import numpy as np
import pandas as pd

from evaluation import METRICS, TARGET, diff, paired_week_bootstrap, score

ROOT = Path(__file__).resolve().parents[1]
RESULTS_DIR = ROOT / "results"
PRED_DIR = RESULTS_DIR / "predictions"
TABLE_DIR = RESULTS_DIR / "tables"
LOG_MD = ROOT / "RESULTS.md"
METRIC_NAMES = {"rmse": "RMSE", "top3_rmse": "Top-3 RMSE", "mae": "MAE"}


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


def save_run(run_id: str, stage: str, change: str, eval_rows: str,
             eval_df: pd.DataFrame, pred_base: np.ndarray, pred_new: np.ndarray,
             kept: str, baseline_label: str, new_label: str,
             details: dict | None = None) -> dict:
    base, new = score(eval_df, pred_base), score(eval_df, pred_new)
    rec = {"id": run_id, "stage": stage, "change": change, "eval_rows": eval_rows,
           "baseline_label": baseline_label, "new_label": new_label,
           "baseline": base, "new": new, "diff": diff(base, new),
           "diff_ci95": paired_week_bootstrap(eval_df, pred_base, pred_new),
           "kept": kept, "details": details or {}}
    _write(RESULTS_DIR / f"{run_id}.json", json.dumps(rec, indent=2) + "\n")
    preds = eval_df[["season", "week", "team", TARGET]].copy()
    preds["pred_baseline"], preds["pred_new"] = pred_base, pred_new
    PRED_DIR.mkdir(parents=True, exist_ok=True)
    preds.to_csv(PRED_DIR / f"{run_id}.csv", index=False, lineterminator="\n")
    rebuild()
    return rec


def _records() -> list[dict]:
    return sorted((json.loads(p.read_text(encoding="utf-8")) for p in RESULTS_DIR.glob("S*-*.json")),
                  key=lambda r: r["id"])


def _slug(stage: str) -> str:
    return "stage" + re.sub(r"[^a-z0-9]+", "_", stage.lower()).strip("_")


def rebuild() -> None:
    recs = _records()
    f, d = (lambda x: f"{x:.3f}"), (lambda x: f"{x:+.4f}")

    # Results log.
    head = ("# Results log\n\n"
            "One row per data-preparation step or model change. Differences are **new minus "
            "baseline** (negative is better), in percentage points, on the same evaluation rows. "
            "Top-3 = the three teams with the highest actual share each week. Per-stage tables "
            "with 95% intervals are in `results/tables/`; full records in `results/<id>.json`.\n\n"
            "| ID | Stage | Change | Eval rows | Baseline RMSE | New RMSE | Δ RMSE | Baseline top-3 RMSE "
            "| New top-3 RMSE | Δ top-3 | Baseline MAE | New MAE | Δ MAE | Kept? |\n"
            "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|\n")
    rows = []
    for r in recs:
        b, n, df = r["baseline"], r["new"], r["diff"]
        rows.append(f"| {r['id']} | {r['stage']} | {r['change']} | {r['eval_rows']} "
                    + "".join(f"| {f(b[m])} | {f(n[m])} | {d(df[m])} " for m in METRICS)
                    + f"| {r['kept']} |")
    _write(LOG_MD, head + "\n".join(rows) + "\n")

    # One table file per stage.
    for stage in dict.fromkeys(r["stage"] for r in recs):
        srecs = [r for r in recs if r["stage"] == stage]
        md = [f"# Stage {stage}: RMSE tables\n",
              "Differences are new minus baseline (negative is better), in percentage points. "
              "95% interval: paired bootstrap over weeks (2,000 resamples, seed 0).\n"]
        flat = []
        for r in srecs:
            md += [f"## {r['id']}: {r['change']}\n",
                   f"- Evaluation rows: {r['eval_rows']}",
                   f"- Baseline: {r['baseline_label']}",
                   f"- New: {r['new_label']}",
                   f"- Kept: {r['kept']}\n",
                   "| Metric | Baseline | New | Difference | 95% interval of difference |",
                   "|---|---|---|---|---|"]
            for m in METRICS:
                lo, hi = r["diff_ci95"][m]
                md.append(f"| {METRIC_NAMES[m]} | {f(r['baseline'][m])} | {f(r['new'][m])} "
                          f"| {d(r['diff'][m])} | [{d(lo)}, {d(hi)}] |")
                flat.append({"id": r["id"], "change": r["change"], "eval_rows": r["eval_rows"],
                             "metric": m, "baseline": r["baseline"][m], "new": r["new"][m],
                             "diff": r["diff"][m], "ci95_low": lo, "ci95_high": hi,
                             "kept": r["kept"]})
            md.append("")
        slug = _slug(stage)
        _write(TABLE_DIR / f"{slug}.md", "\n".join(md))
        TABLE_DIR.mkdir(parents=True, exist_ok=True)
        pd.DataFrame(flat).to_csv(TABLE_DIR / f"{slug}.csv", index=False, lineterminator="\n")
