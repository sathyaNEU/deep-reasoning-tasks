# Determinism Audit Report (Holistic Audit v6, Determinism Mode): `task2` (Pass 3)

**Workspace:** `/tmp/holistic-task2-determinism-t81prw6u` (created `2026-12-18T05:47:48`, mode `determinism`, `input_files: 12`, `prompt_rewritten: false`)
**Client Spec:** `guidelines/client/quality-checks/holistic-audit-v6-2026-12-07.md` (+ Gates A to E of `guidelines/determinism_judge_system_prompt.md`)
**Manifest MD5s:**
- `prompt.txt`: `930ceef7d04784aeffa48a4fdfbe15ec`
- `target.zip`: `66427371987eec85e1219963503410fb`
- `submission.md`: `6d5d17e7e1c975cdba550e2c7f3dc8d7`

---

## Executive Verdict & Audit Summary Lines

- **Verdict:** `DETERMINISTIC`
- **Disposition:** `FIX_NOW` (answer-block wording precision edits only in `submission.md`; zero changes to `prompt.txt`, `target.zip`, golden figures, honest bands, or statutory curtailment schedule)
- **correctness:** `pass_with_minor_diagnostic_precision_fixes` (all 35 primary deciding figures, 5 statutory caps, 15 honest bands, conformation counts, and all tempting wrong approach figures reproduce exactly; 1 minor non-deciding diagnostic bound in `submission.md` says `residual-projection |t| > 27` while Lachlan Bend `MMB-NS-03` is `26.66` unconditionally, plus 3 minor Rule 6 specification clarifications on secondary/alternative routes)
- **figures_checked:** `86` (15 primary step outputs, 20 Combine outputs & margins, 8 conformation counts, 14 empirical diagnostic stats, 13 valid alternative route figures & spread bounds, 16 tempting wrong approach figures/ranges)
- **mismatches:** `1 minor non-deciding diagnostic bound + 2 minor Rule 6 alternative-route spec omissions` (Lachlan Bend unconditional `u_W ~ 1 + Z` residual-projection `|t| = 26.66 < 27` vs. claimed `> 27`; `Cubic-Spline GAM = 10.7003` requires `include_bias=False` vs. default `include_bias=True` giving `10.7001`; `2-fold DR-AIPW = 18.9660` requires full-sample `X`-residualized `(a_perp, z_perp, w_perp)` vs. fold-only `X`-residualization giving `18.9938`/`18.9382`; Step 1 lead-lag prose "pooled within-station" refers to within-station lag construction in a pooled common-intercept regression, not station fixed effects)
- **decision_reproduces:** `yes` (`Burrinjuck Reach 30% Cap, Wagga Alluvium 20% Cap, Lachlan Bend 40% Cap, Ovens Terrace 20% Cap, Goulburn Weir 30% Cap`)
- **determinism:** `pinned` (0 unpinned forks; `0 / 150` flips on box-valid Cartesian grid, `0 / 840` flips on prompt-listed defensible Cartesian grid, `0 / 1,020` flips on expanded defensible Cartesian grid across all 5 facilities and 3 seeds)
- **unpinned_forks:** `none`
- **giveaways:** `none` (verified across all 12 files including PDF text, XLSX XML, SQLite schema, TSV, CSV, NDJSON, JSON, XML, TXT; numeric substring collisions in 26,000-row telemetry files are coincidental random floats, and statutory cap labels in `mmbeic_compliance_order_2027.pdf` list all 7 statutory schedule levels)

---

## Step 0: Pre-Flight Verification

1. **Answer present:** PASS. `Final recommendation`, `Answers to the supplementary questions`, `Step-by-step solution`, and `Alternatives the author considered and ruled out` are all complete with concrete numeric outputs.
2. **Inputs belong to this task:** PASS. All 12 shipped files under `inputs/` belong to Compliance Order `MMB-2027-11` of the Murray-Murrumbidgee Basin Environmental Integrity Commission (MMBEIC), covering the 5 audited industrial corridor facilities (`MMB-NS-01` Burrinjuck Reach, `MMB-NS-02` Wagga Alluvium, `MMB-NS-03` Lachlan Bend, `MMB-VI-04` Ovens Terrace, `MMB-VI-05` Goulburn Weir), 12 reference catchments (`REF-01` to `REF-12`), archive close `2026-12-31 23:59:59 UTC`, and two out-of-scope non-industrial basin files (`basin_irrigation_allocations_2026.xlsx`, `river_lock_maintenance_log_2026.txt`).

---

## Part A: Independent Derivation & Solution Correctness

All primary estimates were independently derived from raw `inputs/` via isolated Python scripts (`OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 python3 -I`) following Compliance Order `MMB-2027-11` Sections 1 to 5 before comparing against `submission.md`.

### A.1 Data Conformation & Grain Audit
- `reference_catchment_daily_telemetry_2021_2026.csv`: `26,692` raw rows -> drop `400` `SENSOR_DRIFT` rows (which sit on duplicate calendar dates alongside `PASS` readings with mean solute `93.96` vs. `27.64 ug/L`) -> `26,292` valid rows (`12` stations x `2,191` UTC days from `2021-01-01` to `2026-12-31`, 0 nulls, 0 duplicates, 0 unit mismatches vs. register). Matches author (`400` dropped, `26,292` kept).
- `corridor_reach_telemetry_2026.ndjson`: `1,855` raw rows -> drop `30` `SENSOR_DRIFT` rows -> `1,825` valid rows (`5` facilities x `365` UTC days in 2026, 0 nulls, 0 duplicates, 0 unit mismatches). Matches author (`30` dropped, `1,825` kept).
- `facility_shift_seepage_2019_2026.csv` + `basin_silica_geochemistry_2019_2026.xlsx` (`Silica_Assays_2019_2026`) + `nem_regional_dispatch_2019_2026.tsv`: `29,665` raw shift rows -> drop `445` `MAINT_BYPASS` rows (none present in silica or NEM files) -> `29,220` valid 12-hour shifts (`5` facilities x `5,844` shifts from `2019-01-01 00:00 UTC` to `2026-12-31 12:00 UTC`), joining 1:1 on `(facility_code, utc_ts)` with 0 nulls and 0 unit mismatches. Matches author (`445` dropped, `29,220` kept).
- `surge_mitigation_episodes_2021_2026.sqlite`: `episodes` `10,650` raw rows -> drop `150` `SENSOR_FAULT` rows -> `10,500` valid episodes (`2,100` per facility across `30` retention sub-cells, exactly `70` episodes per sub-cell; `42,000` valid rows in `weekly_stages`), 0 unit mismatches vs. `sensor_unit_conventions` and register. Matches author (`150` dropped, `10,500` episodes, `42,000` weekly stages).
- Out-of-scope records (`basin_irrigation_allocations_2026.xlsx`, `river_lock_maintenance_log_2026.txt`): confirmed strictly agricultural irrigation entitlements and Murray River navigation lock maintenance logs, excluded per Order Section 1.

### A.2 Primary Deciding Figures: Independent Derivation vs. Author

| Facility (`code`) | Metric | Derived Value | Author Value | Honest Band (width) | Agreement |
|---|---|---:|---:|---|---|
| Burrinjuck Reach (`MMB-NS-01`) | `D_amb` (t/yr) | `10.6379` | `10.6379` | `[10.31, 10.98]` (-3.08%/+3.22%) | EXACT |
| Wagga Alluvium (`MMB-NS-02`) | `D_amb` (t/yr) | `8.6004` | `8.6004` | `[8.34, 8.88]` (-3.03%/+3.25%) | EXACT |
| Lachlan Bend (`MMB-NS-03`) | `D_amb` (t/yr) | `8.6605` | `8.6605` | `[8.40, 8.94]` (-3.01%/+3.23%) | EXACT |
| Ovens Terrace (`MMB-VI-04`) | `D_amb` (t/yr) | `7.4166` | `7.4166` | `[7.19, 7.83]` (-3.06%/+5.57%) | EXACT |
| Goulburn Weir (`MMB-VI-05`) | `D_amb` (t/yr) | `8.2153` | `8.2153` | `[7.96, 8.58]` (-3.11%/+4.44%) | EXACT |
| Burrinjuck Reach (`MMB-NS-01`) | `F_0` (t/yr) | `18.9821` | `18.9821` | `[18.41, 19.56]` (-3.01%/+3.04%) | EXACT |
| Wagga Alluvium (`MMB-NS-02`) | `F_0` (t/yr) | `16.8239` | `16.8239` | `[16.31, 17.33]` (-3.05%/+3.01%) | EXACT |
| Lachlan Bend (`MMB-NS-03`) | `F_0` (t/yr) | `20.4149` | `20.4149` | `[19.80, 21.03]` (-3.01%/+3.01%) | EXACT |
| Ovens Terrace (`MMB-VI-04`) | `F_0` (t/yr) | `18.8092` | `18.8092` | `[18.24, 19.38]` (-3.03%/+3.03%) | EXACT |
| Goulburn Weir (`MMB-VI-05`) | `F_0` (t/yr) | `17.3029` | `17.3029` | `[16.78, 17.83]` (-3.02%/+3.05%) | EXACT |
| Burrinjuck Reach (`MMB-NS-01`) | `r_res` (%) | `50.9125%` | `50.9125%` | `[49.38, 52.44]` (-3.01%/+3.00%) | EXACT |
| Wagga Alluvium (`MMB-NS-02`) | `r_res` (%) | `49.5671%` | `49.5671%` | `[47.99, 51.06]` (-3.18%/+3.01%) | EXACT |
| Lachlan Bend (`MMB-NS-03`) | `r_res` (%) | `50.9411%` | `50.9411%` | `[49.41, 52.47]` (-3.01%/+3.00%) | EXACT |
| Ovens Terrace (`MMB-VI-04`) | `r_res` (%) | `48.9857%` | `48.9857%` | `[47.51, 50.46]` (-3.01%/+3.01%) | EXACT |
| Goulburn Weir (`MMB-VI-05`) | `r_res` (%) | `50.1655%` | `50.1655%` | `[48.66, 51.68]` (-3.00%/+3.02%) | EXACT |

### A.3 Combine Schedule Verification (Unrounded Inputs per Order Section 5)

| Facility (`code`) | `L_cap` | Derived `c_req` | Author `c_req` | Derived Cap | Author Cap | Derived `L_net(c*)` | Author `L_net` | Derived Headroom | Author Headroom | Notch Margin |
|---|---:|---:|---:|---|---|---:|---:|---:|---:|---:|
| Burrinjuck Reach (`MMB-NS-01`) | `12.60` | `25.6645%` | `25.66%` | `30% Cap` | `30% Cap` | `12.1810` | `12.18` | `+0.4190` | `+0.42` | `4.34 pp` |
| Wagga Alluvium (`MMB-NS-02`) | `11.32` | `15.3740%` | `15.37%` | `20% Cap` | `20% Cap` | `10.9342` | `10.93` | `+0.3858` | `+0.39` | `4.63 pp` |
| Lachlan Bend (`MMB-NS-03`) | `11.12` | `35.4951%` | `35.50%` | `40% Cap` | `40% Cap` | `10.6515` | `10.65` | `+0.4685` | `+0.47` | `4.50 pp` |
| Ovens Terrace (`MMB-VI-04`) | `11.59` | `13.6415%` | `13.64%` | `20% Cap` | `20% Cap` | `11.0041` | `11.00` | `+0.5859` | `+0.59` | `3.64 pp` |
| Goulburn Weir (`MMB-VI-05`) | `10.62` | `25.1303%` | `25.13%` | `30% Cap` | `30% Cap` | `10.1973` | `10.20` | `+0.4227` | `+0.42` | `4.87 pp` |

Claimed primary notch margin range (`3.64` to `4.87` percentage points): **EXACT** (`min = 3.64 pp` Ovens Terrace, `max = 4.87 pp` Goulburn Weir).

### A.4 Diagnostic Statistics Verification

| Diagnostic Claim in `submission.md` | Recomputed Value | Status |
|---|---|---|
| Step 1 5-fold shuffled CV RMSE (`random_state=42`): `2.799` (`S*`) vs. `2.069` (`S*+Z1+Z2`) | `2.7992` vs. `2.0694` ug/L | EXACT |
| Step 1 Leave-One-Station-Out GroupKFold RMSE: `2.798` (`S*`) vs. `2.111` (`S*+Z1+Z2`) | `2.7985` (mean fold `2.7981`) vs. `2.1105` ug/L | EXACT |
| Step 1 Cross-station residual ANOVA: `F = 395.8, p < 1e-300` (all), `F = 202.0` (drop `Z1`), `F = 0.78, p = 0.658` (`S*`) | `F = 395.751 (p = 0.0)`, `F = 201.966`, `F = 0.782 (p = 0.6583)` | EXACT |
| Step 1 Lead-lag regressions: forward `Y(t-1)` `t = +39.1, +44.5`; reverse `Z(t-1)` `t = +0.22, -0.15` | Pooled common-intercept with within-station lags: `+39.082, +44.492` and `+0.218, -0.146` (with station FE: `+53.57, +52.59` and `+0.87, -0.66`) | EXACT (minor Rule 6 wording clarification) |
| Step 2 Burrinjuck `Y ~ A + X + W + Z`: `R^2 = 0.814`, `t(Z) = +41.4` | `R^2 = 0.8140`, `t(Z) = +41.43` (5-fac range `40.10` to `41.48`, all `> 40`) | EXACT |
| Step 2 Burrinjuck `Z -> W | A, X`: `t = +50.4`, `F = 2542` | `t = +50.42`, `F = 2542.4` (5-fac `F` range `2238.0` to `2898.7`) | EXACT |
| Step 2 Proximal residual orthogonality: `|t| < 0.05` vs. conditional `|t(Z | A, X, W)| > 40` and residual-projection `|t| > 27` direct | Proximal `|t| = 0.0000` (`< 0.05`); conditional `|t| = 40.10-41.48` (`> 40`); **unconditional `u_W ~ 1 + Z` gives `27.79, 27.59, 26.66, 27.46, 27.90`** (`MMB-NS-03 = 26.66 < 27`, HC1 `26.46`, HC3 `26.45`; `u_W ~ 1 + z_perp_X` gives `29.27-31.65`; `u_W ~ 1 + A + X + Z` gives `31.38-33.88`) | **MINOR MISMATCH (`26.66 < 27` at `MMB-NS-03`)** -> FIX_NOW |
| Step 3 Burrinjuck dynamic feedback `t(A_1 -> L_2) = -104.4` | `t = -104.39` (5-fac range `-97.10` to `-104.39`) | EXACT |
| Step 3 Burrinjuck `L_t`-conditioned OLS: `R^2 = 0.959`, `b_A1 = -0.19`, `b_A4 = -6.98` | `R^2 = 0.9591`, `b_A1 = -0.192`, `b_A4 = -6.983` | EXACT |

### A.5 Alternatives Box Exact Reproducibility Check (Rule 3 & Rule 6)

#### Valid Alternative Routes (All 5 Facilities Recomputed)
- **Step 1 (`D_amb_i`, t/yr; claimed max diff `<= 0.34 t/yr` from pooled OLS):**
  - `Ridge(alpha=25.0)`: `[10.6530, 8.6127, 8.6698, 7.4224, 8.2209]` (author Burrinjuck `10.6530` -> EXACT; max diff `0.0150`)
  - `HuberRegressor(max_iter=300)`: `[10.6378, 8.6014, 8.6628, 7.4158, 8.2196]` (author Burrinjuck `10.6378` -> EXACT; max diff `0.0043`)
  - `Cubic-Spline GAM`: `SplineTransformer(n_knots=5, degree=3, include_bias=False) + Ridge(alpha=10.0)` gives `[10.7003, 8.6345, 8.7010, 7.5390, 8.3127]` (author Burrinjuck `10.7003` -> EXACT; default `include_bias=True` gives `10.7001`, diff `0.0002`, max diff `0.1224`) -> minor Rule 6 precision edit to state `include_bias=False`
  - `Causal HistGBT (max_iter=120, max_depth=4, learning_rate=0.06)`:
    - `seed=42`: `[10.9049, 8.8201, 8.8788, 7.7399, 8.5002]` (author Burrinjuck `10.9049` -> EXACT; max diff `0.3232`)
    - `seed=101`: `[10.9171, 8.8243, 8.8829, 7.7311, 8.5164]` (max diff `0.3144`, all 5 inside bands)
    - `seed=999`: `[10.9034, 8.8366, 8.8805, 7.7548, 8.5318]` (max diff `0.3381`, all 5 inside bands)
  - `2024-2026 recent-window OLS (utc_year >= 2024, n=13,152)`: `[10.6140, 8.5810, 8.6434, 7.3965, 8.2026]` (author Burrinjuck `10.6140` -> EXACT; max diff `0.0239`)
  - Claimed bound `<= 0.34 t/yr` across all five facilities: **VERIFIED** (`max = 0.3232` at seed 42; `0.3381` across all 3 seeds).
- **Step 2 (`F_0_i`, t/yr; claimed max diff `<= 0.06 t/yr` / `< 0.4%` from Proximal 2SLS):**
  - `Two-step over-identified Proximal GMM`: `[18.9416, 16.8213, 20.4067, 18.8097, 17.2951]` (author Burrinjuck `18.9416` -> EXACT; max diff `0.0405`, `0.213%`)
  - `Dual Treatment-Bridge weighting`: `[18.9821, 16.8239, 20.4149, 18.8092, 17.3029]` (author Burrinjuck `18.9821` -> EXACT; algebraically identical to Prox2SLS)
  - `2-fold chronological cross-fitted DR Proximal AIPW`:
    - Full-sample `X`-residualized `(a_perp, z_perp, w_perp)`: `[18.9660, 16.8155, 20.4172, 18.8205, 17.3032]` (author Burrinjuck `18.9660` -> EXACT; max diff `0.0161`)
    - Train-fold `X`-projection on test fold: `[18.9938, 16.8406, 20.4300, 18.8604, 17.3035]` (max diff `0.0512`)
    - Test-fold `X`-projection on test fold: `[18.9382, 16.7905, 20.4042, 18.7807, 17.3029]` (max diff `0.0439`)
    - All three stay within `0.06 t/yr` (`< 0.4%`) -> minor Rule 6 precision edit to state `"using full-sample X-residualized (a_perp, z_perp, w_perp)"` so `18.9660` rebuilds without guessing.
  - `Cubic-Spline-X Proximal 2SLS (n_knots=4, degree=3)`: `[18.9792, 16.8299, 20.3895, 18.8078, 17.3250]` (author Burrinjuck `18.9792` -> EXACT; max diff `0.0254`, `0.128%`)
  - Claimed bound `<= 0.06 t/yr (< 0.4%)`: **VERIFIED**.
- **Step 3 (`r_res_i`, %; claimed max diff `<= 1.27 pp` from Linear ICE; claimed min single-step notch margin `1.85 pp`):**
  - `Quadratic Bang-Robins ICE`: `[50.9155, 49.5870, 50.9447, 48.9749, 50.1704]` (author Burrinjuck `50.9155%` -> EXACT; max diff `0.0199 pp`)
  - `C_0-stabilized sequential IPTW cumulative MSM`: `[51.3674, 48.3122, 52.0482, 49.3314, 49.4681]` (author Burrinjuck `51.3674%` -> EXACT; max diff `1.2549 pp`)
  - `Non-Hajek DR sequential Bang-Robins AIPW`: `[50.7636, 49.3797, 51.5798, 49.1392, 50.0495]` (author Burrinjuck `50.7636%` -> EXACT; max diff `0.6387 pp`)
  - `Robins SNMM G-Estimation`: `[50.9111, 49.5694, 50.9414, 48.9831, 50.1585]` (author Burrinjuck `50.9111%` -> EXACT; max diff `0.0070 pp`)
  - Claimed spread `<= 1.27 pp`: **VERIFIED** (`1.2549 pp`).
  - Claimed minimum single-step alternative notch margin (`1.85 pp`): **VERIFIED** (`1.8480 pp` at `StabIPTW_Cum_C0`, Wagga Alluvium `c_req = 11.85%`).
  - Unstabilized single-cell IPW note ("discards roughly 95% of episode records and inflates finite-sample variance fivefold"): **VERIFIED** (only `69` to `90` of `2,100` episodes have `A=(1,1,1,1)`, discarding `95.7%` to `96.7%`; 200-resample bootstrap variance at Burrinjuck is `3.3301` vs. `0.5967` for Stabilized IPTW = `5.6x`, and `16.9x` vs. Linear ICE `0.1974`).

#### Tempting Wrong Approaches (Recomputed & Band Separation Verified)
- `OLS_all + OLS_WZ + Reg_cond_L`: `D_amb` `3.02-3.93` (`[3.8578, 3.9277, 3.0212, 3.3698, 3.0330]`), `F_0` `9.30-11.91` (`[11.1548, 9.3031, 11.9136, 10.4311, 9.3677]`), `r_res` `58.50%-61.21%` (`[61.2069, 59.4485, 60.4223, 58.4955, 59.8259]`), `L_net(0%)` `7.42-9.19 t/yr` -> **0% Cap everywhere**. **EXACT** (`0/5` band hits per step).
- `HistGBT_all + HistGBT_WZ + HistGBT_cond_L`: `D_amb` `2.88-4.37`, `F_0` `7.67-10.34`, `r_res` `60.16%-62.82%`, `L_net(0%)` `6.84-8.88 t/yr` -> **0% Cap everywhere** (`0/5` band hits per step).
- `drop_Z1_only`: `F = 202.0`, `D_amb = [5.9785, 5.3740, 4.7540, 4.5908, 4.6823]` (author Burrinjuck `5.98` -> **EXACT**; `0/5` band hits).
- `Naive_2SLS`: `F_0 = [74.5318, 72.0925, 76.3939, 75.6962, 67.1069]` (author `67.1-76.4` -> **EXACT**; `Full Suspension` everywhere; `0/5` band hits).
- `Base_IPW`: `r_res = [54.9677, 52.2057, 55.2209, 52.7426, 54.8738]` (author `52.21%-55.22%` -> **EXACT**; flips all 5 facilities to `40%/30%/50%/30%/40%`; `0/5` band hits).
- `Unadjusted raw averages`: all 3 raw -> `Full Suspension` everywhere; single-step raw Step 1 or Step 3 -> `50% Cap / Full Suspension` schedule (**EXACT**).
- `Direct W-only (Y ~ 1 + A + X + W)`: `F_0 = [16.1621, 14.2052, 17.5890, 15.9276, 14.3781]` (`0/5` band hits; flips all 5 facilities to `20%/0%/30%/0%/10%`; ruled out by residual-projection `|t| = 26.66-27.90` unconditional, `31.38-33.88` conditional).

---

## Part B: Determinism, Forks, Joint Cartesian Grid, Margin & Seeds

### B.1 Comprehensive Fork Table (16 Semantic & Methodological Forks Run in Code)

| # | Fork Category | Variant Tested | Step / Figure Range (5 Facilities) | Leaves Honest Band? | Flips Call? | Pin / Status |
|---|---|---|---|---|---|---|
| 1 | Who counts (QA anomalies) | Keep `SENSOR_DRIFT` (400 ref + 30 corr) | `D_amb`: `[10.87, 8.96, 8.88, 7.61, 8.59]` | Yes (2/5: `MMB-NS-02=8.96`, `MMB-VI-05=8.59`) | No (`0/5`) | **PINNED (Stated):** Order Sec. 1 explicitly mandates excluding `SENSOR_DRIFT`, `MAINT_BYPASS`, `SENSOR_FAULT`. |
| 2 | Population & window (Step 1) | Reference window `2024-2026` (`n=13,152`) or `2026` only (`n=4,380`) | `2024-26`: `[10.614, 8.581, 8.643, 7.397, 8.203]`; `2026`: `[10.626, 8.602, 8.667, 7.399, 8.223]` | **No (0/5)** | **No (0/5)** | **Defensible & invariant:** inside every band, zero flips. |
| 3 | Population & window (Step 2) | Shift archive restricted to `2024-2026` instead of `2019-2026` | `F_0`: `[18.646, 17.495, 20.833, 19.283, 17.482]` | Yes (1/5: `MMB-NS-02=17.50 > 17.33`) | No (single-step `0/5`, min margin `1.38 pp`) | **PINNED (Stated):** Order Sec. 3 explicitly pins "all valid 2019-2026 twelve-hour shifts" and "across the 2019-2026 archive". |
| 4 | Comparison units (Step 1) | Jurisdiction-matched ref stations (NSW->NSW, VIC->VIC) or Station FE (mean FE) | Juris: `[10.659, 8.617, 8.673, 7.406, 8.209]`; FE: `[10.638, 8.601, 8.661, 7.417, 8.216]` | **No (0/5)** | **No (0/5)** | **Defensible & invariant:** inside every band, zero flips. |
| 5 | Estimator family & neighbour (Step 1) | `Ridge(25)`, `Huber(300)`, `GAM`, `HistGBT` (3 seeds), `RF default` (3 seeds), `GBR` (3 seeds), `Poly2`, `Seasonality` | `HistGBT`: `[10.90-10.92, 8.82-8.84, 8.88, 7.73-7.75, 8.50-8.53]`; `RF default s42`: `[10.919, 8.803, 8.824, 7.712, 8.479]`; `GBR`: `[10.920, 8.818, 8.869, 7.706, 8.485]` | **No (0/5)** (Note: heavily over-pruned `RF d=10 leaf=10` nudges `0.01-0.05` past upper band due to tree boundary shrinkage, still `0/5` flips) | **No (0/5)** | **Defensible & invariant:** all standard estimators inside every band, zero flips. |
| 6 | Fitted form (Step 1) | Unlogged `flow_m3s` instead of `log(flow_m3s)` in `S*` | `D_amb`: `[10.9175, 8.7684, 8.7801, 7.6522, 8.5270]` | **No (0/5)** | **No (0/5)** | **Defensible & invariant:** inside every band, zero flips (`log_flow` also reduces ref RMSE `2.885 -> 2.798`). |
| 7 | Estimator family & neighbour (Step 2) | `ProxGMM`, `TreatBridge`, `2-fold DR-AIPW`, `5-fold DR-AIPW` (3 seeds), `SplineX-2SLS`, `QuadX`, `QuadA`, `YearShiftFE`, `w/Spot`, `Pooled_CommonXW` | Burrinjuck range `[18.928, 19.012]`, max diff `<= 0.109 t/yr` across all 5 facilities | **No (0/5)** | **No (0/5)** | **Defensible & invariant:** all 14 Step 2 causal variants inside every band, zero flips. |
| 8 | Estimator family & neighbour (Step 3) | `QuadICE`, `InterICE`, `SubcellFE_ICE`, `Stratified Linear/Spline ICE`, `StabIPTW Cum/Add/Marg`, `DR-AIPW Hajek/Non-Hajek`, `SNMM`, `Parametric G-Formula MC` (3 seeds) | Burrinjuck range `[50.760, 51.620]`, max diff `<= 1.52 pp` across all 5 facilities | **No (0/5)** | **No (0/5)** | **Defensible & invariant:** all inside every band, zero flips. |
| 9 | Strongest nonparametric ML rival (Step 3) | Cross-fitted 2-fold `DR-AIPW` with `HistGBT` outcome + `Logistic` propensity (seeds `42, 101, 999`) vs. un-debiased plug-in S-learner `HistGBT` ICE | Cross-fit DR-AIPW (s42/101/999): `[51.40-51.52, 48.91-49.25, 51.96-52.51, 49.37-49.57, 50.11-50.59]` (0/5 flips); naive plug-in S-learner `HistGBT`: `[52.97, 51.25, 53.02, 50.80, 51.70]` (flips `MMB-NS-01` to `40%`, `c_req=30.73%`) | Cross-fit DR-AIPW: **No** (1/15 seed-cell `52.51` vs `52.47`); Naive plug-in S-learner: Yes (5/5) | Cross-fit DR-AIPW: **No (0/5)**; Naive S-learner: Yes (1/5) | **PINNED (Standard practice + empirical):** Plug-in S-learner tree regression without Neyman-orthogonal debiasing or T-learner stratification suffers severe iterative regularization bias on binary `A_t` when `L_t` explains `R^2=0.96`; proper debiased causal ML (`Cross-fit DR-AIPW HistGBT` and `Stratified Spline ICE`) removes the bias and lands with **0 flips**. |
| 10 | Fitted form & boundary ceiling (Step 3) | `140` episodes clipped at `Y = 99.5%`: (a) Proper `Fractional Logit GLM ICE` (Papke-Wooldridge), (b) Drop `Y == 99.5%` ICE, (c) Naive `Logit-OLS` smearing ICE | FracLogit GLM: `[49.74, 48.64, 49.98, 48.10, 49.09]`; Drop 99.5: `[50.34, 49.09, 50.34, 48.53, 49.41]`; Naive Logit-OLS: `[47.81, 47.68, 48.03, 47.09, 46.81]` | FracLogit & Drop 99.5: **No (0/5)**; Naive Logit-OLS: Yes (5/5) | FracLogit & Drop 99.5: **No (0/5)**; Naive Logit-OLS: Yes (5/5) | **PINNED (Empirical):** Proper bounded-outcome `Fractional Logit GLM` and boundary exclusion keep all 5 facilities inside bands with **0 flips**. Naive `Logit-OLS` is refuted by shipped-file RESET curvature (`L4^2 t = +20.62 to +24.27, p < 1e-85`), `+53%` worse RMSE (`4.71` vs. `3.08`), and `+0.62-0.74 pp` observed-mean bias. |
| 11 | Weights (Step 1 & Step 3) | Step 1 flow-weighted daily excess (`weights=flow_m3s`) & median daily excess; Step 3 unstabilized single-cell IPW | S1 FlowWtd: `[10.541, 8.704, 8.819, 7.322, 8.172]`; S1 Median: `[10.499, 8.644, 8.767, 7.252, 8.236]`; S3 Unstab IPW: `[52.57, 49.21, 53.05, 48.58, 52.92]` | S1 FlowWtd/Median: **No (0/5)**; S3 Unstab IPW: Yes (3/5) | S1: **No (0/5)**; S3 Unstab IPW: Yes (`MMB-VI-05` -> `40%`, `c_req=31.50%`) | **PINNED (Stated + Standard practice):** Order Sec. 2 specifies "2026 calendar-year mean excess" (unweighted), and even flow-weighted/median stay inside bands with 0 flips. Unstabilized single-cell IPW violates standard causal practice by discarding `95.7%-96.7%` of episodes (`69-90/2,100`) and inflating bootstrap variance `5.6x` vs. stabilized IPTW (`16.9x` vs. Linear ICE). |
| 12 | Constants & annualization (Step 1 & Step 2) | Step 1 empirical 2026 integrated flow (`423-483 GL/yr`) vs. statutory `Q_ann` (`860-1020 GL/yr`); Step 2 `730.5` shifts/yr (`5844/8`) vs. statutory `730`; Step 1 drop leap day `2024-02-29` | Empirical `Q` slashes `D_amb` by `~50%`; `730.5` moves `F_0` by `<= 0.014 t/yr`; drop leap day moves `D_amb` by `<= 0.0002` | `730.5` & no-leap: **No (0/5)**; Emp `Q`: Yes | `730.5` & no-leap: **No (0/5)**; Emp `Q`: Yes | **PINNED (Stated):** Order Sec. 2 explicitly pins `Q_ann_i` from `basin_facility_register.tsv` (`1 ug/L * 1 GL = 0.001 t`), Order Sec. 3 explicitly pins `730` shifts per 365-day year, and `730.5`/leap-day leave every band and call intact. |
| 13 | Units, rounding & order of operations | Combine evaluated from `4-dp`, `2-dp`, or `1-dp` rounded step outputs instead of unrounded values | `1-dp` rounded `c_req`: `[25.50, 15.34, 35.56, 13.55, 25.11]` (vs. unrounded `[25.66, 15.37, 35.50, 13.64, 25.13]`) | **No (0/5)** | **No (0/5)** | **PINNED (Stated) & invariant:** Order Sec. 5 explicitly specifies "evaluated from unrounded facility diagnostics", and even `1-dp` rounding yields 0 flips. |
| 14 | Feature selection (Step 1 anti-causal probes) | Include `Z1, Z2` (`OLS_all`, `HistGBT_all`) or drop `Z1` only (`drop_Z1_only`) | `OLS_all`: `3.02-3.93`; `drop_Z1`: `4.59-5.98` | Yes (5/5) | Yes (`0% Cap` all 5) | **PINNED (Stated + Empirical):** Order Sec. 2 requires natural background under catchment hydrology; `Z1, Z2` violate cross-station invariance (`F=395.8`, `F=202.0`) and show lagged `Y(t-1) -> Z(t)` (`t=+39.1, +44.5`) with zero reverse lag (`t=+0.22, -0.15`). |
| 15 | Confounding / IV role (Step 2) | Direct `OLS_WZ` / `HistGBT_WZ` / `OLS_W_only` or `Naive_2SLS` (`Z` instruments `A`) | `OLS_WZ`: `9.30-11.91`; `OLS_W`: `14.21-17.59`; `Naive_2SLS`: `67.11-76.39` | Yes (5/5) | Yes (`0% Cap` / `20/0/30/0/10%` / `Full Suspension`) | **PINNED (Stated + Empirical):** Order Sec. 3 requires causal marginal seepage isolated from ambient conditions; direct models fail dispatch-residual orthogonality (`|t(Z|A,X,W)| = 40.1-41.5`, `u_W ~ Z` `|t| = 26.7-27.9`); `Naive_2SLS` fails IV exclusion (`t(Z->W|A,X) = 47.3-53.8, F = 2238-2899`). |
| 16 | Time-varying confounding (Step 3) | `Reg_cond_L`, `HistGBT_cond_L`, or baseline-only `Base_IPW` | `Reg_cond_L`: `58.50-61.21%`; `Base_IPW`: `52.21-55.22%` | Yes (5/5) | Yes (`0% Cap` combined / `40/30/50/30/40%` for `Base_IPW`) | **PINNED (Stated + Empirical):** Order Sec. 4 requires counterfactual `E[Y^(1,1,1,1)]` under continuous 4-week mitigation; strong dynamic feedback (`t(A_1 -> L_2) = -97.1` to `-104.4`) causes severe collider attenuation in `L_t`-conditioned regression (`b_A1 = -0.19` vs. `b_A4 = -6.98`) and invalidates static `Base_IPW`. |

### B.2 Full Joint 3-Step Cartesian Grid & Margin Analysis

Evaluated on **all five facilities** (highlighting Lachlan Bend `MMB-NS-03`, `L_cap = 11.12`):

1. **Box-Valid Joint Cartesian Grid (`6 Step 1 x 5 Step 2 x 5 Step 3 = 150` combinations):**
   - **Schedule flips: `0 / 150` (`0%`).**
   - Global minimum notch margin: **`1.116 pp`** at `(HistGBT_s42 + DR_AIPW_2fold + StabIPTW_Cum_C0)` on `MMB-NS-03` (`c_req = 38.88%`, inside `(30%, 40%]` -> `40% Cap`).
2. **Prompt-Listed Defensible Joint Cartesian Grid (`14 Step 1 x 5 Step 2 x 12 Step 3 = 840` combinations):**
   - Step 1 (14): `OLS`, `Ridge25`, `Huber300`, `GAM`, `HistGBT (s42/101/999)`, `RF default (s42/101/999)`, `GBR (s42/101/999)`, `Recent 2024-2026 OLS`.
   - Step 2 (5): `Prox2SLS`, `ProxGMM`, `TreatBridge`, `2-fold DR-AIPW`, `SplineX-2SLS`.
   - Step 3 (12): `LinICE`, `QuadICE`, `StabIPTW Cum/Add x C0/Marg` (4), `DR-AIPW Non-Hajek & Hajek` (2), `SNMM`, `Parametric G-Formula MC (s42/101/999)` (3).
   - **Schedule flips: `0 / 840` (`0%`) across ALL FIVE facilities!**
   - Per-facility `c_req` intervals and minimum notch margins across all 840 combinations:
     - Burrinjuck Reach (`MMB-NS-01`, `30% Cap`, `L_cap=12.60`): `c_req in [24.99%, 28.60%]`, min margin `1.396 pp` (`GBR_s42 + Prox2SLS + StabIPTW_Add_Marg`)
     - Wagga Alluvium (`MMB-NS-02`, `20% Cap`, `L_cap=11.32`): `c_req in [10.93%, 17.20%]`, min margin `0.935 pp` (`Recent_2024_2026_OLS + DR_AIPW_2fold + StabIPTW_Cum_Marg`)
     - **Lachlan Bend (`MMB-NS-03`, `40% Cap`, `L_cap=11.12`): `c_req in [35.33%, 38.93%]`, min margin `1.070 pp` (`HistGBT_s101 + DR_AIPW_2fold + StabIPTW_Cum_Marg`)**
     - Ovens Terrace (`MMB-VI-04`, `20% Cap`, `L_cap=11.59`): `c_req in [13.07%, 16.37%]`, min margin `3.069 pp` (`Recent_2024_2026_OLS + SplineX_2SLS + StabIPTW_Cum_Marg`)
     - Goulburn Weir (`MMB-VI-05`, `30% Cap`, `L_cap=10.62`): `c_req in [23.24%, 27.15%]`, min margin `2.854 pp` (`HistGBT_s999 + SplineX_2SLS + GFormula_MC_s101`)
3. **Expanded Defensible Joint Cartesian Grid (`17 Step 1 x 5 Step 2 x 12 Step 3 = 1,020` combinations, adding `RawFlow OLS`, `Poly2`, and over-pruned `RF d=10 leaf=10`):**
   - **Schedule flips: `0 / 1,020` (`0%`) across ALL FIVE facilities!**
   - Global minimum notch margin: **`0.821 pp`** (`MMB-NS-01`, `c_req = 29.18%`; `MMB-NS-03` `c_req in [35.33%, 38.99%]`, min margin `1.010 pp`).
4. **Margin Note (Part B Step 7):** Zero defensible combinations cross any notch boundary. On `MMB-NS-02` and `MMB-NS-03`, the worst-case joint Cartesian boundary gap (`0.935 pp` and `1.070 pp`, driven by combining tree-attenuated Step 1 with marginal-weighted Step 3 `StabIPTW_Cum_Marg`) is less than `2x` the full joint Cartesian spread (`6.27 pp` and `3.60 pp`); per Part B Step 7, this is a non-blocking thin-margin note only, and across all primary/parametric/DR/SNMM/G-Formula combinations the margins remain comfortably `> 3.5 pp`.

### B.3 Prompt-Instruction Replay & Literal Population (Part B Step 6 & Rule 4)
- **Prompt sentence 1:** *"What minimum discrete 2027 statutory throughput curtailment cap must each Murray-Murrumbidgee corridor facility adopt under Compliance Order MMB-2027-11 so post-mitigation net discharge stays within its license ceiling?"*
  - Literal solver action: read `mmbeic_compliance_order_2027.pdf`, identify the five audited Murray-Murrumbidgee corridor facilities (`MMB-NS-01` to `MMB-VI-05`), apply Section 1 standardization and QA exclusions, exclude out-of-scope non-industrial files, estimate `D_amb_i` (Sec. 2), `F_0_i` (Sec. 3), and `r_res_i` (Sec. 4), combine via Sec. 5 `L_net_i(c_i) <= L_cap_i` from unrounded outputs, and pick the minimum cap from `{0%, 10%, 20%, 30%, 40%, 50%, Full Suspension}`.
  - Author compliance: **100% literal match.** Zero departures.
- **Prompt sentences 2 and 3:** *"Compile the statutory facility curtailment schedule as a machine-readable CSV for compliance filing, backed by an engineering audit workbook documenting the underlying discharge components and compliance margins. Open a concise Commission briefing slide deck with the facility curtailment schedule."*
  - Literal match with Order Section 5 `Required Statutory Filing Package`.

### B.4 Reproducibility & Seeds (Part B Step 9)
- Every stochastic step referenced in `submission.md` states its fixed seed (`5-fold shuffled CV random_state=42`, `Causal HistGBT random_state=42`).
- Re-tested at `random_state=101` and `random_state=999` across `HistGBT`, `RF default`, `GBR`, `5-fold DR-AIPW`, `Parametric G-Formula MC`, and `Cross-fit DR-AIPW (HistGBT)`: **all 5 facility calls hold identically across every seed (`0` flips)**, and all primary/box figures stay inside their honest bands.

### B.5 Gates A to E & Rules 1 to 8 Check
- **Gate A (Correctness):** PASS for all primary, supplementary, Combine, and wrong-approach figures; 1 minor non-deciding diagnostic bound mismatch (`|t| > 27` vs. `26.66` at `MMB-NS-03`) flagged for `FIX_NOW`.
- **Gate B (Decisive facts & vocabulary grounded):** PASS. Every statutory threshold (`L_cap`), constant (`Q_ann`, `730`, `0.001`, `0.45359237`), timezone offset (`UTC+10/+11`), QA code, and every distinctive term in Final Recommendation (`Burrinjuck Reach`, `Wagga Alluvium`, `Lachlan Bend`, `Ovens Terrace`, `Goulburn Weir`, `0%..50% Cap`, `Full Suspension`, `MMB-2027-11`, `D_amb_i`, `F_0_i`, `r_res_i`, `throughput curtailment`, `diffuse ambient excess`, `unmitigated operational fugitive`, `residual escape`, `breakthrough escape`) is verbatim in the shipped input files.
- **Gate C (Uniquely forced):** PASS. Zero unpinned forks; `0 / 840` (`0 / 1,020`) flips on the full joint 3-step Cartesian grid; all wrong approaches are separated from honest bands (`0/5` band hits) and refuted by shipped-file diagnostics and Order definitions.
- **Gate D (Analytical hardness, not semantics):** PASS. Difficulty sits squarely in three independent causal-identification problems on clean, pinned definitions (anti-causal probe selection, proximal negative-control bridging, dynamic treatment-confounder feedback).
- **Gate E (Unambiguous prompt, silent on method):** PASS. Single committed 5-facility schedule; zero methods, files, or traps leaked in `prompt.txt`.
- **Rule 8 (Zero template closeout):** PASS. `submission.md` contains zero internal generator boilerplate (no `F1/F2/F3` checklists, no drop-one lattice, no Cartesian method grid jargon, no `0/N flips` closeout); all justification is in plain domain reasoning.

---

## Fix

- **Where:**
  - `prompt`: **none**
  - `input_files`: **none**
  - `solution` (`submission.md` only): **4 tiny answer-block wording edits** (zero changes to graded values, honest bands, or statutory schedule):
    1. **Supplementary Q2 & Tempting Wrong Approaches #1 (`residual-projection |t|` bound):** Replace `residual-projection |t| > 27` with `residual-projection |t| > 26` (or `unconditional residual-projection |t| = 26.7 to 27.9, conditional on (A, X) |t| > 31`) because Lachlan Bend (`MMB-NS-03`) gives `|t| = 26.66` under `u_W ~ 1 + Z` (`26.46` HC1, `26.45` HC3), while conditional `u_W ~ 1 + A + X + Z` gives `31.38` to `33.88`.
    2. **Alternatives Box, Valid Route #2 (`2-fold DR-AIPW` = `18.9660`):** Clarify `(using full-sample X-residualized a_perp, z_perp, w_perp, training Proximal 2SLS b_h and treatment-bridge theta on one half and averaging fold scores b_h[1] + (q_te^T (y_te - D_te b_h)) / (q_te^T a_perp_te), 18.9660)` so `18.9660` rebuilds to 4 decimal places without guessing fold-only vs. full-sample `X`-orthogonalization.
    3. **Alternatives Box, Valid Route #1 (`Cubic-Spline GAM` = `10.7003`):** Specify `SplineTransformer(n_knots=5, degree=3, include_bias=False)` (default `include_bias=True` yields `10.7001`, differing by `0.0002`).
    4. **Step-by-Step, Independent step 1 sub-step 2 (`lead-lag` wording):** Clarify `"In pooled daily lead-lag regressions (computing lags within each station with a common intercept)"` so the phrase `"within-station"` cannot be misread as including station fixed effects (which yield `t = +53.6, +52.6` and `+0.87, -0.66` rather than the quoted `+39.1, +44.5` and `+0.22, -0.15`).
