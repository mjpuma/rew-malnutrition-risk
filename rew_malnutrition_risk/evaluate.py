"""Rolling-origin backtesting and proper scoring.

Each test year is forecast by a model trained only on earlier targets, calibrated on
the 12 months just before the test year, and compared with two baselines that any
operational system must beat: persistence (last released survey) and the unit's own
history (climatology). Scores are on the prevalence scale, in percentage points.

Note: the "truth" in a backtest is itself a survey estimate with sampling error, so
even a perfect model will not reach zero error or perfect interval coverage against
observed values; compare methods with each other, not with zero.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .features import FeatureBuilder, expit
from .model import QUANTILES, QuantileForecaster, ResidualBaseline, prob_exceed


def survey_weights(X: pd.DataFrame) -> np.ndarray:
    if "n_children" not in X or X["n_children"].isna().all():
        return np.ones(len(X))
    n = X["n_children"].fillna(X["n_children"].median())
    return np.clip(np.sqrt(n / n.median()), 0.5, 2.0).values


def backtest(panel: pd.DataFrame, fb: FeatureBuilder, test_years, cal_months: int = 12,
             model_kwargs: dict | None = None) -> pd.DataFrame:
    X = fb.build(panel, training=True)
    cols = fb.feature_columns(X)
    out = []
    for Y in test_years:
        t0 = pd.Timestamp(f"{Y}-01-01")
        tc = t0 - pd.DateOffset(months=cal_months)
        tr = X[X["target_date"] < tc]
        ca = X[(X["target_date"] >= tc) & (X["target_date"] < t0)]
        te = X[(X["target_date"] >= t0) & (X["target_date"] < t0 + pd.DateOffset(years=1))]
        # only issue months strictly before the test year's targets are allowed
        if len(te) == 0 or len(tr) < 100:
            continue
        qf = QuantileForecaster(**(model_kwargs or {}))
        qf.fit(tr[cols], tr["y"].values, sample_weight=survey_weights(tr),
               X_cal=ca[cols], y_cal=ca["y"].values)
        trca = pd.concat([tr, ca])
        res = te[["unit_id", "issue_date", "target_date", "horizon", "livelihood", "pop_u5",
                  "y_obs"]].copy()
        res["test_year"] = Y
        for name, Q in (
            ("model", qf.predict_quantiles(te[cols])),
            ("persistence", ResidualBaseline("persistence").fit(trca, trca["y"]).predict_quantiles(te)),
            ("climatology", ResidualBaseline("climatology").fit(trca, trca["y"]).predict_quantiles(te)),
        ):
            for j, q in enumerate(QUANTILES):
                res[f"{name}_q{int(q*100):02d}"] = Q[:, j]
            for thr in (0.10, 0.15):
                res[f"{name}_p{int(thr*100)}"] = prob_exceed(Q, thr)
        out.append(res)
    return pd.concat(out, ignore_index=True)


def _pinball(Qp, y):
    """Mean pinball loss over the quantile levels; 2x this approximates CRPS."""
    d = y[:, None] - Qp
    return np.mean(np.maximum(QUANTILES * d, (QUANTILES - 1) * d), axis=1)


def score(bt: pd.DataFrame, methods=("model", "persistence", "climatology"),
          by="horizon") -> pd.DataFrame:
    rows = []
    y = bt["y_obs"].values
    for key, g in bt.groupby(by):
        yy = g["y_obs"].values
        for m in methods:
            Qp = expit(g[[f"{m}_q{int(q*100):02d}" for q in QUANTILES]].values)
            r = {by: key, "method": m, "n": len(g),
                 "crps_pp": 100 * 2 * _pinball(Qp, yy).mean(),
                 "mae_median_pp": 100 * np.abs(Qp[:, 3] - yy).mean(),
                 "cover50": np.mean((yy >= Qp[:, 2]) & (yy <= Qp[:, 4])),
                 "cover80": np.mean((yy >= Qp[:, 1]) & (yy <= Qp[:, 5])),
                 "cover90": np.mean((yy >= Qp[:, 0]) & (yy <= Qp[:, 6]))}
            for thr in (10, 15):
                ev = (yy >= thr / 100).astype(float)
                r[f"brier{thr}"] = np.mean((g[f"{m}_p{thr}"].values - ev) ** 2)
            rows.append(r)
    del y
    s = pd.DataFrame(rows)
    for ref in ("persistence", "climatology"):
        refs = s[s["method"] == ref].set_index(by)["crps_pp"]
        s[f"crpss_vs_{ref}"] = 1 - s["crps_pp"] / s[by].map(refs)
    return s


def reliability(bt: pd.DataFrame, method="model", thr=15, bins=10) -> pd.DataFrame:
    p = bt[f"{method}_p{thr}"].values
    ev = (bt["y_obs"].values >= thr / 100).astype(float)
    edges = np.linspace(0, 1, bins + 1)
    idx = np.clip(np.digitize(p, edges) - 1, 0, bins - 1)
    df = pd.DataFrame({"bin": idx, "p": p, "ev": ev})
    return df.groupby("bin").agg(p_mean=("p", "mean"), freq=("ev", "mean"),
                                 n=("ev", "size")).reset_index()
