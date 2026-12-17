"""Fit and tune the odds-only SurvivorEdge pick-share model."""

import argparse
import json
import math
import os
import sqlite3
from collections import defaultdict
from contextlib import closing
from getpass import getpass
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
REPO = ROOT.parent
PENALTIES = (("none", 0.0), ("light", 0.0001), ("moderate", 0.001))
# Every model keeps the penalty setting it was given on 2023, before RMSE became the
# only metric (decisions 22 and 23). Locking it keeps the fitted weights frozen.
LOCKED_SETTING = "none"
DATA_QUERY = """
    SELECT season, week, team_code, data_split, win_probability, normalized_pick_pct
    FROM model_team_weeks
    WHERE data_split IN ('training', 'tuning')
    ORDER BY season, week, team_code
"""


def read_rows(database, railway, query=DATA_QUERY):
    if railway:
        try:
            import psycopg
        except ImportError as error:
            raise ValueError('Install the PostgreSQL driver with: python -m pip install "psycopg[binary]"') from error
        url = os.environ.get("DATABASE_URL") or getpass("PostgreSQL connection URL: ")
        with psycopg.connect(url.strip(), connect_timeout=10) as connection:
            return connection.execute(query).fetchall()
    with closing(sqlite3.connect(f"{database.resolve().as_uri()}?mode=ro", uri=True)) as connection:
        return connection.execute(query).fetchall()


def group_weeks(rows):
    groups = {"training": defaultdict(list), "tuning": defaultdict(list)}
    for season, week, team, split, probability, pick_pct in rows:
        if not 0 < probability < 1 or not 0 <= pick_pct <= 100:
            raise ValueError(f"Invalid probability or pick share for {season} Week {week}, {team}")
        groups[split][season, week].append((team, probability, pick_pct / 100))

    for split, weeks in groups.items():
        if not weeks:
            raise ValueError(f"No usable {split} weeks")
        for (season, week), slate in weeks.items():
            if len({team for team, _, _ in slate}) != len(slate):
                raise ValueError(f"Duplicate teams in {season} Week {week}")
            if not math.isclose(math.fsum(share for _, _, share in slate), 1, abs_tol=1e-9):
                raise ValueError(f"Pick shares do not total 100% in {season} Week {week}")
    return groups


def predict_week(win_probabilities, weight):
    """Return predicted pick shares as fractions in slate order."""
    scores = [weight * probability for probability in win_probabilities]
    highest = max(scores)
    weights = [math.exp(score - highest) for score in scores]
    total = math.fsum(weights)
    return [value / total for value in weights]


def fit_weight(weeks, penalty):
    slates = []
    for slate in weeks.values():
        _, probabilities, shares = zip(*slate)
        observed = math.fsum(p * share for p, share in zip(probabilities, shares))
        slates.append((probabilities, observed, math.fsum(shares)))

    def gradient(weight):
        # Derivative of mean weekly cross-entropy plus penalty * weight² / 2.
        errors = (
            target_mass * math.fsum(p * predicted for p, predicted in zip(probabilities, predict_week(probabilities, weight)))
            - observed
            for probabilities, observed, target_mass in slates
        )
        return math.fsum(errors) / len(slates) + penalty * weight

    if abs(gradient(0.0)) < 1e-12:
        return 0.0
    lower, upper = -1.0, 1.0
    for _ in range(30):
        if gradient(lower) <= 0 <= gradient(upper):
            break
        lower *= 2
        upper *= 2
    else:
        raise ValueError("Could not find a finite optimum for the win-probability weight")

    for _ in range(50):
        middle = (lower + upper) / 2
        if gradient(middle) < 0:
            lower = middle
        else:
            upper = middle
    return (lower + upper) / 2


def evaluate(weeks, weight, predict=predict_week):
    errors = []
    top_errors = []
    for slate in weeks.values():
        _, inputs, observed = zip(*slate)
        predictions = predict(inputs, weight)
        week_errors = [100 * abs(actual - predicted) for actual, predicted in zip(observed, predictions)]
        errors.extend(week_errors)
        # Input is sorted by team code, which breaks ties at the top-three cutoff.
        top_indices = sorted(range(len(slate)), key=observed.__getitem__, reverse=True)[:3]
        top_errors.extend(week_errors[i] for i in top_indices)
    return {
        "overall_rmse_pp": math.sqrt(math.fsum(e * e for e in errors) / len(errors)),
        "top_three_rmse_pp": math.sqrt(math.fsum(e * e for e in top_errors) / len(top_errors)),
    }


def locked(candidates):
    """Return the candidate fitted with the locked penalty setting."""
    return next(candidate for candidate in candidates if candidate["setting"] == LOCKED_SETTING)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--database", type=Path, default=REPO / "data" / "survivoredge.sqlite3")
    source.add_argument("--railway", action="store_true", help="Read PostgreSQL over your Railway tunnel.")
    parser.add_argument("--output", type=Path, default=REPO / "results" / "codex" / "odds_only_baseline.json")
    args = parser.parse_args()
    weeks = group_weeks(read_rows(args.database, args.railway))
    candidates = []
    for label, penalty in PENALTIES:
        weight = fit_weight(weeks["training"], penalty)
        metrics = evaluate(weeks["tuning"], weight)
        candidates.append({"setting": label, "l2_strength": penalty, "weight": weight, **metrics})
        print(f"{label:8s} weight={weight:.6f}  2023 RMSE={metrics['overall_rmse_pp']:.6f} pp")

    selected = locked(candidates)
    result = {
        "model": "odds_only_conditional_logit",
        "feature": "win_probability",
        "input_unit": "fraction",
        "source": "Railway model_team_weeks" if args.railway else f"{args.database.name}:model_team_weeks",
        "optimizer": "bisection on mean weekly cross-entropy gradient with L2 penalty",
        "data": {
            split: {"weeks": len(slates), "rows": sum(map(len, slates.values()))}
            for split, slates in weeks.items()
        },
        "selected": selected,
        "candidates": candidates,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(f"Selected {selected['setting']} regularization. Saved {args.output}")


if __name__ == "__main__":
    main()
