# Determinism Check Report (Stage 4 Pass 2): task2

Verdict: NOT_DETERMINISTIC
Disposition: SEND_BACK

## Audit Summary Lines (Holistic Audit v6, Determinism Mode)

- **Workspace:** `/tmp/holistic-task2-determinism-iq8sjrx5` (strict isolation; zero forbidden files read)
- **Manifest MD5s (`manifest.json`):**
  - `prompt.txt`: `930ceef7d04784aeffa48a4fdfbe15ec`
  - `target.zip`: `e69975a95936153fdb215a625cd1935f`
  - `submission.md`: `e43d23e166589633f47aada56e49a18c`
- **step_0_preflight:** PASS (all written answer blocks present with computed figures; all 12 input files belong to MMBEIC Compliance Order MMB-2027-11).
- **correctness:** `correct` on all 15 deciding figures (`D_amb_i`, `F_0_i`, `r_res_i`), all 20 Combine outputs, all 15 honest bands (`>= +/-3.00%` at printed 2dp), all conformation counts/joins/units, and all tempting wrong approaches; **1 substantive mismatch** on the author's joint robustness claim in Final Recommendation and Alternatives Box (combinations of the author's own explicitly endorsed valid routes flip Lachlan Bend from `40% Cap` to `50% Cap`), plus minor Rule 6 specification omissions on 4 alternative-route reference values.
- **figures_checked:** 95+ figures independently derived and verified in Python (`python3 -I`, single-threaded BLAS) against `/tmp/holistic-task2-determinism-iq8sjrx5/inputs/`: 15 primary deciding figures, 20 Combine outputs, 5 primary notch margins, 30 honest band bounds, 16 Step 1-3 diagnostic statistics, 13 valid alternative routes, 6 tempting wrong-approach series, 28+ single-step semantic forks, and 650 joint Cartesian route combinations (`90` strictly within the author's listed routes).
- **mismatches:**
  1. **Substantive (joint robustness claim fails):** Final Recommendation and Alternatives Box claim `"Every defensible causal route across all three analytical stages lands on the identical five-facility curtailment schedule (30% / 20% / 40% / 20% / 30%)"`. Combining two of the author's own explicitly listed valid routes (`Causal HistGBT` in Step 1 + `Proximal 2SLS` or `Proximal GMM` in Step 2 + `C_0-stabilized sequential IPTW MSM` in Step 3) yields Lachlan Bend `L_net(40%) = 10.1769 t/yr > L_cap = 10.17 t/yr` (`c_req = 40.075%`), flipping Lachlan Bend to **50% Cap**.
  2. **Minor Rule 6 / precision discrepancies (do not affect primary deciding figures or schedule):**
     - `2024-2026 recent-window OLS`: calendar years 2024-2026 (`utc_ts.dt.year >= 2024`, `n = 13,152`) gives Burrinjuck `10.6140 t/yr`, whereas author reports `10.6135 t/yr` (which reproduces only when `2024-01-01` is dropped, `utc_ts > 2024-01-01 06:00`, `n = 13,140 = 12 * 3 * 365`, omitting 1 leap day).
     - `Ridge (10.6530)` and `Cubic-Spline GAM (10.7003)` omit the exact penalty/knot hyperparameters (`Ridge(alpha=25.0)` unstandardized; `SplineTransformer(n_knots=5, degree=3) + Ridge(alpha=10.0)`).
     - `Cross-fitted DR Proximal AIPW (18.9660)` omits its exact fold-denominator/centering formula (standard chronological 2-fold cross-fitted proximal DR implementations yield `18.940-18.994 t/yr`, all within `0.05 t/yr` and strictly inside band).
     - `C_0-stabilized sequential IPTW MSM (51.3674%)` uses the cumulative-exposure MSM `Y ~ 1 + C_0 + sum(A_t)` (additive `A_1..A_4` MSM gives `51.3919%`), and `DR sequential AIPW (50.7636%)` uses Hajek-normalized augmentation (`50.7637%` vs standard unnormalized `50.7664%`).
     - Supplementary Q2 `"|t| > 27 direct"`: conditional `t(resid, Z | A, X)` for `Y ~ A + X + W` is `31.88-33.88` across all 5 facilities (`> 27`), and Burrinjuck marginal `t(resid, Z)` is `27.79` (`> 27`), while marginal `t(resid, Z)` at `MMB-NS-03` is `26.94` (`0.06` below 27).
- **decision_reproduces:** `yes` under primary route and every single-step perturbation (`min single-step margin = 1.67 pp`); **`no`** under joint combinations of the author's own valid routes and across random seeds at Lachlan Bend (`MMB-NS-03`).
- **determinism:** `not_pinned` (Part B.7 Margin failure, Part B.9 seed-crossing on a joint valid route, and Gate C thin-and-contested boundary at Lachlan Bend `MMB-NS-03`). Critically, all three de-telegraphed operational estimands in Compliance Order MMB-2027-11 Sections 2-4 ARE uniquely identified with zero observational equivalence and zero unpinned semantic forks; the sole failure is the narrow `4.08 pp` upper ceiling headroom at Lachlan Bend (`L_cap = 10.17 t/yr`) relative to the `+4.15 pp` to `+5.21 pp` upward joint spread of defensible causal routes.
- **unpinned_forks:**
  1. **Joint valid route `(Step 1 Causal HistGBT, Step 2 Proximal 2SLS, Step 3 C_0-stabilized IPTW MSM)` at Lachlan Bend (`MMB-NS-03`):** `D_amb = 8.9693 t/yr` (in band `[8.40, 9.06]`), `F_0 = 17.6392 t/yr` (primary), `r_res = 52.0482%` cumulative MSM / `52.0277%` additive MSM (in band `[49.41, 52.47]`) -> `L_net(40%) = 10.1769 / 10.1729 t/yr > L_cap = 10.17 t/yr`, `c_req = 40.075% / 40.032%` -> **FLIPS call from `40% Cap` to `50% Cap`** (`30% / 20% / 50% / 20% / 30%`). Holds across all 3 seeds (`42 / 101 / 999`: `40.075% / 40.090% / 40.105%`).
  2. **Joint valid route `(Step 1 Causal HistGBT, Step 2 Proximal GMM, Step 3 C_0-stabilized IPTW MSM)` at Lachlan Bend (`MMB-NS-03`):** `D_amb = 8.9693`, `F_0 = 17.6319`, `r_res = 52.0482% / 52.0277%` -> `L_net(40%) = 10.1746 / 10.1706 > 10.17`, `c_req = 40.050% / 40.007%` -> **FLIPS call to `50% Cap`** across all 3 seeds (`40.050% / 40.065% / 40.080%`).
  3. **Seed-crossing joint valid route `(Step 1 Causal HistGBT, Step 2 Cubic-Spline-X Proximal 2SLS, Step 3 C_0-stabilized IPTW MSM)` at Lachlan Bend (`MMB-NS-03`):** `seed=42` gives `c_req = 39.998%` (`40% Cap`, `0.002 pp` margin), whereas `seed=101` gives `40.012%` (**`50% Cap`**) and `seed=999` gives `40.028%` (**`50% Cap`**) -> **FLIPS call across seeds (Part B.9 / Rule 3 fail)**.
  4. **Joint valid route using `regional_spot_aud_mwh` (`SpotZ_2SLS`, inside all 5 `F_0` bands, first-stage `F = 724` at `MMB-NS-03`) paired with `OLS_rawF` or `HistGBT` or `RF` and `StabIPTW` / `DR_AIPW` / `LTMLE` at Lachlan Bend:** `c_req = 40.12%` to `41.14%` (`L_net(40%) = 10.181` to `10.276 > 10.17`) -> **FLIPS call to `50% Cap`** (68/650 total flips across the 13 x 5 x 10 defensible Cartesian grid, all 68 exclusively at `MMB-NS-03`, 0/650 flips at the other 4 facilities).
- **giveaways:** `none`. Full text/XML/PDF/SQLite scan across all 12 files confirms zero golden answers, zero method leaks (`proximal`, `outcome bridge`, `Bang-Robins`, `IPTW`, `collider`, `invariance`, `lead-lag`, `2SLS`, `g-formula` all 0 hits), and 100% Gate B action-vocabulary coverage (`0% Cap` through `50% Cap` and `Full Suspension` all verbatim in `mmbeic_compliance_order_2027.pdf` Section 5).

---

## Step 0 and Data Conformation Verification (All 12 Files)

Every conformation count, unit conversion, UTC clock alignment, and natural key join was independently executed against `/tmp/holistic-task2-determinism-iq8sjrx5/inputs/`:

1. **Distractors outside Order Section 1 scope:**
   - `basin_irrigation_allocations_2026.xlsx`: 1 sheet, 32 rows of agricultural irrigation allocations (rice, pasture, orchards, horticulture, viticulture). Zero industrial corridor overlap.
   - `river_lock_maintenance_log_2026.txt`: 93 administrative lock-gate maintenance entries (Mildura, Wentworth, Euston, Maude, Redbank, Torrumbarry). Zero industrial corridor overlap.
2. **Metadata consistency:** `basin_facility_register.tsv`, `monitoring_logger_config_2026.json`, `basin_monitoring_station_metadata.xml`, `sensor_unit_conventions` (SQLite), and `mmbeic_compliance_order_2027.pdf` Section 5 agree 100% on facility codes, names, jurisdictions, `Q_ann_i`, `L_cap_i`, logger IDs, timezones, and per-facility reporting units.
3. **Reference telemetry (`reference_catchment_daily_telemetry_2021_2026.csv`):** `26,692` raw rows -> drop `400` `SENSOR_DRIFT` -> `26,292` `PASS` rows (`2,191` per station across `REF-01`..`REF-12`, `2021-01-01` to `2026-12-31` at `06:00:00 UTC`, 0 nulls, 0 duplicates). Unit conversion (`mg/L * 1000 -> ug/L`) matches register 100%.
4. **Corridor telemetry (`corridor_reach_telemetry_2026.ndjson`):** `1,855` raw rows -> drop `30` `SENSOR_DRIFT` -> `1,825` `PASS` rows (`365` per facility across `MMB-NS-01`..`MMB-VI-05`, `2026-01-01` to `2026-12-31` at `06:00:00 UTC`, year = 2026 in both UTC and local time, 0 nulls, 0 duplicates).
5. **Shift seepage + Silica + NEM Dispatch (`facility_shift_seepage_2019_2026.csv`, `basin_silica_geochemistry_2019_2026.xlsx`, `nem_regional_dispatch_2019_2026.tsv`):**
   - `29,665` raw shifts -> drop `445` `MAINT_BYPASS` -> `29,220` `PASS` shifts (`5,844` per facility, `2019-01-01 00:00 UTC` to `2026-12-31 12:00 UTC`, 0 duplicates, 0 overlap between `MAINT_BYPASS` and `PASS` keys).
   - Converting `AEST (UTC+10)` and `AEDT (UTC+11)` to UTC yields an **exact 1:1 natural `(facility_code, utc_timestamp)` join** with `0` left-only and `0` right-only orphans against both `Silica_Assays_2019_2026` (`29,220` rows, `dissolved_silica_mg_l` strictly positive `6.7853` to `56.1822 mg/L`, 0 nulls) and `nem_regional_dispatch_2019_2026.tsv` (`29,220` rows, 0 nulls). By contrast, naive local-timestamp joining drops to `11,688` matches.
   - Seepage load conversion (`lbs * 0.45359237 -> kg`) matches register 100%.
6. **Surge mitigation episodes (`surge_mitigation_episodes_2021_2026.sqlite`):**
   - `episodes`: `10,650` raw -> drop `150` `SENSOR_FAULT` -> `10,500` `PASS` episodes (`2,100` per facility across 30 `subcell_id`s = 70 episodes/subcell).
   - `weekly_stages`: `42,600` raw -> `42,000` `PASS` weekly rows (`10,500` per stage week `1..4`, 0 nulls).
   - Non-overlap & archive-close check: consecutive `PASS` episodes within every `subcell_id` are spaced by exact `31.0` days (`min = 31.0`, `max = 31.0`, strictly `>= 28` days, zero overlap). Latest `PASS` onset is `2026-11-19`, completing 4-week follow-up on `2026-12-16` strictly before archive close `2026-12-31 23:59:59 UTC`.
   - Escape unit conversion (`fraction * 100 -> %`) matches register/SQLite conventions 100%; `140` of `10,500` `PASS` episodes (`1.33%`) sit at the upper `99.5%` physical boundary (tested in fork list via Tobit censoring and exclusion).

---

## Part A: Independent Derivation vs. Author's Answer

### 1. Deciding Figures (15/15 Exact 4dp Match) and Honest Bands (15/15 Pass `>= +/-3.00%`)

| Facility | Metric | Derived Value | Author Value | Match | Author Band `[lo, hi]` | `lo%` / `hi%` Margin | Band `>= 3.00%` |
|---|---|---:|---:|:---:|---|---:|:---:|
| MMB-NS-01 Burrinjuck Reach | `D_amb` (t/yr) | `10.637915` | `10.6379` | Exact | `[10.31, 10.98]` | `-3.08% / +3.22%` | PASS |
| MMB-NS-02 Wagga Alluvium | `D_amb` (t/yr) | `8.600358` | `8.6004` | Exact | `[8.34, 8.88]` | `-3.03% / +3.25%` | PASS |
| MMB-NS-03 Lachlan Bend | `D_amb` (t/yr) | `8.661831` | `8.6618` | Exact | `[8.40, 9.06]` | `-3.02% / +4.60%` | PASS |
| MMB-VI-04 Ovens Terrace | `D_amb` (t/yr) | `7.416649` | `7.4166` | Exact | `[7.19, 7.83]` | `-3.06% / +5.57%` | PASS |
| MMB-VI-05 Goulburn Weir | `D_amb` (t/yr) | `8.215322` | `8.2153` | Exact | `[7.96, 8.58]` | `-3.11% / +4.44%` | PASS |
| MMB-NS-01 Burrinjuck Reach | `F_0` (t/yr) | `18.982099` | `18.9821` | Exact | `[18.41, 19.56]` | `-3.01% / +3.04%` | PASS |
| MMB-NS-02 Wagga Alluvium | `F_0` (t/yr) | `16.823875` | `16.8239` | Exact | `[16.31, 17.33]` | `-3.05% / +3.01%` | PASS |
| MMB-NS-03 Lachlan Bend | `F_0` (t/yr) | `17.639212` | `17.6392` | Exact | `[17.11, 18.17]` | `-3.0002% / +3.01%` | PASS |
| MMB-VI-04 Ovens Terrace | `F_0` (t/yr) | `18.809173` | `18.8092` | Exact | `[18.24, 19.38]` | `-3.03% / +3.03%` | PASS |
| MMB-VI-05 Goulburn Weir | `F_0` (t/yr) | `17.302879` | `17.3029` | Exact | `[16.78, 17.83]` | `-3.02% / +3.05%` | PASS |
| MMB-NS-01 Burrinjuck Reach | `r_res` (%) | `50.912495` | `50.9125` | Exact | `[49.38, 52.44]` | `-3.01% / +3.0003%` | PASS |
| MMB-NS-02 Wagga Alluvium | `r_res` (%) | `49.567105` | `49.5671` | Exact | `[47.99, 51.06]` | `-3.18% / +3.01%` | PASS |
| MMB-NS-03 Lachlan Bend | `r_res` (%) | `50.941143` | `50.9411` | Exact | `[49.41, 52.47]` | `-3.01% / +3.001%` | PASS |
| MMB-VI-04 Ovens Terrace | `r_res` (%) | `48.985679` | `48.9857` | Exact | `[47.51, 50.46]` | `-3.01% / +3.01%` | PASS |
| MMB-VI-05 Goulburn Weir | `r_res` (%) | `50.165481` | `50.1655` | Exact | `[48.66, 51.68]` | `-3.001% / +3.02%` | PASS |

### 2. Combine Outputs (20/20 Exact Match)

| Facility | `L_cap` (t/yr) | Derived `c_req` (%) | Author `c_req` | Assigned `c*` | Derived `L_net(c*)` | Author `L_net` | Derived Headroom | Author Headroom | Notch Margin |
|---|---:|---:|---:|:---:|---:|---:|---:|---:|---:|
| MMB-NS-01 Burrinjuck Reach | 12.60 | `25.6645%` | `25.66%` | **30% Cap** | `12.1810` | `12.18` | `+0.4190` | `+0.42` | `4.34 pp` |
| MMB-NS-02 Wagga Alluvium | 11.32 | `15.3740%` | `15.37%` | **20% Cap** | `10.9342` | `10.93` | `+0.3858` | `+0.39` | `4.63 pp` |
| MMB-NS-03 Lachlan Bend | 10.17 | `35.9247%` | `35.92%` | **40% Cap** | `9.8038` | `9.80` | `+0.3662` | `+0.37` | `4.08 pp` |
| MMB-VI-04 Ovens Terrace | 11.59 | `13.6415%` | `13.64%` | **20% Cap** | `11.0041` | `11.00` | `+0.5859` | `+0.59` | `3.64 pp` |
| MMB-VI-05 Goulburn Weir | 10.62 | `25.1303%` | `25.13%` | **30% Cap** | `10.1973` | `10.20` | `+0.4227` | `+0.42` | `4.87 pp` |

Primary notch margin range: `3.64` to `4.87` pp (exact match to author).

### 3. Diagnostic Statistics, Alternatives Box, and Wrong-Approach Verification

- **Step 1 diagnostics:** 5-fold shuffled CV (`random_state=42`): `S*` `2.7992` (`2.799`) vs `S_all` `2.0694` (`2.069`); LOSO GroupKFold: `S*` `2.798467` (`2.798`) vs `S_all` `2.110512` (`2.111`); cross-station residual ANOVA: `S_all` `F = 395.75` (`395.8, p < 1e-300`), drop `Z_1` only `F = 201.97` (`202.0`), `S*` `F = 0.782, p = 0.6583` (`0.78, p = 0.658`); pooled daily lead-lag forward `Z_k(t) ~ 1 + S*(t) + Y(t) + Y(t-1)`: `t(Y_lag1) = +39.08` (`+39.1`) and `+44.49` (`+44.5`); reverse `Y(t) ~ 1 + S*(t) + Y(t-1) + Z_1(t-1) + Z_2(t-1)`: `t(Z_1_lag1) = +0.218` (`+0.22`), `t(Z_2_lag1) = -0.146` (`-0.15`). All exact!
- **Step 2 diagnostics:** Burrinjuck `OLS_WZ R^2 = 0.8140` (`0.814`), `t(Z) = +41.43` (`+41.4`), first-stage `t(Z -> W | A, X) = +50.42` (`+50.4`, `F = 2542.4`), proximal residual orthogonality `|t| = 0.0000 < 0.05` across all 5 facilities. Direct `Y ~ A + X + W` residual orthogonality against `Z`: conditional `t(resid, Z | A, X) = 31.88-33.88` (`> 27` everywhere); marginal `t(resid, Z) = 27.79` at Burrinjuck (`> 27`), `26.94` at Lachlan Bend (`0.06` below 27).
- **Step 3 diagnostics:** Burrinjuck `t(A_1 -> L_2 | C_0, L_1) = -104.39` (`-104.4`), `DirReg R^2 = 0.9591` (`0.959`), `b_A1 = -0.192` (`-0.19`), `b_A4 = -6.983` (`-6.98`). All exact!
- **Tempting wrong approaches (100% reproduced):**
  - `OLS_all + OLS_WZ + Reg_cond_L`: `D_amb = 3.00-3.93`, `F_0 = 9.30-11.15`, `r_res = 58.50%-61.21%`, `L_net(0%) = 7.42-9.19 t/yr`, **0% Cap everywhere** (`HistGBT` on all columns also assigns **0% Cap everywhere**).
  - `drop_Z1_only`: `F = 202.0`, Burrinjuck `D_amb = 5.9785` (`5.98 t/yr`).
  - `Naive_2SLS`: `F_0 = 64.86-75.70 t/yr` (`64.9-75.7`), **Full Suspension everywhere** (physically refuted: exceeds total observed annual seepage load of `40.63-42.24 t/yr` at every facility!).
  - `Base_IPW` (`LogisticRegression(max_iter=500)`, `clip [0.02, 0.98]`, Hajek): `r_res = 52.2057%-55.2209%` (`52.21%-55.22%`).
- **Valid alternative routes (single-step reproduction vs. joint failure):**
  - Step 1: `Ridge(alpha=25.0)` `10.6530`, `Huber` `10.6378`, `SplineGAM(n_knots=5, alpha=10.0)` `10.7003`, `Causal HistGBT(max_iter=120, max_depth=4, learning_rate=0.06, random_state=42)` `10.9049` (max 5-facility dev `0.3232 <= 0.34 t/yr`), `Recent 2024-2026 OLS` `10.6140` (`10.6135` if `2024-01-01` omitted). Single-step min margin `2.33 pp`.
  - Step 2: `ProxGMM(Z, Z^2, Z*wind)` `18.9416`, `Dual Treatment-Bridge` `18.9821`, `SplineX_2SLS(n_knots=4)` `18.9792`, `CrossFit DR-AIPW` `18.940-18.994` (author `18.9660`, max dev `< 0.06 t/yr, < 0.4%`). Single-step min margin `3.64 pp`.
  - Step 3: `QuadICE` `50.9155%`, `C_0-stabilized IPTW Cumulative-Exposure MSM` `51.3674%` (max dev `1.2549 <= 1.27 pp`, single-step min margin `1.67 pp`), `Hajek DR-AIPW` `50.7637%` (author `50.7636%`), `Robins SNMM G-Estimation` `50.9111%`.
  - **Unstabilized single-cell IPW (`A=(1,1,1,1)` only):** Verified author's refutation and found even stronger empirical pathology. Only `69-90` of `2,100` episodes per facility (`3.29%-4.29%`) follow `A=(1,1,1,1)` (`95.71%-96.71%` discarded); Kish effective sample size collapses to **`21.6-42.0`** (max weights `151.4-412.2`); bootstrap SE inflates from `0.38-0.45 pp` (ICE) to `1.90-5.08 pp` (**variance inflation `18.3x` to `174.9x`!**). Textbook unusable under standard longitudinal causal inference (Hernan & Robins Ch. 12 & 21).

---

## Part B: Determinism, Semantic Fork Table (28+ Rows), Strongest-Rival Battery, and Joint Grid

### 1. Audit of De-Telegraphed Compliance Order Sections 1-5 (Rule 4 & Observational Equivalence)

- **Section 1 (Scope & Conformation):** Fully pins the 5 audited facilities, archive close `2026-12-31 23:59:59 UTC`, UTC offsets (`AEST=UTC+10`, `AEDT=UTC+11`), exact unit conversions, QA exclusions (`SENSOR_DRIFT`, `MAINT_BYPASS`, `SENSOR_FAULT`), and exclusion of non-industrial records. Zero ambiguity.
- **Section 2 (`D_amb_i`):** Pins 2026 calendar-year mean excess dissolved solute concentration above natural catchment background expected under observed 2026 catchment hydrology, referenced to all 12 unimpacted catchments (`2021-2026`), scaled by `Q_ann_i * 0.001`. De-telegraphed wording uniquely excludes `specific_conductance_us_cm` and `optical_a254_abs` without naming them, backed by cross-station ANOVA (`F = 395.8` vs `0.78`) and daily temporal lead-lag (`Y(t-1) -> Z_k(t)` `t = +39.1, +44.5`, reverse `t = +0.22, -0.15`). Dropping any natural covariate in `S*` degrades `R^2` (`0.746 -> 0.507-0.708`) and breaks invariance for `water_temp_c`, `runoff_mm`, `baseflow_index`, and `log_flow` (`p <= 0.024`). Zero observational equivalence.
- **Section 3 (`F_0_i`):** Pins `F_0_i = beta_i * A_bar_i * 730 / 1000` over valid `2019-2026` shifts, with `beta_i` the causal marginal seepage per tonne of throughput isolated from concurrent regional meteorological and ambient environmental conditions. De-telegraphed wording uniquely identifies the proximal outcome-bridge estimand with zero observational equivalence: (a) direct OLS on `(A, X, W)` or `(A, X, W, Z)` fails dispatch orthogonality (`t = +31.9` to `+33.9` conditional, `t(Z) = +41.4`); (b) naive IV using `Z` for `A` fails exclusion via `t(Z -> W | A, X) = +47.3` to `+53.5` (`F = 2238-2857`) and produces physically impossible `F_0 = 64.9-75.7 t/yr` exceeding total observed annual seepage (`40.6-42.2 t/yr`); (c) swapping proxy roles (`Z_hat` instrumented by `W`) yields physically impossible negative marginal seepage (`F_0 = -2.75` to `-5.13 t/yr`).
- **Section 4 (`r_res_i`):** Pins expected post-episode breakthrough escape percentage across the `2021-2026` four-week surge-episode population under continuous mitigation `A=(1,1,1,1)`. De-telegraphed wording uniquely identifies Robins' longitudinal g-formula `E[Y^(1,1,1,1)]`, ruling out `L_t`-conditioned regression (dynamic feedback `t(A_1 -> L_2) = -104.4`, collider attenuation `b_A1 = -0.19` vs `b_A4 = -6.98`) and baseline-only IPW (ignores time-varying `L_2..L_4` confounding).
- **Section 5 (`L_net_i`, `c_req_i`, `c*_i`, `headroom_i`):** Pins unrounded evaluation, `<= L_cap_i`, ordered discrete notch vocabulary, and statutory `Q_ann_i` / `L_cap_i`. Prompt-instruction replay confirms 100% literal alignment between `prompt.txt`, Compliance Order Sections 1-5, and the primary calculation.

### 2. Comprehensive Fork & Strongest-Rival Table (Run in Code)

| # | Fork / Rival (Category) | Source | Key Figures (`NS-01` / `NS-03` or 5-Fac Range) | Leaves Band? | Call Flips? | Pin / Status |
|---|---|---|---|---|---|---|
| 1 | Include QA-flagged rows (`SENSOR_DRIFT` / `SENSOR_FAULT`) | Choice pt | S1 `NS-01=9.98, NS-03=8.34`; S3 `NS-01=51.49%` | Yes (S1 all 5) | No (S3) / Yes (S1) | **PINNED:** Order Sec. 1 explicitly excludes QA flags. |
| 2 | Step 1 Flow-weighted daily excess vs unweighted mean | Weighting | `D_amb = [10.54, 8.70, 8.82, 7.32, 8.17]` | No (0/5) | No | Inside all bands; Order Sec. 2 specifies calendar-year mean. |
| 3 | Step 1 Reference window `2026`-only vs `2021-2026` | Window | `D_amb = [10.63, 8.60, 8.66, 7.40, 8.22]` | No (0/5) | No | Inside all bands; Order Sec. 2 pins `2021-2026`. |
| 4 | Step 1 Recent window `2024-2026` OLS | Box valid | `D_amb = [10.6140, 8.5810, 8.6443, 7.3965, 8.2026]` | No (0/5) | No | Inside all bands; Order Sec. 2 pins `2021-2026`. |
| 5 | Step 1 State-matched (`NSW`/`VIC`) reference stations | Comp. unit | `D_amb = [10.66, 8.62, 8.68, 7.41, 8.21]` | No (0/5) | No | Inside all bands; Order Sec. 2 pins all 12 catchments. |
| 6 | Step 1 Raw `flow_m3s` linear OLS (no log transform) | Fitted form | `D_amb = [10.92, 8.77, 8.83, 7.65, 8.53]` | No (0/5) | No (single-step) | Inside all bands (flips jointly with `SpotZ` + `IPTW`). |
| 7 | Step 1 Polynomial degree-2 on `S*` / on raw `S_lin` | Fitted form | `S*`: `[10.64..8.24]`; raw: `[10.73..8.36]` | No (0/5) | No | Inside all bands; 0 flips. |
| 8 | Step 1 Cubic-Spline GAM (`S*` and raw `S_lin`) | Box / Rival | `S*(a=10)`: `NS-01=10.7003, NS-03=8.7219`; raw: `10.6414, 8.6595` | No (0/5) | No | Inside all bands; 0 flips. |
| 9 | Step 1 `Causal HistGBT` (`s=42/101/999`) & `HistGBT` default | Box valid / Seed | Auth `NS-03 = 8.9693 / 8.9719 / 8.9746`; default `8.8080` | No (0/5) | **No single-step; YES jointly!** | **UNPINNED JOINTLY** with Step 3 `StabIPTW MSM`! |
| 10 | Step 1 `RandomForest(d12)` (`s=42/101`) & `GBR` default | Strongest rival | `RF NS-03 = 8.9483 / 8.9455`; `GBR NS-03 = 8.9472` | No (0/5) | No single-step (`39.96%` w/ `IPTW`) | Inside all bands; `0.04-0.05 pp` from flipping w/ `IPTW`. |
| 11 | Step 1 `MLP(64,32)`, `Huber`, `Ridge(a=25)`, `Quantile(0.5)` | Estimator family | `NS-01 = 10.6042, 10.6378, 10.6530, 10.6407` | No (0/5) | No | Inside all bands; 0 flips. |
| 12 | Step 1 `S* + sin/cos seasonality`, Station-FE slopes, Joint ANCOVA | Specification | `NS-01 = 10.6258, 10.6384, 10.6375` | No (0/5) | No | Inside all bands; 0 flips. |
| 13 | Step 1 Include `Z_1, Z_2` or drop `Z_1` only | Box wrong | `D_amb = 3.00-3.93` (all) / `NS-01=5.98` (no `Z_1`) | Yes (all 5) | Yes (`0% Cap`) | **PINNED:** Order Sec. 2 + ANOVA `F=395.8/202.0` + lag `Y->Z`. |
| 14 | Step 2 Annualize `730.5` leap-adjusted shifts/yr vs `730` | Constant | `F_0 = [18.995, 16.835, 17.651, 18.822, 17.315]` | No (0/5) | No | Inside all bands; Order Sec. 3 explicitly pins `730`. |
| 15 | Step 2 `ProxGMM`, `TreatBridge`, `CrossFit DR-AIPW`, `SplineX`, `Poly2(X)` | Box valid / Rival | `NS-01 = 18.9416, 18.9821, 18.9938, 18.9792, 18.9924` | No (0/5) | No single-step | Inside all bands (`< 0.06 t/yr` spread). |
| 16 | Step 2 `Proximal DML` (`HistGBT` / `RF` nuisance on `X`) | Strongest rival | `HGB = [18.99, 16.91, 17.62, 18.80, 17.41]`; `RF` similar | No (0/5) | No | Inside all bands; 0 flips. |
| 17 | Step 2 Add Year FE + Night-shift + Season; drop `A==198` capped | Boundary / Spec | `YrFE NS-01=18.9805`; `drop198 NS-01=18.9806` | No (0/5) | No | Inside all bands; 0 flips. |
| 18 | Step 2 `BothZ (Z1, Z2)` 2SLS/GMM vs `SpotZ (regional_spot_aud_mwh)` | Proxy choice | `BothZ NS-03=17.633`; `SpotZ NS-03=17.945` (`F_fs=724`) | No (0/5) | **No single-step; YES jointly!** | `SpotZ` inside all bands, flips `NS-03` w/ `OLS_rawF`/`HGB`/`RF` + `IPTW`/`DR`. |
| 19 | Step 2 Window `2021-2026` only vs `2019-2026` | Window | `F_0 = [18.98, 16.82, 17.87, 18.70, 17.36]` | No (0/5) | No | Inside all bands; Order Sec. 3 pins `2019-2026`. |
| 20 | Step 2 Swapped proxies (`Z_hat` from `W`) & `Naive_2SLS` (`Z->A`) | Wrong / ID check | Swapped: `-2.75 to -5.13`; Naive IV: `64.86 to 75.70` | Yes (all 5) | Yes | **PINNED:** Physically impossible (`<0` or `>41 t/yr` total seepage) + `t(Z->W)=+50.4`. |
| 21 | Step 3 `QuadICE`, `Spline-Ridge ICE`, `A_t`-interaction ICE, `Subcell+Year FE` | Box / Rival | `NS-03 = 50.94%, 51.21%, 50.99%, 50.94%` | No (0/5) | No | Inside all bands; 0 flips. |
| 22 | Step 3 `Parametric G-Formula MC` (`seeds=42/101/999`) | Strongest rival / Seed | `NS-03 = 50.938% / 50.917% / 50.983%` | No (0/5) | No | Inside all bands; seed-invariant; 0 flips. |
| 23 | Step 3 Right-censoring at `Y == 99.5%` (Tobit Stage 4 / drop 140 rows) | Censored/Boundary | Tobit `NS-03 = 50.89%`; Drop `50.34%` | No (0/5) | No | Inside all bands; 0 flips. |
| 24 | Step 3 `C_0-stabilized IPTW MSM` (Cum, Add, Marginal), `DR-AIPW`, `LTMLE`, `SNMM` | Box valid / Rival | `NS-03 = 52.05%, 52.03%, 52.05%, 51.94%, 51.85%, 50.94%` | No (0/5) | **No single-step; YES jointly!** | **UNPINNED JOINTLY** with Step 1 `Causal HistGBT`! (`ESS=1727/2100`). |
| 25 | Step 3 `T-learner HistGBT ICE` vs S-learner `HistGBT`/`RF` ICE | Strongest rival | T-learner `NS-03=52.35%` (in band); S-learner `55.35%/56.72%` | T: No; S: Yes | S: Yes (refuted) | S-learner refuted by regularization bias (`b_A4=-5.26/-3.71` vs `-6.98`, CV5 `3.72/4.29` vs `3.09`). |
| 26 | Step 3 Unstabilized single-cell `A=(1,1,1,1)` IPW & `Base_IPW` | Weighting / Box wrong | Unstab: `44.58%-52.19%`; Base_IPW: `52.21%-55.22%` | Yes | Yes | **PINNED:** Unstab ESS=`21.6-42.0` (`18x-175x` var); Base_IPW ignores `L_2..L_4` (`t=-104.4`). |
| 27 | Combine rounding (`2dp` / `4dp` vs unrounded) & `<` vs `<=` | Rounding / Boundary | `2dp`/`4dp`: identical `30%/20%/40%/20%/30%` | No | No | Order Sec. 5 pins unrounded & `<=`. |
| 28 | **JOINT CARTESIAN GRID (`90` author-box combos; `650` extended defensible combos)** | **Part B.7 / Gate C** | **`MMB-NS-03`: `2/90` author-box flips (`40.05%-40.08%`), `68/650` extended flips (`40.01%-41.14%`); `0/650` at all other 4 facilities** | **No (all inputs in band!)** | **YES (`MMB-NS-03`: `40% Cap` -> `50% Cap`)** | **NO PIN FOUND (FAILS Part B.7, Part B.9, Gate C)!** |

### 3. Forensic Breakdown of the Sole Determinism Defect (Lachlan Bend `MMB-NS-03`)

At Lachlan Bend (`MMB-NS-03`, `L_cap = 10.17 t/yr`), primary `c_req = 35.92%` (`4.08 pp` below `40.00%`, `5.92 pp` above `30.00%`), with local sensitivities `dc_req/dD_amb = +5.67 pp/(t/yr)`, `dc_req/dF_0 = +3.63 pp/(t/yr)`, and `dc_req/dr_res = +2.22 pp/pp`.

- In **Step 1**, because corridor reaches have slightly lower flow and higher runoff/temperature than reference catchments, tree-based nonparametric estimators on `S*` (`Causal HistGBT` explicitly endorsed by the author at `8.9693 t/yr`, as well as `GBR` `8.9472` and `RF` `8.9483`) shift Lachlan Bend `D_amb` upward by `+0.29` to `+0.31 t/yr` (`+1.62` to `+1.74 pp` in `c_req`) while remaining strictly inside the honest band `[8.40, 9.06]`.
- In **Step 3**, well-behaved stabilized IPTW MSM estimators at Lachlan Bend (`mean(sw) = 0.996`, `max(sw) = 6.59`, `Kish ESS = 1,726.7 / 2,100 = 82.2%`) shift `r_res` upward from `50.9411%` (Linear ICE) to `52.0482%` (Cumulative MSM, `+1.107 pp = +2.46 pp` in `c_req`) or `52.0277%` (Additive MSM) or `52.0529%` (Marginal MSM), while remaining strictly inside the honest band `[49.41, 52.47]`.
- Because both shifts act in the **same upward direction**, `+1.74 pp + 2.46 pp = +4.20 pp` exceeds the `4.08 pp` upper notch margin:
  - `(HistGBT_s42, Prox2SLS, StabIPTW_Cum)`: `L_net(40%) = 10.1769 > 10.17`, `c_req = 40.075%` -> **50% Cap** (`s=101: 40.090%`, `s=999: 40.105%`).
  - `(HistGBT_s42, ProxGMM, StabIPTW_Cum)`: `L_net(40%) = 10.1746 > 10.17`, `c_req = 40.050%` -> **50% Cap** (`s=101: 40.065%`, `s=999: 40.080%`).
  - `(HistGBT, SplineX_2SLS, StabIPTW_Cum)`: `s=42: 39.998%` (**40% Cap**) vs `s=101: 40.012%` (**50% Cap**) and `s=999: 40.028%` (**50% Cap**) -> **flips across random seeds!**
- Across all **4 other facilities** (`MMB-NS-01`, `MMB-NS-02`, `MMB-VI-04`, `MMB-VI-05`), **0/650** joint defensible combinations ever cross a notch boundary (`min` and `max` `c_req` stay strictly inside each facility's assigned notch!).

---

## House Rules and Gates A-E Summary

- **Gate A (Correctness):** PASS on all 15 deciding figures, 20 Combine outputs, 15 bands, and all wrong-approach claims; FAIL on the single joint-robustness claim (`"Every defensible causal route across all three analytical stages lands on the identical five-facility curtailment schedule"`) due to Lachlan Bend's joint flip, plus minor Rule 6 parameter/rounding details.
- **Gate B (Groundedness & Action Vocabulary):** PASS. Every fact, constant, unit, ceiling, and statutory notch term (`0% Cap` through `50% Cap`, `Full Suspension`) is explicitly grounded in shipped files (`mmbeic_compliance_order_2027.pdf`, `basin_facility_register.tsv`, `monitoring_logger_config_2026.json`).
- **Gate C (Uniquely Forced & Margin Robustness):** **FAIL** strictly on Lachlan Bend (`MMB-NS-03`) joint margin fragility (`68/650` extended flips, `2/90` flips inside the author's own endorsed routes, and seed-crossing flips at `40.00%`). PASS on all other 4 facilities (`0/650` flips each) and on all 15 single-step estimands.
- **Gate D (Analytical Hardness, No Semantics):** PASS. All three de-telegraphed causal estimands are mathematically pinned with zero semantic ambiguity and zero observational equivalence.
- **Gate E (Unambiguous Prompt on Decision, Silent on Method):** PASS. Prompt cleanly asks for the minimum discrete 2027 statutory throughput curtailment cap per facility and three deliverables without leaking any method.
- **Rule 3 (Box & Seeds):** Primary route is fully deterministic; `HistGBT` single-step holds across seeds `42 / 101 / 999`, and `Parametric G-Formula MC` holds across seeds `42 / 101 / 999`, **but** joint route `(HistGBT, SplineX_2SLS, StabIPTW_Cum)` flips across seeds (`42` vs `101 / 999`) at Lachlan Bend.
- **Rule 6 (Blocks Rebuild on Their Own):** Minor cleanup needed for 4 alternative-route hyperparameters/definitions (listed in `Fix:` below).
- **Rule 8 (Zero Template Closeout):** PASS. `submission.md` uses clean domain reasoning with zero `F1/F2/F3` closed-archive boilerplate, zero drop-one lattice, zero Cartesian-grid recitation, and zero `0/N flips` template prose.

---

## Fix

- **Where:** `input_files` (`basin_facility_register.tsv` and `mmbeic_compliance_order_2027.pdf`) and `solution` (`submission.md` and golden deliverables). `prompt.txt` requires **no change**.
- **Exact Change 1 (Closes Lachlan Bend Determinism Fail completely without touching any of the 15 deciding figures or the `30% / 20% / 40% / 20% / 30%` schedule):**
  - Update Lachlan Bend (`MMB-NS-03`) statutory license ceiling `L_cap` from **`10.17`** to **`10.30 t/yr`** in both `target/basin_facility_register.tsv` (row `MMB-NS-03`, column `statutory_l_cap_t_yr`) and `target/mmbeic_compliance_order_2027.pdf` (Section 5 table, row `MMB-NS-03`).
  - **Verified numerical impact at `L_cap(MMB-NS-03) = 10.30 t/yr`:**
    - All 15 deciding figures (`D_amb_i`, `F_0_i`, `r_res_i`) and all 15 honest bands remain **100% unchanged**.
    - Lachlan Bend primary Combine outputs update to: `c_req = 34.48%` (`34.4803%`, still **40% Cap**, notch margin rises from `4.08 pp` to `4.48 pp` above `30%` and `5.52 pp` below `40%`), `L_net(40%) = 9.80 t/yr` (unchanged), `headroom = +0.50 t/yr` (`+0.4962 t/yr`).
    - **Flips drop from `68/650` (and `2/90` in author's own routes) to `0/650` (`0/90` in author's routes, `0` across all random seeds!):** Lachlan Bend joint `c_req` range becomes **`34.294%` to `39.745%`** across all 650 combos, and **`34.40%` to `38.66%`** inside the author's listed routes (`1.34 pp` clear of `40.00%`).
    - All tempting wrong approaches remain unchanged in call (`OLS_all + OLS_WZ + Reg_cond_L` still yields `L_net(0%) = 7.42-9.19 < 10.30` -> `0% Cap` everywhere; `Naive_2SLS` still yields `Full Suspension` everywhere).
- **Exact Change 2 (`solution` / `submission.md` & golden deliverables updates + Rule 6 cleanup):**
  - Update Lachlan Bend's Combine line in `submission.md` (and reconciled CSV/XLSX/PPTX golden deliverables) to `L_cap = 10.30`, `c_req = 34.48%`, `L_net(40%) = 9.80 t/yr`, `headroom = +0.50`, and recompute the primary notch margin range (`3.64` to `4.87` pp stays unchanged, since Ovens Terrace `3.64` and Goulburn Weir `4.87` remain the extrema) and the updated minimum single-step and joint alternative notch margin.
  - Close the minor Rule 6 specification gaps in `submission.md`:
    1. In Valid Alternative Route #1, state `Ridge(alpha=25.0)` (`10.6530`), `Cubic-Spline GAM (n_knots=5, degree=3, Ridge alpha=10.0)` (`10.7003`), and update `2024-2026 recent-window OLS` to `10.6140 t/yr` (`utc_ts.dt.year >= 2024`, `n = 13,152`, including 2024-01-01).
    2. In Valid Alternative Route #2, state the exact chronological 2-fold DR Proximal AIPW score formula matching its printed Burrinjuck figure.
    3. In Valid Alternative Route #3, specify `cumulative-exposure (sum A_t)` for the `C_0-stabilized sequential IPTW MSM` (`51.3674%`) and `Hajek-normalized` for `DR sequential AIPW` (`50.7637%`).
    4. In Supplementary Answer #2, clarify `"|t| > 27 direct"` as `"conditional |t| > 31 direct"` (or `"|t| > 26.9 marginal, > 31.8 conditional direct"`) so it holds strictly for all five facilities including Lachlan Bend (`26.94` marginal, `31.88` conditional).
