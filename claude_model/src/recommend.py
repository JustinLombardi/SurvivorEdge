"""One-week survivor pick recommendation built on the frozen pick-share model.

For each team you haven't used, it estimates the expected value (EV) of picking it this
week by simulation:
  - Each game's winner is drawn from the no-vig closing-line win probability.
  - The other N-1 entrants' picks are drawn from the predicted pick shares.
  - If your team wins, your equity is N / (1 + K), where K is the number of other entrants
    who also survived. That's your share of the pot if the pool ended this week, relative
    to an even split (1.0 = fair share). If you lose, it's 0, except when every entrant
    loses: most pools then carry everyone forward, so it counts as 1.0.
The recommended pick maximizes EV. A team many others are on earns less when it wins,
because more survivors share the pot. A safer team that is heavily picked can therefore
rank below a slightly riskier, less popular one. That is the safety-vs-payoff balance.

Limits (documented in docs/reviews/stage4_review.md): one-week horizon (it does not save
strong teams for later weeks); games are treated as independent; other entrants pick
independently according to the predicted shares; ties count as losses.

Command line (uses the frozen model and the data in data/):
    python src/recommend.py --season 2025 --week 9 --pool-size 500 --used BUF,DET,KC
For new data (e.g. 2026), add --rows <team-week csv> --games <nflverse games csv>.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from features import add_features


def evaluate_picks(week: pd.DataFrame, share_col: str, pool_size: int, n_sims: int = 20000,
                   seed: int = 0, win_col: str = "win_prob") -> pd.DataFrame:
    """EV of picking each team in one week. `week` has one row per team with game_id,
    team, opponent, side, a share column (percent, sums to ~100) and a win probability."""
    if pool_size < 1:
        raise ValueError("pool_size must be at least 1 (you)")
    w = week.reset_index(drop=True)
    rng = np.random.default_rng(seed)
    T = len(w)
    # Game outcomes: one draw per game, applied to both teams.
    home = w[w.side == "home"].set_index("game_id")
    u = rng.random((n_sims, len(home)))
    home_wins = pd.DataFrame(u < home[win_col].to_numpy()[None, :], columns=home.index)
    W = np.empty((n_sims, T), bool)
    for i, r in w.iterrows():
        hw = home_wins[r.game_id].to_numpy()
        W[:, i] = hw if r.side == "home" else ~hw
    # Other entrants' picks.
    others = pool_size - 1
    p = np.clip(w[share_col].to_numpy(float), 0, None)
    p = p / p.sum()
    C = rng.multinomial(others, p, size=n_sims) if others > 0 else np.zeros((n_sims, T), int)
    K = (C * W).sum(1)                                   # other survivors per simulation
    eq_if_win = pool_size / (1.0 + K)
    rows = []
    for i, r in w.iterrows():
        won = W[:, i]
        eq = np.where(won, eq_if_win, np.where(K == 0, 1.0, 0.0))
        rows.append({"team": r.team, "opponent": r.opponent, "win_prob": float(r[win_col]),
                     "pick_share": float(r[share_col]),
                     "others_surviving_if_win": float(K[won].mean() / others) if others and won.any() else np.nan,
                     "ev": float(eq.mean()), "ev_se": float(eq.std() / np.sqrt(n_sims))})
    return pd.DataFrame(rows).sort_values("ev", ascending=False).reset_index(drop=True)


def recommend(week: pd.DataFrame, pool_size: int, used=(), share_col: str = "predicted_pick_pct",
              min_win_prob: float = 0.0, n_sims: int = 20000, seed: int = 0) -> dict:
    """Recommendation for one week. Returns the EV table for available teams, the EV pick
    and the safest pick (highest win probability)."""
    week = week if "win_prob" in week else add_features(week)
    ev = evaluate_picks(week, share_col, pool_size, n_sims, seed)
    avail = ev[~ev.team.isin(set(used)) & (ev.win_prob >= min_win_prob)].reset_index(drop=True)
    if avail.empty:
        raise ValueError("no available team meets the constraints")
    return {"table": avail, "ev_pick": avail.iloc[0].team,
            "safest_pick": avail.loc[avail.win_prob.idxmax(), "team"]}


def predicted_week(season: int, week: int, rows_path: Path | None = None,
                   games_path: Path | None = None) -> pd.DataFrame:
    """Frozen-model predictions for one week, using only earlier weeks for context."""
    import frozen
    from build_dataset import GAMES_FILE, OUT_DIR
    from context_features import build_context
    if rows_path is None:
        rows = pd.concat([pd.read_csv(p) for p in sorted(OUT_DIR.glob("*.csv")) if p.name != "dropped_rows.csv"])
    else:
        rows = pd.read_csv(rows_path)
    rows = rows[rows.season == season]
    games = pd.read_csv(games_path or GAMES_FILE)
    games = games[games.season == season]
    ctx = build_context(games, rows[["season", "week", "team", "yahoo_pick_pct"]]) if rows_path else build_context()
    wk = rows[rows.week == week].copy()
    if wk.empty:
        raise SystemExit(f"no rows for {season} week {week}")
    wk["predicted_pick_pct"] = frozen.predict(wk, ctx)
    return add_features(wk)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--season", type=int, required=True)
    ap.add_argument("--week", type=int, required=True)
    ap.add_argument("--pool-size", type=int, required=True, help="entrants still alive, including you")
    ap.add_argument("--used", default="", help="comma-separated team codes you already used (nflverse codes)")
    ap.add_argument("--min-win-prob", type=float, default=0.0, help="only consider teams at least this likely to win")
    ap.add_argument("--sims", type=int, default=20000)
    ap.add_argument("--rows", type=Path)
    ap.add_argument("--games", type=Path)
    a = ap.parse_args()
    used = [t.strip().upper() for t in a.used.split(",") if t.strip()]
    wk = predicted_week(a.season, a.week, a.rows, a.games)
    unknown = set(used) - set(pd.concat([wk.team, wk.opponent]))
    if unknown:
        print(f"Note: {sorted(unknown)} not playing this week (or unknown codes); ignored for this week.")
    r = recommend(wk, a.pool_size, used, min_win_prob=a.min_win_prob, n_sims=a.sims)
    t = r["table"].copy()
    t["win_prob"] = (100 * t.win_prob).round(1)
    t["pick_share"] = t.pick_share.round(1)
    t["others_surviving_if_win"] = (100 * t.others_surviving_if_win).round(1)
    t["ev"] = t.ev.round(3)
    print(f"{a.season} Week {a.week}, pool of {a.pool_size}, used: {', '.join(used) or 'none'}")
    print(t.drop(columns="ev_se").head(12).to_string(index=False))
    print(f"\nEV pick: {r['ev_pick']}   Safest pick: {r['safest_pick']}")
    print("EV = expected share of the pot relative to an even split if the pool ended this week (1.0 = fair).")


if __name__ == "__main__":
    main()
