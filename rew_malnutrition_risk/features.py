"""Issue-time features for direct multi-horizon forecasting.

The central rule: a forecast issued in month *t* may only use information that would
actually have been published by *t*. Each source has a reporting latency (months
between the month a value describes and the month it is available). Every driver
series is shifted by its latency before it is joined to an issue month, and survey
history uses only surveys whose results were out by *t*. A model that uses inputs
from the month being predicted is a nowcast or scenario tool, not an early warning.

Each training row is (unit, issue month t, horizon h) with the target observed at
t + h. One model is fitted across horizons with h as a feature ("direct" strategy).
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

EPS = 0.002

DEFAULT_LATENCY = {  # months; conservative operational values, adjust per source
    "rain": 1,       # CHIRPS final; CHIRPS-prelim is available within days
    "ndvi": 1,
    "temp": 1,
    "assistance": 2,  # 4W response data are usually compiled with a lag
    "price": 1,      # WFP VAM / FEWS NET price bulletins
    "conflict": 0,   # ACLED weekly releases
    "disease": 1,    # DHIS2 / EWARS reporting lag
    "seasfc": 0,     # issued forecasts are known at issue time by definition
    "ipc": 1,
    "survey": 1,     # SMART results usually take weeks to months to be released
}

# Placeholder lean-season calendars. Replace with FEWS NET livelihood-zone seasonal
# calendars for the country being modelled.
DEFAULT_LEAN_MONTHS = {
    "pastoral": [1, 2, 8, 9],
    "agropastoral": [5, 6, 7],
    "agricultural": [6, 7, 8],
}


def logit(p):
    p = np.clip(p, EPS, 1 - EPS)
    return np.log(p / (1 - p))


def expit(x):
    return 1 / (1 + np.exp(-x))


@dataclass
class FeatureBuilder:
    horizons: tuple[int, ...] = (1, 2, 3, 4, 5, 6)
    latency: dict = field(default_factory=lambda: dict(DEFAULT_LATENCY))
    lean_months: dict = field(default_factory=lambda: dict(DEFAULT_LEAN_MONTHS))
    target: str = "gam"
    spi_baseline: tuple[str, str] | None = None  # (start, end); None = expanding, no lookahead
    livelihoods: tuple[str, ...] | None = None

    # ------------------------------------------------------------------ drivers
    def _driver_table(self, panel: pd.DataFrame) -> pd.DataFrame:
        """Driver features as of each month (using data up to that month), then
        shifted by source latency so row t holds what is known at issue month t."""
        out = []
        for uid, g in panel.groupby("unit_id", sort=False):
            g = g.set_index("date").sort_index()
            f = pd.DataFrame(index=g.index)
            if "rain_mm" in g:
                for k in (1, 3, 6, 12):
                    acc = np.log1p(g["rain_mm"].rolling(k, min_periods=k).sum())
                    m = acc.index.month
                    if self.spi_baseline:
                        # fixed reference period (e.g. CHIRPS 1991-2020) that must
                        # predate the forecast period
                        base = acc.loc[self.spi_baseline[0]:self.spi_baseline[1]]
                        mu = base.groupby(base.index.month).mean().reindex(m).values
                        sd = base.groupby(base.index.month).std().reindex(m).values
                    else:
                        # no-lookahead: same-calendar-month stats from data up to t only
                        grp = acc.groupby(m)
                        mu = grp.transform(lambda s: s.expanding(min_periods=4).mean()).values
                        sd = grp.transform(lambda s: s.expanding(min_periods=4).std()).values
                    sd = np.where(sd > 0, sd, np.nan)
                    f[f"spi{k}"] = (acc.values - mu) / sd
                f = f.shift(self.latency["rain"]) if self.latency["rain"] else f
            d = pd.DataFrame(index=g.index)
            if "ndvi_anom" in g:
                d["ndvi_anom"] = g["ndvi_anom"]
                d["ndvi_anom_3m"] = g["ndvi_anom"].rolling(3, min_periods=1).mean()
                d[["ndvi_anom", "ndvi_anom_3m"]] = d[["ndvi_anom", "ndvi_anom_3m"]].shift(
                    self.latency["ndvi"])
            if "price_anom" in g:
                p = pd.DataFrame({"price_anom": g["price_anom"],
                                  "price_chg_3m": g["price_anom"].diff(3)})
                d = d.join(p.shift(self.latency["price"]))
            if "conflict_events" in g:
                c3 = g["conflict_events"].rolling(3, min_periods=1).sum()
                c = pd.DataFrame({"conflict_3m": np.log1p(c3),
                                  "conflict_trend": np.log1p(c3) - np.log1p(c3.shift(3))})
                d = d.join(c.shift(self.latency["conflict"]))
            if "disease_rate" in g:
                d["disease_3m"] = g["disease_rate"].rolling(3, min_periods=1).mean().shift(
                    self.latency["disease"])
            if "tmax_anom" in g:
                t = pd.DataFrame({"tmax_anom": g["tmax_anom"],
                                  "tmax_anom_3m": g["tmax_anom"].rolling(3, min_periods=1).mean()})
                d = d.join(t.shift(self.latency["temp"]))
            if "assistance_share" in g:
                d["assistance_share"] = g["assistance_share"].ffill().shift(
                    self.latency["assistance"])
            if "seasfc_below" in g:
                d["seasfc_below"] = g["seasfc_below"].shift(self.latency["seasfc"])
            if "ipc_phase" in g:
                d["ipc_phase"] = g["ipc_phase"].ffill().shift(self.latency["ipc"])
            f = f.join(d)
            f["unit_id"] = uid
            out.append(f.reset_index())
        return pd.concat(out, ignore_index=True)

    # ----------------------------------------------------------- survey history
    def _history_table(self, panel: pd.DataFrame) -> pd.DataFrame:
        """Most recent released survey value and an expanding unit mean, per issue month."""
        out = []
        L = self.latency["survey"]
        for uid, g in panel.groupby("unit_id", sort=False):
            g = g.set_index("date").sort_index()
            y = logit(g[self.target]).where(g[self.target].notna())
            obs_date = pd.Series(g.index, index=g.index).where(y.notna())
            h = pd.DataFrame(index=g.index)
            h["last_y"] = y.ffill().shift(L)
            last_date = obs_date.ffill().shift(L)
            h["months_since_obs"] = ((h.index.year - pd.DatetimeIndex(last_date).year) * 12
                                     + (h.index.month - pd.DatetimeIndex(last_date).month))
            cnt = y.notna().cumsum()
            h["unit_mean_y"] = (y.fillna(0).cumsum() / cnt.replace(0, np.nan)).shift(L)
            h["n_prior_obs"] = cnt.shift(L).fillna(0)
            h["unit_id"] = uid
            out.append(h.reset_index())
        return pd.concat(out, ignore_index=True)

    # -------------------------------------------------------------------- build
    def build(self, panel: pd.DataFrame, issue_dates=None, training: bool = True) -> pd.DataFrame:
        """Return one row per (unit, issue month, horizon).

        training=True: only rows whose target month has an observed outcome.
        training=False: rows for the given ``issue_dates`` (default: last month),
        whatever the outcome.
        """
        panel = panel.sort_values(["unit_id", "date"])
        if self.livelihoods is None:
            self.livelihoods = tuple(sorted(panel["livelihood"].dropna().unique()))
        drivers = self._driver_table(panel)
        hist = self._history_table(panel)
        state = drivers.merge(hist, on=["unit_id", "date"], how="outer")
        state = state.rename(columns={"date": "issue_date"})
        meta = panel.groupby("unit_id")[["livelihood", "pop_u5"]].last().reset_index()

        frames = []
        for h in self.horizons:
            s = state.copy()
            s["horizon"] = h
            s["target_date"] = s["issue_date"] + pd.DateOffset(months=h)
            frames.append(s)
        X = pd.concat(frames, ignore_index=True)
        X = X.merge(meta, on="unit_id", how="left")

        outcome_cols = ["unit_id", "date", self.target]
        if "n_children" in panel:
            outcome_cols.append("n_children")
        outc = panel[outcome_cols].rename(columns={"date": "target_date", self.target: "y_obs"})
        X = X.merge(outc, on=["unit_id", "target_date"], how="left")

        if training:
            X = X[X["y_obs"].notna()]
        else:
            if issue_dates is None:
                issue_dates = [panel["date"].max()]
            issue_dates = pd.to_datetime(list(issue_dates))
            X = X[X["issue_date"].isin(issue_dates)]

        m = X["target_date"].dt.month
        X["tgt_month_sin"] = np.sin(2 * np.pi * m / 12)
        X["tgt_month_cos"] = np.cos(2 * np.pi * m / 12)
        X["tgt_lean"] = [int(mm in self.lean_months.get(lv, [])) for mm, lv in
                         zip(m, X["livelihood"])]
        for lv in self.livelihoods:
            X[f"lh_{lv}"] = (X["livelihood"] == lv).astype(int)
        X["y"] = logit(X["y_obs"]) if training else np.nan
        return X.reset_index(drop=True)

    def feature_columns(self, X: pd.DataFrame) -> list[str]:
        skip = {"unit_id", "issue_date", "target_date", "livelihood", "pop_u5", "y_obs", "y",
                "n_children"}
        return [c for c in X.columns if c not in skip]
