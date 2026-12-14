# Model card — REW malnutrition risk 0.1

**What it estimates.** The probability distribution of acute-malnutrition prevalence (GAM or SAM,
one case definition per model) among children 6–59 months in an administrative unit,
1 to 6 months after the issue month; and, from that, expected treatment caseload,
admissions and RUTF need.

**Intended use.** Support for anticipatory nutrition decisions that an organisation has
mapped explicitly (REW Node 1): pre-positioning therapeutic food, scaling treatment
sites, timing screening campaigns, and later cash transfers. Its estimates are one input
to a decision agreed in advance with the people who make it, alongside IPC acute
malnutrition analyses and field knowledge. It does not predict crises. Not intended for classifying areas (that is the IPC's role), for
individual diagnosis, or for any use where a single number replaces a survey.

**Training data required.** A unit-month panel (see `rew_malnutrition_risk/schema.py`): representative
surveys (SMART or equivalent) with sample sizes; drivers from CHIRPS, NDVI, WFP/FEWS NET
prices, ACLED, routine disease surveillance, seasonal forecasts; under-five population;
SAM admissions where available. A few hundred surveys across several years and at least
one major shock are needed before skill estimates mean much (Checchi et al. 2026).

**Method.** Gradient-boosted quantile regression on logit prevalence with issue-time
features only; split-conformal widening of the 50/80/90% intervals on the 12 months
before each test period; exceedance probabilities with normal tails beyond the 5th/95th
percentiles. Caseload by the incidence-correction method with a locally calibrated factor.
Triggers evaluated by relative economic value.

**Evaluation (synthetic demonstration only).** On the bundled simulated panel (48 units,
2010–2023, ~1,100 surveys; 2020–2023 rolling-origin backtest), CRPS was about 31% lower
than persistence and 10–19% lower than each unit's own history, from 1 to 6 months
ahead. Gains varied by year: in 2021 the model only tied unit history. Pooled 80% and 90%
intervals covered 80% and 88% of surveys, but in the simulated 2022 shock year the 80%
interval covered only 58%. **None of this is evidence about real
data.** It shows the pipeline works and that the evaluation can detect failure.

**Known limitations.**
* Tail events. The model cannot extrapolate beyond the conditions in its training data. In
  a shock without precedent (a new conflict front, an abrupt aid cut, a first-in-decades
  drought) it is likely to understate risk. Treat its probabilities there as a lower
  bound to be checked against field reports, and prefer actions that are cheap if the
  alarm proves false.
* Skill is bounded by survey sparsity and sampling error; most real panels have far fewer
  surveys than the simulation.
* Surveys are missing where insecurity is worst, so models learn least about the places
  that matter most. Report where estimates rely on old surveys (`months_since_obs`).
* Conformal guarantees assume the calibration window resembles the future; regime shifts
  (new conflict, a first-in-decades drought) break that. Adaptive conformal inference is
  the planned fix.
* The incidence factor K and programme coverage are not separately identifiable from
  admissions; calibrate and apply them as a pair.
* Unit totals are summed assuming independence between units, which understates the
  uncertainty of the total when a regional shock hits all units at once.
* Lean-season calendars in `features.py` are placeholders until replaced with FEWS NET
  livelihood-zone calendars.

**Ethics.** Risk estimates about populations in crisis can be used to deprioritise them as well
as to help them. Publish methods and skill with every product; keep humans who know the
context in the decision; do not release unit-level estimates publicly without the
agreement of the national nutrition cluster or ministry.
