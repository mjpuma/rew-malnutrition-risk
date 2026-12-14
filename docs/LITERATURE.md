# Literature behind REW malnutrition risk

The causal argument, and how strong the evidence is for each driver, is in
SCIENTIFIC_BASIS.md. This list is organised by the design decision each group of papers supports. Entries in
sections 0–5 were checked against a publisher, index or repository record when this file
was written (December 2026), except Zhou et al. (2022), Coughlan de Perez et al. (2015),
Murphy (1977), Richardson (2000), de Waal (2018) and the authors, journal and pages of
Mason et al. (2012); those and the standard methods
references in section 6 are given from memory. Confirm volume, page and article numbers
before citing any of them in a manuscript.

## 0. Causal framework and evidence on individual drivers

* **UNICEF (2020).** *UNICEF Conceptual Framework on the Determinants of Maternal and Child
  Nutrition, 2020.* New York: UNICEF. — Diets and care as immediate determinants; food,
  practices and services as underlying; political, financial, social, cultural and
  environmental conditions as enabling. Builds on UNICEF's 1990 framework.
* **Delbiso, T.D., Rodriguez-Llanes, J.M., Donneau, A.F., Speybroeck, N., Guha-Sapir, D.
  (2017).** Drought, conflict and children's undernutrition in Ethiopia 2000–2013: a
  meta-analysis. *Bulletin of the World Health Organization.* doi:10.2471/BLT.16.172700.
  — 231 surveys, 175,607 children: moderate drought OR 1.34 for wasting; severe drought
  and conflict showed no clear association.
* **Ledlie, N.A., Alderman, H., Leroy, J.L., You, L. (2017).** Rainfall shocks are not
  necessarily a sensitive early indicator of changes in wasting prevalence. *European
  Journal of Clinical Nutrition.* doi:10.1038/ejcn.2017.144. — Ethiopia household panel:
  no association between long-rains shocks and weight-for-height.
* **Thiede, B.C., Strube, J. (2020).** Climate variability and child nutrition: findings from
  Sub-Saharan Africa. *Global Environmental Change* 65: 102192.
  doi:10.1016/j.gloenvcha.2020.102192. — 16 countries: high temperature and low
  precipitation reduce child weight; high temperature raises wasting risk.
* **La Vecchia, A., et al. (2026).** Floods and droughts and pediatric malnutrition in
  low-income countries: a systematic review and meta-analysis. *Pediatric Research.*
  doi:10.1038/s41390-026-05411-8. — Evidence linking extreme weather to child
  malnutrition remains limited and inconsistent.
* **Mason, J.B., White, J.M., Heron, L., et al. (2012).** Child acute malnutrition and mortality
  in populations affected by displacement in the Horn of Africa, 1997–2009.
  *International Journal of Environmental Research and Public Health* 9(3): 791–806.
  — GAM about double in pastoral vs. agricultural populations; livelihood-specific
  thresholds suggested.
* **Checchi, F., et al. (2025).** Evolution of child acute malnutrition during war in the Gaza
  Strip, 2023–2024: retrospective estimates and scenario-based projections. Published
  online by Cambridge University Press, November 2025. — Mechanistic cohort model driven
  by caloric intake, breastfeeding, disease and treatment coverage; a scenario-based
  complement to statistical forecasting.

## 1. Can acute malnutrition be predicted or forecast at sub-national scale?

* **Mude, A.G., Barrett, C.B., McPeak, J.G., Kaitho, R., Kristjanson, P. (2009).** Empirical
  forecasting of slow-onset disasters for improved emergency response: an application to
  Kenya's arid north. *Food Policy* 34(4): 329–339. doi:10.1016/j.foodpol.2009.05.003.
  — Early demonstration that a parsimonious model of regularly measured variables can
  forecast child nutritional impact (MUAC) at least 3 months ahead in pastoral Kenya.
* **Checchi, F., Frison, S., Warsame, A., et al. (2022).** Can we predict the burden of acute
  malnutrition in crisis-affected countries? Findings from Somalia and South Sudan.
  *BMC Nutrition* 8: 92. doi:10.1186/s40795-022-00563-2.
  — GLMs and random forests on SMART surveys; livelihood, conflict intensity, measles,
  NDVI, water price and terms of trade mattered, but predictive performance was low.
  The main reason REW malnutrition risk adds disease, conflict and livelihood, and reports skill honestly.
* **Backer, D., Billing, T. (2024).** Forecasting the prevalence of child acute malnutrition
  using environmental and conflict conditions as leading indicators. *World Development*
  176: 106484. doi:10.1016/j.worlddev.2023.106484.
  — Random forest on DHS/MICS/SMART prevalence in 36 Sub-Saharan countries (2003–2019);
  performance held from 1- to 12-month leads; environmental and conflict factors were
  important leading indicators.
* **Reusken, M., Coffey, C., Cruijssen, F., Melenberg, B., van Wanrooij, C. (2025).**
  Identification of factors associated with acute malnutrition in children under 5 years
  and forecasting future prevalence: assessing the potential of statistical and machine
  learning methods. *BMJ Public Health* 3(1): e001460. doi:10.1136/bmjph-2024-001460.
  — Somalia, 6-month-ahead district GAM change; random forest beat naive and exponential-
  smoothing benchmarks; relationships mostly nonlinear; decreases were hardest to predict.
* **Tadesse, G.A., Ferguson, L., Robinson, C., et al. (2025).** Forecasting acute childhood
  malnutrition in Kenya using machine learning and diverse sets of indicators. *PLOS ONE*
  20(5): e0322959. doi:10.1371/journal.pone.0322959.
  — DHIS2 clinical data plus satellite gross primary productivity; gradient boosting beat
  the Ministry's window-average baseline out to 6 months. Supports using routine
  admissions data as a second, monthly target.
* **Checchi, F., AbuKoura, R., Kadiyala, S., Nyawo, M., Maina, L. (2026).** Predicting the
  burden of acute malnutrition in drought-prone regions of Kenya: a statistical analysis.
  *PLOS Global Public Health* 6(4). Preprint: medRxiv doi:10.1101/2025.03.19.25324283.
  — Models had moderate performance at best; the authors call for larger datasets
  spanning several droughts. A useful caution against over-claiming.
* **Mertens, A., Benjamin-Chung, J., Colford, J.M., et al. (2023).** Child wasting and
  concurrent stunting in low- and middle-income countries. *Nature* 621: 558–567.
  doi:10.1038/s41586-023-06480-z.
  — Wasting is highly dynamic (onset and recovery within months) and strongly seasonal,
  with the lowest weight-for-length in the rainiest months in seasonal settings. Basis for
  target-month seasonality and lean-season features.

## 2. What food-crisis forecasting has learned (the IPC side)

* **Lentz, E.C., Michelson, H., Baylis, K., Zhou, Y. (2019).** A data-driven approach improves
  food insecurity crisis prediction. *World Development* 122: 399–409.
  doi:10.1016/j.worlddev.2019.06.008.
* **Zhou, Y., Lentz, E., Michelson, H., Kim, C., Baylis, K. (2022).** Machine learning for food
  security: principles for transparency and usability. *Applied Economic Perspectives and
  Policy* 44(2): 893–910. — Transparency, baselines and usability principles REW malnutrition risk follows.
* **Backer, D., Billing, T. (2021).** Validating Famine Early Warning Systems Network projections
  of food security in Africa, 2009–2020. *Global Food Security* 29: 100510.
  — FEWS NET accuracy was 84% overall but fell with severity, biased toward over-projection.
  A reason to evaluate trigger value, not just accuracy.
* **Krishnamurthy, P.K., Choularton, R.J., Kareiva, P. (2020).** Dealing with uncertainty in
  famine predictions: how complex events affect food security early warning skill in the
  Greater Horn of Africa. *Global Food Security* 26: 100374.
* **Krishnamurthy R, P.K., Fisher, J.B., Choularton, R.J., Kareiva, P.M. (2022).** Anticipating
  drought-related food security changes. *Nature Sustainability* 5: 956–964.
  — Soil-moisture autocorrelation plus prices anticipated drought-driven transitions,
  except in conflict settings. Candidate future feature (SMAP).
* **Busker, T., van den Hurk, B., de Moel, H., et al. (2024).** Predicting food-security crises
  in the Horn of Africa using machine learning. *Earth's Future* 12: e2023EF004211.
  doi:10.1029/2023EF004211. — XGBoost, >20 datasets, skill to ~3 months; comparable to
  FEWS NET in (agro-)pastoral zones, weak in cropping zones.

## 3. From prevalence to caseload and supplies

* **Dale, N.M., Myatt, M., Prudhon, C., Briend, A. (2017).** Using cross-sectional surveys to
  estimate the number of severely malnourished children needing to be enrolled in specific
  treatment programmes. *Public Health Nutrition* 20(8): 1362–1366.
  doi:10.1017/S1368980016003578. — The conventional conversion factor (J = 1.6) may need
  revising; appropriate values vary by location.
* **Bulti, A., Briend, A., Dale, N.M., et al. (2017).** Improving estimates of the burden of
  severe acute malnutrition and predictions of caseload for programs treating severe acute
  malnutrition: experiences from Nigeria. *Archives of Public Health* 75: 66.
  doi:10.1186/s13690-017-0234-4. — A locally estimated factor cut caseload error to about
  10%, against a 79.5% underestimate with the standard method. Basis for
  `calibrate_incidence_factor`.
* **UNICEF Supply Division.** Ready-to-use therapeutic food (RUTF). One carton holds 150
  sachets of 92 g, usually enough for a full course of treatment for one child.

## 4. Case definitions and classification

* **WHO (2023).** WHO guideline on the prevention and management of wasting and nutritional
  oedema (acute malnutrition) in infants and children under 5 years. Geneva: WHO.
  — Severe wasting: WHZ < −3 and/or MUAC < 115 mm; moderate: WHZ −3 to < −2 or MUAC
  115–124 mm.
* **IPC Global Partners (2021).** *Integrated Food Security Phase Classification Technical
  Manual Version 3.1.* Rome. — IPC Acute Malnutrition phases by GAM (WHZ): < 5%, 5–9.9%,
  10–14.9%, 15–29.9%, ≥ 30%. Used for event thresholds.

## 5. Acting on forecasts

* **Coughlan de Perez, E., van den Hurk, B., van Aalst, M.K., et al. (2015).** Forecast-based
  financing: an approach for catalyzing humanitarian action based on extreme weather and
  climate forecasts. *Natural Hazards and Earth System Sciences* 15: 895–904.
* **Lopez, A., Coughlan de Perez, E., Bazo, J., Suarez, P., van den Hurk, B., van Aalst, M.
  (2020).** Bridging forecast verification and humanitarian decisions: a valuation approach
  for setting up action-oriented early warnings. *Weather and Climate Extremes* 27.
  — Acting in vain has real costs that must be counted; thresholds must be chosen with
  the actors. Basis for `act_in_vain_penalty` and for reporting the full value curve.
* **Murphy, A.H. (1977).** The value of climatological, categorical and probabilistic forecasts
  in the cost-loss ratio situation. *Monthly Weather Review* 105: 803–816.
* **Richardson, D.S. (2000).** Skill and relative economic value of the ECMWF ensemble
  prediction system. *Quarterly Journal of the Royal Meteorological Society* 126: 649–667.
  — The relative-economic-value measure used in `triggers.py`.
* **de Waal, A. (2018).** *Mass Starvation: The History and Future of Famine.* Polity.
  — Context for why conflict and political drivers belong in any famine-relevant model.

## 6. Methods

* **Gneiting, T., Raftery, A.E. (2007).** Strictly proper scoring rules, prediction, and
  estimation. *Journal of the American Statistical Association* 102(477): 359–378. — CRPS.
* **Meinshausen, N. (2006).** Quantile regression forests. *Journal of Machine Learning
  Research* 7: 983–999. — Tree-based conditional quantiles.
* **Romano, Y., Patterson, E., Candès, E. (2019).** Conformalized quantile regression.
  *Advances in Neural Information Processing Systems* 32. — The calibration step.
* **Gibbs, I., Candès, E. (2021).** Adaptive conformal inference under distribution shift.
  *Advances in Neural Information Processing Systems* 34. — Planned upgrade for crisis
  years, where the synthetic backtest shows under-coverage.
* **Roberts, D.R., Bahn, V., Ciuti, S., et al. (2017).** Cross-validation strategies for data
  with temporal, spatial, hierarchical, or phylogenetic structure. *Ecography* 40: 913–929.
  — Why the backtest is blocked in time rather than randomly split.
* **Funk, C., Peterson, P., Landsfeld, M., et al. (2015).** The climate hazards infrared
  precipitation with stations — a new environmental record for monitoring extremes.
  *Scientific Data* 2: 150066. — CHIRPS.
* **Raleigh, C., Linke, A., Hegre, H., Karlsen, J. (2010).** Introducing ACLED: an armed
  conflict location and event dataset. *Journal of Peace Research* 47(5): 651–660.
