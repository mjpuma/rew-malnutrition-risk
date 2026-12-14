---
title: REW malnutrition risk
---

![REW Malnutrition Risk](assets/rew-malnutrition-risk-logo.png)

Probabilistic estimates of child acute-malnutrition risk, built for decisions. Part of
Rethinking Early Warning (REW), Columbia Climate School.

For each administrative area, REW malnutrition risk estimates the probability that acute
malnutrition among children 6–59 months crosses a decision-relevant threshold 1–6 months
ahead, as ranges rather than single numbers. It turns those estimates into treatment
caseloads and therapeutic-food needs, and tests trigger rules against a decision an
organisation has actually described: who decides, how far ahead, and what acting, waiting
and a false alarm each cost.

In REW's five steps (map decisions, design triggers, watch signals, decide with people,
learn), it is mainly a tool for **designing triggers**, with what watching signals and
learning from past seasons need. See the
[Response Choice Atlas](https://mjpuma.github.io/response-choice-atlas/) for the steps.

**It does not predict crises.** Its probabilities come from conditions seen in past data,
so they are least reliable in a shock without precedent, where they are likely to
understate risk. It is meant for decisions where acting early costs little compared with
acting late, so that a choice made on its estimates is still sensible when they prove
wrong. It is one input alongside IPC analyses and people who know the context.

> **Status: research prototype (v0.1).** Tested on synthetic data only. No result here
> describes a real place.

## Read

* [Scientific basis](SCIENTIFIC_BASIS.md): what kind of model this is, the evidence for each
  input, and the gates it must pass before operational use
* [Model card](MODEL_CARD.md): intended use, data, evaluation, limitations
* [Literature](LITERATURE.md): the published work the design rests on
* [Pilot page: northern Nigeria](pilot.html): IPC phases by LGA and a sample decision card
* [Demo report](demo/report.html): a full run on synthetic data, showing the backtest,
  calibration, decision value and needs estimates

## Pilot: northern Nigeria

The first pilot covers northeast and northwest Nigeria, where the IPC analysis released on
2 December 2026 places 43 of 193 classified local government areas in acute malnutrition
Phase 3 or worse now, and projects 109 for the May–September 2027 lean season. The IPC
**[Open the pilot page](pilot.html)**: a map of the IPC phases for all 205 analysed
local government areas, now and in the IPC's projections, and a sample REW decision card
(synthetic numbers). The data and the scripts that build them are in
[`data/nigeria`](https://github.com/mjpuma/rew-malnutrition-risk/tree/main/data/nigeria).

## Method in brief

Gradient-boosted quantile regression on survey prevalence, with features restricted to what
would have been known at the time of issue, calibrated by split conformal prediction and
scored by rolling-origin backtest against persistence and each area's own history.
Caseloads follow standard incidence-correction practice; triggers are judged by their
economic value for the stated decision.

## Code

[github.com/mjpuma/rew-malnutrition-risk](https://github.com/mjpuma/rew-malnutrition-risk) ·
MIT licence · Contact: Michael J. Puma, Center for Climate Systems Research, Columbia
Climate School
