"""Print all four survivor recommendations for each 2026 week and whether they won."""

import argparse
import json
from pathlib import Path

from run_survivor import (
    ROOT,
    TRIALS,
    load_models,
    load_slates,
    load_winners_2026,
    model_slates_for,
    recommendations,
)


SLATES = ROOT / "data/processed/test/fresh_test_2026_weeks_01_09.csv"
LABELS = (("safest", "Safest"), ("second_safest", "2nd safest"),
          ("best_edge", "Best edge"), ("riskiest", "Riskiest"))
MODEL_NAMES = {"odds_only": "80% odds-only", "pick_history": "80% with pick history"}


def weekly_picks(pool_size, seed, only_week=None):
    """Return every recommendation for the selected 2026 weeks, with actual results."""
    models, hashes = load_models()
    weeks, games = load_slates(SLATES)
    if only_week is not None and (2026, only_week) not in weeks:
        available = ", ".join(str(week) for _, week in sorted(weeks))
        raise ValueError(f"2026 Week {only_week} is not in the data. Available weeks: {available}.")
    slates = model_slates_for(weeks)
    winners = load_winners_2026()
    args = argparse.Namespace(pool_size=pool_size, seed=seed)

    rows = []
    for key in sorted(weeks):
        week = key[1]
        if only_week is not None and week != only_week:
            continue
        # Each week is independent with no used teams, as in the benchmark.
        for model, result in recommendations(key, weeks, games, slates, models, args, ()).items():
            safe = result["safe_picks"]
            picks = {
                "safest": safe[0],
                "second_safest": safe[1] if len(safe) > 1 else None,
                "best_edge": result["best_edge"],
                "riskiest": result["biggest_return"],
            }
            rows.append({
                "week": week,
                "model": model,
                "picks": {
                    label: None if pick is None else {**pick, "won": (week, pick["team"]) in winners}
                    for label, pick in picks.items()
                },
            })
    return {"season": 2026, "pool_size": pool_size, "trials_per_week": TRIALS, "seed": seed,
            "used_teams": [], "model_sha256": hashes, "weeks": rows}


def print_table(report):
    print(f"2026 survivor picks · pool of {report['pool_size']} · seed {report['seed']} · "
          f"{report['trials_per_week']:,} trials per week · no used teams")
    header = f"{'Week':>4}  {'Model':<22}" + "".join(f"  {name:<17}" for _, name in LABELS)
    print(header)
    print("-" * len(header))
    for row in report["weeks"]:
        cells = []
        for label, _ in LABELS:
            pick = row["picks"][label]
            cells.append("none" if pick is None else
                         f"{pick['team']} {pick['win_probability']:.0%} {'W' if pick['won'] else 'L'}")
        print(f"{row['week']:>4}  {MODEL_NAMES[row['model']]:<22}" + "".join(f"  {cell:<17}" for cell in cells))
    print("\nEach cell shows the team, its win probability from closing odds, and the actual result (W or L).")
    print("Riskiest is the biggest-return underdog with at least a 30% win probability.")
    for label, name in LABELS:
        by_model = {}
        for row in report["weeks"]:
            pick = row["picks"][label]
            if pick:
                by_model.setdefault(row["model"], []).append(pick["won"])
        summary = ", ".join(f"{MODEL_NAMES[model]} {sum(wins)} of {len(wins)}"
                            for model, wins in by_model.items())
        print(f"{name} wins: {summary or 'no picks'}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pool-size", type=int, default=25, help="Entries still alive, including yours.")
    parser.add_argument("--seed", type=int, default=333)
    parser.add_argument("--week", type=int, help="Show one 2026 week instead of all of them.")
    parser.add_argument("--output", type=Path, help="Also save the full results as JSON.")
    args = parser.parse_args()

    try:
        report = weekly_picks(args.pool_size, args.seed, args.week)
    except ValueError as error:
        parser.error(str(error))
    print_table(report)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        print(f"Saved {args.output}")


if __name__ == "__main__":
    main()
