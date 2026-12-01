"""Score eligible survivor picks over shared simulations of one NFL week."""

import math

import numpy as np


# Every saved result uses 100,000 trials per week, so the count is fixed.
TRIALS = 100_000
# A biggest-return pick needs at least this odds-based win probability. Using the
# odds instead of the simulated win rate keeps the cutoff free of simulation noise.
MIN_UPSET_WIN_PROBABILITY = 0.30


def draw_week(game_ids, probabilities, pool_size, seed):
    """Draw game winners and uniform random values for every opponent pick."""
    if pool_size < 1:
        raise ValueError("Pool size must be positive.")
    trials = TRIALS
    games = {}
    for index, game_id in enumerate(game_ids):
        games.setdefault(game_id, []).append(index)
    rng = np.random.default_rng(seed)
    winners = np.zeros((trials, len(game_ids)), dtype=bool)
    for sides in games.values():
        if len(sides) != 2:
            raise ValueError("Each game must have exactly two teams.")
        first, second = sides
        if not math.isclose(probabilities[first] + probabilities[second], 1, abs_tol=1e-9):
            raise ValueError("Each game's win probabilities must sum to one.")
        winners[:, first] = rng.random(trials) < probabilities[first]
        winners[:, second] = ~winners[:, first]
    return winners, rng.random((trials, pool_size - 1))


def rank_picks(teams, probabilities, pick_shares, winners, opponent_draws, used_teams=()):
    """Compare the same simulated field against each eligible team."""
    if len(set(teams)) != len(teams):
        raise ValueError("Teams must be unique within the slate.")
    shares = np.asarray(pick_shares, dtype=float)
    if np.any(shares < 0) or not math.isclose(float(shares.sum()), 1, abs_tol=1e-9):
        raise ValueError("Weekly pick shares must be nonnegative and sum to one.")
    eligible = [index for index, team in enumerate(teams) if team not in used_teams]
    if not eligible:
        raise ValueError("There are no eligible teams left this week.")

    cumulative = np.cumsum(shares)
    cumulative[-1] = 1.0
    opponent_picks = np.searchsorted(cumulative, opponent_draws, side="right")
    remaining = winners[np.arange(len(winners))[:, None], opponent_picks].sum(axis=1)
    payoff = 1 / (1 + remaining)
    candidates = []
    for index in eligible:
        wins = winners[:, index]
        conditional = float(payoff[wins].mean()) if wins.any() else None
        candidates.append({
            "team": teams[index],
            "win_probability": float(probabilities[index]),
            "predicted_pick_share": float(shares[index]),
            "simulated_win_rate": float(wins.mean()),
            "strategic_score": float(np.mean(wins * payoff)),
            "return_if_win": conditional,
            "opponents_remaining_if_win": float(remaining[wins].mean()) if wins.any() else None,
            "no_survivor_trials": int(np.count_nonzero(~wins & (remaining == 0))),
        })

    candidates.sort(key=lambda row: (-row["win_probability"], row["team"]))
    floor = candidates[0]["win_probability"] - 0.10
    best_edge = max((row for row in candidates if row["win_probability"] >= floor - 1e-12),
                    key=lambda row: row["strategic_score"])
    # Rank underdogs by payout only if the upset happens often enough to back it.
    biggest_return = max(
        (row for row in candidates
         if MIN_UPSET_WIN_PROBABILITY <= row["win_probability"] < 0.5),
        key=lambda row: row["return_if_win"], default=None,
    )
    return {"safe_picks": candidates[:2], "best_edge": best_edge, "biggest_return": biggest_return}


def realized_score(team_won, opponent_survival_probability, pool_size):
    """Expected score with known game results and independent opponent picks."""
    if not team_won:
        return 0.0
    q = opponent_survival_probability
    if q <= 0:
        return 1.0
    if q >= 1:
        return 1.0 / pool_size
    return -math.expm1(pool_size * math.log1p(-q)) / (pool_size * q)
