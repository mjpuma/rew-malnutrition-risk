"""Probabilistic forecaster: gradient-boosted quantile regression + conformal calibration.

Why this design (see docs/LITERATURE.md for sources):

* Tree ensembles (random forests, gradient boosting) are the models that have done best
  in the acute-malnutrition and food-crisis forecasting studies to date, but those
  studies mostly report point predictions. A trigger needs P(event), so we fit a
  set of conditional quantiles instead of a mean.
* Quantile models are often over-confident out of sample. Conformalized quantile
  regression (Romano et al. 2019) widens each interval by an amount estimated on a
  held-out, *later* calibration window, which gives finite-sample coverage guarantees
  under exchangeability and an honest, checkable correction when that fails.
* Prevalence is modelled on the logit scale so intervals respect [0, 1] and effects are
  multiplicative on the odds.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd
from scipy.stats import norm
from sklearn.ensemble import HistGradientBoostingRegressor

from .features import expit, logit

QUANTILES = np.array([0.05, 0.10, 0.25, 0.50, 0.75, 0.90, 0.95])
# nested central intervals conformalized jointly: (lower idx, upper idx, coverage)
_PAIRS = [(2, 4, 0.50), (1, 5, 0.80), (0, 6, 0.90)]


def _horizon_group(h):
    h = np.asarray(h)
    return np.where(h <= 2, 0, np.where(h <= 4, 1, 2))


@dataclass
class QuantileForecaster:
    quantiles: np.ndarray = field(default_factory=lambda: QUANTILES.copy())
    max_iter: int = 300
    learning_rate: float = 0.05
    max_leaf_nodes: int = 15
    min_samples_leaf: int = 25
    l2_regularization: float = 1.0
    random_state: int = 0
    conformal: bool = True

    def fit(self, X: pd.DataFrame, y, sample_weight=None, X_cal=None, y_cal=None):
        self.columns_ = list(X.columns)
        self.models_ = []
        for q in self.quantiles:
            m = HistGradientBoostingRegressor(
                loss="quantile", quantile=float(q), max_iter=self.max_iter,
                learning_rate=self.learning_rate, max_leaf_nodes=self.max_leaf_nodes,
                min_samples_leaf=self.min_samples_leaf,
                l2_regularization=self.l2_regularization, random_state=self.random_state)
            m.fit(X, y, sample_weight=sample_weight)
            self.models_.append(m)
        self.corrections_ = {}
        if self.conformal and X_cal is not None and len(X_cal) > 0:
            self._calibrate(X_cal, np.asarray(y_cal))
        return self

    def _raw(self, X):
        Q = np.column_stack([m.predict(X[self.columns_]) for m in self.models_])
        return np.sort(Q, axis=1)  # remove quantile crossing

    def _calibrate(self, X_cal, y_cal):
        Q = self._raw(X_cal)
        groups = _horizon_group(X_cal["horizon"].values)
        for g in (None, 0, 1, 2):
            sel = np.ones(len(y_cal), bool) if g is None else groups == g
            n = int(sel.sum())
            if n < 30:
                continue
            corr = []
            for lo, hi, cov in _PAIRS:
                E = np.maximum(Q[sel, lo] - y_cal[sel], y_cal[sel] - Q[sel, hi])
                level = min(1.0, np.ceil((n + 1) * cov) / n)
                corr.append(float(np.quantile(E, level, method="higher")))
            self.corrections_[g] = corr

    def predict_quantiles(self, X: pd.DataFrame) -> np.ndarray:
        """Quantiles on the model (logit) scale, shape (n, len(quantiles))."""
        Q = self._raw(X)
        if self.corrections_:
            groups = _horizon_group(X["horizon"].values)
            for i, g in enumerate(groups):
                corr = self.corrections_.get(int(g), self.corrections_.get(None))
                if corr is None:
                    continue
                for (lo, hi, _), c in zip(_PAIRS, corr):
                    Q[i, lo] -= c
                    Q[i, hi] += c
            Q = np.sort(Q, axis=1)
        return Q

    def predict_prevalence(self, X: pd.DataFrame) -> pd.DataFrame:
        Q = expit(self.predict_quantiles(X))
        return pd.DataFrame(Q, columns=[f"q{int(q*100):02d}" for q in self.quantiles],
                            index=X.index)

    def feature_importance(self, X, y, n_repeats=5, seed=0) -> pd.Series:
        """Permutation importance of the median model (pinball loss increase)."""
        rng = np.random.default_rng(seed)
        med = self.models_[int(np.argmin(np.abs(self.quantiles - 0.5)))]
        base = np.mean(np.abs(y - med.predict(X[self.columns_])))
        imp = {}
        for c in self.columns_:
            d = []
            for _ in range(n_repeats):
                Xp = X[self.columns_].copy()
                Xp[c] = rng.permutation(Xp[c].values)
                d.append(np.mean(np.abs(y - med.predict(Xp))) - base)
            imp[c] = float(np.mean(d))
        return pd.Series(imp).sort_values(ascending=False)


# ---------------------------------------------------------------- distribution utils
def quantiles_to_cdf(Q: np.ndarray, x: np.ndarray | float, taus=QUANTILES) -> np.ndarray:
    """P(Y <= x) from predicted quantiles (any monotone scale), with normal tails."""
    Q = np.atleast_2d(Q)
    x = np.broadcast_to(np.asarray(x, float), (Q.shape[0],))
    out = np.empty(Q.shape[0])
    z_lo, z_hi = norm.ppf(taus[0]), norm.ppf(taus[-1])
    for i in range(Q.shape[0]):
        q = Q[i]
        sd = max((q[-1] - q[0]) / (z_hi - z_lo), 1e-6)
        if x[i] <= q[0]:
            out[i] = norm.cdf(z_lo + (x[i] - q[0]) / sd)
        elif x[i] >= q[-1]:
            out[i] = norm.cdf(z_hi + (x[i] - q[-1]) / sd)
        else:
            out[i] = np.interp(x[i], q, taus)
    return out


def prob_exceed(Q_logit: np.ndarray, threshold: float) -> np.ndarray:
    """P(prevalence >= threshold) given logit-scale quantiles."""
    return 1 - quantiles_to_cdf(Q_logit, logit(threshold))


def sample_from_quantiles(Q: np.ndarray, n: int, rng=None, taus=QUANTILES) -> np.ndarray:
    """Draw n samples per row by inverse-CDF interpolation with normal tails."""
    rng = np.random.default_rng(rng)
    Q = np.atleast_2d(Q)
    U = rng.uniform(1e-4, 1 - 1e-4, size=(Q.shape[0], n))
    z_lo, z_hi = norm.ppf(taus[0]), norm.ppf(taus[-1])
    S = np.empty_like(U)
    for i in range(Q.shape[0]):
        q = Q[i]
        sd = max((q[-1] - q[0]) / (z_hi - z_lo), 1e-6)
        u = U[i]
        mid = np.interp(u, taus, q)
        lo = q[0] + (norm.ppf(u) - z_lo) * sd
        hi = q[-1] + (norm.ppf(u) - z_hi) * sd
        S[i] = np.where(u < taus[0], lo, np.where(u > taus[-1], hi, mid))
    return S


# -------------------------------------------------------------------------- baselines
class ResidualBaseline:
    """Point forecast + empirical residual quantiles by horizon (fitted on training).

    kind='persistence': last released survey value (falls back to unit mean, then global).
    kind='climatology': unit's mean of all earlier surveys (falls back to global).
    """

    def __init__(self, kind: str):
        self.kind = kind

    def _point(self, X):
        g = self.global_
        if self.kind == "persistence":
            p = X["last_y"].fillna(X["unit_mean_y"]).fillna(g)
        else:
            p = X["unit_mean_y"].fillna(g)
        return p.values

    def fit(self, X, y):
        y = np.asarray(y)
        self.global_ = float(np.mean(y))
        r = y - self._point(X)
        self.resid_ = {}
        for h in np.unique(X["horizon"]):
            sel = X["horizon"].values == h
            self.resid_[int(h)] = np.quantile(r[sel], QUANTILES)
        self.resid_all_ = np.quantile(r, QUANTILES)
        return self

    def predict_quantiles(self, X):
        p = self._point(X)
        R = np.vstack([self.resid_.get(int(h), self.resid_all_) for h in X["horizon"]])
        return np.sort(p[:, None] + R, axis=1)
