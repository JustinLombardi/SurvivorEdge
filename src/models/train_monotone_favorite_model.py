"""Fit a monotone odds-only popularity curve with a bend at 80%."""

import argparse
import json
from pathlib import Path

import numpy as np

from train_expanded_model import (
    FIT_QUERY, TEST_QUERY, describe_weeks, fit_weights, group_weeks, predict_week, save,
)
from train_odds_baseline import PENALTIES, evaluate, read_rows


ROOT = Path(__file__).resolve().parents[2]
THRESHOLD = 0.80
FEATURE_SCALES = (1.0, 0.10)


def bend(weeks):
    return {
        key: [(team, (min(features[0], THRESHOLD), max(0.0, features[0] - THRESHOLD)), share)
              for team, features, share in slate]
        for key, slate in weeks.items()
    }


def penalized_loss(weeks, weights, penalty, feature_scales=FEATURE_SCALES):
    loss = 0.0
    for slate in weeks.values():
        _, features, shares = zip(*slate)
        scores = np.asarray(features) @ weights
        loss += np.logaddexp.reduce(scores) - np.dot(shares, scores)
    scaled_weights = np.asarray(weights) * feature_scales
    return loss / len(weeks) + penalty * (scaled_weights @ scaled_weights) / 2


def fit_nonnegative_slopes(weeks, penalty, feature_scales=FEATURE_SCALES):
    weights, _ = fit_weights(weeks, penalty, feature_scales)
    if min(weights[:2]) >= 0:
        return weights

    # At a constrained optimum, either or both odds slopes can be fixed at zero.
    # Any additional features remain unconstrained.
    candidates = []
    for fixed in ((0,), (1,), (0, 1)):
        free = [index for index in range(len(feature_scales)) if index not in fixed]
        candidate = [0.0] * len(feature_scales)
        if free:
            reduced = {
                key: [(team, tuple(features[index] for index in free), share)
                      for team, features, share in slate]
                for key, slate in weeks.items()
            }
            scales = tuple(feature_scales[index] for index in free)
            free_weights, _ = fit_weights(reduced, penalty, scales)
            for index, value in zip(free, free_weights):
                candidate[index] = value
        if min(candidate[:2]) >= 0:
            candidates.append(candidate)
    return min(candidates, key=lambda candidate: penalized_loss(weeks, candidate, penalty, feature_scales))


def describe(weeks):
    return {
        **describe_weeks(weeks),
        "teams_above_80pct": sum(features[1] > 0 for slate in weeks.values()
                                 for _, features, _ in slate),
    }


def compare(weeks, baseline_weight, weights):
    return {
        **describe(weeks),
        "baseline": evaluate(weeks, [baseline_weight, baseline_weight], predict_week),
        "monotone_80pct": evaluate(weeks, weights, predict_week),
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
    training, tuning = bend(groups["training"]), bend(groups["tuning"])
    candidates = []
    for label, penalty in PENALTIES:
        weights = fit_nonnegative_slopes(training, penalty)
        candidates.append({
            "setting": label, "l2_strength": penalty,
            "slope_at_or_below_threshold": weights[0], "slope_above_threshold": weights[1],
            **evaluate(tuning, weights, predict_week),
        })
    # Regularization was chosen by 2023 overall MAE before the switch to RMSE. Keep it so the fitted models stay frozen.
    selected = min(candidates, key=lambda candidate: candidate["overall_mae_pp"])
    weights = [selected["slope_at_or_below_threshold"], selected["slope_above_threshold"]]
    artifact = {
        "model": "monotone_favorite_conditional_logit",
        "win_probability_threshold": THRESHOLD,
        "training_feature_scales": list(FEATURE_SCALES),
        "source": "Railway model_team_weeks" if args.railway else f"{args.database.name}:model_team_weeks",
        "training": describe(training),
        "tuning": compare(tuning, baseline_weight, weights),
        "selected": selected,
        "candidates": candidates,
    }
    output = args.models_dir / "monotone_80pct_experiment.json"
    test = bend(group_weeks(read_rows(args.database, args.railway, TEST_QUERY))["test"])
    artifact["exploratory_test"] = {
        str(year): compare({key: slate for key, slate in test.items() if key[0] == year},
                           baseline_weight, weights)
        for year in (2024, 2025)
    }
    save(output, artifact)
    print(f"Selected {selected['setting']} penalty. Slopes: {weights[0]:.4f} below, {weights[1]:.4f} above.")
    for label, result in [("2023 tuning", artifact["tuning"]), *artifact["exploratory_test"].items()]:
        baseline_rmse = result["baseline"]["overall_rmse_pp"]
        model_rmse = result["monotone_80pct"]["overall_rmse_pp"]
        print(f"{label}: {result['teams_above_80pct']} teams above 80%, "
              f"baseline RMSE {baseline_rmse:.4f}, monotone RMSE {model_rmse:.4f} pp")
    print(output)


if __name__ == "__main__":
    main()
