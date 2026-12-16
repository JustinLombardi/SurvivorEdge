# Data Rules

- **Sources.** Use Yahoo's reported pick percentages from SurvivorGrid's consensus pages and nflverse's closing moneylines. The project is a closing-odds benchmark. Each game's odds come from its own close.
- **Join.** Match on season, week, and team after aligning team abbreviations. Keep one row per team that played a regular-season game. Bye teams and unplayed games are outside the slate.
- **Completeness.** Keep a week only when every team that played has a reported Yahoo pick percentage and both teams in every game have closing moneylines. A reported 0% is valid. A missing required value excludes the whole week.
- **Normalization.** If a complete week's Yahoo shares total 98%–102% inclusive, rescale them to 100%. Flag totals outside that range for review before using the week. Keep 2025 Weeks 12–18 excluded.
- **Season splits.** Train on 2010–2022, tune on 2023, and test separately on 2024 and 2025 Weeks 1–11. The demo uses 2024 Week 8.
- **Team strength.** Calculate SRS using games from earlier weeks of the same season. Set the SRS difference to zero in Week 1.

See the [weekly audit](../../data/audits/weekly_audit_2010_2025.csv) for usable weeks and exclusions.
