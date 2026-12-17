"""Decisions carried forward from earlier stages. Later stages build their baseline
from these, so each new step is measured on top of everything already kept.

The split files stay exactly as built (train = 2010-2022); kept training-row rules are
applied here, at fit time, and never touch the tuning or test rows.

Each stage script imports the setting that was in force when that stage ran, so
rerunning an earlier stage reproduces its logged results.
"""
import pandas as pd

# Stage 2a, run S2a-08: lowest 2023 RMSE among start seasons 2010/2013/2016/2019/2021.
# In force for Stage 2b.
STAGE2B_TRAIN_START = 2019

# Stage 2b, run S2b-19: switched back to the full 2010-2022 window (judgement call,
# approved by the team). After the 2b transformation every start season scored within
# 0.0012 RMSE on 2023, so the extra data was preferred. Cost on 2023: +0.0011 RMSE.
TRAIN_START_SEASON = 2010

# Stage 2b, run S2b-13: best of 27 feature x target pairs on 2023 RMSE.
# Features: no-vig win probability standardized within the week (features.add_features).
# Target: OLS on log(share + 0.1), mapped back with exp(.) - 0.1, then clip + rescale.
KEPT_FEATURES = ["wp_week_z"]
KEPT_LOG_OFFSET = 0.1


def training_rows(train: pd.DataFrame) -> pd.DataFrame:
    return train[train.season >= TRAIN_START_SEASON].reset_index(drop=True)

# Stage 2c, run S2c-20: forward selection on 2023 RMSE (stop when gain < 0.01 pp).
# Context features come from context_features.add_context (earlier weeks + schedule only).
KEPT_FEATURES_2C = ["wp_week_z", "avail_log", "week_frac", "cum_share"]

# Stage 3, run S3-14: final model after one-at-a-time changes kept on 2023 RMSE;
# recency weights confirmed by S3-13 (dropping them costs +0.174 RMSE on 2023).
# Gradient boosting (Poisson loss), 7 leaves x 200 trees, learning rate 0.05,
# recency weights 0.5 ** ((2022 - season) / 3), then clip + rescale to 100 per week.
# Built by stage3_modeling.prepare / build; spec in results/decisions/stage3.json.
FINAL_MODEL_SPEC = {
    "kind": "gbm", "leaves": 7, "trees": 200, "weight": "recency_h3",
    "features": ["wp_week_z", "week_frac", "cum_share", "z_x_avail", "z_x_week", "avail_x_week", "avail_log"],
}
