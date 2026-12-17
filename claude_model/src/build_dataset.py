"""Build the cleaned team-week dataset and its splits from the two raw files.

Run from the repository root:
    python src/build_dataset.py

Every cleaning rule is a switch on BuildConfig so later stages can rebuild the
training data with one rule undone and measure what that rule does. The default
config is the official cleaned dataset; its tuning and test splits are the fixed
evaluation rows.
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
OUT_DIR = ROOT / "data" / "processed"
GAMES_FILE = RAW_DIR / "nflverse_regular_season_2010_2025.csv"
PICKS_FILE = RAW_DIR / "yahoo_reported_pick_shares_2010_2025.csv"

# Yahoo/SurvivorGrid code -> nflverse code. nflverse codes are the canonical ones
# because game_id is built from them. Relocated franchises (STL->LA, SD->LAC,
# OAK->LV) already use the same codes in both sources.
TEAM_CODE_MAP = {"LAR": "LA", "WSH": "WAS"}

# Weeks whose shares were projected rather than reported. These weeks are not in
# the provided Yahoo file, so the rule removes nothing; it is kept so the
# pipeline stays correct if a fuller file is dropped in.
PROJECTED_WEEKS = {(2025, w) for w in range(12, 19)}

SPLITS = {
    "train": lambda d: d.season.between(2010, 2022),
    "tune": lambda d: d.season == 2023,
    "test_2024": lambda d: d.season == 2024,
    "test_2025_w1_11": lambda d: (d.season == 2025) & d.week.between(1, 11),
}

COLUMNS = [
    "season", "week", "game_id", "team", "opponent", "side",
    "team_closing_moneyline", "opponent_closing_moneyline",
    "yahoo_pick_pct", "normalized_pick_pct",
]


@dataclass
class BuildConfig:
    reconcile_team_codes: bool = True
    drop_incomplete_weeks: bool = True     # every playing team has a share and both moneylines
    sum_window: tuple[float, float] | None = (98.0, 102.0)  # None = no window check
    rescale_to_100: bool = True            # False: target is the raw Yahoo percentage
    drop_projected_weeks: bool = True
    team_code_map: dict = field(default_factory=lambda: dict(TEAM_CODE_MAP))


def load_raw() -> tuple[pd.DataFrame, pd.DataFrame]:
    return pd.read_csv(GAMES_FILE), pd.read_csv(PICKS_FILE)


def games_to_team_rows(games: pd.DataFrame) -> pd.DataFrame:
    """One row per team per game. Neutral-site games keep nominal home/away labels."""
    base = ["season", "week", "game_id"]
    home = games[base + ["home_team", "away_team", "home_moneyline", "away_moneyline"]].copy()
    home.columns = base + ["team", "opponent", "team_closing_moneyline", "opponent_closing_moneyline"]
    home["side"] = "home"
    away = games[base + ["away_team", "home_team", "away_moneyline", "home_moneyline"]].copy()
    away.columns = base + ["team", "opponent", "team_closing_moneyline", "opponent_closing_moneyline"]
    away["side"] = "away"
    return pd.concat([home, away], ignore_index=True)


def build(cfg: BuildConfig | None = None, games: pd.DataFrame | None = None,
          picks: pd.DataFrame | None = None) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Return (clean team-week rows, log of dropped rows with reasons)."""
    cfg = cfg or BuildConfig()
    if games is None or picks is None:
        games, picks = load_raw()
    picks = picks.copy()
    drops = []

    def log(rows: pd.DataFrame, reason: str):
        if len(rows):
            r = rows.reindex(columns=["season", "week", "team", "game_id", "yahoo_pick_pct"]).copy()
            r["reason"] = reason
            drops.append(r)

    # 1. Reconcile team codes.
    if cfg.reconcile_team_codes:
        picks["team"] = picks["team"].replace(cfg.team_code_map)

    # 2. Weekly total check, on the full reported total (bye teams included),
    #    before anything is removed from the week.
    if cfg.sum_window is not None:
        totals = picks.groupby(["season", "week"])["yahoo_pick_pct"].transform("sum")
        lo, hi = cfg.sum_window
        bad = ~totals.between(lo, hi)
        log(picks[bad], f"weekly reported total outside {lo}-{hi}%")
        picks = picks[~bad]

    # 3. Projected weeks.
    team_rows = games_to_team_rows(games)
    if cfg.drop_projected_weeks:
        is_proj = lambda d: pd.Series([(s, w) in PROJECTED_WEEKS for s, w in zip(d.season, d.week)], index=d.index, dtype=bool)
        log(picks[is_proj(picks)], "projected (not reported) week")
        picks = picks[~is_proj(picks)]
        log(team_rows[is_proj(team_rows)], "projected (not reported) week")
        team_rows = team_rows[~is_proj(team_rows)]

    # 4. Join, keeping track of both sides' unmatched rows.
    m = team_rows.merge(picks, on=["season", "week", "team"], how="outer", indicator=True)
    yahoo_weeks = set(map(tuple, picks[["season", "week"]].drop_duplicates().to_numpy()))
    in_yahoo_week = pd.Series([(s, w) in yahoo_weeks for s, w in zip(m.season, m.week)], index=m.index, dtype=bool)

    no_game = m["_merge"] == "right_only"
    log(m[no_game & (m.yahoo_pick_pct == 0)], "Yahoo row with no game that week (bye), share 0")
    log(m[no_game & (m.yahoo_pick_pct > 0)], "Yahoo row with no game that week, nonzero share (postponed/cancelled game or unmapped code)")
    m = m[~no_game]
    log(m[~in_yahoo_week[m.index]], "week has no Yahoo shares at all")
    m = m[in_yahoo_week[m.index]]

    # 5. Week completeness: every playing team has a share and both moneylines.
    missing_share = m.yahoo_pick_pct.isna()
    missing_ml = m.team_closing_moneyline.isna() | m.opponent_closing_moneyline.isna()
    if cfg.drop_incomplete_weeks:
        wk = m[["season", "week"]].assign(ms=missing_share, ml=missing_ml).groupby(["season", "week"])
        bad_share = wk.ms.transform("any")
        bad_ml = wk.ml.transform("any") & ~bad_share
        log(m[bad_share], "week dropped: a playing team has no reported share")
        log(m[bad_ml], "week dropped: a game is missing a closing moneyline")
        m = m[~(bad_share | bad_ml)]
    else:
        # Rows can't be modelled without a target or features; drop just those rows.
        log(m[missing_share], "row dropped: no reported share (week kept)")
        log(m[missing_ml & ~missing_share], "row dropped: missing closing moneyline (week kept)")
        m = m[~(missing_share | missing_ml)]

    # 6. Target.
    m = m.drop(columns="_merge").copy()
    if cfg.rescale_to_100:
        wsum = m.groupby(["season", "week"])["yahoo_pick_pct"].transform("sum")
        m["normalized_pick_pct"] = m["yahoo_pick_pct"] / wsum * 100.0
    else:
        m["normalized_pick_pct"] = m["yahoo_pick_pct"]

    for c in ["season", "week"]:
        m[c] = m[c].astype(int)
    m = m[COLUMNS].sort_values(["season", "week", "game_id", "side"], ascending=[True, True, True, False])
    m = m.reset_index(drop=True)
    drop_log = pd.concat(drops, ignore_index=True) if drops else pd.DataFrame()
    return m, drop_log


def validate(df: pd.DataFrame, cfg: BuildConfig) -> None:
    assert not df.duplicated(["season", "week", "team"]).any(), "team appears twice in a week"
    assert (df.groupby("game_id").size() == 2).all(), "game without exactly two rows"
    assert df[COLUMNS].notna().all().all(), "missing values in output"
    assert set(df.side) <= {"home", "away"}
    if cfg.rescale_to_100:
        s = df.groupby(["season", "week"])["normalized_pick_pct"].sum()
        assert np.allclose(s, 100.0), "a week does not sum to 100"


def split(df: pd.DataFrame) -> dict[str, pd.DataFrame]:
    return {name: df[f(df)].reset_index(drop=True) for name, f in SPLITS.items()}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", type=Path, default=OUT_DIR)
    args = ap.parse_args()
    cfg = BuildConfig()
    df, drop_log = build(cfg)
    validate(df, cfg)
    args.out.mkdir(parents=True, exist_ok=True)
    for name, part in split(df).items():
        part.to_csv(args.out / f"{name}.csv", index=False, lineterminator="\n")
        print(f"{name:16s} {len(part):5d} rows  {part.groupby(['season','week']).ngroups:3d} weeks")
    drop_log.to_csv(args.out / "dropped_rows.csv", index=False, lineterminator="\n")
    print("\nDropped rows by reason:")
    print(drop_log.groupby("reason").size().to_string())


if __name__ == "__main__":
    main()
