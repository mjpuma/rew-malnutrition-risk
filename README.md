<p align="center"><img src="assets/rew-malnutrition-risk-logo.png" width="700" alt="REW Malnutrition Risk: an arm-circumference tape around a widening risk band crossing an alert threshold"></p>

# REW malnutrition risk

Probabilistic estimates of child acute-malnutrition risk, built for decisions, from Rethinking
Early Warning (REW). Site: https://mjpuma.github.io/rew-malnutrition-risk/ ·
[northern Nigeria pilot page](https://mjpuma.github.io/rew-malnutrition-risk/pilot.html)

For each administrative unit, the package estimates the probability that acute malnutrition
crosses decision-relevant thresholds 1–6 months ahead, with ranges rather than single numbers.
It turns those estimates into treatment caseloads and RUTF needs, and tests trigger rules
against a decision an organisation has actually mapped.

> **Status: research prototype (v0.1).** Everything here has been run and tested on
> **synthetic data only** (`rew_malnutrition_risk/synthetic.py`). The data adapters follow the published
> export formats but have not yet been run on real downloads. Treat every number in the
> demo report as a test of the machinery, not a finding.

**What it does not do.** It does not predict crises. Its probabilities come from the
conditions seen in the data it was fitted on, so they are least reliable where they matter
most: a new conflict front, an abrupt aid cut, a shock with no precedent in the record. In
such conditions it is likely to understate risk. It is meant for decisions where acting
early costs little compared with acting late, so that a choice made on its estimates is
still sensible when they prove wrong, and it is one input alongside IPC analyses and people
who know the context.

## Scientific basis

**This is a statistical model.** It learns associations between observed drivers and
surveyed malnutrition prevalence. It does not represent physiology, energy balance,
disease transmission or household economies, and it does not establish causation. The
inputs are chosen because published work places them on causal pathways to wasting, but
the model itself only uses them as predictors. Mechanistic alternatives are discussed in
`docs/SCIENTIFIC_BASIS.md` (section 3b).

The model is built from the published literature, not from any earlier model's code:

* **Causal structure:** inputs are proxies for the immediate, underlying and enabling
  determinants of wasting in UNICEF's 2020 conceptual framework (diets, illness, food
  access, services, livelihoods, conflict, climate).
* **Predictors and their evidence:** seasonality, disease, livelihood and recent survey
  levels have strong support; prices and vegetation moderate; conflict and rainfall mixed.
  High temperature and humanitarian response are included as optional inputs because the
  literature shows they matter.
* **Statistical design:** follows the sub-national acute-malnutrition forecasting studies
  (Somalia, South Sudan, Kenya, Sub-Saharan Africa), adding calibrated probabilities and
  ranges, which those studies mostly lack.
* **Caseload and decisions:** incidence-corrected caseload methods (Dale et al. 2017; Bulti
  et al. 2017) and cost-loss evaluation for humanitarian triggers (Lopez et al. 2020).

Details, the evidence strength for each input, and the conditions for operational use:
[`docs/SCIENTIFIC_BASIS.md`](docs/SCIENTIFIC_BASIS.md). Annotated references:
[`docs/LITERATURE.md`](docs/LITERATURE.md). Limits and intended use:
[`docs/MODEL_CARD.md`](docs/MODEL_CARD.md).

## Design principles

| Principle | How it is implemented |
|---|---|
| Real lead time | Only data published by the issue month, with a reporting latency per source; a unit test fails if any future value changes a feature |
| Honest uncertainty | Seven conditional quantiles, conformally calibrated on a later window; event probabilities for IPC Acute Malnutrition thresholds |
| Admin units, not pixels | Surveys and IPC acute malnutrition analyses classify administrative areas; outputs match that resolution |
| Caseload, not prevalence | Prevalent + incident cases with a locally calibrated factor, programme coverage, RUTF cartons |
| One case definition per model | WHZ- and MUAC-based GAM are never mixed |
| Beat the baselines | Rolling-origin backtest against persistence and each unit's own history |
| Tied to a decision | Relative economic value of each trigger threshold for a stated decision profile |
| Robust to being wrong | Triggers are judged on what acting and not acting cost, which favours actions that are cheap relative to the loss they guard against |

## How it fits REW's five nodes

REW works in five steps: map decisions, design triggers, watch signals, decide with
people, learn ([Response Choice Atlas](https://mjpuma.github.io/response-choice-atlas/)).
This package is mainly a **Node 2** tool, with the machinery Nodes 3 and 5 need.

* **Node 1 — map decisions** supplies a *decision profile*
  (`examples/profiles/rutf_prepositioning.yaml`): the action, its lead time, the event that
  justifies it, and what acting, waiting and a false alarm each cost. Profiles correspond
  to the response types in the atlas.
* **Node 2 — design triggers** is the core: for a profile, it estimates the probability of
  the event at the profile's lead time and reports what each probability threshold would
  have been worth in past seasons (hit rate, false alarms, relative economic value), so the
  threshold is chosen with the organisation, not for it.
* **Node 3 — watch signals:** the data adapters and a monthly run produce the risk outlook,
  caseload and supply needs, and whether the agreed trigger is met (the decision card).
* **Node 4 — decide, with people:** the card is evidence for analysts to review. Nothing
  here acts automatically.
* **Node 5 — learn:** the rolling-origin backtest and the shadow run score past estimates
  and triggers against what happened, which is how triggers get adjusted.

## Quick start

```bash
pip install -e .            # numpy, pandas, scipy, scikit-learn, matplotlib, pyyaml
python -m rew_malnutrition_risk demo --out demo_output    # ~1-2 minutes on a laptop; SYNTHETIC data
open demo_output/report.html
pytest -q                   # includes a no-lookahead (leakage) test
```

For real data, build a panel with `rew_malnutrition_risk.adapters` (SMART summary tables, HDX WFP prices,
ACLED, DHIS2 admissions, zonal CHIRPS/NDVI), save it as CSV, then:

```bash
python -m rew_malnutrition_risk run --config examples/config.json
```

Outputs: `risk_outlook.csv`, `caseload_and_supply.csv`, `backtest_*.csv`,
`trigger_value_curves.csv`, `reliability.csv`, `report.html`, and `run_metadata.json` (data
hash, versions, parameters, calibration corrections).

## Method in one paragraph

Each training row is a (unit, issue month, horizon) triple whose target month has a survey.
Features are built from what was published by the issue month: standardised rainfall
(1–12 months, no-lookahead baseline), temperature and NDVI anomalies, staple-price anomalies
vs. the 5-year same-month median, conflict events and their trend, disease incidence,
humanitarian assistance coverage, seasonal rainfall forecasts, IPC phase, the last released
survey and its age, the unit's history, livelihood type, and the target month's season.
Seven quantile models (5th–95th percentile) of logit prevalence are fitted with histogram
gradient boosting, weighted by survey size. The 50/80/90% intervals are widened by
split-conformal corrections estimated on the 12 months before the test period, separately
for short, medium and long leads. Caseload is N × P × (1 + J × months/12), with K = 1 + J
estimated from admissions where possible.

## Package layout

```
rew_malnutrition_risk/schema.py      panel definition and validation
rew_malnutrition_risk/adapters.py    source exports -> panel
rew_malnutrition_risk/features.py    issue-time features with reporting latencies
rew_malnutrition_risk/model.py       quantile GBM + conformal calibration; baselines; CDF/sampling
rew_malnutrition_risk/evaluate.py    rolling-origin backtest, CRPS, coverage, Brier, reliability
rew_malnutrition_risk/caseload.py    caseload, admissions, RUTF; local incidence factor
rew_malnutrition_risk/triggers.py    decision profiles, cost-loss value curves
rew_malnutrition_risk/runner.py      one run end to end
rew_malnutrition_risk/report.py      HTML report
rew_malnutrition_risk/glossary.py    term definitions shown as bubbles in the report and on the site
rew_malnutrition_risk/synthetic.py   simulated panel for tests and demos
data/nigeria/                        IPC acute malnutrition phases and GRID3 boundaries by LGA, Nigeria pilot
docs/                                project site (GitHub Pages), incl. the pilot page
```

## Next steps

1. Assemble a real panel for the northern Nigeria pilot (`data/nigeria/` holds the IPC
   labels and benchmark) and rerun the backtest; publish the skill table
   whatever it shows (gate 1 in SCIENTIFIC_BASIS.md).
2. Add SAM admissions (DHIS2) as a monthly target, as in Tadesse et al. (2025); it is denser
   than surveys and closer to the supply decision.
3. Adaptive conformal calibration for shock years; spatial blocking in the backtest.
4. Replace placeholder lean-season calendars with FEWS NET livelihood-zone calendars.
5. Run prospectively in shadow mode for a full seasonal cycle before any trigger is live.

## License

Code: MIT. The IPC data in `data/nigeria/` are the IPC's and the boundaries are GRID3's
(CC BY 4.0); see that folder's README for source and credit.
