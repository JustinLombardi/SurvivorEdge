"""Test whether earlier Yahoo pick shares improve the 80% popularity model."""

import argparse
import json
from collections import defaultdict
from pathlib import Path

from train_expanded_model import FIT_QUERY, TEST_QUERY, describe_weeks, group_weeks, predict_week, save
from train_monotone_favorite_model import FEATURE_SCALES as ODDS_SCALES
from train_monotone_favorite_model import THRESHOLD, bend, fit_nonnegative_slopes
from train_odds_baseline import PENALTIES, evaluate, read_rows


ROOT = Path(__file__).resolve().parents[2]
FEATURE_SCALES = (*ODDS_SCALES, 1.0)
WEIGHT_NAMES = (
    "slope_at_or_below_threshold", "slope_above_threshold", "prior_pick_share_weight",
)


def with_pick_history(weeks):
    totals = defaultdict(float)
    history = {}
    for (season, week), slate in sorted(bend(weeks).items()):
        history[season, week] = [
            (team, (*features, totals[season, team]), share)
            for team, features, share in slate
        ]
        for team, _, share in slate:
            totals[season, team] += share
    return history


def compare(weeks, reference, weights):
    return {
        **describe_weeks(weeks),
        "monotone_80pct": evaluate(weeks, reference, predict_week),
        "with_pick_history": evaluate(weeks, weights, predict_week),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--database", type=Path, default=ROOT / "data" / "survivoredge.sqlite3")
    source.add_argument("--railway", action="store_true")
    parser.add_argument("--models-dir", type=Path, default=ROOT / "models")
    args = parser.parse_args()

    artifact = (args.models_dir / "monotone_80pct_experiment.json").read_text(encoding="utf-8")
    previous = json.loads(artifact)["selected"]
    reference = [previous[name] for name in WEIGHT_NAMES[:2]] + [0.0]
    groups = group_weeks(read_rows(args.database, args.railway, FIT_QUERY))
    training = with_pick_history(groups["training"])
    tuning = with_pick_history(groups["tuning"])
    candidates = []
    for label, penalty in PENALTIES:
        weights = fit_nonnegative_slopes(training, penalty, FEATURE_SCALES)
        candidates.append({
            "setting": label,
            "l2_strength": penalty,
            **dict(zip(WEIGHT_NAMES, weights)),
            **evaluate(tuning, weights, predict_week),
        })
    # Regularization was chosen by 2023 overall MAE before the switch to RMSE. Keep it so the fitted models stay frozen.
    selected = min(candidates, key=lambda candidate: candidate["overall_mae_pp"])
    weights = [selected[name] for name in WEIGHT_NAMES]

    test = with_pick_history(group_weeks(read_rows(args.database, args.railway, TEST_QUERY))["test"])
    result = {
        "model": "monotone_80pct_with_prior_pick_share",
        "win_probability_threshold": THRESHOLD,
        "prior_pick_share": "Sum of normalized Yahoo shares from earlier usable weeks in the same season, as fractions.",
        "training_feature_scales": list(FEATURE_SCALES),
        "source": "Railway model_team_weeks" if args.railway else f"{args.database.name}:model_team_weeks",
        "training": describe_weeks(training),
        "tuning": compare(tuning, reference, weights),
        "selected": selected,
        "candidates": candidates,
        "exploratory_test": {
            str(year): compare({key: slate for key, slate in test.items() if key[0] == year}, reference, weights)
            for year in (2024, 2025)
        },
    }
    output = args.models_dir / "pick_history_experiment.json"
    save(output, result)
    print(f"Selected {selected['setting']} penalty. Prior pick-share weight: {weights[2]:.4f}")
    for label, metrics in [("2023 tuning", result["tuning"]), *result["exploratory_test"].items()]:
        before = metrics["monotone_80pct"]
        after = metrics["with_pick_history"]
        print(f"{label}: overall RMSE {before['overall_rmse_pp']:.4f} -> {after['overall_rmse_pp']:.4f} pp, "
              f"top three RMSE {before['top_three_rmse_pp']:.4f} -> {after['top_three_rmse_pp']:.4f} pp")
    print(output)


if __name__ == "__main__":
    main()
