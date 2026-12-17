# Stage 2a diagnostic: training-window choice on earlier holdout seasons

Not used for any decision (the decision is made on 2023 only). For each holdout season H inside the training years, BaselineOLS is trained on cleaned seasons start..H-1 and scored on H. Shows whether recent-only training helps consistently or only in 2023. Overall RMSE, pp.

| Holdout season | from 2010 | from 2013 | from 2016 | from 2019 | from 2021 | Best |
|---|---|---|---|---|---|---|
| 2017 | 7.269 | 7.305 | – | – | – | from 2010 |
| 2018 | 6.047 | 6.086 | 5.972 | – | – | from 2016 |
| 2019 | 6.960 | 7.034 | 6.772 | – | – | from 2016 |
| 2020 | 6.608 | 6.645 | 6.458 | – | – | from 2016 |
| 2021 | 5.593 | 5.621 | 5.472 | 5.423 | – | from 2019 |
| 2022 | 6.199 | 6.209 | 6.162 | 6.148 | – | from 2019 |
| 2023 (tune) | 6.314 | 6.325 | 6.289 | 6.281 | 6.302 | from 2019 |
