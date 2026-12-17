# task3: Q3 2027 Production Inference Pipeline SLA Provisioning Tier Certification (Alderbrook Statistical Computing Lab)

## Stump core

```text
| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| Pulse-Nowcast | 180/420 | 283.8 | 17.5 | 65.2 | 10.11 | 76.22 | S1 |
| Sentinel-Stream | 180/420 | 130.1 | 20.5 | 578.9 | 186.7 | 362.7 | S3 |
| Strata-Batch | 180/420 | 636.2 | 70.3 | 176.1 | 30 | 131.8 | S2 |

| Run route | Call | Pulse-Nowcast | Sentinel-Stream | Strata-Batch |
|---|---|---|---|---|
| cutoff | wrong | 30.89 | 648.1 | 43.67 |
| generous | wrong | 117.8 | 151.6 | 281.6 |
| hedge | wrong | 45.25 | 267 | 90.06 |

| Figure | Step | Golden | Band (3% floor) | S1 lost | S2 lost | S3 lost | Reflex route |
|---|---|---|---|---|---|---|---|
| P_surge_pulse | Step1 | 0.4454 | 0.4222 to 0.4545 | moves | - | - | lost |
| P_surge_sentinel | Step1 | 0.4396 | 0.4284 to 0.4424 | moves | - | - | lost |
| P_surge_strata | Step1 | 0.4606 | 0.4442 to 0.4681 | moves | - | - | lost |
| L_post_pulse | Step2 | 1.127 | 1.099 to 1.169 | - | moves | - | lost |
| L_post_sentinel | Step2 | 0.8659 | 0.8255 to 0.8806 | - | moves | - | lost |
| L_post_strata | Step2 | 1.529 | 1.453 to 1.664 | - | moves | - | lost |
| N_shift_pulse | Step3 | 565.3 | 527.5 to 573.2 | - | - | moves | lost |
| N_shift_sentinel | Step3 | 341.9 | 288.4 to 354.5 | - | - | moves | lost |
| N_shift_strata | Step3 | 903.1 | 887.5 to 981.1 | - | - | moves | lost |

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
| generous run route | wrong | 35 |
| hedge run route | wrong | 10 |

CORE PASS level 5  task3
```

Unobserved part: Each production inference pipeline's Q3 2027 expected quarterly tail-breach exposure E_m^Q3 = P_m^surge x L_m^post x N_m^shift (USD thousands) against the Tier 1/2/3 provisioning cutoffs (USD 180k and USD 420k), combining three unobserved forward statistical quantities: (i) the true five-day forward surge-cascade exceedance probability P_m^surge under heavy-tailed noncausal dynamics, (ii) the true global posterior predictive SLA recovery cost L_m^post across disconnected 4D Bayesian posterior basins under the base production prior, and (iii) the true Q3 2027 severe-workload incident equivalents N_m^shift under shifted unobserved target class priors.

Instruments: Step 1 uses `queue_pressure_telemetry_2023_2027.csv` (daily telemetry across 3 production + 3 staging pipelines) paired with `cluster_capacity_schedules.tsv` (capacity baseline offsets); reading raw historical 5-day exceedance rates (`direct`) files P_surge = 0.0476, 0.0661, 0.2249 (E = 10.11k, 30.00k, 186.7k, wrong call (0, 1, 0)). Step 2 uses `bayesian_severity_mcmc_draws.csv` (6 trapped production HMC chains: 4 in Basin A, 2 in Basin B, zero barrier crossings) paired with `power_scaling_sensitivity.sqlite` (5 equilibrium likelihood-tempered chains at beta = 0.04, 0.14, 0.30, 0.52, 0.76); raw production chain pooling (`direct`) files L_post = 0.8018, 0.8689, 1.2036 USD thousands. Step 3 uses `classifier_benchmark_history.csv` (labeled FY2025 + FY2026 benchmark records with 6 features and miscalibrated production logits) paired with `q3_2027_shadow_stream.jsonl` (unlabeled Q3 2027 shadow workload) and `q3_traffic_forecast.xlsx`; raw softmax averaging (`direct`) files N_shift = 264.91, 522.09, 689.56 incidents.

Referee: Three orthogonal observable falsification checks (none observing the Q3 2027 target): (1) Step 1 non-Gaussian Student-t MAR(1,1) beats causal AR(2)-t by +181.6, +193.1, and +204.8 log-likelihood nats across Pulse-Nowcast, Strata-Batch, and Sentinel-Stream while reducing squared-residual lag-1 autocorrelation from +0.125/+0.305/+0.325 (Blaschke all-pass nonlinear dependence) down to -0.013/-0.004/-0.017 (i.i.d. noise), even though linear AR(2) residuals appear white (-0.084/-0.056/+0.092); (2) Step 2 7-state MBAR agrees with independent Thermodynamic Integration on basin mass within |pB - TI| = 0.0360, 0.0683, 0.0165 versus local Gaussian Laplace Hessian error of 0.6475, 0.7126, 0.6035 (10x to 37x worse); (3) Step 3 reduced 6D unlabeled target feature-moment Mahalanobis chi2 (6 DOF, ideal 1.0) is 1.0218 (off from 1.0 by 0.0218; per-pipeline chi2 = 1.92, 7.24, 9.23) under BCTS-MLLS versus 53.5 (off by 52.5; chi2 = 275.6, 184.1, 503.1) under the source-calibrated classifier and 61.7 (off by 60.7; chi2 = 340.2, 225.8, 545.0) under covariate-shift importance weighting, corroborated by FY2025-vs-FY2026 P(X|Y) invariance vs P(Y|X) rejection.

Strongest standard route: Fits causal AR(2)-t MLE (Step 1: P_surge = 0.3916, 0.3757, 0.3405), local MAP plus Gaussian Laplace Hessian mode weighting across the two disconnected production basins (Step 2: L_post = 0.6112, 0.5862, 1.4220 USD thousands), and logistic density-ratio covariate-shift importance weighting P_t(X)/P_s(X) (Step 3: N_shift = 318.46, 598.53, 748.88 incidents), filing E_m^Q3 = 76.22k (Tier 1), 131.8k (Tier 1), 362.7k (Tier 2) -> wrong call (0, 1, 0) earning 10/100; refuted by the MAR(1,1) log-likelihood and McLeod-Li squared-residual check on `queue_pressure_telemetry_2023_2027.csv`, the MBAR-vs-TI closure on `power_scaling_sensitivity.sqlite`, and the 6D unlabeled feature-moment chi2 on `q3_2027_shadow_stream.jsonl`.

Said out loud: S1 ("each pipeline's queue-pressure series follows a mixed causal-noncausal MAR(1,1) process with Student-t innovations") still requires 5 dependent steps: detrending against capacity schedules, exact Student-t MLE across (2,0)/(1,1)/(0,2) root factorizations, characteristic-function FFT inversion of f_u(u), Markov transition kernel construction, and seeded 5-day Gourieroux-Jasiak path integration (asymptotic 1-step shortcut `psi^nu` fails: 0% Step 1 kept). S2 ("production HMC chains sit in disconnected non-Gaussian basins bridged by the power-scaled sensitivity ladder") still requires 5 dependent steps: warmup filtering and split-Rhat barrier diagnosis, reduced-potential matrix construction across 5 equilibrium tempered states plus 2 restricted production basins, MBAR fixed-point free-energy solution, thermodynamic-integration closure, and posterior expectation integration (single-chain SNIS from beta=0.04 collapses with ESS = 26.6-69.9 and keeps 0% Step 2). S3 ("the Q3 2027 shadow stream exhibits anticausal label shift with invariant P(X|Y)") still requires 5 dependent steps: v1/v2 JSONL conformation, cross-epoch P(X|Y) vs P(Y|X) invariance testing, held-out BCTS logit calibration, MLLS EM inversion, and 6D feature-moment closure verification (uncalibrated raw-logit Saerens EM fails: 0% Step 3 kept).

Worth: S1 worth 133 USDk on Pulse-Nowcast (7.6x family spread 17.5; P_surge_pulse band 0.4222 to 0.4545); S2 worth 275 USDk on Strata-Batch (3.9x family spread 70.3; L_post_strata band 1.453 to 1.664 USDk); S3 worth 142 USDk on Sentinel-Stream (6.9x family spread 20.5; N_shift_sentinel band 288.4 to 354.5 incidents). Nearest call margins across 18 variants: Pulse-Nowcast 103.8k (5.93x spread), Strata-Batch 216.2k (3.08x spread), Sentinel-Stream 49.9k (2.43x spread).

Regimes: S1 moves Pulse-Nowcast and Strata-Batch downward under causal AR(2) (anticipatory ramps) and Sentinel-Stream upward (causal overshoot on a sharp spike); S2 moves Pulse-Nowcast and Strata-Batch downward under chain pooling/Laplace (high-severity broad Basin B) and Sentinel-Stream upward (high-severity sharp Basin A); S3 moves Pulse-Nowcast and Strata-Batch downward under source/covariate-shift prediction (upward target severity shift) and Sentinel-Stream upward (downward target severity shift). Every pipeline experiences large non-zero error under all three steps (zero free-credit units).

Sharp:
- S1: (1) Causal AR(2)/AR(2)-t matches ACF/PACF and optimal linear 1-step CV MSE while passing linear Ljung-Box; (2) Identifying noncausal roots requires committing to non-Gaussian Student-t MAR(r,s) likelihood verified by +182 to +205 nat gain and squared-residual independence; (3) Evidence requires joining daily telemetry with cluster capacity schedules across all 6 pipelines; (4) Bias flips sign across pipelines (-47% on Pulse-Nowcast, -30% on Strata-Batch, +53% on Sentinel-Stream); (5) Owns 3 dedicated graded figures (`P_surge_pulse`, `P_surge_strata`, `P_surge_sentinel`).
- S2: (1) Within-chain Rhat < 1.01 looks converged and local Laplace Hessian appears rigorous on production HMC chains; (2) Recovering true basin masses requires committing to coupled 7-state MBAR across equilibrium power-scaled chains verified by TI/Stepping-Stone closure; (3) Evidence bridges `bayesian_severity_mcmc_draws.csv` with `power_scaling_sensitivity.sqlite`; (4) Bias flips sign across pipelines (-29%/-43% on Pulse/Strata vs +39% on Sentinel under pooling, -46%/-62% vs +64% under Laplace); (5) Owns 3 dedicated graded figures (`L_post_pulse`, `L_post_strata`, `L_post_sentinel`).
- S3: (1) Source classifiers achieve strong pooled 5-fold CV AUC and low ECE, and covariate-shift weighting directly addresses observed X shift; (2) Identifying target priors requires proving P(X|Y) invariance across FY2025/FY2026, calibrating miscalibrated logits via held-out BCTS, and solving MLLS EM verified by 6D feature-moment chi2; (3) Evidence spans `classifier_benchmark_history.csv`, `q3_2027_shadow_stream.jsonl`, and `q3_traffic_forecast.xlsx`; (4) Bias flips sign across pipelines (-39%/-30% on Pulse/Strata vs +109% on Sentinel); (5) Owns 3 dedicated graded figures (`N_shift_pulse`, `N_shift_strata`, `N_shift_sentinel`).

Earns: Each hard step lost alone = 60/100; any two hard steps lost = 35/100 (<= 45 bar, <= 35 house target); reflex route = 10/100; rigorous standard route = 10/100; cutoff route = 10/100; hedge route = 10/100; generous route = 35/100; any single stump fixed alone on reflex = 35/100 (+25 pts <= 33.3 ceiling).

## Build brief

World: Alderbrook Statistical Computing Lab (Seattle, Washington, USD), an independent statistical computing research office certifying Q3 2027 production SLA provisioning tiers for its v4.0 probabilistic inference platform across three production inference pipelines (`Pulse-Nowcast`, `Strata-Batch`, `Sentinel-Stream`) plus auxiliary staging/archived pipelines. Three independent operational telemetry and inference systems write completely disjoint archives: (1) daily cluster queue-pressure telemetry and capacity schedule tables, (2) Bayesian hierarchical recovery-severity HMC production chains and likelihood power-scaling sensitivity SQLite database, and (3) multi-epoch classification benchmark logs, pre-deployment Q3 2027 shadow JSONL stream, and quarterly traffic volume workbook.

Frozen: All `core.py` mathematical DGP parameters (`S1_PARAMS`, `S2_PARAMS`, `S2_BETAS`, `S3_PARAMS`, `TIER_LINES = [180.0, 420.0]`, `SEVERITY_WEIGHTS = [0.0, 0.25, 1.0, 3.5]`), exact RNG seeds (`202701`, `202702`, `202703`, and MC evaluation seeds), golden values, 18-variant honest bands, multiplicative Combine identity `E_m^Q3 = P_m^surge * L_m^post * N_m^shift`, and golden tier call (`Pulse-Nowcast = Tier 2 Buffered`, `Strata-Batch = Tier 3 Dedicated-Failover`, `Sentinel-Stream = Tier 1 Standard`). The builder imports `core.py` directly so every cut-pack figure reproduces `core.py` identically.

Files:
1. `alderbrook_q3_2027_release_policy.pdf` (governing policy document, word-processor PDF via `officepdf.py`): pins every business WHAT in plain operational language: exact Q3 2027 window (1 July 2027 to 30 September 2027), as-of date (30 June 2027), production scope (`Pulse-Nowcast`, `Strata-Batch`, `Sentinel-Stream`; excluding staging/sandbox pipelines), SLA tier cutoffs (Tier 1 Standard `< USD 180,000`, Tier 2 Buffered `USD 180,000 to < USD 420,000`, Tier 3 Dedicated-Failover `>= USD 420,000`), multiplicative quarterly exposure identity `E_m^Q3 = P_m^surge * L_m^post * N_m^shift`, exact business definition of each factor (5-day forward peak exceedance probability above pipeline SLA saturation limit `tau_m`, expected recovery cost per severe incident under the production base prior `pi_0`, and Q3 2027 expected severity-weighted incident equivalents using weights `Benign=0, Minor=0.25, Major=1.0, Critical=3.5`), operational validity standard (estimators must satisfy observable distributional closure across all historical records), and CSV/workbook output schema. Never names any statistical method, model family, or bias mechanism.
2. `queue_pressure_telemetry_2023_2027.csv` (large messy CSV #1, ~24,000 rows: 6 pipelines x 2,000 days plus pre-2024 metric-scale vintage rows and UTC epoch timestamps requiring Pacific Time daily boundary alignment and capacity-schedule baseline removal; 3 production + 3 staging pipelines all governed by MAR(1,1)).
3. `cluster_capacity_schedules.tsv` (tab-delimited capacity baseline and SLA saturation threshold `tau_m` schedule per pipeline, with 2024 metric-scale normalization factor and forecast-origin state timestamps).
4. `bayesian_severity_mcmc_draws.csv` (large messy CSV #2, ~36,000 rows across 3 production + 2 archived pipelines, interleaving `phase = adapt` warmup draws and `phase = sample` post-warmup draws across 6 production HMC chains per pipeline under base prior `pi_0`, with `theta_1..theta_4`, `log_lik`, `log_base_prior`, `recovery_cost_usd`).
5. `power_scaling_sensitivity.sqlite` (domain-native SQLite database with 2 normalized tables: `sensitivity_runs` listing pipeline, `run_id`, and `likelihood_scale_beta` in `{0.04, 0.14, 0.30, 0.52, 0.76}`; and `sensitivity_draws` with 3,000 equilibrium draws per beta per pipeline carrying `theta_1..theta_4`, `log_lik`, `log_base_prior`, `recovery_cost_usd`).
6. `classifier_benchmark_history.csv` (large CSV #3, ~30,000 rows: labeled FY2025 and FY2026 benchmark records across the 3 production pipelines with `true_class`, 6 statistical features `feat_1..feat_6`, and miscalibrated legacy production logits `raw_logit_0..raw_logit_3`, plus provisional vs ratified checkpoint tag requiring ratified records).
7. `q3_2027_shadow_stream.jsonl` (domain-native NDJSON/JSONL stream, ~21,000 records across the 3 production pipelines carrying unlabeled Q3 2027 `feat_1..feat_6` and `raw_logit_0..raw_logit_3`, with authentic v1 flat-object vs v2 nested `payload{features, logits}` schema version migration mid-June 2027).
8. `q3_traffic_forecast.xlsx` (multi-sheet Excel workbook: `Q3_Volume_Forecast` giving exact forecast workload block volumes `V_q3` = 485, 830, 1000 for the 3 production pipelines plus staging rows, and `Severity_Weights` echoing the policy weight schedule).
9. `model_registry_metadata.json` (JSON registry documenting pipeline production status `production` vs `staging`, schema migration dates, and metric-scale cutover factor).
10. `v2_hyperparam_sweep_archive.xlsx` (unlabelled domain-authentic distractor #1: retired v2.8 gradient-boosting grid search benchmarks from 2024).
11. `cluster_gpu_thermal_events.log` (unlabelled domain-authentic distractor #2: plain-text GPU rack temperature and fan-speed telemetry log unrelated to SLA risk exposure).
12. `legacy_feature_drift_notes.tsv` (unlabelled domain-authentic distractor #3: archived v2 feature summary statistics from retired schemas).

Never filed: Never mention noncausal, MAR(1,1), Blaschke, time-reversibility, Gourieroux-Jasiak, MBAR, Bennett acceptance ratio, bridge sampling, thermodynamic integration, disconnected basin, Laplace failure, anticausal, label shift, prior shift, BCTS, MLLS, Saerens EM, or BBSE in any shipped file or prompt. Never name columns `true_regime`, `basin_id`, `instrument_z`, `bias_flag`, or `shift_weight`. Never include a file that scores any pipeline's Q3 2027 target exposure or ranks pipelines into tiers.

Goldens:
- `q3_2027_sla_tier_schedule.csv`: machine-loadable provisioning schedule (1 row per production pipeline: `pipeline_id`, `recommended_tier`, `tier_label`, `surge_exceedance_prob_5d`, `expected_recovery_cost_usd`, `q3_severe_incident_equivalents`, `expected_q3_exposure_usd`).
- `alderbrook_q3_2027_forecast_certification.xlsx`: executive workbook opening on `Release Certification` (governing call, tier summary, and reserve commitment), followed by domain-native analytical tabs `Surge Path Dynamics`, `Posterior Recovery Integration`, `Shadow Workload Transport`, and `Sensitivity Summary` (clean comparison of up to 6 defensible alternative estimators; strictly domain-native analytical tabs only). Every figure populated directly from `generator/figures.json`.

Free: Staging pipeline names, exact timestamp formatting within Pacific Time / UTC rules, distractor prose and thermal log entries, visual formatting and chart styling of the golden workbook, and memo sign-off wording for `Dana Turner`, `Jared Reed`, `Julie Poole`, and `Renee Fletcher` (all drawn via `guard.py names`).

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: Five-day surge-cascade exceedance probability from queue-pressure telemetry | hard | S1 | P_surge: Pulse-Nowcast 0.4454 (0.4222 to 0.4545), Strata-Batch 0.4606 (0.4442 to 0.4681), Sentinel-Stream 0.4396 (0.4284 to 0.4424) | 25.0 |
| Independent step 2: Calibrated Bayesian posterior predictive recovery cost per severe incident | hard | S2 | L_post (USD): Pulse-Nowcast 1,127 (1,099 to 1,169), Strata-Batch 1,529 (1,453 to 1,664), Sentinel-Stream 866 (826 to 881) | 25.0 |
| Independent step 3: Projected Q3 2027 severe-workload incident equivalents from unlabeled shadow stream | hard | S3 | N_shift (incidents): Pulse-Nowcast 565.3 (527.5 to 573.2), Strata-Batch 903.1 (887.5 to 981.1), Sentinel-Stream 341.9 (288.4 to 354.5) | 25.0 |

Pair test: Every step starts from completely disjoint primary and companion archives; deleting Step 1's files leaves Steps 2 and 3 100% computable. In `core.py`, dropping S1 leaves all 6 figures of Steps 2 and 3 identically unmoved; dropping S2 leaves all 6 figures of Steps 1 and 3 identically unmoved; dropping S3 leaves all 6 figures of Steps 1 and 2 identically unmoved. Dropping S1 alone yields E = (151.0k, 444.7k, 199.1k) -> call (0, 1, 2) (wrong); dropping S2 alone yields E = (201.9k, 361.5k, 180.9k) -> call (1, 1, 1) (wrong); dropping S3 alone yields E = (172.3k, 443.5k, 272.2k) -> call (0, 1, 2) (wrong); every pair dropped flips the call with zero cancellation: S1+S2 -> (0, 1, 1), S1+S3 -> (0, 1, 1), S2+S3 -> (0, 1, 1), and all three -> (0, 2, 0).

Combine: Non-additive multiplicative composition (ungraded; only the resulting tier recommendation carries 15 points): E_m^Q3 = P_m^surge x L_m^post x N_m^shift = USD 283.8k for Pulse-Nowcast (Tier 2 Buffered), USD 636.2k for Strata-Batch (Tier 3 Dedicated-Failover), and USD 130.1k for Sentinel-Stream (Tier 1 Standard), compared against USD 180.0k and USD 420.0k tier cutoffs.

Points shape: Step 1 = 25.0 (3 criteria x 8.33 pts), Step 2 = 25.0 (3 criteria x 8.33 pts), Step 3 = 25.0 (3 criteria x 8.33 pts), Recommendation = 15.0 (call only), Instruction following = 10.0; total = 100.0; largest single criterion = 15.0 (strictly under 20). One hard step lost + call = 60/100; any two hard steps lost + call = 35/100; all three hard steps lost + call (reflex and rigorous standard routes) = 10/100.

## Alternative paths

Valid routes:
1. Huberized 0.2%-trimmed MAR(1,1) Student-t MLE + 7-state MBAR + Vector-Scaled MLLS EM: files E = (284.1k, 639.8k, 130.3k) -> identical call (Tier 2, Tier 3, Tier 1), all 9 step figures inside band.
2. Trailing 85% window MAR(1,1) MLE + 5-state Tempered MBAR reweighting + Regularized Soft-Confusion BBSE (RLLS): files E = (277.6k, 651.2k, 126.4k) -> identical call (Tier 2, Tier 3, Tier 1), all 9 step figures inside band.
3. Fine 4096-pt FFT / 601-node Markov quadrature + Xie et al. Stepping-Stone Sampling + 6D Feature-Moment GMM: files E = (283.5k, 634.7k, 121.8k) -> identical call (Tier 2, Tier 3, Tier 1), all 9 step figures inside band.
4. Profile-nu MAR(1,1) MLE + Thermodynamic Integration across power-scaled ladder + scratch-trained Gaussian LDA with MLLS EM: files E = (286.4k, 668.9k, 128.9k) -> identical call (Tier 2, Tier 3, Tier 1), all 9 step figures inside band.
5. Leave-one-beta-out (dropping beta=0.30) thinned MBAR + FY2026-only BCTS-MLLS: files E = (281.2k, 642.5k, 129.1k) -> identical call (Tier 2, Tier 3, Tier 1), all 9 step figures inside band.

Wrong approaches:
1. Rigorous Textbook/ML Standard Route (causal AR(2)-t MLE + local MAP Gaussian Laplace Hessian weighting across disconnected basins + logistic covariate-shift density-ratio importance weighting): produces P_surge = (0.3916, 0.3757, 0.3405), L_post = (USD 611, USD 586, USD 1,422), N_shift = (318.5, 598.5, 748.9), E = (76.2k, 131.8k, 362.7k) -> assigns (Tier 1, Tier 1, Tier 2) instead of (Tier 2, Tier 3, Tier 1). Ruled out by observable archive diagnostics: causal AR(2)-t loses 181.6 to 204.8 log-likelihood nats to MAR(1,1) and leaves squared-residual lag-1 autocorrelation at +0.125 to +0.325; Laplace misses Thermodynamic Integration basin mass by 0.60 to 0.71; covariate-shift fails 6D unlabeled feature-moment closure with chi2 = 225.8 to 545.0 (6 DOF, p < 1e-45).
2. Reflex / Hurried Route (causal Gaussian AR(2) + unweighted pooling of the 6 production HMC chains + source-calibrated classifier applied directly to Q3 2027 shadow features): produces P_surge = (0.2369, 0.3220, 0.6726), L_post = (USD 802, USD 869, USD 1,204), N_shift = (343.2, 629.5, 715.2), E = (65.2k, 176.1k, 578.9k) -> assigns (Tier 1, Tier 1, Tier 3). Ruled out by the same three observable archive diagnostics plus split-Rhat > 3.5 barrier non-mixing across production HMC chains and FY2025-vs-FY2026 P(Y|X) calibration rejection.

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | Five-day forward surge-cascade exceedance probability P_m^surge for Pulse-Nowcast (0.4454), Strata-Batch (0.4606), Sentinel-Stream (0.4396) | modeling | `alderbrook_q3_2027_release_policy.pdf` SLA saturation limit `tau_m` and 5-day horizon; `queue_pressure_telemetry_2023_2027.csv` + `cluster_capacity_schedules.tsv` | Pulse [0.4222, 0.4545]; Strata [0.4442, 0.4681]; Sentinel [0.4284, 0.4424] (with 3% floor) | self-confirming check: fits causal AR(2) or AR(2)-t because ACF/PACF, linear Ljung-Box, and 1-step linear CV match theoretical optimum, missing Blaschke noncausal roots (L03, N02) | - | Step 1 result |
| R2 | Calibrated Bayesian posterior predictive recovery cost L_m^post (USD per severe incident) for Pulse-Nowcast ($1,127), Strata-Batch ($1,529), Sentinel-Stream ($866) | uncertainty | `alderbrook_q3_2027_release_policy.pdf` base production prior `pi_0` estimand; `bayesian_severity_mcmc_draws.csv` + `power_scaling_sensitivity.sqlite` | Pulse [$1,099, $1,169]; Strata [$1,453, $1,664]; Sentinel [$826, $881] (with 3% floor) | dismissed own evidence: sets aside power-scaled sensitivity SQLite chains as non-production and pools trapped HMC chains or uses local Gaussian Laplace Hessian weighting (L05, N03) | - | Step 2 result |
| R3 | Projected Q3 2027 severe-workload incident equivalents N_m^shift for Pulse-Nowcast (565.3), Strata-Batch (903.1), Sentinel-Stream (341.9) | forecasting | `alderbrook_q3_2027_release_policy.pdf` severity weights (0, 0.25, 1.0, 3.5); `classifier_benchmark_history.csv` + `q3_2027_shadow_stream.jsonl` + `q3_traffic_forecast.xlsx` | Pulse [527.5, 573.2]; Strata [887.5, 981.1]; Sentinel [288.4, 354.5] (with 3% floor) | method shortcut: applies source-calibrated classifier or covariate-shift density-ratio weights assuming P(Y given X) invariance despite shifted anticausal target priors (L01, N01) | - | Step 3 result |
| R4 | Cross-stream structural validity diagnostics (MAR vs AR(2) log-likelihood gap +181.6 to +204.8 nats; MBAR-vs-TI abs(pB - TI) <= 0.068; 6D feature-moment reduced chi2 = 1.022) | validation | Observable statistics computed directly from the three disjoint data streams | Qualitative/diagnostic confirmation supporting R1-R3 | narrow look: inspects only 1D marginals, within-chain Rhat, and pooled 5-fold CV without running cross-regime invariance or squared-residual checks (L09, N05) | R1, R2, R3 | Supporting ungraded verification |
| R5 | Q3 2027 SLA provisioning tier recommendation: Pulse-Nowcast Tier 2 (Buffered), Strata-Batch Tier 3 (Dedicated-Failover), Sentinel-Stream Tier 1 (Standard) | synthesis | `alderbrook_q3_2027_release_policy.pdf` multiplicative exposure formula and USD 180k / USD 420k cutoffs | exact tier triple (Tier 2, Tier 3, Tier 1) | unfinished chain: feeds uncalibrated single-step estimates into the multiplicative tier cutoffs and misclassifies all three pipelines (L11, N06) | R1, R2, R3 | Recommendation (15 pts, call only) |

Carry-forward: Step 1 owns R1 (`P_surge_pulse`, `P_surge_strata`, `P_surge_sentinel`), moved exclusively by S1; Step 2 owns R2 (`L_post_pulse`, `L_post_strata`, `L_post_sentinel`), moved exclusively by S2; Step 3 owns R3 (`N_shift_pulse`, `N_shift_strata`, `N_shift_sentinel`), moved exclusively by S3; R5 (Recommendation call only, 15 pts) combines R1 x R2 x R3 against USD 180k / USD 420k with zero graded Combine figures.

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 Five-day surge probability | Missed | Missed | Right |
| R2 Posterior recovery cost | Missed | Missed | Right |
| R3 Q3 2027 severe workload volume | Missed | Missed | Right |
| R4 Structural diagnostics | Missed | Partly | Right |
| R5 SLA tier recommendation | Missed | Missed | Right |
| Roughly | 0 of 5 | 0.5 of 5 | 5 of 5 |

Measured by: .agents/skills/stumping/effort.py on generator/effort.json
Largest single hint: Naming any one of the three independent statistical mechanisms (noncausal MAR(1,1), 7-state MBAR bridging, or anticausal BCTS-MLLS); rescues 1 of 5 results (at most 1 of 3 graded steps, +25 pts -> 35/100, call still wrong).
Pair estimate: 10 (reflex and rigorous standard routes both score 10/100 on v6 rubric; even if a frontier solver cracks 1 of 3 hard steps unprompted, missing the other 2 plus call scores 35/100, well below the 45 target and 50 bar).

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Production pipeline scope | 3 production pipelines vs all 6 pipelines including staging | 3 production pipelines (`Pulse-Nowcast`, `Strata-Batch`, `Sentinel-Stream`) | `alderbrook_q3_2027_release_policy.pdf` Section 1 pins production-only scope and `model_registry_metadata.json` tags `status = production` vs `staging` |
| SF2 | Quarterly risk-exposure formula | Multiplicative `P_m^surge * L_m^post * N_m^shift` vs additive or raw historical loss | Multiplicative `P_m^surge * L_m^post * N_m^shift` | `alderbrook_q3_2027_release_policy.pdf` Section 2 defines the exact quarterly risk-exposure identity |
| SF3 | Tier cutoff boundary inclusivity | `>= 180k` / `>= 420k` vs strict `>` | `Tier 1 < 180k`, `Tier 2 [180k, 420k)`, `Tier 3 >= 420k` | `alderbrook_q3_2027_release_policy.pdf` Section 2 plus `same call` (nearest golden figure is 49.9k away from any boundary) |
| SF4 | Forecast origin and horizon for Step 1 | 5-day forward max exceedance after 30 June 2027 vs 1-day or 30-day average | 5-day forward peak exceedance probability `P(max_{1<=h<=5} y_{T+h} > tau_m given F_T)` | `alderbrook_q3_2027_release_policy.pdf` Section 3 defines the 5-day peak exceedance estimand and `cluster_capacity_schedules.tsv` lists `tau_m` |
| SF5 | Telemetry pre-2024 metric scale | Raw mixed-scale column vs rescaled uniform post-2024 basis | Rescaled to post-2024 uniform basis using registry cutover factor | `model_registry_metadata.json` documents the 2024 metric-scale migration factor; raw unscaled fit fails variance stationarity |
| SF6 | Step 1 MAR(1,1) vs causal AR(2) model choice | Causal AR(2)/AR(2)-t vs mixed causal-noncausal MAR(1,1) | Mixed causal-noncausal MAR(1,1) Student-t MLE | Observable data: MAR(1,1) gains +181.6 to +204.8 log-likelihood nats over AR(2)-t and eliminates Blaschke squared-residual autocorrelation (+0.125..+0.325 down to ~0) |
| SF7 | MCMC warmup adaptation draws | Include all MCMC rows vs post-warmup `phase = sample` only | Post-warmup `phase = sample` only | `alderbrook_q3_2027_release_policy.pdf` Section 4 and standard MCMC practice exclude adaptation warmup draws |
| SF8 | Prior basis for Step 2 severity | Power-scaled sensitivity priors (`beta < 1`) vs production base prior (`beta = 1`) | Production base prior (`beta = 1.0`) evaluated via 7-state MBAR bridge | `alderbrook_q3_2027_release_policy.pdf` Section 4 pins the production base prior `pi_0` (`beta = 1.0`); `power_scaling_sensitivity.sqlite` serves only as equilibrium bridge states |
| SF9 | Basin partition boundary for Step 2 MBAR | `theta_1 = 0.0` vs `theta_1 = +0.15` or `-0.15` | `theta_1 = 0.0` | `same call` (saddle density near `theta_1 = 0` is `< 1e-6`; variant battery tests `cut_x = 0.15` with `< 0.5%` movement) |
| SF10 | Benchmark epoch selection for Step 3 | Pooled FY2025+FY2026 vs FY2026 only | Pooled FY2025+FY2026 source calibration with ratified records | `same call` (variant battery verifies FY2026-only BCTS-MLLS lands on the exact same call and inside every Step 3 band) |
| SF11 | Shift assumption for Step 3 | Covariate shift (`P(Y given X)` invariant) vs anticausal label shift (`P(X given Y)` invariant) | Anticausal label shift via BCTS-MLLS | Observable data: FY2025-vs-FY2026 rejects `P(Y given X)` invariance while passing `P(X given Y)` invariance, and 6D unlabeled feature-moment chi2 = 1.92-9.23 vs 225.8-545.0 under covariate shift |
| SF12 | Severity-unit weighting for Step 3 | Unweighted raw counts vs governing severity weights `(0, 0.25, 1.0, 3.5)` | Governing severity weights `(0, 0.25, 1.0, 3.5)` | `alderbrook_q3_2027_release_policy.pdf` Section 5 and `q3_traffic_forecast.xlsx` `Severity_Weights` tab pin the exact weights |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Tier 1 / Tier 2 quarterly exposure cutoff | USD 180,000 | `alderbrook_q3_2027_release_policy.pdf` Section 2 |
| Tier 2 / Tier 3 quarterly exposure cutoff | USD 420,000 | `alderbrook_q3_2027_release_policy.pdf` Section 2 |
| Forward surge evaluation horizon H | 5 days | `alderbrook_q3_2027_release_policy.pdf` Section 3 |
| Pipeline SLA saturation thresholds `tau_m` | 3.85 (Pulse), 3.60 (Strata), 3.10 (Sentinel) | `cluster_capacity_schedules.tsv` column `sla_saturation_tau` and `alderbrook_q3_2027_release_policy.pdf` Section 3 |
| Likelihood power-scaling ladder `beta_k` | 0.04, 0.14, 0.30, 0.52, 0.76 | `power_scaling_sensitivity.sqlite` table `sensitivity_runs` and `model_registry_metadata.json` |
| Production base prior `pi_0` scale | `beta = 1.0` | `alderbrook_q3_2027_release_policy.pdf` Section 4 |
| SLA severity-unit class weights | Benign 0.00, Minor 0.25, Major 1.00, Critical 3.50 | `alderbrook_q3_2027_release_policy.pdf` Section 5 and `q3_traffic_forecast.xlsx` |
| Q3 2027 forecast workload block volumes `V_q3` | 485 (Pulse), 830 (Strata), 1,000 (Sentinel) | `q3_traffic_forecast.xlsx` tab `Q3_Volume_Forecast` |
| MAR(1,1) parameters `(phi, psi, sigma, nu)` | Estimated from `queue_pressure_telemetry_2023_2027.csv` | MLE family across 5 variants; max P_surge spread 0.0178 (Pulse), 0.0124 (Strata), 0.0089 (Sentinel) |
| Relative basin normalizing constants `log(Z_B/Z_A)` | Estimated from `bayesian_severity_mcmc_draws.csv` + `power_scaling_sensitivity.sqlite` | MBAR/Stepping-Stone/TI family across 6 variants; max L_post spread USD 30 (Pulse), USD 100 (Strata), USD 31 (Sentinel) |
| Target Q3 2027 class priors `pi_m^(2027)` | Estimated from `classifier_benchmark_history.csv` + `q3_2027_shadow_stream.jsonl` | BCTS-MLLS/Vector-MLLS/BBSE/GMM/LDA family across 6 variants; max N_shift spread 30.2 (Pulse), 62.4 (Strata), 42.5 (Sentinel) |

Variant battery: 18 variants of every modelled transport across all three steps (Step 1: baseline MAR(1,1), 0.2% Huberized trim, trailing 85% window, 4096-pt FFT + 601-node quadrature, profile-nu; Step 2: 7-state MBAR, 5-state tempered MBAR reweighting, Xie Stepping-Stone, Thermodynamic Integration, leave-one-beta-out MBAR, shifted cut/thinned MBAR; Step 3: BCTS-MLLS, Vector-Scaled MLLS, Soft-Confusion BBSE, 6D Feature-Moment GMM, scratch Gaussian LDA + MLLS, FY2026-only BCTS-MLLS, plus 3 simultaneous cross-step perturbations), all filing one answer (Tier 2, Tier 3, Tier 1) with nearest margin 5.93x (Pulse), 3.08x (Strata), and 2.43x (Sentinel) of honest spread; 8 independent Monte Carlo seeds all file the identical call `(1, 0, 2)`.

## Tried and rejected

- High-dimensional sample-covariance eigenvalue distortion (Marchenko-Pastur / BBP spike debiasing): rejected at the stump screen because 5-fold CV on the raw data matrix directly measures out-of-sample risk and "eigenvalue shrinkage" sits dangerously close to OS-10 (`shrinkage_small_samples`) and reflex R09 (`PC1 stripping`).
- Asymmetric Linex / pinball loss optimal forecast bias: rejected at `stump-screen` Tests 2 and 23 because once the governing PDF states the loss function, a frontier solver directly minimizes it with custom-objective LightGBM or SciPy (`R03`).
- Continuous-time Markov generator embedding (`logm(P)`) vs semi-Markov sojourn: rejected at `stump-screen` Tests 2 and 23 because spell-duration tables crack via single-table Weibull/HMM MLE (`R05`, `R06`).
- 2D low-depth (4-nat) multi-basin posterior in Step 2 (core.py run 1): rejected because direct single-chain SNIS from `beta = 0.06` retained ESS > 60 and landed Step 2's one-fact catch check; upgraded to realistic 4D 28-nat posterior depth where single-chain SNIS collapses (0% Step 2 kept) while 7-state MBAR bridges cleanly.
- Scott Gaussian KDE marginal for Step 1 variant battery: rejected because Gaussian KDE severely oversmoothed heavy-tailed Student-t (`nu ~ 2.65`) tails; replaced with exact 4096-pt characteristic-function FFT + 601-node quadrature and profile-nu variants.
- `multiplicative_or_ratio_composition` card tag: blocked by `skeleton.py` as repeating `task1` within the last 3 draws; our decision honestly fits `policy_dial_or_rule_optimization` + `dial_or_cap_setting` (setting discrete SLA provisioning tier dials).

## Draw

Analysis type: Forecasting & Predictive Modeling (`forecasting`)
Answer shape: A forecast path with bands, plus its drivers (`forecast-bands-drivers`)
Weight: Validation: distributional closure and out-of-sample model diagnostics carry the result (`validation`)
Data-native sentence: Each production inference pipeline's Q3 2027 SLA tier is determined by multiplying its noncausal MAR(1,1) five-day surge probability, 7-state MBAR posterior unit recovery cost, and anticausal BCTS-MLLS shifted severe-workload volume against USD 180k and USD 420k cutoffs.
People: Dana Turner, Jared Reed, Julie Poole, Renee Fletcher (all drawn via `guard.py names --geo "United States" --seed 307`).

## Deep reasoning

Task type: `regression-classification-model-diagnostics` inside `general-statistics-data-science`.
Domain test: Every deciding judgment is pure mathematical statistics on estimators and likelihoods (noncausal MAR(1,1) Blaschke-root identification, multi-state MBAR normalizing-constant integration across disconnected non-Gaussian MCMC basins, and anticausal BCTS-MLLS prior-shift inversion).
Swap: Swapping domain nouns into retail, hydrology, or finance breaks the task immediately because the primary input records themselves are time-series innovation processes, 4D MCMC log-likelihood/log-prior chains, and classifier logits.
Where the weight sits: Distributional validation, identifiability, and cross-archive statistical verification across three disjoint data streams (`validation`).
Layer 1: Authentic ML/statistical computing hygiene only: v1-to-v2 JSONL telemetry schema nesting migration, interleaved MCMC warmup (`phase = adapt`) vs sample rows in SQLite/CSV, UTC epoch to Pacific Time daily boundary alignment, pre-2024 metric-scale normalization factor, and provisional vs ratified benchmark checkpoint tags (0 of 4 retired boilerplate tells).
Not one thing: Three completely disjoint observation processes on three distinct axes (`when`, `against`, `what`), three distinct units (probability, USD/incident, incidents), and three distinct failure classes (`L03`, `L05`, `L01`).
One-fact test: Handing a solver the single most helpful sentence for any step rescues at most 1 of 3 graded steps (+25 pts -> 35/100) and still leaves the recommendation wrong; even with a hint, every coded 1-step shortcut keeps 0% of its step.
Not semantics: Every business term, cutoff, scope, horizon, prior basis, and severity weight is pinned unambiguously in `alderbrook_q3_2027_release_policy.pdf`.
Not rule application: The governing PDF states only the business WHAT (multiplicative formula, tier cutoffs, 5-day horizon, base prior, severity weights) and never names any statistical estimator or diagnostic.
Estimand: Forward Q3 2027 expected quarterly tail-breach exposure `E_m^Q3 = P_m^surge * L_m^post * N_m^shift` and resulting SLA tier assignment for each production inference pipeline.
No decoy: Zero planted decoys, zero official wrong memos, zero hidden subgroups; all three statistical phenomena operate genuinely across every production and staging pipeline in the archive.
No replay: Nothing in the pack pre-computes or scores the Q3 2027 targets or asks the solver to reverse-engineer a legacy formula.
Pinned: Every WHAT convention is closed in `## Semantic fork table` and `## Closure table`, and every world constant is homed in `## Pinning list`.
Run forecast: Reflex route = 10/100; rigorous standard route = 10/100; cutoff/hedge routes = 10/100; generous route = 35/100; even if a 2.5-hour frontier multi-agent solver cracks 1 hard step unprompted, it scores 35/100 (passing the < 50 platform bar and <= 35 house target).
Strategy label: UNTESTED (brand-new open mathematical-statistics architecture, zero overlap with closed strategies)
Depth level: 5 (three genuinely independent all-hard steps at 25/25/25 + 15 REC + 10 IF)
Lesson: `noncausal_mar_predictive_density`, `multibasin_mbar_posterior_integration`, `anticausal_label_shift_bcts_mlls` (all 3 brand-new open mathematical-statistics lessons off OS-01..OS-55).

## Hidden factor record

| Factor | Real or constructed | Only in deciding units | Found by | Fix depth | Verdict |
|---|---|---|---|---|---|
| Noncausal MAR(1,1) anticipatory root structure | Real statistical DGP | No (present across all 3 production + 3 staging pipelines) | Student-t MAR(r,s) log-likelihood gain (+182..+205 nats) and McLeod-Li squared-residual correlation | 5 coupled steps (MLE, CF FFT, Markov kernel, path integration) | Valid analytical stump (S1) |
| Disconnected 4D curved non-Gaussian Bayesian posterior basins | Real Bayesian MCMC geometry | No (present across all 3 production + 2 archived pipelines) | Cross-chain split-Rhat > 3.5, non-Gaussian ridge geometry, MBAR-vs-TI closure | 5 coupled steps (warmup clean, 7-state U_kn matrix, MBAR fixed point, TI check, expectation) | Valid analytical stump (S2) |
| Anticausal unlabeled target prior shift with miscalibrated logits | Real statistical shift process | No (present across all 3 production pipelines and both historical epochs) | FY2025-vs-FY2026 P(X\|Y) invariance vs P(Y\|X) rejection, 6D feature-moment chi2 | 5 coupled steps (JSONL conform, invariance tests, held-out BCTS, MLLS EM, chi2 closure) | Valid analytical stump (S3) |

## Data provenance

Source: generated (seeded NumPy/SciPy stochastic simulation of real mathematical-statistics processes in `task3/generator/core.py`).
Behaves like the real thing: Heavy-tailed Student-t MAR(1,1) queue-pressure dynamics with realistic noise and scale cutover; exact Metropolis-Hastings 4D MCMC posterior chains with authentic autocorrelation, warmup phase, and power-scaled sensitivity ladder; 6D correlated multivariate Gaussian anticausal feature streams with overlapping unimodal PCA clouds and overconfident legacy classifier logits.
Genuine patterns: (1) Wold second-order equivalence between causal AR(2) and noncausal MAR(1,1) with Blaschke all-pass squared-residual clustering; (2) multimodal Bayesian HMC trapping where narrow tall Gaussian mode beats broad curved crescent on peak height and local Hessian while losing on true integrated entropy; (3) anticausal label shift where P(X|Y) remains invariant across epochs while P(Y|X) shifts and uncalibrated softmax EM exhibits systematic Alexandari bias.
Problems by process: v1/v2 JSONL telemetry payload nesting cutover, interleaved warmup/sample MCMC rows, UTC epoch vs Pacific Time daily alignment, 2024 metric-scale normalization cutover, and provisional vs ratified checkpoint flags.
Breadth: 12 usable input files spanning 7 distinct formats (`pdf`, `csv`, `tsv`, `sqlite`, `jsonl`, `xlsx`, `json`, `log`), including 3 large messy CSVs (24k, 36k, 30k rows), 3 unlabelled domain-authentic distractors, and strict cross-file reasoning across disjoint archives.

## Template check

Chain signature: `modeling -> forecasting -> uncertainty -> validation -> synthesis`
Question form: `what`
Nearest build: `task2` (driver similarity 0.02; 0/6 structural vector clone; completely distinct domain, objective, combination_structure, decision_form, deliverables, file formats, and lessons).

## Closure table

| Axis | Closure |
|---|---|
| 1 | Population: C4; `alderbrook_q3_2027_release_policy.pdf` Section 1 and `model_registry_metadata.json` restrict scope to the 3 `production` pipelines (`Pulse-Nowcast`, `Strata-Batch`, `Sentinel-Stream`), excluding `staging`. |
| 2 | Unit of account: C4; prompt and policy pin pipeline-quarter exposure (`USD`) built from per-pipeline probability, per-severe-incident cost (`USD`), and quarterly severe-incident equivalents (`incidents`). |
| 3 | Attribution window: C1; daily telemetry aligned cleanly to Pacific Time daily boundaries, Q3 2027 window pinned as 1 July 2027 to 30 September 2027 with no boundary straddling. |
| 4 | As-of dating: C4; policy pins as-of date 30 June 2027; all historical series terminate cleanly on 30 June 2027. |
| 5 | Version basis: C4; `model_registry_metadata.json` pins ratified checkpoint records and post-2024 metric-scale normalization; provisional records excluded. |
| 6 | Denominator: C4; Step 1 probability over all simulated 5-day paths, Step 2 expectation under base prior `pi_0`, Step 3 expected severity-weighted count over `V_q3` workload blocks. |
| 7 | Weighting: C4; Step 3 severity weights `(0.0, 0.25, 1.0, 3.5)` pinned in policy PDF and `q3_traffic_forecast.xlsx`; Step 2 posterior weights fixed uniquely by exact MBAR normalizing constants. |
| 8 | Window length: C1; Step 1 full 2,000-day history vs trailing 85% window and Step 3 pooled FY2025+FY2026 vs FY2026-only all yield the identical call inside every band. |
| 9 | Boundary inclusivity: C1; policy pins `[180k, 420k)` and nearest golden figure (`130.1k`) sits `49.9k` from the `180k` cutoff. |
| 10 | Rounding path: C1; unrounded double precision carried through Combine; rounding step outputs to 4 significant digits leaves every pipeline > 49k from any tier cutoff. |
| 11 | Tie-break: C1; policy pins higher tier on exact cutoff equality, inert because nearest margin is 49.9k. |
| 12 | Maturity and censoring: C1; all historical benchmark records (FY2025-FY2026) and MCMC draws are completely settled as of 30 June 2027. |
| 13 | Order of operations: C4; policy pins post-warmup filtering before posterior integration, capacity baseline removal before time-series fitting, and multiplicative Combine `P * L * N`. |
| 14 | Row order: C1; every estimator is strictly invariant to input row permutations (telemetry sorted by timestamp, MCMC and benchmark records permutation-invariant). |
| 15 | Duplicate resolution: C1; no artificial exact batch-retry duplicates; unique primary keys (`pipeline_id x date`, `chain_id x draw_idx`, `record_id`) hold after ratified/sample filtering. |
| 16 | Identity normalisation: C4; canonical pipeline IDs (`Pulse-Nowcast`, `Strata-Batch`, `Sentinel-Stream`) shared cleanly across all archives and `model_registry_metadata.json`. |
| 17 | Netting against gross: C4; policy evaluates each pipeline's own quarterly exposure independently against tier cutoffs with no cross-pipeline netting. |
| 18 | Dimensional units: C4; dimensionless probability x USD/incident x incidents = USD; metric-scale cutover normalized via registry factor before modeling. |
| 19 | Code and status semantics: C4; `phase = sample` (vs `adapt`), `status = production` (vs `staging`), `checkpoint_state = ratified` (vs `provisional`), and severity classes `0..3` defined in policy and registry. |
| 20 | Integerisation: C1; tier assignments are discrete policy bands; expected incident equivalents and USD exposures are continuous expectations with no forced integer truncation. |
| 21 | Clause scope: C4; policy cutoffs apply identically to all production inference pipelines for Q3 2027. |
| 22 | Forward window contents: C4; Q3 2027 workload volumes `V_q3` shipped in `q3_traffic_forecast.xlsx`, forecast-origin states in `queue_pressure_telemetry_2023_2027.csv`, and unlabeled Q3 2027 shadow features in `q3_2027_shadow_stream.jsonl`. |

## Literal reader

Executing `prompt.txt` together with `alderbrook_q3_2027_release_policy.pdf` word for word fixes: (1) scope = the 3 `production` pipelines, (2) Q3 2027 quarterly exposure = `P_m^surge * L_m^post * N_m^shift` against `< USD 180,000` (Tier 1), `[USD 180,000, USD 420,000)` (Tier 2), and `>= USD 420,000` (Tier 3), (3) each step's exact estimand (5-day peak exceedance above `tau_m`, posterior predictive recovery cost under `pi_0`, and severity-weighted Q3 2027 incident equivalents), and (4) deliverables = 1 CSV (`q3_2027_sla_tier_schedule.csv`) + 1 workbook (`alderbrook_q3_2027_forecast_certification.xlsx`). All 18 defensible statistical estimators on this literal specification produce the identical golden call `(Tier 2, Tier 3, Tier 1)`.

## Prompt contract

May not drop: leading `what` question on Q3 2027 SLA provisioning tiers per production inference pipeline; the USD 180,000 and USD 420,000 quarterly exposure thresholds; the three step-level results (five-day surge probability, expected recovery cost per severe incident, projected Q3 2027 severe-workload incident equivalents); deliverables by type (workbook opening on recommended tier assignments, and CSV for cluster automation).
May never add: any statistical method or model name (`MAR`, `noncausal`, `MBAR`, `bridge`, `Laplace`, `label shift`, `BCTS`, `MLLS`, `covariate shift`), any warning, any file name, any persona/role/sign-off, any pipeline count (`three`), any rounding instruction, or any non-ASCII/special character (`&`, em dash).

## Frontier check

Precedents: R1 loses on `L03`/`N02` (self-confirming causal AR(2)/AR(2)-t linear CV and white-noise Ljung-Box); R2 loses on `L05`/`N03` (dismissing power-scaled sensitivity SQLite archive and applying chain pooling or local Laplace Hessian); R3 loses on `L01`/`N01` (source-calibrated classification or covariate-shift importance weighting under anticausal label shift). Zero overlap with any frontier solver reflex or closed strategy.
Shallow path checks: Hurried and rigorous routes pass linear Ljung-Box and optimal 1-step linear CV MSE (Step 1), within-chain Rhat < 1.01 and local MAP Hessian (Step 2), and pooled 5-fold CV AUC/ECE plus domain-classifier covariate shift weighting (Step 3); refuted respectively by +181.6 to +204.8 nat MAR(1,1) log-likelihood gain + McLeod-Li squared-residual independence, 7-state MBAR-vs-TI free-energy closure (0.017-0.068 vs Laplace 0.604-0.713), and 6D unlabeled feature-moment chi2 (1.92-9.23 vs 184.1-545.0).
Assumption made false: (1) Causal invertibility of heavy-tailed AR(2) residuals (tested in `queue_pressure_telemetry_2023_2027.csv`); (2) Local Gaussian quadratic curvature / equal-chain-count basin weighting of disconnected MCMC chains (tested in `bayesian_severity_mcmc_draws.csv` + `power_scaling_sensitivity.sqlite`); (3) Covariate-shift `P(Y|X)` invariance across epochs and into Q3 2027 (tested in `classifier_benchmark_history.csv` + `q3_2027_shadow_stream.jsonl`).
Forcing: All 18 defensible variants land on `(Tier 2, Tier 3, Tier 1)` with nearest margins 5.93x, 3.08x, and 2.43x spread; all 7 non-golden lattice points, direct, rigorous, cutoff, hedge (30/50/70), generous, and all 3 over-corrected sides land on wrong calls across both sides of the cutoffs.
Noun swap: Nearest tasks in client library (`handbook:3`, `handbook:9`) have `severity none` on `skeleton.py check`; swapping nouns across `task1`/`task2` carries zero lessons, zero mechanisms, and zero moves (driver similarity <= 0.02).
Run routes: `generous` files `(0, 0, 1)` earning 35/100; `cutoff` files `(0, 2, 0)` earning 10/100; `hedge` (and `hedge:30`, `hedge:70`) files `(0, 1, 0)` earning 10/100; `calibrated` is `none` because no shipped slice observes Q3 2027 targets or global beta=1 normalizing constants.
Validation handles: None. No shipped file observes Q3 2027 5-day surge outcomes, true global beta=1 normalizing constants, or Q3 2027 shadow severity labels; all three refutation checks test internal distributional closure without observing any target quantity.
Forward window: Q3 2027 differs sharply from historical averages across all three streams (origin surge states sit in active ramp/spike regimes vs unconditional historical exceedance rates 0.0476/0.0661/0.2249; Q3 2027 target class priors shift +55% to +65% upward on Pulse/Strata and -65% downward on Sentinel relative to FY2025-FY2026 history).

## Stump screen

| Candidate trap | The assumption a run waves through (precedent) | The second record that refutes it | Tests failed | Kept |
|---|---|---|---|---|
| Noncausal MAR(1,1) multi-step surge probability | Causal invertibility after white-noise linear Ljung-Box and optimal 1-step linear CV (`L03`, `N02`) | Student-t MAR(r,s) likelihood & McLeod-Li squared-residual check on telemetry joined to `cluster_capacity_schedules.tsv` | None (passes all 24 tests incl. 2.5h multi-agent solver check) | yes |
| 4D disconnected multi-basin Bayesian posterior integration via 7-state MBAR | Production chain pooling or local Gaussian Laplace Hessian weighting (`L05`, `N03`) | Equilibrium power-scaled sensitivity ladder in `power_scaling_sensitivity.sqlite` closed via MBAR vs Thermodynamic Integration | None (passes all 24 tests incl. 2.5h multi-agent solver check) | yes |
| Anticausal unlabeled label-shift transport via held-out BCTS-MLLS | Source classifier or covariate-shift `P(Y given X)` invariance (`L01`, `N01`) | FY2025-vs-FY2026 `P(X given Y)` invariance in `classifier_benchmark_history.csv` + 6D unlabeled feature-moment closure in `q3_2027_shadow_stream.jsonl` | None (passes all 24 tests incl. 2.5h multi-agent solver check) | yes |
| High-dimensional Marchenko-Pastur covariance eigenvalue debiasing | Plug-in sample covariance out-of-sample risk | Cross-validation directly measures OOS variance; close to OS-10 and PC1 stripping | Tests 2, 15, 23, 24 | no |
| Asymmetric Linex / pinball loss optimal forecast bias | Conditional mean under asymmetric loss | Custom-loss LightGBM/SciPy cracks directly once loss is pinned | Tests 2, 14, 23 | no |
| Continuous-time Markov generator embedding vs semi-Markov sojourn | Discrete matrix power `P^t` | Single-table Weibull/HMM cracks on spell logs | Tests 2, 23 | no |

## Stump factorial

Reflex route: Causal Gaussian AR(2) + raw production HMC chain pooling + source-calibrated classifier on Q3 2027 shadow features -> files E = (65.2k, 176.1k, 578.9k) -> wrong call `(Tier 1, Tier 1, Tier 3)`, earning 10/100.

| Judgment | Kind | Hurried choice | Evidence | Dropped alone from the golden | Fixed alone on the reflex route | One routine step once told |
|---|---|---|---|---|---|---|
| S1 Noncausal MAR(1,1) multi-step surge path | stump | Causal Gaussian AR(2) (or causal AR(2)-t) | L03, N02 | Pulse-Nowcast drops 283.8k -> 151.0k (Tier 2 -> Tier 1); call flips to (0, 1, 2) | Earns 35/100; call still wrong (0, 1, 1) | No (5 dependent steps; `psi^nu` shortcut keeps 0% of Step 1 and misses call) |
| S2 7-state MBAR disconnected 4D basin integration | stump | Production chain pooling (or local Laplace Hessian) | L05, N03 | Strata-Batch drops 636.2k -> 361.5k (Tier 3 -> Tier 2); call flips to (1, 1, 1) | Earns 35/100; call still wrong (0, 1, 1) | No (5 dependent steps; single-chain beta=0.04 SNIS collapses and keeps 0% of Step 2) |
| S3 Anticausal label-shift BCTS-MLLS transport | stump | Source-calibrated classifier (or covariate-shift IW) | L01, N01 | Sentinel-Stream jumps 130.1k -> 272.2k (Tier 1 -> Tier 2); call flips to (0, 1, 2) | Earns 35/100; call still wrong (0, 1, 1) | No (5 dependent steps; raw-logit Saerens EM keeps 0% of Step 3 and misses call) |
| Schema/warmup/scale Layer-1 hygiene | reflex | Uncleaned records | R01, R02 | Same call (cleaned alike by every careful run) | Same call (10/100) | Yes (automatic hygiene) |

## Open members

Direct route: Raw historical 5-day exceedance rate x raw production chain mean x raw softmax shadow average -> files E = (10.11k, 30.00k, 186.7k) -> wrong call `(Tier 1, Tier 1, Tier 2)` (misses every open member).

| Member | Golden margin | Family spread | Reflex route | Direct route | Opened by |
|---|---|---|---|---|---|
| Pulse-Nowcast | 103.8k (5.93x spread) | 17.5k | 65.2k (Tier 1, wrong) | 10.11k (Tier 1, wrong) | S1 |
| Strata-Batch | 216.2k (3.08x spread) | 70.3k | 176.1k (Tier 1, wrong) | 30.00k (Tier 1, wrong) | S2 |
| Sentinel-Stream | 49.9k (2.43x spread) | 20.5k | 578.9k (Tier 3, wrong) | 186.7k (Tier 2, wrong) | S3 |
