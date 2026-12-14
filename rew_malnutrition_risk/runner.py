"""One run = backtest + forecast issue + caseload + trigger check + report.

A run reads a tidy unit-month panel and writes plain CSV/JSON outputs with full
provenance (data hash, versions, parameters). It can be called from a CLI, a notebook,
a scheduler, or a web service (e.g. ew4action.org).
"""
from __future__ import annotations

import hashlib
import json
import platform
import warnings
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import sklearn

from . import __version__
from .caseload import calibrate_incidence_factor, caseload_samples, rutf_cartons
from .evaluate import backtest, reliability, score, survey_weights
from .features import FeatureBuilder, expit
from .model import QUANTILES, QuantileForecaster, prob_exceed, sample_from_quantiles
from .report import write_report
from .schema import validate_panel
from .synthetic import make_synthetic_panel
from .triggers import DecisionProfile, evaluate_trigger, recommend_threshold

DEFAULTS = {
    "run_id": None,
    "panel": "synthetic",          # path to CSV, or "synthetic"
    "test_years": None,            # default: last 4 full years
    "horizons": [1, 2, 3, 4, 5, 6],
    "profile": None,               # path to a DecisionProfile YAML
    "coverage": 0.55,              # programme coverage (SQUEAC/SLEAC estimate)
    "coverage_sd": 0.10,
    "caseload_months": 6,
    "rutf_buffer": 0.2,
    "out_dir": "rew_malnutrition_risk_output",
    "seed": 0,
}

DEFAULT_PROFILE = DecisionProfile(
    name="Pre-position RUTF for a critical malnutrition season",
    action="Order and pre-position RUTF and add outpatient treatment sites",
    lead_time_months=3, event_variable="gam", event_threshold=0.15,
    cost_of_action=1.0, avoidable_loss=5.0, act_in_vain_penalty=0.25,
    notes="Illustrative costs. Replace with the organisation's own decision map (REW Node 1).")


def _hash(df: pd.DataFrame) -> str:
    return hashlib.sha256(pd.util.hash_pandas_object(df, index=False).values.tobytes()
                          ).hexdigest()[:16]


def run(config: dict) -> dict:
    warnings.filterwarnings("ignore", category=RuntimeWarning)
    cfg = {**DEFAULTS, **(config or {})}
    out = Path(cfg["out_dir"])
    out.mkdir(parents=True, exist_ok=True)
    run_id = cfg["run_id"] or datetime.now(timezone.utc).strftime("run-%Y%m%dT%H%M%SZ")
    synthetic = cfg["panel"] == "synthetic"
    truth = None
    if synthetic:
        panel, truth = make_synthetic_panel(seed=cfg["seed"] + 7)
    else:
        panel = pd.read_csv(cfg["panel"], parse_dates=["date"])
    panel = validate_panel(panel)
    profile = DecisionProfile.from_yaml(cfg["profile"]) if cfg["profile"] else DEFAULT_PROFILE
    last = panel["date"].max()
    test_years = cfg["test_years"] or list(range(last.year - 3, last.year + 1))

    # ---- 1. backtest (GAM) -------------------------------------------------------
    fb = FeatureBuilder(horizons=tuple(cfg["horizons"]), target="gam")
    bt = backtest(panel, fb, test_years)
    s_h = score(bt, by="horizon")
    s_all = score(bt.assign(all="all"), by="all")
    rel = reliability(bt, thr=int(round(profile.event_threshold * 100)))

    # ---- 2. trigger evaluation at the profile's lead time ----------------------------
    thr = int(round(profile.event_threshold * 100))
    sub = bt[bt["horizon"] == profile.lead_time_months]
    ev = sub["y_obs"].values >= profile.event_threshold
    curves = {m: evaluate_trigger(sub[f"{m}_p{thr}"].values, ev, profile)
              for m in ("model", "persistence", "climatology")}
    rec = recommend_threshold(curves["model"], profile)

    # ---- 3. final models on all data, issue forecast from the last month ---------------
    models = {}
    for tgt in ("gam", "sam"):
        fbt = FeatureBuilder(horizons=tuple(cfg["horizons"]), target=tgt)
        X = fbt.build(panel, training=True)
        cols = fbt.feature_columns(X)
        cut = X["target_date"].max() - pd.DateOffset(months=12)
        tr, ca = X[X["target_date"] <= cut], X[X["target_date"] > cut]
        qf = QuantileForecaster().fit(tr[cols], tr["y"].values, sample_weight=survey_weights(tr),
                                      X_cal=ca[cols], y_cal=ca["y"].values)
        Xf = fbt.build(panel, issue_dates=[last], training=False)
        models[tgt] = (qf, Xf, cols, X)
    qf, Xf, cols, Xtrain = models["gam"]
    Qg = qf.predict_quantiles(Xf[cols])
    fc = Xf[["unit_id", "livelihood", "issue_date", "target_date", "horizon"]].copy()
    for j, q in enumerate(QUANTILES):
        fc[f"gam_q{int(q*100):02d}"] = expit(Qg[:, j])
    fc[f"p_gam_ge_{thr}"] = prob_exceed(Qg, profile.event_threshold)
    importance = qf.feature_importance(Xtrain[cols].iloc[-1500:], Xtrain["y"].values[-1500:])

    # ---- 4. local K, caseload and RUTF ---------------------------------------------
    win = panel[panel["date"] > last - pd.DateOffset(months=12)]
    prev_win = panel[panel["date"] > last - pd.DateOffset(months=24)]
    agg = win.groupby("unit_id").agg(adm=("sam_admissions", "sum"), pop=("pop_u5", "last"))
    agg["sam_prev"] = prev_win.groupby("unit_id")["sam"].mean()
    k_cal = calibrate_incidence_factor(agg["adm"], agg["sam_prev"], agg["pop"],
                                       np.full(len(agg), cfg["coverage"]), rng=cfg["seed"])
    k_logsd = max(np.log(k_cal["K_hi"] / k_cal["K_lo"]) / (2 * 1.645), 0.05)

    qs, Xs, cols_s, _ = models["sam"]
    Qs = qs.predict_quantiles(Xs[cols_s])
    h1 = (Xs["horizon"] == 1).values
    S = expit(sample_from_quantiles(Qs[h1], 2000, rng=cfg["seed"]))
    rows, tot_adm = [], 0
    pg = fc[fc["horizon"] == profile.lead_time_months].set_index("unit_id")
    for i, (uid, pop) in enumerate(zip(Xs.loc[h1, "unit_id"], Xs.loc[h1, "pop_u5"])):
        cl = caseload_samples(S[i], pop, months=cfg["caseload_months"], K=k_cal["K"],
                              K_logsd=k_logsd, coverage=cfg["coverage"],
                              coverage_sd=cfg["coverage_sd"], rng=cfg["seed"] + i)
        tot_adm = tot_adm + cl["admissions_draws"]
        p_ev = float(pg.loc[uid, f"p_gam_ge_{thr}"])
        rows.append({
            "unit": uid, "SAM prev. now (%)": 100 * float(np.median(S[i])),
            f"P(GAM≥{thr}% in {profile.lead_time_months} mo)": p_ev,
            "trigger": "ACT" if p_ev >= rec["best_p_trigger"] else
                       ("watch" if p_ev >= rec["best_p_trigger"] / 2 else "-"),
            "SAM admissions p50": cl["admissions"][50],
            "SAM admissions p90 range": f"{cl['admissions'][5]:,.0f}–{cl['admissions'][95]:,.0f}",
            "RUTF cartons p50": float(rutf_cartons(cl["admissions"][50], buffer=cfg["rutf_buffer"])),
            "RUTF cartons p95": float(rutf_cartons(cl["admissions"][95], buffer=cfg["rutf_buffer"])),
        })
    cl_tbl = pd.DataFrame(rows).sort_values(f"P(GAM≥{thr}% in {profile.lead_time_months} mo)",
                                            ascending=False)
    total = {"unit": "TOTAL (draws summed, independence assumed)",
             "SAM admissions p50": float(np.percentile(tot_adm, 50)),
             "SAM admissions p90 range": f"{np.percentile(tot_adm, 5):,.0f}–{np.percentile(tot_adm, 95):,.0f}",
             "RUTF cartons p50": float(rutf_cartons(np.percentile(tot_adm, 50), buffer=cfg["rutf_buffer"])),
             "RUTF cartons p95": float(rutf_cartons(np.percentile(tot_adm, 95), buffer=cfg["rutf_buffer"]))}
    cl_tbl = pd.concat([cl_tbl, pd.DataFrame([total])], ignore_index=True)

    # ---- 5. write outputs ---------------------------------------------------------
    bt.to_csv(out / "backtest_predictions.csv", index=False)
    s_h.to_csv(out / "backtest_scores_by_horizon.csv", index=False)
    rel.to_csv(out / "reliability.csv", index=False)
    pd.concat([c.assign(method=m) for m, c in curves.items()]).to_csv(
        out / "trigger_value_curves.csv", index=False)
    fc.to_csv(out / "risk_outlook.csv", index=False)
    cl_tbl.to_csv(out / "caseload_and_supply.csv", index=False)
    meta = {
        "run_id": run_id, "created_utc": datetime.now(timezone.utc).isoformat(),
        "package": f"rew-malnutrition-risk {__version__}", "python": platform.python_version(),
        "sklearn": sklearn.__version__, "synthetic_data": synthetic,
        "panel_sha256_16": _hash(panel), "issue_month": str(last.date()),
        "config": {k: v for k, v in cfg.items()}, "decision_profile": profile.__dict__,
        "recommended_trigger": rec, "incidence_factor": k_cal,
        "conformal_corrections_logit": {str(k): v for k, v in qf.corrections_.items()},
        "backtest_summary": s_all.drop(columns=["all"]).to_dict(orient="records"),
    }
    (out / "run_metadata.json").write_text(json.dumps(meta, indent=2, default=str))
    fc_view = fc[fc["horizon"].isin([1, 3, 6])][["unit_id", "horizon", "gam_q10", "gam_q50",
                                                 "gam_q90", f"p_gam_ge_{thr}"]]
    write_report(out / "report.html",
                 title="REW malnutrition risk: run report",
                 notes=(f"Run <code>{run_id}</code>, issue month {last:%B %Y}, "
                        f"{panel['unit_id'].nunique()} units, "
                        f"{int(panel['gam'].notna().sum())} surveys. Backtest years: "
                        f"{', '.join(map(str, test_years))}."),
                 scores_h=s_h, scores_all=s_all, bt=bt, truth=truth, curves=curves,
                 profile=profile, rec=rec, forecast_tbl=fc_view, caseload_tbl=cl_tbl,
                 k_cal=k_cal, importance=importance, synthetic=synthetic)
    return meta
