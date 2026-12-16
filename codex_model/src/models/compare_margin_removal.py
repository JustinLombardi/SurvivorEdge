"""Measure the effect of removing the sportsbook margin on pick-share RMSE."""
import json
import sys
from collections import defaultdict
from pathlib import Path

from train_odds_baseline import PENALTIES, evaluate, fit_weight, locked

ROOT = Path(__file__).resolve().parents[2]
REPO = ROOT.parent
sys.path.insert(0, str(ROOT / "src/data"))
from build_features import implied_probability, read_csv

FILES = {
    "training": "training/verified_training_data_2010_2022.csv",
    "validation": "tuning/verified_tuning_data_2023.csv",
    "2024": "test/verified_test_data_2024.csv",
    "2025": "test/verified_test_data_2025_weeks_01_11.csv",
    "2026": "test/fresh_test_2026_weeks_01_09.csv",
}


def paired_slates(filename):
    slates = {key: defaultdict(list) for key in ("before", "after")}
    for row in read_csv(REPO / "data/processed" / filename):
        week = (int(row["season"]), int(row["week"]))
        own = implied_probability(row["team_closing_moneyline"])
        opponent = implied_probability(row["opponent_closing_moneyline"])
        share = float(row["normalized_pick_pct"]) / 100
        for label, probability in [("before", own), ("after", own / (own + opponent))]:
            slates[label][week].append((row["team"], probability, share))
    for weeks in slates.values():
        for teams in weeks.values():
            teams.sort()
    return slates


def main():
    splits = {name: paired_slates(path) for name, path in FILES.items()}
    result = {
        "metric": "Pick-share RMSE in percentage points",
        "before": "Unadjusted implied probability from the team closing moneyline",
        "after": "Divide implied probability by the sum for both teams in the game",
        "penalty": "Both fits use the locked no-penalty setting. Validation RMSE for every setting is recorded.",
        "files": FILES,
        "counts": {},
        "fits": {},
        "scores": {},
    }
    for name, pair in splits.items():
        weeks = pair["before"]
        result["counts"][name] = dict(weeks=len(weeks), rows=sum(map(len, weeks.values())))
    for label in ("before", "after"):
        candidates = []
        for setting, penalty in PENALTIES:
            weight = fit_weight(splits["training"][label], penalty)
            metrics = evaluate(splits["validation"][label], weight)
            candidates.append(dict(setting=setting, penalty=penalty, weight=weight, **metrics))
        selected = locked(candidates)
        result["fits"][label] = dict(candidates=candidates, selected=selected)
    for year in ("2024", "2025", "2026"):
        scores = {}
        for label, weeks in splits[year].items():
            weight = result["fits"][label]["selected"]["weight"]
            scores[label] = evaluate(weeks, weight)["overall_rmse_pp"]
        result["scores"][year] = dict(**scores, difference=scores["after"] - scores["before"])
    output = REPO / "results/codex/margin_removal_comparison.json"
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
