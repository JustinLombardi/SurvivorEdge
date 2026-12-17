"""Models. Every model returns a raw score per row; `to_weekly_shares` turns raw
scores into pick shares that sum to 100 each week, the same way for every model.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression

BASELINE_FEATURES = ["team_closing_moneyline", "opponent_closing_moneyline"]


def to_weekly_shares(df: pd.DataFrame, raw: np.ndarray) -> np.ndarray:
    """Clip negative predictions to 0, then rescale each week to 100.
    If a whole week clips to 0 (never seen in practice), fall back to equal shares."""
    p = pd.Series(np.clip(np.asarray(raw, float), 0.0, None), index=df.index)
    g = p.groupby([df.season, df.week])
    total = g.transform("sum")
    n = g.transform("size")
    return np.where(total > 0, p / total.where(total > 0, 1.0) * 100.0, 100.0 / n)


class BaselineOLS:
    """Ordinary least squares. Defaults: the raw closing moneylines, untransformed target.

    log_offset=c fits OLS to log(share + c) and maps predictions back with exp(.) - c
    before the shared clip-and-rescale step."""

    def __init__(self, features=None, target="normalized_pick_pct", log_offset: float | None = None):
        self.features = list(features or BASELINE_FEATURES)
        self.target = target
        self.log_offset = log_offset
        self.model = LinearRegression()

    def fit(self, df: pd.DataFrame):
        y = df[self.target].to_numpy(float)
        if self.log_offset is not None:
            y = np.log(y + self.log_offset)
        self.model.fit(df[self.features].to_numpy(float), y)
        return self

    def predict(self, df: pd.DataFrame) -> np.ndarray:
        raw = self.model.predict(df[self.features].to_numpy(float))
        if self.log_offset is not None:
            raw = np.exp(raw) - self.log_offset
        return to_weekly_shares(df, raw)

    def describe(self) -> dict:
        return {"intercept": float(self.model.intercept_), "log_offset": self.log_offset,
                "coef": dict(zip(self.features, map(float, self.model.coef_)))}


def _week_codes(df: pd.DataFrame) -> tuple[np.ndarray, int]:
    codes = df.groupby(["season", "week"], sort=False).ngroup().to_numpy()
    return codes, int(codes.max()) + 1


def _softmax_by_week(eta: np.ndarray, codes: np.ndarray, n: int) -> np.ndarray:
    mx = np.full(n, -np.inf)
    np.maximum.at(mx, codes, eta)
    e = np.exp(eta - mx[codes])
    return e / np.bincount(codes, e, n)[codes]


class SoftmaxShare:
    """share_i = 100 * exp(x_i . b + offset_i) / sum over the week's teams of the same.

    Predictions sum to exactly 100 each week, so no clip/rescale is needed. Features that
    are constant within a week cancel out and get no weight. No intercept (it cancels).

    loss="ce":  fractional multinomial logit; maximizes sum_i share_i * log(p_i).
    loss="mse": minimizes squared error in percentage points, the scale RMSE is scored on.
    offset_col: column added to the linear predictor with a fixed coefficient of 1.
    weight_col: per-row weight (e.g. recency); each row's loss term is multiplied by it.
    ridge:      small L2 penalty on standardized coefficients, for numerical stability.
    """

    def __init__(self, features, loss="ce", offset_col=None, weight_col=None,
                 ridge=1e-4, target="normalized_pick_pct"):
        self.features, self.loss, self.offset_col = list(features), loss, offset_col
        self.weight_col, self.ridge, self.target = weight_col, ridge, target

    def _design(self, df):
        X = (df[self.features].to_numpy(float) - self.mu) / self.sd
        off = df[self.offset_col].to_numpy(float) if self.offset_col else np.zeros(len(df))
        return X, off

    def fit(self, df: pd.DataFrame, init=None):
        from scipy.optimize import minimize
        raw = df[self.features].to_numpy(float)
        self.mu, self.sd = raw.mean(0), raw.std(0)
        self.sd[self.sd == 0] = 1.0
        X, off = self._design(df)
        codes, n = _week_codes(df)
        Y = df[self.target].to_numpy(float)
        w = df[self.weight_col].to_numpy(float) if self.weight_col else np.ones(len(df))
        w = w / w.mean()
        lam = self.ridge * len(df)

        def f(b):
            p = _softmax_by_week(X @ b + off, codes, n)
            if self.loss == "ce":
                y = Y / 100.0
                val = -np.sum(w * y * np.log(np.clip(p, 1e-300, None)))
                # weights are constant within a week (season-level), so d/d eta_i = w_i (p_i * sum_y - y_i)
                g_eta = w * (p * np.bincount(codes, y, n)[codes] - y)
            else:
                r = 100.0 * p - Y
                val = np.sum(w * r ** 2)
                wr = w * r
                g_eta = 200.0 * p * (wr - np.bincount(codes, wr * p, n)[codes])
            return val + lam * b @ b, X.T @ g_eta + 2 * lam * b

        b0 = np.zeros(X.shape[1]) if init is None else np.asarray(init, float)
        res = minimize(f, b0, jac=True, method="L-BFGS-B", options={"maxiter": 2000})
        self.coef_, self.converged = res.x, bool(res.success)
        return self

    def predict(self, df: pd.DataFrame) -> np.ndarray:
        X, off = self._design(df)
        codes, n = _week_codes(df)
        return 100.0 * _softmax_by_week(X @ self.coef_ + off, codes, n)

    def describe(self) -> dict:
        return {"loss": self.loss, "offset": self.offset_col, "weight": self.weight_col,
                "converged": self.converged,
                "coef_standardized": dict(zip(self.features, map(float, self.coef_))),
                "coef_raw_units": dict(zip(self.features, map(float, self.coef_ / self.sd)))}


class GBMShare:
    """Histogram gradient boosting on the share with a Poisson loss (log link, suited to
    non-negative skewed targets), then the shared clip-and-rescale step."""

    def __init__(self, features, max_leaf_nodes=15, max_iter=300, learning_rate=0.05,
                 weight_col=None, target="normalized_pick_pct", seed=0):
        from sklearn.ensemble import HistGradientBoostingRegressor
        self.features, self.target, self.weight_col = list(features), target, weight_col
        self.params = dict(max_leaf_nodes=max_leaf_nodes, max_iter=max_iter, learning_rate=learning_rate)
        self.model = HistGradientBoostingRegressor(loss="poisson", random_state=seed,
                                                   min_samples_leaf=40, **self.params)

    def fit(self, df: pd.DataFrame):
        sw = df[self.weight_col].to_numpy(float) if self.weight_col else None
        self.model.fit(df[self.features].to_numpy(float), df[self.target].to_numpy(float), sample_weight=sw)
        return self

    def predict(self, df: pd.DataFrame) -> np.ndarray:
        return to_weekly_shares(df, self.model.predict(df[self.features].to_numpy(float)))

    def describe(self) -> dict:
        return {"model": "HistGradientBoostingRegressor(poisson)", **self.params}
