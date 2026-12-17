"""Stage 2c candidate features that need information beyond the row itself.

Every feature for (season, week w, team) uses only:
  - the closing lines and schedule of week w (known before kickoff), or
  - pick shares and game results from weeks 1..w-1 of the same season (known before
    week w starts; Yahoo publishes each week's pick shares once picks lock).
Nothing from week w's results is used.

Pick shares for earlier weeks come from the RAW Yahoo file (codes mapped), so weeks
dropped from the modelling data (2011 Wk 15, 2017 Wk 4) still count toward usage.

Interpretation choices (documented in docs/reviews/stage2c_review.md):
  - A tie counts as a loss (entrant eliminated).
  - A team with a share but no game that week (postponed/cancelled) counts as a win
    (entrant survives) and as used.
  - used_frac assumes an entrant's earlier picks are independent of whether they
    survive later weeks, apart from not repeating a team.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from build_dataset import TEAM_CODE_MAP, games_to_team_rows, load_raw
from features import implied_prob

KEYS = ["season", "week", "team"]


def _team_games(games: pd.DataFrame) -> pd.DataFrame:
    """One row per team per game with pre-game context and (for later weeks only) result."""
    g = games.copy()
    ph, pa = implied_prob(g.home_moneyline), implied_prob(g.away_moneyline)
    g["home_wp"] = ph / (ph + pa)
    g["primetime"] = ((g.weekday != "Sunday") | (g.gametime >= "19:00")).astype(int)
    g["neutral"] = (g.location == "Neutral").astype(int)
    rows = []
    for side, other in (("home", "away"), ("away", "home")):
        r = pd.DataFrame({
            "season": g.season, "week": g.week, "team": g[f"{side}_team"],
            "won": (g[f"{side}_score"] > g[f"{other}_score"]).astype(int),
            "wp": g.home_wp if side == "home" else 1 - g.home_wp,
            "is_home": int(side == "home") * (1 - g.neutral),
            "div_game": g.div_game, "primetime": g.primetime, "neutral": g.neutral,
            "rest_diff": g[f"{side}_rest"] - g[f"{other}_rest"],
        })
        rows.append(r)
    return pd.concat(rows, ignore_index=True)


def _usage(picks: pd.DataFrame, tg: pd.DataFrame) -> pd.DataFrame:
    """Per (season, week, team): cumulative earlier share, and survivor-weighted
    fraction of still-alive entrants who have already used the team."""
    p = picks.copy()
    p["team"] = p.team.replace(TEAM_CODE_MAP)
    p["s"] = p.yahoo_pick_pct / p.groupby(["season", "week"]).yahoo_pick_pct.transform("sum")
    p = p.merge(tg[KEYS + ["won"]], on=KEYS, how="left")
    p["won"] = p.won.fillna(1.0)  # share on a team with no game: entrant survives
    out = []
    for season, ps in p.groupby("season"):
        teams = sorted(set(tg.loc[tg.season == season, "team"]) | set(ps.team))
        u = pd.Series(0.0, index=teams)       # fraction of alive entrants who used team
        cum = pd.Series(0.0, index=teams)     # plain sum of earlier weekly shares
        alive = 1.0
        weeks = sorted(set(tg.loc[tg.season == season, "week"]))
        by_week = {w: d.set_index("team") for w, d in ps.groupby("week")}
        for w in weeks:
            out.append(pd.DataFrame({"season": season, "week": w, "team": teams,
                                     "used_frac": u.values, "cum_share": cum.values,
                                     "alive_frac": alive}))
            if w not in by_week:
                continue
            d = by_week[w]
            s = d.s.reindex(teams, fill_value=0.0)
            won = d.won.reindex(teams, fill_value=1.0)
            survive = float((s * won).sum())
            if survive <= 0:
                continue
            others_surv = survive - s * won
            prior_users = (u / (1 - s).clip(lower=1e-9)).clip(upper=1.0)
            u = (s * won + prior_users * others_surv) / survive
            cum = cum + s
            alive *= survive
    return pd.concat(out, ignore_index=True)


def weeks_in_season(season) -> np.ndarray:
    """Regular-season length, known before the season: 17 weeks through 2020, 18 from 2021."""
    return np.where(np.asarray(season) <= 2020, 17, 18)


def build_context(games: pd.DataFrame | None = None, picks: pd.DataFrame | None = None) -> pd.DataFrame:
    """games: nflverse-format schedule (scores needed only for weeks before the one predicted).
    picks: season, week, team, yahoo_pick_pct for earlier weeks. Defaults: the raw files."""
    if games is None or picks is None:
        games, picks = load_raw()
    tg = _team_games(games)
    usage = _usage(picks, tg)
    ctx = tg.drop(columns="won").merge(usage, on=KEYS, how="left")

    # Team strength so far: mean pre-game win probability in earlier games this season.
    tg = tg.sort_values(["season", "team", "week"])
    tg["strength_sofar"] = (tg.groupby(["season", "team"]).wp
                            .transform(lambda x: x.shift().expanding().mean()))
    ctx = ctx.merge(tg[KEYS + ["strength_sofar"]], on=KEYS, how="left")
    ctx["strength_sofar"] = ctx.strength_sofar.fillna(0.5)  # week 1: no earlier games

    ctx["avail_log"] = np.log(1 - ctx.used_frac.clip(upper=0.99) + 0.01)
    ctx["week_frac"] = ctx.week / weeks_in_season(ctx.season)
    ctx["n_teams"] = ctx.groupby(["season", "week"]).team.transform("size")
    return ctx.drop(columns=["wp"])


CONTEXT_COLS = ["used_frac", "cum_share", "avail_log", "alive_frac", "strength_sofar",
                "is_home", "div_game", "primetime", "neutral", "rest_diff", "week_frac", "n_teams"]


def add_context(df: pd.DataFrame, ctx: pd.DataFrame | None = None) -> pd.DataFrame:
    ctx = build_context() if ctx is None else ctx
    out = df.merge(ctx[KEYS + CONTEXT_COLS], on=KEYS, how="left", validate="one_to_one")
    assert len(out) == len(df) and out[CONTEXT_COLS].notna().all().all(), "context missing for some rows"
    return out
