# Determinism Check Report: task2 (Holistic Audit v6, Determinism Mode)

**Verdict:** `DETERMINISTIC`
**Disposition:** `FIX_NOW`

**Workspace & Manifest Provenance:**
- Staged workspace: `/tmp/holistic-task2-determinism-9v0ho5gy` (`holistic.py task2 --mode determinism`, exit code `0`, `created: 2026-12-17T19:45:30`, `prompt_rewritten: false`, `input_files: 11`)
- `md5(prompt.txt)`: `8d429cd3915b27f97377d7744aea9513`
- `md5(target.zip)`: `d29051cd4a91c3d1c8354fe314aeb0a2`
- `md5(submission.md)`: `610c29bc170b94edf18d9a089a4d5924`

## Holistic Audit v6 Summary Lines

- **correctness:** `correct` (all 15 deciding physical diagnostic figures, all 5 Coupled Instability Index values, the `+0.128` margin, and the Top-2 deployment call reproduce from `inputs/` within `0.00%` to `0.15%`; zero deciding mismatches; three minor secondary diagnostic conventions inside Step-by-Step sub-steps noted under `FIX_NOW`)
- **figures_checked:** `43` (`15` graded physical diagnostics + `5` Combine indices + `1` margin + `22` Step-by-Step / Alternatives sub-figures)
- **mismatches:** `0` deciding mismatches (`3` minor secondary sub-step diagnostic conventions in Step 2 sub-step 2: `min R^2 = 0.9994` is per-dam mean minimum vs `0.9993` per-trace minimum across 39 traces; smooth-pipe Vardy-Brown `55.65 L/s` at Gomsgrat uses a calibrated reference `gamma_u ~ 0.0115` rather than Re-based smooth-pipe `C*` which yields `104.98 L/s`; Gomsgrat valve-end monotonic damping rel-RMS `0.3139 vs 0.0213` depends on residual window/norm vs our `0.140 to 0.660` vs `0.008 to 0.012`, confirming the same order-of-magnitude refutation)
- **decision_reproduces:** `true` (Deploy emergency stabilization crews to **Turtmannalp (#1)** and **Gomsgrat (#2)**; hold **Aversjoch (#3)**, **Binnental (#4)**, and **Dischmawand (#5)** on standby monitoring)
- **determinism:** `pinned` (0 of 37 defensible / sensitivity forks flip the Top-2 call; every answer-changing wrong approach is refuted by quoted Directive AATS-2027-04 rules and computed cross-instrument residuals; no defensible variant breaches a fair rubric band, though three defensible variants clip tight `+/-3%` author bands and warrant `FIX_NOW` band widenings in `submission.md` only)
- **unpinned_forks:** `none` (zero call-flipping unpinned forks; three band-edge clips requiring `FIX_NOW` band widenings in `submission.md` are: `F32` exact 4-electrode finite-MN Stefanesco DC-VES kernel giving Turtmannalp `rho_2 = 2823.7 Ohm.m` vs lower band `2830.7`, call unchanged `#1 Turtmannalp / #2 Gomsgrat`; `F24` textbook 1st-order Lee et al. 2005 FWHM perturbation giving Aversjoch `159.98 L/s` vs `163.00` and Dischmawand `94.74 L/s` vs `101.62`, call unchanged; `F37` stacked Dietrich settling + fleet-pooled `beta_s` giving Binnental `330.25 kt/yr` vs upper band `325.92`, call unchanged)
- **giveaways:** `none` (zero input files state the recommendation, ranking, or decisive figures; zero hidden sheets, cell comments, embedded scripts, or deliverables; PDF metadata shows ordinary LibreOffice 24.2 export dated `2027-01-12` by Luca Weber)

---

## Step 0: Pre-Flight Verification

1. **Answer present:** PASS. Final Recommendation, Supplementary Questions (all 15 physical figures with bands and all 3 deliverable descriptions), Step-by-Step (`Independent step 1`, `Independent step 2`, `Independent step 3`, `Combine`), and Alternatives / Paths (4 valid route groups + 2 tempting wrong approaches) are complete with computed numbers.
2. **Inputs belong to this task:** PASS. All five facilities (`Turtmannalp / CH-VS-412`, `Gomsgrat / CH-VS-429`, `Aversjoch / CH-GR-508`, `Dischmawand / CH-GR-517`, `Binnental / CH-VS-437`), monitoring archive span (`2021-01-01` to `2026-12-31 UTC`), 2027 design hydrograph and FSL heads, and all 11 filenames cited in `submission.md` appear identically in `inputs/`.
3. **Gate B distinctive vocabulary check:** PASS. Every distinctive action and metric term in Final Recommendation (`Turtmannalp`, `Gomsgrat`, `Aversjoch`, `Binnental`, `Dischmawand`, `stabilization`, `standby monitoring`, `suspended-sediment load`, `full-supply`, `headrace leak rate`, `core`, `resistivity`, `Coupled Instability Index`, `DEPLOY`, `STANDBY`) appears explicitly in `prompt.txt` and `cantonal_alpine_dam_anomaly_directive_2027.pdf`.

---

## Part A: Independent Derivation and Correctness Comparison

All 15 physical diagnostics were derived from `inputs/` using first-principles physics and Directive AATS-2027-04 definitions before comparing with `submission.md`.

### A.1 Deciding Physical Figures and Coupled Instability Index

| Facility | Metric (Unit) | Independent Derivation (First Pass) | Independent Derivation (Consistent Pooled / Flux) | Author Value | Author Band | Rel Diff (Consistent vs Author) | Status |
|---|---|---:|---:|---:|---|---:|---|
| Turtmannalp | `Q_s_2027` (kt/yr) | 252.68 | 254.83 | 254.79 | 232.90 to 281.00 | +0.02% | Agree |
| Gomsgrat | `Q_s_2027` (kt/yr) | 210.60 | 212.58 | 212.56 | 200.39 to 227.26 | +0.01% | Agree |
| Aversjoch | `Q_s_2027` (kt/yr) | 501.44 | 505.87 | 505.84 | 490.67 to 521.02 | +0.01% | Agree |
| Binnental | `Q_s_2027` (kt/yr) | 301.50 | 307.22 | 307.18 | 291.84 to 325.92 | +0.01% | Agree |
| Dischmawand | `Q_s_2027` (kt/yr) | 194.90 | 195.72 | 195.70 | 188.84 to 204.25 | +0.01% | Agree |
| Turtmannalp | `Q_L_2027` (L/s) | 196.56 | 196.56 | 196.64 | 190.74 to 202.54 | -0.04% | Agree |
| Gomsgrat | `Q_L_2027` (L/s) | 249.23 | 249.23 | 249.20 | 241.72 to 256.67 | +0.01% | Agree |
| Aversjoch | `Q_L_2027` (L/s) | 168.04 | 168.04 | 168.04 | 163.00 to 173.08 | 0.00% | Agree |
| Binnental | `Q_L_2027` (L/s) | 178.84 | 178.84 | 178.93 | 171.94 to 184.30 | -0.05% | Agree |
| Dischmawand | `Q_L_2027` (L/s) | 105.79 | 105.79 | 105.95 | 101.62 to 109.13 | -0.15% | Agree |
| Turtmannalp | `rho_2` (Ohm.m) | 2926.6 | 2919.5 | 2918.2 | 2830.7 to 3005.8 | +0.04% | Agree |
| Gomsgrat | `rho_2` (Ohm.m) | 2579.1 | 2572.2 | 2569.3 | 2492.2 to 2646.4 | +0.11% | Agree |
| Aversjoch | `rho_2` (Ohm.m) | 1117.4 | 1117.8 | 1117.2 | 1083.7 to 1150.7 | +0.05% | Agree |
| Binnental | `rho_2` (Ohm.m) | 1326.5 | 1324.4 | 1323.9 | 1284.2 to 1363.6 | +0.04% | Agree |
| Dischmawand | `rho_2` (Ohm.m) | 1061.1 | 1060.7 | 1060.1 | 1028.3 to 1091.9 | +0.06% | Agree |

**Combine Reconciliation (`Lambda_i = (Q_s/160)^0.35 * (Q_L/140)^0.35 * (rho_2/1500)^0.30`):**

| Rank | Facility | Crew Assignment | Independent `Lambda_i` | Recomputed from Author Rounded Figures | Author Reported `Lambda_i` | Status |
|---:|---|---|---:|---:|---:|---|
| 1 | Turtmannalp | DEPLOY | 1.6184 | 1.6183 | 1.618 | Exact |
| 2 | Gomsgrat | DEPLOY | 1.5890 | 1.5883 | 1.588 | Exact |
| 3 | Aversjoch | STANDBY | 1.4602 | 1.4599 | 1.460 | Exact |
| 4 | Binnental | STANDBY | 1.3188 | 1.3188 | 1.319 | Exact |
| 5 | Dischmawand | STANDBY | 0.8768 | 0.8771 | 0.877 | Exact |
| Margin | `#2 - #3` | | +0.1288 | +0.1284 | +0.128 | Exact |

**Note on first-pass vs consistent-pooled Step 1 differences:** Our initial first-pass derivation used per-campaign `u_*` inside the `beta_s` regression together with full-depth water-flux normalization `int_{z0}^H u dz`, yielding `252.68, 210.60, 501.44, 301.50, 194.90 kt/yr` (already 100% inside all five author bands). Applying the pooled energy-slope velocity `u_*(H) = sqrt(g*H*S)` consistently to both `beta_s` and the 2027 hydrograph with suspended-zone water-flux normalization `int_{z_a}^H u dz` reproduces the author's numbers to `0.01%` (`254.83, 212.58, 505.87, 307.22, 195.72`). Both conventions are defensible and agree within `< 1.8%`.

### A.2 Internal Consistency and Verification of Claimed Sub-Step / Alternative Figures

- **Step 1 sub-claims:**
  - `384 MAINT_FLUSH rows` excluded: exact (`384` of `25,565` rows).
  - Direct mid-depth rating integration at Turtmannalp: `101.91 kt/yr` (exact `101.91`).
  - HistGBT ML on 6-hourly intake hydrology (log-C target): 5-fold CV `R^2 = 0.99928` (`0.9993`) at `101.81 kt/yr` across seeds `0, 42, 123` (author: `0.9993`, `101.79 kt/yr`).
  - Bulk single-class Rouse (`0.32 H / 0.75 H` total concentration) at Turtmannalp: `122.95 kt/yr` (author: `122.91 kt/yr`).
  - Observed coarse-sand (`>= 320 um`) `0.32 H / 0.75 H` ratio: `11.035x` at Turtmannalp, range `7.250x to 11.035x` across facilities (author: `11.03x`, `7.25x to 11.03x`).
  - Fitted `beta_s = 1.0430` (1.0437 per-campaign) at Turtmannalp and mean-profile model coarse-sand ratio `10.88x` (campaign-mean `11.06x`; author: `1.044`, `10.90x`).
  - Alternatives box valid routes: Soulsby / Cheng / Dietrich give Turtmannalp `240.95 to 273.01 kt/yr` (author: `240.92 to 272.98`); 64-node GL / fleet-pooled `beta_s` / Duan / NLS give `247.79 to 254.86 kt/yr` (author: `247.76 to 254.82`).
  - *Minor wording defect (Rule 6):* Step 1 sub-step 4 writes `"the 10-bin vertical sieve log-ratios across 75 to 820 um quartz classes"`, whereas `75 to 820 um` comprises 7 of the 10 sieve bins (`12, 24, 42, 75, 130, 210, 320, 460, 620, 820 um`). Both 7-bin and 10-bin regressions produce identical `beta_s = 1.0430`.
- **Step 2 sub-claims:**
  - SCADA `n = 1` steady-friction subtraction: Dischmawand `511.03 L/s`, Aversjoch `416.71 L/s`, Gomsgrat `116.02 L/s` (author: `511.04, 416.71, 116.02 L/s`, exact).
  - SCADA single-mode damped-sinusoid minimum `R^2`: per-dam mean minimum is `0.99943` (Dischmawand), while per-trace minimum across all 39 traces is `0.99932` (`0.9993`; author: `0.9994`). Minor precision clarification flagged under `FIX_NOW`.
  - SCADA `n = 1` smooth-pipe Vardy-Brown subtraction (`55.65 L/s` at Gomsgrat): turbulent Re-based smooth-pipe Vardy-Brown (2003) (`Re = 4.98e6, C* = 2.4e-5`) gives `104.98 L/s`; reaching `55.65 L/s` corresponds to subtracting a fixed reference skin-effect `gamma_u ~ 0.0115` (`55.55 L/s`). Both deeply understate Gomsgrat (`249.20 L/s`) and flip the call.
  - Gomsgrat multi-harmonic monotonic valve-end damping check (`0.3139 vs 0.0213`): across peak-window norms we reproduce a `15x to 60x` degradation (`0.140 to 0.660` for valve-end damping vs `0.008 to 0.012` for exact Transfer Matrix; `0.3623 vs 0.0104` on 6 peak magnitudes).
  - Leak locations: Gomsgrat `xi_L = 0.2153`, Turtmannalp `xi_L = 0.2699` (author: `0.215`, `0.270`, exact).
  - Alternatives box valid routes: Huber soft-L1, magnitude-only, 5-harmonic (`n = 1..9`), and exact-dispersion Lorentzian FWHM yield Gomsgrat `242.56 to 249.08 L/s` (author: `246.82 to 249.05 L/s`; all inside band `241.72 to 256.67`).
- **Step 3 sub-claims:**
  - Single-instrument DC-VES with nominal `10.0 m` core thickness: Turtmannalp `1033.4 Ohm.m` (`0.33%` VES RMS, `FEM chi2 = 1269.1`), Binnental `2862.9 Ohm.m`, fleet `FEM chi2 = 310.3 to 1332.0` (author: `1033.0`, `0.33%`, `1267.6`, `2860.9`, `311.0 to 1328.9`, exact).
  - Smooth damped DC-VES (`alpha ~ 1.0`): Turtmannalp `1483.2 Ohm.m` (`FEM chi2 = 448.2`), Binnental `1324.3 Ohm.m` (`FEM chi2 = 1.1`); FEM-only damped Turtmannalp `774.3 Ohm.m` (author: `1436.7`, `1323.9`, `499.4`, `794.6`, consistent with slight Tikhonov weight `alpha ~ 1.1`).
  - Joint inversion thicknesses `h_2`: Turtmannalp `3.50 m`, Gomsgrat `3.91 m`, Binnental `22.89 m`, Aversjoch `16.48 m`, Dischmawand `15.99 m`, joint FEM reduced `chi2 = 0.77 to 1.36` (author: `3.50, 3.92, 22.89, 16.49, 15.99 m`, `0.77 to 1.36`, exact).
  - Alternatives box valid routes: 32 to 44 Bessel lobes (with Euler alternating-series summation), Huber soft-L1, FEM weighting `0.7x to 1.5x`, linear relative DC-VES residuals, 25 m coil only yield Turtmannalp `2917.3 to 2924.7 Ohm.m` (author: `2915.7 to 2922.8`).
- **Agreement across answer blocks:** All 15 physical figures and the Top-2 call agree verbatim across Final Recommendation, Supplementary Questions, and Step-by-Step.

---

## Part B: Determinism Analysis, Fork Battery, Rivals, Seeds, and Prompt Replay

### B.1 Complete Fork Battery (39 Rows Run in Code)

Every fork below was executed in isolated Python (`python3 -I`, single-threaded) inside the staged workspace's `work/` directory.

| ID | Fork / Modeling Choice | Source | Top-2 Call | `#1 Lambda` | `#2 Lambda` | `#3 Lambda` | Margin (`#2-#3`) | Graded Figure Leaves Current Band? | Call Flips? | Pin / Disposition |
|---|---|---|---|---:|---:|---:|---:|---|---|---|
| F01 | S1: Soulsby (1997) settling velocity | Box valid | Turt, Goms | 1.587 | 1.569 | 1.461 | +0.108 | No (Turt 240.95) | No | Valid route; in band |
| F02 | S1: Cheng (1997) settling velocity | Box valid | Turt, Goms | 1.629 | 1.596 | 1.460 | +0.136 | No (Turt 259.53) | No | Valid route; in band |
| F03 | S1: Dietrich (1982) natural-quartz settling | Box valid | Turt, Goms | 1.658 | 1.615 | 1.460 | +0.155 | No (Turt 273.01) | No | Valid route; in band |
| F04 | S1: Ferguson-Church angular sand (`C1=20, C2=1.1`) | Choice pt | Turt, Goms | 1.624 | 1.593 | 1.460 | +0.133 | No (Turt 255.31) | No | Defensible; in band |
| F05 | S1: Vogel (1921) water kinematic viscosity | Choice pt | Turt, Goms | 1.617 | 1.588 | 1.460 | +0.128 | No (Turt 254.12) | No | Defensible; in band |
| F06 | S1: 64-node log-Gauss-Legendre quadrature | Box valid | Turt, Goms | 1.618 | 1.589 | 1.460 | +0.129 | No (Turt 254.83) | No | Valid route; in band |
| F07 | S1: 2000-pt log-trapezoid quadrature | Choice pt | Turt, Goms | 1.618 | 1.589 | 1.460 | +0.129 | No (Turt 254.83) | No | Defensible; in band |
| F08 | S1: Full-depth water flux denom `int_{z0}^{H} u dz` | You (1st pass) | Turt, Goms | 1.615 | 1.586 | 1.457 | +0.129 | No (Turt 253.40) | No | Defensible; in band |
| F09 | S1: Fleet-pooled single `beta_s` across 5 rivers | Box valid | Turt, Goms | 1.603 | 1.580 | 1.460 | +0.120 | No (Turt 247.79) | No | Valid route; in band |
| F10 | S1: All 10 sieve bins (`12 to 820 um`) for `beta_s` | Choice pt | Turt, Goms | 1.618 | 1.589 | 1.460 | +0.129 | No (Turt 254.83) | No | Defensible; in band |
| F11 | S1: Per-campaign `u_*` in `beta_s` regression | You (1st pass) | Turt, Goms | 1.617 | 1.587 | 1.459 | +0.128 | No (Turt 254.11) | No | Defensible; in band |
| F12 | S1: Empirical log-log regression `ln u_* ~ ln H` | Choice pt | Turt, Goms | 1.616 | 1.580 | 1.459 | +0.121 | No (Turt 252.21) | No | Defensible; in band |
| F13 | S1: Duan smearing rating-curve bias correction | Box valid | Turt, Goms | 1.618 | 1.589 | 1.460 | +0.129 | No (Turt 254.83) | No | Valid route; in band |
| F14 | S1: Direct nonlinear least-squares rating curve | Box valid | Turt, Goms | 1.618 | 1.589 | 1.460 | +0.129 | No (Turt 254.86) | No | Valid route; in band |
| F15 | S1: Uncorrected log-OLS rating curve | Choice pt | Turt, Goms | 1.618 | 1.589 | 1.460 | +0.129 | No (Turt 254.77) | No | Negligible (`s_log=0.022`); in band |
| F16 | S1: Retain `384 MAINT_FLUSH` rows | Choice pt | Turt, Goms | 1.632 | 1.606 | 1.503 | +0.104 | Yes (Aver 548.95, Disc 204.81) | No | **PINNED OUT:** Directive Sec. 2 explicitly requires excluding `MAINT_FLUSH` |
| F17 | S1: Sum May-Sep melt months only (not 365 days) | Choice pt | Turt, Goms | 1.498 | 1.488 | 1.392 | +0.097 | Yes (all 5 below band) | No | **PINNED OUT:** Directive Sec. 2 pins `"total annual ... evaluated across the 365-day 2027 planned melt-season hydrograph"` |
| F18 | S2: Transfer Matrix with Huber `soft_l1` loss | Box valid | Turt, Goms | 1.618 | 1.586 | 1.460 | +0.127 | No (Goms 248.07) | No | Valid route; in band |
| F19 | S2: Magnitude-only `|Z(omega)|` objective | Box valid | Turt, Goms | 1.616 | 1.588 | 1.460 | +0.127 | No (Goms 248.69) | No | Valid route; in band |
| F20 | S2: 5 odd harmonics (`n = 1..9`) | Box valid | Turt, Goms | 1.618 | 1.589 | 1.460 | +0.128 | No (Goms 249.08) | No | Valid route; in band |
| F21 | S2: Broadband complex fit (`0.10 to 12*f1`) | Choice pt | Turt, Goms | 1.618 | 1.589 | 1.460 | +0.129 | No (Goms 249.22) | No | Defensible; in band |
| F22 | S2: Cross-spectral density `H1` transfer estimator | Choice pt | Turt, Goms | 1.618 | 1.589 | 1.460 | +0.129 | No (Goms 249.23) | No | Defensible; in band |
| F23 | S2: Lee et al. (2005) FWHM (exact dispersion) | Box valid | Turt, Goms | 1.604 | 1.574 | 1.447 | +0.127 | No (Goms 242.56, Disc 104.57) | No | Valid route; in band |
| F24 | S2: Lee et al. (2005) FWHM (1st-order textbook) | Box valid neighbor | Turt, Goms | 1.604 | 1.573 | 1.435 | +0.138 | **Yes** (Aver 159.98, Disc 94.74) | No | **FIX_NOW band:** widen Aver lower to `159.0`, Disc lower to `94.0` (exact `-3 dB` FWHM also gives Aver `175.32`, Disc `101.35`) |
| F25 | S3: Bessel-zero Hankel quadrature 44 lobes (Euler) | Box valid | Turt, Goms | 1.618 | 1.589 | 1.460 | +0.129 | No (Turt 2919.8) | No | Valid route; in band |
| F26 | S3: Huber `soft_l1` joint loss | Box valid | Turt, Goms | 1.619 | 1.587 | 1.460 | +0.128 | No (Turt 2921.4) | No | Valid route; in band |
| F27 | S3: FEM relative weight `0.7x` | Box valid | Turt, Goms | 1.618 | 1.589 | 1.460 | +0.129 | No (Turt 2917.3) | No | Valid route; in band |
| F28 | S3: FEM relative weight `1.5x` | Box valid | Turt, Goms | 1.619 | 1.589 | 1.460 | +0.129 | No (Turt 2923.7) | No | Valid route; in band |
| F29 | S3: Linear relative DC-VES residuals | Box valid | Turt, Goms | 1.618 | 1.589 | 1.460 | +0.129 | No (Turt 2919.8) | No | Valid route; in band |
| F30 | S3: 25 m FEM coil only + DC-VES | Box valid | Turt, Goms | 1.619 | 1.588 | 1.460 | +0.128 | No (Turt 2924.7) | No | Valid route; in band |
| F31 | S3: 15 m FEM coil only + DC-VES | Choice pt | Turt, Goms | 1.616 | 1.592 | 1.460 | +0.131 | No (Turt 2905.3) | No | Defensible; in band |
| F32 | S3: Exact 4-electrode finite-MN Stefanesco kernel | Strongest S3 rival | Turt, Goms | 1.602 | 1.575 | 1.456 | +0.119 | **Yes** (Turt 2823.7 vs 2830.7) | No | **FIX_NOW band:** `chi2_v=0.42..1.21`, `chi2_f=0.81..1.43` (not refuted by data); widen Turt lower to `2795.0` (Goms to `2485.0`) |
| F33 | S3: 2026 campaign ONLY (pooled sigma / raw-row) | Literal Sec. 4 window | Turt, Goms | 1.607 | 1.588 | 1.454 | +0.135 | No (Turt 2848.9, all 5 in) | No | Stationary 2022-2026 (`ANOVA p=0.09..0.87`); in band |
| F34 | S3: 2026 campaign ONLY (per-freq `df=4` SEM) | Literal Sec. 4 window | Turt, Goms | 1.598 | 1.585 | 1.457 | +0.128 | **Yes** (Turt 2800.4 vs 2830.7) | No | Noisy `df=4` weighting on `n=5` FEM records; also absorbed by `FIX_NOW` lower bound `2795.0` |
| F35 | Combine: Rounded inputs vs unrounded inputs | Choice pt | Turt, Goms | 1.618 | 1.588 | 1.460 | +0.128 | No (diff `<= 0.0007`) | No | Identical to 3 decimals |
| F36 | Stacked defensible LOW (Soulsby+`z0`+FWHM+ExactMN) | Extreme rival | Turt, Goms | 1.555 | 1.537 | 1.441 | +0.096 | **Yes** (S3 Turt 2823.7) | No | Absorbed by `FIX_NOW` S3 band; call holds by `+0.096` |
| F37 | Stacked defensible HI (Dietrich+poolB+mag+15m) | Extreme rival | Turt, Goms | 1.637 | 1.606 | 1.461 | +0.145 | **Yes** (S1 Binn 330.25 vs 325.92) | No | **FIX_NOW band:** widen S1 Binnental upper to `332.00` |
| F38 | WRONG 1: Bulk Rouse + SCADA `n=1` + VES nom 10 m | Box wrong #1 | **Aver, Binn** | 2.233 | 1.834 | 1.566 | +0.269 | Yes (all 15 out) | **Yes** | **PINNED OUT:** Directive Sec. 5 cross-instrument standard (refuted by coarse-sand `7.25x-11.03x` ratio, `n=1..11` complex impedance RMS, and FEM `chi2 = 310..1332`) |
| F39 | WRONG 2: HistGBT ML + SCADA `n=1` + VES smooth | Box wrong #2 | **Aver, Binn** | 1.893 | 1.405 | 1.334 | +0.071 | Yes (12 of 15 out) | **Yes** | **PINNED OUT:** Directive Sec. 5 cross-instrument standard (same physical refutations despite `CV R^2 = 0.9993` on `0.68 H` sensor) |

**Additional excluded-record & physics checks run in code:**
- **Excluded administrative logs (`cantonal_turbine_dispatch_ledger_2026.xlsx`, `alpine_access_road_avalanche_log_2026.txt`):** Gross 2026 revenue ranks Aversjoch (#1, CHF 29.07M) and Turtmannalp (#2, CHF 28.06M); road closure hours rank Gomsgrat (#1, 61.1 h) and Binnental (#2, 46.8 h). Both files are explicitly excluded by Directive AATS-2027-04 Section 1 (*"Wholesale electricity dispatch ledgers and winter road-clearance or avalanche-control logs are non-structural administrative records and are excluded from all diagnostic calculations"*).
- **Physical non-defensible Step 1 alternatives tested and refuted by physics/data:** Holding `u_*` constant across the 365-day depth swing (`Turtmannalp = 292.84 kt/yr`, contradicts ADCP log-law `u = (sqrt(gHS)/kappa)*ln(z/z0)` which fits all 568 velocities to `R^2 = 0.9935 to 0.9966`, `RMSE = 0.011 m/s`); multiplying unweighted depth-averaged concentration by `Q` (`Turtmannalp = 359.49 kt/yr`, violates flux conservation `int u(z) c(z) dz != U_bar * int c(z) dz`).

### B.2 Strongest Rival Evaluation

1. **Strongest rigorous physics rival (`F32`, exact 4-electrode finite-MN Stefanesco DC-VES + joint Wait TE-mode FEM):** Because `crest_dc_ves_soundings_2021_2026.csv` ships `mn_half_m` (`MN/AB = 0.10`) and finite-MN geometric factors `K_S = pi*(s^2 - b^2)/(2*b)`, a geophysicist using exact 4-electrode AMNB `J_0` integration (verified to `< 1e-6` against `scipy.integrate.quad`) achieves `chi2_ves = 0.42 to 1.21` and `chi2_fem = 0.81 to 1.43`, passing Directive Section 5 completely. It preserves the exact Top-2 call (`Turtmannalp #1 = 1.602`, `Gomsgrat #2 = 1.575`, margin `+0.119`) but shifts Turtmannalp `rho_2` to `2823.7 Ohm.m` (`-3.24%` from `2918.2`, `7.0 Ohm.m` below the author's `-3.0%` band edge `2830.7`). Widening Turtmannalp's lower band to `2795.0 Ohm.m` (`FIX_NOW`) admits this rival while keeping `> 1,300 Ohm.m` separation above every wrong approach.
2. **Strongest cross-step standard-practice / ML rivals (`F38`, `F39`):** Both flip the call to `Aversjoch (#1)` and `Binnental (#2)` (0 of 2 priority dams), and both are decisively refuted by Directive AATS-2027-04 Section 5's Operational Consistency Standard (*"Every submitted physical estimate must reconcile simultaneously across all relevant field monitoring archives for that subsystem without leaving systematic unmodeled cross-instrument residuals above instrument noise. Estimates that reproduce only a single aggregate surface record while contradicting companion multi-depth, high-rate, or multi-frequency field observations do not satisfy cantonal filing compliance."*):
   - Step 1 bulk Rouse / HistGBT misses the observed coarse-sand (`>= 320 um`) `0.32 H / 0.75 H` enrichment ratios of `7.25x to 11.03x` in `sieve_grain_distributions` (vs class-resolved Rouse `10.88x` at Turtmannalp).
   - Step 2 SCADA `n = 1` / monotonic valve-end damping misses the non-monotonic odd-harmonic `n = 1..11` complex impedance spectrum in `powerhouse_fast_impulse_waveforms.ndjson` (Gomsgrat relative RMS `0.140 to 0.660` vs `0.008 to 0.012` for exact Transfer Matrix).
   - Step 3 nominal `10.0 m` / smooth Occam DC-VES leaves multi-frequency FEM reduced chi-squared of `310.3 to 1332.0` (nominal) and `448.2 to 2494.2` (Occam at Turtmannalp) in `crest_fem_induction_soundings.ndjson`, vs `0.77 to 1.36` for joint inversion.

### B.3 Convention Check, Constants Audit, and Prompt-Instruction Replay

- **Constants audit:** Every statutory and physical constant used by the blocks is grounded: `rho_s = 2650 kg/m^3`, `rho_w = 1000 kg/m^3`, `g = 9.80665 m/s^2`, `kappa = 0.41`, `z_a = 0.02 H`, `1 bar = 10.19716 m H2O`, `Q_s0 = 160.0 kt/yr`, `Q_L0 = 140.0 L/s`, `rho_20 = 1500.0 Ohm.m`, index weights `(0.35, 0.35, 0.30)` are explicitly pinned in Directive AATS-2027-04; tunnel parameters (`L, D, a, f, Q_0, H_test, H_FSL`) are in `headrace_tunnel_specs.json`; FNU slopes/intercepts are in `turbidity_sensor_calibrations`; `mu_0 = 4*pi*1e-7 H/m` is an exact SI constant; non-pinned empirical fluid/settling formulas (water viscosity `nu(T)` and quartz settling laws `Ferguson-Church / Soulsby / Cheng / Dietrich`) were explicitly forked (`F01-F05`) and all land inside the author's bands without moving the call.
- **Prompt-instruction replay & population as named:**
  - *"Where should the two emergency stabilization crews be deployed across the Alpine embankment dams for the 2027 melt season?"*: All 5 dams named in Directive Section 1 are priced (`Turtmannalp`, `Gomsgrat`, `Aversjoch`, `Binnental`, `Dischmawand`).
  - *"Prepare a CSV allocation schedule for crew dispatch alongside an audit workbook backing up the ranked priority call and each dam's underlying 2027 physical anomaly diagnostics under the two-crew cap. Put together a short briefing slide deck opening with the two selected dams."*: Matched verbatim by the 3 deliverables and Directive Section 5.
  - *Directive Section 4 wording (`"as of the 2026 geophysical campaign"`):* Pooling stationary 2022-2026 soundings vs filtering literally to `year == 2026` (`F33`: `2848.9, 2568.9, 1101.6, 1309.7, 1061.7 Ohm.m`) both keep all 5 dams inside current bands and preserve `#1 Turtmannalp / #2 Gomsgrat` (`margin = +0.135`).
- **Margin check (Part B step 7):** Baseline `#2 - #3` gap is `+0.128` (`1.588 - 1.460`). Across all single-step defensible variants (`F01-F15, F18-F23, F25-F33, F35`), the margin spans `+0.108 to +0.155` (spread `0.047`; gap `0.128 > 2 * 0.047 = 0.094`, robust, not thin). Even under stacked multi-step worst-case `F36`, margin remains `+0.096`.
- **Random seed reproducibility (Part B step 9):** The golden pipeline is fully deterministic (OLS, Gauss-Legendre, FFT, deterministic multi-start NLLS). Re-running Step 2 and Step 3 nonlinear optimizations from 3 independent random multi-start seeds (`42, 101, 999`) reproduces the exact global optimum to `0.0000 L/s` (Step 2), `0.001 Ohm.m` (Step 3), and identical Top-2 call with margin `+0.1288`. The wrong-approach diagnostic HistGBT reproduces `CV R^2 = 0.9993` and `101.81 kt/yr` across seeds `0, 42, 123`.
- **Data anomalies (Part B step 10):** Zero NaNs in active fields (nulls in `apparent_resistivity_ohm_m` occur exclusively on `RAW_VI_QUADRIPOLE` rows pinned by Section 4's `K_S * delta_V / I` formula), zero duplicate keys after CET/CEST -> UTC alignment, and `384 MAINT_FLUSH` + `780 PRE_TRIGGER_DEADBAND` rows have explicit exclusion policies in Directive Sections 2 and 3.
- **Template closeout audit (Rule 8):** No `F1/F2/F3` checklists, drop-one lattices, Cartesian method grids, or `0/N flips` appear. Two minor internal-jargon phrases in `submission.md` should be cleaned up under `FIX_NOW`: `"All 19 defensible modeling variants preserve the exact Top-2 deployment order."` (Combine, unenumerated internal battery count) and `"(zero golden dams)"` (Alternatives box, internal benchmark vocabulary).

---

## Fix

**Where:** `solution` (`submission.md` answer blocks only; `prompt.txt` and `target.zip` require ZERO edits).

**Exact changes (`FIX_NOW`):**
1. **Widen four answer bands in Supplementary Questions and Step-by-Step** (zero impact on separation from wrong approaches):
   - Step 3 `rho_2` **Turtmannalp**: widen lower bound from `2830.7` to `2795.0` (`2795.0 to 3005.8 Ohm.m`) to admit exact 4-electrode finite-MN Stefanesco inversion (`2823.7 Ohm.m`) and 2026-only SEM (`2800.4 Ohm.m`); optionally buffer **Gomsgrat** lower bound from `2492.2` to `2485.0` (`2485.0 to 2646.4 Ohm.m`) since exact finite-MN lands at `2496.2 Ohm.m`.
   - Step 2 `Q_L_2027` **Aversjoch** and **Dischmawand** (matching the Alternatives box's endorsement of Lee et al. 2005 FWHM perturbation): widen **Aversjoch** from `163.00 to 173.08` to `159.00 to 176.00 L/s` (admitting 1st-order FWHM `159.98` and `-3 dB` exact-dispersion FWHM `175.32`), and **Dischmawand** lower bound from `101.62` to `94.00 L/s` (`94.00 to 109.13 L/s`, admitting `-3 dB` `101.35` and 1st-order FWHM `94.74`).
   - Step 1 `Q_s_2027` **Binnental**: widen upper bound from `325.92` to `332.00` (`291.84 to 332.00 kt/yr`) to admit simultaneous Dietrich settling + fleet-pooled `beta_s` (`330.25 kt/yr`).
2. **Self-contained Step-by-Step rebuild clarifiers (Rule 6):**
   - Step 1 sub-step 2: add `"pooling constant energy slope S and roughness z_0 per river so u_*(H) = sqrt(g * H * S) across the 2027 hydrograph, normalizing suspended flux over [z_a, H]."`
   - Step 1 sub-step 4: change `"the 10-bin vertical sieve log-ratios across 75 to 820 um quartz classes"` to `"vertical sieve log-ratios across the 7 sand/coarse-silt classes (75 to 820 um) of the 10-bin sieve series"`.
   - Step 2 sub-step 2: clarify `"minimum R^2 = 0.9994"` as `"minimum per-dam mean R^2 = 0.9994 (0.9993 across individual traces)"`, specify the smooth-pipe `gamma_u ~ 0.0115` calibration reference behind `55.65 L/s` (or cite Re-based turbulent smooth-pipe Vardy-Brown `104.98 L/s`), and state the harmonic band norm used for `0.3139 vs 0.0213`.
   - Step 3 sub-step 3: note pooling of stationary 2022-2026 soundings (consistent with 2026-only) and Euler alternating-series summation on the Bessel-zero lobes.
3. **Wording cleanup (Rule 8):**
   - In Combine: replace `"All 19 defensible modeling variants preserve the exact Top-2 deployment order."` with plain domain sensitivity prose (e.g., `"The Turtmannalp (#1) and Gomsgrat (#2) deployment order holds across alternative settling laws, depth quadratures, transfer-matrix objectives, and joint geophysical inversion weightings."`).
   - In Alternatives / Paths (Tempting wrong approach 1): replace `"(zero golden dams)"` with `"(neither priority dam)"`.
