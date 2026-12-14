"""Decision-centred triggers.

REW starts from how an organisation actually decides (Node 1 decision mapping), then
asks which information would change that decision. This module takes one decision,
written as a :class:`DecisionProfile`, and asks of the forecasts: if the organisation
had acted whenever P(event) >= p, what would it have gained?

The cost-loss model (Murphy 1977; Richardson 2000) gives the benchmark: with a
reliable probability forecast, acting is worthwhile when p >= C/L. Lopez et al. (2020)
show that for humanitarian use the value of acting in vain must be counted
explicitly and the threshold chosen with the actors, so the profile carries an
"act-in-vain" penalty and we report the whole value curve, not just one number.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
import yaml


@dataclass
class DecisionProfile:
    name: str
    action: str
    lead_time_months: int            # months between decision and when the action bites
    event_variable: str              # 'gam' or 'sam'
    event_threshold: float           # proportion, e.g. 0.15 = IPC AMN Phase 4
    cost_of_action: float            # C, any unit (per unit area acted on)
    avoidable_loss: float            # L, loss averted by acting when the event occurs
    act_in_vain_penalty: float = 0.0  # extra cost of a false alarm (credibility, diversion)
    notes: str = ""

    @classmethod
    def from_yaml(cls, path):
        with open(path) as fh:
            d = yaml.safe_load(fh)
        return cls(**d)

    @property
    def cost_loss_ratio(self) -> float:
        return (self.cost_of_action + self.act_in_vain_penalty) / self.avoidable_loss


def _expense(act, event, C, L, P):
    # act & event: pay C (loss averted); act & no event: C + P; no act & event: L
    return np.where(act, C + np.where(event, 0.0, P), np.where(event, L, 0.0)).sum()


def evaluate_trigger(prob: np.ndarray, event: np.ndarray, profile: DecisionProfile,
                     thresholds=None) -> pd.DataFrame:
    """Contingency table and relative economic value for a range of probability triggers.

    Value V = (E_climate - E_forecast) / (E_climate - E_perfect), where the climate
    strategy is the better of always/never acting (Richardson 2000). V = 1 is a perfect
    forecast, V <= 0 means the forecast is worth no more than a fixed policy.
    """
    prob, event = np.asarray(prob, float), np.asarray(event, bool)
    C, L, P = profile.cost_of_action, profile.avoidable_loss, profile.act_in_vain_penalty
    if thresholds is None:
        thresholds = np.round(np.arange(0.05, 0.96, 0.05), 2)
    n = len(event)
    e_always = _expense(np.ones(n, bool), event, C, L, P)
    e_never = _expense(np.zeros(n, bool), event, C, L, P)
    e_clim = min(e_always, e_never)
    e_perf = _expense(event, event, C, L, P)
    rows = []
    for t in thresholds:
        act = prob >= t
        hits = int((act & event).sum())
        fa = int((act & ~event).sum())
        miss = int((~act & event).sum())
        cn = int((~act & ~event).sum())
        e = _expense(act, event, C, L, P)
        v = (e_clim - e) / (e_clim - e_perf) if e_clim > e_perf else np.nan
        rows.append({"p_trigger": t, "hits": hits, "false_alarms": fa, "misses": miss,
                     "correct_negatives": cn,
                     "hit_rate": hits / max(hits + miss, 1),
                     "false_alarm_ratio": fa / max(hits + fa, 1),
                     "value": v})
    return pd.DataFrame(rows)


def recommend_threshold(curve: pd.DataFrame, profile: DecisionProfile) -> dict:
    best = curve.loc[curve["value"].idxmax()]
    return {"decision": profile.name, "cost_loss_ratio": round(profile.cost_loss_ratio, 3),
            "best_p_trigger": float(best["p_trigger"]), "value_at_best": float(best["value"]),
            "hit_rate": float(best["hit_rate"]),
            "false_alarm_ratio": float(best["false_alarm_ratio"])}
