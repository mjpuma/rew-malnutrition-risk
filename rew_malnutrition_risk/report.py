"""Static HTML report of a backtest and a forecast issue (figures + table views)."""
from __future__ import annotations

import base64
import html
import io

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from .glossary import html_snippet
from .features import expit  # noqa: E402

# Validated categorical order (blue, orange, aqua); identity is also carried by direct
# labels because orange and aqua sit below 3:1 contrast on white.
COLORS = {"model": "#257de0", "persistence": "#f47230", "climatology": "#00b894"}
LABELS = {"model": "REW malnutrition risk", "persistence": "Persistence", "climatology": "Unit history"}
INK, INK2, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
BLUES = ["#c6dcf7", "#84b9f3", "#257de0"]  # sequential bands, outer -> inner


def _style(ax, title, xlabel, ylabel):
    ax.set_title(title, loc="left", fontsize=11, color=INK, pad=10)
    ax.set_xlabel(xlabel, color=INK2, fontsize=9)
    ax.set_ylabel(ylabel, color=INK2, fontsize=9)
    ax.grid(axis="y", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(AXIS)
    ax.tick_params(colors=INK2, labelsize=8, length=0)


def _png(fig) -> str:
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=150, bbox_inches="tight")
    plt.close(fig)
    return base64.b64encode(buf.getvalue()).decode()


def fig_skill_by_horizon(scores: pd.DataFrame) -> str:
    fig, ax = plt.subplots(figsize=(6.4, 3.4))
    for m in ("model", "persistence", "climatology"):
        s = scores[scores["method"] == m].sort_values("horizon")
        ax.plot(s["horizon"], s["crps_pp"], color=COLORS[m], lw=2, marker="o", ms=5,
                label=LABELS[m])
        ax.annotate(LABELS[m], (s["horizon"].iloc[-1], s["crps_pp"].iloc[-1]),
                    xytext=(8, 0), textcoords="offset points", va="center", fontsize=8,
                    color=INK)
    ax.set_xlim(0.7, 7.2)
    ax.set_ylim(bottom=0)
    _style(ax, "Forecast error by lead time (lower is better)", "Lead time (months)",
           "CRPS (percentage points)")
    ax.legend(frameon=False, fontsize=8, loc="lower left", labelcolor=INK2)
    return _png(fig)


def fig_coverage(scores_all: pd.DataFrame) -> str:
    fig, ax = plt.subplots(figsize=(4.6, 3.4))
    nominal = [0.5, 0.8, 0.9]
    ax.plot([0.4, 1], [0.4, 1], color=AXIS, lw=1, ls="--")
    ax.annotate("perfect calibration", (0.93, 0.95), fontsize=7, color=INK2, ha="right")
    for k, m in enumerate(("model", "persistence", "climatology")):
        r = scores_all[scores_all["method"] == m].iloc[0]
        emp = [r["cover50"], r["cover80"], r["cover90"]]
        ax.plot(np.array(nominal) + (k - 1) * 0.008, emp, color=COLORS[m], marker="o",
                ms=6, lw=0, label=LABELS[m], markeredgecolor="white", markeredgewidth=1.5)
    ax.set_xlim(0.4, 1)
    ax.set_ylim(0.4, 1)
    _style(ax, "Do the intervals hold?", "Nominal interval coverage",
           "Share of surveys inside interval")
    ax.legend(frameon=False, fontsize=8, loc="upper left", labelcolor=INK2)
    return _png(fig)


def fig_fan(bt: pd.DataFrame, unit: str, horizon: int, truth: pd.DataFrame | None) -> str:
    g = bt[(bt["unit_id"] == unit) & (bt["horizon"] == horizon)].sort_values("target_date")
    fig, ax = plt.subplots(figsize=(6.4, 3.4))
    if truth is not None:
        t = truth[(truth["unit_id"] == unit) &
                  (truth["date"] >= bt["target_date"].min())].sort_values("date")
        ax.plot(t["date"], 100 * t["gam_true"], color=INK2, lw=1.2,
                label="Simulated true prevalence")
    Q = expit(g[[c for c in g.columns if c.startswith("model_q")]].values) * 100
    x = g["target_date"]
    for (lo, hi), col, lab in (((0, 6), BLUES[0], "90% interval"),
                               ((1, 5), BLUES[1], "80% interval")):
        ax.vlines(x, Q[:, lo], Q[:, hi], color=col, lw=7, label=lab)
    ax.scatter(x, Q[:, 3], color=BLUES[2], s=22, zorder=3, label="Median forecast",
               edgecolor="white", linewidth=1)
    ax.scatter(x, 100 * g["y_obs"], color=INK, marker="x", s=30, zorder=4,
               label="Survey estimate")
    ax.axhline(15, color=AXIS, lw=1, ls="--")
    ax.annotate("15% (IPC AMN Phase 4)", (1.0, 15), xycoords=("axes fraction", "data"),
                xytext=(4, 0), textcoords="offset points", fontsize=7, color=INK2,
                va="center")
    _style(ax, f"{unit}: forecasts issued {horizon} months ahead",
           "Target month", "GAM prevalence (%)")
    ax.legend(frameon=False, fontsize=7, ncol=3, loc="upper center",
              bbox_to_anchor=(0.5, -0.2), labelcolor=INK2)
    ax.set_ylim(bottom=0)
    return _png(fig)


def fig_value(curves: dict, cl_ratio: float) -> str:
    fig, ax = plt.subplots(figsize=(6.4, 3.4))
    for m, c in curves.items():
        ax.plot(c["p_trigger"], c["value"].clip(lower=-0.5), color=COLORS[m], lw=2,
                label=LABELS[m])
    ax.axvline(cl_ratio, color=AXIS, lw=1, ls="--")
    ax.annotate(f"cost/loss = {cl_ratio:.2f}", (cl_ratio, -0.45), xytext=(4, 0),
                textcoords="offset points", fontsize=7, color=INK2)
    ax.axhline(0, color=AXIS, lw=1)
    ax.set_ylim(-0.5, 1)
    _style(ax, "Value of acting on the risk estimates, by probability trigger",
           "Act when P(event) is at least", "Relative economic value")
    ax.legend(frameon=False, fontsize=8, loc="upper right", labelcolor=INK2)
    return _png(fig)


def _table(df: pd.DataFrame, floatfmt="{:.3f}") -> str:
    return df.to_html(index=False, border=0, classes="t",
                      float_format=lambda v: floatfmt.format(v))


def write_report(path, *, title, notes, scores_h, scores_all, bt, truth, curves,
                 profile, rec, forecast_tbl, caseload_tbl, k_cal, importance,
                 synthetic: bool):
    fan_unit = (bt.groupby("unit_id")["y_obs"].max().sort_values().index[-1])
    imgs = {
        "skill": fig_skill_by_horizon(scores_h),
        "cov": fig_coverage(scores_all),
        "fan": fig_fan(bt, fan_unit, profile.lead_time_months, truth),
        "value": fig_value(curves, profile.cost_loss_ratio),
    }
    banner = ("<div class='banner'>SYNTHETIC DATA — every number on this page comes "
              "from simulated data generated by <code>rew_malnutrition_risk.synthetic</code>. It "
              "demonstrates and tests the method; it says nothing about any real place."
              "</div>") if synthetic else ""
    img = lambda k: f"<img src='data:image/png;base64,{imgs[k]}' alt=''>"  # noqa: E731
    sh = scores_h[["horizon", "method", "n", "crps_pp", "mae_median_pp", "cover80",
                   "cover90", "brier15", "crpss_vs_persistence", "crpss_vs_climatology"]]
    body = f"""<!DOCTYPE html><html><head><meta charset='utf-8'><title>{html.escape(title)}</title>
<style>
body{{font:14px/1.5 system-ui,-apple-system,Segoe UI,sans-serif;color:#191919;max-width:980px;margin:2rem auto;padding:0 1rem;background:#f9f9f9}}
h1{{font-size:1.5rem}} h2{{font-size:1.15rem;margin-top:2rem}}
.card{{background:#fff;border:1px solid rgba(11,11,11,.1);border-radius:8px;padding:1rem;margin:1rem 0}}
img{{max-width:100%}} .banner{{background:#fff4d6;border:1px solid #f2a600;padding:.6rem .9rem;border-radius:6px;font-weight:600}}
table.t{{border-collapse:collapse;font-size:12px;margin:.5rem 0}} table.t th,table.t td{{padding:3px 8px;border-bottom:1px solid #e7e7e7;text-align:right}}
table.t th{{color:#666}} details summary{{cursor:pointer;color:#666}} code{{font-size:12px}}
</style></head><body data-glossary='block'>
<h1>{html.escape(title)}</h1>{banner}
<p>{notes}</p>
<h2>1. Forecast skill (rolling-origin backtest)</h2>
<div class='card'>{img('skill')}{img('cov')}
<details><summary>Table view</summary>{_table(sh)}</details>
<p>CRPS is the continuous ranked probability score: the error of the whole forecast
distribution, in percentage points of prevalence. CRPSS is skill relative to a baseline
(0 = no better, 1 = perfect). Coverage compares intervals with survey estimates, which
themselves carry sampling error.</p></div>
<div class='card'>{img('fan')}</div>
<h2>2. Decision: {html.escape(profile.name)}</h2>
<div class='card'><p><b>Action:</b> {html.escape(profile.action)}. <b>Event:</b>
{profile.event_variable.upper()} &ge; {profile.event_threshold:.0%} at a lead of
{profile.lead_time_months} months. <b>Cost/loss</b> (incl. act-in-vain penalty):
{profile.cost_loss_ratio:.2f}.</p>{img('value')}
<p>Recommended trigger: act when P(event) &ge; <b>{rec['best_p_trigger']:.2f}</b>
(value {rec['value_at_best']:.2f}, hit rate {rec['hit_rate']:.0%}, false-alarm ratio
{rec['false_alarm_ratio']:.0%}). Agree this threshold with the organisation; the
curve shows how much value is lost by choosing a more cautious or more aggressive one.</p>
<details><summary>Table view</summary>{''.join(f'<h4>{LABELS[m]}</h4>' + _table(c) for m, c in curves.items())}</details></div>
<h2>3. Current risk outlook and programme needs</h2>
<div class='card'><p>Local incidence factor K estimated from admissions:
<b>{k_cal['K']:.2f}</b> (90% CI {k_cal['K_lo']:.2f}–{k_cal['K_hi']:.2f}, {k_cal['n_units']} units)
versus the default 2.6.</p>
{_table(caseload_tbl, '{:,.0f}')}
<details><summary>Prevalence outlook by unit and lead time</summary>{_table(forecast_tbl)}</details></div>
<h2>4. What drives the median estimate</h2>
<div class='card'><p>Permutation importance (increase in absolute error when a feature is shuffled).</p>
{_table(importance.head(15).rename_axis('feature').reset_index(name='importance'), '{:.4f}')}</div>
<p style='color:#666;font-size:12px'>Underlined terms: hover, focus or tap for a definition.</p>
{html_snippet()}
</body></html>"""
    with open(path, "w") as fh:
        fh.write(body)
