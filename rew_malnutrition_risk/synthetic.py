"""Synthetic panel for testing and demonstration.

**These data are simulated, not observations.** They exist so the pipeline can be run
and tested end to end without access to SMART surveys, DHIS2 or ACLED. The data-
generating process is built to have the properties that make real acute-malnutrition
forecasting hard, so that methods which look good here are not trivially good:

* outcomes are sparse (about two surveys per unit per year) and carry sampling error;
* surveys are skipped more often in insecure months (informative missingness);
* drivers act with lags and interact (drought x high prices), and differ by livelihood;
* consecutive failed rainy seasons occur, sharing a regional signal;
* treatment admissions depend on programme coverage, which drops with conflict, and
  the true prevalence-to-caseload factor differs from the default value of 2.6.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

LIVELIHOODS = {
    # base GAM, rainy months (1-12), lean months
    "pastoral": (0.13, [3, 4, 5, 10, 11, 12], [1, 2, 8, 9]),
    "agropastoral": (0.095, [3, 4, 5, 6, 7, 8, 9], [5, 6, 7]),
    "agricultural": (0.065, [6, 7, 8, 9], [6, 7, 8]),
}


def _logit(p):
    return np.log(p / (1 - p))


def _expit(x):
    return 1 / (1 + np.exp(-x))


def make_synthetic_panel(n_units: int = 48, start: str = "2010-01", end: str = "2023-12",
                         seed: int = 7) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Return (panel, truth). ``truth`` holds the latent monthly prevalence and true K."""
    rng = np.random.default_rng(seed)
    dates = pd.period_range(start, end, freq="M").to_timestamp()
    T = len(dates)
    months = dates.month.values
    years = dates.year.values
    zones = list(LIVELIHOODS)

    # Regional season-level rainfall anomalies with occasional multi-season droughts.
    seasons = np.unique(years * 2 + (months >= 7))
    regional = {}
    drought_run = 0
    for s in seasons:
        if drought_run > 0:
            a = rng.normal(-1.1, 0.35)
            drought_run -= 1
        elif rng.random() < 0.10:
            drought_run = rng.integers(1, 4)  # 2-4 failed seasons in a row
            a = rng.normal(-1.1, 0.35)
        else:
            a = rng.normal(0.1, 0.7)
        regional[s] = a
    season_idx = years * 2 + (months >= 7)
    reg_anom = np.array([regional[s] for s in season_idx])

    # Global price shocks (e.g. 2011, 2022-style episodes) as a common driver.
    global_shock = np.zeros(T)
    for yr in (2011, 2017, 2022):
        m = (years == yr) | ((years == yr + 1) & (months <= 4))
        global_shock[m] += 0.18

    rows, truth_rows = [], []
    for u in range(n_units):
        zone = zones[u % 3]
        base, rainy, lean = LIVELIHOODS[zone]
        uid = f"U{u:03d}"
        u_re = rng.normal(0, 0.25)
        pop_u5 = float(np.round(rng.lognormal(np.log(35000), 0.5)))
        k_true = float(rng.lognormal(np.log(4.0), 0.25))
        cov_base = float(rng.uniform(0.35, 0.75))
        survey_prob = float(rng.uniform(0.12, 0.22))

        clim = np.where(np.isin(months, rainy), rng.uniform(60, 140), rng.uniform(2, 15))
        local = rng.normal(0, 0.45, T)
        anom = 0.8 * reg_anom + local
        rain = np.maximum(clim * np.exp(0.45 * anom - 0.1), 0.0)

        # 3-month rain anomaly, NDVI responds with a 1-month lag
        r3 = pd.Series(anom).rolling(3, min_periods=1).mean().values
        ndvi = np.r_[0, 0.6 * r3[:-1]] + rng.normal(0, 0.25, T)

        # Prices: AR(1) responding to 6-month regional deficit and global shocks
        r6 = pd.Series(reg_anom).rolling(6, min_periods=1).mean().values
        price = np.zeros(T)
        for t in range(1, T):
            price[t] = 0.8 * price[t - 1] + 0.05 * (-r6[t - 1]) + 0.2 * global_shock[t] \
                + rng.normal(0, 0.035)
        price -= np.median(price)  # express as anomaly around the unit's normal level

        # Conflict: two-state Markov switching intensity
        state, conflict = 0, np.zeros(T)
        base_rate = rng.lognormal(0.3, 0.8)
        for t in range(T):
            if state == 0 and rng.random() < 0.03:
                state = 1
            elif state == 1 and rng.random() < 0.15:
                state = 0
            conflict[t] = rng.poisson(base_rate * (6 if state else 1))

        # Disease: rainy-season seasonality plus outbreaks after floods/droughts
        disease = 2 + 3 * np.isin(months, rainy) + rng.gamma(1.0, 1.0, T)
        outbreak = rng.random(T) < 0.02 + 0.04 * (np.abs(anom) > 1.2)
        for t in np.where(outbreak)[0]:
            disease[t:t + 3] += rng.uniform(8, 20)

        # Seasonal forecast: noisy signal of next season's regional anomaly (corr ~0.5)
        next_season = np.array([regional.get(s + 1, 0.0) for s in season_idx])
        seasfc = _expit(-1.1 * (0.5 * next_season + rng.normal(0, 0.8, T)) - 0.6)

        # Latent prevalence on the logit scale
        lean_flag = np.isin(months, lean).astype(float)
        spi6 = pd.Series(anom).rolling(6, min_periods=1).mean().values
        lag = lambda x, k: np.r_[np.full(k, x[0]), x[:-k]]  # noqa: E731
        sens = {"pastoral": 1.3, "agropastoral": 1.0, "agricultural": 0.7}[zone]
        contrib = (0.18 * lean_flag
                   - sens * 0.28 * lag(spi6, 2)
                   - 0.15 * lag(ndvi, 1)
                   + 1.0 * lag(price, 1)
                   + 0.9 * np.maximum(-lag(spi6, 2) - 0.5, 0) * np.maximum(lag(price, 1), 0) * 1.5
                   + 0.12 * np.log1p(lag(conflict, 1))
                   + 0.025 * lag(disease, 1))
        # centre on a robust "normal" level so `base` is the unit's typical prevalence
        eta = _logit(base) + u_re + (contrib - np.median(contrib))
        ar = np.zeros(T)
        for t in range(1, T):
            ar[t] = 0.75 * ar[t - 1] + rng.normal(0, 0.09)
        gam_true = _expit(eta + ar)
        sam_frac = np.clip(rng.normal(0.2, 0.03), 0.12, 0.3)
        sam_true = gam_true * sam_frac

        # Surveys: sparse, sampling error, skipped when insecure
        insecure = conflict > np.quantile(conflict, 0.85)
        take = (rng.random(T) < survey_prob) & ~(insecure & (rng.random(T) < 0.7))
        n_children = np.where(take, rng.integers(350, 900, T), 0)
        deff = 1.6
        n_eff = np.maximum((n_children / deff).astype(int), 1)
        gam_obs = np.where(take, rng.binomial(n_eff, gam_true) / n_eff, np.nan)
        sam_obs = np.where(take, rng.binomial(n_eff, sam_true) / n_eff, np.nan)

        # Admissions: prevalence x (true K) / 12 x coverage, coverage falls with conflict
        coverage = np.clip(cov_base - 0.25 * insecure + rng.normal(0, 0.03, T), 0.05, 0.95)
        lam = pop_u5 * sam_true * k_true / 12 * coverage
        admissions = rng.poisson(lam)

        for t in range(T):
            rows.append({
                "unit_id": uid, "date": dates[t], "livelihood": zone, "pop_u5": pop_u5,
                "rain_mm": rain[t], "ndvi_anom": ndvi[t], "price_anom": price[t],
                "conflict_events": conflict[t], "disease_rate": disease[t],
                "seasfc_below": seasfc[t],
                "gam": gam_obs[t], "sam": sam_obs[t],
                "gam_definition": "whz" if take[t] else None,
                "n_children": n_children[t] if take[t] else np.nan,
                "sam_admissions": admissions[t],
            })
            truth_rows.append({"unit_id": uid, "date": dates[t], "gam_true": gam_true[t],
                               "sam_true": sam_true[t], "k_true": k_true,
                               "coverage_true": coverage[t]})
    return pd.DataFrame(rows), pd.DataFrame(truth_rows)
