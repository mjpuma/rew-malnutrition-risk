import warnings

import numpy as np
import pandas as pd
import pytest

from rew_malnutrition_risk.adapters import acled_counts, assemble_panel, smart_surveys, wfp_prices
from rew_malnutrition_risk.caseload import calibrate_incidence_factor, caseload_samples, rutf_cartons
from rew_malnutrition_risk.features import FeatureBuilder, logit
from rew_malnutrition_risk.model import (QUANTILES, QuantileForecaster, prob_exceed, quantiles_to_cdf,
                           sample_from_quantiles)
from rew_malnutrition_risk.schema import validate_panel
from rew_malnutrition_risk.synthetic import make_synthetic_panel
from rew_malnutrition_risk.triggers import DecisionProfile, evaluate_trigger

warnings.filterwarnings("ignore")


@pytest.fixture(scope="module")
def panel():
    p, _ = make_synthetic_panel(n_units=12, start="2012-01", end="2019-12", seed=1)
    return validate_panel(p)


def test_no_future_information(panel):
    """Changing anything after the issue month must not change that issue's features."""
    fb = FeatureBuilder()
    issue = pd.Timestamp("2016-06-01")
    a = fb.build(panel, issue_dates=[issue], training=False)
    p2 = panel.copy()
    future = p2["date"] > issue
    for c in ("rain_mm", "ndvi_anom", "price_anom", "conflict_events", "disease_rate",
              "seasfc_below", "gam", "sam"):
        p2.loc[future, c] = p2.loc[future, c] * 3 + 1
    b = fb.build(p2, issue_dates=[issue], training=False)
    cols = fb.feature_columns(a)
    pd.testing.assert_frame_equal(a[cols].reset_index(drop=True), b[cols].reset_index(drop=True))


def test_latency_respected(panel):
    """With survey latency 1, a survey in the issue month itself is not yet known."""
    fb = FeatureBuilder()
    u = panel[panel["gam"].notna()].iloc[5]
    a = fb.build(panel, issue_dates=[u["date"]], training=False)
    row = a[(a["unit_id"] == u["unit_id"]) & (a["horizon"] == 1)].iloc[0]
    assert not np.isclose(row["last_y"], logit(u["gam"])) or row["months_since_obs"] >= 1


def test_quantiles_monotone_and_probabilities_valid(panel):
    fb = FeatureBuilder()
    X = fb.build(panel)
    cols = fb.feature_columns(X)
    tr, ca = X.iloc[: int(0.8 * len(X))], X.iloc[int(0.8 * len(X)):]
    qf = QuantileForecaster(max_iter=60).fit(tr[cols], tr["y"].values, X_cal=ca[cols],
                                             y_cal=ca["y"].values)
    Q = qf.predict_quantiles(ca[cols])
    assert np.all(np.diff(Q, axis=1) >= 0)
    p10, p15 = prob_exceed(Q, 0.10), prob_exceed(Q, 0.15)
    assert np.all((p15 >= 0) & (p15 <= 1)) and np.all(p10 >= p15 - 1e-12)


def test_cdf_and_sampling_consistent():
    Q = np.array([[-2.0, -1.6, -1.2, -1.0, -0.8, -0.4, 0.0]])
    assert np.isclose(quantiles_to_cdf(Q, -1.0)[0], 0.5)
    S = sample_from_quantiles(Q, 40000, rng=0)
    emp = np.quantile(S[0], QUANTILES)
    assert np.allclose(emp, Q[0], atol=0.05)


def test_caseload_formula():
    r = caseload_samples(np.full(5000, 0.02), 10000, months=12, K=2.6, K_logsd=1e-6,
                         coverage=0.5, coverage_sd=1e-6, rng=0)
    assert np.isclose(r["cases"][50], 10000 * 0.02 * 2.6, rtol=1e-3)
    assert np.isclose(r["admissions"][50], 10000 * 0.02 * 2.6 * 0.5, rtol=1e-3)
    assert np.isclose(rutf_cartons(100, buffer=0.2), 120)


def test_incidence_factor_recovered():
    rng = np.random.default_rng(0)
    N = rng.uniform(1e4, 5e4, 40)
    P = rng.uniform(0.01, 0.05, 40)
    c = np.full(40, 0.5)
    A = rng.poisson(N * P * 4.0 * c)
    k = calibrate_incidence_factor(A, P, N, c, rng=0)
    assert abs(k["K"] - 4.0) < 0.15 and k["K_lo"] < k["K"] < k["K_hi"]
    assert k["K_hi"] - k["K_lo"] < 0.5


def test_trigger_value_perfect_and_cost_loss():
    prof = DecisionProfile("t", "a", 3, "gam", 0.15, 1.0, 4.0)
    ev = np.array([1, 0, 0, 1, 0, 0, 0, 1], bool)
    perfect = evaluate_trigger(ev.astype(float), ev, prof, thresholds=[0.5])
    assert np.isclose(perfect["value"].iloc[0], 1.0)
    assert np.isclose(prof.cost_loss_ratio, 0.25)


def test_schema_rejects_percentages_and_mixed_definitions(panel):
    bad = panel.copy()
    bad.loc[bad["gam"].notna(), "gam"] *= 100
    with pytest.raises(ValueError):
        validate_panel(bad)
    mixed = panel.copy()
    idx = mixed.index[mixed["gam"].notna()][:3]
    mixed.loc[idx, "gam_definition"] = "muac"
    with pytest.raises(ValueError):
        validate_panel(mixed)


def test_adapters_roundtrip():
    s = pd.DataFrame({"unit_id": ["A", "B"], "survey_end_date": ["2020-03-14", "2020-05-02"],
                      "gam_whz": [12.5, 8.0], "sam_whz": [2.1, 1.0], "n_children": [500, 600]})
    sv = smart_surveys(s)
    assert np.isclose(sv["gam"].max(), 0.125)
    dates = pd.date_range("2014-01-01", "2020-12-01", freq="MS")
    pr = pd.DataFrame({"date": np.tile(dates, 2), "admin2": ["A"] * len(dates) + ["B"] * len(dates),
                       "commodity": "Maize", "pricetype": "Retail",
                       "price": np.r_[np.full(len(dates), 10.0), np.full(len(dates), 20.0)]})
    pa = wfp_prices(pr, "Maize")
    assert np.allclose(pa["price_anom"].dropna(), 0.0)
    ac = acled_counts(pd.DataFrame({"event_date": ["2020-03-01", "2020-03-09"],
                                    "event_type": ["Battles", "Protests"], "admin2": ["A", "A"]}))
    assert ac["conflict_events"].tolist() == [1]
    units = pd.DataFrame({"unit_id": ["A", "B"], "livelihood": ["pastoral", "agricultural"],
                          "pop_u5": [1000, 2000]})
    panel = assemble_panel(units, "2020-01", "2020-06", sv, ac)
    validate_panel(panel)
    assert panel["conflict_events"].sum() == 1


def test_glossary_script():
    from rew_malnutrition_risk import glossary
    js = glossary.javascript()
    assert "__TERMS__" not in js and "__PATTERNS__" not in js
    assert all(d.strip() for d in glossary.TERMS.values())
    for code in ("CRPS", "GAM", "IPC", "cover80", "crps_pp"):
        assert code in glossary.TERMS
