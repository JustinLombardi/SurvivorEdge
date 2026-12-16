"""Score the frozen odds-only, 80%, and pick-history models on 2026 Weeks 1–9."""

import argparse
import hashlib
import json
import math
import sys
from pathlib import Path

from train_expanded_model import describe_weeks, group_weeks, predict_week, save
from train_monotone_favorite_model import bend
from train_odds_baseline import evaluate
from train_pick_history_model import WEIGHT_NAMES, with_pick_history


ROOT = Path(__file__).resolve().parents[2]
REPO = ROOT.parent
sys.path.insert(0, str(ROOT / "src" / "data"))
from build_features import implied_probability, read_csv


def read_weeks(path):
    rows = []
    for row in read_csv(path):
        probability = implied_probability(row["team_closing_moneyline"])
        opponent_probability = implied_probability(row["opponent_closing_moneyline"])
        rows.append((
            int(row["season"]), int(row["week"]), row["team"], "fresh_test",
            probability / (probability + opponent_probability), 0, 0.0,
            float(row["normalized_pick_pct"]),
        ))
    weeks = group_weeks(sorted(rows, key=lambda row: row[:3]))["fresh_test"]
    if set(weeks) != {(2026, week) for week in range(1, 10)}:
        raise ValueError("Expected nine complete weeks from the 2026 fresh test")
    return weeks


def load_weights(path, names):
    data = path.read_bytes()
    model = json.loads(data)
    if model["win_probability_threshold"] != 0.80:
        raise ValueError(f"Expected the locked 80% cutoff in {path.name}")
    return [model["selected"][name] for name in names], hashlib.sha256(data).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path,
                        default=REPO / "data/processed/test/fresh_test_2026_weeks_01_09.csv")
    parser.add_argument("--models-dir", type=Path, default=REPO / "results" / "codex")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    baseline_data = (args.models_dir / "odds_only_baseline.json").read_bytes()
    baseline_weight = json.loads(baseline_data)["selected"]["weight"]
    # The two segments sum to the original win probability. Equal slopes recover the baseline.
    baseline_weights = [baseline_weight, baseline_weight]
    odds_weights, odds_hash = load_weights(args.models_dir / "monotone_80pct_experiment.json", WEIGHT_NAMES[:2])
    history_weights, history_hash = load_weights(args.models_dir / "pick_history_experiment.json", WEIGHT_NAMES)
    weeks = read_weeks(args.data)
    odds_weeks = bend(weeks)
    history_weeks = with_pick_history(weeks)

    def score(odds_slates, history_slates):
        return {
            "odds_only_baseline": evaluate(odds_slates, baseline_weights, predict_week),
            "monotone_80pct": evaluate(odds_slates, odds_weights, predict_week),
            "with_pick_history": evaluate(history_slates, history_weights, predict_week),
        }

    for slates, weights in (
        (odds_weeks, baseline_weights), (odds_weeks, odds_weights), (history_weeks, history_weights),
    ):
        for slate in slates.values():
            if not math.isclose(sum(predict_week([row[1] for row in slate], weights)), 1.0, abs_tol=1e-12):
                raise ValueError("Predicted shares did not total 100%")
    report = {
        **describe_weeks(weeks),
        "season": 2026,
        "first_week": 1,
        "last_week": 9,
        "data_file": args.data.name,
        "model_sha256": {
            "odds_only_baseline": hashlib.sha256(baseline_data).hexdigest(),
            "monotone_80pct": odds_hash,
            "with_pick_history": history_hash,
        },
        "aggregate": score(odds_weeks, history_weeks),
        "weekly": {
            str(week): score({(year, week): odds_weeks[year, week]},
                             {(year, week): history_weeks[year, week]})
            for year, week in sorted(weeks)
        },
    }
    output = args.output or args.models_dir / "fresh_2026_weeks_01_09.json"
    save(output, report)
    for label, metrics in report["aggregate"].items():
        print(f"{label}: overall RMSE {metrics['overall_rmse_pp']:.4f} pp, "
              f"top three RMSE {metrics['top_three_rmse_pp']:.4f} pp")
    print(output)


if __name__ == "__main__":
    main()
