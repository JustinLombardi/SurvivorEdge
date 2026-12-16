"""Build a local SurvivorEdge SQLite database from the verified CSVs."""

import argparse
import csv
import sqlite3
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory

from join_team_weeks import YAHOO_TO_NFLVERSE


ROOT = Path(__file__).resolve().parents[2]
REPO = ROOT.parent
FEATURE_FILES = (
    "training_2010_2022_features.csv",
    "tuning_2023_features.csv",
    "test_2024_features.csv",
    "test_2025_weeks_01_11_features.csv",
)


def rows(path):
    with path.open(newline="", encoding="utf-8-sig") as source:
        yield from csv.DictReader(source)


def insert(connection, table, columns, records):
    fields = ", ".join(columns.split())
    values = ", ".join("?" for _ in columns.split())
    connection.executemany(f"INSERT INTO {table} ({fields}) VALUES ({values})", records)


def exclusion_reason(row):
    if row["status"] == "usable":
        return None
    if row["status"] == "excluded_2025_weeks_12_18":
        return "2025 Weeks 12–18 excluded by project rule"
    if row["status"] == "review_pick_total":
        return "Reported pick-share total outside 98%–102%"
    reasons = []
    if int(row["missing_pick_shares"]):
        reasons.append("Missing Yahoo pick share")
    if int(row["missing_moneylines"]):
        reasons.append("Missing closing moneyline")
    return ", ".join(reasons)


def load_database(connection, data):
    games = list(rows(data / "raw" / "nflverse_regular_season_2010_2025.csv"))
    picks = list(rows(data / "raw" / "yahoo_reported_pick_shares_2010_2025.csv"))
    teams = {game[side] for game in games for side in ("away_team", "home_team")}
    teams.update(YAHOO_TO_NFLVERSE.get(pick["team"], pick["team"]) for pick in picks)
    insert(connection, "teams", "team_code", ((team,) for team in sorted(teams)))

    game_fields = (
        "game_id season week gameday gametime away_team home_team location "
        "away_score home_score away_moneyline home_moneyline"
    )
    insert(connection, "games",
           game_fields.replace("gameday", "game_date").replace("gametime", "kickoff_et")
           .replace("location", "venue_type"),
           (tuple(game[field] or None for field in game_fields.split()) for game in games))

    audit_fields = (
        "season week games teams matched_yahoo_rows missing_pick_shares missing_moneylines "
        "unmatched_yahoo_rows raw_pick_total_pct status"
    )
    insert(connection, "weekly_audit", audit_fields + " exclusion_reason",
           ((*[row[field] or None for field in audit_fields.split()], exclusion_reason(row))
            for row in rows(data / "audits" / "weekly_audit_2010_2025.csv")))
    insert(connection, "survivor_picks", "season week team_code yahoo_team_code yahoo_pick_pct",
           ((row["season"], row["week"], YAHOO_TO_NFLVERSE.get(row["team"], row["team"]),
             row["team"], row["yahoo_pick_pct"] or None) for row in picks))

    game_teams = {game["game_id"]: {game["home_team"], game["away_team"]} for game in games}
    feature_fields = "season week game_id team normalized_pick_pct win_probability is_home srs_difference"
    features = []
    for filename in FEATURE_FILES:
        for row in rows(data / "processed" / "features" / filename):
            if {row["team"], row["opponent"]} != game_teams[row["game_id"]]:
                raise ValueError(f"Feature matchup differs from the schedule: {row['game_id']}")
            features.append(tuple(row[field] for field in feature_fields.split()))
    insert(connection, "team_week_features", feature_fields.replace(" team ", " team_code "), features)


def verify_database(connection):
    if connection.execute("PRAGMA integrity_check").fetchone() != ("ok",):
        raise ValueError("SQLite integrity check failed")
    if connection.execute("PRAGMA foreign_key_check").fetchone():
        raise ValueError("SQLite foreign key check failed")
    mismatch = connection.execute("""
        SELECT a.season, a.week
        FROM weekly_audit a
        LEFT JOIN model_team_weeks m ON m.season = a.season AND m.week = a.week
        WHERE a.status = 'usable'
        GROUP BY a.season, a.week, a.teams
        HAVING COUNT(m.team_code) <> a.teams
            OR COUNT(m.yahoo_pick_pct) <> a.teams
            OR ABS(SUM(m.normalized_pick_pct) - 100) > 0.000001
    """).fetchone()
    if mismatch:
        raise ValueError(f"Model rows do not match the weekly audit: {mismatch}")
    if connection.execute("""
        SELECT COUNT(*) FROM team_week_features
        WHERE NOT EXISTS (
            SELECT 1 FROM weekly_audit a
            WHERE a.season = team_week_features.season AND a.week = team_week_features.week
              AND a.status = 'usable'
        )
    """).fetchone()[0]:
        raise ValueError("Model features contain an excluded week")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=REPO / "data")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--replace", action="store_true", help="Rebuild an existing database from CSVs.")
    args = parser.parse_args()
    output = args.output or args.data_dir / "survivoredge.sqlite3"
    if output.exists() and not args.replace:
        parser.error(f"{output} already exists. Use --replace to rebuild it from the CSVs.")
    schema = (ROOT / "sql" / "schema.sql").read_text(encoding="utf-8")
    with TemporaryDirectory(dir=output.parent) as temporary:
        database = Path(temporary) / output.name
        with closing(sqlite3.connect(database)) as connection:
            connection.execute("PRAGMA foreign_keys = ON")
            connection.executescript(schema)
            with connection:
                load_database(connection, args.data_dir)
                verify_database(connection)
            for split, count in connection.execute(
                "SELECT data_split, COUNT(*) FROM model_team_weeks GROUP BY data_split"
            ):
                print(f"{split}: {count:,} team-week rows")
        database.replace(output)
    print(output)


if __name__ == "__main__":
    main()
