"""Compare raw and normalized Yahoo training targets with fixed evaluation targets."""
import json
import math
from collections import defaultdict

from compare_margin_removal import FILES, REPO, implied_probability, read_csv
from train_odds_baseline import PENALTIES, evaluate, fit_weight, locked


def load_slates(filename, target):
    weeks = defaultdict(list)
    for row in read_csv(REPO / "data/processed" / filename):
        own = implied_probability(row["team_closing_moneyline"])
        opponent = implied_probability(row["opponent_closing_moneyline"])
        key = int(row["season"]), int(row["week"])
        weeks[key].append((row["team"], own / (own + opponent), float(row[target]) / 100))
    for slate in weeks.values():
        slate.sort()
    return weeks


def main():
    splits = {key: load_slates(path, "normalized_pick_pct") for key, path in FILES.items()}
    raw = load_slates(FILES["training"], "yahoo_pick_pct")
    totals = [100 * math.fsum(r[2] for r in slate) for slate in raw.values()]
    result = {
        "metric": "Overall pick-share RMSE in percentage points",
        "before": "Fit cross-entropy to raw reported Yahoo percentages divided by 100.",
        "after": "Rescale each training week's shares to sum to one before fitting.",
        "evaluation": "Identical normalized targets and margin-adjusted odds for both fits.",
        "penalty": "Both fits use the locked no-penalty setting. Validation RMSE for every setting is recorded.",
        "counts": {k: dict(weeks=len(w), rows=sum(map(len, w.values()))) for k, w in splits.items()},
        "raw_week_totals_pct": dict(min=min(totals), max=max(totals),
                                    weeks_rescaled=sum(abs(t - 100) > 1e-9 for t in totals)),
        "fits": {}, "scores": {},
    }
    for label, weeks in [("before", raw), ("after", splits["training"])]:
        candidates = []
        for setting, penalty in PENALTIES:
            weight = fit_weight(weeks, penalty)
            candidates.append(dict(setting=setting, penalty=penalty, weight=weight,
                                   **evaluate(splits["validation"], weight)))
        selected = locked(candidates)
        result["fits"][label] = dict(selected=selected, candidates=candidates)
    for year in ("2024", "2025", "2026"):
        scores = {k: evaluate(splits[year], fit["selected"]["weight"])["overall_rmse_pp"]
                  for k, fit in result["fits"].items()}
        result["scores"][year] = dict(**scores, difference=scores["after"] - scores["before"])
    (REPO / "results/codex/normalization_comparison.json").write_text(
        json.dumps(result, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
