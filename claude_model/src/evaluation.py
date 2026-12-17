"""Fixed evaluation rules shared by every experiment. Do not change between runs.

- RMSE (percentage points) over all team-week rows: primary metric.
- Top-3 RMSE: RMSE over the three teams with the highest ACTUAL normalized share
  each week (ties broken by team code, alphabetically), so the scored rows do not
  depend on the model.
- MAE: secondary metric.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

WEEK = ["season", "week"]
TARGET = "normalized_pick_pct"
METRICS = ("rmse", "top3_rmse", "mae")


def top3_mask(df: pd.DataFrame, target: str = TARGET) -> pd.Series:
    order = df.sort_values(WEEK + [target, "team"], ascending=[True, True, False, True])
    idx = order.groupby(WEEK, sort=False).head(3).index
    return df.index.isin(idx)


def score(df: pd.DataFrame, pred: np.ndarray, target: str = TARGET) -> dict:
    y = df[target].to_numpy(float)
    p = np.asarray(pred, float)
    assert len(y) == len(p)
    wk = pd.Series(p, index=df.index).groupby([df.season, df.week]).sum()
    assert np.allclose(wk, 100.0), "predictions must sum to 100 each week"
    err = p - y
    t3 = top3_mask(df, target)
    return {
        "rmse": float(np.sqrt(np.mean(err ** 2))),
        "top3_rmse": float(np.sqrt(np.mean(err[t3] ** 2))),
        "mae": float(np.mean(np.abs(err))),
        "n_rows": int(len(y)),
        "n_weeks": int(df.groupby(WEEK).ngroups),
    }


def diff(base: dict, new: dict) -> dict:
    """new minus baseline; negative is an improvement."""
    return {k: new[k] - base[k] for k in METRICS}


def paired_week_bootstrap(df: pd.DataFrame, pred_base, pred_new, n_boot: int = 2000,
                          seed: int = 0, target: str = TARGET) -> dict:
    """95% interval for (new - baseline) of each metric, resampling whole weeks with
    replacement and scoring both models on the same resampled weeks. Weeks, not rows,
    are resampled because shares within a week are tied together by the sum-to-100 rule.
    An interval that contains 0 means the difference could be noise."""
    y = df[target].to_numpy(float)
    eb, en = np.asarray(pred_base, float) - y, np.asarray(pred_new, float) - y
    t3 = top3_mask(df, target)
    wid = df.groupby(WEEK).ngroup().to_numpy()
    n_w = wid.max() + 1

    def sums(e, mask=None):
        keep = np.ones_like(e, bool) if mask is None else mask
        sq = np.bincount(wid[keep], e[keep] ** 2, n_w)
        ab = np.bincount(wid[keep], np.abs(e[keep]), n_w)
        cnt = np.bincount(wid[keep], minlength=n_w).astype(float)
        return sq, ab, cnt

    S = {"b": sums(eb), "n": sums(en), "b3": sums(eb, t3), "n3": sums(en, t3)}
    rng = np.random.default_rng(seed)
    counts = np.stack([np.bincount(rng.integers(0, n_w, n_w), minlength=n_w) for _ in range(n_boot)])
    tot = lambda k, i: counts @ S[k][i]
    out = {
        "rmse": np.sqrt(tot("n", 0) / tot("n", 2)) - np.sqrt(tot("b", 0) / tot("b", 2)),
        "top3_rmse": np.sqrt(tot("n3", 0) / tot("n3", 2)) - np.sqrt(tot("b3", 0) / tot("b3", 2)),
        "mae": tot("n", 1) / tot("n", 2) - tot("b", 1) / tot("b", 2),
    }
    return {k: [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))] for k, v in out.items()}
