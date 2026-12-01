"""Explore an odds-only popularity model with an extra slope above 90%."""

import argparse
import json
from pathlib import Path

from train_expanded_model import (
    FIT_QUERY, TEST_QUERY, describe_weeks, fit_weights, group_weeks, predict_week, save,
)
from train_odds_baseline import PENALTIES, evaluate, read_rows


ROOT = Path(__file__).resolve().parents[2]
THRESHOLD = 0.90
FEATURE_SCALES = (1.0, 0.05)


def favorite_features(weeks):
    return {
        key: [(team, (inputs[0], max(0.0, inputs[0] - THRESHOLD)), share)
              for team, inputs, share in slate]
        for key, slate in weeks.items()
    }


def describe(weeks):
    return {
        **describe_weeks(weeks),
        "teams_above_90pct": sum(inputs[0] > THRESHOLD for slate in weeks.values()
                                 for _, inputs, _ in slate),
    }


def compare(weeks, baseline_weight, weights):
    baseline = [baseline_weight, 0.0]
    return {
        **describe(weeks),
        "baseline": evaluate(weeks, baseline, predict_week),
        "heavy_favorite": evaluate(weeks, weights, predict_week),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--database", type=Path, default=ROOT / "data" / "survivoredge.sqlite3")
    source.add_argument("--railway", action="store_true")
    parser.add_argument("--models-dir", type=Path, default=ROOT / "models")
    args = parser.parse_args()

    baseline = json.loads((args.models_dir / "odds_only_baseline.json").read_text(encoding="utf-8"))
    baseline_weight = baseline["selected"]["weight"]
    groups = group_weeks(read_rows(args.database, args.railway, FIT_QUERY))
    training = favorite_features(groups["training"])
    tuning = favorite_features(groups["tuning"])
    candidates = []
    for label, penalty in PENALTIES:
        weights, iterations = fit_weights(training, penalty, FEATURE_SCALES)
        metrics = evaluate(tuning, weights, predict_week)
        candidates.append({
            "setting": label,
            "l2_strength": penalty,
            "win_probability_weight": weights[0],
            "above_threshold_weight": weights[1],
            "iterations": iterations,
            **metrics,
        })
    # Regularization was chosen by 2023 overall MAE before the switch to RMSE. Keep it so the fitted models stay frozen.
    selected = min(candidates, key=lambda candidate: candidate["overall_mae_pp"])
    weights = [selected["win_probability_weight"], selected["above_threshold_weight"]]
    artifact = {
        "model": "heavy_favorite_conditional_logit",
        "win_probability_threshold": THRESHOLD,
        "training_feature_scales": list(FEATURE_SCALES),
        "source": "Railway model_team_weeks" if args.railway else f"{args.database.name}:model_team_weeks",
        "training": describe(training),
        "tuning": compare(tuning, baseline_weight, weights),
        "selected": selected,
        "candidates": candidates,
    }
    output = args.models_dir / "heavy_favorite_experiment.json"
    save(output, artifact)

    test = favorite_features(group_weeks(read_rows(args.database, args.railway, TEST_QUERY))["test"])
    artifact["exploratory_test"] = {
        str(year): compare({key: slate for key, slate in test.items() if key[0] == year},
                           baseline_weight, weights)
        for year in (2024, 2025)
    }
    save(output, artifact)
    print(f"Selected {selected['setting']} penalty. Additional slope: {weights[1]:.4f}")
    for label, result in [("2023 tuning", artifact["tuning"]), *artifact["exploratory_test"].items()]:
        baseline_rmse = result["baseline"]["overall_rmse_pp"]
        favorite_rmse = result["heavy_favorite"]["overall_rmse_pp"]
        print(f"{label}: {result['teams_above_90pct']} teams above 90%, "
              f"baseline RMSE {baseline_rmse:.4f}, heavy-favorite RMSE {favorite_rmse:.4f} pp")
    print(output)


if __name__ == "__main__":
    main()
