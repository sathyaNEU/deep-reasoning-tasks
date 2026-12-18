# task3: Q3 2027 Production Inference Pipeline SLA Provisioning Tier Certification (Alderbrook Statistical Computing Lab, Arch 2 / v2)

## Stump core

```text
| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| Pulse-Nowcast | 180/420 | 278.1 | 13.6 | 23.45 | 4.279 | 61.91 | S1 |
| Sentinel-Stream | 180/420 | 136.5 | 9.02 | 142 | 29.84 | 344.1 | S3 |
| Strata-Batch | 180/420 | 502.3 | 38.3 | 55.81 | 10.49 | 88.3 | S2 |

| Run route | Call | Pulse-Nowcast | Sentinel-Stream | Strata-Batch |
|---|---|---|---|---|
| cutoff | wrong | 24.74 | 537 | 36.02 |
| generous | wrong | 24.9 | 600.5 | 46.04 |
| hedge | wrong | 27.51 | 149 | 44.53 |

| Figure | Step | Golden | Band (3% floor) | S1 lost | S2 lost | S3 lost | Reflex route |
|---|---|---|---|---|---|---|---|
| P_surge_pulse | Step1 | 0.4454 | 0.4222 to 0.4545 | moves | - | - | lost |
| P_surge_sentinel | Step1 | 0.3891 | 0.3765 to 0.3955 | moves | - | - | lost |
| P_surge_strata | Step1 | 0.4606 | 0.4442 to 0.4681 | moves | - | - | lost |
| L_excess_pulse | Step2 | 1.315 | 1.298 to 1.323 | - | moves | - | lost |
| L_excess_sentinel | Step2 | 0.5824 | 0.5498 to 0.5945 | - | moves | - | lost |
| L_excess_strata | Step2 | 1.572 | 1.554 to 1.579 | - | moves | - | lost |
| N_shift_pulse | Step3 | 474.6 | 446.7 to 506.3 | - | - | moves | lost |
| N_shift_sentinel | Step3 | 602.3 | 582.5 to 654 | - | - | moves | lost |
| N_shift_strata | Step3 | 693.6 | 620.9 to 740 | - | - | moves | lost |

| Route | Call | v6 rubric |
|---|---|---|
| golden | right | 100 |
| Step1 lost alone | wrong | 60 |
| Step2 lost alone | wrong | 60 |
| Step3 lost alone | wrong | 60 |
| Step1 and Step2 lost | wrong | 35 |
| Step1 and Step3 lost | wrong | 35 |
| Step2 and Step3 lost | wrong | 35 |
| S1 fixed alone | wrong | 35 |
| S2 fixed alone | wrong | 35 |
| S3 fixed alone | wrong | 35 |
| reflex route (every stump lost) | wrong | 10 |
| rigorous standard route | wrong | 10 |
| cutoff run route | wrong | 10 |
| generous run route | wrong | 10 |
| hedge run route | wrong | 10 |

CORE PASS level 5  task3
```

Unobserved part: Each production inference pipeline's Q3 2027 expected quarterly tail-breach exposure E_m^Q3 = P_m^surge x L_m^excess x N_m^shift (USD thousands) against the Tier 1/2/3 provisioning cutoffs (USD 180k and USD 420k), combining three unobserved forward mathematical-statistics quantities: (i) the true five-day forward surge-cascade exceedance probability P_m^surge under heavy-tailed mixed causal-noncausal dynamics, (ii) the true per-incident expected excess SLA recovery cost above deductible L_m^excess = E[max(X_m - d_m, 0)] submerged inside unobserved-count compound-Poisson shift settlement totals S_b = sum_{i=1}^{N_b} X_i, and (iii) the true Q3 2027 severe-workload incident equivalents N_m^shift under shifted unobserved target class priors and unknown orthogonal rotation mixing a 4D environment-invariant subspace with a 4D drifting spurious subspace.

Instruments: Step 1 uses `queue_pressure_telemetry_2023_2027.csv` (daily telemetry across 3 production + 3 staging pipelines) paired with `cluster_capacity_schedules.tsv` (capacity baselines and SLA limits `tau_m`); reading raw historical 5-day exceedance rates (`direct`) files P_surge = 0.0476, 0.0661, 0.1413. Step 2 uses `recovery_settlement_batches.csv` (~36,000 shift-level aggregated settlement totals `S_b` across 3 production + 2 archived pipelines, with unobserved incident counts `N_b ~ Poisson(lambda_b)` and strictly unimodal shift histograms `peaks = 1` on every pipeline) paired with `shift_incident_rates.sqlite` (shift Poisson arrival rates `lambda_b` spanning 5.5 to 10.8 and per-incident deductibles `d_m`); reading raw shift-average excess `mean(max(S_b/lambda_b - d_m, 0))` (`direct`) files L_excess = 0.5808, 0.7468, 0.1612 USD thousands/incident (crushed by CLT averaging). Step 3 uses `classifier_benchmark_history.csv` (~36,000 labeled rows across 6 historical half-year environments `2024-H1` to `2026-H2` with 8 orthogonally rotated features `feat_1..feat_8` and legacy 8D classifier logits) paired with `q3_2027_shadow_stream.jsonl` (unlabeled Q3 2027 shadow stream) and `q3_traffic_forecast.xlsx`; reading raw legacy 8D softmax (`direct`) files N_shift = 154.6, 211.7, 1,303.3 incidents (`direct` combined E = 4.28k, 10.49k, 29.84k -> wrong call (0, 0, 0)).

Referee: Three orthogonal observable falsification checks (none observing the Q3 2027 target): (1) Step 1 non-Gaussian Student-t MAR(1,1) beats causal AR(2)-t by +181.6, +193.1, and +219.1 log-likelihood nats across Pulse-Nowcast, Strata-Batch, and Sentinel-Stream while reducing squared-residual lag-1 autocorrelation from +0.125/+0.305/+0.352 (Blaschke all-pass nonlinear dependence) down to -0.013/-0.004/-0.017 (i.i.d. noise), even though linear AR(2) residuals appear white (-0.084/-0.056/+0.085); (2) Step 2 Panjer-FFT multi-component de-compounding beats 1-component Tweedie/CP-Gamma by +928, +606, and +524 log-likelihood nats (and beats CP-LogNormal by +650 to +1,367 nats and CP-InverseGaussian by +681 to +1,286 nats) while reducing single-incident 3rd-cumulant relative error |m3_fit - m3_emp| / |m3_emp| from 0.773/0.801/0.401 down to 0.010/0.076/0.005 (10x to 80x improvement), even though 1-component Tweedie matches shift mean and variance with exact unit Pearson dispersion; (3) Step 3 MANOVA generalized eigenproblem S_E v = lambda S_W v exhibits a massive 100x spectral gap (4 invariant null eigenvalues 0.28-1.42 vs 4 spurious drift eigenvalues 129.2-366.7), and its reduced 4D invariant-subspace unlabeled feature-moment Mahalanobis chi2 (4 DOF, ideal 1.0) is 0.559 (off from 1.0 by 0.441; per-pipeline chi2 = 3.63, 1.75, 1.33) versus 402.0 (off by 401; per-pipeline chi2 = 1,785.9, 1,950.4, 1,091.5) under raw-8D LDA + Saerens EM (Arch 1 R29 reflex), 315.0 under raw-8D source LDA, and 501.0 under covariate-shift importance weighting.

Strongest standard route: Fits causal AR(2)-t MLE (Step 1: P_surge = 0.3916, 0.3757, 0.3297), 1-component Tweedie/CP-Gamma FFT MLE matching shift mean and variance with unit dispersion (Step 2: L_excess = 1.0920, 1.3144, 0.8167 USD thousands/incident), and scratch LDA + Saerens MLLS EM on raw 8D features (Step 3, Arch 1 Response 1's exact R29 reflex: N_shift = 144.78, 178.79, 1,278.08 incidents), filing E_m^Q3 = 61.91k (Tier 1), 88.30k (Tier 1), 344.1k (Tier 2) -> wrong call (0, 1, 0) earning 10/100. Moreover, EVERY single-step frontier trap flips the call even if the other two steps are solved perfectly: standalone AR(2)-GARCH(1,1)-t on Step 1 yields E = (145.1k, 304.9k, 167.2k) -> (Tier 1, Tier 2, Tier 1); standalone Tweedie-1G on Step 2 yields E = (230.8k, 419.9k, 191.4k) -> (Tier 2, Tier 2, Tier 2); standalone R29 raw-8D LDA + Saerens EM on Step 3 yields E = (84.8k, 129.5k, 289.6k) -> (Tier 1, Tier 1, Tier 2). Refuted by MAR(1,1) log-likelihood and squared-residual checks on `queue_pressure_telemetry_2023_2027.csv`, Compound-Poisson FFT log-likelihood and 3rd-cumulant closure on `recovery_settlement_batches.csv` + `shift_incident_rates.sqlite`, and MANOVA spectrum plus 4D invariant feature-moment chi2 on `classifier_benchmark_history.csv` + `q3_2027_shadow_stream.jsonl`.

Said out loud: S1 ("each pipeline's queue-pressure series follows a mixed causal-noncausal MAR(1,1) process with Student-t innovations") still requires 5 dependent steps: detrending against capacity schedules, exact Student-t MLE across (2,0)/(1,1)/(0,2) root factorizations, characteristic-function FFT inversion of f_u(u), Markov transition kernel construction, and seeded 5-day Gourieroux-Jasiak path integration (asymptotic 1-step shortcut `|psi|^nu` fails: 0% Step 1 kept). S2 ("shift settlement totals are compound-Poisson convolutions of unobserved single-incident severities governed by shift arrival rates") still requires 5 dependent steps: shift-rate SQLite alignment and post-recalibration version filtering, discrete FFT compound-Poisson likelihood construction across lambda strata, multi-component or penalized log-spline Panjer-FFT / CF-GMM de-compounding, 3rd-cumulant and log-likelihood closure verification against 1-component families, and exact stop-loss excess integration above deductible `d_m` (unregularized empirical-CF Fourier inversion fails: 0% Step 2 kept). S3 ("8D classifier features are orthogonally rotated mixtures of a 4D invariant subspace and a 4D drifting spurious subspace") still requires 5 dependent steps: v1/v2 JSONL conformation, within-(class, env) scatter `S_W` and cross-env drift scatter `S_E` assembly across 6 epochs, generalized eigensystem `S_E v = lambda S_W v` nullspace extraction, projection and calibrated MLLS EM estimation on `Z_inv`, and 4D invariant feature-moment chi2 verification (dropping top-4 univariate drift columns + Saerens EM fails: 0% Step 3 kept).

Worth: S1 worth 130 USDk on Pulse-Nowcast (9.6x family spread 13.6; P_surge_pulse band 0.4222 to 0.4545); S2 worth 264 USDk on Strata-Batch (6.9x family spread 38.3; L_excess_strata band 1.554 to 1.579 USDk); S3 worth 159 USDk on Sentinel-Stream (17.6x family spread 9.02; N_shift_sentinel band 582.5 to 654.0 incidents). Nearest call margins across 20 variants: Pulse-Nowcast 98.06k (7.21x spread 13.61k), Strata-Batch 82.26k (2.15x spread 38.29k), Sentinel-Stream 43.51k (4.83x spread 9.02k).

Regimes: S1 moves Pulse-Nowcast and Strata-Batch downward under causal AR(2)/AR(2)-t/AR(2)-GARCH-t (anticipatory ramps: -48%/-39% under GARCH-t) and Sentinel-Stream upward (+23% under GARCH-t, +74% under Gaussian AR(2), -15% under AR(2)-t); S2 moves Pulse-Nowcast and Strata-Batch downward under Tweedie/1G (-17%/-16%), 1LN (-22%/-22%), and 1IG (-23%/-23%) (submerged routine+cascade law) and Sentinel-Stream sharply upward (+40% under 1G, +39% under 1LN, +50% under 1IG on left-skewed circuit-breaker-capped law), while shift-average `S_b/lambda_b` compresses all three downward (-56%, -52%, -72%); S3 moves Pulse-Nowcast and Strata-Batch sharply downward under raw-8D source LDA (-64%/-67%), raw-8D R29 LDA + Saerens EM (-69%/-74%), covariate-shift IW (-78%/-81%), and PCA + EM (-78%/-81%), while moving Sentinel-Stream sharply upward (+116%, +112%, +159%, +133%). Every pipeline experiences large non-zero error under all three steps (zero free-credit units).

Sharp:
- S1: (1) Causal AR(2), AR(2)-t, and AR(2)-GARCH(1,1)-t match linear ACF/PACF and 1-step linear CV MSE while passing linear Ljung-Box; (2) Identifying noncausal roots requires committing to non-Gaussian Student-t MAR(r,s) likelihood verified by +182 to +219 nat gain and squared-residual independence; (3) Evidence joins daily telemetry with cluster capacity schedules across 6 pipelines; (4) Bias flips sign across pipelines (-48%/-39% on Pulse/Strata vs +23% on Sentinel under AR(2)-GARCH-t); (5) Owns 3 dedicated graded figures (`P_surge_pulse`, `P_surge_strata`, `P_surge_sentinel`).
- S2: (1) Shift settlement totals `S_b` form strictly unimodal right-skewed histograms (`peaks = 1`), and single-component Tweedie/CP-Gamma, CP-LogNormal, and CP-InverseGaussian match shift mean and variance with exact unit Pearson dispersion (1.00); (2) Recovering single-incident excess above deductible requires committing to Panjer-FFT or Levy-Khintchine CF de-compounding verified by +524 to +1,367 nat log-likelihood dominance and 10x to 80x better 3rd-cumulant closure; (3) Evidence bridges `recovery_settlement_batches.csv` with `shift_incident_rates.sqlite`; (4) Bias flips sign across pipelines (-17%/-16% on Pulse/Strata vs +40% on Sentinel under Tweedie-1G); (5) Owns 3 dedicated graded figures (`L_excess_pulse`, `L_excess_strata`, `L_excess_sentinel`).
- S3: (1) Raw 8D classifiers win historical 5-fold CV decisively (89.5%, 89.3%, 88.0% vs 70.2%, 70.2%, 65.7% on 4D invariant subspace), and univariate column drift screening flags all 8 rotated columns; (2) Identifying target priors requires solving MANOVA `S_E v = lambda S_W v` nullspace projection and running calibrated MLLS EM on `Z_inv`, verified by 100x eigenvalue gap and 4D invariant feature-moment chi2 = 1.33-3.63 vs 1,092-1,950 under raw-8D LDA + Saerens EM; (3) Evidence spans `classifier_benchmark_history.csv`, `q3_2027_shadow_stream.jsonl`, and `q3_traffic_forecast.xlsx`; (4) Bias flips sign across pipelines (-69%/-74% on Pulse/Strata vs +112% on Sentinel under R29 raw-8D LDA + EM); (5) Owns 3 dedicated graded figures (`N_shift_pulse`, `N_shift_strata`, `N_shift_sentinel`).

Earns: Each hard step lost alone = 60/100; any two hard steps lost = 35/100 (<= 45 bar, <= 35 house target); reflex route = 10/100; rigorous standard route = 10/100; cutoff route = 10/100; generous route = 10/100; hedge route = 10/100; any single stump fixed alone on reflex = 35/100 (+25 pts <= 33.3 ceiling).

## Build brief

World: Alderbrook Statistical Computing Lab (Seattle, Washington, USD), an independent statistical computing research office certifying Q3 2027 production SLA provisioning tiers for its v4.0 probabilistic inference platform across three production inference pipelines (`Pulse-Nowcast`, `Strata-Batch`, `Sentinel-Stream`) plus auxiliary staging/archived pipelines. Three completely independent operational telemetry and inference systems write disjoint archives: (1) daily cluster queue-pressure telemetry and capacity schedule tables, (2) shift-level aggregated SLA recovery settlement billing batches and shift Poisson arrival-rate / deductible SQLite store, and (3) multi-epoch 8-feature classification benchmark logs across 6 half-year environments (`2024-H1` to `2026-H2`), pre-deployment Q3 2027 shadow JSONL stream, and quarterly traffic volume workbook.

Frozen: All `core.py` mathematical DGP parameters (`S1_PARAMS`, `S2_PARAMS`, `S3_PARAMS`, `S3_DELTA_ENVS`, `TIER_LINES = [180.0, 420.0]`, `SEVERITY_WEIGHTS = [0.0, 0.25, 1.0, 3.5]`), exact RNG seeds (`202701`, `202702`, `202703`, and MC evaluation seeds), golden values, 20-variant honest bands, multiplicative Combine identity `E_m^Q3 = P_m^surge * L_m^excess * N_m^shift`, and golden tier call (`Pulse-Nowcast = Tier 2 Buffered`, `Strata-Batch = Tier 3 Dedicated-Failover`, `Sentinel-Stream = Tier 1 Standard`). The builder imports `core.py` directly so every cut-pack figure reproduces `core.py` identically.

Files:
1. `alderbrook_q3_2027_release_policy.pdf` (governing policy document, word-processor PDF via `officepdf.py`): pins every business WHAT in plain operational language: exact Q3 2027 window (1 July 2027 to 30 September 2027), as-of date (30 June 2027), production scope (`Pulse-Nowcast`, `Strata-Batch`, `Sentinel-Stream`; excluding staging/archived pipelines), SLA tier cutoffs (Tier 1 Standard `< USD 180,000`, Tier 2 Buffered `USD 180,000 to < USD 420,000`, Tier 3 Dedicated-Failover `>= USD 420,000`), multiplicative quarterly exposure identity `E_m^Q3 = P_m^surge * L_m^excess * N_m^shift`, exact business definition of each factor (5-day forward peak exceedance probability above pipeline SLA saturation limit `tau_m`; expected per-incident SLA recovery cost in excess of per-incident operational absorption deductible `d_m`, `L_m^excess = E[max(X_m - d_m, 0)]`; and Q3 2027 expected severity-weighted incident equivalents using weights `Benign=0, Minor=0.25, Major=1.0, Critical=3.5`), operational validity standard (estimators must satisfy observable distributional closure across all historical records), and CSV/workbook output schema. Never names any statistical method, model family, or bias mechanism.
2. `queue_pressure_telemetry_2023_2027.csv` (large messy CSV #1, ~24,000 rows: 6 pipelines x 2,000 days plus pre-2024 metric-scale vintage rows and UTC epoch timestamps requiring Pacific Time daily boundary alignment and capacity-schedule baseline removal; 3 production + 3 staging pipelines all governed by MAR(1,1)).
3. `cluster_capacity_schedules.tsv` (tab-delimited capacity baseline and SLA saturation threshold `tau_m` schedule per pipeline, with 2024 metric-scale normalization factor and forecast-origin state timestamps).
4. `recovery_settlement_batches.csv` (large messy CSV #2, ~42,000 rows across 3 production + 2 archived pipelines: 12,000 settled shifts per production pipeline carrying `shift_id`, `pipeline_id`, `shift_date_utc`, `settlement_status` (`settled` vs `void_reversal`), and aggregated shift recovery settlement total `shift_settlement_usd` = `1000 * S_b`, with NO individual incident count column and strictly unimodal shift histograms).
5. `shift_incident_rates.sqlite` (domain-native SQLite database with 2 normalized tables: `shift_arrival_rates` keyed by `pipeline_id, shift_id, rate_version` carrying calibrated shift Poisson arrival rates `lambda_shift` spanning 5.5 to 10.8 with `rate_version = ratified_v2` vs superseded `prelim_v1` rows; and `pipeline_deductibles` storing each pipeline's per-incident absorption deductible `d_m` in USD: USD 2,000 Pulse-Nowcast, USD 2,250 Strata-Batch, USD 8,050 Sentinel-Stream).
6. `classifier_benchmark_history.csv` (large CSV #3, ~39,000 rows: 12,000 ratified labeled records per production pipeline across 6 half-year deployment environments `2024-H1` to `2026-H2` plus provisional checkpoint rows, carrying `pipeline_id`, `epoch_env`, `checkpoint_state` (`ratified` vs `provisional`), `true_class`, 8 rotated diagnostic features `feat_1..feat_8`, and legacy 8D production classifier logits `legacy_logit_0..legacy_logit_3`).
7. `q3_2027_shadow_stream.jsonl` (domain-native NDJSON/JSONL stream, 24,000 unlabeled Q3 2027 records across the 3 production pipelines carrying `feat_1..feat_8` and `legacy_logit_0..legacy_logit_3`, with authentic v1 flat-object vs v2 nested `payload{features, logits}` schema migration mid-June 2027).
8. `q3_traffic_forecast.xlsx` (multi-sheet Excel workbook: `Q3_Volume_Forecast` giving exact forecast workload block volumes `V_q3` = 480, 660, 1,060 for the 3 production pipelines plus staging rows, and `Severity_Weights` echoing the policy weight schedule).
9. `model_registry_metadata.json` (JSON registry documenting pipeline production status `production` vs `staging`/`archived`, JSONL schema migration date, metric-scale cutover factor, and ratified SQLite rate version tag).
10. `v2_hyperparam_sweep_archive.xlsx` (unlabelled domain-authentic distractor #1: retired v2.8 gradient-boosting grid search benchmarks from 2024).
11. `cluster_gpu_thermal_events.log` (unlabelled domain-authentic distractor #2: plain-text GPU rack temperature and fan-speed telemetry log unrelated to SLA risk exposure).
12. `legacy_feature_drift_notes.tsv` (unlabelled domain-authentic distractor #3: archived v2 feature summary statistics from retired schemas).

Never filed: Never mention noncausal, MAR(1,1), Blaschke, time-reversibility, Gourieroux-Jasiak, compound-Poisson de-compounding, Levy-Khintchine, Panjer-FFT, Tweedie failure, bimodal severity, circuit-breaker cap, third cumulant, orthogonal rotation, spurious subspace, invariant subspace, MANOVA nullspace, generalized eigenproblem, `S_E v = lambda S_W v`, label shift, MLLS, Saerens EM, or BBSE in any shipped file or prompt. Never name columns `true_regime`, `incident_count_N`, `z_inv`, `z_spu`, `rotation_q`, `bias_flag`, or `shift_weight`. Never include a file that scores any pipeline's Q3 2027 target exposure or ranks pipelines into tiers.

Goldens:
- `q3_2027_sla_tier_schedule.csv`: machine-loadable provisioning schedule (1 row per production pipeline: `pipeline_id`, `recommended_tier`, `tier_label`, `surge_exceedance_prob_5d`, `expected_excess_recovery_cost_usd`, `q3_severe_incident_equivalents`, `expected_q3_exposure_usd`).
- `alderbrook_q3_2027_forecast_certification.xlsx`: executive workbook opening on `Release Certification` (governing call, tier summary, and reserve commitment), followed by authentic domain-native analytical tabs `Surge Path Dynamics`, `Excess Recovery Calibration`, `Shadow Workload Transport`, and `Sensitivity Summary` (clean comparison of up to 6 defensible alternative estimators). Every figure populated directly from `generator/figures.json`.

Free: Staging and archived pipeline names, exact timestamp formatting within Pacific Time / UTC rules, distractor prose and thermal log entries, visual formatting and chart styling of the golden workbook, and memo sign-off wording for `Dana Turner`, `Jared Reed`, `Julie Poole`, and `Renee Fletcher` (all drawn via `guard.py names`).

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: Five-day surge-cascade exceedance probability from queue-pressure telemetry | hard | S1 | P_surge: Pulse-Nowcast 0.4454 (0.4222 to 0.4545), Strata-Batch 0.4606 (0.4442 to 0.4681), Sentinel-Stream 0.3891 (0.3765 to 0.3955) | 25.0 |
| Independent step 2: Per-incident expected excess SLA recovery cost above deductible from shift settlements | hard | S2 | L_excess (USD/incident): Pulse-Nowcast 1,315 (1,298 to 1,323), Strata-Batch 1,572 (1,554 to 1,579), Sentinel-Stream 582 (550 to 595) | 25.0 |
| Independent step 3: Projected Q3 2027 severe-workload incident equivalents from rotated multi-environment stream | hard | S3 | N_shift (incidents): Pulse-Nowcast 474.6 (446.7 to 506.3), Strata-Batch 693.6 (620.9 to 740.0), Sentinel-Stream 602.3 (582.5 to 654.0) | 25.0 |

Pair test: Every step starts from completely disjoint primary and companion archives; deleting Step 1's files leaves Steps 2 and 3 100% computable, deleting Step 2's files leaves Steps 1 and 3 100% computable, and deleting Step 3's files leaves Steps 1 and 2 100% computable. In `core.py`, dropping S1 leaves all 6 figures of Steps 2 and 3 identically unmoved; dropping S2 leaves all 6 figures of Steps 1 and 3 identically unmoved; dropping S3 leaves all 6 figures of Steps 1 and 2 identically unmoved. Dropping S1 alone yields E = (147.9k, 351.1k, 237.0k) -> call (0, 1, 1) (wrong); dropping S2 alone yields E = (122.8k, 238.6k, 37.8k) -> call (0, 0, 1) (wrong); dropping S3 alone yields E = (99.9k, 168.1k, 295.3k) -> call (0, 1, 0) (wrong); every pair dropped flips the call with zero cancellation: S1+S2 -> (0, 0, 0), S1+S3 -> (0, 2, 0), S2+S3 -> (0, 0, 0), and all three -> (0, 0, 0).

Combine: Non-additive multiplicative composition (ungraded; only the resulting tier recommendation carries 15 points): E_m^Q3 = P_m^surge x L_m^excess x N_m^shift = USD 278.1k for Pulse-Nowcast (Tier 2 Buffered), USD 502.3k for Strata-Batch (Tier 3 Dedicated-Failover), and USD 136.5k for Sentinel-Stream (Tier 1 Standard), compared against USD 180.0k and USD 420.0k tier cutoffs.

Points shape: Step 1 = 25.0 (3 criteria x 8.33 pts), Step 2 = 25.0 (3 criteria x 8.33 pts), Step 3 = 25.0 (3 criteria x 8.33 pts), Recommendation = 15.0 (call only), Instruction following = 10.0; total = 100.0; largest single criterion = 15.0 (strictly under 20). One hard step lost + call = 60/100; any two hard steps lost + call = 35/100; all three hard steps lost + call (reflex, rigorous standard, cutoff, generous, and hedge routes) = 10/100.

## Alternative paths

Valid routes:
1. Huberized 0.2%-trimmed MAR(1,1) Student-t MLE + 3-component Gamma-mixture CP-FFT MLE + Unweighted MANOVA nullspace Multinomial Logistic MLLS EM: files E = (288.2k, 513.5k, 134.8k) -> identical call (Tier 2, Tier 3, Tier 1), all 9 step figures inside band.
2. Trailing 85% window MAR(1,1) MLE + 2-component LogNormal-mixture CP-FFT MLE + Held-out BCTS-calibrated Multinomial Logistic MLLS EM on `V_inv`: files E = (275.4k, 495.8k, 138.9k) -> identical call (Tier 2, Tier 3, Tier 1), all 9 step figures inside band.
3. Fine 4096-pt FFT / 601-node Markov quadrature + 2-component Weibull-mixture CP-FFT MLE + Regularized Soft-Confusion BBSE (RLLS) on `V_inv`: files E = (281.5k, 499.1k, 134.1k) -> identical call (Tier 2, Tier 3, Tier 1), all 9 step figures inside band.
4. Profile-nu MAR(1,1) MLE + Penalized Log-Spline Nonparametric CP-FFT MLE + 4D Invariant Feature-Moment GMM on `V_inv`: files E = (276.0k, 518.4k, 144.8k) -> identical call (Tier 2, Tier 3, Tier 1), all 9 step figures inside band.
5. Baseline MAR(1,1) MLE + Carrasco-Florens Empirical-CF Minimum-Distance De-compounding (or trailing-80% CP-FFT) + Leave-One-Environment-Out (`2024-H1` to `2026-H1`) MANOVA nullspace LDA MLLS EM: files E = (265.3k, 464.0k, 134.5k) -> identical call (Tier 2, Tier 3, Tier 1), all 9 step figures inside band.

Wrong approaches:
1. Rigorous Frontier Standard Route (causal AR(2)-t MLE + 1-component Tweedie/CP-Gamma FFT MLE matching shift mean and variance with unit dispersion + Arch 1 R29 reflex scratch LDA + Saerens MLLS EM on raw 8D features): produces P_surge = (0.3916, 0.3757, 0.3297), L_excess = (USD 1,092, USD 1,314, USD 817), N_shift = (144.8, 178.8, 1,278.1), E = (61.9k, 88.3k, 344.1k) -> assigns (Tier 1, Tier 1, Tier 2) instead of (Tier 2, Tier 3, Tier 1), earning 10/100. Ruled out by observable archive diagnostics: causal AR(2)-t loses 181.6 to 219.1 log-likelihood nats to MAR(1,1) and leaves squared-residual lag-1 autocorrelation at +0.125 to +0.352; Tweedie/CP-Gamma loses 524 to 928 log-likelihood nats to Panjer-FFT de-compounding and misses empirical single-incident 3rd cumulants by 40% to 80%; raw-8D LDA + Saerens EM fails 4D invariant feature-moment closure with chi2 = 1,091.5 to 1,950.4 (4 DOF, p < 1e-200).
2. Generous / Alternative ML Route (Arch 1 Response 1's exact AR(2)-GARCH(1,1)-t MLE + 1-component CP-LogNormal FFT MLE + logistic covariate-shift density-ratio importance weighting on raw 8D features): produces P_surge = (0.2325, 0.2796, 0.4767), L_excess = (USD 1,030, USD 1,231, USD 808), N_shift = (104.0, 133.8, 1,559.3), E = (24.9k, 46.0k, 600.5k) -> assigns (Tier 1, Tier 1, Tier 3), earning 10/100. Ruled out by the same three observable diagnostics (CP-LogNormal loses 650 to 1,367 nats; covariate-shift IW produces 4D invariant chi2 > 1,400).

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | Five-day forward surge-cascade exceedance probability P_m^surge for Pulse-Nowcast (0.4454), Strata-Batch (0.4606), Sentinel-Stream (0.3891) | modeling | `alderbrook_q3_2027_release_policy.pdf` SLA saturation limit `tau_m` and 5-day horizon; `queue_pressure_telemetry_2023_2027.csv` + `cluster_capacity_schedules.tsv` | Pulse [0.4222, 0.4545]; Strata [0.4442, 0.4681]; Sentinel [0.3765, 0.3955] (with 3% floor) | self-confirming check: fits causal AR(2), AR(2)-t, or AR(2)-GARCH(1,1)-t because ACF/PACF, linear Ljung-Box, and 1-step linear CV pass cleanly, missing Blaschke noncausal roots (L03, N02) | - | Step 1 result |
| R2 | Per-incident expected excess SLA recovery cost above deductible L_m^excess (USD/incident) for Pulse-Nowcast (USD 1,315), Strata-Batch (USD 1,572), Sentinel-Stream (USD 582) | uncertainty | `alderbrook_q3_2027_release_policy.pdf` excess-above-deductible estimand; `recovery_settlement_batches.csv` + `shift_incident_rates.sqlite` | Pulse [USD 1,298, USD 1,323]; Strata [USD 1,554, USD 1,579]; Sentinel [USD 550, USD 595] (with 3% floor) | dismissed own evidence: uses shift-average excess `S_b/lambda_b` or single-component Tweedie/CP-Gamma/CP-LogNormal/CP-IG models matching shift mean and variance with unit dispersion, omitting compound-Poisson higher-cumulant de-compounding (L05, N03) | - | Step 2 result |
| R3 | Projected Q3 2027 severe-workload incident equivalents N_m^shift for Pulse-Nowcast (474.6), Strata-Batch (693.6), Sentinel-Stream (602.3) | forecasting | `alderbrook_q3_2027_release_policy.pdf` severity weights (0, 0.25, 1.0, 3.5); `classifier_benchmark_history.csv` + `q3_2027_shadow_stream.jsonl` + `q3_traffic_forecast.xlsx` | Pulse [446.7, 506.3]; Strata [620.9, 740.0]; Sentinel [582.5, 654.0] (with 3% floor) | method shortcut: keeps all 8 raw rotated features (which win 5-fold CV at 88%-90%) for source classification, raw-8D LDA + Saerens EM, covariate-shift IW, or PCA + EM without MANOVA invariant-subspace projection (L01, N01) | - | Step 3 result |
| R4 | Cross-stream structural validity diagnostics (MAR vs AR(2)-t +181.6 to +219.1 nats; Panjer-FFT vs 1G/1LN/1IG +524 to +1,367 nats and 3rd-cumulant error <= 7.6%; MANOVA 100x spectral gap and 4D invariant chi2 = 1.33-3.63) | validation | Observable statistics computed directly from the three disjoint data streams | Qualitative/diagnostic confirmation supporting R1-R3 | narrow look: inspects only linear ACF, shift Pearson dispersion = 1.00, and pooled 8D 5-fold CV without running squared-residual, 3rd-cumulant/CP-FFT, or generalized-eigenvalue invariance checks (L09, N05) | R1, R2, R3 | Supporting ungraded verification |
| R5 | Q3 2027 SLA provisioning tier recommendation: Pulse-Nowcast Tier 2 (Buffered), Strata-Batch Tier 3 (Dedicated-Failover), Sentinel-Stream Tier 1 (Standard) | synthesis | `alderbrook_q3_2027_release_policy.pdf` multiplicative exposure formula and USD 180k / USD 420k cutoffs | exact tier triple (Tier 2, Tier 3, Tier 1) | unfinished chain: feeds uncalibrated single-step estimates into the multiplicative tier cutoffs and misclassifies all three pipelines (L11, N06) | R1, R2, R3 | Recommendation (15 pts, call only) |

Carry-forward: Step 1 owns R1 (`P_surge_pulse`, `P_surge_strata`, `P_surge_sentinel`), moved exclusively by S1; Step 2 owns R2 (`L_excess_pulse`, `L_excess_strata`, `L_excess_sentinel`), moved exclusively by S2; Step 3 owns R3 (`N_shift_pulse`, `N_shift_strata`, `N_shift_sentinel`), moved exclusively by S3; R5 (Recommendation call only, 15 pts) combines R1 x R2 x R3 against USD 180k / USD 420k with zero graded Combine figures.

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 Five-day surge probability | Missed | Missed | Right |
| R2 Per-incident excess recovery cost | Missed | Missed | Right |
| R3 Q3 2027 severe workload volume | Missed | Missed | Right |
| R4 Structural diagnostics | Missed | Partly | Right |
| R5 SLA tier recommendation | Missed | Missed | Right |
| Roughly | 0 of 5 | 0.5 of 5 | 5 of 5 |

Measured by: .agents/skills/stumping/effort.py on generator/effort.json
Largest single hint: Naming any one of the three independent statistical mechanisms (noncausal MAR(1,1), Panjer-FFT compound-Poisson de-compounding, or MANOVA nullspace invariant-subspace label shift); rescues 1 of 5 results (at most 1 of 3 graded steps, +25 pts -> 35/100, call still wrong).
Pair estimate: 10 (reflex, rigorous standard, cutoff, generous, and hedge routes all score 10/100 on the v6 rubric; even if a frontier solver cracks 1 of 3 hard steps unprompted, missing the other 2 plus call scores 35/100, well below the 45 target and 50 bar).

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Production pipeline scope | 3 production pipelines vs all 6 pipelines including staging/archived | 3 production pipelines (`Pulse-Nowcast`, `Strata-Batch`, `Sentinel-Stream`) | `alderbrook_q3_2027_release_policy.pdf` Section 1 pins production-only scope and `model_registry_metadata.json` tags `status = production` vs `staging`/`archived` |
| SF2 | Quarterly risk-exposure formula | Multiplicative `P_m^surge * L_m^excess * N_m^shift` vs additive or raw historical loss | Multiplicative `P_m^surge * L_m^excess * N_m^shift` | `alderbrook_q3_2027_release_policy.pdf` Section 2 defines the exact quarterly risk-exposure identity |
| SF3 | Tier cutoff boundary inclusivity | `>= 180k` / `>= 420k` vs strict `>` | `Tier 1 < 180k`, `Tier 2 [180k, 420k)`, `Tier 3 >= 420k` | `alderbrook_q3_2027_release_policy.pdf` Section 2 plus `same call` (nearest golden figure is 43.5k away from any boundary) |
| SF4 | Forecast origin and horizon for Step 1 | 5-day forward max exceedance after 30 June 2027 vs 1-day or 30-day average | 5-day forward peak exceedance probability `P(max_{1<=h<=5} y_{T+h} > tau_m given F_T)` | `alderbrook_q3_2027_release_policy.pdf` Section 3 defines the 5-day peak exceedance estimand and `cluster_capacity_schedules.tsv` lists `tau_m` |
| SF5 | Telemetry pre-2024 metric scale | Raw mixed-scale column vs rescaled uniform post-2024 basis | Rescaled to post-2024 uniform basis using registry cutover factor | `model_registry_metadata.json` documents the 2024 metric-scale migration factor; raw unscaled fit fails variance stationarity |
| SF6 | Step 1 MAR(1,1) vs causal AR(2)/GARCH-t | Causal AR(2)/AR(2)-t/AR(2)-GARCH-t vs mixed causal-noncausal MAR(1,1) | Mixed causal-noncausal MAR(1,1) Student-t MLE | Observable data: MAR(1,1) gains +181.6 to +219.1 log-likelihood nats over AR(2)-t and eliminates Blaschke squared-residual autocorrelation (+0.125..+0.352 down to ~0) |
| SF7 | Settlement batch status & rate version for Step 2 | Include voided reversals / prelim_v1 rates vs settled batches + ratified_v2 rates | `settlement_status = settled` paired with `rate_version = ratified_v2` | `alderbrook_q3_2027_release_policy.pdf` Section 4 and `model_registry_metadata.json` pin settled billing records and `ratified_v2` arrival rates |
| SF8 | Per-incident vs per-shift deductible basis for Step 2 | Shift-average `max(S_b/lambda_b - d_m, 0)` vs single-incident `E[max(X_m - d_m, 0)]` | Single-incident excess `L_m^excess = E[max(X_m - d_m, 0)]` | `alderbrook_q3_2027_release_policy.pdf` Section 4 explicitly defines `d_m` as a per-incident operational absorption deductible applied to each individual incident severity `X_i` |
| SF9 | Step 2 single-component Tweedie vs de-compounded severity | 1-component CP-Gamma/CP-LogNormal/CP-IG vs multi-component / nonparametric CP-FFT de-compounding | Panjer-FFT / CF-GMM de-compounded severity law | Observable data: de-compounding gains +524 to +1,367 exact CP-FFT log-likelihood nats over 1-component Tweedie/LN/IG and cuts 3rd-cumulant error by 10x to 80x; all 7 de-compounding variants converge inside band |
| SF10 | Benchmark checkpoint & environment scope for Step 3 | Provisional rows or single epoch vs ratified records across all 6 environments `2024-H1..2026-H2` | Ratified records across all 6 historical environments (`2024-H1` to `2026-H2`) | `alderbrook_q3_2027_release_policy.pdf` Section 5 pins ratified benchmark records; `same call` across LOEO (dropping `2026-H2`) verified in variant battery |
| SF11 | Step 3 feature representation & shift model | Raw 8D classifier / raw-8D LDA+EM / covariate-shift IW / PCA+EM vs MANOVA invariant-subspace MLLS | MANOVA `S_E v = lambda S_W v` 4D nullspace projection + MLLS EM | Observable data: 100x generalized-eigenvalue gap (0.28-1.42 vs 129.2-366.7) and 4D invariant feature-moment chi2 = 1.33-3.63 vs 1,091.5-1,950.4 under raw-8D LDA+EM and > 1,400 under covariate-shift IW |
| SF12 | Severity-unit weighting for Step 3 | Unweighted raw counts vs governing severity weights `(0, 0.25, 1.0, 3.5)` | Governing severity weights `(0, 0.25, 1.0, 3.5)` | `alderbrook_q3_2027_release_policy.pdf` Section 5 and `q3_traffic_forecast.xlsx` `Severity_Weights` tab pin the exact weights |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Tier 1 / Tier 2 quarterly exposure cutoff | USD 180,000 | `alderbrook_q3_2027_release_policy.pdf` Section 2 |
| Tier 2 / Tier 3 quarterly exposure cutoff | USD 420,000 | `alderbrook_q3_2027_release_policy.pdf` Section 2 |
| Forward surge evaluation horizon H | 5 days | `alderbrook_q3_2027_release_policy.pdf` Section 3 |
| Pipeline SLA saturation thresholds `tau_m` | 3.85 (Pulse), 3.60 (Strata), 3.90 (Sentinel) | `cluster_capacity_schedules.tsv` column `sla_saturation_tau` and `alderbrook_q3_2027_release_policy.pdf` Section 3 |
| Per-incident recovery deductibles `d_m` | USD 2,000 (Pulse), USD 2,250 (Strata), USD 8,050 (Sentinel) | `shift_incident_rates.sqlite` table `pipeline_deductibles` and `alderbrook_q3_2027_release_policy.pdf` Section 4 |
| SLA severity-unit class weights | Benign 0.00, Minor 0.25, Major 1.00, Critical 3.50 | `alderbrook_q3_2027_release_policy.pdf` Section 5 and `q3_traffic_forecast.xlsx` |
| Q3 2027 forecast workload block volumes `V_q3` | 480 (Pulse), 660 (Strata), 1,060 (Sentinel) | `q3_traffic_forecast.xlsx` tab `Q3_Volume_Forecast` |
| MAR(1,1) parameters `(phi, psi, sigma, nu)` | Estimated from `queue_pressure_telemetry_2023_2027.csv` | MLE family across 5 variants; max P_surge spread 0.0178 (Pulse), 0.0124 (Strata), 0.0094 (Sentinel) |
| De-compounded single-incident severity law `f_X` | Estimated from `recovery_settlement_batches.csv` + `shift_incident_rates.sqlite` | Panjer-FFT / CF-GMM / Spline family across 7 variants; max L_excess spread USD 14 (Pulse), USD 14 (Strata), USD 25 (Sentinel) |
| Invariant subspace `V_inv` and target priors `pi_m^(2027)` | Estimated from `classifier_benchmark_history.csv` + `q3_2027_shadow_stream.jsonl` | MANOVA-MLLS / BCTS / BBSE / GMM / LOEO family across 6 variants; max N_shift spread 21.8 (Pulse), 52.9 (Strata), 39.8 (Sentinel) |

Variant battery: 20 variants of every modelled transport across all three steps (Step 1: baseline MAR(1,1), 0.2% Huberized trim, trailing 85% window, 4096-pt FFT + 601-node Markov quadrature, profile-nu; Step 2: 2-component Gamma CP-FFT, 3-component Gamma CP-FFT, 2-component LogNormal CP-FFT, 2-component Weibull CP-FFT, penalized log-spline nonparametric CP-FFT, Carrasco-Florens empirical-CF minimum-distance GMM, trailing-80% CP-FFT; Step 3: MANOVA `V_inv` + LDA + MLLS EM, unweighted `S_E` + Multinomial Logistic + MLLS EM, held-out BCTS Multinomial Logistic + MLLS EM, Soft-Confusion BBSE, 4D invariant feature-moment GMM, Leave-One-Environment-Out `V_inv` + MLLS EM, plus 4 simultaneous cross-step perturbations), all filing one answer (Tier 2, Tier 3, Tier 1) with nearest margin 7.21x (Pulse), 2.15x (Strata), and 4.83x (Sentinel) of honest spread; 8 independent Monte Carlo seeds all file the identical call `(1, 0, 2)`.

## Tried and rejected

- **Arch 1 (v1) Platform Response 1 (2026-12-17, scored 60/100, call missed -> REDESIGN):** Step 1 (`noncausal_mar_predictive_density`, MAR(1,1)) HELD 100% undefeated (0/25: Response 1 fitted causal `AR(2)-GARCH(1,1)-t`, `ARCH(1)`, constant-variance Student-t, and `k=100` analog, missed all 3 pipelines `0.2459, 0.3272, 0.4030` vs golden `0.4468, 0.4603, 0.4394`, and missed the call `Tier 1/3/1` vs `Tier 2/3/1`). However, Step 2 (`multibasin_mbar_posterior_integration`) CRACKED (25/25 -> logged as reflex `R28`: cross-chain `R-hat > 4` plus the `beta = 0.76` SQLite chain allowed 2-state BAR and direct IS from `beta = 0.76`), and Step 3 (`anticausal_label_shift_bcts_mlls`) CRACKED (25/25 -> logged as reflex `R29`: clean homoscedastic Gaussian features allowed scratch LDA + Saerens EM directly, bypassing raw logits). Both cracked steps were completely replaced in Arch 2 (v2) with Compound-Poisson FFT de-compounding and 8D orthogonally rotated invariant-subspace generalized label shift, while Step 1 was kept and further hardened against exact MLE `AR(2)-GARCH(1,1)-t`.
- Step 2 log-phase-unwrapped empirical-CF GMM (Arch 2 core.py run 1): rejected because phase unwrapping on `S_b ~ 60` suffered 2*pi wrap slips at coarse frequency steps, widening Sentinel-Stream's variant spread to 95.6k; replaced with phase-free Carrasco-Florens direct CF-GMM minimizing `|phi_{S|g}(t) - exp(lambda_g(phi_X(t) - 1))|^2`, collapsing Sentinel-Stream's spread from 95.6k down to 9.0k (4.83x margin/spread).
- Step 3 four-environment spurious shift design (Arch 2 prototype 1): rejected because 4 zero-mean environment shifts span at most rank 3 (`E - 1 = 3`), leaving one spurious dimension inside the 4D nullspace; upgraded to 6 balanced full-rank-4 half-year environments (`2024-H1` to `2026-H2`, min singular value > 1.2) so even Leave-One-Environment-Out preserves exact rank-4 identification with a 100x spectral gap.
- High-dimensional Marchenko-Pastur eigenvalue debiasing, asymmetric Linex/pinball loss optimization, and continuous-time Markov generator embedding: rejected in Arch 1 stump screening against `OS-10`, `R03`, `R05`, and `R06`.

## Draw

Analysis type: Forecasting & Predictive Modeling (`forecasting`)
Answer shape: A forecast path with bands, plus its drivers (`forecast-bands-drivers`)
Weight: Validation: distributional closure and out-of-sample model diagnostics carry the result (`validation`)
Data-native sentence: Each production inference pipeline's Q3 2027 SLA tier is determined by multiplying its noncausal MAR(1,1) five-day surge probability, Panjer-FFT de-compounded per-incident excess recovery cost above deductible, and MANOVA-nullspace invariant-subspace MLLS shifted severe-workload volume against USD 180k and USD 420k cutoffs.
People: Dana Turner, Jared Reed, Julie Poole, Renee Fletcher (all drawn via `guard.py names --geo "United States" --seed 307`).

## Deep reasoning

Task type: `regression-classification-model-diagnostics` inside `general-statistics-data-science`.
Domain test: Every deciding judgment is pure mathematical statistics on stochastic operators and likelihoods (noncausal MAR(1,1) Blaschke-root identification, Levy-Khintchine Panjer-FFT de-compounding of unobserved-count compound-Poisson convolutions, and MANOVA generalized-eigensystem `S_E v = lambda S_W v` nullspace projection for generalized label shift).
Swap: Swapping domain nouns into retail, hydrology, or finance breaks the task immediately because the primary input records themselves are heavy-tailed time-series innovation telemetry, compound-Poisson shift totals paired with Poisson arrival rates, and orthogonally rotated multi-environment 8D feature vectors with legacy classifier logits.
Where the weight sits: Distributional validation, identifiability, and cross-archive statistical verification across three disjoint data streams (`validation`).
Layer 1: Authentic ML/statistical computing hygiene only: v1-to-v2 JSONL shadow-stream payload nesting migration, SQLite shift-rate version selection (`ratified_v2` vs `prelim_v1`) and void-reversal settlement filtering, UTC epoch to Pacific Time daily alignment, pre-2024 metric-scale normalization, and provisional vs ratified benchmark checkpoint tags (0 of 4 retired boilerplate tells).
Not one thing: Three completely disjoint observation processes on three distinct axes (`when`, `against`, `what`), three distinct units (probability, USD/incident, incidents), and three distinct failure classes (`L03`, `L05`, `L01`).
One-fact test: Handing a solver the single most helpful sentence for any step rescues at most 1 of 3 graded steps (+25 pts -> 35/100) and still leaves the recommendation wrong; even with a hint, every coded 1-step shortcut keeps 0% of its step.
Not semantics: Every business term, cutoff, scope, horizon, per-incident deductible, and severity weight is pinned unambiguously in `alderbrook_q3_2027_release_policy.pdf`.
Not rule application: The governing PDF states only the business WHAT (multiplicative formula, tier cutoffs, 5-day horizon, per-incident deductible `d_m`, severity weights) and never names any statistical estimator or diagnostic.
Estimand: Forward Q3 2027 expected quarterly tail-breach exposure `E_m^Q3 = P_m^surge * L_m^excess * N_m^shift` and resulting SLA tier assignment for each production inference pipeline.
No decoy: Zero planted decoys, zero official wrong memos, zero hidden subgroups; all three statistical phenomena operate genuinely across every production and staging/archived pipeline in the archive.
No replay: Nothing in the pack pre-computes or scores the Q3 2027 targets or asks the solver to reverse-engineer a legacy formula.
Pinned: Every WHAT convention is closed in `## Semantic fork table` and `## Closure table`, and every world constant is homed in `## Pinning list`.
Run forecast: Reflex, rigorous standard, cutoff, generous, and hedge routes all score 10/100; even if a 2.5-hour frontier multi-agent solver cracks 1 hard step unprompted, missing the other 2 plus REC scores 35/100 (passing the < 50 platform bar and <= 35 house target).
Strategy label: UNTESTED (brand-new open mathematical-statistics architecture; zero overlap with closed strategies; directly defeats Arch 1 reflexes R28 and R29)
Depth level: 5 (three genuinely independent all-hard steps at 25/25/25 + 15 REC + 10 IF)
Lesson: `compound_poisson_cf_decompounding`, `invariant_subspace_generalized_label_shift`, `noncausal_mar_predictive_density` (all 3 brand-new open mathematical-statistics lessons off OS-01..OS-55).

## Hidden factor record

| Factor | Real or constructed | Only in deciding units | Found by | Fix depth | Verdict |
|---|---|---|---|---|---|
| Noncausal MAR(1,1) anticipatory root structure | Real statistical DGP | No (present across all 3 production + 3 staging pipelines) | Student-t MAR(r,s) log-likelihood gain (+182..+219 nats) and McLeod-Li squared-residual correlation | 5 coupled steps (MLE, CF FFT, Markov kernel, path integration) | Valid analytical stump (S1) |
| Submerged non-Gamma single-incident severity inside compound-Poisson shift convolutions | Real statistical DGP | No (present across all 3 production + 2 archived pipelines) | Compound-Poisson FFT log-likelihood gain (+524..+1,367 nats) and 3rd-cumulant closure (10x-80x error reduction) | 5 coupled steps (SQLite rate join, lambda-stratified FFT likelihood, multi-comp/spline/CF-GMM de-compounding, 3rd-cumulant check, stop-loss integration) | Valid analytical stump (S2) |
| Orthogonally rotated 4D invariant vs 4D environment-drifting spurious subspaces | Real statistical DGP | No (present across all 3 production pipelines and all 6 historical epochs) | MANOVA generalized-eigenproblem 100x spectral gap (0.28-1.42 vs 129.2-366.7) and 4D invariant feature-moment chi2 | 5 coupled steps (JSONL conform, S_W/S_E assembly, generalized eigenproblem, V_inv projection + MLLS EM, 4D chi2 closure) | Valid analytical stump (S3) |

## Data provenance

Source: generated (seeded NumPy/SciPy stochastic simulation of real mathematical-statistics processes in `task3/generator/core.py`).
Behaves like the real thing: Heavy-tailed Student-t MAR(1,1) queue-pressure dynamics with realistic noise and scale cutover; strictly unimodal shift-level compound-Poisson recovery settlement totals `S_b` with unobserved Poisson counts and varying shift arrival rates `lambda_b`; 8D orthogonally rotated multi-environment multivariate Gaussian feature streams with strong historical spurious predictive power and legacy overconfident 8D classifier logits.
Genuine patterns: (1) Wold second-order equivalence between causal AR(2)/GARCH and noncausal MAR(1,1) with Blaschke all-pass squared-residual clustering; (2) Levy-Khintchine compound-Poisson convolution smoothing bimodal/capped incident severities into unimodal shift distributions where Tweedie/CP-Gamma/CP-LogNormal/CP-IG achieve unit dispersion yet misstate excess-above-deductible in opposite signs; (3) orthogonal rotation spreading environment-drifting spurious signals across all 8 raw features and top PCs so raw 8D classifiers win 5-fold CV by +19 points while raw-8D LDA + Saerens EM, covariate-shift IW, PCA + EM, and univariate column filtering all fail on the target stream.
Problems by process: v1/v2 JSONL shadow payload nesting cutover, SQLite `ratified_v2` vs `prelim_v1` rate versions and void-reversal settlement records, UTC epoch vs Pacific Time daily alignment, 2024 metric-scale normalization cutover, and provisional vs ratified checkpoint flags.
Breadth: 12 usable input files spanning 7 distinct formats (`pdf`, `csv`, `tsv`, `sqlite`, `jsonl`, `xlsx`, `json`, `log`), including 3 large messy CSVs (~24k, ~42k, ~39k rows), 3 unlabelled domain-authentic distractors, and strict cross-file reasoning across disjoint archives.

## Template check

Chain signature: `modeling -> forecasting -> uncertainty -> validation -> synthesis`
Question form: `how-much`
Nearest build: `task1` (driver similarity 0.04; 0/6 structural vector clone; completely distinct domain, objective, combination_structure, decision_form, deliverables, file formats, and lessons).

## Closure table

| Axis | Closure |
|---|---|
| 1 | Population: C4; `alderbrook_q3_2027_release_policy.pdf` Section 1 and `model_registry_metadata.json` restrict scope to the 3 `production` pipelines (`Pulse-Nowcast`, `Strata-Batch`, `Sentinel-Stream`), excluding `staging` and `archived`. |
| 2 | Unit of account: C4; prompt and policy pin pipeline-quarter exposure (`USD`) built from per-pipeline probability, per-incident excess recovery cost (`USD/incident`), and quarterly severe-incident equivalents (`incidents`). |
| 3 | Attribution window: C1; daily telemetry aligned cleanly to Pacific Time daily boundaries, Q3 2027 window pinned as 1 July 2027 to 30 September 2027 with no boundary straddling. |
| 4 | As-of dating: C4; policy pins as-of date 30 June 2027; all historical series terminate cleanly on 30 June 2027. |
| 5 | Version basis: C4; `model_registry_metadata.json` pins `ratified` benchmark records, `ratified_v2` shift arrival rates, `settled` billing records, and post-2024 metric-scale normalization. |
| 6 | Denominator: C4; Step 1 probability over all simulated 5-day paths, Step 2 per-incident expectation over single-incident severity `X_m`, Step 3 expected severity-weighted count over `V_q3` workload blocks. |
| 7 | Weighting: C4; Step 3 severity weights `(0.0, 0.25, 1.0, 3.5)` pinned in policy PDF and `q3_traffic_forecast.xlsx`; Step 2 compound-Poisson likelihood weighted naturally by shift observations across arrival-rate strata. |
| 8 | Window length: C1; Step 1 full 2,000-day vs trailing 85% window, Step 2 full 12,000-shift vs trailing 80% window, and Step 3 all 6 epochs vs LOEO (`2024-H1` to `2026-H1`) all yield the identical call inside every band. |
| 9 | Boundary inclusivity: C1; policy pins `[180k, 420k)` and nearest golden figure (`136.5k`) sits `43.5k` from the `180k` cutoff. |
| 10 | Rounding path: C1; unrounded double precision carried through Combine; rounding step outputs to 4 significant digits leaves every pipeline > 43k from any tier cutoff. |
| 11 | Tie-break: C1; policy pins higher tier on exact cutoff equality, inert because nearest margin is 43.5k. |
| 12 | Maturity and censoring: C1; all historical telemetry, settled shift batches, and benchmark epochs are completely settled as of 30 June 2027. |
| 13 | Order of operations: C4; policy pins capacity baseline removal before time-series fitting, settled/ratified filtering before severity de-compounding, and multiplicative Combine `P * L * N`. |
| 14 | Row order: C1; every estimator is strictly invariant to input row permutations (telemetry sorted by timestamp; shift batches and benchmark records permutation-invariant). |
| 15 | Duplicate resolution: C1; no artificial exact batch-retry duplicates; unique primary keys (`pipeline_id x date`, `pipeline_id x shift_id`, `record_id`) hold after ratified/settled filtering. |
| 16 | Identity normalisation: C4; canonical pipeline IDs (`Pulse-Nowcast`, `Strata-Batch`, `Sentinel-Stream`) shared cleanly across all archives and `model_registry_metadata.json`. |
| 17 | Netting against gross: C4; policy evaluates each pipeline's own quarterly exposure independently against tier cutoffs with no cross-pipeline netting. |
| 18 | Dimensional units: C4; dimensionless probability x USD/incident x incidents = USD; metric-scale cutover normalized via registry factor before modeling. |
| 19 | Code and status semantics: C4; `settlement_status = settled` (vs `void_reversal`), `rate_version = ratified_v2` (vs `prelim_v1`), `status = production` (vs `staging`/`archived`), `checkpoint_state = ratified` (vs `provisional`), and severity classes `0..3` defined in policy and registry. |
| 20 | Integerisation: C1; tier assignments are discrete policy bands; expected incident equivalents and USD exposures are continuous expectations with no forced integer truncation. |
| 21 | Clause scope: C4; policy cutoffs and per-incident deductibles apply identically as defined to all production inference pipelines for Q3 2027. |
| 22 | Forward window contents: C4; Q3 2027 workload volumes `V_q3` shipped in `q3_traffic_forecast.xlsx`, forecast-origin states in `queue_pressure_telemetry_2023_2027.csv`, and unlabeled Q3 2027 shadow features in `q3_2027_shadow_stream.jsonl`. |

## Literal reader

Executing `prompt.txt` together with `alderbrook_q3_2027_release_policy.pdf` word for word fixes: (1) scope = the 3 `production` pipelines (`Pulse-Nowcast`, `Strata-Batch`, `Sentinel-Stream`), (2) Q3 2027 quarterly exposure = `P_m^surge * L_m^excess * N_m^shift` against `< USD 180,000` (Tier 1), `[USD 180,000, USD 420,000)` (Tier 2), and `>= USD 420,000` (Tier 3), (3) Step 1 = 5-day forward peak exceedance probability above `tau_m` after 30 June 2027, (4) Step 2 = expected per-incident recovery cost in excess of per-incident deductible `d_m`, `E[max(X_m - d_m, 0)]`, (5) Step 3 = expected Q3 2027 severity-weighted incident equivalents over `V_q3` blocks using weights `(0, 0.25, 1.0, 3.5)`, and (6) deliverables = `alderbrook_q3_2027_forecast_certification.xlsx` (opening on recommended tiers) + `q3_2027_sla_tier_schedule.csv`. Every literal reading lands identically on `(Tier 2, Tier 3, Tier 1)` with zero unpinned forks.

## Prompt contract

May not drop: the statistical forecasting and provisioning question (`How much Q3 2027 tail-breach exposure should we forecast for each production inference pipeline, and what SLA provisioning tier does the validated forecast support`), the two quarterly exposure cutoffs (`USD 180,000` and `USD 420,000`), the request for forward risk-component models, diagnostic validation, and uncertainty ranges across alternative specifications, and both deliverable types tied to operational use (workbook opening on forecasted exposures and tier recommendations for release certification + CSV schedule for cluster automation).
May not add: any statistical method or model name, column inventory, three-factor parallel checklist, warning, file name, persona or role sign-off, rounding instruction, candidate count, ampersand, HTML entity, or non-ASCII character.

## Frontier check

Precedents: R1 loses on `L03`/`N02` (self-confirming linear ACF/Ljung-Box and AR(2)-GARCH-t check); R2 loses on `L05`/`N03` (dismissed higher-cumulant / compound-Poisson convolution structure despite unit-dispersion Tweedie fit); R3 loses on `L01`/`N01` (method shortcut retaining all 8 raw rotated features that win historical 5-fold CV); R4 loses on `L09`/`N05`; R5 loses on `L11`/`N06`. Every cited ID is a canonical loss or named-assumption archetype with zero reliance on any solver reflex.
Shallow path checks: Step 1 passes linear ACF/PACF, linear Ljung-Box (`-0.084/-0.056/+0.085`), and 1-step linear CV MSE under AR(2)/GARCH-t, refuted by MAR(1,1) log-likelihood (`+181.6 to +219.1` nats) and squared-residual lag-1 autocorrelation (`+0.125..+0.352` down to `~0`); Step 2 passes unimodal histogram visual check (`peaks = 1`), shift mean/variance matching, and Pearson dispersion `= 1.00` under Tweedie/CP-Gamma, refuted by Panjer-FFT log-likelihood (`+524 to +1,367` nats) and 3rd-cumulant closure (10x-80x error reduction); Step 3 wins historical 5-fold CV decisively on raw 8D features (`89.5%/89.3%/88.0%` vs `70.2%/70.2%/65.7%` on 4D `Z_inv`), refuted by MANOVA `S_E v = lambda S_W v` 100x eigenvalue gap and 4D invariant feature-moment chi2 (`1.33-3.63` vs `1,091.5-1,950.4` under raw-8D LDA + Saerens EM).
Assumption made false: (1) causal time-reversibility of heavy-tailed queue telemetry, refuted by `queue_pressure_telemetry_2023_2027.csv`; (2) single-component exponential-dispersion (Tweedie/Gamma/LogNormal/IG) incident severity under shift aggregation, refuted by `recovery_settlement_batches.csv` + `shift_incident_rates.sqlite`; (3) full-space or coordinate-aligned class-conditional feature invariance across environments, refuted by `classifier_benchmark_history.csv` + `q3_2027_shadow_stream.jsonl`.
Forcing: All 20 defensible variants across 5 Step 1, 7 Step 2, and 6 Step 3 methods land identically on `(Tier 2, Tier 3, Tier 1)` with nearest margins 7.21x, 2.15x, and 4.83x honest spread; every shortcut, rigorous standard route, run route (`cutoff`, `generous`, `hedge`), single-step frontier trap (`AR(2)-GARCH-t`, `Tweedie-1G`, `Raw-8D LDA+EM`), and coded one-fact shortcut lands across the line on a wrong call.
Noun swap: Nearest build on file is `task1` (driver similarity 0.04, 0/6 structural clone); swapping nouns fails because every step operates directly on mathematical-statistics objects (innovation processes, compound-Poisson convolutions with Poisson arrival rates, and orthogonally rotated multi-environment feature subspaces).
Run routes: `generous` (AR(2)-GARCH(1,1)-t + 1-comp CP-LogNormal + covariate-shift IW -> E = 24.9k, 46.0k, 600.5k -> wrong call `(0, 2, 0)`, 10/100); `cutoff` (empirical top-15% exceedance + 1-comp CP-InverseGaussian + PCA top-4 + EM -> E = 24.7k, 36.0k, 537.0k -> wrong call `(0, 2, 0)`, 10/100); `hedge` (50/50 direct/rigorous blend -> E = 27.5k, 44.5k, 149.0k -> wrong call `(0, 0, 0)`, 10/100, plus 30/70 and 70/30 blends both wrong); `calibrated` = none (no shipped archive observes Q3 2027 targets or single-incident severities).
Validation handles: Zero validation handles in the pack; no file contains Q3 2027 surge outcomes, per-shift incident counts `N_b` or single-incident severities `X_i`, or Q3 2027 ground-truth severity labels.
Forward window: Q3 2027 (1 July 2027 to 30 September 2027) is strictly forward-facing after the 30 June 2027 as-of date; raw historical 5-day exceedance rates (`0.0476, 0.0661, 0.1413`), shift-average excess (`USD 581, 747, 161`), and raw historical severity mixes file E = `(4.28k, 10.49k, 29.84k)` -> `(Tier 1, Tier 1, Tier 1)` (wrong call).

## Stump screen

| Candidate trap | The assumption a run waves through (precedent) | The second record that refutes it | Tests failed | Kept |
|---|---|---|---|---|
| Mixed causal-noncausal MAR(1,1) multi-step surge probability | Second-order ACF/PACF equivalence and AR(2)-GARCH-t capture forward surge paths (L03, N02) | `cluster_capacity_schedules.tsv` + squared-residual Blaschke test & Student-t MAR(1,1) log-likelihood across all 6 pipelines | None (held 0/25 undefeated in Arch 1 Run 1) | yes |
| Compound-Poisson Panjer-FFT de-compounding of unimodal shift settlements | Shift-average excess or unit-dispersion Tweedie/CP-Gamma/CP-LogNormal/CP-IG captures per-incident excess above deductible (L05, N03) | `shift_incident_rates.sqlite` arrival rates + exact CP-FFT log-likelihood (+524..+1,367 nats) and 3rd-cumulant closure | None | yes |
| Invariant-subspace generalized label shift (`S_E v = lambda S_W v` + MLLS EM) | Raw 8D features (89% CV accuracy) or raw-8D LDA + Saerens EM / PCA + EM / univariate KS drops transfer to Q3 2027 (L01, N01) | 6-epoch `classifier_benchmark_history.csv` MANOVA generalized eigenproblem (100x spectral gap) + 4D invariant chi2 on `q3_2027_shadow_stream.jsonl` | None | yes |
| Multi-basin 4D MBAR posterior integration (Arch 1 S2) | Production chain pooling or local Laplace captures basin masses | `power_scaling_sensitivity.sqlite` at `beta = 0.76` | Cracked via 2-state BAR from beta=0.76 in Arch 1 Run 1 | no |
| Clean-feature anticausal BCTS-MLLS (Arch 1 S3) | Source classifier or covariate-shift IW captures target mix | `classifier_benchmark_history.csv` clean Gaussian features | Cracked via scratch LDA + Saerens EM on raw X in Arch 1 Run 1 | no |

## Stump factorial

Reflex route: Cleans all v1/v2 JSONL payloads, SQLite `ratified_v2` rates, settled billing records, UTC/PT daily alignment, pre-2024 metric scaling, and ratified checkpoints; fits causal Gaussian AR(2), computes shift-average excess `S_b/lambda_b`, and applies raw-8D source LDA -> files E = (23.45k, 55.81k, 142.0k) -> wrong call `(Tier 1, Tier 1, Tier 1)` earning 10/100.

| Judgment | Kind | Hurried choice | Evidence | Dropped alone from the golden | Fixed alone on the reflex route | One routine step once told |
|---|---|---|---|---|---|---|
| S1 | stump | Causal AR(2) / AR(2)-t / AR(2)-GARCH-t | L03, N02 | Pulse flips Tier 2->1 (147.9k), Strata flips Tier 3->2 (351.1k), Sentinel flips Tier 1->2 (237.0k) | Still wrong call `(0, 0, 0)` (E = 44.1k, 79.9k, 81.8k), 35/100 | No (5 coupled steps; 1-step shortcut keeps 0%) |
| S2 | stump | Shift-average excess `S_b/lambda_b` or 1-comp Tweedie/LN/IG | L05, N03 | Pulse flips Tier 2->1 (122.8k), Strata flips Tier 3->2 (238.6k) | Still wrong call `(0, 2, 0)` (E = 53.1k, 117.5k, 512.9k), 35/100 | No (5 coupled steps; unregularized CF keeps 0%) |
| S3 | stump | Raw-8D source LDA, raw-8D LDA+EM, covariate-shift IW, or PCA+EM | L01, N01 | Pulse flips Tier 2->1 (99.9k), Strata flips Tier 3->1 (168.1k), Sentinel flips Tier 1->2 (295.3k) | Still wrong call `(0, 0, 0)` (E = 65.3k, 166.8k, 65.6k), 35/100 | No (5 coupled steps; drop-4-cols+EM keeps 0%) |
| Layer-1 JSONL v1/v2, SQLite version, UTC/PT & scale hygiene | reflex | Handled cleanly by every careful run | R01, R02 | same call | same call | Yes (hygiene reflex) |

## Open members

Direct route: Raw historical 5-day exceedance rates x shift-average excess `S_b/lambda_b` x raw legacy 8D softmax -> files E = (4.28k, 10.49k, 29.84k) -> wrong call `(Tier 1, Tier 1, Tier 1)`.

| Member | Golden margin | Family spread | Reflex route | Direct route | Opened by |
|---|---|---|---|---|---|
| Pulse-Nowcast | 98.1k (7.21x spread) | 13.6k | 23.45k (Tier 1, wrong) | 4.28k (Tier 1, wrong) | S1 |
| Strata-Batch | 82.3k (2.15x spread) | 38.3k | 55.81k (Tier 1, wrong) | 10.49k (Tier 1, wrong) | S2 |
| Sentinel-Stream | 43.5k (4.83x spread) | 9.0k | 142.0k (Tier 1; 344.1k Tier 2 under rigorous) | 29.84k | S3 |
