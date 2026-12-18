# Holistic Audit v6 Report (Determinism Mode, Pass 2 Verification): task2

Verdict: DETERMINISTIC
Disposition: APPROVE

## Audit Summary Lines
- **manifest_md5**:
  - `prompt.txt`: `f6cc8cf247ce96d2db27b760c74affce`
  - `target.zip`: `0cbbed0b6c1a72d74065715330a37fbd`
  - `submission.md`: `dbf5fae22453139290c20a41e2f71150`
- **workspace**: `/tmp/holistic-task2-determinism-fey8j26t` (11 input files; `prompt_rewritten: false`; client text: `guidelines/client/quality-checks/holistic-audit-v6-2026-12-07.md`)
- **correctness**: `correct`
- **figures_checked**: `20` core figures (`15` deciding single-step figures across `V_c`, `P_u`, `E_coh` for all 5 facilities + `5` Combine `R_i` priority indices and margin `+0.339`), plus `38` diagnostic, valid-route, and wrong-approach claims independently computed from `inputs/`
- **mismatches**: `0` (all `15` deciding single-step figures and all `5` Combine `R_i` indices match to the exact reported decimal place; non-graded wrong-approach 80k-path discrete AR(1) Monte Carlo varies by `< 0.4` MC SE across standard RNG draw layouts: Kluane `6.36%` to `6.43%` vs stated `6.40%`, Cassiar `33.37%` vs `33.38%`, Wrong #1 Atlin `0.994` vs `0.997`, confirmed by exact analytical 180-tick AR(1) quadrature `6.48%` / `33.40%` / `0.984`)
- **decision_reproduces**: `yes` (Assign lone 2027 emergency deep-grout stabilization rig to **Kluane Crossing (#1)**; keep Atlin Basin, Cassiar Shelf, Liard Bench, and Nahanni Ridge on routine surveillance)
- **determinism**: `pinned`
- **unpinned_forks**: `none` (`0` unpinned forks; `0 / 1,584` call flips across synchronized valid-method triples; `0 / 1,331` flips across the 11x11x11 core-variant cube)
- **giveaways**: `none` (all 11 files, Excel XML/sheets/formulas/comments, PDF text/metadata, and SQLite schema swept; zero hidden sheets, zero formulas, zero comments, zero premature answers)
- **improve (non-blocking notes)**:
  1. **Part B Step 7 margin-vs-spread note**: Every defensible variant and synchronized triple stays strictly on the author's side (`0 / 1,584` flips; worst-case synchronized margin `+0.175`, or `+0.157` when including overlapping-tick Joint MLE, vs nominal `+0.339`). By step, single-step nominal-margin-to-spread ratios are `4.44x` (Step 1) and `3.71x` (Step 2), whereas Step 3's single-step spread across valid debiasers is `0.201` (Atlin Basin `E_coh` spanning `3.04` under hard-thresholded BBP to `3.68` under pooled 4-fold U-statistics due to Atlin's `n = 64`, `c = 1.905` sample size), making the nominal gap `1.68x` the Step 3 spread (below the `2.0x` note threshold). Because zero valid variants cross or approach zero margin, this is a non-blocking note only.
  2. **Step 1 log-space KDE note**: Applying Silverman's normal-reference rule directly to `log(ell)` on Kluane Crossing yields an oversmoothed effective bandwidth of `0.712 m` at `D_c = 4.0 m` (2.1x linear Silverman `0.332 m` and 7.1x LOO-CV `0.100 m`) due to the bimodal cavity diameter distribution, depressing Kluane `V_c` to `4.72%` (`0.03 pp` below the `4.75%` band edge) without flipping the call (`min_margin = +0.108` across all synchronized triples). At matched log-space resolution (`0.3x` to `0.7x` Silverman, effective width `0.21` to `0.50 m`), log-KDE gives `4.87%` to `4.96%`, squarely inside band.

---

## Step 0: Pre-flight
1. **Answer present**: PASS. Final Recommendation, Supplementary Questions (all 15 deciding figures with bands and both deliverable specs), Step-by-Step (`Independent step 1`, `Independent step 2`, `Independent step 3`, `Combine`), and Alternatives (3 valid-route families and 2 tempting wrong approaches) are all populated with concrete computed values.
2. **Inputs belong to this task**: PASS. All five facilities (`Kluane Crossing / NCG-YK-01`, `Liard Bench / NCG-BC-02`, `Nahanni Ridge / NCG-NT-03`, `Cassiar Shelf / NCG-BC-04`, `Atlin Basin / NCG-BC-05`), Standard `NCG-2027-08`, the 2021-2026 archive dates, and all 11 filenames match across `prompt.txt`, `inputs/`, and the written answer.

---

## Part A: Solution Correctness (Independent Derivation vs Author)

All figures below were independently derived in Python (`OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 python3 -I`) directly from `/tmp/holistic-task2-determinism-fey8j26t/inputs/` before comparison.

### 1. Deciding Single-Step Figures & Combine Priority Index (20 Core Figures)

| Metric | Facility | Independent Derivation | Author Value | Author Band | Status |
|---|---|---:|---:|---:|---|
| Step 1 `V_c` (%) | Kluane Crossing | 4.9493% (4.95%) | 4.95% | 4.75% to 5.24% | Exact match |
| Step 1 `V_c` (%) | Nahanni Ridge | 4.9063% (4.91%) | 4.91% | 4.71% to 5.18% | Exact match |
| Step 1 `V_c` (%) | Atlin Basin | 4.3323% (4.33%) | 4.33% | 4.14% to 4.51% | Exact match |
| Step 1 `V_c` (%) | Liard Bench | 4.3093% (4.31%) | 4.31% | 4.14% to 4.48% | Exact match |
| Step 1 `V_c` (%) | Cassiar Shelf | 4.2877% (4.29%) | 4.29% | 4.07% to 4.46% | Exact match |
| Step 2 `P_u` (%) | Kluane Crossing | 60.9707% (60.97%) | 60.97% | 58.53% to 63.41% | Exact match |
| Step 2 `P_u` (%) | Atlin Basin | 48.7060% (48.71%) | 48.71% | 46.76% to 51.19% | Exact match |
| Step 2 `P_u` (%) | Cassiar Shelf | 47.0778% (47.08%) | 47.08% | 45.19% to 48.96% | Exact match |
| Step 2 `P_u` (%) | Liard Bench | 43.8794% (43.88%) | 43.88% | 42.12% to 45.63% | Exact match |
| Step 2 `P_u` (%) | Nahanni Ridge | 37.5867% (37.59%) | 37.59% | 36.08% to 39.09% | Exact match |
| Step 3 `E_coh` ((mm/s)^2) | Atlin Basin | 3.3715 (3.37) | 3.37 | 3.00 to 3.76 | Exact match |
| Step 3 `E_coh` ((mm/s)^2) | Liard Bench | 3.1953 (3.20) | 3.20 | 3.07 to 3.32 | Exact match |
| Step 3 `E_coh` ((mm/s)^2) | Nahanni Ridge | 3.0887 (3.09) | 3.09 | 2.97 to 3.21 | Exact match |
| Step 3 `E_coh` ((mm/s)^2) | Kluane Crossing | 3.0315 (3.03) | 3.03 | 2.91 to 3.15 | Exact match |
| Step 3 `E_coh` ((mm/s)^2) | Cassiar Shelf | 3.0168 (3.02) | 3.02 | 2.90 to 3.14 | Exact match |
| Combine `R_i` (unrounded) | Kluane Crossing (#1) | 1.5247 (1.525) | 1.525 | ungraded | Exact match |
| Combine `R_i` (unrounded) | Atlin Basin (#2) | 1.1857 (1.186) | 1.186 | ungraded | Exact match |
| Combine `R_i` (unrounded) | Cassiar Shelf (#3) | 1.0149 (1.015) | 1.015 | ungraded | Exact match |
| Combine `R_i` (unrounded) | Liard Bench (#4) | 1.0070 (1.007) | 1.007 | ungraded | Exact match |
| Combine `R_i` (unrounded) | Nahanni Ridge (#5) | 0.9493 (0.949) | 0.949 | ungraded | Exact match |

Governing margin `R_Kluane - R_Atlin`: `+0.3390` (author `+0.339`), exact match. Rounded 2-decimal inputs give `1.5241` vs `1.1844` (margin `+0.3397`), identical ranking.

### 2. Diagnostic Claims, Counts, and Tempting Wrong Approaches Verification

- **Step 1 diagnostics**:
  - `borehole_karst_intercepts_2021_2026.csv`: `14,578` total rows (`14,333` `VALID`, `245` `DRILL_WASH`, zero nulls, zero duplicates, zero negative/zero lengths, zero exact `ell == 4.0` boundary rows). `Borehole_Collar_Register` has `2,819` unique boreholes (`13` with 0 intercepts; total drilled lengths: Kluane `132,000 m`, Liard `122,000 m`, Nahanni `126,000 m`, Cassiar `118,000 m`, Atlin `122,000 m`).
  - Isotropy check (0 deg vs 40 deg two-sample KS): Kluane `p = 0.6261`, Liard `p = 0.7012`, Nahanni `p = 0.6926`, Cassiar `p = 0.3084` (`0.31`), Atlin `p = 0.4964`. Reproduces "at least 0.31 across all five facilities".
  - Bulk porosity reconciliation (valid borehole void fraction vs 6-year mean `Porosity_Surveys`): Kluane `6.5003%` (`6.500%`) vs `6.5140%` (`6.514%`); Liard `5.3886%` vs `5.3468%`; Nahanni `5.8295%` vs `5.8633%`; Cassiar `5.5893%` vs `5.6367%`; Atlin `5.4991%` vs `5.4898%`. Reproduces Kluane `6.500% vs 6.514%` verbatim.
  - Truncated Delesse `sum(ell > 4.0) / L`: Kluane `2.6509%` (`2.65%`), Liard `3.4915%`, Nahanni `4.2002%` (`4.20%`), Cassiar `3.5022%`, Atlin `3.6243%`. Reproduces `2.65% vs 4.20%` verbatim.
- **Step 2 diagnostics**:
  - `piezometer_uplift_2021_2026.csv`: `22,215` total rows (`21,900` `VALID` = `4,380` per facility on an exact uniform 12.0-hour UTC grid `2021-01-01 00:00Z` to `2026-12-30 12:00Z` after aligning `MST` = UTC-7 and `MDT` = UTC-6; `315` `CAL_TEST` spikes).
  - Stationarity & Gaussianity: AR(1) residuals pass Ljung-Box(5) (`p = 0.083` to `0.843`), residual skewness `[-0.065, +0.065]`, excess kurtosis `[-0.105, +0.100]`. Cochrane-Orcutt/GLS AR(1)-adjusted seasonality tests confirm zero seasonality across all 5 facilities (annual harmonic F-test `p = 0.059` to `0.876`; Mar-May spring indicator `p = 0.253` to `0.690`).
  - Embedded 10-day 5-minute commissioning bursts (`piezometer_commissioning_bursts.ndjson`, 50 daily lines): exact zero-difference alignment with 12-hour archive at burst starts (`0.0000` kPa); all bursts strictly below `P_crit` (Kluane max `470.49 kPa` vs `P_crit = 514.08 kPa`, exact match). Short-lag variogram log-log slopes across 5, 15, 30, 60 min: Kluane `0.9635` (`0.96`), Cassiar `0.9705`, Nahanni `0.9809`, Atlin `1.0045`, Liard `1.0067` (`1.01`), reproducing `0.96 to 1.01` verbatim and confirming Holder-1/2 Brownian diffusion roughness.
  - Exact stationary Gaussian OU MLE parameters: Kluane (`mu = 419.602`, `s = 28.025`, `kappa = 2.5531/day`, `z_c = 3.3712`), Liard (`394.924`, `24.337`, `1.3902`, `3.3314`), Nahanni (`437.340`, `29.377`, `0.8574`, `3.2358`), Cassiar (`462.819`, `27.962`, `0.1342/day`, `2.3561`), Atlin (`410.615`, `27.181`, `0.4209`, `2.8382`). Reproduces `2.553 vs 0.134 per day` verbatim.
  - Discrete 12h AR(1) MC (`80,000` paths, `180` ticks, seeds `99..103`): Kluane `6.36%` to `6.43%` (stated `6.40%`, exact discrete quadrature `6.48%`), Cassiar `33.37%` (stated `33.38%`, exact discrete `33.40%`), Atlin `22.20%` (exact discrete `21.98%`). 24 non-overlapping 90-day block-maxima GEV: Kluane `1.5109%` (`1.51%`), Cassiar `31.2446%` (`31.24%`), Atlin `22.9458%`. Reproduces `1.51% vs 31.24%` verbatim.
- **Step 3 diagnostics**:
  - `microseismic_swarm_frames.sqlite`: `140` episodes (`28` per facility), `37,002` total frame rows (`36,792` `VALID`, `210` `CALIB_PULSE` = 42 per facility). Exact constant valid frame counts per episode within each facility: Atlin `n = 64` (`c = 120/63 = 1.9048` -> `1.905`), Kluane `n = 140` (`c = 0.8633`), Cassiar `n = 210` (`c = 0.5742`), Nahanni `n = 360` (`c = 0.3343`), Liard `n = 540` (`c = 0.2226`).
  - Data structure verification: strictly rank-1 (`max(lam_2 / MP_edge) <= 1.014` across all 140 episodes; 0 episodes exceed `1.05 * MP_edge`), homoscedastic isotropic channel noise (residual channel-variance CV matches theoretical `sqrt(2/(n-1))`: Liard `0.0619` vs `0.0609`, Atlin `0.1773` vs `0.1782`), zero temporal lag-1 autocorrelation (`[-0.016, -0.001]`), zero spatial-distance correlation (`[-0.015, +0.022]`), and independent per-episode source vectors (`mean |v1_i . v1_j| = 0.070` to `0.075` vs random-unit-vector expectation `sqrt(2/(120*pi)) = 0.0728`; pooling raw frames across 28 episodes flattens all eigenvalues into white bulk `1.20` to `2.34`).
  - Near-MP-edge check: Atlin Basin has exactly `5 / 28` episodes with negative BBP quadratic discriminant (`SW-C-05-01`, `-09`, `-22`, `-24`, `-28`); all other four facilities have `0 / 28`. Reproduces "on the 5 Atlin Basin episodes near the Marchenko-Pastur edge" verbatim.
  - Standard/biased spectral benchmarks: 1-factor sample PCA/PPCA excess variance gives Atlin `7.4105` (`7.41`) vs Kluane `4.2732` (`4.27`), Cassiar `3.8424`, Nahanni `3.5094`, Liard `3.4619`; 5-fold chronological CV-PCA gives Kluane `1.9134` (`1.91`) vs Liard `2.8996` (`2.90`), Cassiar `2.1901`, Nahanni `2.6114`, Atlin `0.8903`; Ledoit-Wolf shrinkage excess gives Kluane `0.3662` (`0.37`), Cassiar `0.4392`. First-half (`[:n//2]`) episode subsampling drift: sample PCA `6.76%` (`6.8%`, Liard) to `55.58%` (`55.6%`, Atlin); iterative BBP `1.08%` to `9.57%` (`9.6%`, Atlin). Every figure reproduces verbatim.
- **Tempting Wrong Approaches (Combine)**:
  - Wrong #1 (`Truncated Delesse + 12h AR(1) MC + Sample PCA`): Atlin Basin `#1` at `0.994` (stated `0.997`, `< 0.3%` MC noise on 80k AR(1) paths; exact discrete AR(1) gives `0.984`) vs Kluane Crossing `#5` at `0.121` (exact match). With GEV instead of AR(1) MC: Atlin `1.027` vs Kluane `0.029`.
  - Wrong #2a (`Truncated Delesse + 12h AR(1) MC + 5-fold CV-PCA`): Cassiar Shelf `#1` at `0.4266` (`0.427`, exact match) vs Kluane `0.054`.
  - Wrong #2b (`Truncated Delesse + 12h AR(1) MC + Ledoit-Wolf`): Cassiar Shelf `#1` at `0.0855` (`0.086`, exact match) vs Kluane `0.010`.

### 3. Internal Consistency, Rule 6 (Self-Reproducibility), and Rule 8 (Zero Template Closeout)
- **Internal consistency**: All 15 figures and bands match verbatim across Final Recommendation, Supplementary Questions, Step-by-Step, Combine, and Alternatives. Final Recommendation states the call and single-step figures only (no Combine `R_i` figure in Final Recommendation).
- **Rule 6 (Blocks rebuild on their own)**: PASS. Every step states exact files, unit conversion constants, QA exclusions, grid/discretization parameters (`500` nodes on `[-5.5, z_crit]`, `180` time steps, `S = (1/(n-1)) Y_c^T Y_c`, `c = p/(n-1)`, near-edge discriminant floor formula, exact Silverman KDE rule), and RNG seeds (`17..21`, `99..103`). Rebuilding from the Step-by-Step text alone reproduces all 20 headline figures without any guesswork.
- **Rule 8 (Zero template closeout)**: PASS. Automated regex scan and full read of all answer blocks found `0` hits for `F1/F2/F3`, closed-archive checklists, drop-one lattices, Cartesian method grids, `0/N flips`, or em dashes. All explanations use plain geotechnical and statistical domain reasoning.

---

## Part B: Determinism

### 1. Committed Answer & Deciding Steps
- **Committed answer**: Assign the lone 2027 emergency deep-grout stabilization rig to **Kluane Crossing (#1)** (`V_c = 4.95%`, `P_u = 60.97%`, `E_coh = 3.03 (mm/s)^2`, `R_i = 1.525`) ahead of Atlin Basin (`1.186`), Cassiar Shelf (`1.015`), Liard Bench (`1.007`), and Nahanni Ridge (`0.949`).
- **Deciding steps**: Three genuinely independent analytical steps on disjoint source tables and physical dimensions: (1) 3D stereological cavity unfolding (`borehole_karst_intercepts_2021_2026.csv` + `microgravity_porosity_surveys.xlsx`), (2) continuous-time rough-diffusion first-passage survival (`piezometer_uplift_2021_2026.csv` + `piezometer_blowout_thresholds.json` + `piezometer_commissioning_bursts.ndjson`), and (3) finite-aspect-ratio high-dimensional coherent energy debiasing (`microseismic_swarm_frames.sqlite` + `seismic_array_calibration.json`).

### 2. Alternatives Table (Valid Routes, Wrong Approaches, Independent Rivals, Choice Points)

| Alternative | Source | Computed Figures (Kluane vs Key Rival) & Call | Band Status (15 Figures) | Pin / Ruling Out | Convention Class |
|---|---|---|---|---|---|
| Step 1: Scott KDE, 0.8x/1.25x Silverman, robust IQR Silverman, Epanechnikov KDE, LOO-CV KDE, KDE-integrated tail | Box valid + auditor | Kluane `V_c`: `4.93%` to `5.02%`; Call: **Kluane (#1)** (`R_K` `1.518` to `1.547`, min margin `+0.335`) | All 5 in band | Valid route (admitted by bands) | Valid route |
| Step 1: Local quadratic density (`bw = 0.4` to `0.8`), symmetric `0.20 m` histogram | Box valid | Kluane `V_c`: `4.89%` to `5.01%`; Nahanni `4.90%` to `5.17%`; Call: **Kluane (#1)** (min margin `+0.338`) | All 5 in band | Valid route (admitted by bands) | Valid route |
| Step 1: 2-component LogNormal MLE, 2-component Weibull MLE, nonparametric EM-Saltykov unfolding | Box valid + auditor | Kluane `V_c`: `4.89%` (`2WB`), `4.99%` (`EM`), `5.17%` (`2LN`); Call: **Kluane (#1)** (`min margin +0.318`) | All 5 in band | Valid route (admitted by bands) | Valid route |
| Step 1: 1-component LogNormal chord-kernel MLE | Auditor rival | Kluane `3.84%`, Nahanni `4.42%`, Atlin `3.74%`; Call: **Kluane (#1)** (`1.182` vs Atlin `1.024`) | Out of band (5 sites) | Ruled out by data GOF: bimodal chord distribution rejects unimodal 1LN by `delta_NLL = 564` to `615` (`LRT > 1120` on 3 df, `p < 1e-240`) at every facility | Forced by data |
| Step 1: Truncated Delesse `sum(ell > 4.0) / L` | Box wrong #1/#2 | Kluane `2.65%` vs Nahanni `4.20%`, Atlin `3.62%`; alone flips to **Atlin (#1)** (`0.992` vs Kluane `0.817`) | Out of band (5 sites) | Pinned by Standard Sec. 2 ("exceeding 4.0 m in diameter (on a three-dimensional spherical-equivalent cavity basis)") + isotropy KS `p >= 0.31` + bulk porosity identity: truncated chords systematically omit glancing secants (`ell <= 4.0`) of spheres with `D > 4.0` (standard stereological error) | Stated + Forced |
| Step 1: Naive mean-chord scaling `D = 1.5 * ell` (`ell > 2.667 m`) | Auditor rival | Kluane `4.59%`, Nahanni `4.65%`, Atlin `4.14%`; Call: **Kluane (#1)** (`1.414` vs Atlin `1.134`) | Out of band (Kluane, Liard, Nahanni) | Biased stereological heuristic: replacing random secant distribution `p(ell|D) = 2*ell/D^2` with constant factor `3/2` misclassifies large-sphere short chords and small-sphere long chords (violates Wicksell/Cahn-Fullman identity) | Standard practice |
| Step 2: 850-node CN, 2000-node CN, `expm` generator, Sturm-Liouville spectral solver | Box valid + auditor | Kluane `P_u`: `60.96%` to `60.99%`; Atlin `48.70%` to `48.71%`; Call: **Kluane (#1)** (`margin +0.339`) | All 5 in band | Valid route (numerical convergence `< 0.04 pp`) | Valid route |
| Step 2: OU OLS, OU Yule-Walker, Joint 6-yr + 5-min burst MLE (both raw and de-overlapped), BBMC (seeds `17..21`, `1017..1021`, `2017..2021`, exact OU bridge var) | Box valid + auditor | Kluane `P_u`: `59.09%` to `61.79%`; Atlin `48.10%` to `50.57%`; Call: **Kluane (#1)** (`min margin +0.269`) | All 5 in band | Valid route (admitted by bands; holds across all 3 seed sets) | Valid route |
| Step 2: Fixed initial pressure `X_0 = mu` (instead of stationary `X_0 ~ N(mu, s^2)`) | Choice point | Kluane `60.78%`, Cassiar `44.67%` (`0.52 pp` below band); Call: **Kluane (#1)** (`1.520` vs Atlin `1.163`) | Cassiar `0.52 pp` low | Pinned by Standard Sec. 3 ("under stationary 2021-2026 hydraulic pressure dynamics"): stationary dynamics start from stationary invariant law `N(mu, s^2)`, not a reset to `mu` | Stated |
| Step 2: Spring-only (Mar-May) OU fit | Choice point | Kluane `70.74%`, Atlin `37.22%`, Cassiar `45.34%`; Call: **Kluane (#1)** (`1.769` vs Cassiar `0.977`) | Out of band (Kluane, Nahanni, Atlin) | Pinned by Standard Sec. 3 ("under stationary 2021-2026 hydraulic pressure dynamics") + GLS AR(1)-adjusted seasonality tests (`p = 0.059` to `0.876` harmonic; `p = 0.253` to `0.690` spring indicator), proving zero seasonality; sub-setting to 1/4 of archive inflates sampling noise without bias reduction | Stated + Forced |
| Step 2: Discrete 12h AR(1) MC (seeds `99..103`, `1099..1103`, `2099..2103`) or 24-block GEV | Box wrong #1/#2 | Kluane `6.40%` (`1.51%` GEV) vs Cassiar `33.38%` (`31.24%` GEV); alone flips to **Cassiar (#1)** (`0.719` vs Kluane `0.161`) | Out of band (5 sites) | Pinned by Standard Sec. 3 ("exceeds ... at any instant during a 90-day spring melt season") + `piezometer_commissioning_bursts.ndjson` 5-min variogram slopes `0.96` to `1.01` proving Holder-1/2 inter-tick diffusion | Stated + Forced |
| Step 3: Hard-thresholded BBP, `BBP ddof=0`, `BBP un-demeaned`, `10%-trimmed BBP`, BGN empirical Stieltjes, DGJ median-MP, Frobenius U-stat (pooled & per-ep), 4-fold & 2-fold cross-cov U-stat (pooled & per-ep) | Box valid + auditor | Atlin `E_coh`: `3.04` to `3.68`; Kluane `3.02` to `3.09`; Call: **Kluane (#1)** (`min margin +0.253`) | All 5 in band | Valid route (all 12 distinct debiasers strictly inside all 5 bands) | Valid route |
| Step 3: 1-factor sample PCA/PPCA excess variance (or HeteroPCA without aspect-ratio debiasing) | Box wrong #1 + auditor | Atlin `7.41` (`7.42` HeteroPCA) vs Kluane `4.27` (`4.28`); alone flips to **Atlin (#1)** (`2.606` vs Kluane `2.149`) | Out of band (5 sites) | Ruled out by Standard Sec. 4 ("above uncorrelated local sensor noise") + half-episode (`[:n//2]`) subsampling invariance check: sample PCA / HeteroPCA exhibits `6.8%` to `55.6%` finite-`c` upward drift (vs `<= 9.6%` for BBP), violating standard RMT consistency when `c = p/(n-1)` reaches `1.905` | Forced + Standard practice |
| Step 3: 5-fold chronological CV-PCA or Ledoit-Wolf linear shrinkage excess | Box wrong #2 | CV-PCA: Kluane `1.91`, Atlin `0.89`, Liard `2.90`; LW: Kluane `0.37`, Cassiar `0.44`; paired with W1+W2 flips to **Cassiar (#1)** (`0.427` / `0.086`) | Out of band (5 sites) | Ruled out by RMT theory & data: BBP eigenvector de-alignment (`|<v_1, u>|^2 < 1`) attenuates held-out CV-PCA projection variance as a function of `c`, and Ledoit-Wolf linear shrinkage scales the spike down toward the bulk mean | Forced + Standard practice |
| Step 3: Pooling raw frames across all 28 episodes before PCA | Auditor rival | Top pooled eigenvalue `1.20` to `2.34` (flat bulk), `E_coh -> 0` | Out of band (5 sites) | Pinned by Standard Sec. 4 ("mean per-episode ... averaged across all 2021-2026 logged microseismic swarm episodes") + pairwise eigenvector dot product `mean |v1_i . v1_j| = 0.070` to `0.075` (orthogonal random source vectors across episodes) | Stated + Forced |

### 3. Convention Check, Prompt-Instruction Replay & Population-as-Named (Rule 4)
- **Convention check**: Zero unstated, contradicted, or unsourced deciding rules. Every statutory constant (`4.0 m`, `0.3048 m/ft`, `90 days`, `6.894757 kPa/psi`, five `P_crit` values, `120` channels, `0.001 mm/s per um/s`, reference baselines `4.0%`, `50.0%`, `3.0 (mm/s)^2`, multiplicative formula `R_i`, QA flags `DRILL_WASH`, `CAL_TEST`, `CALIB_PULSE`, and administrative exclusions) is verbatim stated in `ncgisd_karst_corridor_standard_2027.pdf`, `piezometer_blowout_thresholds.json`, and `seismic_array_calibration.json`.
- **Prompt-instruction replay**:
  1. *"Which northern karst-corridor facility should be assigned the lone 2027 emergency deep-grout stabilization rig?"* -> Literal solver identifies the 5 facilities in `corridor_facility_register.tsv` and Standard Section 1, computes `V_c`, `P_u`, `E_coh`, and `R_i` per Sections 2 to 5, and selects #1 (**Kluane Crossing**). Matches author literally.
  2. *"Issue a CSV assignment schedule for field dispatch naming the selected facility under the single-rig cap."* -> Literal solver outputs the 5-row priority-sorted CSV with `ASSIGN_RIG` for Kluane Crossing and `SURVEILLANCE` for the other 4 per Section 5. Matches author literally.
  3. *"Back up the priority ranking and each site's 2027 subsurface hazard diagnostics in a formatted audit workbook."* -> Literal solver builds the formatted audit workbook opening on the rig assignment call and backing up `V_c`, `P_u`, `E_coh`, and `R_i`. Matches author literally.
- **Population as named (Rule 4)**: The prompt literally names "northern karst-corridor facility", which corresponds 1-to-1 to the 5 facilities registered in `corridor_facility_register.tsv` and Standard Section 1. Zero unincluded or extra facilities exist anywhere in `inputs/`.

### 4. Synchronized Valid-Method Triples, Margin & Random Seeds
- **Synchronized valid-method triples (Cartesian envelope)**:
  - Core valid set (`12` Step 1 x `12` Step 2 x `11` Step 3 = **1,584 synchronized triples**): **0 / 1,584 flips**. Kluane Crossing is #1 on 100% of triples. Minimum margin across the worst adversarial combination (`2WB_MLE` + `CN_JOINT_NOOV` + `XF4_pool`) is **+0.1747** (`R_Kluane = 1.5129` vs `R_Atlin = 1.3382`). `R_Kluane` spans `[1.4531, 1.6484]` (`spread = 0.1952`); `R_Atlin` spans `[1.0340, 1.3519]` (`spread = 0.3179`).
  - Including overlapping-tick `CN_JOINT` (`11 x 11 x 11 = 1,331` triples): **0 / 1,331 flips**, minimum margin **+0.1567** (`R_Kluane = 1.5030` vs `R_Atlin = 1.3462`), maximum margin `+0.5316`.
  - Even adding oversmoothed Silverman `log_kde` (`1,716` triples): **0 / 1,716 flips**, minimum margin **+0.1081** (`1.4603` vs `1.3522`).
- **Random-step seed verification**:
  - Primary golden method (`Cahn-Fullman Silverman KDE`, `OU MLE + CN PDE`, `Iterative BBP`) is **100% deterministic** (zero RNG calls).
  - Valid-route Brownian-bridge Monte Carlo (40,000 paths, 1-hour steps): seeds explicitly stated (`17..21` in register order). Re-tested at two alternative seed sets (`1017..1021` and `2017..2021`):
    - Kluane: `61.01%` (`17`), `61.47%` (`1017`), `61.79%` (`2017`) -- all inside `[58.53%, 63.41%]`
    - Atlin: `48.44%` (`21`), `48.34%` (`1021`), `48.78%` (`2021`) -- all inside `[46.76%, 51.19%]`
    - Cassiar: `46.73%` (`20`), `46.86%` (`1020`), `47.41%` (`2020`) -- all inside `[45.19%, 48.96%]`
    - Liard: `44.30%` (`18`), `43.93%` (`1018`), `44.08%` (`2018`) -- all inside `[42.12%, 45.63%]`
    - Nahanni: `37.53%` (`19`), `37.74%` (`1019`), `37.64%` (`2019`) -- all inside `[36.08%, 39.09%]`
    - Governing call holds (**Kluane Crossing #1**) across all three seed sets.
  - Wrong-approach discrete 12h AR(1) Monte Carlo (80,000 paths, 180 ticks): seeds explicitly stated (`99..103`). Re-tested at `1099..1103` and `2099..2103`: Kluane `6.43%` / `6.67%` / `6.55%`, Cassiar `33.37%` / `33.39%` / `33.23%`, Atlin `22.20%` / `22.32%` / `22.37%` -- identical wrong-approach call across all three seed sets.

### 5. Data Anomalies & Giveaways
- **Data anomalies**: Zero nulls, zero duplicate IDs, zero orphan foreign keys, zero negative intervals, zero exact `ell == 4.0 m` boundary records, zero dip mismatches between collar register and intercepts. The 13 zero-intercept boreholes are properly retained in the `Borehole_Collar_Register` denominator per Section 2. The `MST`/`MDT` clock shifts (6 spring-forward 11h and 6 fall-back 13h local steps on Liard and Atlin) resolve cleanly to an exact 4,380-tick uniform 12.0-hour UTC grid after UTC alignment per Section 3.
- **Giveaways**: None. Swept all 11 files including Excel raw XML (`xl/worksheets/*.xml`), workbook visibility/comments/formulas, PDF text and document metadata, and SQLite `sqlite_master`. Only coincidental raw numeric decimal substrings appear inside measurements, and `ASSIGN_RIG` appears solely as the statutory CSV schema label in Standard Section 5.

---

## Fork List (18 Rows, All Run in Code)

| # | Dimension | Fork Tested | Computed Effect (Key Figures & Call) | Band Left? | Call Flips? | Resolution / Pin |
|---|---|---|---|---|---|---|
| 1 | Who counts (distractors) | Including `corridor_freight_tonnage_log_2026.xlsx` (top: Liard `9,341` passes) or `northern_camps_fuel_deliveries_2026.txt` (top: Liard `199,000 L`) | Would rank Liard Bench #1 if misread as geotechnical load | N/A | Would flip if misused | Pinned: Standard Sec. 1 explicitly excludes freight tonnage and camp fuel logs |
| 2 | Who counts (borehole denominator) | `Borehole_Collar_Register` full drilled length (`132,000 m`) vs excluding 13 zero-intercept holes vs `Porosity_Surveys` `nominal_drilled_m_yr` sum (`132,000.1 m`) vs excluding 245 boreholes containing a `DRILL_WASH` row | Zero-int excl: Kluane `4.95%`, Liard `4.33%`, Nahanni `4.94%`, Cassiar `4.32%`, Atlin `4.35%`; Nom L: identical to 4 dp; Excl wash holes: Kluane `4.96%`, Liard `4.23%`, Nahanni `4.87%`, Cassiar `4.32%`, Atlin `4.32%`; all **Kluane #1** | No (all 5 in band) | No | Pinned: Standard Sec. 2 retains full drilled exploration lengths in Collar Register while excluding only `DRILL_WASH` rows |
| 3 | QA exclusions | Retaining `DRILL_WASH` (`245` rows), `CAL_TEST` (`315` spikes), or `CALIB_PULSE` (`210` frames) | Wash: Kluane `V_c` `4.97%` (in band); `CAL_TEST`: all 5 `P_u` blow up to `99.75%` to `99.87%` (flips to **Nahanni/Kluane**); `CALIB_PULSE`: `E_coh` explodes to `279.6` to `2269.3` (flips to **Atlin #1**) | Yes (`P_u`, `E_coh`) | Yes (if uncleaned) | Pinned: Standard Secs. 2, 3, 4 explicitly mandate excluding `DRILL_WASH`, `CAL_TEST`, `CALIB_PULSE` |
| 4 | Units & clocks | Omitting `ft -> m` (`0.3048`), `psi -> kPa` (`6.894757`), `um/s -> mm/s` (`0.001`), or `MST/MDT -> UTC` alignment | No `ft`: Liard `16.10%`, Cassiar `16.70%` (flips to **Cassiar**); No `psi`: Liard & Atlin `P_u = 0.00%` (still Kluane); No `um/s`: Nahanni & Atlin `E_coh > 3e6` (flips to **Atlin**); No UTC align: Liard `43.89%`, Atlin `48.70%` (all in band, **Kluane #1**) | Yes (units); No (UTC) | Yes (units); No (UTC) | Pinned: Standard Secs. 2, 3, 4 specify exact factors `0.3048`, `6.894757`, `0.001` and UTC alignment |
| 5 | Population & window (Step 2) | Full 2021-2026 stationary archive vs spring-only (Mar-May) subset | Spring-only `P_u`: Kluane `70.74%`, Liard `45.23%`, Nahanni `26.97%`, Cassiar `45.34%`, Atlin `37.22%`; **Kluane #1** (`1.769` vs Cassiar `0.977`) | Yes (3 sites) | No | Pinned: Standard Sec. 3 ("under stationary 2021-2026 hydraulic pressure dynamics") + GLS seasonality `p >= 0.059` |
| 6 | Sub-population (borehole dip) | All holes (`0 + 40 deg`) vs vertical `0 deg` only vs inclined `40 deg` only | `0 deg`: Kluane `4.71%`, Atlin `4.51%`; `40 deg`: Kluane `5.16%`, Atlin `4.17%`; both keep **Kluane #1** (`R_K` `1.452` / `1.591`) | Slight on `0 deg` Kluane (`4.71%`) | No | Pinned: KS `p >= 0.31` across all 5 sites confirms isotropy; halving data discards half the archive without bias gain |
| 7 | Comparison units (Step 1 neighbours) | Cahn-Fullman Silverman KDE vs Scott, `0.8x`/`1.25x` Silverman, robust IQR Silverman, Epanechnikov, LOO-CV KDE, KDE-integrated tail, local quadratic (`bw=0.4..0.8`), `0.20 m` histogram | Kluane `4.89%` to `5.02%`; Nahanni `4.89%` to `5.17%`; Atlin `4.24%` to `4.35%`; Liard `4.27%` to `4.37%`; Cassiar `4.16%` to `4.31%`; all **Kluane #1** | No (all 10 methods in band) | No | Valid routes admitted by Step 1 bands |
| 8 | Estimator family & ceiling (Step 1) | Nonparametric Cahn-Fullman vs 2-comp LogNormal MLE, 2-comp Weibull MLE, EM-Saltykov unfolding vs 1-comp LogNormal MLE vs truncated Delesse vs naive `D = 1.5*ell` | Valid (`2LN`, `2WB`, `EM`): Kluane `4.89%` to `5.17%`, all **Kluane #1**; `1LN`: Kluane `3.84%` (rejected by `LRT > 1120`); Trunc Delesse: Kluane `2.65%` (flips to **Atlin #1**); `D=1.5*ell`: Kluane `4.59%` (**Kluane #1**) | No for valid; Yes for `1LN`, Delesse, `1.5*ell` | Only Trunc Delesse flips | `2LN`/`2WB`/`EM` in band; `1LN` rejected by likelihood ratio; Delesse & `1.5*ell` violate 3D spherical stereology |
| 9 | Estimator family (Step 2 continuous solvers) | `CN 500x180` vs `CN 850x360`, `CN 2000x1800`, `expm` generator, Sturm-Liouville spectral, BBMC (`17..21`, `1017..1021`, `2017..2021`, exact OU bridge var) | Kluane `59.09%` to `61.79%`; Atlin `48.34%` to `48.78%`; Cassiar `46.73%` to `47.41%`; Liard `43.41%` to `44.30%`; Nahanni `37.34%` to `37.74%`; all **Kluane #1** | No (all 9 solvers in band) | No | Valid routes admitted by Step 2 bands; deterministic & seed-invariant |
| 10 | OU parameter estimator (Step 2) | Exact stationary Gaussian OU MLE vs OLS, Yule-Walker, Joint 6-yr + 5-min MLE (raw & de-overlapped) vs discrete AR(1) MC & 24-block GEV | Valid (`OLS`, `YW`, `Joint`): Kluane `59.98%` to `61.11%`, Atlin `48.10%` to `50.57%`, all **Kluane #1**; Discrete AR(1) MC (`6.40%` vs `33.38%`) & GEV (`1.51%` vs `31.24%`) flip to **Cassiar #1** | No for valid; Yes for AR(1)/GEV | Only AR(1)/GEV flip | Valid routes in band; discrete polling refuted by Sec. 3 ("at any instant") + 5-min burst variogram (`0.96` to `1.01`) |
| 11 | Boundary / initial condition (Step 2) | Stationary initial draw `X_0 ~ N(mu, s^2)` vs fixed `X_0 = mu`; PDE lower boundary `z_min = -5.5` vs `-6.5` vs `-8.0` | `z_min` change `< 0.001 pp`; `X_0 = mu`: Kluane `60.78%`, Cassiar `44.67%` (`0.52 pp` below band), **Kluane #1** (`1.520` vs `1.163`) | No (`z_min`); Cassiar only (`X_0=mu`) | No | Pinned: Standard Sec. 3 specifies stationary dynamics (invariant initial law `N(mu, s^2)`) |
| 12 | Estimator family (Step 3 debiasers) | Iterative floored BBP vs hard-thresholded BBP, `ddof=0` BBP, un-demeaned BBP, 10%-trimmed BBP, BGN Stieltjes, DGJ median-MP, Frobenius U-stat (pooled & per-ep), 4-fold & 2-fold cross-cov U-stat (pooled & per-ep) | Atlin `3.04` to `3.68`; Kluane `3.02` to `3.09`; Liard `3.17` to `3.20`; Nahanni `3.08` to `3.14`; Cassiar `3.01` to `3.13`; all **Kluane #1** | No (all 12 debiasers in band) | No | Valid routes admitted by Step 3 bands |
| 13 | Strongest biased rivals (Step 3) | Sample PCA/PPCA excess, HeteroPCA (no `c`-debiasing), 5-fold CV-PCA, Ledoit-Wolf shrinkage, pooled-across-episodes PCA | PCA/HeteroPCA: Atlin `7.41`/`7.42` vs Kluane `4.27`/`4.28` (flips to **Atlin #1**); CV-PCA/LW: Kluane `1.91`/`0.37` (with W1+W2 flips to **Cassiar #1**); Pooled-ep: `E_coh -> 0` | Yes (all 5 sites) | Yes (PCA/HeteroPCA) | Ruled out by half-episode subsampling drift (`55.6%`), RMT eigenvector de-alignment, shrinkage bias, and orthogonal per-episode vectors (`mean |v1_i . v1_j| = 0.073`) |
| 14 | Fitted form & rank ceiling (Step 3) | Rank-1 vs Rank-2 spike check (`lam_2` vs MP upper edge across all 140 episodes) | `max(lam_2 / MP_edge) = 1.014` across all 140 episodes (`0` episodes exceed `1.05 * MP_edge`); rank-2 coherent energy = `0` | No | No | Data strictly confirm rank-1 common-mode signal |
| 15 | Weights & aggregation | Microgravity porosity ratio scaling (`V_c * por_grav / void_bh`); Step 3 episode median vs mean; pooled-then-sqrt vs per-episode-sqrt U-stat | Microgravity-scaled `V_c`: Kluane `4.96%`, Liard `4.28%`, Nahanni `4.93%`, Cassiar `4.32%`, Atlin `4.33%`; Step 3 episode median: Kluane `3.10`, Atlin `3.32`, Liard `3.23`, Nahanni `3.07`, Cassiar `2.99`; U-stat pooled vs per-ep: Atlin `3.48` vs `3.20`; all **Kluane #1** | No (all 5 in band) | No | All weighting variants stay inside bands and preserve **Kluane #1** |
| 16 | Boundary & censoring cases | `ell >= 4.0` vs `ell > 4.0` (`0` exact hits); 5 Atlin near-MP-edge episodes (`floor` vs `hard=0` vs `sqrt(c)`) | `ell >= 4.0` identical to `ell > 4.0`; Atlin near-edge: `floor = 3.37`, `hard = 3.04`, both inside `[3.00, 3.76]`, both **Kluane #1** | No | No | Boundary choices fully absorbed by stated bands |
| 17 | Rounding, order of operations & every constant | Unrounded `R_i` (`1.5247` vs `1.1857`) vs 2-decimal rounded `R_i` (`1.5241` vs `1.1844`); log-index / geometric mean; every statutory constant (`4.0`, `0.3048`, `90`, `6.894757`, `P_crit`, `120`, `0.001`, `4.0/50.0/3.0`) verified in shipped files | Rounded `R_i` shifts margin by `+0.0007`; monotonic log/geom transform preserves exact ranking `#1` to `#5`; zero ungrounded statutory constants | No | No | Exact match across rounding orders; every statutory constant verbatim in shipped pack |
| 18 | Synchronized valid-method triples | Full Cartesian product `12 x 12 x 11 = 1,584` core valid triples (and `1,331` cube including `CN_JOINT`) | **0 / 1,584 flips** (`min margin = +0.1747`); **0 / 1,331 flips** (`min margin = +0.1567`); **Kluane Crossing #1** on 100% of triples | No | No (`0` flips) | Globally robust across every synchronized valid-method combination |

---

## Gates A to E Assessment
- **Gate A (Correctness)**: PASS. All 15 deciding single-step figures, all 5 Combine indices, all diagnostic checks, all valid routes, and both wrong approaches reproduce from `inputs/` honoring every file's exact grain.
- **Gate B (Every Decisive Fact & Vocabulary Present)**: PASS. All thresholds, conversions, clock rules, QA exclusions, administrative exclusions, index baselines, and action vocabulary are verbatim in `inputs/`.
- **Gate C (Uniquely Forced)**: PASS. Every defensible estimator across all three steps lands inside all 15 stated bands and produces **0 / 1,584** call flips; all rival methods that flip the call are pinned by quoted statutory clauses and computed data diagnostics.
- **Gate D (Analytical Hardness, Not Semantics)**: PASS. Difficulty rests strictly on three genuine quantitative traps (stereological unfolding, continuous-time rough-diffusion first-passage, finite-aspect-ratio spectral debiasing) with zero interpretive ambiguity.
- **Gate E (Unambiguous Prompt, Method Silent)**: PASS. The 3-sentence prompt states the exact decision, single-rig cap, and deliverables without leaking any method or file name.

---

## Fix
- **Where**: `none`
- **Exact change**: None required. Verdict is `DETERMINISTIC` and Disposition is `APPROVE` (with the non-blocking Part B Step 7 margin-vs-spread note logged under `improve` above).
