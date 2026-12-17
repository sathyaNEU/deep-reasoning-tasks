## Tags
Domain: Machine Learning Research / General Statistics & Data Science
Task type: Regression, classification & model diagnostics
Analysis type: Forecasting & Predictive Modeling

## Final Recommendation
Assign Pulse-Nowcast to Tier 2 (Buffered), Strata-Batch to Tier 3 (Dedicated-Failover), and Sentinel-Stream to Tier 1 (Standard) for Q3 2027, rejecting standard single-table Tier 1 allocations for Pulse-Nowcast and Strata-Batch and rejecting Tier 2 or Tier 3 over-provisioning for Sentinel-Stream. Across the five-day forward surge horizon, Pulse-Nowcast carries a 0.4468 exceedance probability, Strata-Batch carries 0.4603, and Sentinel-Stream carries 0.4394. Under the production base prior, posterior expected recovery cost per severe incident is USD 1,127 for Pulse-Nowcast, USD 1,529 for Strata-Batch, and USD 866 for Sentinel-Stream. Projected Q3 2027 severe-workload incident equivalents stand at 546.3 for Pulse-Nowcast, 927.6 for Strata-Batch, and 336.2 for Sentinel-Stream.

## Supplementary Questions

### q3_2027_sla_tier_schedule.csv
Machine-loadable provisioning schedule holding one row per production pipeline with recommended tier, tier label, component estimates, and expected Q3 2027 exposure.

1. Five-day forward surge exceedance probability (dimensionless probability, 1 July 2027 through 5 July 2027) for each production pipeline:
   a. Pulse-Nowcast: 0.4468 (band 0.4200 to 0.4602).
   b. Strata-Batch: 0.4603 (band 0.4300 to 0.4741).
   c. Sentinel-Stream: 0.4394 (band 0.4262 to 0.4526).

2. Posterior expected SLA recovery cost per severe incident (USD, under production base prior scale 1.0) for each production pipeline:
   a. Pulse-Nowcast: USD 1,127 (band USD 1,093 to USD 1,161).
   b. Strata-Batch: USD 1,529 (band USD 1,483 to USD 1,630).
   c. Sentinel-Stream: USD 866 (band USD 826 to USD 895).

3. Projected Q3 2027 severe-workload incident equivalents (incidents, severity-weighted under policy weights 0.00, 0.25, 1.00, 3.50) for each production pipeline:
   a. Pulse-Nowcast: 546.3 incidents (band 530.0 to 562.7).
   b. Strata-Batch: 927.6 incidents (band 899.8 to 955.5).
   c. Sentinel-Stream: 336.2 incidents (band 302.0 to 346.3).

### alderbrook_q3_2027_forecast_certification.xlsx
Executive certification workbook opening on Release Certification with the tier schedule and component summary, supported by Surge Path Dynamics, Posterior Recovery Integration, Shadow Workload Transport, and Sensitivity Summary.

## Step-by-Step

### Independent step 1: Five-day forward surge exceedance probability from queue-pressure telemetry
1. Filtered `queue_pressure_telemetry_2023_2027.csv` to active production pipelines per `model_registry_metadata.json`, converted UTC epoch timestamps to Pacific Time operating dates (2022-01-06 through 2027-06-30, 2,002 daily observations per pipeline), divided pre-2024 legacy readings by 2.5 per the registry migration cutover, and subtracted scheduled capacity baselines from `cluster_capacity_schedules.tsv` to recover each pipeline's daily normalized queue-pressure residual series ending on forecast-origin states (Pulse-Nowcast 2.3503 and 3.2997 against saturation limit 3.85; Strata-Batch 2.0998 and 3.1504 against 3.60; Sentinel-Stream -0.3497 and 1.8497 against 3.10).
2. Mean-centered each residual series before estimation and fitted causal Gaussian AR(2) (the hurried baseline, producing 0.2381 for Pulse-Nowcast, 0.3235 for Strata-Batch, and 0.6725 for Sentinel-Stream) and causal Student-t AR(2) (producing 0.3965, 0.3798, and 0.3404). Although linear causal residuals appear uncorrelated at lag 1 (-0.0840, -0.0559, and 0.0920), their 99%-winsorized squared-residual lag-1 autocorrelations jump to 0.1206, 0.3040, and 0.3252, revealing non-invertible all-pass dependence that rules out purely causal dynamics.
3. Estimated exact conditional Student-t mixed causal-noncausal MAR(1,1) parameters via maximum likelihood on the mean-centered series across root factorizations, yielding (phi 0.2471, psi 0.7836, sigma 0.4599, nu 2.6562) for Pulse-Nowcast, (0.4619, 0.6873, 0.4857, 2.8157) for Strata-Batch, and (0.7184, 0.3638, 0.7645, 2.5545) for Sentinel-Stream. Mixed MAR(1,1) beats causal Student-t AR(2) by 182.4, 194.9, and 206.6 log-likelihood nats while collapsing 99%-winsorized squared-residual lag-1 autocorrelation to -0.0138, -0.0044, and -0.0173.
4. Inverted each noncausal component's stationary marginal density via 2,048-point characteristic-function FFT, constructed the exact 501-node Gourieroux-Jasiak Markov transition kernel, and integrated 45,000 seeded five-day forward paths (seeds 1000, 1001, and 1002; call invariant across independent seeds).
5. Result: Five-day surge exceedance probability is 0.4468 (band 0.4200 to 0.4602) for Pulse-Nowcast, 0.4603 (band 0.4300 to 0.4741) for Strata-Batch, and 0.4394 (band 0.4262 to 0.4526) for Sentinel-Stream.

### Independent step 2: Calibrated posterior expected recovery cost per severe incident
1. Filtered `bayesian_severity_mcmc_draws.csv` to active production pipelines and post-warmup stationary draws (excluding adaptation iterations per `alderbrook_q3_2027_release_policy.pdf`), yielding 4,000 Basin A draws and 2,000 Basin B draws per pipeline across six production chains. Cross-chain split-Rhat on the primary location coordinate reaches 3.9901 (Pulse-Nowcast), 3.8354 (Strata-Batch), and 3.8314 (Sentinel-Stream), confirming that production chains are trapped in two disconnected posterior basins with zero barrier crossings.
2. Evaluated unweighted pooling across the six production chains (the hurried baseline: USD 802 for Pulse-Nowcast, USD 869 for Strata-Batch, and USD 1,204 for Sentinel-Stream) and local quadratic MAP Gaussian Laplace Hessian weighting (USD 611, USD 586, and USD 1,422). Raw chain pooling reflects arbitrary chain initialization counts (four chains in Basin A vs two in Basin B), while the local quadratic MAP Hessian fit assigns only 0.1074, 0.1402, and 0.1027 mass to the curved non-Gaussian Basin B, missing independent Thermodynamic Integration basin mass (0.7549, 0.8528, and 0.7063) by 0.6475, 0.7126, and 0.6035.
3. Extracted all five equilibrium likelihood power-scaled chains (likelihood scales 0.04, 0.14, 0.30, 0.52, and 0.76, post-warmup draws only) from `power_scaling_sensitivity.sqlite` and assembled the coupled seven-state reduced-potential matrix bridging the five equilibrium tempered states with the two restricted production basins at likelihood scale 1.0.
4. Solved the multi-state Bennett Acceptance Ratio (MBAR) free-energy fixed-point equations to obtain exact relative Basin B posterior masses of 0.7190 (Pulse-Nowcast), 0.7845 (Strata-Batch), and 0.6898 (Sentinel-Stream), agreeing with independent Thermodynamic Integration within 0.0360, 0.0683, and 0.0165, and combined basin-conditional recovery cost expectations (Basin A USD 521 / Basin B USD 1,364 for Pulse-Nowcast; USD 381 / USD 1,845 for Strata-Batch; USD 1,519 / USD 572 for Sentinel-Stream).
5. Result: Posterior expected recovery cost per severe incident is USD 1,127 (band USD 1,093 to USD 1,161) for Pulse-Nowcast, USD 1,529 (band USD 1,483 to USD 1,630) for Strata-Batch, and USD 866 (band USD 826 to USD 895) for Sentinel-Stream.

### Independent step 3: Projected Q3 2027 severe-workload incident equivalents from unlabeled shadow stream
1. Filtered `classifier_benchmark_history.csv` to active production pipelines and ratified checkpoints per `alderbrook_q3_2027_release_policy.pdf` (10,000 labeled FY2025-FY2026 records per pipeline), conformed pre- and post-migration payload formats in `q3_2027_shadow_stream.jsonl` (7,000 unlabeled Q3 2027 records per pipeline), and loaded Q3 2027 block volumes (485, 830, and 1,000) and policy severity weights (0.00, 0.25, 1.00, 3.50) from `q3_traffic_forecast.xlsx`.
2. Tested cross-epoch invariance between FY2025 and FY2026 ratified benchmarks: class-conditional feature distributions hold invariant across epochs (joint 24-degree-of-freedom chi-square 25.08 for Pulse-Nowcast, 28.64 for Strata-Batch, and 36.39 for Sentinel-Stream), while class priors shift sharply across epochs, confirming an anticausal label-shift process.
3. Evaluated applying source-calibrated probabilities directly to the unlabeled shadow stream (the hurried baseline: 337.3, 633.2, and 703.8 incidents) and logistic covariate-shift density-ratio importance weighting (318.5, 598.5, and 748.9 incidents). Both are decisively refuted by six-dimensional unlabeled target feature-moment Mahalanobis closure (6 degrees of freedom): source-calibrated predictions produce chi-square 289.47, 184.11, and 473.29, and covariate-shift weights produce 340.22, 225.78, and 544.99.
4. Fitted Bias-Corrected Temperature Scaling (BCTS) on the ratified benchmark logits to remove overconfidence and class-intercept bias, solved Maximum Likelihood Label Shift (MLLS) EM on the calibrated Q3 2027 shadow posteriors (confirming six-dimensional feature-moment closure chi-square of 0.81, 6.14, and 7.54), and multiplied expected target severity per block by each pipeline's Q3 2027 block volume.
5. Result: Projected Q3 2027 severe-workload incident equivalents are 546.3 (band 530.0 to 562.7) for Pulse-Nowcast, 927.6 (band 899.8 to 955.5) for Strata-Batch, and 336.2 (band 302.0 to 346.3) for Sentinel-Stream.

### Combine
Multiplying the three independent unrounded quantities per `alderbrook_q3_2027_release_policy.pdf` yields Q3 2027 expected tail-breach exposure of USD 275,098 (USD 275.1 thousand) for Pulse-Nowcast, USD 653,005 (USD 653.0 thousand) for Strata-Batch, and USD 127,897 (USD 127.9 thousand) for Sentinel-Stream. Against the USD 180,000 Tier 1/2 cutoff and USD 420,000 Tier 2/3 cutoff, Pulse-Nowcast clears Tier 2 (Buffered) by USD 95.1 thousand, Strata-Batch clears Tier 3 (Dedicated-Failover) by USD 233.0 thousand, and Sentinel-Stream sits USD 52.1 thousand below the Tier 2 cutoff in Tier 1 (Standard). Omitting any of the three statistical modeling components flips the resulting tier schedule across the policy cutoffs.

## Alternative Answers / Paths

Valid routes:
1. Huberized 0.2%-trimmed MAR(1,1) Student-t MLE paired with 7-state MBAR and Vector-Scaled MLLS EM yields USD 272.5 thousand (Pulse-Nowcast), USD 649.8 thousand (Strata-Batch), and USD 127.3 thousand (Sentinel-Stream), landing on the identical call (Tier 2, Tier 3, Tier 1) with every component inside band.
2. Trailing 85%-window MAR(1,1) MLE paired with 5-state Tempered MBAR reweighting and Soft-Confusion BBSE yields USD 263.9 thousand (Pulse-Nowcast), USD 650.7 thousand (Strata-Batch), and USD 115.1 thousand (Sentinel-Stream), landing on the identical call (Tier 2, Tier 3, Tier 1) inside every band.
3. Fine 4,096-point FFT and 601-node Markov quadrature paired with Xie Stepping-Stone Sampling and six-dimensional Feature-Moment GMM yields USD 281.7 thousand (Pulse-Nowcast), USD 651.5 thousand (Strata-Batch), and USD 114.7 thousand (Sentinel-Stream), landing on the identical call (Tier 2, Tier 3, Tier 1) inside every band.
4. Profile-nu MAR(1,1) MLE paired with Thermodynamic Integration across the power-scaled ladder and scratch Gaussian LDA with MLLS EM yields USD 269.8 thousand (Pulse-Nowcast), USD 683.3 thousand (Strata-Batch), and USD 123.1 thousand (Sentinel-Stream), landing on the identical call (Tier 2, Tier 3, Tier 1) inside every band.
5. Leave-one-beta-out thinned MBAR paired with FY2026-only BCTS-MLLS yields USD 269.4 thousand (Pulse-Nowcast), USD 662.2 thousand (Strata-Batch), and USD 129.3 thousand (Sentinel-Stream), landing on the identical call (Tier 2, Tier 3, Tier 1) inside every band.

Tempting wrong approaches:
1. Standard Textbook Suite (causal Student-t AR(2) MLE, local MAP Gaussian Laplace Hessian weighting across the two production basins, and logistic covariate-shift density-ratio importance weighting): produces P_surge = 0.3965, 0.3798, 0.3404; L_post = USD 611, USD 586, USD 1,422; N_shift = 318.5, 598.5, 748.9; and expected exposure USD 77.2 thousand, USD 133.2 thousand, and USD 362.5 thousand, misassigning the pipelines to (Tier 1, Tier 1, Tier 2). Ruled out by observable archive data checks pinned in `alderbrook_q3_2027_release_policy.pdf` Section 6: causal AR(2)-t loses 182.4 to 206.6 log-likelihood nats to MAR(1,1) and leaves squared-residual lag-1 correlation at 0.1206 to 0.3252; local Laplace misses Thermodynamic Integration basin mass by 0.6035 to 0.7126; and covariate-shift fails six-dimensional feature-moment closure with chi-square 225.78 to 544.99.
2. Hurried Baseline (causal Gaussian AR(2), unweighted pooling of the six production HMC chains, and source-calibrated probabilities averaged on the Q3 2027 shadow stream): produces P_surge = 0.2381, 0.3235, 0.6725; L_post = USD 802, USD 869, USD 1,204; N_shift = 337.3, 633.2, 703.8; and expected exposure USD 64.4 thousand, USD 178.0 thousand, and USD 569.7 thousand, misassigning the pipelines to (Tier 1, Tier 1, Tier 3). Ruled out by the same three observable data checks plus cross-chain split-Rhat exceeding 3.83 across production chains and six-dimensional feature-moment chi-square of 184.11 to 473.29.
