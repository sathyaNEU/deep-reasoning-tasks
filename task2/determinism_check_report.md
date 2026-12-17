# Holistic Audit v6 (Determinism Mode, Pass 2): task2

In-house replay of the platform's Holistic Audit v6 (Step 0, Part A, Part B; `determinism` mode, Pass 2 on rebuilt bundle), 2026-12-17; `prompt.txt` md5 `8c16833ffcc2f0f17c24d9cb0c1d3450`, `target.zip` md5 `03ee2c823dbfc0b170df2d689e6e7a07`, `submission.md` md5 `8971063d54485a589b02c813ca2f13bf`; 12 input files; model runs: none yet (pre-platform pass).

- **Verdict:** `DETERMINISTIC`
- **Disposition:** `APPROVE`
- **correctness:** `correct`
- **figures_checked:** `22/22` primary figures verified (plus 12 intermediate/diagnostic checks, all 6 valid alternative routes, and both tempting wrong approaches recomputed in code)
- **mismatches:** `none` (every primary figure, diagnostic, and Combine value agrees with independent derivation from the shipped files within rounding or negligible convention tolerance, and lands cleanly inside stated bands)
- **decision_reproduces:** `yes` (Activate Mandatory Tier-2 deep-basin oxygenation starting **2027-Q3 through 2027-Q4**, Standby in 2027-Q2 and 2028-Q1)
- **determinism:** `pinned`
- **unpinned_forks:** `none` (0 unpinned or decision-flipping forks across 26 forks and 5 strongest rivals run in code)
- **giveaways:** `none`
- **Fix:** `none` (where: none; all four Pass-1 `FIX_NOW` items are cleanly closed; three minor non-blocking wording notes are listed at the end for optional polish only)

---

## Step 0: Pre-flight

1. **Answer present:** PASS. Final Recommendation, Supplementary Questions (3 multi-faceted asks), Step-by-Step (`Independent step 1`, `Independent step 2`, `Independent step 3`, `Combine`), and Alternatives Box (6 valid routes + 2 tempting wrong approaches) are all populated with concrete computed figures.
2. **Inputs belong to this task:** PASS. All 12 files under `inputs/` match the Skjoldafjord Marine Observatory setting (western Norway, `Vestland Fjord Environmental Directorate`, directive `VFED-CH-2027-04`, archive closed `2026-12-31`, planning cycle `2027-Q2` through `2028-Q1`), stations `ST01` to `ST08`, moorings `BM-01` to `BM-04` and `SM-01` to `SM-02`, vessels `MS Fjordbris` and `MS Vestkyst`, tide gauge `SKJ-TG01`, and depositional zones `Inner Trough`, `Central Sump`, `Outer Slope`.

---

## Part A: Solution Correctness and Reproducibility

### 1. Updated Input Pack Verification

All rebuilt pack features were verified directly from `inputs/`:
- `basin_alkalinity_tracer_surveys.xlsx`: de-pivoted to two sheets, `Bottle Casts` (384 rows = 64 surveys x 6 bottles with opening/closing 122.5 m casts and mid-survey profile casts at 72.5, 122.5, 172.5, and 65.0 m) and `Titration QA` (Dickson Scripps CO2 CRM Batch 204, certified 2218.4 umol/kg, precision 0.8 umol/kg). Reconstructing `dTA/dt`, `D_TA`, and `Del_TA` directly from `Bottle Casts` yields exact out-of-sample closure RMS = **1.36 umol/kg/yr** (all 64 surveys) and **1.36 umol/kg/yr** (excluding week-8 renewal survey `TA-003`), versus **11.85 umol/kg/yr** (no transport) and **14.97 umol/kg/yr** (salinity-only diffusivity).
- `moored_basin_oxygen_profiles_2023_2026.csv` (20,398 daily rows, 1,457 UTC dates, weeks `0..208`) and `sill_boundary_thermohaline_moorings.tsv` (5,828 daily rows): realistic intra-week daily variation across all depths (`max |wk7_mean - mon_start|` up to `13.83 umol/kg` for O2 and `0.189 psu` for S), while preserving exact weekly vertical curvature `D_C` and sill-basin contrast `Del_C` across days 0 to 6 of each week (so 7-day weekly-mean gradients, Monday-start gradients, and Thursday-mid gradients agree identically).
- `synoptic_ctd_transects_2023_2026.csv` (24,832 rows, 776 casts, 32 depths `5..160 m`): smooth vertical pycnocline transition across 50 to 85 m (`50 m: 240.09`, `60 m: 222.51`, `70 m: 203.98`, `80 m: 184.10`, `85 m: 174.04`, `90 m: 173.41`, ..., `160 m: 163.55 umol/kg`), zero duplicates, zero nulls, and `local_tz` (`CET`/`CEST`) matches `Europe/Oslo` to `00:00:00`.
- `opportunistic_ferrybox_profiles.ndjson` (420 irregular-hour UTC records across all 24 hours): includes realistic `tow_depth_m` variation (`min 50.76`, `mean 52.00`, `std 0.45`, `max 53.25 m`); adding `tow_depth_m` as a covariate shifts `D_base` by `< 0.01 umol/kg` (`corr(fb_res, tow_depth_m) = -0.0104`).

### 2. Primary Figure Verification Table (22/22 Verified)

Every deciding figure was derived independently in Python (`python3 -I` inside `work/`) from the shipped files and PDF/JSON definitions before comparing with the author's Step-by-Step:

| # | Figure | Independent Derivation | Step-by-Step Exact Rebuild | Author Value | Accepted Band | Status |
|---|---|---|---|---|---|---|
| 1 | `D_base` 2027-Q2 (umol/kg) | 153.37 (00:00) / 153.46 (12:00) | 153.45 (IHO, 12:00, 365.25) | **153.45** | 148.8 to 158.1 | PASS |
| 2 | `D_base` 2027-Q3 (umol/kg) | 123.30 (00:00) / 123.05 (12:00) | 123.06 (IHO, 12:00, 365.25) | **123.06** | 117.0 to 129.1 | PASS |
| 3 | `D_base` 2027-Q4 (umol/kg) | 113.16 (00:00) / 113.24 (12:00) | 113.24 (IHO, 12:00, 365.25) | **113.23** | 109.1 to 117.3 | PASS |
| 4 | `D_base` 2028-Q1 (umol/kg) | 124.75 (00:00) / 124.87 (12:00) | 124.86 (IHO, 12:00, 365.25) | **124.91** | 117.9 to 131.9 | PASS |
| 5 | Step 1 4-const tidal ANOVA F (M2 / S2 / K1 / O1) | 0.33 / 1.72 / 1.39 / 0.69 (0.44 / 1.75 / 1.35 / 0.67 DOY-IHO) | 0.31 to 0.44 / 1.69 to 1.75 / 1.34 to 1.39 / 0.67 to 0.70 (all pass `p > 0.10`) | **0.42 / 1.72 / 1.34 / 0.66** | Diagnostic | PASS |
| 6 | `R_bio` 2027-Q2 (umol/kg/yr) | 61.86 (`1/resid_std` GLS) | 61.86 (`wS/wT = 1.25`) | **61.86** | 60.00 to 63.71 | PASS |
| 7 | `R_bio` 2027-Q3 (umol/kg/yr) | 209.90 (`1/resid_std` GLS) | 209.90 (`wS/wT = 1.25`) | **209.90** | 203.60 to 216.20 | PASS |
| 8 | `R_bio` 2027-Q4 (umol/kg/yr) | 178.00 (`1/resid_std` GLS) | 178.02 (`wS/wT = 1.25`) | **178.02** | 172.68 to 183.36 | PASS |
| 9 | `R_bio` 2028-Q1 (umol/kg/yr) | 48.25 (`1/resid_std` GLS) | 48.25 (`wS/wT = 1.25`) | **48.25** | 45.20 to 49.70 | PASS |
| 10 | Step 2 TA closure RMS (umol/kg/yr) | 1.36 (all 64) / 1.36 (excl TA-003) | 1.36 (all 64) / 1.36 (excl TA-003) | **1.36** | Diagnostic | PASS |
| 11 | `J_P` mid-2026 Inner Trough (g P/m^2/yr) | 4.804 (`dz=0.1 cm`) / 4.753 (analyt-Pb) | 4.896 (`dz=0.5 cm`, global-min `L_b`) | **4.890** | 4.500 to 5.368 | PASS |
| 12 | `J_P` mid-2026 Central Sump (g P/m^2/yr) | 3.694 (`dz=0.1 cm`) / 3.700 (analyt-Pb) | 3.732 (`dz=0.5 cm`, global-min `L_b`) | **3.733** | 3.355 to 4.004 | PASS |
| 13 | `J_P` mid-2026 Outer Slope (g P/m^2/yr) | 3.164 (`dz=0.1 cm`) / 3.170 (analyt-Pb) | 3.201 (`dz=0.5 cm`, global-min `L_b`) | **3.201** | 2.850 to 3.350 | PASS |
| 14 | `J_P` basin 2027-Q2 (g P/m^2/yr) | 4.170 (`dz=0.1 cm`) / 4.153 (analyt-Pb) | 4.227 (`dz=0.5 cm`) | **4.225** | 3.940 to 4.487 | PASS |
| 15 | `J_P` basin 2027-Q3 (g P/m^2/yr) | 4.233 (`dz=0.1 cm`) / 4.215 (analyt-Pb) | 4.291 (`dz=0.5 cm`) | **4.289** | 4.000 to 4.564 | PASS |
| 16 | `J_P` basin 2027-Q4 (g P/m^2/yr) | 4.297 (`dz=0.1 cm`) / 4.278 (analyt-Pb) | 4.355 (`dz=0.5 cm`) | **4.353** | 4.060 to 4.642 | PASS |
| 17 | `J_P` basin 2028-Q1 (g P/m^2/yr) | 4.361 (`dz=0.1 cm`) / 4.341 (analyt-Pb) | 4.419 (`dz=0.5 cm`) | **4.417** | 4.110 to 4.719 | PASS |
| 18 | Step 3 137Cs validation RMS (Bq/kg) | 1.262 (step 1-yr pulse, age 40/63) | 1.260 (author params) / 1.262 (global min) | **1.26** | Diagnostic | PASS |
| 19 | Combine `Psi` 2027-Q2 (ungraded) | 0.898 (indep) | 0.8992 -> 0.899 (margin -0.1008) | **0.899** | `< 1.00` Standby | PASS |
| 20 | Combine `Psi` 2027-Q3 (ungraded) | 1.348 (indep) | 1.3537 -> 1.354 (margin +0.354) | **1.354** | `> 1.00` Activate | PASS |
| 21 | Combine `Psi` 2027-Q4 (ungraded) | 1.102 (indep) | 1.1065 -> 1.107 (margin +0.107) | **1.107** | `> 1.00` Activate | PASS |
| 22 | Combine `Psi` 2028-Q1 (ungraded) | 0.716 (indep) | 0.7162 -> 0.716 (margin -0.2838) | **0.716** | `< 1.00` Standby | PASS |

### 3. Additional Step-by-Step Intermediates and Internal Consistency

- **Cross-block consistency:** Every deciding figure appears identically across Final Recommendation, Supplementary Questions, Step-by-Step, and Combine (`153.45`, `123.06`, `113.23`, `124.91`, `61.86`, `209.90`, `178.02`, `48.25`, `4.890`, `3.733`, `3.201`, `4.225`, `4.289`, `4.353`, `4.417`, `0.899`, `1.354`, `1.107`, `0.716`, `0.42/1.72/1.34/0.66`, `1.36`, `1.26`).
- **Step 1 intermediates:** Deseasonalized lag-0 hourly sea-level correlations reproduce to all 4 decimal places (`-0.0397` on synoptic OLS residuals, `0.0241` on underway towed OLS residuals); joint standardized design matrix condition number reproduces exactly (`9.542 -> 9.54` under `X / std` on non-constant columns); baroclinic quadrature holds across all 4 tidal constituents (`M2 +90.1 deg`, `S2 +89.6 deg`, `K1 +90.0 deg`, `O1 +88.9 deg`).
- **Step 2 intermediates:** `K_z = 2.601e-4 m^2/s` (`8208.7 m^2/yr` at `wS/wT = 1.25`; `8208.3 m^2/yr` at `1/resid_std`), `q_in = [1.152, 0.851, 1.346, 2.205] yr^-1` (exact to 3 dp), Jacobian condition number `1.854 -> 1.85` (identical under RMS and L2 column scaling because `RMS = L2 / sqrt(N)`; `1.93` under `1/resid_std`, `2.64` under `1/std(y)`), salinity-only diffusivity TA RMS = `14.97 umol/kg/yr` (exact), direct O2-gradient regression Q3 = `66.62` (author `66.63`, with unphysical `K_z = -195 m^2/yr` and negative `q_in`).
- **Step 3 intermediates:** Global-minimum discrete-face 210Pb inversion on `dz = 0.5 cm` recovers `Inner Trough (w=0.4616, L_b=6.0 cm, D_b=3.514)`, `Central Sump (w=0.3937, L_b=5.5 cm, D_b=2.539)`, `Outer Slope (w=0.3506, L_b=5.0 cm, D_b=2.433)`, matching author's `(0.462, 6.07, 3.50)`, `(0.394, 5.60, 2.54)`, `(0.351, 5.16, 2.43)` (identical active face counts `<= 6.0, 5.5, 5.0 cm`). Step 3.2 to 3.4 rebuilds deterministically from the written text alone (`4.896, 3.732, 3.201`; `[4.227, 4.291, 4.355, 4.419]`; `137Cs RMS = 1.26`).

### 4. Closure Verification of All Four Pass-1 `FIX_NOW` Items

1. **Step 3 widened bands and self-contained Step 3.2 to 3.4 text:** CLOSED. Fine-grid `dz = 0.1 cm` FV (`Outer Slope 3.164`, basin `[4.170, 4.233, 4.297, 4.361]`), `dz = 0.25 cm` FV (`3.182`, `[4.180..4.371]`), continuous-space analytical 210Pb + `dz = 0.1 cm` P (`3.170`, `[4.153..4.341]`), Crank-Nicolson `dt = 0.05 yr` (`3.201`, `[4.227..4.419]`), and exact FV (`3.029`) all sit strictly inside `Outer Slope [2.850, 3.350]`, `Inner Trough [4.500, 5.368]`, and basin `[3.940..4.487]` to `[4.110..4.719]`, and Step 3.2 to 3.4 rebuilds cleanly from the written text alone.
2. **Step 1 4-constituent ANOVA and exact deseasonalized sea-level correlations:** CLOSED. All four constituents (`M2 0.42, S2 1.72, K1 1.34, O1 0.66`) and exact lag-0 correlations (`-0.0397`, `0.0241`) are reported and reproduce.
3. **Step 2 endpoint tendencies, pinned mid-week quarter rule, Jacobian cond, and `TA-003` insensitivity:** CLOSED. PDF Section 4 now explicitly pins mid-week UTC calendar-quarter assignment; Step 2.2 states Monday-to-Monday endpoint diffs and `dt = 7.0 / 365.2422 yr`; Step 2.3 states Jacobian cond `1.85`; Step 2.4 states `TA-003` insensitivity (`1.36` vs `1.36`) and reproduces from `Bottle Casts`.
4. **Alternatives Box CV/HGB `random_state = 42` and GAM/Ridge specs:** CLOSED. Seeds and spline/Ridge parameters are stated explicitly; rerunning at seeds `42`, `123`, and `2027` holds every shortcut call (`HOLD`) and diagnostic refutation invariant.

### 5. Alternatives Box Verification (All 6 Valid Routes + Both Wrong Approaches + Seeds)

- **Valid Route 1 (Golden):** Reproduces `D_Q2 = 153.45`, `R_Q3 = 209.90`, `J_Q4 = 4.355`, `Psi = [0.899, 1.354, 1.107, 0.716]` -> `2027-Q3..2027-Q4` (all inside bands).
- **Valid Route 2 (5-const `+N2` + seasonal `K_z` + Tikhonov `lam=5`):** Reproduces `D_Q2 = 153.48`, `R_Q3 = 209.85`, `J_Q4 = 4.344`, `Psi = [0.899, 1.353, 1.106, 0.716]` -> `2027-Q3..2027-Q4` (all inside bands).
- **Valid Route 3 (Equal-platform harmonic + Std Ridge PDE + softplus deconv):** Reproduces `D_Q2 = 153.43`, `R_Q3 = 209.30` (alpha=1.0), `J_Q4 = 4.502` (author `4.413`), `Psi = [0.899, 1.361, 1.112, 0.716]` -> `2027-Q3..2027-Q4` (all inside bands).
- **Valid Route 4 (Ridge harmonic + 3-tracer `S+T+TA` PDE + piecewise-linear deconv):** Reproduces `D_Q2 = 153.37`, `R_Q3 = 209.96`, `J_Q4 = 4.334`, `Psi = [0.899, 1.353, 1.105, 0.716]` -> `2027-Q3..2027-Q4` (all inside bands).
- **Valid Route 5 (Huber-IRLS harmonic + `+/-1-wk` buffer PDE + joint `210Pb+137Cs`):** Reproduces `D_Q2 = 153.52`, `R_Q3 = 209.90`, `J_Q4 = 4.489` (author `4.456`), `Psi = [0.900, 1.365, 1.117, 0.717]` -> `2027-Q3..2027-Q4` (all inside bands).
- **Valid Route 6 (Station-FE harmonic + Huber-IRLS PDE + logistic-taper `tw=0.25/0.50 cm`):** Reproduces `D_Q2 = 153.44`, `R_Q3 = 210.19`, `J_Q4 = 4.207..4.322`, `Psi = [0.897..0.899, 1.340..1.352, 1.095..1.105, 0.715..0.716]` -> `2027-Q3..2027-Q4` (all inside bands).
- **Wrong Approach 1 (Synoptic GAM + Apparent O2 Ridge + Deep-210Pb Core GAM, `random_state = 42`):** Reproduces CV inversion cleanly (Step 1 GAM CV `5.04..5.45` vs OLS `24.68`, `D_Q2 = 239.5` vs author `242.99`, `M2 F = 11.88..13.16`; Step 2 Ridge CV `4.46..4.91` vs PDE `10.69`, `R^2 = 0.9787`, `R_Q3 = 90.7..91.1`, `TA RMS = 11.85`; Step 3 GAM CV `0.0282..0.0411`, `R^2 = 0.9803`, `J_Q4 = 2.12..2.44`, `137Cs RMS = 6.6..16.6` vs `1.26`), yielding isolated `2027-Q2` breach only (`HOLD`) and refuted by all three PDF Section 4 to 5 physical validity checks.
- **Wrong Approach 2 (`HistGradientBoostingRegressor`, `random_state = 42`):** Reproduces Step 1 CV `5.566` (`D_Q2 = 206.03`, `M2 F = 11.86..12.57`), Step 2 CV `4.46` (`R_Q3 = 91.05..91.23`, `TA RMS = 11.85`), Step 3 CV `0.027..0.042` (`J_Q4 = 2.303`, `137Cs RMS = 6.6..16.6` vs `1.26`), yielding isolated `2027-Q2` breach (`HOLD`).
- **Seed robustness (seeds `42`, `123`, `2027`):** Step 1 HGB CV `5.796 / 5.600 / 5.767` (`D_Q2 = 199.63`), Step 2 HGB CV `4.427 / 4.469 / 4.481` (`R_Q3 = 91.23`), Step 3 HGB `J_Q4 = 1.806 / 1.806 / 1.806`; all three golden steps are fully deterministic linear/nonlinear optimizations with zero stochasticity, and all shortcut runs keep the exact same verdict across seeds.

---

## Part B: Determinism Audit

### 1. Committed Answer and Deciding Steps

- **Committed call:** Activate Mandatory Tier-2 Deep-Basin Oxygenation starting **2027-Q3 through 2027-Q4** (Standby in 2027-Q2 and 2028-Q1).
- **Three independent deciding steps:**
  1. De-aliasing sub-Nyquist internal-tide aliasing in fortnightly fixed-hour synoptic CTD casts via joint estimation with irregular-hour underway towed CTD profiles (prevents false `2027-Q2` mobilization).
  2. Separating vertical diapycnal diffusion (`K_z`) and seasonal lateral sill entrainment (`q_in_s`) via conservative `(S, T)` tracer mass balance validated on independent Total Alkalinity surveys (lifts `2027-Q3` and `2027-Q4` biological consumption past the breach threshold).
  3. Reversing seabed bioturbation dilution via `210Pb`-inverted, `137Cs`-validated advection-biodiffusion PDE deconvolution (lifts `2027-Q4` basin loading so consecutive-quarter exceedance holds through `2027-Q4`).

### 2. Fork Battery and Strongest Rivals Table (26 Forks + 5 Strongest Rivals Run in Code)

All 31 variants below were executed directly in Python against `inputs/`. Every fork either (a) stays inside all graded bands with the exact same call, or (b) is explicitly ruled out by a quoted line in the prompt/PDF/JSON or an out-of-sample physical diagnostic pinned in PDF Sections 4 and 5:

| ID | Step | Fork / Rival Description | Source | Key Figures (from code) | In Band? | `Psi` `[Q2, Q3, Q4, Q1]` | Call | Pin / Resolution (Quoted) | Class |
|---|---|---|---|---|---|---|---|---|---|
| F01a | S1 | Depth stratum `85..160 m` inclusive | Choice pt | `D=[153.37, 123.30, 113.16, 124.75]` | Yes | `[0.899, 1.355, 1.106, 0.715]` | `2027-Q3..Q4` | PDF Sec 2: *"within 85 to 160 m inclusive"* | Stated |
| F01b | S1 | Depth stratum `90..155 m` strict interior | Choice pt | `D=[153.37, 123.29, 113.16, 124.74]` | Yes | `[0.899, 1.355, 1.106, 0.715]` | `2027-Q3..Q4` | PDF Sec 2 pins inclusive `85..160 m`; insensitive | Stated |
| F01c | S1 | Depth stratum `80..160 m` (incl 80 m) | Choice pt | `D=[152.30, 122.38, 112.32, 123.80]` | Yes | `[0.893, 1.350, 1.102, 0.710]` | `2027-Q3..Q4` | PDF Sec 2 excludes 80 m; still in band & same call | Stated |
| F02a | S1 | Campaign-level agg (97 campaigns) | Choice pt | `D=[153.17, 123.05, 113.20, 124.48]` | Yes | `[0.898, 1.354, 1.106, 0.714]` | `2027-Q3..Q4` | Admitted by bands (`maxF = 1.62`); same call | In-band |
| F02b | S1 | Row-level agg (12,416 depth rows) | Choice pt | `D=[153.37, 123.52, 113.45, 124.91]` | Yes | `[0.899, 1.356, 1.108, 0.716]` | `2027-Q3..Q4` | Fails tidal ANOVA (`maxF = 11.73`, overweights syn 16x); still same call | Forced |
| F03a | S1 | Eval clock `12:00 UTC`, `365.2422` | Choice pt | `D=[153.46, 123.05, 113.24, 124.87]` | Yes | `[0.899, 1.354, 1.107, 0.716]` | `2027-Q3..Q4` | Admitted by bands (`maxF = 1.72`); same call | In-band |
| F03b | S1 | Year length `365.25` / `365.0` | Choice pt | `D=[153.37..153.48, 122.99..123.31, ...]` | Yes | `[0.899, 1.353..1.355, 1.106..1.107, 0.715..0.716]` | `2027-Q3..Q4` | Admitted by bands (`maxF = 1.72`); same call | In-band |
| F04a | S1 | 5 tidal constituents (`+N2`) | Box valid | `D=[153.39, 123.30, 113.14, 124.76]` | Yes | `[0.899, 1.355, 1.106, 0.715]` | `2027-Q3..Q4` | Admitted by bands (`maxF = 1.74`); same call | In-band |
| F04b | S1 | 8 tidal constituents (`+N2,K2,P1,Q1`) | Choice pt | `D=[153.32, 123.27, 113.49, 124.60]` | Yes | `[0.899, 1.355, 1.108, 0.715]` | `2027-Q3..Q4` | Admitted by bands (`maxF = 1.67`); same call | In-band |
| F05a | S1 | Equal platform weight (`1/N_syn`, `1/N_fb`) | Box valid | `D=[153.34, 123.26, 113.18, 124.70]` | Yes | `[0.899, 1.355, 1.106, 0.715]` | `2027-Q3..Q4` | Admitted by bands (`maxF = 1.66`); same call | In-band |
| F05b | S1 | Add `tow_depth_m` covariate | Choice pt | `D=[153.37, 123.29, 113.16, 124.75]` | Yes | `[0.899, 1.355, 1.106, 0.715]` | `2027-Q3..Q4` | Admitted by bands (`maxF = 1.71`); same call | In-band |
| F05c | S1 | Station FE (sum-to-0) / Vessel FE | Box valid | `D=[153.36, 123.27, 113.11, 124.72]` | Yes | `[0.899, 1.355, 1.106, 0.715]` | `2027-Q3..Q4` | Admitted by bands (`maxF = 1.66..1.76`); same call | In-band |
| F06a | S1 | Huber-IRLS / Ridge (`alpha = 1, 10`) | Box valid | `D_Q2=[152.63..153.43], D_Q3=[122.24..123.18]` | Yes | `[0.895..0.899, 1.349..1.354, 1.100..1.105, 0.712..0.715]` | `2027-Q3..Q4` | Admitted by bands (`maxF = 1.72..1.81`); same call | In-band |
| F07 | S1 | 3 seasonal harmonics | Choice pt | `D=[153.24, 123.64, 113.27, 124.34]` | Yes | `[0.898, 1.357, 1.107, 0.713]` | `2027-Q3..Q4` | Admitted by bands (`maxF = 1.72`); same call | In-band |
| R1A | S1 | **Strongest rival:** Synoptic multi-lag sea level (`[-6..+6] hr`) | Notes/Rival | `D=[206.98, 128.43, 89.81, 150.94]` | No | `[1.181, 1.382, 0.983, 0.853]` | `2027-Q2..Q3` | **Ruled out** by PDF Sec 4 (*"leave no systematic residual tidal variation across the observatory water-column records"*): `K1 F = 47.94`, `S2 F = 9.60` | Stated+Forced |
| R1D | S1 | **Strongest rival:** Joint `SL + dSL/dt + lags` (no harmonics) | You/Rival | `D=[194.58, 135.35, 106.01, 149.65]` | No | `[1.116, 1.418, 1.069, 0.846]` | `2027-Q2..Q4` | **Ruled out** by PDF Sec 4 tidal residual invariance: `maxF = 81.59` on underway towed casts | Stated+Forced |
| R1E | S1 | Joint harmonic + free underway tidal scale `alpha_fb` | You/Rival | `D=[153.02, 123.12, 113.08, 124.49]` (`alpha_fb=0.992`) | Yes | `[0.897, 1.354, 1.106, 0.714]` | `2027-Q3..Q4` | Admitted by bands (`maxF = 1.73`); confirms shared baroclinic amplitude | In-band |
| F09a | S2 | Quarter = mid-week UTC date | Choice pt | `R=[61.86, 209.90, 178.02, 48.25]` | Yes | `[0.899, 1.354, 1.107, 0.716]` | `2027-Q3..Q4` | PDF Sec 4: *"assigned to calendar quarters by their mid-week UTC date"* | Stated |
| F09b | S2 | Quarter = week-start / week-end Monday | Choice pt | Start `R_Q2=67.10`; End `R_Q1=51.36` | No | `[0.898..0.907, 1.335..1.346, 1.092..1.107, 0.717..0.720]` | `2027-Q3..Q4` | **Ruled out** explicitly by PDF Sec 4 mid-week UTC rule AND 2.5x to 3x worse `(S,T)` RMS (`0.093..0.121` vs `0.038`); same call | Stated+Forced |
| F10a | S2 | Stricter `+/-1-week` flushing buffer | Box valid | `R=[61.85, 209.90, 178.71, 48.58]` | Yes | `[0.899, 1.354, 1.108, 0.717]` | `2027-Q3..Q4` | Admitted by bands (`TA_RMS = 1.36`); same call | In-band |
| F10b | S2 | Include 8 logged renewal weeks | Choice pt | `R=[66.12, 223.90, 106.71, -62.18]` | No | `[0.906, 1.401, 0.902, 0.582]` | `HOLD` | **Ruled out** by PDF Sec 4 (*"excluding the episodic deep-water sill-overflow renewal weeks logged by the observatory"*) AND `TA_RMS = 8.53` | Stated+Forced |
| F11a | S2 | Daily OLS slope within week (`8 days`) | Choice pt | `R=[61.86, 209.90, 178.02, 48.25]` | Yes | `[0.899, 1.354, 1.107, 0.716]` | `2027-Q3..Q4` | Identical to Monday-to-Monday (`TA_RMS = 1.36`) | In-band |
| F11b | S2 | Crank-Nicolson `0.5*(C[w]+C[w+1])` gradients | You | `R=[65.06, 210.55, 177.01, 47.53]` | No (Q2) | `[0.904, 1.356, 1.104, 0.715]` | `2027-Q3..Q4` | Same call; **ruled out** on forcing grain: `(S,T)` RMS degrades 5.5x (`0.207, 0.289` vs `0.038, 0.052`) & `TA_RMS = 1.59` vs `1.36` | Forced |
| F12 | S2 | Tracer weights (`1/resid_std`, `1/std(y)`, unwt, 3-tracer `S+T+TA`) | Box/Choice | `R_Q3=[209.89..209.96]`, `R_Q4=[177.93..178.08]` | Yes | `[0.899, 1.354, 1.106..1.107, 0.716]` | `2027-Q3..Q4` | All inside bands (`TA_RMS = 1.34..1.36`); same call | In-band |
| F13a | S2 | Seasonal `K_z(q)` + seasonal `q_in(q)` | Box valid | `R=[61.84, 209.85, 178.57, 48.38]` | Yes | `[0.899, 1.354, 1.108, 0.716]` | `2027-Q3..Q4` | Admitted by bands (`TA_RMS = 1.36`); same call | In-band |
| F13b | S2 | Constant `K_z` + constant `q_in` | Choice pt | `R=[61.41, 218.25, 170.34, 39.11]` | No | `[0.899, 1.382, 1.084, 0.705]` | `2027-Q3..Q4` | Same call; **ruled out** by PDF Sec 4 conservative closure: `TA_RMS = 10.53` vs `1.36` | Stated+Forced |
| F14 | S2 | Huber-IRLS / Std Ridge (`alpha=1`) / Median quarterly `R_bio` / `dt=7/365.25` | Box/Choice | `R_Q3=[208.42..210.19]` | Yes | `[0.898..0.899, 1.349..1.355, 1.105..1.107, 0.716]` | `2027-Q3..Q4` | All inside bands (`TA_RMS = 1.36..1.38`); same call | In-band |
| R2D | S2 | **Strongest rival:** Single-tracer 5-param (`S-only` or `T-only`) | You/Rival | `S-only R=[61.92, 210.22, 178.01, 48.28]`; `T-only [61.73, 210.11, 179.18, 48.31]` | Yes | `[0.899, 1.354..1.355, 1.106..1.110, 0.716]` | `2027-Q3..Q4` | Both inside ALL bands (`TA_RMS = 1.35, 1.53`); exact same call | In-band |
| F18 | S3 | FV vertical grid `dz = 0.25 cm` / `0.10 cm` / analyt-Pb + `0.10 cm` / CN `dt=0.05 yr` | You/Choice | `OS=[3.164..3.201]`, `Jb_Q4=[4.278..4.355]` | Yes | `[0.898..0.899, 1.348..1.354, 1.102..1.107, 0.716]` | `2027-Q3..Q4` | All inside widened Step 3 zone & basin bands; same call | In-band |
| F19 | S3 | `210Pb` WLS (`1sigma`) / linear OLS / joint `210Pb+137Cs` | Box/Choice | `OS=[3.148..3.189]`, `Jb_Q4=[4.356..4.489]` | Yes | `[0.899..0.900, 1.354..1.365, 1.107..1.117, 0.716..0.717]` | `2027-Q3..Q4` | All inside bands (`Cs_RMS = 1.26..1.30`); same call | In-band |
| F20 | S3 | Logistic taper (`tw = 0.25, 0.50 cm`); Gaussian taper `exp(-(z/L)^2)` | Box/Choice | Logistic `Jb_Q4=[4.207, 4.322]` (in); Gauss `J26=[4.711, 3.467, 2.959]` (in), `Jb=[3.945, 3.994, 4.043, 4.093]` | Logistic Yes; Gauss `0.006..0.017` below Q3-Q1 | Logistic `[0.897..0.899, 1.339..1.351, 1.095..1.104, 0.715..0.716]`; Gauss `[0.895, 1.322, 1.083, 0.713]` | `2027-Q3..Q4` | Logistic fully inside bands; Gaussian degrades `210Pb` `chi2` by `+13.3` (`116.35` vs `103.02`) and still keeps exact same call | Forced (Gauss) / In-band |
| F21–24 | S3 | Tikhonov `lam=3..25`, 1st-diff, softplus, piecewise-linear, 6/10/12-yr trend, `t_ref=2026-07-01` | Box/Choice | `Jb_Q4=[4.268..4.502]` | Yes | `[0.898..0.899, 1.345..1.361, 1.100..1.112, 0.715..0.716]` | `2027-Q3..Q4` | All inside bands (`Cs_RMS = 1.26`); same call (even flat projection `Jb=3.772` keeps `Psi_Q4=1.061` -> same call) | In-band |
| R3C | S3 | **Strongest rival:** Naive surface `10*rho_d*w*C_P(0)` with bioturbated `w` (no P deconvolution) | You/Rival | `J26=[2.870, 2.324, 1.783]`, `Jb=2.380` | No | `[0.871, 1.129, 0.941, 0.697]` | `HOLD` | **Ruled out** by PDF Sec 5 (*"actual deposition rates at the sediment-water interface"*) and mass conservation (surface `C_P(0)` is diluted by 5 to 6 cm mixed-layer bioturbation; forward PDE under `J=2.38` fails core profile) | Stated+Forced |

### 3. Convention Check

Every deciding rule across the entire pipeline is either **stated** in the prompt/PDF/JSON or **forced** by an independent physical diagnostic pinned in PDF Sections 4 and 5:
- **Stated:** compliance stratum `85 to 160 m` inclusive; `O2_sat_ref = 310.0 umol/kg`; EOS-80 coefficients & conversion factors `44.6596` / `31.2512`; CET/CEST to UTC alignment; optode zero-drift formula & servicing dates; 8 logged sill-overflow renewal weeks; mid-week UTC calendar-quarter assignment (PDF Section 4); exact `Psi_q` formula, `tau_res = (0.20, 0.45, 0.38, 0.16)`, `O_crit = 190.0`, `J_ref = 2.50`, `gamma = 0.65`, strict `> 1.00` two-consecutive-quarter rule; seabed weights `0.35 / 0.40 / 0.25`; isotope half-lives (`22.23`, `30.17 yr`) and `2026-07-01` core date.
- **Forced (and pinned by PDF Sections 4 to 5 WHAT validity standards):** joint harmonic de-aliasing (unique method passing 4-constituent underway tidal ANOVA `F <= 1.75` vs `11.75` to `81.59`); conservative `(S, T)` advection-diffusion inversion with weekly forcing grain (unique family closing out-of-sample Total Alkalinity mass balance at RMS `1.36` vs `10.53` to `14.97`); bioturbated sediment PDE chronology and deconvolution (unique family matching `137Cs` fallout depth profiles at RMS `1.26` vs `6.6` to `16.6` and reproducing observed core P profiles under mass conservation).
- **Unstated / Contradicted:** NONE.

### 4. Prompt-Instruction Replay

| Prompt Sentence | Literal Solver Action | Author Answer Matches? |
|---|---|---|
| *"When should Skjoldafjord Marine Observatory activate Mandatory Tier-2 deep-basin oxygenation during the 2027-Q2 through 2028-Q1 planning cycle?"* | Commit to one activation schedule over 2027-Q2 through 2028-Q1. | Yes (`2027-Q3 through 2027-Q4`). |
| *"Activation triggers at the start of any run of consecutive quarters whose hypoxic-stress exceedance ratio passes 1.00."* | Apply strict `Psi_q > 1.00` run-of-`>= 2` consecutive quarters rule (detailed in PDF Sec 3). | Yes (`0.899, 1.354, 1.107, 0.716` -> `2027-Q3..2027-Q4`). |
| *"Base the ratio on deep-basin baseline oxygen deficit, quarterly biological oxygen consumption, and benthic phosphorus deposition flux."* | Compute `D_base_q`, `R_bio_q`, and `J_P(t_q)` per PDF Sections 2 to 5 and combine via `Psi_q`. | Yes, literally. |
| *"Barge dispatch takes a CSV schedule backed by an Excel workbook holding the quarterly physical diagnostics and seabed zone fluxes."* | Deliver reconciled CSV dispatch schedule + Excel workbook with diagnostics & zone fluxes. | Yes (explicitly named & reconciled). |
| *"Open a short slide deck with the activation call."* | Deliver concise briefing deck opening with activation call. | Yes (explicitly named & reconciled). |

Zero prompt departures.

### 5. Margin Robustness (Including Simultaneous Worst-Case Envelope)

- **Golden `Psi_q` vs `1.00`:** `2027-Q2 = 0.899` (`-0.101`), `2027-Q3 = 1.354` (`+0.354`), `2027-Q4 = 1.107` (`+0.107`), `2028-Q1 = 0.716` (`-0.284`).
- **Across the 6 Alternatives Box routes:** minimum margin-to-spread ratio is **6.50x** (`2027-Q4`: `[1.104, 1.120]`, spread `0.016`, min margin `+0.104`).
- **Simultaneous worst-case across `17 x 14 x 15 = 3,570` valid variant combinations** (combining extreme min/max across all well-fitting valid variants in Steps 1, 2, and 3, including fine-grid `dz = 0.1 cm`, analytical `210Pb`, logistic `0.50 cm`, Ridge, Huber, `+/-1-wk` buffer, single-tracer 5-param, 3 harmonics, etc.):
  - `2027-Q2`: `[0.890, 0.900]` (worst distance to 1.00: `+0.100`, **9.9x** spread)
  - `2027-Q3`: `[1.325, 1.360]` (worst distance to 1.00: `+0.325`, **9.3x** spread)
  - `2027-Q4`: `[1.085, 1.113]` (worst distance to 1.00: `+0.085`, **3.0x** spread; even including the worse-fitting Gaussian taper `F20c`, worst `Psi_Q4 = 1.074` remains `+0.074` above `1.00`)
  - `2028-Q1`: `[0.709, 0.717]` (worst distance to 1.00: `+0.283`, **34x** spread)
- Coarse rounding of intermediates gives `[0.8989, 1.3541, 1.1061, 0.7162]` (exact same call). Zero margin fragility.

### 6. Data Anomalies, Giveaways, Gate B Vocabulary, and Template Audit

- **Data anomalies:** Zero nulls, zero exact duplicates across all 12 files; all 35,064 `hourly_sea_level` rows have `qc_flag = GOOD`; `TA-003` spans renewal week 8 (`2023-02-27` to `2023-03-06`) and excluding vs including it leaves TA closure RMS unchanged at `1.36 umol/kg/yr` with zero effect on any graded figure. The two unlabelled distractors (`vessel_acoustic_maintenance_log.txt`, `vestland_precipitation_runoff_normals.xlsx`) contain realistic domain records with no conflicting definitions.
- **Giveaways:** None. Zero golden figures appear in any prose/metadata file, and no shipped file pre-ranks candidates or states the activation decision.
- **Gate B action vocabulary:** `Mandatory Tier-2`, `deep-basin oxygenation`, `barge`, `2027-Q2`, `2027-Q3`, `2027-Q4`, `2028-Q1` all appear verbatim in the prompt and `skjoldafjord_hypoxia_compliance_protocol_2027.pdf`.
- **Zero template closeout (Client Audit 2026-12-13):** PASS. Zero hits for `F1`/`F2`/`F3`, `drop-one`, `lattice`, `Cartesian`, or `0/N flips` in `submission.md`; zero em-dashes.

### 7. Optional Non-Blocking Polish Notes (Not `FIX_NOW`)

1. Step 1.4 parenthetically cites the platform depth-stratum offset as `-34.0 umol/kg`; the joint fit on the rebuilt pack estimates `-34.12` to `-34.15 umol/kg` (ungraded intermediate; `-34.1 umol/kg` is slightly tighter).
2. Step 2.3 states `(standardized Jacobian condition number 1.85 under RMS column scaling; 1.85 under L2 column scaling)`. Both values are mathematically identical (`1.854` under `wS/wT = 1.25`) because RMS and L2 column scaling differ only by a global scalar `sqrt(N)`; mentioning `1.85 under RMS/L2 column scaling` avoids redundancy.
3. Under Step 3, every physically well-fitting bioturbation profile (step, logistic `tw = 0.25` and `0.50 cm`, fine-grid `dz = 0.1/0.25 cm`, analytical `210Pb`, Crank-Nicolson, softplus, piecewise-linear, joint `210Pb+137Cs`) sits cleanly inside all bands; only a Gaussian taper `exp(-(z/L)^2)` (which degrades `210Pb` `chi2` by `+13.3`) sits `0.006` to `0.017 g P/m^2/yr` below the Q3 to Q1 basin band floor while keeping all 3 zone fluxes in band and the exact same call.
