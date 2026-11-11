"""Join Yahoo pick shares to played nflverse regular-season games."""

import argparse
import csv
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path


DATA = Path(__file__).resolve().parents[2] / "data"
YAHOO_TO_NFLVERSE = {"LAR": "LA", "WSH": "WAS"}


def read_picks(path):
    picks = {}
    with path.open(encoding="utf-8-sig", newline="") as source:
        for row in csv.DictReader(source):
            team = row["team"].strip().upper()
            key = (int(row["season"]), int(row["week"]), YAHOO_TO_NFLVERSE.get(team, team))
            if key in picks:
                raise ValueError(f"Duplicate Yahoo team-week after mapping team codes: {key}")
            picks[key] = row["yahoo_pick_pct"].strip()
    return picks


def join_games(path, picks):
    teams_by_week = defaultdict(list)
    seen = set()
    with path.open(encoding="utf-8-sig", newline="") as source:
        for game in csv.DictReader(source):
            if game["game_type"] != "REG" or not (game["home_score"] and game["away_score"]):
                continue
            season, week = int(game["season"]), int(game["week"])
            for side, opponent_side in (("away", "home"), ("home", "away")):
                team = game[f"{side}_team"]
                key = (season, week, team)
                if key in seen:
                    raise ValueError(f"Duplicate nflverse team-week: {key}")
                seen.add(key)
                teams_by_week[season, week].append({
                    "season": season,
                    "week": week,
                    "game_id": game["game_id"],
                    "team": team,
                    "opponent": game[f"{opponent_side}_team"],
                    "side": side,
                    "team_closing_moneyline": game[f"{side}_moneyline"],
                    "opponent_closing_moneyline": game[f"{opponent_side}_moneyline"],
                    "yahoo_pick_pct": picks.get(key, ""),
                })
    return teams_by_week, seen


def audit_week(season, week, rows, picks, unmatched_count):
    reported = [Decimal(row["yahoo_pick_pct"]) for row in rows if row["yahoo_pick_pct"]]
    missing_picks = len(rows) - len(reported)
    missing_odds = sum(not row["team_closing_moneyline"] for row in rows)
    total = sum(reported) if reported else None
    if season == 2025 and 12 <= week <= 18:
        status = "excluded_2025_weeks_12_18"
    elif missing_picks or missing_odds:
        status = "incomplete"
    elif not 98 <= total <= 102:
        status = "review_pick_total"
    else:
        status = "usable"
    return {
        "season": season,
        "week": week,
        "games": len(rows) // 2,
        "teams": len(rows),
        "matched_yahoo_rows": sum((season, week, row["team"]) in picks for row in rows),
        "missing_pick_shares": missing_picks,
        "missing_moneylines": missing_odds,
        "unmatched_yahoo_rows": unmatched_count,
        "raw_pick_total_pct": total,
        "status": status,
    }


def write_csv(path, rows, fieldnames):
    with path.open("w", encoding="utf-8", newline="") as target:
        writer = csv.DictWriter(target, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--games", type=Path, default=DATA / "raw" / "nflverse_2024_week8.csv")
    parser.add_argument("--picks", type=Path, default=DATA / "raw" / "yahoo_2024_week8.csv")
    parser.add_argument("--output", type=Path, default=DATA / "processed" / "demo" / "demo_week_data_2024_week_08.csv")
    parser.add_argument("--audit", type=Path, help="Save the week-by-week audit to a CSV.")
    parser.add_argument("--usable-output", type=Path, help="Save usable weeks with normalized shares.")
    args = parser.parse_args()

    picks = read_picks(args.picks)
    teams_by_week, seen = join_games(args.games, picks)
    if not teams_by_week:
        parser.error("No played regular-season games found.")

    unmatched = sorted(picks.keys() - seen)
    unmatched_counts = Counter(key[:2] for key in unmatched)
    audit = [
        audit_week(season, week, rows, picks, unmatched_counts[season, week])
        for (season, week), rows in sorted(teams_by_week.items())
    ]
    print(",".join(audit[0]))
    for row in audit:
        print(",".join("" if value is None else str(value) for value in row.values()))
    if unmatched:
        print("Yahoo rows without a played nflverse game:", unmatched)

    joined = [row for _, rows in sorted(teams_by_week.items()) for row in rows]
    fields = list(joined[0])
    write_csv(args.output, joined, fields)
    if args.audit:
        write_csv(args.audit, audit, list(audit[0]))
    if args.usable_output:
        usable = [
            {
                **row,
                "normalized_pick_pct": Decimal(row["yahoo_pick_pct"]) * 100 / check["raw_pick_total_pct"],
            }
            for check in audit if check["status"] == "usable"
            for row in teams_by_week[check["season"], check["week"]]
        ]
        write_csv(args.usable_output, usable, [*fields, "normalized_pick_pct"])


if __name__ == "__main__":
    main()
