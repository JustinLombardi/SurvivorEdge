"""Run a closing-odds demo or compare survivor policies on 2026 Weeks 1–9."""

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path
from statistics import mean

from one_week import TRIALS, draw_week, rank_picks, realized_score


ROOT = Path(__file__).resolve().parents[2]
REPO = ROOT.parent
sys.path.insert(0, str(ROOT / "src" / "data"))
sys.path.insert(0, str(ROOT / "src" / "models"))
from build_features import implied_probability, read_csv
from evaluate_fresh_2026 import load_weights
from join_team_weeks import YAHOO_TO_NFLVERSE
from train_expanded_model import predict_week
from train_monotone_favorite_model import bend
from train_pick_history_model import WEIGHT_NAMES, with_pick_history


DEMO_USED = ("BUF", "KC", "NYJ", "SF", "CHI", "PHI", "WAS")


def load_slates(path):
    weeks = defaultdict(list)
    game_ids = defaultdict(list)
    for row in sorted(read_csv(path), key=lambda row: (int(row["season"]), int(row["week"]), row["team"])):
        key = int(row["season"]), int(row["week"])
        own = implied_probability(row["team_closing_moneyline"])
        opponent = implied_probability(row["opponent_closing_moneyline"])
        weeks[key].append((row["team"], (own / (own + opponent),), float(row["normalized_pick_pct"]) / 100))
        game_ids[key].append(row["game_id"])
    return weeks, game_ids


def recommendations(key, weeks, games, model_slates, models, args, used):
    teams, inputs, _ = zip(*weeks[key])
    probabilities = [values[0] for values in inputs]
    winners, draws = draw_week(games[key], probabilities, args.pool_size, args.seed + key[1])
    return {
        label: rank_picks(teams, probabilities,
                          predict_week([row[1] for row in model_slates[label][key]], weights),
                          winners, draws, used)
        for label, weights in models.items()
    }


def load_models():
    """Load both frozen opponent models and their SHA-256 file hashes."""
    odds, odds_hash = load_weights(REPO / "results/codex/monotone_80pct_experiment.json", WEIGHT_NAMES[:2])
    history, history_hash = load_weights(REPO / "results/codex/pick_history_experiment.json", WEIGHT_NAMES)
    return {"odds_only": odds, "pick_history": history}, {"odds_only": odds_hash, "pick_history": history_hash}


def model_slates_for(weeks):
    return {"odds_only": bend(weeks), "pick_history": with_pick_history(weeks)}


def load_winners_2026():
    """Return (week, team) for every 2026 game winner. Ties have no winner."""
    winners = set()
    for game in read_csv(REPO / "data/raw/nflverse_2026_weeks_01_09.csv"):
        away, home = int(game["away_score"]), int(game["home_score"])
        if away != home:
            winners.add((int(game["week"]), game["away_team"] if away > home else game["home_team"]))
    return winners


def benchmark(weeks, games, model_slates, models, args):
    # Make every selection before reading the actual game outcomes.
    picks = {}
    for key in sorted(weeks):
        options = recommendations(key, weeks, games, model_slates, models, args, ())
        picks[key] = {
            "safest": options["odds_only"]["safe_picks"][0]["team"],
            **{label: result["best_edge"]["team"] for label, result in options.items()},
        }

    winners = load_winners_2026()
    weekly = []
    for key, selected in picks.items():
        _, week = key
        survived_share = sum(share for team, _, share in weeks[key] if (week, team) in winners)
        policies = {}
        for label, team in selected.items():
            won = (week, team) in winners
            policies[label] = {
                "team": team, "won": won,
                "realized_score": realized_score(won, survived_share, args.pool_size),
            }
        weekly.append({"week": week, "yahoo_share_on_winners": survived_share, "policies": policies})

    return {
        "weeks": len(weekly),
        "weeks_with_different_best_edge_picks": sum(
            row["policies"]["odds_only"]["team"] != row["policies"]["pick_history"]["team"]
            for row in weekly
        ),
        "summary": {
            policy: {
                "wins": sum(row["policies"][policy]["won"] for row in weekly),
                "mean_realized_score": mean(row["policies"][policy]["realized_score"] for row in weekly),
            }
            for policy in ("safest", *models)
        },
        "weekly": weekly,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("demo", "benchmark"))
    parser.add_argument("--pool-size", type=int, default=25, help="Entries still alive, including yours.")
    parser.add_argument("--used", nargs="*", type=str.upper, help="Teams already used in the demo.")
    parser.add_argument("--seed", type=int, default=333)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.mode == "benchmark" and args.used is not None:
        parser.error("--used applies to the demo. The benchmark makes independent weekly picks.")

    models, hashes = load_models()
    file = ("features/test_2024_features.csv" if args.mode == "demo"
            else "test/fresh_test_2026_weeks_01_09.csv")
    weeks, games = load_slates(REPO / "data/processed" / file)
    model_slates = model_slates_for(weeks)
    report = {
        "mode": args.mode, "pool_size": args.pool_size, "trials_per_week": TRIALS,
        "seed": args.seed, "model_sha256": hashes,
    }
    if args.mode == "demo":
        used = list(DEMO_USED) if args.used is None else args.used
        used = [YAHOO_TO_NFLVERSE.get(team, team) for team in used]
        known = {team for slate in weeks.values() for team, _, _ in slate}
        if set(used) - known:
            parser.error("Unknown used team codes: " + ", ".join(sorted(set(used) - known)))
        report.update(season=2024, week=8, used_teams=used,
                      recommendations=recommendations((2024, 8), weeks, games, model_slates, models, args, used))
    else:
        report.update(season=2026, used_teams=[], **benchmark(weeks, games, model_slates, models, args))

    content = json.dumps(report, indent=2) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(content, encoding="utf-8")
        print(f"Saved {args.output}")
    else:
        print(content, end="")


if __name__ == "__main__":
    main()
