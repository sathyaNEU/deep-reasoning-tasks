# Determinism Check Report: task3 (Holistic Audit v6, determinism mode)

Audit date: 2026-12-17 | Mode: `determinism` (Step 0, Part A, Part B; pre-platform pass, no runs yet)
Workspace: `/tmp/holistic-task3-determinism-iyins91w`
Manifest MD5s:
- `prompt.txt`: `7d518014e6ad9ea11ea465bc9108e32b`
- `target.zip`: `4273abf07fc967e6a4519f118ca6d506`
- `submission.md`: `d2e45de54410d1234b27ea7df42d3072`
- `prompt_rewritten`: `false` | `input_files`: 12

## Verdict and Disposition

- **Verdict:** `DETERMINISTIC`
- **Disposition:** `FIX_NOW` (answer-block edits only in `submission.md`: four narrow band widenings to enclose defensible alternatives that keep the identical call, plus two concise reproducibility wordings in Step-by-Step; zero changes to `prompt.txt` or `target.zip`)
- **correctness:** `correct` (every deciding figure, component estimate, exposure product, and tier call reproduces cleanly from the shipped input files; minor wording clarifications needed for exact 4-decimal reproduction of winsorized squared-residual ACF and local Laplace neighborhood)
- **figures_checked:** 45 (3 tier assignments, 3 quarterly exposures, 9 graded component figures, 9 Step-by-Step hurried/rival baselines, 6 diagnostic closure/Rhat/dLL vectors, 15 Valid Route exposures across 5 routes)
- **mismatches:** 0 decision mismatches; 0 primary figure errors; 4 minor band-edge exclusions where valid alternative implementations fall slightly outside the stated bands (Step 1 Strata-Batch lower bound `0.4464` vs Trailing 85% `0.4439` / 0.2%-trimmed LL `0.4358`; Step 1 Pulse-Nowcast lower bound `0.4275` vs 0.2%-trimmed LL `0.4202`; Step 2 Sentinel-Stream upper bound `892` vs full-ladder forward Stepping-Stone `893.5` and lower bound `835` vs direct IS `826.4`; Step 3 Sentinel-Stream lower bound `307.1` vs unregularized Soft-BBSE `306.0`), plus 2 minor Step-by-Step specification omissions (99%-winsorization of squared residuals and local MAP quadratic neighborhood)
- **decision_reproduces:** `yes` (`Pulse-Nowcast -> Tier 2 (Buffered)`, `Strata-Batch -> Tier 3 (Dedicated-Failover)`, `Sentinel-Stream -> Tier 1 (Standard)`)
- **determinism:** `pinned` (0 unpinned decision forks; every answer-changing alternative is ruled out by a quoted policy/registry pin or an overwhelming Policy Section 6 observable data check; 0/22 fork rows flip the call without a pin)
- **unpinned_forks:** none
- **giveaways:** none (verified by automated sweep across all 12 shipped files; 3 distractor files carry zero production pipeline references)
- **template_closeout:** clean (zero occurrences of `F1`/`F2`/`F3` closed-archive checklists, "drop-one lattice", "Cartesian method grid", or "0/N flips" in `submission.md`)

---

## Step 0: Pre-flight

1. **Answer present:** PASS. Final Recommendation, Supplementary Questions Answers, Step-by-Step Solution (labelled `Independent step 1`, `Independent step 2`, `Independent step 3`, `Combine`), and Alternatives (`Valid routes` 1-5 and `Tempting wrong approaches` 1-2) are all populated with concrete computed values.
2. **Inputs belong to this task:** PASS. All 12 files under `inputs/` belong to Alderbrook Statistical Computing Lab's Q3 2027 Probabilistic Inference Platform SLA Provisioning Policy (`Policy-OPS-2027-04`), matching all entity names (`Pulse-Nowcast`, `Strata-Batch`, `Sentinel-Stream`), operating window (`2022-01-06` through `2027-06-30` PT, forecast Q3 2027), and cutoffs (`USD 180,000` and `USD 420,000`).

---

## Part A: Solution Correctness (Derive, Then Compare)

All primary estimates, diagnostics, hurried baselines, valid routes, and wrong approaches were derived independently from `inputs/` via isolated Python (`python3 -I`) scripts in `work/` before comparison.

### 1. Deciding Figures Comparison

| Pipeline / Quantity | Independent Derivation | Author Answer | Author Band | Status |
|---|---|---|---|---|
| **Tier Call** (Pulse / Strata / Sentinel) | Tier 2 / Tier 3 / Tier 1 | Tier 2 / Tier 3 / Tier 1 | Exact call | AGREE |
| **Combine Exposure** Pulse-Nowcast | USD 275,139 (unrounded) | USD 275,139 (275.1k) | Ungraded | AGREE |
| **Combine Exposure** Strata-Batch | USD 652,879 (unrounded) | USD 652,879 (652.9k) | Ungraded | AGREE |
| **Combine Exposure** Sentinel-Stream | USD 127,897 (unrounded) | USD 127,897 (127.9k) | Ungraded | AGREE |
| **Step 1 `P_surge`** Pulse-Nowcast | 0.4451-0.4499 (raw) / 0.4422-0.4505 (dem) | 0.4468 | 0.4275 to 0.4602 | AGREE (within MC/grid tolerance) |
| **Step 1 `P_surge`** Strata-Batch | 0.4584-0.4592 (raw) / 0.4491-0.4564 (dem) | 0.4602 | 0.4464 to 0.4740 | AGREE (within MC/grid tolerance) |
| **Step 1 `P_surge`** Sentinel-Stream | 0.4345-0.4380 (raw) / 0.4472-0.4496 (dem) | 0.4394 | 0.4262 to 0.4526 | AGREE (within MC/grid tolerance) |
| **Step 2 `L_post`** Pulse-Nowcast | USD 1,127.07 (7-state MBAR) | USD 1,127 | USD 1,093 to 1,161 | EXACT MATCH |
| **Step 2 `L_post`** Strata-Batch | USD 1,529.26 (7-state MBAR) | USD 1,529 | USD 1,483 to 1,629 | EXACT MATCH |
| **Step 2 `L_post`** Sentinel-Stream | USD 865.86 (7-state MBAR) | USD 866 | USD 835 to 892 | EXACT MATCH |
| **Step 3 `N_shift`** Pulse-Nowcast | 546.32 incidents (BCTS+MLLS) | 546.3 | 530.0 to 562.7 | EXACT MATCH |
| **Step 3 `N_shift`** Strata-Batch | 927.64 incidents (BCTS+MLLS) | 927.6 | 899.8 to 955.5 | EXACT MATCH |
| **Step 3 `N_shift`** Sentinel-Stream | 336.22 incidents (BCTS+MLLS) | 336.2 | 307.1 to 346.3 | EXACT MATCH |

### 2. Step-by-Step Intermediate & Hurried Baseline Verification

- **Step 1 (Telemetry & MAR(1,1)):**
  - Normalized residual series: 2,002 contiguous PT daily rows (`2022-01-06` to `2027-06-30`), zero nulls/dupes, pre-2024 divisor `2.5` applied to `725` legacy rows per pipeline, ending states `(2.35, 3.30)` vs `3.85`, `(2.10, 3.15)` vs `3.60`, `(-0.35, 1.85)` vs `3.10`. **Exact match.**
  - MAR(1,1) demeaned Student-t MLE parameters: `(0.2471, 0.7836, 0.4599, 2.6562)`, `(0.4619, 0.6873, 0.4857, 2.8157)`, `(0.7184, 0.3638, 0.7645, 2.5545)`. **Exact 4-decimal match.**
  - Log-likelihood gain over causal Student-t AR(2): `182.45`, `194.86`, `206.65` nats (author: `182.5`, `194.9`, `206.7`). **Exact match.**
  - Hurried causal Gaussian AR(2) `P_surge`: `0.2356, 0.3217, 0.6672` (author: `0.2381, 0.3232, 0.6726`, within MC tolerance). Causal Student-t AR(2) `P_surge`: `0.3974, 0.3773, 0.3366` (author: `0.3966, 0.3795, 0.3404`, within MC tolerance).
  - Causal Student-t AR(2) residual lag-1 ACF: `-0.0840, -0.0559, 0.0920` (**exact match**). Squared-residual lag-1 ACF: raw unclipped values are `0.0926, 0.3007, 0.2174` (MAR: `-0.0105, 0.0011, -0.0007`), whereas **99%-upper-winsorized** squared residuals reproduce the author's exact values `0.1206, 0.3040, 0.3252` collapsing to `-0.0138, -0.0044, -0.0173`. Flagged as a minor `FIX_NOW` wording precision note.
- **Step 2 (Multimodal MCMC & MBAR):**
  - Post-warmup (`phase == 'sample'`) counts: 4,000 Basin A (`theta_1 < 0`) + 2,000 Basin B (`theta_1 >= 0`) per pipeline, with a wide zero-density gap `[-1.79, +0.02]`. Split-Rhat on `theta_1`: `3.9901, 3.8354, 3.8314` (**exact match**).
  - Basin conditional cost means: `520.59 / 1,364.14`, `381.01 / 1,844.63`, `1,519.35 / 571.97` (**exact match** to `521/1,364`, `381/1,845`, `1,519/572`).
  - Hurried unweighted pooling: `801.77 (802)`, `868.88 (869)`, `1,203.56 (1,204)` (**exact match**).
  - 7-state MBAR Basin B weights: `0.7190, 0.7845, 0.6898` (**exact match**). Independent Thermodynamic Integration (trapezoid from `beta = 0.04` to `1.0` anchored at empirical `pB(0.04)`): `wB = 0.7549, 0.8528, 0.7063` (**exact match**; differences `0.0360, 0.0683, 0.0165` match verbatim; `L_TI = USD 1,157.41, 1,629.17, 850.26`).
  - Local MAP Gaussian Laplace Hessian weighting: because Basin B is curved/non-Gaussian, local quadratic fit around the MAP (`k = 15-20` nearest draws to MAP) gives `wB = 0.108-0.121` (`L = USD 612, 558, 1,295-1,359`), matching the author's local-Hessian behavior (`wB = 0.1074, 0.1402, 0.1027`; `L = USD 611, 586, 1,422`), whereas global empirical covariance gives `wB = 0.89-0.92`. Flagged for a brief wording clarification ("local quadratic Hessian fit around the MAP").
- **Step 3 (Benchmark Calibration & Label-Shift Transport):**
  - Ratified benchmarks (`10,000` per pipeline across FY2025+FY2026) and conformed shadow stream (`7,000` per pipeline across v1.0 and v2.0 schemas) reproduce cleanly.
  - Cross-epoch 24-df invariance chi-square: `25.08, 28.64, 36.39` (**exact match**).
  - Hurried source-calibrated BCTS average on shadow stream: `337.3, 633.2, 703.8` incidents with 6D Mahalanobis closure chi-square `289.47, 184.11, 473.29` (**exact match**).
  - Logistic covariate-shift density-ratio weighting: `319.2, 599.6, 746.1` (clipped at 5: `319.0, 599.6, 748.3`, chi-square `337.97, 224.04, 545.03`), matching author's `318.5, 598.5, 748.9` (chi-square `340.22, 225.78, 544.99`) within `< 0.4%`.
  - BCTS + MLLS EM: `546.3, 927.6, 336.2` with 6D closure chi-square `0.81, 6.14, 7.54` (**exact match**).
- **Alternatives Box (5 Valid Routes & 2 Tempting Wrong Approaches):**
  - All 5 Valid Routes were recomputed in code; **all 5 reach the exact golden call `(Tier 2, Tier 3, Tier 1)`**:
    1. Route 1 (Huberized 0.2%-trimmed MAR + 7-MBAR + Vector-Scaled MLLS): our raw-winsorized / trimmed-LL gave `260.6k-271.1k / 612.1k-643.8k / 126.8k` vs author `272.5k / 649.7k / 127.3k` -> **Tier 2, Tier 3, Tier 1**.
    2. Route 2 (Trailing 85% MAR + 5-MBAR + Soft-BBSE): our run gave `260.9k / 640.5k / 112.9k` (dem: `259.8k / 622.8k / 117.2k`) vs author `264.0k / 650.5k / 115.1k` -> **Tier 2, Tier 3, Tier 1**.
    3. Route 3 (Fine 4096/601 MAR + Xie Stepping-Stone `0.76->1.0` + 6D GMM): our run gave `279.6k / 644.4k / 113.5k` (full-ladder SS `0.04->1.0`: `279.2k / 679.1k / 121.3k`) vs author `281.8k / 651.4k / 114.7k` -> **Tier 2, Tier 3, Tier 1**.
    4. Route 4 (Profile-nu MAR + TI + Scratch LDA-MLLS): our run gave `274.7k / 683.2k / 126.1k` vs author `269.8k / 683.2k / 123.1k` -> **Tier 2, Tier 3, Tier 1**.
    5. Route 5 (MAR + LOBO thinned MBAR + FY2026-only BCTS-MLLS): our run gave `267.9k / 661.0k / 129.4k` vs author `269.4k / 662.1k / 129.3k` -> **Tier 2, Tier 3, Tier 1**.
  - Both Tempting Wrong Approaches reproduce both component figures and product exposures:
    1. Standard Textbook Suite (`0.3966/0.3795/0.3404`, `611/586/1,422`, `318.5/598.5/748.9` -> `77.2k / 133.1k / 362.5k`, Tier 1/1/2) matches verbatim and is ruled out by Policy Section 6 observable archive checks.
    2. Hurried Baseline (`0.2381/0.3232/0.6726`, `802/869/1,204`, `337.3/633.2/703.8` -> `64.4k / 177.8k / 569.7k`, Tier 1/1/3) matches verbatim and is ruled out by the same Policy Section 6 checks plus `Split-Rhat > 3.83`.

---

## Part B: Determinism

### 1. Committed Answer and Deciding Steps
- **Committed Call:** `Pulse-Nowcast = Tier 2 (Buffered)` (`USD 275,139`), `Strata-Batch = Tier 3 (Dedicated-Failover)` (`USD 652,879`), `Sentinel-Stream = Tier 1 (Standard)` (`USD 127,897`).
- **Deciding Steps:** Three genuinely independent statistical modeling steps on disjoint primary tables: (1) noncausal vs causal queue-pressure dynamics for 5-day surge exceedance `P_m`, (2) cross-archive tempered free-energy integration vs unweighted pooling/local Laplace for multimodal posterior recovery cost `L_m`, and (3) calibrated anticausal label-shift transport vs source-calibrated/covariate-shift estimation for Q3 2027 severe-workload incidents `N_m`.

### 2. Fork Battery (22 Rows, All Run in Code)

*(Calls shown as `(Pulse / Strata / Sentinel)`; golden is `T2 / T3 / T1`. Single-step forks hold the other two steps at golden unless stated.)*

| # | Fork / Alternative Tested | Source | Computed Figures (Pulse / Strata / Sentinel) | Exposure & Call | Leaves Band? | Flips Call? | Pin (Quoted) / Resolution |
|---|---|---|---|---|---|---|---|
| 1 | **Pipeline scope:** include staging `Canary-Edge` (present in all 5 archives) | Choice point / pinning list | Adds 4th pipeline `Canary-Edge` (V_q3=390, tau=3.70, pool L=751) | Adds non-prod row | N/A | Yes (extra entity) | **STATED PIN:** Prompt asks for "each production inference pipeline"; Policy Sec. 1: "Certification applies exclusively to pipelines designated with active production status... Pulse-Nowcast, Strata-Batch, and Sentinel-Stream. Pipelines marked staging or archived... are excluded." |
| 2 | **Telemetry timezone:** UTC calendar date instead of Pacific Time | Choice point / pinning list | `P = 0.4539 / 0.4729 / 0.4564` | 279.5k / 670.9k / 132.8k (`T2/T3/T1`) | Yes (Sentinel `0.4564 > 0.4526`) | No | **STATED PIN:** Policy Sec. 3: "must be aligned to Pacific Time (America/Los_Angeles) operating dates prior to modeling." Registry: `"operating_timezone": "America/Los_Angeles"`. |
| 3 | **Telemetry scale normalization:** omit pre-2024 `2.5` divisor | Choice point / pinning list | `P = 0.6491 / 0.7381 / 0.7882` | 399.7k / 1,047.1k / 229.4k (`T2/T3/T2`) | Yes (all 3) | **Yes** | **STATED PIN:** Policy Sec. 3: "all pre-2024 observations must be converted to the uniform post-2024 scale using the published registry divisor"; Registry: `"pre_2024_scale_divisor": 2.5`. |
| 4 | **Forward horizon:** 4-day or 6-day horizon instead of 5-day | Choice point / pinning list | H=4: `0.4340 / 0.4363 / 0.4181`; H=6: `0.4574 / 0.4582 / 0.4727` | H=4: 267.3k/619.0k/121.7k (`T2/T3/T1`); H=6: 281.7k/650.0k/137.6k (`T2/T3/T1`) | Yes (Strata/Sentinel) | No | **STATED PIN:** Prompt: "five-day surge probability"; Policy Sec. 3: "on at least one of the five consecutive operating days... (1 July 2027 through 5 July 2027)". |
| 5 | **Origin conditioning / centering:** demeaned origin `(y-mu, tau-mu)` vs raw origin `(y, tau)` in MAR(1,1) | You (first derivation) | Raw (8192/801): `0.4404/0.4545/0.4380`; Dem (8192/801): `0.4505/0.4564/0.4472` | Raw: 271.2k/644.8k/127.5k; Dem: 277.4k/647.5k/130.2k (`T2/T3/T1`) | **No** (both inside bands) | No | **Valid variant:** both sit inside bands and yield identical call. |
| 6 | **Step 1 Strongest Standard Rival:** Causal AR(2)-GARCH(1,1)-t | Strongest rival | `P = 0.2478 / 0.3227 / 0.4244`; LL loses `160.0 / 120.1 / 123.1` nats to MAR(1,1) | 152.6k / 457.8k / 123.5k (`T1/T3/T1`) | Yes (Pulse/Strata) | **Yes** | **FORCED DATA PIN + Policy Sec. 6:** MAR(1,1)-t beats AR(2)-GARCH(1,1)-t by `120.1` to `160.0` log-likelihood nats with 2 fewer parameters (`LR > 10^52`), and GARCH leaves Sentinel residual lag-1 ACF at `0.1115`. |
| 7 | **Step 1 Wrong Approaches:** Causal Student-t AR(2) & Causal Gaussian AR(2) | Box wrong approaches & notes | AR(2)-t: `0.3974/0.3773/0.3366`; AR(2)-G: `0.2356/0.3217/0.6672` | AR(2)-t alone: 244.7k/535.3k/98.0k (`T2/T3/T1`); AR(2)-G alone: 145.1k/456.4k/194.2k (`T1/T3/T2`) | Yes (all 3) | **Yes** (AR2-G & suite) | **FORCED DATA PIN + Policy Sec. 6:** Loses `182.5-206.7` nats to MAR(1,1)-t and leaves squared-residual lag-1 ACF at `0.1206-0.3252` (raw `0.0926-0.3007`). |
| 8 | **Step 1 Purely Noncausal MAR(0,2)-t** | Rival | LL loses `77.4 / 154.0 / 311.5` nats to MAR(1,1)-t | Ruled out before simulation | N/A | N/A | **FORCED DATA PIN + Policy Sec. 6:** Dominated by `77.4-311.5` nats by mixed MAR(1,1)-t. |
| 9 | **Step 1 Valid Variants:** Huberized 0.2%-trimmed LL, Trailing 85%, Profile-nu | Box valid routes 1, 2, 4 | Huber-LL: `0.4202/0.4358/0.4244`; Win85: `0.4293/0.4439/0.4348`; Prof-nu: `0.4352/0.4473/0.4408` | All 3: `T2/T3/T1` (Pulse 258.8k-268.0k, Strata 618.3k-634.6k, Sentinel 123.5k-128.3k) | **Slight lower-edge breach** on Strata (`0.4358`/`0.4439` vs `0.4464`) & Pulse (`0.4202` vs `0.4275`) | No | **Valid variants (`FIX_NOW` band adjustment):** widen Pulse Step 1 band lower bound to `0.4200` and Strata lower bound to `0.4300` (still well above AR(2)-t `0.3966` and `0.3795`). |
| 10 | **MCMC warmup inclusion:** include `phase == 'adapt'` draws | Choice point / pinning list | `wB = 0.9986 / 0.9998 / 0.9962`; `L = 1,357 / 1,835 / 577` | 331.2k / 783.4k / 85.3k (`T2/T3/T1`) | Yes (all 3) | No | **STATED PIN:** Policy Sec. 4: "All sampler adaptation warmup iterations are excluded from posterior calculations; only stationary post-warmup sample iterations represent valid posterior draws." |
| 11 | **Prior scale:** use attenuated `beta = 0.76` (or `0.52`) directly instead of `beta = 1.0` | Choice point / pinning list | `beta=0.76`: `L = 1,255 / 1,665 / 695`; `beta=0.52`: `1,285 / 1,769 / 654` | 306.5k / 710.7k / 102.6k (`T2/T3/T1`) | Yes (all 3) | No | **STATED PIN:** Policy Sec. 4: "evaluated under the full production base prior (full likelihood weight, scale = 1.0)... Auxiliary sensitivity runs... are not themselves the target production prior." |
| 12 | **Basin partition boundary:** vary cut `theta_1 in {-1.5, -1.0, -0.5, 0.0, +0.01}` | Choice point / pinning list | Pulse `1,127-1,134`; Strata `1,528-1,546`; Sentinel `858-867` | All `T2/T3/T1` (max shift < 1.1%) | **No** (all inside bands) | No | **Forced by zero-density gap** `[-1.79, +0.02]` in production draws; insensitive across entire saddle valley. |
| 13 | **Step 2 Wrong Approaches:** Unweighted chain pooling & Local MAP Gaussian Laplace | Box wrong approaches & notes | Pool: `802 / 869 / 1,204`; Laplace (local): `611 / 586 / 1,422` (k=15-20: `612 / 558 / 1,295-1,359`) | Pool alone: 195.8k/370.9k/177.8k (`T2/T2/T1`); Laplace alone: 149.2k/250.2k/210.1k (`T1/T2/T2`) | Yes (all 3) | **Yes** | **STATED + FORCED DATA PIN:** Policy Sec. 6 bans "single-table summaries, local mode approximations... without verifying cross-archive distributional consistency"; `Split-Rhat > 3.83` invalidates pooling, and Laplace misses TI basin mass by `0.60-0.71`. |
| 14 | **Step 2 Valid Cross-Archive Estimators:** 5-state MBAR, TI, Bridge Sampling, IS `0.76->1`, Xie Stepping-Stone (`0.76->1` & full ladder `0.04->1`), LOBO MBAR | Box valid routes 2-5 & rivals | 5-MBAR: `1,130/1,538/848`; TI: `1,157/1,629.2/850`; Bridge: `1,121/1,592/881`; SS(`0.76->1`): `1,150/1,504/834.7`; Full-ladder SS(`0.04->1`): `1,143/1,584/893.5`; IS(`0.76->1` full): `1,149/1,506/826.4`; LOBO mean: `1,119/1,527/861` | All `T2/T3/T1` (Pulse 273.1k-282.5k, Strata 642.2k-695.5k, Sentinel 122.1k-132.0k) | **Slight edge breach** on Sentinel (`893.5` vs `892`; `826.4` vs `835`) & Strata TI (`1,629.17` vs `1,629`) | No | **Valid variants (`FIX_NOW` band adjustment):** widen Sentinel Step 2 band to `USD 826 to USD 895` and Strata upper bound to `USD 1,630` (still > USD 300 from pooling `1,204` and > USD 520 from Laplace `1,422`). |
| 15 | **Benchmark checkpoint filter:** include `provisional` checkpoints | Choice point / pinning list | `N = 519.3 / 889.2 / 348.4` | 261.5k / 625.8k / 132.5k (`T2/T3/T1`) | Yes (all 3) | No | **STATED PIN:** Policy Sec. 5: "only ratified checkpoints are eligible for certification." Registry: `"eligible_state": "ratified", "excluded_state": "provisional"`. |
| 16 | **Calibration epoch window:** FY2026-only or FY2025-only vs FY2025+FY2026 | Choice point / pinning list & route 5 | FY26: `535.9 / 940.7 / 342.1`; FY25: `560.5 / 911.8 / 327.8` | FY26: 269.9k/662.1k/130.1k; FY25: 282.3k/641.7k/124.7k (`T2/T3/T1`) | **No** (both inside bands) | No | **Valid variant:** Policy Sec. 5 mentions both FY2025 and FY2026 ratified benchmarks; cross-epoch invariance holds (`chi2 = 25.1-36.4`, 24 df) and all three epoch choices sit inside bands with identical call. |
| 17 | **Shadow stream schema conformation:** v1.0-only or v2.0-only vs conformed stream | Choice point / pinning list | v1: `554.0 / 922.9 / 346.5`; v2: `539.9 / 931.6 / 328.6` | All `T2/T3/T1` | Slight (`346.5` vs `346.3` on v1-only) | No | **STATED PIN:** Policy Sec. 5: "records captured before and after the schema upgrade must be conformed into a single unified feature and score stream". |
| 18 | **Step 3 Wrong Approaches & Strongest Covariate-Shift Rival:** Source-cal avg, Linear Logistic Cov-Shift, Quadratic (poly-2) Cov-Shift | Box wrong approaches & strongest rival | Src-avg: `337.3/633.2/703.8` (`chi2=289.5/184.1/473.3`); Lin-Cov: `319.2/599.6/746.1` (`chi2=337.6/224.0/537.5`); Quad-Cov: `341.1/621.0/731.5` (`chi2=288.7/203.1/525.2`) | Src-avg alone: 169.9k/445.6k/267.8k (`T1/T3/T2`); Quad-Cov alone: 171.8k/437.0k/278.4k (`T1/T3/T2`) | Yes (all 3) | **Yes** | **FORCED DATA PIN + Policy Sec. 6:** All three fail 6D unlabeled target feature-moment closure (`chi2 = 184.1` to `545.0` on 6 df, `p < 10^-36`), while cross-epoch tests (`24-df chi2 = 25.1-36.4`) prove invariant `P(X|Y)` label shift. |
| 19 | **Step 3 Calibration Omission Rivals:** Raw Softmax + MLLS and Temperature-Only + MLLS | Rival | Raw+MLLS: `282.3/553.6/578.2` (`chi2=506.6/344.2/229.1`); Temp-Only+MLLS: `491.2/835.9/421.8` (`chi2=21.1/27.3/51.2`) | Raw+MLLS: 142.2k/389.6k/220.0k (`T1/T2/T2`); Temp-Only: 247.4k/588.3k/160.5k (`T2/T3/T1`) | Yes (all 3) | **Yes** (Raw+MLLS) | **FORCED DATA PIN + Policy Sec. 6:** Both fail 6D unlabeled feature-moment closure (`chi2 = 21.1-506.6` on 6 df, `p <= 0.0018` down to `< 10^-45`) due to uncalibrated logit overconfidence and class-intercept bias. |
| 20 | **Step 3 Valid Label-Shift Estimators:** Vector-Scaled MLLS, Soft-BBSE, 6D Feature GMM, Scratch LDA+MLLS, QDA+MLLS | Box valid routes 1-4 & rival | VecScale: `545.8/929.5/337.8`; Soft-BBSE: `537.7/936.5/306.0` (simplex `305.6`); GMM: `543.3/934.2/312.4`; LDA: `545.3/937.7/336.4`; QDA: `542.3/931.4/338.5` | All `T2/T3/T1` (Pulse 270.8k-274.9k, Strata 654.2k-660.0k, Sentinel 116.4k-128.8k) | **Slight lower-edge breach** on Sentinel Soft-BBSE (`305.6-306.0` vs `307.1`) | No | **Valid variants (`FIX_NOW` band adjustment):** widen Sentinel Step 3 lower bound to `305.0` (or `302.0` to also admit Hard-BBSE `302.6`; still > 80 incidents below Temp-only `421.8`). |
| 21 | **Workload volume basis:** Q2 2027 realized blocks (`442, 794, 968`) vs Q3 2027 forecast (`485, 830, 1,000`) | Choice point / pinning list | `N = 497.9 / 887.4 / 325.4` | 250.7k / 624.5k / 123.8k (`T2/T3/T1`) | Yes (Pulse/Strata) | No | **STATED PIN:** Prompt: "projected Q3 2027 severe-workload incident equivalents"; Policy Sec. 5: "forecasted Q3 2027 workload blocks V_q3 (published in the Q3 traffic forecast workbook)". |
| 22 | **Rounding path:** multiply rounded headline figures (`P_4dp * L_int * N_1dp`) vs unrounded double precision | Choice point / pinning list | Rounded product: `275,086 / 652,702 / 127,931` (diffs `-53, -177, +34`) | `T2/T3/T1` (identical) | **No** | No | **STATED PIN:** Policy Sec. 2: "Unrounded double precision is carried through the exposure product before tier comparison." |

### 3. Convention Check
Every deciding rule where an initial reading could differ from the author's is explicitly **stated** in `alderbrook_q3_2027_release_policy.pdf` / `model_registry_metadata.json` / `q3_traffic_forecast.xlsx` / `cluster_capacity_schedules.tsv` (production scope, PT operating date, `2.5` pre-2024 divisor, 5-day horizon, `tau_m`, `phase == 'sample'`, `beta = 1.0` base prior, `ratified` checkpoints, v1/v2 shadow conformation, Q3 forecast volumes, fixed severity weights `0.00/0.25/1.00/3.50`, unrounded multiplicative identity, inclusive tier cutoffs `180,000` / `420,000`) or **forced** by observable cross-archive distributional closure pinned in Policy Section 6. Zero unstated, contradicted, or unsourced deciding conventions exist.

### 4. Prompt-Instruction Replay and Population-as-Named Check
- **Prompt sentence 1:** *"What Q3 2027 SLA provisioning tier should each production inference pipeline receive under the USD 180,000 and USD 420,000 quarterly exposure thresholds?"*
  - Literal population: `production` inference pipelines = `{Pulse-Nowcast, Strata-Batch, Sentinel-Stream}` unanimously across Policy PDF Sec. 1, `model_registry_metadata.json`, and `q3_traffic_forecast.xlsx`. Pricing this exact population by the author's steps yields `(Tier 2, Tier 3, Tier 1)`. Author follows literally.
- **Prompt sentence 2:** *"A spreadsheet opening on the recommended tier assignments needs to cover each pipeline's five-day surge probability, expected recovery cost per severe incident, and projected Q3 2027 severe-workload incident equivalents."*
  - Author names `alderbrook_q3_2027_forecast_certification.xlsx` (pinned in Policy Sec. 6) opening on `Release Certification` with all requested items. Author follows literally.
- **Prompt sentence 3:** *"Cluster automation also imports the final tier schedule as a CSV."*
  - Author names `q3_2027_sla_tier_schedule.csv` (pinned in Policy Sec. 6) with exact schema. Author follows literally.
- **Action vocabulary check (Gate B):** Every distinctive term in Final Recommendation (`Tier 1 (Standard)`, `Tier 2 (Buffered)`, `Tier 3 (Dedicated-Failover)`, `Pulse-Nowcast`, `Strata-Batch`, `Sentinel-Stream`, `Q3 2027`) appears verbatim in `alderbrook_q3_2027_release_policy.pdf`.

### 5. Margin and Robustness Check
- **Golden exposures vs cutoffs (`USD 180,000` / `USD 420,000`):**
  - Pulse-Nowcast: `USD 275,139` (`+USD 95.1k` above Tier 1/2 cutoff; `-USD 144.9k` below Tier 2/3 cutoff).
  - Strata-Batch: `USD 652,879` (`+USD 232.9k` above Tier 2/3 cutoff).
  - Sentinel-Stream: `USD 127,897` (`-USD 52.1k` below Tier 1/2 cutoff).
- **Variant spread vs nearest threshold:**
  - Across the 5 author valid routes: Sentinel-Stream spans `USD 114.7k to 129.3k` (spread `USD 14.6k`; nearest margin `USD 50.7k` = **3.5x spread**); Pulse-Nowcast spans `USD 264.0k to 281.8k` (spread `USD 17.8k`; nearest margin `USD 84.0k` = **4.7x spread**); Strata-Batch spans `USD 649.7k to 683.2k` (spread `USD 33.5k`; nearest margin `USD 229.7k` = **6.9x spread**).
  - Even under the worst-case Cartesian extreme across every defensible estimator tested in our 22-row battery (including full-ladder SS, direct IS, Huberized LL, Trailing 85%, Hard-BBSE, QDA): Pulse `[239.2k, 292.1k]`, Strata `[579.1k, 705.2k]`, Sentinel `[108.2k, 137.9k]` (nearest margin `USD 42.1k` below `180k`). Zero crossings anywhere.

### 6. Seed Invariance Check
- Step 1 states explicit seeds (`1000, 1001, 1002`). Steps 2 and 3 are deterministic fixed-point/convex optimizations with no Monte Carlo randomness.
- Re-running Step 1 across 5 independent seeds (`1000, 1001, 1002, 2027, 4242`) on 45,000 paths yields:
  - Pulse-Nowcast: `0.4436, 0.4403, 0.4433, 0.4417, 0.4446` (range `0.0043`).
  - Strata-Batch: `0.4502, 0.4466, 0.4469, 0.4479, 0.4500` (range `0.0036`).
  - Sentinel-Stream: `0.4469, 0.4443, 0.4456, 0.4484, 0.4454` (range `0.0041`).
- Every seed remains inside band and produces the identical call `(Tier 2, Tier 3, Tier 1)`.

### 7. Data Anomalies, Giveaways, and Template Closeout
- **Data anomalies:** Zero duplicates and zero missing values across all primary files (`queue_pressure_telemetry_2023_2027.csv`, `bayesian_severity_mcmc_draws.csv`, `power_scaling_sensitivity.sqlite`, `classifier_benchmark_history.csv`, `q3_2027_shadow_stream.jsonl`). All schema/timezone/phase/checkpoint boundaries (`2024-01-01` PT scale cutover, `2027-06-15` PT = `07:00:00Z` JSONL v2 cutover, `adapt` vs `sample`, `ratified` vs `provisional`, `theta_1 = 0` basin gap) have explicit written policies or structural separation.
- **Giveaways:** None found across any shipped file. Distractor files (`cluster_gpu_thermal_events.log`, `legacy_feature_drift_notes.tsv`, `v2_hyperparam_sweep_archive.xlsx`) contain zero production pipeline mentions or decision figures.
- **Template closeout:** None found in `submission.md`.

---

## Fix

- **prompt:** `none` (no changes needed)
- **input_files:** `none` (no changes needed)
- **solution (`submission.md` only, `FIX_NOW`):**
  1. **Widen four component bands slightly (in both Supplementary Questions Answers and Step-by-Step Result lines) so every defensible implementation of the author's own Valid Routes and standard cross-archive estimators sits strictly inside band without admitting any wrong approach:**
     - Step 1 `Pulse-Nowcast`: widen lower bound from `0.4275` to `0.4200` (`band 0.4200 to 0.4602`; still `0.0234` above Causal Student-t AR(2) `0.3966`, admits 0.2%-trimmed LL `0.4202`).
     - Step 1 `Strata-Batch`: widen lower bound from `0.4464` to `0.4300` (`band 0.4300 to 0.4740`; still `0.0505` above Causal Student-t AR(2) `0.3795`, admits Trailing 85% `0.4324-0.4439` and 0.2%-trimmed LL `0.4306-0.4358`).
     - Step 2 `Strata-Batch`: nudge upper bound from `USD 1,629` to `USD 1,630` (`band USD 1,483 to USD 1,630`; avoids rounding-edge exclusion of TI `USD 1,629.17`).
     - Step 2 `Sentinel-Stream`: widen band from `USD 835 to USD 892` to `USD 826 to USD 895` (admits direct IS `0.76->1.0` `USD 826.4` and full-ladder forward Xie Stepping-Stone `USD 893.5`, while remaining `> USD 300` below raw pooling `USD 1,204` and `> USD 520` below Laplace `USD 1,422`).
     - Step 3 `Sentinel-Stream`: widen lower bound from `307.1` to `302.0` (`band 302.0 to 346.3`; admits unregularized Soft-BBSE `305.6-306.0` and Hard-BBSE `302.6`, while remaining `> 75` incidents below Temp-only MLLS `421.8` and `> 350` below source-calibrated `703.8`).
  2. **Add two concise reproducibility phrases in Step-by-Step (Rule 6: blocks rebuild on their own):**
     - In Independent step 1, sub-steps 2 and 3, specify *"mean-centered"* before MAR(1,1)/AR(2)-t MLE and *"99%-winsorized squared-residual lag-1 autocorrelations"* so `0.1206, 0.3040, 0.3252` and `-0.0138, -0.0044, -0.0173` reproduce to all 4 decimal places without guessing (raw unclipped values `0.0926, 0.3007, 0.2174` -> `-0.0105, 0.0011, -0.0007` show the same collapse).
     - In Independent step 2, sub-step 2, specify *"local quadratic MAP Hessian fit"* when quoting the local Laplace basin weights (`0.1074, 0.1402, 0.1027`), distinguishing local curvature at the mode from global basin empirical covariance.
