CREATE TABLE teams (
    team_code TEXT PRIMARY KEY NOT NULL
);

CREATE TABLE games (
    game_id TEXT PRIMARY KEY NOT NULL,
    season INTEGER NOT NULL,
    week INTEGER NOT NULL CHECK (week BETWEEN 1 AND 18),
    game_date TEXT NOT NULL,
    kickoff_et TEXT,
    away_team TEXT NOT NULL REFERENCES teams (team_code),
    home_team TEXT NOT NULL REFERENCES teams (team_code),
    venue_type TEXT NOT NULL CHECK (venue_type IN ('Home', 'Neutral')),
    away_score INTEGER CHECK (away_score >= 0),
    home_score INTEGER CHECK (home_score >= 0),
    away_moneyline INTEGER CHECK (ABS(away_moneyline) >= 100),
    home_moneyline INTEGER CHECK (ABS(home_moneyline) >= 100),
    UNIQUE (game_id, season, week),
    CHECK (away_team <> home_team)
);

CREATE TABLE weekly_audit (
    season INTEGER NOT NULL,
    week INTEGER NOT NULL CHECK (week BETWEEN 1 AND 18),
    games INTEGER NOT NULL CHECK (games > 0),
    teams INTEGER NOT NULL CHECK (teams = 2 * games),
    matched_yahoo_rows INTEGER NOT NULL CHECK (matched_yahoo_rows BETWEEN 0 AND teams),
    missing_pick_shares INTEGER NOT NULL CHECK (missing_pick_shares BETWEEN 0 AND teams),
    missing_moneylines INTEGER NOT NULL CHECK (missing_moneylines BETWEEN 0 AND teams),
    unmatched_yahoo_rows INTEGER NOT NULL CHECK (unmatched_yahoo_rows >= 0),
    raw_pick_total_pct DOUBLE PRECISION CHECK (raw_pick_total_pct >= 0),
    status TEXT NOT NULL CHECK (
        status IN ('usable', 'incomplete', 'review_pick_total', 'excluded_2025_weeks_12_18')
    ),
    exclusion_reason TEXT,
    PRIMARY KEY (season, week),
    CHECK (
        (status = 'usable' AND exclusion_reason IS NULL
         AND missing_pick_shares = 0 AND missing_moneylines = 0
         AND raw_pick_total_pct IS NOT NULL AND raw_pick_total_pct BETWEEN 98 AND 102)
        OR (status <> 'usable' AND exclusion_reason IS NOT NULL)
    )
);

CREATE TABLE survivor_picks (
    season INTEGER NOT NULL,
    week INTEGER NOT NULL,
    team_code TEXT NOT NULL REFERENCES teams (team_code),
    yahoo_team_code TEXT NOT NULL,
    yahoo_pick_pct DOUBLE PRECISION CHECK (yahoo_pick_pct BETWEEN 0 AND 100),
    PRIMARY KEY (season, week, team_code),
    FOREIGN KEY (season, week) REFERENCES weekly_audit (season, week)
);

CREATE TABLE team_week_features (
    season INTEGER NOT NULL,
    week INTEGER NOT NULL,
    game_id TEXT NOT NULL,
    team_code TEXT NOT NULL,
    normalized_pick_pct DOUBLE PRECISION NOT NULL CHECK (normalized_pick_pct BETWEEN 0 AND 100),
    win_probability DOUBLE PRECISION NOT NULL CHECK (win_probability BETWEEN 0 AND 1),
    is_home INTEGER NOT NULL CHECK (is_home IN (0, 1)),
    srs_difference DOUBLE PRECISION NOT NULL,
    PRIMARY KEY (season, week, team_code),
    FOREIGN KEY (game_id, season, week) REFERENCES games (game_id, season, week),
    FOREIGN KEY (season, week, team_code) REFERENCES survivor_picks (season, week, team_code)
);

CREATE VIEW model_team_weeks AS
SELECT f.season, f.week, f.game_id, f.team_code,
       CASE WHEN f.team_code = g.home_team THEN g.away_team ELSE g.home_team END AS opponent,
       CASE WHEN f.season <= 2022 THEN 'training'
            WHEN f.season = 2023 THEN 'tuning'
            ELSE 'test' END AS data_split,
       p.yahoo_pick_pct, f.normalized_pick_pct, f.win_probability, f.is_home, f.srs_difference
FROM team_week_features f
JOIN games g ON g.game_id = f.game_id
JOIN survivor_picks p ON p.season = f.season AND p.week = f.week AND p.team_code = f.team_code
JOIN weekly_audit a ON a.season = f.season AND a.week = f.week
WHERE a.status = 'usable';
