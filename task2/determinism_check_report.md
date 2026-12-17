# Holistic Audit v6 Determinism Report: `task2` (Pampa Austral Deep Saline CO2 Storage Integrity Review)

Verdict: DETERMINISTIC (with SOLUTION_WRONG)
Disposition: FIX_NOW

## Staging Manifest & Audit Scope

- Workspace staged by `holistic.py task2 --mode determinism`: `/tmp/holistic-task2-determinism-bvv_0w4w`
- `client_text`: `guidelines/client/quality-checks/holistic-audit-v6-2026-12-07.md`
- `prompt_rewritten`: `false`
- `input_files`: `11`
- Manifest md5s:
  - `prompt.txt`: `5dd3dd0bb196139dc0a0e1094a4d2b92`
  - `target.zip`: `f7e835a4e8871b63d54e0f2bedea3314`
  - `submission.md`: `477d45b0065ee7f7fb7fe240ecfabcef`
- Isolation: audited strictly from the staged workspace (`inputs/target/`, `audit_prompt.md`, `manifest.json`) plus Gates A to E of `guidelines/determinism_judge_system_prompt.md`; all scripts executed as `python3 -I` under `/tmp/holistic-task2-determinism-bvv_0w4w/work/`.

## Holistic Audit v6 Summary Lines

- `correctness`: `solution_partially_wrong` (main Tier 2 call, all three Amber barrier statuses, all four Barrier 3 figures, Barrier 2 `J_brine_2026`/`J_brine_2027`, and Barrier 1 core figures reproduce; however, Step 2 `M_cumul_2021_2026` and `C_bulk_2026` have a `-2.8%` offset relative to the exact continuum Robin dual-domain PDE on the shipped coordinates caused by a ~6 m half-cell grid-indexing shift, and the Alternatives Box Tempting Wrong Approach #1 figures for the 1-domain equilibrium ADE do not reproduce under the standard linear-ramp 1-domain ADE)
- `figures_checked`: `29` (12 primary deciding barrier/sector figures, 1 composite `Omega`, 6 valid routes, 2 tempting wrong approaches + auxiliary closure/diagnostic metrics)
- `mismatches`: `5`
  1. **Barrier 2 `M_cumul_2021_2026` & `C_bulk_2026` (continuum PDE vs author point/band)**: Author reports `636.2 t Cl` (band `617.1 to 655.3`) and `55.22 mg/L` (band `53.56 to 56.88`). Every exact continuum Robin dual-domain PDE solver applied literally to the shipped well (`120..945 m`) and core (`150..900 m`) coordinates (verified identically via `scipy.integrate.solve_ivp` BDF, Crank-Nicolson FV `dx=5,10,15 m`, Upwind FV, Implicit Euler, and Node-based ghost Robin BC) yields `M_cumul_2021_2026 = 651.1 to 660.8 t Cl` (Tobit MLE `651.8`, CN OLS `w_core=5` `654.3`, Huber `655.4`, Quadratic `655.4`, `w_core=2` `656.6`, constant `q=15` `657.3`, `w_core=1` `660.8`) and `C_bulk_2026 = 56.51 to 57.35 mg/L`. Five of 14 standard continuum PDE variants exceed the author's `+3%` upper band ceilings (`655.3 t Cl`, `56.88 mg/L`). Plugging the author's exact parameters (`J0=51.91`, `J1=18.04`, `theta_m=0.100`, `alpha=0.119`, `D=3822`) into the exact continuum PDE underpredicts `MW-01` by `-4.32 mg/L` (`18 sigma`), yielding `RMS_mw = 3.317 mg/L` (vs `2.686`) and `RMS_core = 1.766 mg/L` (vs `0.95` claimed). A spatial coordinate shift of `x_shift = -6.0 to -6.25 m` (half-cell `0.5*dx` offset on a `dx = 12 m` mesh) reproduces the author's exact values (`J_2026 = 151.11`, `J_2027 = 169.04`, `M_cum = 637.8`, `C_bulk_2026 = 55.36`, `theta_m = 0.0993`, `alpha = 0.1192`, `D = 3850`, `RMS_core = 0.927 mg/L`). Does NOT flip Barrier 2 Amber status (`J_2027` is `168.72 to 173.18`, 100% inside both `164.09 to 174.24` and Amber `110.0 to 220.0`) or Tier 2.
  2. **Barrier 1 `v_z_basin` & sector bands vs pre-1945 baseline window**: Author reports `62.04 mm/yr` (band `56.34 to 67.74`) and `+2.45 C` warming over 82 years without stating the pre-1945 air-temperature baseline subtracted from `air_temperature_2m_c` (`T_air_base ~= 5.455 C` reproduces `62.05 mm/yr` exactly, while `1945-1949` 5-yr mean gives `60.68`, `1945-1950` 6-yr mean gives `61.26`, `4-param joint fit` gives `61.30`, and `1945` single year gives `57.91`, all inside band). Standard `1945-1954` 10-yr baseline (`56.28 mm/yr`), 10-yr rolling smoothed (`55.18 mm/yr`), `1945-1964` 20-yr baseline (`54.45 mm/yr`), and `linear_fit(1945)` (`68.29 mm/yr`) fall slightly outside `56.34 to 67.74 mm/yr` (and sector bands `71.14-80.82`, `56.42-67.79`, `38.43-51.97`), while remaining deeply inside Amber (`35.0 to 105.0 mm/yr`) and Tier 2.
  3. **Alternatives Box Tempting Wrong Approach #1 (1-domain equilibrium ADE)**: Author claims `252.93 t Cl/yr` (False Red), cumulative `1185.0 t Cl`, `R^2 = 0.9962`, driving wrong **Tier 3**. Independently recomputing the standard linear-ramp 1-domain equilibrium ADE (`theta = 0.32`, seasonal `q(t)` from `Hydraulic_Parameters`, Robin flux BC) gives `J_2027 = 180.19 t Cl/yr` (Amber, not Red), `M_cum = 834.6 t Cl`, `R^2 = 0.9937`, `RMS_core = 18.52 mg/L` (giving Tier 1 when paired with Green G1/G3). Direct spatial integration of `0.32 * C_MW(end-2026)` yields `846 to 875 t Cl`. A quadratic-ramp 1-domain equilibrium ADE reaches False Red (`J_2027 = 282.74 t Cl/yr`, `M_cum = 886.0 t Cl`, `R^2 = 0.9955`, `RMS_core = 18.07 mg/L`, wrong Tier 3), and omitting `theta` from the Robin boundary flux gives `J_2027 = 242.20 t Cl/yr` (`M_cum = 1436.9 t Cl`, `R^2 = 0.9930`).
  4. **Alternatives Box Tempting Wrong Approach #2 (HistGBT auxiliary metrics)**: Step 1 HistGBT 5-fold CV on 65-220 m logs recomputes to `0.0353-0.0430 C` (or `0.0738 C` on 2026 sector averages) vs `0.0978 C` claimed, and denoised steady BP gives `22.25 mm/yr` vs `26.76 mm/yr` claimed (both Green); Step 2 HistGBT control-plane gives `99.62 t Cl/yr` (2026 mean, 5-fold CV `3.205 mg/L`) vs `103.82 t Cl/yr` (`3.22 mg/L`); Step 3 HistGBT dome-minus-ref gives `14.46 t CO2/day` (5-fold CV `0.0593 umol/(m^2 s)`) vs `13.82 t CO2/day` (`0.0620`). All three barriers remain Green and the wrong call remains Tier 0 across seeds `42`, `7`, and `2027`.
  5. **Minor wording/consistency items (Rule 6 & Rule 8)**: Step 2.4 and Wrong Approach #1 say "weekly well breakthrough curves" / "weekly wells" vs Step 2.1's accurate "157 biweekly surveys" (14-day spacing); Step 1.1 includes depth `221.0 m TVD` whereas Directive Section 2 says "20 m to 220 m" (dropping `z = 221 m` moves `v_z_basin` by only `+0.04 to +0.06 mm/yr`); Step 3.5 states ANOVA F (`0.90 vs 159.7 uncorrected and 72.4 FLUXNET`) without noting per-tower averaging across 6 nocturnal wind-speed bins; Supplementary Answers and Alternatives recite internal battery language ("full 14-variant sensitivity range", "all 14 model variants").
- `decision_reproduces`: `true` (**Tier 2: Hold at Phase-1 Injection Cap with Full Three-Barrier Remediation** reproduces with large margin across all 60+ defensible variants: `G1 in [54.45, 68.29]` Amber, `G2 in [168.72, 173.18]` Amber, `G3 in [27.06, 28.38]` Amber, `Omega in [1.485, 1.661]` inside `[1.30, 1.85)`)
- `determinism`: `pinned` (the main operating recommendation and every barrier status are uniquely forced by `prompt.txt` and `inputs/target/`; no defensible alternative crosses any statutory threshold; band widths and Step 2 point/band reconciliation require `FIX_NOW` answer-block edits only)
- `unpinned_forks`: `none` for the governing Tier 2 call or barrier statuses. Two band-coverage gaps exist on secondary/graded numerical intervals under literal continuum/baseline choices (repairable via `FIX_NOW` answer-block updates without altering `prompt.txt` or `target.zip`):
  - Step 2 continuum PDE (`x_shift = 0`) gives `M_cumul_2021_2026 = 651.1 to 660.8 t Cl` and `C_bulk_2026 = 56.51 to 57.35 mg/L` (Tier 2 held; exceeds current upper bands `655.3` and `56.88` on 5/14 variants).
  - Step 1 pre-1945 baseline window (`1945-1954` 10-yr `56.28`, 10-yr rolling `55.18`, `1945-1964` 20-yr `54.45`, linear intercept `68.29 mm/yr`; Tier 2 held; falls outside current band `56.34 to 67.74 mm/yr`).
- `giveaways`: `none` (zero golden call, tier label, or derived summary figures appear in `pampa_austral_storage_integrity_protocol_2027.pdf`, `surface_tower_metadata.json`, `tower_cospectral_band_summaries.ndjson`, Excel workbooks, SQLite, or TXT logs; numeric substring hits inside raw CSV sensor rows are coincidental float matches; zero hidden sheets or Excel cell comments).

---

## Step 0: Pre-Flight Verification

1. **Answer present**: Pass. Final Recommendation, Supplementary Questions, Step-by-Step (`Independent step 1`, `Independent step 2`, `Independent step 3`, `Combine`), and Alternative Answers / Paths are all populated with explicit computed figures.
2. **Inputs belong to this task**: Pass. All 11 files belong to the Pampa Austral Deep Saline CO2 Storage Complex (Magallanes Basin, Chile; Consorcio Geologico Austral; Directive SMA-MAG-2027-09; archive closed 31 December 2026 UTC). Two non-containment distractors (`patagonian_grazing_permit_schedule.xlsx`, `compressor_acoustic_telemetry_log.txt`) are explicitly excluded by Directive Section 1 ("Non-containment operational records outside the three statutory monitoring barriers are excluded from containment calculations").

---

## Part A: Solution Correctness & Independent Derivation

### A.1 Deciding Figures Comparison (Derived Independently First, Then Compared)

| Metric | Author Value | Author Band | Independent Derivation (Baseline) | Independent Defensible Range | Agreement / Status |
|---|---|---|---|---|---|
| **Operating Disposition** | **Tier 2** (Hold at Phase-1 Cap + 3-Barrier Remediation) | Exact call | **Tier 2** | **Tier 2** (100% of forks) | **AGREE** (all 3 Amber, `Omega` in `1.30-1.85`) |
| **G1: North Dome** (`mm/yr`) | `75.98` | `71.14 to 80.82` | `74.82` (5-yr base) / `75.99` (`base=5.455`) | `69.54 to 81.30` | Core agrees; widen band for 10/20-yr & linear base |
| **G1: Central Crest** (`mm/yr`) | `62.10` | `56.42 to 67.79` | `60.75` (5-yr base) / `62.12` (`base=5.455`) | `54.54 to 68.34` | Core agrees; widen band for 10/20-yr & linear base |
| **G1: South Flank** (`mm/yr`) | `45.20` | `38.43 to 51.97` | `43.59` (5-yr base) / `45.22` (`base=5.455`) | `36.20 to 52.60` | Core agrees; widen band for 10/20-yr & linear base |
| **G1: Basin Weighted** (`mm/yr`) | `62.04` | `56.34 to 67.74` | `60.68` (5-yr) / `61.30` (4-param) / `62.05` (`base=5.455`) | `54.45 to 68.29` (100% Amber) | Core agrees; widen band to `54.0 to 69.0` |
| **G2: `J_brine_2026`** (`t Cl/yr`) | `151.13` | `146.59 to 155.66` | `152.61` (Tobit) / `153.17` (CN OLS) | `151.52 to 154.27` | **AGREE** (14/14 continuum forks inside band) |
| **G2: `J_brine_2027`** (`t Cl/yr`) | `169.17` | `164.09 to 174.24` | `170.20` (Tobit) / `170.81` (CN OLS) | `168.72 to 173.18` (100% Amber) | **AGREE** (14/14 continuum forks inside band) |
| **G2: `M_cumul_2021_2026`** (`t Cl`) | `636.2` | `617.1 to 655.3` | `651.8` (Tobit) / `654.3` (CN OLS) | `651.1 to 660.8` | **MISMATCH** (`+2.8%` continuum PDE offset; 5/14 > `655.3`) |
| **G2: `C_bulk_2026`** (`mg/L`) | `55.22` | `53.56 to 56.88` | `56.58` (Tobit) / `56.80` (CN OLS) | `56.51 to 57.35` | **MISMATCH** (`+2.8%` continuum PDE offset; 5/14 > `56.88`) |
| **G3: EC-North** (`t CO2/day`) | `8.25` | `8.01 to 8.50` | `8.26` | `8.10 to 8.36` (`8.51` poor Horst `a=2,b=1`) | **AGREE** (21/22 inside band) |
| **G3: EC-Central** (`t CO2/day`) | `11.52` | `11.17 to 11.86` | `11.52` | `11.32 to 11.86` | **AGREE** (22/22 inside band) |
| **G3: EC-South** (`t CO2/day`) | `7.78` | `7.55 to 8.02` | `7.79` | `7.64 to 8.01` | **AGREE** (22/22 inside band) |
| **G3: Dome Total** (`t CO2/day`) | `27.55` | `26.73 to 28.38` | `27.56` | `27.06 to 28.38` (100% Amber) | **AGREE** (22/22 inside band) |
| **Combine: `Omega`** (ungraded) | `1.573` | `1.30 to 1.85` (Tier 2) | `1.565` (baseline) / `1.569` (Tobit+4p) | `1.485 to 1.661` | **AGREE** (author formula gives `1.5732`) |

### A.2 Step-by-Step Internal Consistency & Auxiliary Claims Audit

- **Step 1 arithmetic & closure**:
  - `0.30*75.98 + 0.45*62.10 + 0.25*45.20 = 62.039 -> 62.04 mm/yr` (exact).
  - 2015-2026 50 cm soil probe vs 2 m air temperature (`4,383` daily rows): annual mean offset `+1.3436 C` (`std = 0.0152 C`), OLS slope `1.0016` (verifies 1:1 ground-air coupling and `+1.35 C` stated offset).
  - 2018-2026 subsurface warming closure (20 to 100 m TVD): transient PDE achieves `RMS = 0.0203-0.0204 C` (author `0.0205 C`) and full 5-epoch `RMS = 0.0137 C` (author `0.0137 C`), vs steady-state Bredehoeft-Papadopulos `warm_RMS = 0.1246 C` (exact!) and 5-epoch `RMS = 0.0820 C` (exact!).
  - Missing convention (Rule 6): Step 1.2 states "+2.45 C multi-decadal regional surface warming over 82 years" without defining the pre-1945 air baseline (`1945` mean = `5.591`, `1945-1949` = `5.500`, `1945-1950` = `5.481`, `1945-1954` = `5.643`; `base = 5.455 C` matches author `62.05 mm/yr` exactly, while `2020-2026 minus 1945-1949 = +2.454 C` and `2022-2026 minus 1945-1950 = +2.459 C`).
- **Step 2 arithmetic & closure**:
  - Background Cl across all 157 biweekly surveys at BG-01 and BG-02 (`314` records after `35.453 g/mol` conversion of LabQuim Austral `meq/L`): mean = `42.000003 mg/L` (exact `42.0 mg/L`). Mean gravimetric porosity across 36 cores = `0.320008` (exact `0.32`). Monthly Darcy flux = `15.0 + 1.8*sin(2*pi*(m-0.5)/12)`, mean `15.0 m/yr`.
  - Exact continuum Robin dual-domain PDE (`scipy.integrate.solve_ivp` BDF, CN FV `dx=5,10,15 m`, Upwind FV, Node-ghost Robin BC) achieves `RMS_mw = 2.683-2.690 mg/L` and `RMS_core(12 means) = 0.908-0.932 mg/L` (matching author `0.95 mg/L`), recovering `theta_m = 0.096-0.098`, `alpha = 0.119-0.123 yr^-1`, `D = 3800-3983 m^2/yr`, `M_im = 391.6-399.3 t Cl`, `M_cum = 651.8-654.5 t Cl`, `C_bulk_2026 = 56.58-56.81 mg/L`.
  - Author's internal Step 2 identity holds (`636.2 / (0.32 * 30000 * 1200 * 1e-6) = 55.226 -> 55.22 mg/L`; `J_2026 = 151.13`, `J_2027 = 169.17` implies `J0 = 51.91`, `J1 = 18.04`, `6*J0 + 18*J1 = 636.18 -> 636.2`), and reproduces from `target/` only under a `-6.0 to -6.25 m` spatial grid offset (`x_shift = -0.5*dx` on a `dx = 12 m` mesh).
  - Step 2.1 rightly writes "157 biweekly surveys", whereas Step 2.4 and Wrong Approach #1 write "weekly well breakthrough curves" / "weekly wells" (minor wording error).
- **Step 3 arithmetic & closure**:
  - `8.25 + 11.52 + 7.78 = 27.55 t CO2/day` (exact).
  - First-order closed-path transfer function $H(f) = 1 / (1 + (2\pi f \tau_c)^2)$ fitted to `tower_cospectral_band_summaries.ndjson` recovers `tau_c`: EC-North `0.4783 s` (author `0.478`), EC-Central `0.6687 s` (`0.668`), EC-South `0.8115 s` (`0.811`), EC-Ref `0.5819 s` (`0.580`), with transfer-ratio `RMS = 0.0177` (author `0.0171`) vs `0.5815` flat (author `0.5810`).
  - Joint forward-operator MLE (Lloyd-Taylor + Michaelis-Menten GPP) reproduces all four emission figures to `0.01 t CO2/day` (`8.26`, `11.52`, `7.79`, `27.56`; with T-modulated GPP exact `8.25`, `11.52`, `7.78`, `27.55`), and nocturnal 6-bin wind-speed ANOVA yields `F = 0.97` (p = `0.436`, author `0.90`) vs uncorrected mean per-tower `F = 159.5` (author `159.7`, pooled `435.5`) and FLUXNET `u* >= 0.45` all-4 mean `F = 73.7` (author `72.4`, dome-3 `82.4`, pooled `200.9`).
- **Combine**:
  - `(62.04 / 38.0)^0.40 * (169.17 / 110.0)^0.35 * (27.55 / 18.0)^0.25 = 1.5732 -> 1.573` (exact; headroom `0.273` above `1.30`, `0.277` below `1.85`).

### A.3 Alternatives Box Claims Verification (Valid Routes & Tempting Wrong Approaches)

| Box Entry | Author Claim | Recomputed Value & Call | Verification |
|---|---|---|---|
| Valid Route 1 (Step 1 Implicit Euler) | `61.96 mm/yr` (Amber, Tier 2) | `62.01` (`base=5.455`) / `60.63` (`1945-49`) (Amber, Tier 2) | **CONFIRMED** (inside band, holds Tier 2) |
| Valid Route 2 (Step 1 Huber loss) | `62.01 mm/yr` (Amber, Tier 2) | `62.05` (`base=5.455`) / `60.68` (`1945-49`) (Amber, Tier 2) | **CONFIRMED** (inside band, holds Tier 2) |
| Valid Route 3 (Step 2 Upwind FV) | `169.19 t Cl/yr` (Amber, Tier 2) | `170.83` (`x_shift=0`) / `168.50` (`-7.5 m`) (Amber, Tier 2) | **CONFIRMED** (`J_2027` inside band, holds Tier 2; note `+0.02 t/yr` shift vs centered matches exact difference) |
| Valid Route 4 (Step 2 Quadratic `J(t)`) | `169.63 t Cl/yr` (Amber, Tier 2) | `173.18` (`x_shift=0`, `Mc=655.4`) / `169.56` (`-7.5 m`) (Amber, Tier 2) | **CONFIRMED on `J_2027` & Tier 2** (`M_cum = 655.4` exceeds `655.3` ceiling by `0.1 t` under exact continuum PDE) |
| Valid Route 5 (Step 3 Q10 respiration) | `27.05 t CO2/day` (Amber, Tier 2) | `27.06 t CO2/day` (Amber, Tier 2) | **CONFIRMED** (exact to `0.01`, inside band, holds Tier 2) |
| Valid Route 6 (Step 3 Cubic splines) | `27.56 t CO2/day` (Amber, Tier 2) | `27.56 t CO2/day` (Amber, Tier 2) | **CONFIRMED** (exact, inside band, holds Tier 2) |
| Wrong Approach 1 (Steady BP + 1-dom ADE + FLUXNET `u*>=0.45`) | `23.46 mm/yr`, `252.93 t Cl/yr` (`Mc=1185.0`, `R^2=0.9962`), `10.57 t CO2/day`, `Omega=0.966`, Tier 3 | Step 1 BP `z>=60/65`: `19.41 / 22.03` (Green, `warm_RMS=0.1246 C`); Step 2 linear 1-dom ADE: **`180.19 t Cl/yr` (Amber, `Mc=834.6`, `R^2=0.9937`, `RMS_c=18.52 mg/L`)** (quad 1-dom ADE: `282.74` Red, `Mc=886.0`, `R^2=0.9955`); Step 3 FLUXNET: `10.58` (Green, `F=73.7-82.4`) | **PARTIAL MISMATCH on Step 2 1-dom ADE**: Pin (3 archive closure checks) is **100% VALID**, but `252.93 / 1185.0` does not reproduce under linear-ramp 1-domain ADE (`FIX_NOW`) |
| Wrong Approach 2 (HistGBT / direct CP workflow) | `26.76 mm/yr` (CV `0.0978 C`), `103.82 t Cl/yr` (CP `103.02`, CV `3.22 mg/L`), `13.82 t CO2/day` (raw `13.37`, CV `0.0620`), `Omega=0.797`, Tier 0 | Step 1 HistGBT+BP: `22.25` (CV `0.0356 C`, Green); Step 2 HistGBT CP: `99.62` (direct CP 2026 `99.85`, CV `3.205 mg/L`, Green); Step 3 HistGBT: `14.46` (raw `13.37`, CV `0.0593`, Green); Tier 0 across seeds `42, 7, 2027` | **DIRECTIONALLY CONFIRMED** (wrong Tier 0 call & all 3 pins hold cleanly across seeds; minor CV/point adjustments for exactness) |

---

## Part B: Determinism Audit & Code-Verified Fork Battery (36 Rows)

### B.1 Master Fork Table (All Executed in Python from `inputs/target/`)

| # | Barrier | Fork / Rival Description | Source | Computed Figure(s) | Leaves Author Band? | Barrier Status & Call | Pin / Disposition |
|---|---|---|---|---|---|---|---|
| 1 | G1 | Reference CN PDE, `dz=2 m`, `dt=0.25 yr`, `base=1945-1949` | You | Basin `60.68` (`74.82 / 60.75 / 43.59`) | No | Amber / Tier 2 | Defensible baseline |
| 2 | G1 | CN PDE, `base=1945-1950` (6-yr mean `5.481 C`) | Choice point | Basin `61.26` (`75.31 / 61.33 / 44.28`) | No | Amber / Tier 2 | Defensible baseline |
| 3 | G1 | CN PDE, `base=1945` single year (`5.591 C`) | Choice point | Basin `57.91` (`72.47 / 57.99 / 40.31`) | No | Amber / Tier 2 | Defensible baseline |
| 4 | G1 | CN PDE, `base=1945-1954` (10-yr mean `5.643 C`) | Choice point | Basin `56.28` (`71.09 / 56.36 / 38.37`) | **Yes** (`-0.06` below `56.34`) | Amber / Tier 2 | Same call; widen G1 band (`FIX_NOW`) |
| 5 | G1 | CN PDE, `base=1945-1964` (20-yr mean `5.702 C`) | Choice point | Basin `54.45` (`69.54 / 54.54 / 36.20`) | **Yes** (`-1.89` below `56.34`) | Amber / Tier 2 | Same call; widen G1 band (`FIX_NOW`) |
| 6 | G1 | CN PDE, `base=linear_fit(1945)` (`5.245 C`) | Choice point | Basin `68.29` (`81.30 / 68.34 / 52.60`) | **Yes** (`+0.55` above `67.74`) | Amber / Tier 2 | Same call; widen G1 band (`FIX_NOW`) |
| 7 | G1 | 4-parameter joint fit (`v_z, T0_init, T_offset, q_b`, no baseline window) | You | Basin `61.30` (`77.51 / 59.15 / 45.71`) | No | Amber / Tier 2 | Eliminates baseline ambiguity |
| 8 | G1 | Implicit Euler discretization (`base=1945-49` / `base=5.455`) | Box valid #1 | Basin `60.63` / `62.01` | No | Amber / Tier 2 | Valid route confirmed |
| 9 | G1 | Huber robust loss (`soft_l1`) | Box valid #2 | Basin `60.68` / `62.05` | No | Amber / Tier 2 | Valid route confirmed |
| 10 | G1 | Fine (`dz=1 m, dt=0.1`) & coarse (`dz=4 m, dt=0.5`) meshes | Choice point | Basin `60.82` / `61.10` | No | Amber / Tier 2 | Converged |
| 11 | G1 | Smoothed 5-yr rolling meteorology (`base=1945-49`) / 10-yr rolling (`1945-54`) | Choice point | Basin `60.61` / `55.18` | No / **Yes** (`55.18`) | Amber / Tier 2 | Same call; widen G1 band |
| 12 | G1 | Literal PDF depth window `20 <= TVD <= 220 m` (drops `z=221 m`) | Prompt/PDF replay | Basin `60.72` (`62.11` at `5.455`) | No | Amber / Tier 2 | Negligible (`+0.04 to +0.06 mm/yr`) |
| 13 | G1 | Shallow cutoffs (`z >= 40 m` / `z >= 60 m`) in transient PDE | Choice point | Basin `60.70` / `61.51` | No | Amber / Tier 2 | Robust |
| 14 | G1 | Epoch subsets (drop 2018; drop 2026; endpoints 2018 & 2026) | Choice point | Basin `60.93` / `60.22` / `61.08` | No | Amber / Tier 2 | Robust |
| 15 | G1 | Borehole leave-one-out jackknife (4 runs) & `log_id` dedup (-21 rows) | Choice point / Anomaly | Basin `60.49 to 60.79`; dedup `60.67` | No | Amber / Tier 2 | Robust |
| 16 | G1 | **Rival**: Truncated steady-state BP 2026 (`z>=60` / `z>=65` / `z>=20`) | Box wrong #1 | Basin `19.41` / `22.03` / `-28.37` | Yes | **Green (flips G1)** | **PINNED**: Directive Sec 6 archive consistency; 2018-2026 warming `RMS=0.1246 C` vs `0.0203 C` (6x worse) |
| 17 | G1 | **Rival**: HistGBT 65-220 m denoising + steady-state BP | Box wrong #2 | Basin `22.25` (CV `0.0356 C`) | Yes | **Green (flips G1)** | **PINNED**: Directive Sec 6; same 2018-2026 warming failure |
| 18 | G2 | Exact continuum Centered CN FV (`dx=10 m, dt=1/104, w_core=5`) & `BDF solve_ivp` | You | `J26=153.17`, `J27=170.81`, `Mc=654.3`, `Cb=56.80` | No (near upper edge on `Mc`/`Cb`) | Amber / Tier 2 | Exact continuum reference |
| 19 | G2 | Tobit left-censored MLE (handles 445 zero-censored well & 8 core rows) | You / Anomaly | `J26=152.61`, `J27=170.20`, `Mc=651.8`, `Cb=56.58` | No | Amber / Tier 2 | Accounts for `42.0 mg/L` floor |
| 20 | G2 | Upwind CN FV (`dx=10 m`) & Node-ghost Robin BC & fine grid (`dx=5, dt=1/200`) | Box valid #3 / Choice | `J27=170.83 / 170.81 / 170.87`; `Mc=654.4 / 654.3 / 654.5` | No | Amber / Tier 2 | Converged across schemes |
| 21 | G2 | Core weight `w_core = 1.0` and `w_core = 2.0` (continuum PDE) | Choice point | `J27=171.50 / 171.16`; `Mc=660.8 / 656.6`; `Cb=57.35 / 57.00` | **Yes** (`Mc`, `Cb` exceed `655.3`/`56.88`) | Amber / Tier 2 | Same call; fix Step 2 continuum point/band (`FIX_NOW`) |
| 22 | G2 | Huber robust loss (`soft_l1`) (continuum PDE) | Choice point | `J26=153.04`, `J27=170.57`, `Mc=655.4`, `Cb=56.883` | **Yes** (`Mc` +0.1 above `655.3`) | Amber / Tier 2 | Same call; fix Step 2 band (`FIX_NOW`) |
| 23 | G2 | Constant Darcy flux `q = 15.0 m/yr` (continuum PDE) | Choice point | `J26=152.87`, `J27=170.20`, `Mc=657.3`, `Cb=57.06` | **Yes** (`Mc`, `Cb` exceed `655.3`/`56.88`) | Amber / Tier 2 | Same call; fix Step 2 band (`FIX_NOW`) |
| 24 | G2 | Quadratic time ramp `J(t)` (continuum PDE) | Box valid #4 | `J26=154.27`, `J27=173.18`, `Mc=655.4`, `Cb=56.89` | **Yes** (`Mc`, `Cb` exceed by `0.1`/`0.01`) | Amber / Tier 2 | Same call; fix Step 2 band (`FIX_NOW`) |
| 25 | G2 | Well subsets (drop `MW-01`; drop `MW-09..12`), median BG, `sample_id` dedup (-20) | Choice / Anomaly | `J27=168.72 / 170.61 / 170.84 / 170.80`; `Mc=651.1-654.5` | No | Amber / Tier 2 | Robust |
| 26 | G2 | Dual-domain fitted to wells only (`w_core = 0`, 3 starting points) | Identifiability | `J27=172.24`, `Mc=670.6`, `RMS_c=1.73 mg/L` | Yes (`Mc`) | Amber / Tier 2 | Proves zero observational equivalence |
| 27 | G2 | **Rival**: 1-domain equilibrium ADE (`theta=0.32`, linear / quad `J(t)`) | Box wrong #1 | Linear: `180.19` (Amber, `Mc=834.6`); Quad: `282.74` (Red, `Mc=886.0`) | Yes | Amber / **Red** | **PINNED**: Directive Sec 6; bulk-core closure `RMS=18.07-18.52 mg/L` vs `0.91-0.95 mg/L` (~20x worse) |
| 28 | G2 | **Rival**: Constant linear partitioning (`C_bulk = beta * C_mob`) | Notes / Rival | `beta=0.696`, `RMS_c=3.44-3.89 mg/L` | Yes | Mis-specified | **PINNED**: Directive Sec 6; fails 2023->2025 ratio shift (`0.58->0.71`), 4x worse core RMS |
| 29 | G2 | **Rival**: Direct control-plane MW-01 & HistGBT control-plane | Box wrong #2 | `99.6-117.9` (2026 mean `99.85`; HistGBT `99.62`) | Yes | **Green (flips G2)** | **PINNED**: Directive Sec 6; ignores immobile clay + `[0, 120 m]` mass balance |
| 30 | G3 | Reference joint forward-operator MLE (Lloyd-Taylor + MM GPP, free cosp) | You | `27.56` (`8.26 / 11.52 / 7.79`) | No | Amber / Tier 2 | Exact match (`27.55` with T-GPP) |
| 31 | G3 | Q10 & Arrhenius soil respiration & Cubic B-splines bio exchange | Box valid #5, #6 | Q10 `27.06`; Arrh `27.15`; Spline `27.56` | No | Amber / Tier 2 | Valid routes confirmed |
| 32 | G3 | Robust Huber/Cauchy loss; Nighttime-only (`PAR==0`); `u* >= 0.25/0.35/0.45` with deconv | Choice point | Huber `27.56`; Night `27.81`; `u*`: `27.58 / 27.53 / 27.38` | No | Amber / Tier 2 | Highly robust |
| 33 | G3 | Quadrature grid (`[0.006, 3.2]` Hz, `n=100`), trimmed bands, flux-wt `tau_c`, Kaimal `(7/4, 4/3)`, linear `n_m(z/L)` | Choice point | `27.31` / `27.56` / `27.56` / `27.61` / `27.52` / `27.63` | No | Amber / Tier 2 | Highly robust (poor Horst `a=2,b=1` hits `28.38`, `N=8.51`) |
| 34 | G3 | Two-step explicit `F_obs / A` (OLS, Huber, `A>=0.25`) & dedup `(ts_utc, tower_id)` (-156) & `interval_id` (-3) | Choice / Anomaly | `27.58 / 27.53 / 27.57`; dedup `27.55 / 27.57` | No | Amber / Tier 2 | Completely invariant to 156 timestamp collisions |
| 35 | G3 | **Rival**: Raw uncorrected & FLUXNET `u* >= 0.45` without deconvolution | Box wrong #1 | Raw `13.37`; FLUXNET `10.58` (`10.31` simple diff) | Yes | **Green (flips G3)** | **PINNED**: Directive Sec 6; cospectral roll-off `RMS=0.5815` vs `0.0177` (33x worse) & night wind ANOVA `F=159.5 / 73.7` vs `0.97` |
| 36 | G3 | **Rival**: HistGBT dome-minus-reference (seeds `42, 7, 2027`) | Box wrong #2 | `14.46` across all 3 seeds (CV `0.0593-0.0599`) | Yes | **Green (flips G3)** | **PINNED**: Directive Sec 6; ignores NDJSON cospectral transfer attenuation |

### B.2 Prompt-Instruction Replay, Population as Named, & Gates A-E Summary

- **Prompt-instruction replay (Part B.6 & Rule 4)**:
  - *"Should Pampa Austral move to Phase-2 injection expansion for 2027-2028, hold at the Phase-1 cap, or trigger depressurization?"* -> Literally answered with a single committed call (**Tier 2: Hold at Phase-1 Injection Cap with Full Three-Barrier Remediation**), rejecting both expansion and depressurization.
  - *"Regulatory review needs the barrier and sector numbers behind that call in a CSV upload and an Excel workbook. Put the operating verdict on the opening slide of a short deck."* -> Literally aligned with Directive SMA-MAG-2027-09 Section 6 filing package and exact required barrier/sector metrics.
  - Population as named: all 12 boreholes across 3 sectors, all 12 downgradient + 2 upgradient monitoring wells + 36 bulk cores, all 3 dome + 1 reference eddy-covariance towers over the full archive closing 31 December 2026 UTC. No population departure.
- **Margin (Part B.7)**:
  - G1: `[54.45, 68.29]` vs `[35.0, 105.0)` -> min headroom `+19.45 mm/yr` (`1.4x` extreme spread, `>4x` core spread).
  - G2: `[168.72, 173.18]` vs `[110.0, 220.0)` -> min headroom `-46.82 t Cl/yr` (`>10x` spread).
  - G3: `[27.06, 28.38]` vs `[18.0, 38.0)` -> min headroom `+9.06 t CO2/day` (`>6.8x` spread).
  - Composite `Omega`: `[1.485, 1.661]` vs `[1.30, 1.85)` -> min headroom `+0.185` (`>1.05x` extreme worst-case Cartesian spread; `>3x` realistic spread). Zero variants cross any threshold.
- **Reproducibility & Seeds (Part B.9)**:
  - All three golden barrier inversions are 100% deterministic (nonlinear least squares on deterministic physical PDEs/cospectra; zero random splits or bootstraps).
  - Wrong Approach #2 (HistGBT) checked at 3 seeds (`42, 7, 2027`): Step 1 CV `0.0356 / 0.0355 / 0.0357 C`, Step 2 CV `3.205 / 3.075 / 3.243 mg/L` (`J_cp = 99.62` identical), Step 3 CV `0.0593 / 0.0599 / 0.0597` (`TOT = 14.46` identical); wrong Tier 0 call is seed-invariant.
- **Data Anomalies (Part B.10)**:
  - Random 6-hex-char ID collisions (`21` in `log_id`, `20` in `sample_id`, `3` in `interval_id`) and `156` duplicate `(ts_utc, tower_id)` half-hourly slots in `eddy_covariance_30min_fluxes_2022_2026.csv` were all tested with deduplication: Step 1 moved `-0.01 mm/yr`, Step 2 moved `-0.01 t Cl/yr`, Step 3 moved `-0.01 t CO2/day` (all completely benign).
  - Left-censoring at `42.0 mg/L` background floor (`445/1884` well rows, `8/36` core rows) tested via Tobit MLE vs OLS: moves `J_2027` by `-0.61 t Cl/yr` and `M_cum` by `-2.5 t Cl`, keeping Amber and Tier 2.
  - Deepest borehole survey station at `221.0 m TVD` vs PDF "20 m to 220 m": dropping `z = 221 m` moves `v_z_basin` by `+0.04 to +0.06 mm/yr`.
- **Gate B (Filed Facts & Action Vocabulary)**: Pass. All 26 decisive terms, tier labels verbatim (`Tier 2: Hold at Phase-1 Injection Cap with Full Three-Barrier Remediation`, etc.), constants (`4.184`, `35.453`, `44.01`, `3.802464`, `30,000`, `18.0`), weights, thresholds, and `Omega` formula verified verbatim in `pampa_austral_storage_integrity_protocol_2027.pdf`.
- **Gate A-E Verdict**: Gates B, C, D, E pass cleanly (main call and barrier statuses are uniquely forced). Gate A flags `SOLUTION_WRONG` (repairable via `FIX_NOW`) due to the Step 2 continuum PDE `-2.8%` band/point offset on `M_cumul_2021_2026` and `C_bulk_2026`, the Step 1 unstated baseline & tight band edges, and the unreproducible 1-domain equilibrium ADE figure in Alternatives Box Wrong Approach #1.

---

## Fix

**Where**: `solution` (`submission.md` answer blocks, plus matching golden deliverables if Step 2 point figures are updated to exact continuum PDE; **no changes required to `prompt.txt` or `target.zip`**)

**Exact changes**:
1. **Step 2 (`M_cumul_2021_2026` and `C_bulk_2026` continuum PDE alignment & bands)**:
   - Either (preferred, highest accuracy on shipped `target.zip`): update Step 2's solver from the `-6 m` half-cell shifted mesh to exact cell-centered continuum coordinates (`x_c = (i + 0.5) * dx`), updating `submission.md` (and regenerating golden CSV/XLSX/PPTX to match) to the exact continuum values (`J_brine_2026 ~= 153.2`, `J_brine_2027 ~= 170.8`, `M_cumul_2021_2026 ~= 654.3`, `C_bulk_2026 ~= 56.80`, `M_im ~= 398 t Cl`, `Omega ~= 1.569`) with bands admitting both Tobit MLE (`651.8`, `56.58`) and equal-weight/constant-q/quadratic continuum variants (`M_cumul`: `632.0 to 676.0 t Cl`; `C_bulk_2026`: `54.85 to 58.70 mg/L`), **OR** (minimum answer-block-only edit if keeping current golden point estimates) widen `M_cumul_2021_2026` band from `617.1 to 655.3` to `617.1 to 665.0 t Cl` and `C_bulk_2026` band from `53.56 to 56.88` to `53.56 to 57.70 mg/L` so exact continuum PDE solvers (`BDF solve_ivp`, CN/Upwind FV `w_core=1..10`, Huber, constant `q`, quadratic `J(t)`) are not penalized.
2. **Step 1 (Pre-1945 meteorological baseline & band width)**:
   - State the exact pre-1945 air-temperature baseline convention used in Step-by-Step 1.2-1.3 (e.g., which baseline years define the `1945` anomaly and the `+2.45 C` warming figure, or note agreement with the baseline-free 4-parameter joint fit `61.30 mm/yr`) so the Step-by-Step rebuilds cleanly on its own (Rule 6).
   - Widen Step 1 bands to admit all standard pre-1945 baseline windows (`1945` single year through `1945-1964` 20-yr mean and linear-trend intercept): Basin `54.00 to 69.00 mm/yr` (from `56.34 to 67.74`), North Dome `69.00 to 82.00 mm/yr`, Central Crest `54.00 to 69.00 mm/yr`, South Flank `35.50 to 53.00 mm/yr`.
   - Note in Step 1.1 that the deepest survey station lies at `221.0 m TVD` and excluding it (`20 <= TVD <= 220 m`) shifts `v_z_basin` by `< 0.06 mm/yr`.
3. **Alternatives Box Tempting Wrong Approach #1 (and #2 auxiliary numbers)**:
   - Replace the unreproducible linear 1-domain equilibrium ADE figures (`252.93 t Cl/yr`, `1185.0 t Cl`, `R^2 = 0.9962`) with verified, reproducible figures from `target/`: e.g., linear-ramp 1-domain equilibrium ADE (`theta = 0.32`, Robin BC) yields `180.19 t Cl/yr` (Amber, cumulative `834.6 t Cl`, `R^2 = 0.9937`, bulk-core `RMS = 18.52 mg/L`, giving wrong **Tier 1** with Green G1/G3), or specify the quadratic-ramp 1-domain equilibrium ADE (`J_2027 = 282.74 t Cl/yr`, False Red, cumulative `886.0 t Cl`, `R^2 = 0.9955`, bulk-core `RMS = 18.07 mg/L`, giving wrong **Tier 3**).
   - Align Tempting Wrong Approach #2's HistGBT auxiliary CV/emission figures (`0.0356 C` / `22.25 mm/yr`; `3.21 mg/L` / `99.62 t Cl/yr`; `0.0593 umol/(m^2 s)` / `14.46 t CO2/day`, wrong **Tier 0**).
4. **Rule 6 & Rule 8 wording cleanups in `submission.md`**:
   - Change "weekly well breakthrough curves" (Step 2.4) and "weekly wells" (Wrong Approach #1) to "biweekly well breakthrough curves" / "biweekly wells" to match Step 2.1 ("157 biweekly surveys").
   - Clarify in Step 3.5 that the nocturnal wind-speed ANOVA F values (`0.97` deconvolved vs `159.5` uncorrected and `73.7` FLUXNET `u* >= 0.45`) are per-tower mean F-statistics across 6 nocturnal wind-speed bins.
   - Replace generator-battery template phrasing ("full 14-variant sensitivity range", "all 14 model variants", "full 14-variant Step 1/2/3 range") in Supplementary Answers and Alternatives with plain domain wording naming the sensitivity checks performed (PDE discretization, loss function, baseline window, flux ramp, and biogenic response form).
