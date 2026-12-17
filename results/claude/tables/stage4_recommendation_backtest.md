# Stage 4b: recommendation tool backtest on the test seasons

One entrant per strategy, never repeating a team, keeps picking after a loss so every week is judged. **True EV** = the pick's expected share of the pot relative to an even split (1.0 = fair), computed with the ACTUAL pick shares and closing-line win probabilities (decision quality, not luck). Realized equity uses actual results. 'EV, actual shares' is an upper bound, not usable in practice.

| Test set | Pool | Strategy | Mean true EV | Mean win prob | Mean share of pick | Picks won | First loss (week) | Mean realized equity |
|---|---|---|---|---|---|---|---|---|
| test_2024 | 100 | EV, frozen-model shares | 1.048 | 75.3% | 16.7% | 14/18 | 1.0 | 1.049 |
| test_2024 | 100 | EV, simple-baseline shares | 1.022 | 76.8% | 24.1% | 13/18 | 1.0 | 1.097 |
| test_2024 | 100 | EV, actual shares | 1.080 | 75.1% | 9.2% | 14/18 | 2.0 | 1.227 |
| test_2024 | 100 | Safest available | 1.030 | 77.5% | 24.5% | 13/18 | 1.0 | 1.097 |
| test_2024 | 10,000 | EV, frozen-model shares | 1.048 | 75.3% | 16.7% | 14/18 | 1.0 | 1.054 |
| test_2024 | 10,000 | EV, simple-baseline shares | 1.022 | 76.8% | 24.1% | 13/18 | 1.0 | 1.113 |
| test_2024 | 10,000 | EV, actual shares | 1.080 | 75.1% | 9.2% | 14/18 | 2.0 | 1.245 |
| test_2024 | 10,000 | Safest available | 1.029 | 77.5% | 24.5% | 13/18 | 1.0 | 1.113 |
| test_2025_w1_11 | 100 | EV, frozen-model shares | 1.078 | 84.0% | 30.0% | 11/11 | nan | 1.330 |
| test_2025_w1_11 | 100 | EV, simple-baseline shares | 1.058 | 84.0% | 33.9% | 10/11 | 5.0 | 1.156 |
| test_2025_w1_11 | 100 | EV, actual shares | 1.086 | 80.8% | 16.5% | 11/11 | nan | 1.330 |
| test_2025_w1_11 | 100 | Safest available | 1.063 | 83.5% | 30.3% | 10/11 | 5.0 | 1.156 |
| test_2025_w1_11 | 10,000 | EV, frozen-model shares | 1.058 | 84.0% | 33.9% | 10/11 | 5.0 | 1.159 |
| test_2025_w1_11 | 10,000 | EV, simple-baseline shares | 1.058 | 84.0% | 33.9% | 10/11 | 5.0 | 1.159 |
| test_2025_w1_11 | 10,000 | EV, actual shares | 1.086 | 80.8% | 16.5% | 11/11 | nan | 1.336 |
| test_2025_w1_11 | 10,000 | Safest available | 1.063 | 83.5% | 30.3% | 10/11 | 5.0 | 1.159 |

Weekly picks for every strategy: `stage4_recommendation_backtest_picks.csv`.
