"""Stage 4b: backtest the recommendation tool on the test seasons (2024, 2025 Wks 1-11).

A single entrant plays each test season from Week 1 under each strategy, never repeating a
team. To judge every week's decision, the entrant keeps picking after a loss (survival is
reported separately). Strategies:
  EV, frozen-model shares   the tool as built
  EV, simple-baseline shares  same tool, shares from the Stage 1 baseline model
  EV, actual shares          the tool given the true pick shares (an upper bound for what
                             better share predictions could achieve; not usable in practice)
  Safest available          highest no-vig win probability among unused teams

Each pick is scored by its EV computed with the ACTUAL pick shares and closing-line win
probabilities, so the score reflects decision quality, not luck in that week's games.
Also reported: picks that won, the first losing week, and the realized equity.

Output: results/tables/stage4_recommendation_backtest.md / .csv
Run from the repository root (after frozen.py):
    python src/stage4_recommend_backtest.py
"""
from __future__ import annotations

import numpy as np
import pandas as pd

import frozen
from build_dataset import OUT_DIR, load_raw
from context_features import build_context
from models import BaselineOLS
from pipeline_config import training_rows
from recommend import evaluate_picks
from results_log import TABLE_DIR, _write
from stage3_modeling import prepare

POOLS = [100, 10000]
SIMS = 10000
STRATS = ["EV, frozen-model shares", "EV, simple-baseline shares", "EV, actual shares", "Safest available"]


def results_by_team(games: pd.DataFrame, season: int) -> dict:
    g = games[games.season == season]
    out = {}
    for _, r in g.iterrows():
        out[(r.week, r.home_team)] = r.home_score > r.away_score   # ties count as losses
        out[(r.week, r.away_team)] = r.away_score > r.home_score
    return out


def main():
    ctx = build_context()
    games, _ = load_raw()
    train = training_rows(prepare(pd.read_csv(OUT_DIR / "train.csv"), ctx))
    simple = BaselineOLS().fit(train)
    model, _ = frozen.load()

    rows_out, summ = [], []
    for name in ["test_2024", "test_2025_w1_11"]:
        d = prepare(pd.read_csv(OUT_DIR / f"{name}.csv"), ctx)
        d["p_frozen"], d["p_simple"] = model.predict(d), simple.predict(d)
        season = int(d.season.iloc[0])
        won = results_by_team(games, season)
        for N in POOLS:
            used = {s: set() for s in STRATS}
            alive = {s: True for s in STRATS}
            first_loss = {s: None for s in STRATS}
            for wk, w in d.groupby("week"):
                tabs = {c: evaluate_picks(w, c, N, SIMS, seed=wk).set_index("team")
                        for c in ["p_frozen", "p_simple", "normalized_pick_pct"]}
                true_ev = tabs["normalized_pick_pct"]
                # realized: survivors among others from actual shares and results
                win_share = sum(r.normalized_pick_pct for _, r in w.iterrows() if won[(wk, r.team)]) / 100
                k_real = (N - 1) * win_share
                for s in STRATS:
                    src = {"EV, frozen-model shares": "p_frozen", "EV, simple-baseline shares": "p_simple",
                           "EV, actual shares": "normalized_pick_pct"}.get(s)
                    tab = tabs[src] if src else true_ev
                    avail = tab[~tab.index.isin(used[s])]
                    pick = avail.ev.idxmax() if src else avail.win_prob.idxmax()
                    used[s].add(pick)
                    ok = bool(won[(wk, pick)])
                    if not ok and first_loss[s] is None:
                        first_loss[s] = wk
                    alive[s] = alive[s] and ok
                    rows_out.append({"set": name, "pool": N, "week": wk, "strategy": s, "pick": pick,
                                     "win_prob": float(true_ev.loc[pick, "win_prob"]),
                                     "actual_share": float(true_ev.loc[pick, "pick_share"]),
                                     "true_ev": float(true_ev.loc[pick, "ev"]), "won": ok,
                                     "realized_equity": N / (1 + k_real) if ok else 0.0})
            for s in STRATS:
                r = pd.DataFrame([x for x in rows_out if x["set"] == name and x["pool"] == N and x["strategy"] == s])
                summ.append({"set": name, "pool": N, "strategy": s, "weeks": len(r),
                             "mean_true_ev": r.true_ev.mean(), "mean_win_prob": r.win_prob.mean(),
                             "mean_actual_share": r.actual_share.mean(), "picks_won": int(r.won.sum()),
                             "first_loss_week": first_loss[s], "mean_realized_equity": r.realized_equity.mean()})

    det, sm = pd.DataFrame(rows_out), pd.DataFrame(summ)
    det.to_csv(TABLE_DIR / "stage4_recommendation_backtest_picks.csv", index=False, lineterminator="\n")
    sm.to_csv(TABLE_DIR / "stage4_recommendation_backtest.csv", index=False, lineterminator="\n")
    md = ["# Stage 4b: recommendation tool backtest on the test seasons\n",
          "One entrant per strategy, never repeating a team, keeps picking after a loss so every week is judged. "
          "**True EV** = the pick's expected share of the pot relative to an even split (1.0 = fair), computed "
          "with the ACTUAL pick shares and closing-line win probabilities (decision quality, not luck). "
          "Realized equity uses actual results. 'EV, actual shares' is an upper bound, not usable in practice.\n",
          "| Test set | Pool | Strategy | Mean true EV | Mean win prob | Mean share of pick | Picks won | First loss (week) | Mean realized equity |",
          "|---|---|---|---|---|---|---|---|---|"]
    for _, r in sm.iterrows():
        md.append(f"| {r.set} | {r.pool:,} | {r.strategy} | {r.mean_true_ev:.3f} | {100 * r.mean_win_prob:.1f}% "
                  f"| {r.mean_actual_share:.1f}% | {r.picks_won}/{r.weeks} | {r.first_loss_week or 'none'} "
                  f"| {r.mean_realized_equity:.3f} |")
    md += ["", "Weekly picks for every strategy: `stage4_recommendation_backtest_picks.csv`."]
    _write(TABLE_DIR / "stage4_recommendation_backtest.md", "\n".join(md) + "\n")
    print(sm.round(3).to_string())


if __name__ == "__main__":
    main()
