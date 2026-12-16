"""Add closing-odds and pre-week team strength features to the model splits."""

import argparse
import csv
from collections import defaultdict
from pathlib import Path

import numpy as np


DATA = Path(__file__).resolve().parents[3] / "data"
SPLITS = (
    ("training/verified_training_data_2010_2022.csv", "training_2010_2022_features.csv"),
    ("tuning/verified_tuning_data_2023.csv", "tuning_2023_features.csv"),
    ("test/verified_test_data_2024.csv", "test_2024_features.csv"),
    ("test/verified_test_data_2025_weeks_01_11.csv", "test_2025_weeks_01_11_features.csv"),
)


def read_csv(path):
    with path.open(newline="", encoding="utf-8-sig") as source:
        return list(csv.DictReader(source))


def implied_probability(moneyline):
    odds = int(moneyline)
    if abs(odds) < 100:
        raise ValueError(f"Invalid American moneyline: {moneyline}")
    return -odds / (100 - odds) if odds < 0 else 100 / (100 + odds)


def preweek_ratings(games):
    games_by_season = defaultdict(list)
    for game in games:
        if game["game_type"] == "REG" and game["home_score"] and game["away_score"]:
            games_by_season[game["season"]].append(game)

    ratings = {}
    for season, season_games in games_by_season.items():
        teams = sorted({game[side] for game in season_games for side in ("home_team", "away_team")})
        team_index = {team: index for index, team in enumerate(teams)}
        ordered = sorted(season_games, key=lambda game: int(game["week"]))
        matchups = np.zeros((len(ordered), len(teams)))
        margins = np.empty(len(ordered))
        for index, game in enumerate(ordered):
            matchups[index, team_index[game["home_team"]]] = 1
            matchups[index, team_index[game["away_team"]]] = -1
            margins[index] = int(game["home_score"]) - int(game["away_score"])

        first_game = {}
        for index, game in enumerate(ordered):
            first_game.setdefault(game["week"], index)
        for week, cutoff in first_game.items():
            # Minimum-norm least squares centers each connected set of teams at zero.
            values = np.zeros(len(teams)) if cutoff == 0 else np.linalg.lstsq(
                matchups[:cutoff], margins[:cutoff], rcond=None
            )[0]
            ratings[season, week] = dict(zip(teams, values))
    return ratings


def add_features(row, games_by_id, ratings):
    game = games_by_id[row["game_id"]]
    team_odds = implied_probability(row["team_closing_moneyline"])
    opponent_odds = implied_probability(row["opponent_closing_moneyline"])
    week_ratings = ratings[row["season"], row["week"]]
    return {
        **row,
        "win_probability": team_odds / (team_odds + opponent_odds),
        "is_home": int(game["location"] == "Home" and game["home_team"] == row["team"]),
        "srs_difference": float(week_ratings[row["team"]] - week_ratings[row["opponent"]]),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=DATA)
    parser.add_argument("--output-dir", type=Path)
    args = parser.parse_args()

    processed = args.data_dir / "processed"
    output = args.output_dir or processed / "features"
    games = read_csv(args.data_dir / "raw" / "nflverse_regular_season_2010_2025.csv")
    games_by_id = {game["game_id"]: game for game in games}
    ratings = preweek_ratings(games)
    feature_splits = {}
    for source, filename in SPLITS:
        rows = read_csv(processed / source)
        if not rows:
            raise ValueError(f"No rows in model split: {source}")
        feature_splits[filename] = [add_features(row, games_by_id, ratings) for row in rows]

    output.mkdir(parents=True, exist_ok=True)
    for filename, rows in feature_splits.items():
        with (output / filename).open("w", newline="", encoding="utf-8") as target:
            writer = csv.DictWriter(target, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
        print(f"{filename}: {len(rows):,} rows")


if __name__ == "__main__":
    main()
