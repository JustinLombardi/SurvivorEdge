# NFL Survivor Pool Predictor

## Project decision log

November 10, 2026 · COMP 333

### 1. Use Sleeper’s rolling lock

Each team becomes unavailable when its game kicks off. An entrant can make or change their weekly pick before the selected game starts. A team playing Thursday locks at its kickoff, while a Sunday team remains available until its own kickoff.

Display kickoff and pick-lock times in Eastern Time (`America/New_York`), which follows EST or EDT depending on the date.

For each backtest recommendation, record when it was made. Consider unused teams whose games have yet to start, and use only odds, injury reports, and other information available by that time. A team’s closing line is usable only if it was already available when the recommendation was made.

[Sleeper NFL Survivor rules](https://support.sleeper.com/en/articles/9689521-nfl-survivor)

### 2. Predict weekly pick share for a one-pick pool

The first model’s target is the percentage of entries that pick each team in a one-pick-per-week survivor pool. Each row represents one team in one season and week. Market-implied win probability is an input. The popularity predictions will later feed the simulator that recommends an eligible pick.

SurvivorGrid draws from public pools. Treat those percentages as a proxy for how entrants in a Sleeper-style pool might pick, and distinguish reported percentages from projections when auditing the training data.

[SurvivorGrid FAQ](https://www.survivorgrid.com/faq)

### 3. Exclude 2025 Weeks 12–18 from the first model

Exclude these seven weeks from both fitting and evaluation. The audit checked all 18 weeks in the public archive. Weeks 1–11 totaled 99.5%–101.1%. Weeks 12–18 were the only weeks above 102%, and every grid value for the 216 team-game rows in those weeks matched the corresponding **Projected** value on the consensus pages. Rescaling those projections to 100% would still leave projected values as the labels.

| 2025 week | Grid pick-share total |
| --- | ---: |
| 12 | 102.2% |
| 13 | 104.7% |
| 14 | 105.5% |
| 15 | 105.4% |
| 16 | 107.9% |
| 17 | 107.9% |
| 18 | 105.8% |

[Week 12 grid](https://www.survivorgrid.com/2025/12) · [Week 17 grid](https://www.survivorgrid.com/2025/17) · [Week 17 consensus picks](https://www.survivorgrid.com/picks/2025/17)

### 4. Plan live refreshes for a future version

Publish a preliminary recommendation on Tuesday so entrants can review their options ahead of Thursday. Show the leading eligible picks for the week, including the best Thursday option and whether the model favors waiting for a later game. Label the preview with its run time so entrants know how current the odds and injury information are.

Refresh at 10 a.m. ET on Wednesday, Thursday, and Friday. On Saturday, refresh at 10 a.m., 3 p.m., and 8 p.m. ET. Refresh again at 10 a.m. ET on Sunday. If a Monday game is still ahead, refresh at 3 p.m. ET for entrants whose picks are still unlocked. These proposed times give entrants more chances to reconsider their picks as injury reports and odds change.

Run the model twice before each scheduled kickoff time. Start with a refresh 90 minutes before kickoff so entrants have time to compare options, then refresh again 15 minutes before kickoff with the latest available information. Games that kick off at the same time share a refresh. Each run considers unused teams whose games have yet to start. Once the selected team's game kicks off, stop updating that entrant's recommendation for the week.

For backtesting, reproduce the same sequence using the information available at each recommendation time, including Tuesday if the preview is evaluated. The Tuesday publication time still needs to be chosen.

### 5. Use the latest verified snapshot available at each refresh

For each historical refresh, use the most recent verified odds and injury snapshots available at or before the scheduled time. Record each snapshot’s timestamp and age. If a required snapshot is missing, mark the refresh as unavailable and report how many scheduled refreshes could be replayed. A snapshot published after the scheduled time becomes eligible only at a later refresh.

### 6. Compare the popularity model with a win-probability-only baseline

Fit a baseline that uses each team’s pregame win probability to predict how much of the pool will pick that team. Compare it with a model that also uses home or away status and team strength. Both models should produce pick shares that add up to 100% across the teams playing that week.

Compare both models on the same held-out weeks. Use mean absolute error in percentage points across all eligible team-week rows as the primary metric. The model with lower overall error performs better. *Superseded by decision 22: RMSE is now the primary metric and MAE is secondary.* Also report the error on the three teams that actually drew the most picks each week to show how well each model predicts the most popular picks.

### 7. Train, tune, and test on separate seasons

- **Train on 2010–2022.** Fit both pick-popularity models using these seasons.
- **Tune on 2023.** For each model, compare no regularization, a light penalty, and a moderate penalty on the fitted weights. Choose the setting with the lowest overall mean absolute pick-share error in 2023 and lock it before the final test.
- **Test on 2024 and 2025 Weeks 1–11.** Report scores separately for the full 2024 season and the partial 2025 season. Keep 2025 Weeks 12–18 excluded.

### 8. Fit both popularity models with conditional logit

Give each team a popularity score using a weighted sum of its inputs. The baseline uses only win probability. The expanded model also uses home or away status and the SRS rating difference. Apply softmax across the teams playing each week to turn their scores into pick shares that sum to 100%. Use kickoff time for pick locks and refresh scheduling.

Learn the weights by minimizing cross-entropy against Yahoo’s reported weekly pick shares after normalization. Give each training week equal weight. Use mean absolute error in percentage points as the primary metric for comparing the models. *Superseded by decision 22.*

[Kenneth Train, Discrete Choice Methods with Simulation](https://eml.berkeley.edu/books/choice2.html)

### 9. Build a one-week simulator for the course deliverable

Build a notebook that accepts the entrant’s used teams and the number of entries still alive, including their own. Use the popularity model’s predicted shares for that week to simulate one pick per opponent. Treat those shares as estimates of how a typical public pool picks. Individual opponent picks and pick histories are outside the scope of the course deliverable.

Simulate each game result once per trial and apply it to every entry that picked either team in that game. Use the same trials to compare the two safest eligible picks, the best-edge pick, and the biggest-return pick.

The course deliverable is the pick-share model comparison, the one-week simulator, and a closing-odds demo on a held-out week. Live refreshes, Sleeper integration, and full-season simulation are future work.

### 10. Rank strategic picks by expected share of the remaining pool

Score each simulated outcome as zero if the entrant is eliminated. If the entrant survives, score it as 1 divided by the number of surviving entries, including their own. Average the scores across all trials to get each team's strategic score. The score treats all surviving entries as equally likely to win from that point.

Show these recommendations side by side:

- **Two safe picks.** Show up to two eligible teams with the highest estimated game win probabilities.
- **Best-edge pick.** Among eligible teams whose estimated game win probability is within 10 percentage points of the safest pick, show the team with the highest strategic score. For example, if the safest pick is at 80%, teams at 70% or higher qualify. The safest pick can also earn the best-edge label.
- **Biggest-return pick.** Among eligible teams with an estimated win probability below 50%, show the one with the highest average share of the remaining pool in trials where it wins. This measures the payoff if the upset happens. If no eligible underdog has a simulated win, mark this option unavailable. Section 21 adds a minimum win probability.

For each recommendation, show the estimated game win probability, the strategic score across all trials, and the average number of opponents remaining when the pick wins. Also show the biggest-return pick’s average share of the remaining pool when it wins so readers can see why it was selected.

### 11. Use nflverse closing odds for the course benchmark

Use each game’s closing moneylines to estimate win probabilities for both popularity models and the one-week simulator. Label the model comparison and held-out demo as a closing-odds benchmark. The nflverse file contains one set of odds per game and has no odds timestamp. The games in the benchmark therefore use odds from their individual closes. A future replay at a common decision time would use the timestamped snapshots described in Section 5.

[nflverse games CSV](https://raw.githubusercontent.com/nflverse/nfldata/master/data/games.csv)

### 12. Demo the first complete test week from 2024 Week 8 onward

Start with 2024 Week 8 and use the first week from there through the end of the 2024 regular season with complete closing odds and observed pick shares. Check completeness before comparing recommendations. Show the recommendations from Section 10 using the same example pool size and used-team list. Compute the overall popularity model scores across all eligible test weeks in 2024 and 2025 Weeks 1–11.

### 13. Use complete weeks for the popularity model comparison

Keep a regular-season week only if every team that played has an observed pick percentage and every game has closing moneylines for both teams. A recorded 0% is valid. Teams on bye are outside the slate. If a required value is missing, exclude the whole week from both models.

Apply the same rule to the training, tuning, and test sets. Report the excluded weeks and the number of complete weeks remaining in each set.

### 14. Rescale complete weeks that total close to 100%

For otherwise eligible weeks, add up the observed pick percentages across all teams that played. If the total is between 98% and 102%, inclusive, divide each team's percentage by the weekly total and multiply by 100. This preserves each team's share relative to the others.

Flag weeks outside that range for review before using them. Keep 2025 Weeks 12–18 excluded under Section 3.

### 15. Measure team strength with the SRS rating difference

For each team, subtract its opponent’s Simple Rating System (SRS) rating from its own. Calculate both ratings using only games from earlier weeks of the same season. Use zero for the rating difference in Week 1. Both models still use win probabilities derived from closing odds.

### 16. Use Yahoo’s reported pick shares as the training target

Use the Yahoo column on SurvivorGrid’s weekly consensus pages for both models across training, tuning, and testing. Keep Yahoo as the source across seasons. Apply the complete-week and normalization rules in Sections 13 and 14. The exclusion of 2025 Weeks 12–18 still applies.

The archive check found a Yahoo column with weekly totals within 98%–102% for all 83 weeks checked from 2021 through 2024 and 2025 Weeks 1–11. Yahoo data also appears as early as 2010 Week 1. Verify earlier coverage week by week and match all candidate weeks to the nflverse slate and closing moneylines before counting them as usable.

[2010 Week 1 archive](https://www.survivorgrid.com/picks/2010/1) · [2024 Week 8 archive](https://www.survivorgrid.com/picks/2024/8)

### 17. Leave weather out of the first model

Use closing moneylines to estimate win probability. The first popularity model comparison excludes weather as a separate input. A later experiment can test whether pregame weather forecasts improve pick-share predictions beyond the information already reflected in closing odds.

### 18. Simulate one winner per game

Draw one winner per game using the two win probabilities derived from closing moneylines. The first simulator omits tied outcomes. State that assumption in the notebook.

### 19. End the trial when no entries survive

If every entry loses in a simulated week, end the trial, score it as zero, and count it as a trial with no survivors.

### 20. Use The Odds API for live pregame moneylines

For the live version, fetch current NFL moneylines from U.S. sportsbooks through The Odds API. Use pregame lines for the upcoming matchups and calculate win probabilities after removing the sportsbook margin. Use those probabilities for both safe-pick rankings and strategic recommendations.

Fetch the slate once per scheduled refresh and share the saved snapshot across requests. Keep the API key on the server. Record the fetch time and available sportsbook update times so the team can track when odds changed and replay recommendations from saved snapshots.

Use the free plan for the prototype. The planned schedule of roughly 20 shared refreshes per week is about 90 credits per month, within the plan's 500 monthly credits at the time of this decision. The historical course benchmark uses nflverse closing odds.

[The Odds API NFL documentation](https://the-odds-api.com/sports/nfl-odds.html) · [Plans and usage](https://the-odds-api.com/#get-access)

### 21. Require the biggest-return pick to have at least a 30% win probability

An underdog qualifies for the biggest-return pick only if its estimated game win probability from closing odds is at least 30%. Among qualifying underdogs, the pick is still the team with the highest average share of the remaining pool when it wins. If no eligible underdog reaches 30%, mark this option unavailable.

Without this floor, the pick favored the largest long shots. On the 2024 test season with 25 entries, the selected underdog won 18% of trials on average and as little as 7%, and its strategic score averaged 35% of the best eligible pick's score. With the 30% floor, the selected underdog had a 32% win probability on average and its strategic score rose to 46% of the best pick's score. An underdog qualified in all 18 weeks.

Run every simulation with exactly 100,000 trials per week. All saved demo and benchmark results use that count, and at that count every qualifying underdog has about 30,000 or more winning trials behind its average payoff. Report each candidate's simulated win rate alongside its game win probability.

Apply the floor to the odds-based win probability, not the simulated win rate. The simulated rate is the same probability plus random noise, so a team near 30% could qualify under one seed and miss under another. In 2024 Week 8, the Giants had a 29.98% win probability. Across 40 seeds, their simulated win rate reached 30% in 19 runs, and the biggest-return pick switched between the Giants and Dallas. With the odds-based floor, the set of qualifying underdogs is the same for every seed. Across the same 40 seeds, the odds-only model picked Dallas 39 times and the pick-history model picked Arizona 39 times. The remaining run for each model came from a close payoff ranking between qualifying teams, not from the floor.

### 22. Use RMSE as the primary metric and keep MAE as secondary

The course requires RMSE for regression and the same metric for every comparison. Report root mean squared error in percentage points across all eligible team-week rows as the primary metric, and RMSE on the three most-picked teams each week as the second figure. Keep overall and top-three MAE alongside them because MAE reads directly as the average miss.

RMSE also fits the problem. Most teams draw almost no picks and are easy to predict, so MAE is dominated by small errors. RMSE weighs the large misses on popular teams more heavily, and those teams drive the simulator's recommendations.

Keep the penalty choices made with 2023 overall MAE. Re-selecting by RMSE would favor stronger penalties for most models and change the fitted weights after the 2026 test had been scored. The difference on 2026 is small: 3.24 pp overall RMSE for the pick-history model with the kept weights against 3.25 pp with RMSE-selected weights. Adding the RMSE fields changed the saved model files' hashes, not their weights.

| 2026 Weeks 1–9 (frozen models) | Overall RMSE (pp) | Top-three RMSE (pp) |
| --- | ---: | ---: |
| Original odds-only | 3.79 | 10.44 |
| 80% odds-only | 3.87 | 10.40 |
| 80% with prior pick history | 3.24 | 9.11 |

*MAE as a secondary metric is superseded by decision 23.*

### 23. Report RMSE only

Every model comparison reports RMSE in percentage points and nothing else: overall RMSE across all eligible team-week rows, and RMSE on the three most-picked teams each week. MAE is no longer calculated, saved, or shown, so every comparison uses the same metric.

The penalty choice stays as decision 22 left it. Every model uses the no-penalty setting, and the scripts now keep that setting directly instead of re-picking it by MAE, so the fitted weights and the 2026 results are unchanged. Removing the MAE fields changed the saved model files' hashes again, not their weights.

### What the team still needs to resolve

- **Verify the labels and row count.** Get the Phase One CSVs and `analysis.py`. Confirm where the pick percentages came from across the seasons, reconcile the report’s 8,350 integrated rows and 8,349 non-null targets with its statement about three dropped targets, and apply the seven-week exclusion to the modeling data. The public audit confirmed Cleveland’s missing target in 2011 Week 15. The final dataset count still needs to be verified.
- **Verify the demo data.** Check closing odds and observed pick-share coverage starting with 2024 Week 8.

[2011 Week 15 grid](https://www.survivorgrid.com/2011/15)
