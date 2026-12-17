"""Score each cumulative preparation stage against a raw-input baseline."""
import json
import math
from collections import Counter

from compare_cleaning import REPO, audit_week, implied_probability, join_games, read_picks
from evaluate_fresh_2026 import read_weeks
from train_expanded_model import predict_week
from train_odds_baseline import evaluate, fit_weight
from train_pick_history_model import (
    FEATURE_SCALES, WEIGHT_NAMES, fit_nonnegative_slopes, with_pick_history,
)


def load_training():
    raw = REPO / "data/raw"
    picks = read_picks(raw / "yahoo_reported_pick_shares_2010_2025.csv")
    weeks, seen = join_games(raw / "nflverse_regular_season_2010_2025.csv", picks)
    unmatched = Counter(key[:2] for key in picks.keys() - seen)
    joined = {key: rows for key, rows in sorted(weeks.items()) if key[0] <= 2022}
    clean = {
        key: rows for key, rows in joined.items()
        if audit_week(*key, rows, picks, unmatched[key])["status"] == "usable"
    }
    return joined, clean


def training_slates(weeks, transformed=False):
    result = {}
    for key, rows in weeks.items():
        slate = []
        for row in sorted(rows, key=lambda item: item["team"]):
            if not row["team_closing_moneyline"] or not row["yahoo_pick_pct"]:
                continue
            odds = float(row["team_closing_moneyline"])
            if transformed:
                own = implied_probability(row["team_closing_moneyline"])
                other = implied_probability(row["opponent_closing_moneyline"])
                odds = own / (own + other)
            slate.append((row["team"], odds, float(row["yahoo_pick_pct"]) / 100))
        total = math.fsum(share for _, _, share in slate)
        if total <= 0:
            raise ValueError(f"No observed pick-share mass for {key}")
        result[key] = (
            [(team, odds, share / total) for team, odds, share in slate]
            if transformed else slate
        )
    return result


def load_test_slates():
    tests = read_weeks(REPO / "data/processed/test/fresh_test_2026_weeks_01_09.csv")
    probability_slates = {
        key: [(team, features[0], share) for team, features, share in rows]
        for key, rows in tests.items()
    }
    picks = read_picks(REPO / "data/raw/yahoo_2026_weeks_01_09.csv")
    games, _ = join_games(REPO / "data/raw/nflverse_2026_weeks_01_09.csv", picks)
    odds = {(key, row["team"]): float(row["team_closing_moneyline"])
            for key, rows in games.items() for row in rows}
    raw_test = {key: [(team, odds[key, team], share) for team, _, share in rows]
                for key, rows in tests.items()}

    return tests, probability_slates, raw_test


def score_odds_stage(name, training, evaluation):
    weight = fit_weight(training, 0.0)
    return {
        "stage": name, "training_weeks": len(training),
        "training_rows": sum(map(len, training.values())),
        "weights": {"odds": weight}, **evaluate(evaluation, weight),
    }


def score_final_stage(prepared, tests):
    history_train = with_pick_history({
        key: [(team, (probability,), share) for team, probability, share in rows]
        for key, rows in prepared.items()
    })
    weights = fit_nonnegative_slopes(history_train, 0.0, FEATURE_SCALES)
    return {
        "stage": "After feature selection", "training_weeks": len(history_train),
        "training_rows": sum(map(len, history_train.values())),
        "weights": dict(zip(WEIGHT_NAMES, weights)),
        **evaluate(with_pick_history(tests), weights, predict_week),
    }


def main():
    joined, clean = load_training()
    prepared = training_slates(clean, transformed=True)
    tests, probability_slates, raw_test = load_test_slates()
    result = {
        "test": "2026 Weeks 1–9",
        "test_weeks": len(tests),
        "test_rows": sum(map(len, tests.values())),
        "metric": "Overall RMSE in percentage points on common normalized targets",
        "stages": [
            score_odds_stage("Before preparation", training_slates(joined), raw_test),
            score_odds_stage("After cleaning", training_slates(clean), raw_test),
            score_odds_stage("After transformation", prepared, probability_slates),
            score_final_stage(prepared, tests),
        ],
    }
    baseline = result["stages"][0]["overall_rmse_pp"]
    for row in result["stages"]:
        row["delta_from_baseline_pp"] = row["overall_rmse_pp"] - baseline

    output = REPO / "results/codex"
    frozen = json.loads((output / "fresh_2026_weeks_01_09.json").read_text(encoding="utf-8"))
    for stage, model in zip(result["stages"][2:], ("odds_only_baseline", "with_pick_history")):
        if not math.isclose(stage["overall_rmse_pp"], frozen["aggregate"][model]["overall_rmse_pp"], abs_tol=1e-7):
            raise ValueError(f"{stage['stage']} did not reproduce the frozen model score")
    (output / "cumulative_preparation_comparison.json").write_text(
        json.dumps(result, indent=2) + "\n", encoding="utf-8"
    )
    for row in result["stages"]:
        print(f"{row['stage']}: {row['overall_rmse_pp']:.6f} ({row['delta_from_baseline_pp']:+.6f})")


if __name__ == "__main__":
    main()
