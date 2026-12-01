"""Fit the expanded pick-share model and compare both locked models."""

import argparse
import json
import math
from collections import defaultdict
from pathlib import Path

import numpy as np

from train_odds_baseline import PENALTIES, evaluate, read_rows


ROOT = Path(__file__).resolve().parents[2]
FEATURES = ("win_probability", "is_home", "srs_difference")
FEATURE_SCALES = (1.0, 1.0, 10.0)
SELECT_FEATURES = """
    SELECT season, week, team_code, data_split,
           win_probability, is_home, srs_difference, normalized_pick_pct
    FROM model_team_weeks
"""
ORDER = " ORDER BY season, week, team_code"
FIT_QUERY = SELECT_FEATURES + " WHERE data_split IN ('training', 'tuning')" + ORDER
TEST_QUERY = SELECT_FEATURES + """
    WHERE data_split = 'test' AND (season = 2024 OR (season = 2025 AND week <= 11))
""" + ORDER


def group_weeks(rows):
    groups = defaultdict(lambda: defaultdict(list))
    for season, week, team, split, win_probability, is_home, srs, pick_pct in rows:
        if not (0 < win_probability < 1 and is_home in (0, 1)
                and math.isfinite(srs) and 0 <= pick_pct <= 100):
            raise ValueError(f"Invalid features or target for {season} Week {week}, {team}")
        groups[split][season, week].append(
            (team, (win_probability, is_home, srs), pick_pct / 100)
        )
    for weeks in groups.values():
        for (season, week), slate in weeks.items():
            if len({team for team, _, _ in slate}) != len(slate):
                raise ValueError(f"Duplicate teams in {season} Week {week}")
            if not math.isclose(math.fsum(share for _, _, share in slate), 1, abs_tol=1e-9):
                raise ValueError(f"Pick shares do not total 100% in {season} Week {week}")
    return groups


def predict_week(features, weights):
    scores = np.asarray(features) @ weights
    exponential = np.exp(scores - scores.max())
    return exponential / exponential.sum()


def fit_weights(weeks, penalty, feature_scales=FEATURE_SCALES):
    slates = []
    for slate in weeks.values():
        _, features, observed = zip(*slate)
        design = np.asarray(features) / feature_scales
        slates.append((design, np.asarray(observed) @ design))

    def objective(weights, derivatives=False):
        losses = []
        gradient = np.zeros(len(feature_scales))
        hessian = np.zeros((len(feature_scales), len(feature_scales)))
        for design, observed_features in slates:
            scores = design @ weights
            highest = scores.max()
            exponential = np.exp(scores - highest)
            total = exponential.sum()
            losses.append(highest + np.log(total) - observed_features @ weights)
            if derivatives:
                predicted = exponential / total
                average = predicted @ design
                centered = design - average
                gradient += average - observed_features
                hessian += (centered.T * predicted) @ centered
        loss = math.fsum(losses) / len(slates) + penalty * (weights @ weights) / 2
        return (loss, gradient / len(slates) + penalty * weights,
                hessian / len(slates) + penalty * np.eye(len(feature_scales)))

    weights = np.zeros(len(feature_scales))
    for iteration in range(50):
        loss, gradient, hessian = objective(weights, derivatives=True)
        if np.max(np.abs(gradient)) < 1e-9:
            return (weights / feature_scales).tolist(), iteration
        step = np.linalg.solve(hessian, gradient)
        fraction = 1.0
        rounding = 8 * np.finfo(float).eps * max(1.0, abs(loss))
        while fraction > 1e-8:
            candidate = weights - fraction * step
            if objective(candidate)[0] <= loss - 0.0001 * fraction * (gradient @ step) + rounding:
                weights = candidate
                break
            fraction /= 2
        else:
            raise ValueError("Expanded fit could not find a decreasing Newton step")
    raise ValueError("Expanded fit did not converge")


def describe_weeks(weeks):
    return {"weeks": len(weeks), "rows": sum(map(len, weeks.values()))}


def save(path, content):
    path.write_text(json.dumps(content, indent=2) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--database", type=Path, default=ROOT / "data" / "survivoredge.sqlite3")
    source.add_argument("--railway", action="store_true")
    parser.add_argument("--models-dir", type=Path, default=ROOT / "models")
    args = parser.parse_args()
    baseline = json.loads((args.models_dir / "odds_only_baseline.json").read_text(encoding="utf-8"))
    groups = group_weeks(read_rows(args.database, args.railway, FIT_QUERY))
    if set(groups) != {"training", "tuning"}:
        raise ValueError("Both training and tuning weeks are required")
    candidates = []
    for label, penalty in PENALTIES:
        weights, iterations = fit_weights(groups["training"], penalty)
        metrics = evaluate(groups["tuning"], weights, predict_week)
        candidates.append({
            "setting": label, "l2_strength": penalty, "weights": dict(zip(FEATURES, weights)),
            "iterations": iterations, **metrics,
        })
        print(f"{label:8s} 2023 expanded RMSE={metrics['overall_rmse_pp']:.6f} pp")
    # Regularization was chosen by 2023 overall MAE before the switch to RMSE. Keep it so the fitted models stay frozen.
    selected = min(candidates, key=lambda model: model["overall_mae_pp"])
    save(args.models_dir / "expanded_pick_share.json", {
        "model": "expanded_conditional_logit",
        "features": list(FEATURES),
        "training_feature_scales": dict(zip(FEATURES, FEATURE_SCALES)),
        "optimizer": "Newton method with backtracking, gradient tolerance 1e-9",
        "source": "Railway model_team_weeks" if args.railway else f"{args.database.name}:model_team_weeks",
        "data": {split: describe_weeks(weeks) for split, weeks in groups.items()},
        "selected": selected,
        "candidates": candidates,
    })
    print(f"Selected {selected['setting']} regularization before opening the test splits.")

    weights = [selected["weights"][feature] for feature in FEATURES]
    test_groups = group_weeks(read_rows(args.database, args.railway, TEST_QUERY))
    test = test_groups["test"]
    if {season for season, _ in test} != {2024, 2025}:
        raise ValueError("Expected held-out weeks from both 2024 and 2025")
    comparison = {}
    for year in (2024, 2025):
        weeks = {key: slate for key, slate in test.items() if key[0] == year}
        odds_only_weeks = {
            key: [(team, inputs[0], share) for team, inputs, share in slate]
            for key, slate in weeks.items()
        }
        odds_only = evaluate(odds_only_weeks, baseline["selected"]["weight"])
        expanded = evaluate(weeks, weights, predict_week)
        comparison[str(year)] = {**describe_weeks(weeks), "baseline": odds_only, "expanded": expanded}
        print(f"{year}: baseline RMSE {odds_only['overall_rmse_pp']:.4f} / {odds_only['top_three_rmse_pp']:.4f} pp"
              f"  expanded RMSE {expanded['overall_rmse_pp']:.4f} / {expanded['top_three_rmse_pp']:.4f} pp")
    save(args.models_dir / "held_out_comparison.json", comparison)


if __name__ == "__main__":
    main()
