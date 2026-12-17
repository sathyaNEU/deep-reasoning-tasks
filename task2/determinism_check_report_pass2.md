# Holistic Audit v6 Determinism Report (Pass 2): task2

- **Verdict:** DETERMINISTIC
- **Disposition:** APPROVE (all 12 deciding figures, governing Tier 2 call, ungraded composite Omega, Step-by-Step diagnostics, 6 valid routes, and both tempting wrong approaches reproduce from the shipped archive; zero unpinned forks across a 28-row code-verified fork battery; Gates A through E and Hygiene pass; no prompt, input-pack, or answer-block changes required).
- **Workspace:** `/tmp/holistic-task2-determinism-ncjwa9_c` (mode: `determinism`, 11 input files)
- **Manifest MD5s:**
  - `prompt.txt`: `5dd3dd0bb196139dc0a0e1094a4d2b92`
  - `target.zip`: `445fc46a71be6541a64a1e10bf104d58`
  - `submission.md`: `a44499aa51e2d5a6ce95b46f2e6f9445`

## Audit Summary Lines

- **correctness:** passed
- **figures_checked:** 13 primary items (12 deciding barrier/sector compliance metrics + governing operating disposition), plus ungraded composite Omega (`1.575`), Step-by-Step archive-closure diagnostics, 6 Alternatives Box valid routes, and 2 tempting wrong approaches (including both free-porosity and fixed-0.32 1-domain equilibrium ADE, direct control-plane, FLUXNET u*-filtering, and HistGBT ML workflows)
- **mismatches:** 0
- **decision_reproduces:** yes (`Tier 2: Hold at Phase-1 Injection Cap with Full Three-Barrier Remediation`)
- **determinism:** pinned
- **unpinned_forks:** none (0 unpinned forks; every defensible variant across Barriers 1, 2, and 3 lands inside its stated band and holds Tier 2; every answer-changing or out-of-band rival is refuted by quoted Directive SMA-MAG-2027-09 rules or shipped-archive closure checks)
- **giveaways:** none

---

## Step 0: Pre-flight

1. **Answer present:** PASS. `Final Recommendation`, `Supplementary Questions`, `Step-by-Step Solution`, and `Alternative Answers / Paths` are all present with concrete computed numerical values and explicit statutory disposition. Zero internal generator template boilerplate (no `F1/F2/F3` checklists, drop-one lattices, Cartesian method grids, or `0/N flips` text).
2. **Inputs belong to this task:** PASS. All 11 shipped files under `inputs/target/` match Pampa Austral Deep Saline CO2 Storage Complex (Magallanes Basin, Chile), Directive SMA-MAG-2027-09 (compliance window 2027-2028, archive closed 31 December 2026 UTC), sectors North Dome / Central Crest / South Flank, boreholes BH-N01 to BH-S04, weather station MAG-MET-04, monitoring wells MW-01 to MW-12 and upgradient background wells BG-01 to BG-02, eddy-covariance towers EC-North / EC-Central / EC-South / EC-Ref, plus two non-containment operational records (`compressor_acoustic_telemetry_log.txt`, `patagonian_grazing_permit_schedule.xlsx`) explicitly excluded by Directive Section 1.

---

## Part A: Solution Correctness (First-Principles Derivation vs Author)

Every deciding figure was derived independently in Python (`python3 -I`, `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1`) from `inputs/target/` and the definitions in `pampa_austral_storage_integrity_protocol_2027.pdf` before comparing against the author's written blocks.

### A.1-A.5 Deciding Figures & Completeness

| # | Deciding Item | Author Value | Author Band | Independent First-Principles Value | Agreement |
|---|---|---|---|---|---|
| Rec | 2027-2028 Operating Disposition | Tier 2: Hold at Phase-1 Injection Cap with Full Three-Barrier Remediation | Tier 2 (all 3 Amber, 0 Red, Omega in [1.30, 1.85)) | Tier 2: Hold at Phase-1 Injection Cap with Full Three-Barrier Remediation | Agree (exact) |
| 1 | `v_z_North_Dome` (mm/yr) | 75.98 | 69.11 to 82.85 | 76.10 (CN dz=1, 365.25 d/yr); 76.01 (CN dz=2); 75.96 (365.0 d/yr) | Agree (<=0.16%) |
| 2 | `v_z_Central_Crest` (mm/yr) | 62.10 | 54.07 to 70.14 | 62.23 (CN dz=1, 365.25 d/yr); 62.14 (CN dz=2); 62.09 (365.0 d/yr) | Agree (<=0.21%) |
| 3 | `v_z_South_Flank` (mm/yr) | 45.20 | 35.69 to 54.72 | 45.34 (CN dz=1, 365.25 d/yr); 45.24 (CN dz=2); 45.20 (365.0 d/yr) | Agree (<=0.31%) |
| 4 | `v_z_basin` (mm/yr, G1) | 62.04 (Amber) | 53.98 to 70.10 | 62.17 (CN dz=1, 365.25 d/yr); 62.08 (CN dz=2); 62.03 (365.0 d/yr) | Agree (<=0.21%) |
| 5 | `J_brine_2026` (t Cl/yr) | 150.71 | 146.18 to 155.23 | 150.79 (FV CN 36 raw cores w=1); 150.69 (12 core means w=3) | Agree (<=0.05%) |
| 6 | `J_brine_2027` (t Cl/yr, G2) | 168.70 (Amber) | 163.63 to 173.76 | 168.75 (FV CN 36 raw cores w=1); 168.67 (12 core means w=3) | Agree (<=0.03%) |
| 7 | `M_cumul_2021_2026` (t Cl) | 634.4 | 615.4 to 653.4 | 635.4 (FV CN 36 raw cores w=1); 634.4 (12 core means w=3) | Agree (<=0.16%, 0.0% on means) |
| 8 | `C_bulk_2026` (mg/L) | 55.07 | 53.41 to 56.72 | 55.15 (FV CN 36 raw cores w=1); 55.07 (12 core means w=3) | Agree (<=0.15%, 0.0% on means) |
| 9 | `E_geo_EC_North` (t CO2/day) | 8.35 | 7.95 to 8.75 | 8.35 (Kaimal -7/3 wtd); 8.37 (joint); 8.56 (Horst Lorentzian) | Agree (0.00%) |
| 10 | `E_geo_EC_Central` (t CO2/day) | 11.59 | 10.76 to 12.43 | 11.59 (Kaimal -7/3 wtd); 11.61 (joint); 11.87 (Horst Lorentzian) | Agree (0.00%) |
| 11 | `E_geo_EC_South` (t CO2/day) | 7.82 | 7.46 to 8.17 | 7.82 (Kaimal -7/3 wtd); 7.83 (joint); 8.02 (Horst Lorentzian) | Agree (0.00%) |
| 12 | `E_geo_dome` (t CO2/day, G3) | 27.76 (Amber) | 26.17 to 29.35 | 27.76 (Kaimal -7/3 wtd); 27.80 (joint); 28.45 (Horst Lorentzian) | Agree (0.00%) |
| -- | Composite `Omega` (ungraded Combine) | 1.575 | [1.30, 1.85) Tier 2 | 1.5747 -> 1.575 (`(62.04/38)^0.40 * (168.70/110)^0.35 * (27.76/18)^0.25`) | Agree (exact) |

Completeness: 100% (every asked metric and statutory filing quantity has an explicit computed value in the written blocks).

### A.6 Internal Consistency, Diagnostics & Alternatives Box Verification

1. **Cross-block & arithmetic consistency:**
   - All 12 deciding figures, all 12 bands, the governing Tier 2 call, and ungraded `Omega = 1.575` match identically across `Final Recommendation`, `Supplementary Questions` (CSV, workbook, and briefing deck summaries), and `Step-by-Step Solution`.
   - Barrier 1 basin weighted average: `0.30 * 75.98 + 0.45 * 62.10 + 0.25 * 45.20 = 62.039 -> 62.04 mm/yr` (exact).
   - Barrier 3 dome sum: `8.35 + 11.59 + 7.82 = 27.76 t CO2/day` (exact).
   - Composite index: `(62.04/38.0)^0.40 * (168.70/110.0)^0.35 * (27.76/18.0)^0.25 = 1.5747 -> 1.575`, with symmetric headroom `+0.275` above `1.30` and `-0.275` below `1.85` (exact).
   - Band floors: all 12 modeled figures have bands at least `+/-3.0%` (`M_cumul_2021_2026` at `615.4 to 653.4` is `+/-3.0%` around `634.4` rounded to 1 decimal place, `+/-2.995%`; all other bands range from `+/-3.00%` to `+/-21.05%`).
2. **Step-by-Step intermediate & closure diagnostics:**
   - **Step 1:** 24,480 borehole rows, 8 passes x 5 biennial campaigns x 51 TVD depths (`21` to `221` m TVD after `cos(inclination_deg)`), 29,950 daily meteorological rows (1945-01-01 to 2026-12-31, 0 missing days), 2015-2026 50 cm soil probe coupling (`slope = 1.0118`, mean offset `+1.3546 C`, `std = 0.0148 C`), 1945-1950 mean air temperature `5.4812 C`, +2.45 C multi-decadal warming (`2020s 7.954 - 5.481 = +2.47 C`, `2021-2026 7.922 - 5.481 = +2.44 C`). Subsurface 2018-2026 warming closure (20-100 m TVD): computed `RMS = 0.0205 C` (CN dz=2) / `0.0207 C` (CN dz=1) vs `0.1246 C` steady-state (author: `0.0205 C vs 0.1246 C`, exact). Full 5-epoch RMS: computed `0.0137 C` vs `0.0817 C` steady-state (author: `0.0137 C vs 0.0820 C`, agree).
   - **Step 2:** 21,980 chemistry rows (2,198 Cl rows across 157 biweekly surveys), upgradient BG-01/BG-02 mean `42.0000 mg/L`, seasonal Darcy flux mean `15.0000 m/yr` across `30,000 m^2`, 36 bulk cores (`gravimetric_porosity` mean `0.3200`). Dual-domain inversion recovers `theta_m = 0.104-0.105` (`theta_im = 0.215-0.216`), exchange rate `alpha_ex = 0.113-0.114 yr^-1`, dispersion `D_m = 3,644-3,837 m^2/yr`, end-2026 immobile clay storage `364.2-366.2 t Cl` (author: `0.102`, `0.218`, `0.116 yr^-1`, `3653 m^2/yr`, `371.5 t Cl`, consistent within solver discretization). Bulk-core closure across the 12 campaign-distance means: computed `1.42-1.44 mg/L` vs `17.76-17.89 mg/L` (1-domain equilibrium ADE) and `13.14-13.89 mg/L` (retarded `C_m/R` / fixed-ratio linear partitioning) (author: `1.43 vs 17.76 and 13.83 mg/L`; note on all 36 raw core replicates including within-station depth scatter, RMS is `2.94 vs 18.08 mg/L`, same ~6x-12x collapse).
   - **Step 3:** 9,600 half-hourly intervals, 192 cospectral band records across 4 towers x 4 regimes x 12 log-spaced frequencies (`0.006` to `3.2` Hz). Fitted closed-path time constants `tau_c`: computed `EC-North 0.473-0.480 s`, `EC-Central 0.648-0.652 s`, `EC-South 0.817-0.820 s`, `EC-Ref 0.579-0.585 s` (author: `0.475, 0.648, 0.819, 0.583 s`, agree). Cospectral ratio RMS: computed `0.0194 vs 0.5815 flat` (author: `0.0187 vs 0.5810 flat`, agree). Nocturnal wind-speed residual invariance ANOVA F across 6 bins: computed across the 3 dome compliance towers `mean F = 0.88-0.89 vs 175.4 uncorrected and 79.8 under FLUXNET u* >= 0.45 m/s` (author: `0.87 vs 176.1 and 79.8`, agree; note averaging all 4 towers including off-dome `EC-Ref` gives `1.01-1.09 vs 152.2-152.9 vs 69.8-70.0`, confirming the same ~150x-200x residual collapse).
3. **Alternatives Box valid routes (all 6 recomputed in code):**
   - Valid route 1 (Step 1 Implicit Euler): author `61.96 mm/yr (Amber, Tier 2)`; computed `62.13 mm/yr` (365.25 d/yr) / `61.99 mm/yr` (365.0 d/yr) -> inside `53.98 to 70.10`, holds Tier 2.
   - Valid route 2 (Step 1 Huber robust loss): author `62.01 mm/yr` (range `55.26 to 69.05`); computed `62.05 mm/yr` (our sensitivity range `55.39 to 69.16`) -> inside `53.98 to 70.10`, holds Tier 2.
   - Valid route 3 (Step 2 Upwind FV): author `168.71 t Cl/yr (Amber, Tier 2)`; computed `168.79 t Cl/yr` (CN upwind) / `168.40` (IE upwind) -> inside `163.63 to 173.76`, holds Tier 2.
   - Valid route 4 (Step 2 Quadratic time ramp `J(t)`): author `170.41 t Cl/yr` (range `165.69 to 170.41`); computed `171.52 t Cl/yr` (12 core means) / `172.08` (36 raw cores) (our sensitivity range `165.92 to 172.46`) -> inside `163.63 to 173.76`, holds Tier 2.
   - Valid route 5 (Step 3 Q10 respiration): author `27.26 t CO2/day (Amber, Tier 2)`; computed `27.30 t CO2/day` -> inside `26.17 to 29.35`, holds Tier 2.
   - Valid route 6 (Step 3 Cubic B-splines): author `27.77 t CO2/day` (range `26.38 to 27.83`; Omega `1.509 to 1.644`); computed `27.78 t CO2/day` (our range `26.57 to 28.45`; single-barrier Omega `1.505 to 1.645`) -> inside `26.17 to 29.35`, holds Tier 2.
4. **Alternatives Box tempting wrong approaches (both recomputed in code):**
   - **Wrong Approach 1 (Textbook steady-state & equilibrium workflow):**
     - Step 1 steady-state layered Bredehoeft-Papadopulos truncating upper 60 m: computed `19.16 mm/yr` (2026, `z>=60`), `21.71 mm/yr` (2026, `z>=65`), `23.20 mm/yr` (all 5 epochs, `z>=60`), all firmly Green (`< 35.0 mm/yr`, author `23.46 mm/yr`, `R^2 = 0.9976`), failing 2018-2026 warming closure (`RMS 0.1246 vs 0.0205 C`).
     - Step 2 1-domain equilibrium ADE, free effective porosity: with realistic dispersion/dispersivity ceilings (`Dm <= 8,000 m^2/yr` or `alpha_L <= 250 m`) gives `theta_eff = 0.467-0.476`, `R^2 = 0.9949`, `J_2027 = 248.90-250.94 t Cl/yr` (False Red `>= 220`), `M_cumul = 1,186.6-1,206.9 t Cl`, bulk-core `RMS = 17.95 mg/L` (completely unconstrained climbs along the flat objective ridge to `theta_eff = 0.672`, `J_2027 = 357.07 t Cl/yr` False Red, `R^2 = 0.9951`, const-q core `RMS = 17.76 mg/L`; author `theta_eff = 0.463`, `R^2 = 0.9948`, `252.23 t Cl/yr` False Red, `1,183.1 t Cl`, `RMS = 17.76 mg/L`). Combined with Green G1/G3 gives `Omega = 0.973` and wrongly triggers **Tier 3: Mandatory Reservoir Depressurization** via False Red G2.
     - Step 2 1-domain equilibrium ADE, fixed `theta = 0.32`: computed `J_2027 = 179.61 t Cl/yr` (Amber, outside band `163.63..173.76`), `M_cumul = 811.8 t Cl` (outside `615.4..653.4`), `C_bulk_2026 = 70.45 mg/L` (outside `53.41..56.72`), `R^2 = 0.9932`, bulk-core `RMS = 17.89 mg/L` (author: `179.41 t Cl/yr`, `811.5 t Cl`, `R^2 = 0.9932`, `RMS = 17.84 mg/L` -> near-exact match). Combined with Green G1/G3 gives `Omega = 0.864` (1 Amber + 2 Green + 0 Red) -> wrongly recommends **Tier 1**.
     - Step 3 FLUXNET `u* >= 0.45 m/s` without cospectral deconvolution: computed `10.94 t CO2/day` (Green, author `10.94` exact), dome-3 nocturnal wind ANOVA `F = 79.8` (author `79.8` exact).
   - **Wrong Approach 2 (Direct control-plane & gradient-boosted ML workflow):**
     - Step 1 HistGBT 2026 borehole denoising (`min_samples_leaf=20`, sklearn default) feeding steady BP (`z>=65 m`): computed 5-fold CV `0.0998 C`, `26.68 mm/yr` (Green; author `0.0978 C`, `26.76 mm/yr`; invariant across seeds `42, 0, 123`).
     - Step 2 HistGBT on biweekly wells `(t, x, sin, cos)` evaluated at 120 m control plane: computed 5-fold CV `3.69-3.74 mg/L`, `101.24 t Cl/yr` (Green; author `3.70 mg/L`, `100.90 t Cl/yr`; invariant across seeds `42, 0, 123`). Direct control-plane variants at 120 m yield `97.3-103.6 t Cl/yr` (Green: 2026 mean `97.34`, poly deg-2 `100.66`, end-2026 linear*Dec-q `103.65`; author `100.27 t Cl/yr`).
     - Step 3 HistGBT half-hourly EC model: computed 5-fold CV `0.0602-0.0603 umol/(m^2 s)`, `14.17 t CO2/day` (Green; author `0.0614`, `13.96 t CO2/day`; invariant across seeds `42, 0, 123`); raw uncorrected parametric `13.88 t CO2/day` (author `13.88` exact).
     - Combined `Omega = 0.791`, all 3 Green -> wrongly recommends **Tier 0: Approve Phase-2 Full-Scale Expansion**.

---

## Part B: Determinism

### B.1-B.2 Committed Answer & Deciding Steps

- **Committed Answer:** `Tier 2: Hold at Phase-1 Injection Cap with Full Three-Barrier Remediation` backed by `G1 = 62.04 mm/yr` (Amber), `G2 = 168.70 t Cl/yr` (Amber), `G3 = 27.76 t CO2/day` (Amber), and ungraded `Omega = 1.575` (`[1.30, 1.85)`).
- **Deciding Steps:** Three genuinely independent physical inversions on disjoint primary tables:
  1. Transient 1D layered advection-conduction inversion separating upward brine seepage from 82-year regional surface warming (`G1`).
  2. Dual-domain mobile-immobile (Coats-Smith) coupled inversion reconciling pumped mobile well concentrations with centrifuged bulk-core porewater extracts (`G2`).
  3. Closed-path IRGA cospectral transfer-function deconvolution and steppe biological partitioning anchored at off-dome `EC-Ref` (`G3`).

### B.3-B.4 Complete Code-Verified Fork Battery (28 Rows) & Pin Analysis

Every row below was executed in Python from `inputs/target/`.

| # | Fork / Choice Point | Barrier | Source | Computed Figure | Leaves Band? | Call | Pin / Resolution |
|---|---|---|---|---|---|---|---|
| 1 | Implicit Euler time discretization | G1 | Box valid #1 | 62.13 (365d: 61.99) mm/yr | No (53.98-70.10) | Tier 2 | Defensible valid route (inside band) |
| 2 | Huber & Soft-L1 robust loss | G1 | Box valid #2 / choice | 62.05 / 61.96 mm/yr | No | Tier 2 | Defensible valid route (inside band) |
| 3 | Surface baseline window: 1945-1954 (10-yr) vs 1945-1964 (20-yr) vs linear-1945 vs 4-param free-baseline | G1 | Notes / constant | 57.21 / 55.39 / 69.16 / 59.11 mm/yr | No (all in 53.98-70.10) | Tier 2 | Defensible valid routes (all inside band) |
| 4 | Per-borehole fits (12 separate PDE fits averaged by sector) & leave-1-borehole-out jackknife | G1 | Strongest rival / agg | 62.08 (jackknife 61.89-62.26) mm/yr | No | Tier 2 | Defensible valid route (inside band) |
| 5 | Monthly air forcing / 2015-2026 50 cm soil splice / 365.0 vs 365.25 d/yr / Z_max=400 m | G1 | Window / unit / ceiling | 61.75 / 62.14 / 62.03 / 62.16 mm/yr | No | Tier 2 | Defensible valid routes (inside band) |
| 6 | Epoch subsetting (2026-only / drop 2018 / drop 2026) & pre-1945 +0.4 C paleo spin-up | G1 | Window / boundary IC | 63.87 / 62.32 / 61.62 / 63.46 mm/yr | No | Tier 2 | Defensible valid routes (inside band) |
| 7 | Equal sector weights (1/3 each) instead of statutory (0.30, 0.45, 0.25) | G1 | Weights | 61.13 mm/yr | No | Tier 2 | **Pinned** by Directive Sec. 2 ("North Dome 0.30, Central Crest 0.45, and South Flank 0.25") |
| 8 | Steady-state layered Bredehoeft-Papadopulos (z>=60 m or z>=65 m, ignoring warming) | G1 | Box wrong #1 | 19.16-23.20 mm/yr (Green) | Yes | Tier 3/1/0 | **Pinned** by Directive Sec. 6 archive consistency + 2018-2026 warming closure (RMS `0.1246 vs 0.0205 C`) |
| 9 | Homogeneous single-lambda steady BP (z>=60 m, ignoring both layering & warming) | G1 | Choice point | 57.47-63.78 mm/yr (SF=34.86-39.71) | SF/ND edge | Tier 2 | **Pinned** by Directive Sec. 2 ("stratigraphic formation thermal properties") + 2018-2026 warming closure (`0.1246 vs 0.0205 C`) |
| 10 | HistGBT 2026 denoising feeding steady BP (z>=65 m) | G1 | Box wrong #2 | 26.68 mm/yr (Green) | Yes | Tier 0 | **Pinned** by Directive Sec. 6 + 2018-2026 warming closure (`0.1246 vs 0.0205 C`) |
| 11 | Upwind FV (CN & IE) and grid refinement (`dx=5, dt=1/208` to `dx=20, dt=1/52`; `L=3600 m`) | G2 | Box valid #3 / grid | 168.40-168.79 t Cl/yr | No (163.63-173.76) | Tier 2 | Defensible valid routes (inside band) |
| 12 | Flexible flux ramp `J(t)`: quadratic, piecewise-linear (knots 0,2,4,6), power-law `J0+J1*t^p` | G2 | Box valid #4 / fitted form | 171.52-172.08 / 171.48 / 170.70 t Cl/yr | No | Tier 2 | Defensible valid routes (all inside band) |
| 13 | Core weighting (`w_c = 0, 1, 2, 3, 5`), 12 means vs 36 raw cores, single-campaign cores (2023-only / 2025-only) | G2 | Weights / subset | 168.20-169.05 t Cl/yr | No | Tier 2 | Defensible valid routes (inside band) |
| 14 | Free total porosity `theta_tot` (fitted `0.329` instead of core mean `0.320`) | G2 | Strongest rival / constant | 172.46 t Cl/yr (`Mc=650.9`, `Cb=54.92`) | No (all 4 in band) | Tier 2 | Defensible valid route (inside all 4 bands) |
| 15 | Constant mean Darcy flux (`15.0 m/yr`), velocity-proportional dispersion `D(q)`, Huber & Soft-L1 loss | G2 | Estimator / physics | 168.27 / 168.81 / 168.56 / 168.53 t Cl/yr | No | Tier 2 | Defensible valid routes (inside band) |
| 16 | Background subtraction: survey-by-survey BG, BG-01 only, BG-02 only | G2 | Comparison unit | 168.20 / 168.61 / 168.73 t Cl/yr | No | Tier 2 | Defensible valid routes (inside band) |
| 17 | Well/time subsetting: drop MW-01 (120 m), drop MW-02, MW-01..MW-08 only, drop 2021 | G2 | Population / window | 165.92 / 169.64 / 168.61 / 168.68 t Cl/yr | No | Tier 2 | Defensible valid routes (inside band) |
| 18 | Exponential brine ramp `J0*exp(r*t)` (forces convexity) | G2 | Fitted form rival | 191.97 t Cl/yr (Amber; Omega=1.648) | Yes (out of band; call holds) | Tier 2 | **Pinned** by data consistency: `dAIC=+49.71, dBIC=+49.71`, core RSS 70% worse (`41.32 vs 24.33`), MW-01 annual residual curvature ANOVA `F=8.22, p=6.92e-07` (vs linear `F=0.50, p=0.78`) |
| 19 | 1-domain equilibrium ADE: free `theta_eff` (`0.467-0.672`) vs fixed `0.32` | G2 | Box wrong #1 | 248.9-357.1 (Red) / 179.61 (Amber, `Mc=811.8`) | Yes | Tier 3 / Tier 1 | **Pinned** by Directive Sec. 6 + bulk-core closure (`RMS 17.76-17.95 vs 1.42 mg/L`; empirical core/well ratio rises over time `0.58->0.72`) |
| 20 | HistGBT & direct 120 m control-plane flux | G2 | Box wrong #2 | 101.24 / 97.3-103.6 t Cl/yr (Green) | Yes | Tier 0 | **Pinned** by Directive Sec. 3 (fault plane `x=0`) & Sec. 6 (omits 0-120 m upstream reach & clay storage) |
| 21 | Q10 soil respiration & cubic B-splines (+ UTC seasonal/diurnal harmonics) | G3 | Box valid #5, #6 | 27.30 / 27.78 / 27.74 t CO2/day | No (26.17-29.35) | Tier 2 | Defensible valid routes (inside band) |
| 22 | Direct EddyPro division `F_obs/A` (unweighted OLS, Huber, and `A>=0.25`) | G3 | Strongest rival (estimator) | 26.95 / 27.39 / 27.45 t CO2/day | No (all 4 in band) | Tier 2 | Defensible valid routes (inside all 4 bands) |
| 23 | Two-step EC-Ref ML (HistGBT bio on Ref) & two-step EC-Ref parametric + forward A | G3 | Strongest rival (ML bio) | 27.79 / 27.78 t CO2/day | No | Tier 2 | Defensible valid routes (inside band) |
| 24 | Cospectral shape & stability forks: Horst Lorentzian `x/(1+x^2)`, Kaimal(2,7/6), fitted Kaimal, nonparametric interpolated `n_m(z/L)`, NDJSON-calibrated Horst analytic | G3 | Model family | 28.45 / 27.85 / 27.78 / 27.92 / 27.86 t CO2/day | No (all 4 in band) | Tier 2 | Defensible valid routes (all inside band) |
| 25 | Quadrature range/grid (`[0.006, 3.2]` Hz, 50 pts, 2000 pts), nighttime-only (`PAR=0`), daytime-only (`PAR>0`), Huber loss, leave-1-year-out (2022-2026) | G3 | Window / numerical / subset | 27.52 / 27.76 / 26.57 / 27.99 / 27.75 / 27.73-27.82 t CO2/day | No | Tier 2 | Defensible valid routes (all inside band) |
| 26 | Uncalibrated Horst (1997) analytic shortcut `1/(1+(2*pi*f_m*tau)^a)` | G3 | Choice point | 29.96 t CO2/day (Amber; Omega=1.605) | Yes (above band; call holds) | Tier 2 | **Pinned** by `tower_cospectral_band_summaries.ndjson`: systematic `-0.0461` bias (`A_emp RMS 0.0474 vs 0.0179`); calibrated to NDJSON gives `27.86` (inside band) |
| 27 | Raw uncorrected EC & FLUXNET `u* >= 0.45 m/s` (and `u* >= 0.20, 0.30, 0.60`) | G3 | Box wrong #1, #2 | 13.88 / 10.94 (13.30, 12.48, 9.40) t CO2/day (Green) | Yes | Tier 0/3 | **Pinned** by Directive Sec. 6 + NDJSON cospectra (`RMS 0.5815 vs 0.0194`) + nocturnal wind ANOVA (`dome-3 F=175.4` raw, `79.8` u*-filtered vs `0.88` deconvolved) |
| 28 | Half-hourly EC HistGBT without cospectral deconvolution | G3 | Box wrong #2 | 14.17 t CO2/day (Green) | Yes | Tier 0 | **Pinned** by Directive Sec. 6 + same cospectral & nocturnal wind-invariance checks |

**Alternatives Box Audit:** Filled (6 valid routes, 2 tempting wrong approaches). Every valid route reproduces inside its band and holds Tier 2; every wrong approach reproduces and carries a verified pin; no unpinned call-changing alternative is omitted.

### B.5-B.11 Prompt Replay, Population, Margin, Reproducibility, Anomalies & Giveaways

1. **Prompt-instruction replay (Part B.6):**
   - *"Should Pampa Austral move to Phase-2 injection expansion for 2027-2028, hold at the Phase-1 cap, or trigger depressurization?"* -> Literal solver evaluates the three regulatory pathways in Directive SMA-MAG-2027-09 (Phase-2 expansion = Tier 0/1; hold at Phase-1 cap = Tier 2; depressurization = Tier 3) and commits to one call. Author matches literally (`Tier 2: Hold at Phase-1 Injection Cap with Full Three-Barrier Remediation`, rejecting Phase-2 expansion and depressurization).
   - *"Regulatory review needs the barrier and sector numbers behind that call in a CSV upload and an Excel workbook."* -> Literal solver reports all 12 statutory barrier and sector metrics (plus disposition and Omega) in both CSV and Excel workbook. Author matches literally.
   - *"Put the operating verdict on the opening slide of a short deck."* -> Literal solver opens Slide 1 with the Tier 2 operating verdict. Author matches literally.
   - Zero departures.
2. **Population as named (Rule 4):** Literally pricing Pampa Austral for 2027-2028 across the statutory 20-225 m TVD aquitard (weighted 0.30/0.45/0.25), 30,000 m^2 fault plane and 0-1,200 m reach above upgradient BG, and 18.0 km^2 dome across 3 dome towers (excluding 0.0 km^2 EC-Ref and non-containment operational files) on the archive closed 31 December 2026 reproduces **Tier 2** identically.
3. **Margin (Part B.7):**
   - **G1 (`v_z_basin`):** `62.04 mm/yr`, Amber band `[35.0, 105.0)`, defensible range `[55.39, 69.16]` (spread `13.77`), gap to nearest line (`35.0`) = `27.04 mm/yr` (`1.96x` spread; worst-case variant `55.39` sits `20.39 mm/yr` above `35.0`). Zero variants cross.
   - **G2 (`J_brine_2027`):** `168.70 t Cl/yr`, Amber band `[110.0, 220.0)`, defensible range `[165.92, 172.46]` (spread `6.54`), gap to nearest line (`220.0`) = `51.30 t Cl/yr` (**7.84x spread**; worst-case variant `172.46` sits `47.54 t Cl/yr` below `220.0`). Clear.
   - **G3 (`E_geo_dome`):** `27.76 t CO2/day`, Amber band `[18.0, 38.0)`, defensible range `[26.57, 28.45]` (spread `1.88`), gap to nearest line (`18.0`) = `9.76 t CO2/day` (**5.19x spread**; worst-case variant `26.57` sits `8.57 t CO2/day` above `18.0`). Clear.
   - **Composite `Omega`:** `1.575`, Tier 2 band `[1.30, 1.85)`, single-barrier defensible range `[1.505, 1.645]` (spread `0.140`, gap `0.275` = `1.97x`; author range `[1.509, 1.644]` = `2.04x`), simultaneous 3-barrier worst-case corner range `[1.480, 1.668]` (headroom `0.180` above `1.30` and `0.182` below `1.85`). **Clear (zero crossing across all variants and corners).**
4. **Reproducibility / Seeds (Part B.9):** `no random step` in the golden solution or any of the 6 valid routes (all PDE inversions, cospectral fits, and quadratures are 100% deterministic). Tempting Wrong Approach 2 (HistGBT + 5-fold CV) was re-run at seeds `42, 0, 123` and produced identical barrier calls and `Tier 0` across all three seeds (`26.68 mm/yr`, `101.24 t Cl/yr`, `14.17 t CO2/day`).
5. **Data anomalies (Part B.10):** Zero nulls in all 3 CSVs, zero duplicate rows, zero missing calendar days across 1945-2026 in `magallanes_meteorology_1945_2026.sqlite` (`29,950` exact days; `soil_temperature_50cm_c` starts `2015-01-01`, `4,383` daily rows), zero contractor/lab/clock mismatches against metadata workbooks/JSON, all dates `<= 2026-12-31`, and both non-containment operational files explicitly excluded by Directive Section 1.
6. **Giveaways (Part B.11):** None. Full-pack search across PDF, XLSX (including docProps/XML and comment checks), SQLite schema/metadata, JSON, NDJSON, and TXT returned zero hits for golden figures, disposition call, or method names (`Bredehoeft`, `Coats-Smith`, `Crank-Nicolson`, `Lloyd-Taylor`, `synthetic`, `benchmark`, `golden`, `sulfur`).

---

## House Supplement: Gates A to E & Hygiene

- **Gate A (Correctness, grain & attribution):** PASS. Every file's grain is honored (8-pass borehole averages, 157 biweekly surveys, 12 campaign-distance bulk-core means / 36 extracts, 9,600 half-hourly EC intervals, 192 cospectral bands); all 12 deciding figures, Omega, and closure diagnostics reproduce with zero misattributions.
- **Gate B (Every decisive fact, constant & action vocabulary present in shipped files):** PASS. Every statutory threshold, weight, area, molar mass, brine heat capacity (`4.184 MJ/(m^3 K)`), stratigraphic thermal table, and exact Final Recommendation action vocabulary (`Tier 2`, `Hold at Phase-1 Injection Cap with Full Three-Barrier Remediation`, `Phase-1`, `Phase-2`, `depressurization`, `Amber`, `Omega`) was verified verbatim in `pampa_austral_storage_integrity_protocol_2027.pdf` (including page-2 table extraction) and companion metadata files.
- **Gate C (Uniquely forced & margin-robust):** PASS. Zero defensible variants leave their bands or flip the Tier 2 call.
- **Gate D (Analytical difficulty, not semantic):** PASS. No requester-voice metric conflict or semantic ambiguity; all three barriers turn on genuine physical modeling choices verified against archive closure.
- **Gate E (Unambiguous prompt on decision, silent on method):** PASS. One short plain paragraph (296 chars), question first, names decision options and deliverable types, completely silent on methodology.
- **Files / Hygiene:** PASS. 11 files across 7 distinct formats (`.pdf`, `.xlsx`, `.csv`, `.sqlite`, `.json`, `.ndjson`, `.txt`), 2 large messy CSVs (`24,480` and `21,980` rows) plus 9,600-row EC CSV, 2 realistic unlabelled distractors (`compressor_acoustic_telemetry_log.txt`, `patagonian_grazing_permit_schedule.xlsx`), domain-native heterogeneity (degC/degF, inclined MD/TVD, mg/L vs meq/L, UTC vs CLST UTC-3, umol vs mg CO2), full temporal coherence (`<= 2026-12-31`), zero provenance leaks or machine-template tells.

---

## Fix & Optional Polish Notes

- **Fix:** `none` (Disposition: **APPROVE**; no blocking or required `FIX_NOW` changes to `prompt.txt`, `target/`, or `submission.md`).
- **Improve (optional, non-blocking notes only):**
  1. In Step-by-Step Step 3 sub-step 5, `"mean per-tower F = 0.87 vs 176.1 uncorrected and 79.8 under FLUXNET u*-filtering"` corresponds specifically to the 3 dome compliance towers (`0.88 vs 175.4 vs 79.8`; all 4 towers including off-dome `EC-Ref` average `1.01-1.09 vs 152.2-152.9 vs 69.8-70.0`). Both show the same ~150x-200x residual collapse; clarifying `"mean dome-tower F"` is purely optional.
  2. In Step-by-Step Step 2 sub-step 4-5, explicitly noting `"linearly ramping Robin fault-plane flux boundary"` and `"12 campaign-distance bulk-core station means"` (where RMS is `1.43 vs 17.76 mg/L`, vs `2.94 vs 18.08 mg/L` across all 36 raw depth replicates) is purely optional polish since all smooth ramp forms and core-weighting conventions land identically inside the bands.
  3. On Barrier 1 (`G1`), expanding the surface baseline window all the way to 20 years (`1945-1964`, `55.39 mm/yr`) vs linear-1945 (`69.16 mm/yr`) puts central headroom to `35.0 mm/yr` at `1.96x` that wide baseline spread (still `20.39 mm/yr` worst-case margin above Green `35.0`, zero crossing).
