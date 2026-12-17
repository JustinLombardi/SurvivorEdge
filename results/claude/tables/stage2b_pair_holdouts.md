# Stage 2b diagnostic: top pairs on earlier seasons

Not used to decide. For each holdout season H, train on cleaned seasons H-4..H-1 (same length as the kept 2019-2022 window), score overall RMSE on H. The six best pairs on 2023, plus the baseline.

| Holdout | no-vig win probability standardized within the week, target log(share + 0.1) | no-vig win probability, target log(share + 0.1) | no-vig win probability minus the week's highest, target log(share + 0.1) | moneylines winsorized to +/-500, target log(share + 0.1) | no-vig win probability standardized within the week, target log(share + 0.5) | implied probabilities (margin left in), target log(share + 0.1) | raw moneylines, target share |
|---|---|---|---|---|---|---|---|
| 2014 | 6.029 | 6.125 | 6.209 | **5.991** | 6.514 | 6.144 | 7.196 |
| 2015 | **4.869** | 4.920 | 4.976 | 4.999 | 5.246 | 4.924 | 5.890 |
| 2016 | **6.587** | 6.832 | 6.913 | 6.886 | 6.918 | 6.863 | 7.803 |
| 2017 | 6.466 | 6.477 | 6.540 | 6.532 | 6.705 | **6.455** | 7.305 |
| 2018 | **4.982** | 5.081 | 5.156 | 5.019 | 5.396 | 5.160 | 5.943 |
| 2019 | 6.057 | 5.943 | 6.061 | 5.865 | 6.682 | **5.705** | 6.726 |
| 2020 | 5.702 | 5.774 | 5.863 | 5.792 | 6.185 | **5.532** | 6.458 |
| 2021 | 4.922 | 4.904 | 4.960 | 4.820 | 5.270 | **4.755** | 5.461 |
| 2022 | **5.366** | 5.551 | 5.600 | 5.583 | 5.565 | 5.465 | 6.154 |
| Mean | 5.664 | 5.734 | 5.809 | 5.721 | 6.054 | 5.667 | 6.549 |
| Seasons best | 4 | 0 | 0 | 1 | 0 | 4 | 0 |
| 2023 (tune) | 5.276 | 5.494 | 5.542 | 5.543 | 5.556 | 5.650 | 6.281 |
