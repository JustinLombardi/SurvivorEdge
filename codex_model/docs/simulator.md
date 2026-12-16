# One-week survivor simulator

Run the 2024 Week 8 closing-odds demo from the `codex_model` folder with NumPy installed:

```powershell
python src/simulation/run_survivor.py demo --pool-size 25 --used BUF KC NYJ SF CHI PHI WAS
```

Pool size includes the entrant. The demo uses the supplied used-team list to filter the entrant's options. The default list is one example of seven teams an entrant could have used to survive Weeks 1–7. The two opponent models use the same slate, simulated game results, and random draws for opponent picks. The output shows two safe picks, a best-edge pick, and a biggest-return underdog for each model. The biggest-return pick only considers underdogs with at least a 30% win probability from closing odds. Each candidate also reports its `simulated_win_rate`.

Run the 2026 recommendation benchmark:

```powershell
python src/simulation/run_survivor.py benchmark --pool-size 25
```

Each of the nine weeks is an independent example with 25 entries and an empty used-team list. The benchmark chooses both best-edge picks and the safest pick using closing odds and their inputs before it reads the game results. The pick-history model uses only Yahoo shares from earlier usable weeks. Every run uses exactly 100,000 simulation trials per week. The default seed is 333.

After selection, the benchmark measures wins against actual results. To estimate the score after those results, it uses the actual Yahoo share on winning teams as each opponent's chance of survival. A winning pick earns the expected value of 1 divided by the number of survivors, including the entrant, under that assumption. A losing pick earns zero. This is a comparison of independent weekly decisions in an example pool. The realized score estimates the size of the remaining field using Yahoo data.

Print all four recommendations (safest, second safest, best edge, and riskiest) for each 2026 week, with each pick's actual result:

```powershell
python src/simulation/picks_2026.py --pool-size 25
```

Like the benchmark, each week is independent with no used teams. Add `--week N` to show one week, `--seed` to change the simulation seed, or `--output PATH` to save the full results as JSON.

The [2026 results](../../results/codex/survivor_benchmark_2026_weeks_01_09.json) include each selection and score. The [Week 8 demo](../../results/codex/survivor_demo_2024_week_08.json) includes each recommendation's win probability, predicted share, and simulated payoff. Add `--output PATH` to either command to save its JSON output. Use `--seed` to check sensitivity to the simulation. The trial count is fixed at 100,000.

The [runnable demo notebook](../../notebooks/SurvivorEdge_Demo.ipynb) combines the model comparisons, editable Week 8 pool inputs, and the 2026 benchmark.
