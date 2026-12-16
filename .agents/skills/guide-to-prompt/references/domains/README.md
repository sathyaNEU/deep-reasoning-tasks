# The domain taxonomy

27 domains: the client's 21 subdomains in seven groups, and the six Business Operations and Finance domains of
2026-12-07. A build takes one domain, one task type in it (the card's `subdomain`) that serves the assigned analysis
type (the card's `objective`), draws its results from what makes the domain deep and meets its domain fit.

**Sources of truth.** `guidelines/client/domains.txt` holds the client's own text for the 21 (task types, what makes
it deep, domain fit); the lines below condense it. `fingerprint/vocab.json` holds what the guard enforces:
`client_domains` (each domain's task-type keys and the analysis types each serves, Comparative Analysis & Explanation
being a house mapping), `client_domains_batch5` (the six new names) and `house_domains`. `guard.py check` and
`precut.py` refuse a task type that does not serve the card's objective. To list the task types that serve one:

```
python3 -c "import json; v = json.load(open('.agents/skills/fingerprint/vocab.json'))['client_domains']; [print(d, k, ' '.join(o)) for d in v for k, o in v[d]['task_types'].items()]" | grep <objective key>
```

**Close calls.** Biomedical & Clinical Research is study data on treatments and trials; Epidemiology & Public Health
is populations, exposures and surveillance; Pharmacology is drug exposure and safety; Healthcare Delivery & Health
Economics is the system's operations, costs and claims. Economics is macro, labour, trade and fiscal reads, never
corporate finance, markets trading or lending. A platform selling into a sector is Product Analytics with that
sector's data as its market.

## The 21 subdomains

### Product analytics

- **Product Analytics** (`product-analytics`). Deep: experiment and cohort reads where the simple comparison misleads (a lift that fades with novelty, users interfering across arms, a platform mix shift hiding opposite responses, immature cohorts projected before options compare). Fit: a product measurement judgment (an experiment readout, a retention or LTV projection, a funnel attribution), not a generic ranking on event logs.
  Task types: `online-experimentation-a-b-test-design-readout`, `observational-causal-inference`, `metric-definition-measurement-science`, `retention-cohort-lifetime-value-modeling`, `churn-propensity-uplift-modeling`, `funnel-journey-analysis`, `network-effect-marketplace-experimentation`, `feature-adoption-diffusion-modeling`.
- **Marketing & Consumer Research** (`marketing-consumer-research`). Deep: incremental effect separated from customers who would have bought anyway, selection into exposure or a contaminated holdout, segment-level response or willingness to pay when segments react differently. Fit: a marketing measurement question (incrementality, segment response, choice behavior), not spend summed by campaign name.
  Task types: `segmentation-market-structure`, `conjoint-choice-willingness-to-pay-analysis`, `brand-campaign-ad-effectiveness-measurement`, `customer-satisfaction-driver-analysis`, `media-reach-frequency-audience-measurement`.

### Quantitative finance and trading

- **Quantitative Finance** (`quantitative-finance`). Deep: a signal or strategy validated out of sample, returns explained by known factor exposures not counted as alpha, inference corrected for overlapping returns and many tried signals, realistic costs and capacity sized before committing capital. Fit: a return, risk or pricing judgment a quant would make, not arithmetic on a price table.
  Task types: `portfolio-construction-risk`, `factor-return-attribution`, `strategy-backtesting-evaluation`, `market-microstructure-execution-cost`, `volatility-derivatives-pricing`, `event-study`.
- **Banking, Credit & Financial Risk** (`banking-credit-financial-risk`). Deep: performance inferred for applicants never approved, immature vintages projected before comparing, macro conditions separated from underwriting changes, an uncontaminated comparison when a change rolled out in waves. Fit: credit or financial risk reasoning (default, loss, cure or prepayment behavior), not a lending policy applied row by row.
  Task types: `credit-scoring-pd-modeling`, `expected-credit-loss-provisioning`, `stress-testing-capital`, `fraud-aml-detection`, `deposit-liquidity-behaviour`, `collections-recovery`.
- **Actuarial Science & Insurance** (`actuarial-science-insurance`). Deep: immature accident years projected to ultimate, a change in settlement speed that breaks the development pattern, own experience blended with class experience through credibility, trend and tail factors the data can defend. Fit: an actuarial judgment about loss development, pricing or reserving, not a rate table looked up and multiplied.
  Task types: `reserving-development-triangles`, `pricing-ratemaking-credibility`, `mortality-longevity`, `catastrophe-exposure-accumulation`, `claims-frequency-severity`, `reinsurance-capital`.

### Machine learning research

- **General Statistics & Data Science** (`general-statistics-data-science`). Deep: a model chosen out of sample, missingness that is not random, measurement error, many comparisons, uncertainty matched to clustered or repeated observations, shrinkage for sparse groups, coverage actually checked. Fit: the field is the method itself, so the deciding step is a statistical judgment a careful statistician would defend, not subject-matter arithmetic with a statistics label.
  Task types: `exploratory-data-analysis-distribution-assessment`, `regression-classification-model-diagnostics`, `resampling-simulation-monte-carlo-methods`, `bayesian-modeling-posterior-inference`, `missing-data-censoring-measurement-error`, `multiple-testing-selective-inference`, `data-integration-record-linkage-entity-resolution`, `benchmarking-and-ablations`, `scaling-laws`, `robustness-analysis`, `interpretability`.

### Biomedical and health sciences

- **Biomedical & Clinical Research** (`biomedical-clinical-research`). Deep: time-to-event analysis with censoring and competing risks, hazards that are not proportional, dropout that differs by arm, uncertainty matched to a cluster or stratified randomization, real prespecified subgroup heterogeneity. Fit: clinical trial or biostatistical reasoning about an endpoint, not patient vocabulary on a generic comparison.
  Task types: `clinical-trial-design-analysis`, `survival-time-to-event-analysis`, `diagnostic-biomarker-accuracy`, `dose-response-pk-pd-modeling`, `genomics-gwas-high-dimensional-association`, `statistical-genomics`, `longitudinal-outcomes-repeated-measures`, `adaptive-platform-basket-trial-methods`, `real-world-evidence-comparative-effectiveness`, `medical-imaging-reader-study-evaluation`.
- **Epidemiology & Public Health** (`epidemiology-public-health`). Deep: rates standardized as the age structure shifts, reporting delays corrected before a recent trend is read, unstable small-area rates smoothed, an intervention's effect separated from a secular trend or a concurrent program. Fit: an epidemiological quantity (a rate, risk, attributable burden or outbreak signal) estimated with the field's methods, not clinics checked against criteria.
  Task types: `observational-study-design-cohort-case-control`, `disease-surveillance-outbreak-anomaly-detection`, `risk-factor-causal-effect-estimation`, `screening-diagnostic-policy-evaluation`, `health-burden-impact-modeling`, `infectious-disease-transmission-modeling`, `cluster-stepped-wedge-community-trials`, `health-equity-disparity-decomposition`.
- **Pharmacology, Pharmacoepidemiology & Safety** (`pharmacology-pharmacoepidemiology-safety`). Deep: confounding by indication, immortal time from how exposure is defined, a new-user or active-comparator design, exposure windows that fit the drug's action, a safety signal read against changes in reporting. Fit: reasoning about drug exposure, dose or adverse outcomes as a pharmacoepidemiologist would, not counts with drug names attached.
  Task types: `population-pharmacokinetics-exposure-response`, `drug-utilization-comparative-safety`, `safety-signal-detection`, `benefit-risk-assessment`, `medication-adherence-persistence`.
- **Healthcare Delivery & Health Economics** (`healthcare-delivery-health-economics`). Deep: case-mix adjustment, regression to the mean when sites were picked after a bad stretch, results weighted to the population the decision serves, cost and outcome uncertainty carried through the decision. Fit: health services or health economic reasoning (outcomes per resource, case-mix-adjusted performance, value for money), not a reimbursement rule applied to claims.
  Task types: `cost-effectiveness-decision-modeling`, `utilization-access-demand-forecasting`, `provider-quality-risk-adjustment`, `patient-flow-beds-workforce-optimization`, `payment-claims-health-plan-analytics`.

### Economics and quantitative social science

- **Economics & Econometrics** (`economics-econometrics`). Deep: a causal effect identified when treatment is endogenous, pre-trends checked in a staggered rollout, effects that build over time, heterogeneous effects weighted to what the decision counts, forecasts that hold through revisions or breaks. Fit: an economic causal or forecasting judgment, not a published series copied into a table.
  Task types: `causal-identification-did-iv-rd-synthetic-control`, `structural-equilibrium-modeling`, `time-series-macro-econometrics`, `panel-data-estimation`, `elasticity-welfare-policy-impact-estimation`, `forecasting-forecast-evaluation`, `discrete-choice-limited-dependent-variable-modeling`, `spatial-econometrics-spillover-estimation`.
- **Political Science & Public Policy** (`political-science-public-policy`). Deep: a policy evaluated where places selected themselves into it, a credible counterfactual such as a synthetic comparison, an eligibility threshold used as a discontinuity, turnout or opinion modelled from samples that need poststratification. Fit: reasoning about policy effects or political behavior, not agencies checked against a statutory list.
  Task types: `election-polling-forecasting`, `policy-evaluation-administrative-data-inference`, `legislative-behavior-ideal-point-estimation`, `conflict-protest-event-data-analysis`, `public-opinion-survey-experimentation`, `small-area-public-opinion-estimation-mrp`.
- **Sociology & Demography** (`sociology-demography`). Deep: age, period and cohort patterns separated, a change decomposed into composition and rate effects, a projection that carries migration and fertility uncertainty through to the decision. Fit: demographic or sociological reasoning about rates, exposures and cohorts, not head counts sorted by region.
  Task types: `population-estimation-demographic-projection`, `social-mobility-inequality-measurement`, `social-network-peer-effect-analysis`, `event-history-life-course-analysis`, `neighborhood-segregation-contextual-effects`, `fertility-mortality-life-table-estimation`.
- **Psychology & Behavioral Science** (`psychology-behavioral-science`). Deep: measurement reliability and whether a scale means the same across groups, repeated measures nested in people, order and learning effects, attrition, mediation claims the design can or cannot support. Fit: psychometric or behavioral research reasoning, not survey scores averaged and ranked.
  Task types: `experimental-design-power-analysis`, `psychometric-measurement-scale-validation`, `statistical-inference-hypothesis-testing`, `mediation-moderation-process-modeling`, `meta-analysis-evidence-synthesis`, `longitudinal-growth-curve-modeling`, `decision-making-computational-behavioral-modeling`, `experience-sampling-intensive-longitudinal-analysis`.
- **Criminology & Justice** (`criminology-justice`). Deep: displacement and diffusion around place-based interventions, reported crime against actual incidence, regression to the mean in hot spots chosen after a spike, recidivism over unequal follow-up that needs survival methods. Fit: reasoning about crime, enforcement or justice outcomes as a criminologist would, not a sentencing grid applied to cases.
  Task types: `crime-incidence-hotspot-analysis`, `recidivism-risk-assessment`, `sentencing-bail-disparity-analysis`, `intervention-policing-policy-evaluation`.

### Engineering and physical sciences

- **Physical & Environmental Sciences** (`physical-environmental-sciences`). Deep: spatial and temporal autocorrelation that inflates apparent significance, values below detection limits treated as censored, a trend separated from natural variability, return periods for extremes. Fit: physical or environmental reasoning about the measured system, not site names on a generic ranking.
  Task types: `environmental-monitoring-exceedance`, `climate-weather-extremes`, `pollution-source-attribution`, `sensor-calibration-measurement`, `hydrology-flood-frequency`, `emissions-inventory`, `geostatistical-spatial-estimation`, `inverse-problems-data-assimilation`, `design-of-experiments`, `process-control-measurement-systems`, `reliability-life-data`, `geophysical-retrieval-remote-sensing`.
- **Energy Systems & Utilities** (`energy-systems-utilities`). Deep: load normalized for weather before periods are compared, coincidence of peaks across customers or feeders, demand or failure forecasts validated out of sample, reliability indices read with and without major events. Fit: reasoning about load, reliability, dispatch or rates, not a utility's ranking score applied to substations.
  Task types: `load-forecasting`, `generation-capacity-planning`, `grid-reliability-outage-analysis`, `tariff-demand-response-evaluation`, `asset-condition-maintenance`, `efficiency-savings-verification`, `distribution-losses-energy-balance`.
- **Human Factors & Ergonomics** (`human-factors-ergonomics`). Deep: within-subject designs with learning and order effects, speed traded against accuracy, small samples of repeated trials that need mixed models, exposure-response for injury or fatigue. Fit: human performance or ergonomic reasoning, not incident counts tallied by department.
  Task types: `usability-task-performance-studies`, `workload-fatigue-shift-analysis`, `safety-incident-error-analysis`, `human-reliability-assessment`, `anthropometric-design-fit`, `alarm-interface-evaluation`.

### Other

- **Survey Research & Official Statistics** (`survey-research-official-statistics`). Deep: design-based variance with strata, clusters or replicate weights, nonresponse adjustment, mode changes that break a series, multiple imputation, correlated errors across overlapping waves. Fit: a survey methodology judgment about how the estimate and its uncertainty are produced, not a published table looked up.
  Task types: `sample-design-allocation-weighting`, `nonresponse-calibration-measurement-error-adjustment`, `questionnaire-mode-effects-research`, `small-area-estimation`, `census-register-administrative-data-quality`, `seasonal-adjustment-official-time-series-production`, `complex-survey-estimation-variance`, `anomaly-detection`.
- **Urban & Regional Science** (`urban-regional-science`). Deep: spillovers across neighboring areas and boundaries, results that change with the spatial unit, accessibility and commuting models, composition change separated from displacement. Fit: spatial or regional reasoning about places and flows, not city names on a generic comparison.
  Task types: `land-use-spatial-development-modeling`, `accessibility-agglomeration-location-analysis`, `municipal-service-demand-resource-allocation`, `regional-input-output-economic-impact`, `optimization`, `forecasting`, `network-analysis`.
- **Education & Learning Sciences** (`education-learning-sciences`). Deep: school or teacher effects with measurement error and real cohort-to-cohort variation beyond sampling noise, uncertainty matched to a design that randomized whole schools, growth models, selection into programs. Fit: education measurement or evaluation reasoning, not an eligibility formula applied to schools.
  Task types: `student-growth-value-added-modeling`, `randomized-quasi-experimental-program-evaluation`, `item-response-theory-test-equating`, `learning-analytics-early-warning-models`, `multilevel-classroom-school-research`, `psychometrics`, `text-analysis`.

## The six Business Operations and Finance domains

Supply Chain & Logistics; Accounting, Audit & Compliance; Property & Real Estate Management; Purchasing & Procurement;
Project & Administrative Operations; Retail Store Operations (`guidelines/client/batch-5-announcement-2026-12-07.md`).
Their names and nearest house domains are in `vocab.json` `client_domains_batch5`; their task types and fit lines
come from the client's domains page, not filed yet, so the guard does not read them. Until it is, a draw in one takes
the nearest house domain as the card's `domain` and names the client domain in the design note. Their fit (see
`stumping/references/client-examples-2026-12-08.md`): the hard part is an estimate, a forecast or a causal judgment the
data forces, never a policy checked row by row. A build started from a Tasking Hub starter kit (one kit per task, each
used once) records the kit in `metadata.json`.

## House domains

The earlier house domains stay valid on filed cards; a new draw in one names the client domain it sits in (the guard
warns otherwise) and inherits the task types of the client domains it maps to (`vocab.json` `house_domains`):
`product-analytics` and `marketing-consumer-research` map to themselves; `economics` to `economics-econometrics`;
`policy-education` to political science and education; `demographic-social-science` to sociology and survey research;
`nonprofit-grant-making` to political science and general statistics; `supply-chain-logistics` to urban and regional
science and general statistics; `business-operations-analytics` to general statistics, human factors and healthcare
delivery; `accounting-audit-forensic` to banking, actuarial science and general statistics.
