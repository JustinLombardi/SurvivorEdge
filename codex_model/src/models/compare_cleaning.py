"""Compare partial-week and complete-week training for the odds-only baseline."""
import json
import math
import sys
from collections import Counter
from pathlib import Path

from train_odds_baseline import PENALTIES, evaluate, fit_weight, locked

ROOT = Path(__file__).resolve().parents[2]
REPO = ROOT.parent
sys.path.insert(0, str(ROOT / "src/data"))
from build_features import implied_probability
from join_team_weeks import audit_week, join_games, read_picks


def slate(rows):
    usable = [r for r in rows if all(r[k] != "" for k in
              ("yahoo_pick_pct", "team_closing_moneyline", "opponent_closing_moneyline"))]
    total = math.fsum(float(r["yahoo_pick_pct"]) for r in usable)
    if total <= 0:
        raise ValueError("No usable pick-share mass")
    result = []
    for row in sorted(usable, key=lambda r: r["team"]):
        own = implied_probability(row["team_closing_moneyline"])
        other = implied_probability(row["opponent_closing_moneyline"])
        result.append((row["team"], own / (own + other), float(row["yahoo_pick_pct"]) / total))
    return result


def main():
    raw = REPO / "data/raw"
    training = {"before": {}, "after": {}}
    tuning = {}
    tests = {}
    exclusions = []
    for games_file, picks_file in [
        ("nflverse_regular_season_2010_2025.csv", "yahoo_reported_pick_shares_2010_2025.csv"),
        ("nflverse_2026_weeks_01_09.csv", "yahoo_2026_weeks_01_09.csv"),
    ]:
        picks = read_picks(raw / picks_file)
        weeks, seen = join_games(raw / games_file, picks)
        unmatched = Counter(key[:2] for key in picks.keys() - seen)
        for key, rows in sorted(weeks.items()):
            season, week = key
            audit = audit_week(season, week, rows, picks, unmatched[key])
            if season <= 2022:
                training["before"][key] = slate(rows)
                if audit["status"] == "usable":
                    training["after"][key] = training["before"][key]
                else:
                    exclusions.append({**audit, "raw_pick_total_pct": str(audit["raw_pick_total_pct"]),
                                       "before_rows_used": len(training["before"][key])})
            elif audit["status"] == "usable":
                target = tuning if season == 2023 else tests.setdefault(str(season), {})
                target[key] = slate(rows)

    result = {
        "metric": "Overall team-week RMSE in percentage points",
        "before_policy": "Keep partial training weeks, omit rows missing a share or either moneyline, and normalize remaining shares within each week.",
        "after_policy": "Apply the existing whole-week audit. Use the same normalization, model, 2023 validation weeks and test rows for both treatments.",
        "penalty": "Both treatments use the locked no-penalty setting. RMSE for every setting is recorded.",
        "excluded_training_weeks": exclusions,
        "validation_weeks": len(tuning),
        "treatments": {},
        "scores": {},
    }
    weights = {}
    for label, weeks in training.items():
        candidates = []
        for setting, penalty in PENALTIES:
            weight = fit_weight(weeks, penalty)
            candidates.append(dict(setting=setting, l2=penalty, weight=weight, **evaluate(tuning, weight)))
        selected = locked(candidates)
        weights[label] = selected["weight"]
        result["treatments"][label] = dict(weeks=len(weeks), rows=sum(map(len, weeks.values())),
                                           selected=selected, candidates=candidates)
    for period, weeks in tests.items():
        scores = {k: evaluate(weeks, w)["overall_rmse_pp"] for k, w in weights.items()}
        result["scores"][period] = dict(weeks=len(weeks), rows=sum(map(len, weeks.values())),
                                        **scores, difference=scores["after"] - scores["before"])
    output = REPO / "results/codex/cleaning_comparison.json"
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
