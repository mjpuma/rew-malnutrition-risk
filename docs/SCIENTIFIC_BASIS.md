# Scientific basis, strength of evidence, and readiness for operational use

## 1. What kind of model this is

REW malnutrition risk is a **statistical model of the risk to a population outcome**: the
probability distribution of acute-malnutrition prevalence (wasting and/or nutritional
oedema) among children 6–59 months in an administrative area, a few months ahead. It is not a mechanistic model of child growth,
and it does not identify causal effects. Its scientific basis has two parts, and they
need to be judged separately:

1. **Causal plausibility.** Every input should sit on a recognised causal pathway to
   wasting, so the model is learning signal, not coincidence. This rests on the
   determinants frameworks and the epidemiology of wasting (section 2).
2. **Predictive evidence.** Whether those inputs actually *forecast* wasting out of
   sample, at useful lead times, in the places that matter. This rests on the forecasting
   studies (section 3), and is where the evidence is weaker.

## 2. Causal framework and the evidence for each input

Wasting is an acute condition: a child loses weight through inadequate dietary intake,
illness, or both, and many recover or die within weeks. The organising framework is
UNICEF's *Conceptual Framework on the Determinants of Maternal and Child Nutrition*
(2020), which builds on UNICEF's 1990 framework:

* **Immediate determinants:** diets, and care (including illness).
* **Underlying determinants:** the food, feeding practices and services (health, water
  and sanitation) available to households.
* **Enabling determinants:** political, financial, social, cultural and environmental
  conditions.

Each model input is a measurable proxy for one of these pathways:

| Input | Pathway | Evidence that it relates to wasting | Strength |
|---|---|---|---|
| Target-month season (lean season, rains) | Food stocks, workload, disease seasonality | Across 21 longitudinal cohorts, wasting is highly dynamic and seasonal, with the lowest weight-for-length in the rainiest months (Mertens et al. 2023) | **Strong** |
| Recent survey level and unit history | Persistence of the conditions above | Persistence and window-average baselines are hard to beat and are the current practice to improve on (Tadesse et al. 2025; Reusken et al. 2025) | **Strong** (as a predictor) |
| Disease (diarrhoea, measles, cholera) | Immediate cause: illness | Causally central in the framework; measles incidence was among the most important predictors in both Somalia and South Sudan (Checchi et al. 2022) | **Strong** |
| Livelihood type | Modifies every other pathway | Important predictor in Somalia and South Sudan (Checchi et al. 2022); ML food-crisis models work in (agro-)pastoral zones but poorly in cropping zones (Busker et al. 2024); GAM roughly double in pastoral vs. agricultural populations in the Horn | **Strong** (as a modifier) |
| Staple prices, terms of trade, water price | Food access | Terms of trade (South Sudan) and water price (Somalia) were important predictors (Checchi et al. 2022); prices improve food-insecurity prediction (Lentz et al. 2019; Krishnamurthy R et al. 2022) | **Moderate** |
| Vegetation (NDVI, GPP) | Pasture and milk availability, crop condition | Important in Somalia (Checchi et al. 2022); productivity signals added skill in Kenya (Tadesse et al. 2025) | **Moderate**, mainly pastoral |
| Conflict events | Access, displacement, services | Important leading indicator across Sub-Saharan Africa (Backer & Billing 2024) and in Somalia (Checchi et al. 2022), but no association in an Ethiopian meta-analysis (Delbiso et al. 2017) | **Mixed** |
| Rainfall / drought | Food production, income, water, disease | Moderate drought raised wasting odds (OR 1.34) but severe drought did not (Delbiso et al. 2017); no association with weight-for-height in Ethiopian household panels (Ledlie et al. 2017); low precipitation lowers child weight in 16 African countries (Thiede & Strube 2020); a 2026 meta-analysis calls the evidence limited and inconsistent (La Vecchia et al. 2026) | **Mixed**: weak alone; acts with lags and through prices, livestock and disease |
| High temperature (new) | Heat stress, disease, food access | High temperatures increased the risk of wasting in 16 Sub-Saharan countries (Thiede & Strube 2020) | **Moderate**; added as optional `tmax_anom` |
| Humanitarian response (new) | Treatment, food and cash assistance | Response suppresses the outcome it reacts to; variation in humanitarian response is linked to FEWS NET projection errors (Backer & Billing 2021) | **Needed as a control**; added as optional `assistance_share` |
| Seasonal rainfall forecast, IPC phase | Expected food availability and access | Indirect: plausible leading information, not directly tested against wasting | **Plausible, untested** |

Two implications for model design:

* **Rainfall should never stand alone.** The model uses it only together with prices,
  vegetation, livelihood and history, and its contribution must be checked in each
  country rather than assumed.
* **Response is a confounder.** Where assistance worked, crisis drivers will look harmless
  in the training data. Without an assistance variable, the model will understate risk
  exactly where response is withdrawn. This matters given the defunding of FEWS NET and
  cuts to nutrition pipelines.

## 3. What the forecasting literature shows

| Study | Setting | Result |
|---|---|---|
| Mude et al. 2009 | Pastoral northern Kenya | Child MUAC forecast at least 3 months ahead with a parsimonious model |
| Checchi et al. 2022 | Somalia, South Sudan; SMART surveys | Plausible predictors, but **low** predictive performance |
| Backer & Billing 2024 | 36 Sub-Saharan countries | **Strong** performance, stable from 1 to 12 months; but mostly admin-1 and annual surveys |
| Reusken et al. 2025 | Somalia, 6-month district GAM change | Beat naive and smoothing baselines; direction right 73% of the time; decreases poorly predicted |
| Tadesse et al. 2025 | Kenya, DHIS2 clinic data | AUC 0.86 at 6 months vs. 0.73 for the Ministry's baseline |
| Checchi et al. 2026 | Drought-prone northern Kenya | No model predicted malnutrition burden very accurately; moderate at best |

The fair summary: **predictable to a useful degree in some settings (pastoral, drought-
driven, with dense data), and weakly predictable in others (conflict, cropping zones,
sparse surveys).** No study shows reliable skill everywhere, and results depend heavily
on data density and on how hard the baseline is.

Every study in this table, and REW malnutrition risk, is statistical: regression or machine learning on
proxies. None represents the biology of a child or the economics of a household.

## 3b. Mechanistic approaches

Process-based models exist at several levels, mostly for estimation and scenarios rather
than routine forecasting:

* **Child energy balance and growth.** Hall, Butte, Swinburn & Chow (2013, *Lancet Diabetes
  & Endocrinology* 1(2): 97–105) model body composition and growth from energy intake and
  expenditure; validated for healthy growth and obesity, not for wasting in low-income
  settings.
* **Calorie-driven cohort model of wasting.** Checchi & Jamaluddine (2025, *British Journal of
  Nutrition*) simulate open cohorts of children 0–59 months with daily time steps, driven
  by caloric intake, exclusive breastfeeding, infectious disease and treatment coverage,
  with adults sacrificing calories for children under scarcity; applied to Gaza for
  retrospective estimates and scenario projections. The closest existing model to a
  biophysical malnutrition model.
* **Wasting state-transition models.** Markov or compartmental models of moves between
  normal, moderate and severe wasting, recovery and treatment: e.g. a Markov model of
  incidence in Yemen (*Conflict and Health* 2021, doi:10.1186/s13031-021-00400-6) and
  IHME's Vivarium simulations built on GBD wasting categories.
* **Household economy.** The Household Economy Approach (HEA) outcome analysis, used in
  FEWS NET scenario development, projects household food and income deficits from
  livelihood baselines and hazards: mechanistic accounting at household scale, ending at
  food access rather than child nutritional status.

Why these are rarely operational forecasters: the key driver, caloric intake per child, is
almost never observed. Gaza was unusual because nearly all food entered through counted
trucks. In open rural systems intake depends on milk, markets, transfers and household
allocation, all unmeasured; disease incidence and intra-household sharing are also
uncertain. A promising direction for REW is a **hybrid**: chain crop/pasture, market and
HEA models to household energy gaps, feed those into a child energy-balance and
disease/transition model, and calibrate the chain to surveys by data assimilation, with
REW malnutrition risk as the statistical benchmark it must beat. No published study has yet shown
operational forecast skill for such a chain.

## 4. Are we justified in making it operational?

**As decision support with a human in the loop, after a staged validation: yes.** That is
consistent with the evidence and with existing practice: IPC Acute Malnutrition analyses
already issue projections, made by analysts from seasonality and contributing factors.
A transparent, scored statistical risk estimate is a defensible input to those analyses
and to decisions like RUTF pre-positioning, where acting early is cheap relative to a
stock-out. That asymmetry is what makes the approach usable despite uncertain
probabilities: the decision is chosen so that a false alarm costs little and a missed
crisis costs a lot, rather than resting on the estimate being right.

**As an automatic trigger that releases money or stock on its own: not yet.** The
evidence base is too uneven, and nothing has been tested on real REW data. A model
should earn that role by meeting the gates below in the specific country, for the
specific decision.

### Gates before operational use (per country and decision)

1. **Out-of-sample skill on real data.** A rolling-origin backtest beats persistence and
   unit history at the decision's lead time, and where possible matches or beats the IPC
   acute malnutrition projections for the same periods. Publish the table whatever it shows.
2. **Calibration.** 80% and 90% intervals cover within about 5 points of nominal, and
   event probabilities are reliable (reliability diagram), including in shock years.
3. **Decision value.** The trigger has positive relative economic value at the
   organisation's own cost-loss ratio, with the act-in-vain cost counted (Lopez et al.
   2020).
4. **Prospective shadow run.** At least one full seasonal cycle of forecasts issued and
   archived *before* outcomes are known, then scored. This is the only test that cannot
   be overfitted.
5. **Governance.** Agreed with the nutrition cluster or ministry; forecasts reviewed by
   people who know the context; unit-level outputs not published without consent; a
   named owner for retraining and monitoring.
6. **Known failure modes documented.** New conflict, first-in-decades shocks, sudden
   aid cuts, and areas whose last survey is old (reported as `months_since_obs`). In
   these conditions the estimates are likely to understate risk, and decisions should
   fall back on field reports and precautionary action.

### Where to start

Start where the evidence is strongest and the decision is clearest: pastoral and agro-
pastoral, drought-prone areas with regular SMART surveys or DHIS2 admissions, and a
supply decision with a 2–4 month lead time. Haiti is a harder first case (urban, violence,
fewer surveys), so treat it as a test of the decision-mapping process, with modest
expectations for forecast skill, unless DHIS2 admissions data are good.

## References (see LITERATURE.md for full entries)

Backer & Billing 2021, 2024; Busker et al. 2024; Checchi et al. 2022, 2025, 2026;
Delbiso et al. 2017; Krishnamurthy R et al. 2022; La Vecchia et al. 2026; Ledlie et al.
2017; Lentz et al. 2019; Lopez et al. 2020; Mertens et al. 2023; Mude et al. 2009;
Reusken et al. 2025; Tadesse et al. 2025; Thiede & Strube 2020; UNICEF 2020.
