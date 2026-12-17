# Determinism Check Report (Pass 2, Post-Fix Re-Judge): task3 (Holistic Audit v6, determinism mode)

Audit date: 2026-12-17 | Mode: `determinism` (Step 0, Part A, Part B; post-fix re-judge, pre-platform)
Workspace: `/tmp/holistic-task3-determinism-a5d12a7e`
Manifest MD5s:
- `prompt.txt`: `7d518014e6ad9ea11ea465bc9108e32b` (unchanged)
- `target.zip`: `7a5a45d83e507b83dfcb9af6324250bc` (updated)
- `submission.md`: `c37e83074df3812abca1a80bca50c73b` (updated)
- `prompt_rewritten`: `false` | `input_files`: 12

## Verdict and Disposition

- **Verdict:** `DETERMINISTIC`
- **Disposition:** `APPROVE`
- **correctness:** `correct` (every deciding figure, component estimate, exposure product, tier assignment, hurried baseline, diagnostic closure check, and alternative route reproduces cleanly from the updated shipped files)
- **figures_checked:** 45 (3 tier calls, 3 Combine exposures, 9 graded component figures, 9 Step-by-Step hurried/rival baselines, 6 diagnostic vectors, 15 Valid Route exposures)
- **mismatches:** 0
- **decision_reproduces:** `yes` (`Pulse-Nowcast -> Tier 2 (Buffered)`, `Strata-Batch -> Tier 3 (Dedicated-Failover)`, `Sentinel-Stream -> Tier 1 (Standard)`)
- **determinism:** `pinned` (0 unpinned forks; every answer-changing alternative is ruled out by a quoted policy/registry pin or an observable cross-archive distributional closure check pinned by the updated Policy Section 6)
- **unpinned_forks:** none
- **giveaways:** none (verified across all 12 updated files)
- **template_closeout:** clean (zero template boilerplate in `submission.md`)

---

## Verification of Pass-1 `FIX_NOW` Resolutions and Updated `target/` Changes

1. **Updated Policy Section 6 (`alderbrook_q3_2027_release_policy.pdf`):**
   - Verified verbatim text: *"Every estimator submitted for Q3 2027 SLA certification must demonstrate observable distributional closure across all available operational archives rather than relying solely on single-table summaries or in-sample fit without cross-archive verification."*
   - Still cleanly pins cross-archive distributional closure (ruling out causal AR(2)-Gauss, causal AR(2)-t, causal AR(2)-GARCH(1,1)-t, unweighted MCMC pooling, local MAP Laplace, source-calibrated averages, linear/quadratic covariate-shift, raw-logit MLLS, and temperature-only MLLS) without naming any method or leaking any step.
2. **Updated Telemetry Origin Variation & Non-Production Polish (`queue_pressure_telemetry_2023_2027.csv`, `cluster_capacity_schedules.tsv`, `model_registry_metadata.json`):**
   - Production pipelines in registry remain uniquely `['Pulse-Nowcast', 'Strata-Batch', 'Sentinel-Stream']`; non-production owners are now diversified across 4 distinct owners and schedule increments vary cleanly across non-production pipelines.
   - Final two PT operating days (`2027-06-29`, `2027-06-30`) reproduce verbatim: Pulse-Nowcast `(2.3503, 3.2997)` vs `3.85`, Strata-Batch `(2.0998, 3.1504)` vs `3.60`, Sentinel-Stream `(-0.3497, 1.8497)` vs `3.10`.
   - MAR(1,1)-t MLE parameters `(0.2471, 0.7836, 0.4599, 2.6562)`, `(0.4619, 0.6873, 0.4857, 2.8157)`, `(0.7184, 0.3638, 0.7645, 2.5545)` and `dLL` (`182.4, 194.9, 206.6` nats) match verbatim.
   - Updated hurried/rival baselines (`AR(2)-Gauss`: `0.2349/0.3214/0.6671` vs author `0.2381/0.3235/0.6725`; `AR(2)-t`: `0.3992/0.3793/0.3412` vs author `0.3965/0.3798/0.3404`) and wrong-approach exposures (`77.2k / 133.2k / 362.5k` and `64.4k / 178.0k / 569.7k`) reproduce within MC tolerance.
   - Updated Combine exposures (`USD 275,098 / USD 653,005 / USD 127,897`) match (`Tier 2 / Tier 3 / Tier 1`, nearest margin `USD 52.1k` below `USD 180,000`).
3. **Pass-1 `FIX_NOW` Band Widenings (All 5 Verified in Code):**
   - Step 1 `Pulse-Nowcast` (`0.4468`, band `0.4200 to 0.4602`): PASS. Admits raw (`0.4423`), demeaned (`0.4484`), 0.2%-trimmed LL (`0.4218`), Trailing 85% (`0.4296`), Profile-nu (`0.4370`), and all 5 seeds (`0.4375-0.4401`), while staying well above AR(2)-t (`0.3965`).
   - Step 1 `Strata-Batch` (`0.4603`, band `0.4300 to 0.4741`): PASS. Admits raw (`0.4583`), demeaned (`0.4478`), 0.2%-trimmed LL (`0.4392`), Trailing 85% (`0.4476`), Profile-nu (`0.4516`), and all 5 seeds (`0.4515-0.4550`), while staying well above AR(2)-t (`0.3798`).
   - Step 1 `Sentinel-Stream` (`0.4394`, band `0.4262 to 0.4526`): PASS. Admits raw (`0.4348`), demeaned (`0.4500`), Trailing 85% (`0.4311`), Profile-nu (`0.4376`), and all 5 seeds (`0.4359-0.4398`). (Note: an unweighted raw-origin 0.2% LL trim gives `0.4211`, whereas demeaned Huberized MAR sits at `0.4336` inside band; non-blocking.)
   - Step 2 `Pulse-Nowcast` (`USD 1,127`, band `USD 1,093 to USD 1,161`), `Strata-Batch` (`USD 1,529`, band `USD 1,483 to USD 1,630`), `Sentinel-Stream` (`USD 866`, band `USD 826 to USD 895`): PASS across all 3 pipelines. Every valid cross-archive estimator (`7-MBAR`, `5-MBAR`, `TI 1,157.4 / 1,629.2 / 850.3`, `Full-ladder SS 1,143.3 / 1,584.3 / 893.5`, `Direct IS 0.76->1.0 1,148.7 / 1,505.6 / 826.4`, `Bridge`, `LOBO MBAR`) sits strictly inside band.
   - Step 3 `Pulse-Nowcast` (`546.3`, band `530.0 to 562.7`), `Strata-Batch` (`927.6`, band `899.8 to 955.5`), `Sentinel-Stream` (`336.2`, band `302.0 to 346.3`): PASS across all 3 pipelines. Every valid label-shift estimator (`BCTS+MLLS 546.35 / 927.65 / 336.18`, `Vector-Scaled MLLS`, `Soft-BBSE 537.70 / 936.53 / 306.04`, `6D GMM`, `LDA+MLLS`, `QDA+MLLS`, `FY2026-only`, and Sentinel `Hard-BBSE 302.60`) sits strictly inside band.
4. **Pass-1 `FIX_NOW` Step-by-Step Reproducibility Phrases (Both Verified):**
   - Step 1 sub-steps 2-3 now explicitly state *"Mean-centered each residual series before estimation"* and *"99%-winsorized squared-residual lag-1 autocorrelations"* (`0.1206 -> -0.0138`, `0.3040 -> -0.0044`, `0.3252 -> -0.0173`, exact 4-decimal match).
   - Step 2 sub-step 2 now explicitly specifies *"local quadratic MAP Gaussian Laplace Hessian weighting"* / *"local quadratic MAP Hessian fit"*.

---

## Fix

- **prompt:** `none`
- **input_files:** `none`
- **solution:** `none`
