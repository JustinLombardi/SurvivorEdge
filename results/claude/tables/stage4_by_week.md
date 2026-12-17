# Stage 4: per-week results on the test sets (frozen model)

RMSE per week for the simple baseline and the frozen model; the week's most-picked team, its actual and predicted share; the team the model predicted as most-picked; mean error on the week's top-3 rows.

| Set | Week | RMSE simple | RMSE final | Most-picked (actual) | Actual % | Predicted % | Model's top team | Top-3 mean error |
|---|---|---|---|---|---|---|---|---|
| test 2024 | 1 | 6.65 | 3.48 | CIN | 42.1 | 26.2 | CIN | -2.8 |
| test 2024 | 2 | 5.83 | 4.92 | BAL | 29.3 | 28.1 | BAL | -8.1 |
| test 2024 | 3 | 5.89 | 5.09 | TB | 30.0 | 12.6 | CIN | -10.7 |
| test 2024 | 4 | 4.88 | 4.14 | SF | 28.2 | 32.4 | SF | -0.2 |
| test 2024 | 5 | 6.99 | 4.06 | SEA | 40.5 | 32.0 | SEA | -3.1 |
| test 2024 | 6 | 6.37 | 3.63 | PHI | 33.7 | 38.9 | PHI | -5.4 |
| test 2024 | 7 | 6.46 | 2.90 | BUF | 34.0 | 26.6 | WAS | -1.4 |
| test 2024 | 8 | 5.14 | 2.78 | DET | 35.2 | 27.6 | DEN | -3.4 |
| test 2024 | 9 | 4.13 | 4.20 | PHI | 22.8 | 11.0 | KC | -6.9 |
| test 2024 | 10 | 5.36 | 5.04 | LAC | 31.0 | 8.8 | MIN | -6.6 |
| test 2024 | 11 | 5.94 | 2.04 | MIA | 32.3 | 36.3 | MIA | -2.5 |
| test 2024 | 12 | 4.41 | 4.10 | KC | 25.3 | 18.7 | KC | -9.1 |
| test 2024 | 13 | 4.24 | 3.23 | TB | 23.2 | 15.8 | KC | -2.0 |
| test 2024 | 14 | 4.22 | 2.24 | PHI | 23.7 | 23.1 | PHI | -4.4 |
| test 2024 | 15 | 4.75 | 4.04 | BAL | 43.8 | 32.8 | BAL | -8.8 |
| test 2024 | 16 | 4.82 | 1.01 | GB | 36.0 | 35.8 | GB | -0.3 |
| test 2024 | 17 | 6.36 | 2.43 | IND | 39.1 | 32.0 | IND | -0.0 |
| test 2024 | 18 | 4.73 | 1.82 | ATL | 21.6 | 21.6 | ATL | -1.3 |
| test 2025 Wks 1-11 | 1 | 5.77 | 2.87 | DEN | 33.4 | 28.1 | DEN | -5.0 |
| test 2025 Wks 1-11 | 2 | 4.71 | 3.84 | BAL | 30.8 | 36.3 | BAL | -6.7 |
| test 2025 Wks 1-11 | 3 | 4.68 | 2.90 | SEA | 25.4 | 12.4 | BUF | -1.7 |
| test 2025 Wks 1-11 | 4 | 4.42 | 2.09 | DET | 29.3 | 23.8 | BUF | -2.1 |
| test 2025 Wks 1-11 | 5 | 5.31 | 3.42 | ARI | 23.9 | 12.3 | DET | -6.0 |
| test 2025 Wks 1-11 | 6 | 5.53 | 2.53 | GB | 43.0 | 37.7 | GB | -4.5 |
| test 2025 Wks 1-11 | 7 | 7.10 | 3.69 | KC | 44.7 | 47.3 | KC | -7.1 |
| test 2025 Wks 1-11 | 8 | 5.29 | 5.45 | IND | 33.9 | 30.0 | IND | -10.8 |
| test 2025 Wks 1-11 | 9 | 7.06 | 3.65 | LA | 51.0 | 34.8 | LA | -6.2 |
| test 2025 Wks 1-11 | 10 | 6.36 | 4.43 | CAR | 30.2 | 10.3 | SEA | -6.2 |
| test 2025 Wks 1-11 | 11 | 6.10 | 2.38 | NE | 44.9 | 35.9 | NE | -5.0 |
| test 2026 Wks 1-9 (fresh) | 1 | 5.97 | 2.16 | LAC | 31.9 | 23.8 | JAX | -4.0 |
| test 2026 Wks 1-9 (fresh) | 2 | 6.20 | 4.41 | TB | 33.8 | 11.6 | SF | -9.5 |
| test 2026 Wks 1-9 (fresh) | 3 | 6.81 | 3.15 | KC | 45.4 | 37.0 | KC | -0.2 |
| test 2026 Wks 1-9 (fresh) | 4 | 7.95 | 2.97 | BAL | 43.3 | 34.5 | BAL | -5.0 |
| test 2026 Wks 1-9 (fresh) | 5 | 8.07 | 3.31 | DAL | 48.4 | 36.2 | DAL | -7.6 |
| test 2026 Wks 1-9 (fresh) | 6 | 7.22 | 1.77 | LA | 42.8 | 43.2 | LA | -3.3 |
| test 2026 Wks 1-9 (fresh) | 7 | 4.72 | 3.56 | HOU | 29.3 | 44.7 | HOU | +2.7 |
| test 2026 Wks 1-9 (fresh) | 8 | 5.86 | 2.31 | CIN | 41.3 | 33.4 | CIN | -4.0 |
| test 2026 Wks 1-9 (fresh) | 9 | 4.73 | 4.61 | KC | 25.2 | 12.0 | SEA | -2.5 |

Model's top team = actual most-picked team: test 2024: 12/18 weeks; test 2025 Wks 1-11: 7/11 weeks; test 2026 Wks 1-9 (fresh): 6/9 weeks
