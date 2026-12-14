"""From prevalence forecasts to programme caseload and supply needs.

Multiplying a predicted rate by population gives prevalent cases only. Prevalence
counts the children malnourished *on the day of a survey*; treatment programmes need the number who will become malnourished
over a period (prevalent + incident cases), and supply planners need how many of
those will be admitted. Standard planning practice:

    caseload(period) = N_6-59m x P x (1 + J x months/12)

where J is the prevalence-to-incidence conversion factor; for 12 months this is the
familiar N x P x K with K = 1 + J. The default K = 2.6 (J = 1.6) is the widely used
global value, but Dale et al. (2017) and Bulti et al. (2017) show that local values
vary widely, and that the default can badly underestimate SAM caseload. Estimate K
locally with :func:`calibrate_incidence_factor` whenever admissions data exist.

Expected admissions = caseload x programme coverage. RUTF need = SAM admissions x
cartons per treated child (UNICEF: one 150-sachet carton is usually enough for a
full course) x (1 + pipeline buffer).
"""
from __future__ import annotations

import numpy as np


def caseload_samples(prev_samples: np.ndarray, pop_u5: float, months: int = 12,
                     K: float = 2.6, K_logsd: float = 0.25, coverage: float = 0.5,
                     coverage_sd: float = 0.1, rng=None) -> dict:
    """Monte Carlo caseload, admissions and uncertainty for one unit.

    prev_samples : draws of prevalence (proportion) at the start of the period.
    K, K_logsd   : 12-month incidence correction factor and its log-scale uncertainty.
    coverage     : expected programme coverage (share of cases admitted).
    """
    rng = np.random.default_rng(rng)
    prev = np.asarray(prev_samples, float)
    n = prev.size
    Ks = np.exp(rng.normal(np.log(K), K_logsd, n))
    J = Ks - 1
    cov = np.clip(rng.normal(coverage, coverage_sd, n), 0.01, 1.0)
    cases = pop_u5 * prev * (1 + J * months / 12)
    adm = cases * cov
    pct = lambda a: {p: float(np.percentile(a, p)) for p in (5, 25, 50, 75, 95)}  # noqa: E731
    return {"cases": pct(cases), "admissions": pct(adm), "cases_draws": cases,
            "admissions_draws": adm}


def rutf_cartons(sam_admissions, cartons_per_child: float = 1.0, buffer: float = 0.2):
    """Cartons of RUTF (150 x 92 g sachets) including a pipeline buffer."""
    return np.asarray(sam_admissions) * cartons_per_child * (1 + buffer)


def calibrate_incidence_factor(admissions_12m: np.ndarray, prevalence: np.ndarray,
                               pop_u5: np.ndarray, coverage: np.ndarray,
                               n_boot: int = 2000, rng=None) -> dict:
    """Estimate the local 12-month factor K from observed admissions.

    K_hat = sum(A) / sum(c x N x P) across units (ratio estimator, Dale et al. 2017
    style), with a unit-level bootstrap interval. Inputs are arrays over units.
    """
    rng = np.random.default_rng(rng)
    A = np.asarray(admissions_12m, float)
    D = np.asarray(coverage, float) * np.asarray(pop_u5, float) * np.asarray(prevalence, float)
    ok = np.isfinite(A) & np.isfinite(D) & (D > 0)
    A, D = A[ok], D[ok]
    k = A.sum() / D.sum()
    idx = rng.integers(0, len(A), size=(n_boot, len(A)))
    boot = A[idx].sum(1) / D[idx].sum(1)
    return {"K": float(k), "K_lo": float(np.percentile(boot, 5)),
            "K_hi": float(np.percentile(boot, 95)), "n_units": int(len(A))}
