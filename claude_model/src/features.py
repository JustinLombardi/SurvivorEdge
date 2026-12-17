"""Feature transformations. Every function uses only that week's closing lines, which are
known before the week's games; no scores or results are used.

`add_features(df)` returns a copy with all derived columns added:
  ml_w{cap}_team / _opp     moneylines winsorized to [-cap, +cap]
  implied_team / _opp       implied probability with the bookmaker margin left in
  win_prob                  no-vig win probability: implied_team / (implied_team + implied_opp)
  win_logit                 log(win_prob / (1 - win_prob))
  wp_minus_week_max         win_prob minus the highest win_prob that week (0 for the top favourite)
  wp_rank                   rank of win_prob within the week (1 = biggest favourite; ties averaged)
  wp_week_z                 win_prob standardized within the week
"""
from __future__ import annotations

import numpy as np
import pandas as pd

WEEK = ["season", "week"]
WINSOR_CAPS = (500, 1000, 1500)


def implied_prob(ml) -> np.ndarray:
    ml = np.asarray(ml, float)
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(ml < 0, -ml / (-ml + 100.0), 100.0 / (ml + 100.0))


def add_features(df: pd.DataFrame) -> pd.DataFrame:
    d = df.copy()
    t, o = d["team_closing_moneyline"], d["opponent_closing_moneyline"]
    for cap in WINSOR_CAPS:
        d[f"ml_w{cap}_team"] = t.clip(-cap, cap)
        d[f"ml_w{cap}_opp"] = o.clip(-cap, cap)
    d["implied_team"], d["implied_opp"] = implied_prob(t), implied_prob(o)
    d["win_prob"] = d.implied_team / (d.implied_team + d.implied_opp)
    p = d.win_prob.clip(1e-6, 1 - 1e-6)
    d["win_logit"] = np.log(p / (1 - p))
    g = d.groupby(WEEK)["win_prob"]
    d["wp_minus_week_max"] = d.win_prob - g.transform("max")
    d["wp_rank"] = g.rank(ascending=False, method="average")
    d["wp_week_z"] = (d.win_prob - g.transform("mean")) / g.transform("std")
    return d
