# Stage 2c diagnostic: forward-selection steps on earlier seasons

Not used to decide. For each holdout season H, train on 2010..H-1, score overall RMSE on H. Columns: the baseline set and each forward-selection step's set. Same model form (OLS on log(share + 0.1)).

| Holdout | wp_week_z | wp_week_z + avail_log | wp_week_z + avail_log + week_frac | wp_week_z + avail_log + week_frac + cum_share |
|---|---|---|---|---|
| 2013 | 6.580 | 6.345 | 6.310 | **6.279** |
| 2014 | 6.029 | 5.866 | 5.829 | **5.786** |
| 2015 | 4.875 | 4.781 | 4.772 | **4.735** |
| 2016 | 6.589 | 6.402 | 6.361 | **6.307** |
| 2017 | 6.463 | 6.291 | 6.261 | **6.165** |
| 2018 | 4.973 | 4.742 | 4.698 | **4.691** |
| 2019 | 6.021 | 5.760 | 5.710 | **5.587** |
| 2020 | 5.691 | 5.477 | 5.429 | **5.343** |
| 2021 | 4.928 | 4.704 | 4.667 | **4.620** |
| 2022 | 5.370 | 5.052 | 4.990 | **4.960** |
| Mean | 5.752 | 5.542 | 5.503 | 5.447 |
| Seasons better than baseline | – | 10/10 | 10/10 | 10/10 |
| 2023 (tune) | 5.277 | 4.848 | 4.757 | 4.713 |
