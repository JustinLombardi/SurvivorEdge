# Stage 3 diagnostic: kept models on earlier seasons

Not used to decide. For each holdout season H, train on 2010..H-1 and score overall RMSE on H. Columns: the Stage 2 baseline and each model kept in Stage 3, in order (plus the S3-13 check if it was not kept).

| Holdout | Baseline (end of Stage 2) | S3-01: Softmax over the week, cross-entropy fit | S3-02: Softmax fitted by squared error in pp | S3-03: Add interactions z x avail, z x week, avail x week | S3-04: Availability as a fixed offset (coefficient 1) | S3-05: Recency weights, half-life 3 seasons | S3-08: Gradient boosting, 7 leaves x 200 trees | S3-13 check: no recency weights (not kept) |
|---|---|---|---|---|---|---|---|---|
| 2013 | 6.279 | 5.442 | **5.343** | 5.371 | 5.375 | 5.376 | 5.395 | 5.430 |
| 2014 | 5.786 | 4.749 | 4.710 | 4.866 | 4.901 | 4.860 | **4.432** | 4.438 |
| 2015 | 4.735 | 5.046 | 5.337 | 5.471 | 5.395 | 5.416 | 4.769 | **4.726** |
| 2016 | 6.307 | 5.667 | 5.599 | **5.544** | 5.616 | 5.677 | 5.836 | 5.713 |
| 2017 | 6.165 | 5.773 | 5.681 | 5.639 | 5.660 | 5.596 | **5.268** | 5.289 |
| 2018 | 4.691 | 3.976 | 4.072 | 4.002 | **3.964** | 3.987 | 4.146 | 4.169 |
| 2019 | 5.587 | 4.016 | 3.946 | 3.782 | 3.759 | 3.816 | 3.858 | **3.623** |
| 2020 | 5.343 | 4.409 | 4.272 | 4.218 | 4.190 | 4.191 | **4.075** | 4.212 |
| 2021 | 4.620 | 4.110 | 4.096 | 4.065 | 4.034 | 4.031 | **3.834** | 4.026 |
| 2022 | 4.960 | 4.641 | 4.624 | **4.594** | 4.671 | 4.701 | 4.847 | 4.848 |
| Mean | 5.447 | 4.783 | 4.768 | 4.755 | 4.757 | 4.765 | 4.646 | 4.647 |
| Seasons better than previous column | – | 9/10 | 8/10 | 7/10 | 5/10 | 3/10 | 5/10 | 3/10 |
| 2023 (tune) | 4.713 | 4.477 | 4.289 | 4.202 | 4.146 | 4.019 | 3.820 | 3.994 |
