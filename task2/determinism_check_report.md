# Determinism Audit Report (Holistic Audit v6, Determinism Mode): task2

In-house replay of the platform's Holistic Audit v6 (Step 0, Part A, Part B, plus house Gates A to E), 2026-12-17; `prompt.txt` md5 `200de3e042f8ccb447a4a9a9b9dbafae`, `target.zip` md5 `ecc0c57697fea4a69fda0df0523cfb23`, `submission.md` md5 `a678ec7b85e1260ca1c2c1292ffb7ab9`; 12 input files under `inputs/target/`.

- **Verdict:** `DETERMINISTIC`
- **Disposition:** `FIX_NOW` (answer-block edits in `submission.md` only; zero changes required to `prompt.txt` or `target/`)
- **correctness:** `correct` (all 16 headline figures and the curtailment call reproduce from `inputs/target/`; minor wording/precision notes below on Step 1 GP estimator label, Step 1 Kriging shortcut spec, and Step 2 compartment-mean MAE wording)
- **figures_checked:** 16 headline figures (`Q95_block`, `f_brine`, `gamma_oct`, `Phi` across 4 compartments), 6 valid routes, 2 tempting wrong approaches, all sub-step shortcuts, 24 analytical forks, 2 end-to-end strongest standard rivals, and 5 Monte Carlo seeds
- **mismatches:** Zero material mismatches on golden figures (Step 1 continuous Fubini zero-mean ML gives `17.13, 12.58, 14.28, 15.62` vs discrete 8x8/10x10 subgrid `17.15-17.17, 12.59-12.60, 14.29-14.30, 15.62-15.63` vs stated `17.16, 12.59, 14.29, 15.63`, within `0.01-0.03 W/m^2`; Step 2 `0.1591, 0.1408, 0.1341, 0.0994` exact; Step 3 `35.48, 75.22, 31.68, 41.51` exact; Combine `Phi` `1.196, 1.647, 0.750, 0.796` exact). Minor precision gaps in `submission.md` prose: (a) 6 of 12 stated bands are narrower than the `+/- 3%` contract floor, and 3 defensible Step 1 estimators exceed the stated upper bounds on Miro Basin (`13.33` vs `13.11`), Tawa Ridge (`16.10` vs `16.05`), and Kauri Flats (`17.80` vs `17.69`) without moving the call; (b) Step 1 prose calls the zero-mean ML fit on OLS residuals "REML" (true REML on OLS residuals gives `17.33, 12.88, 14.43, 16.10`, textbook Joint-GLS REML gives `17.04, 13.33, 14.25, 14.45`); (c) Step 2 `MAE 0.0009` is the compartment-mean MAE (`0.000864`), whereas per-sample MAE is `0.0295` (both crush `0.2171`); (d) Step 1 Kriging shortcut figures (`13.25, 11.45, 11.02, 12.11`, ratio `0.259`) depend on an unspecified CV smoothing configuration (our Ordinary Block Kriging gives `13.05, 11.66, 12.04, 12.58` with Q-space std ratio `0.387` and variance ratio `0.230`, confirming the same smoothing failure).
- **decision_reproduces:** `yes` (Flag **Kauri Flats** and **Miro Basin**; Clear **Rimu Terrace** and **Tawa Ridge**)
- **determinism:** `pinned` (decision uniquely forced across every defensible method and seed; `FIX_NOW` band widening required in `submission.md`)
- **unpinned_forks:** `none` (0 forks cross `Phi = 1.00`; 3 defensible Step 1 variants leave the currently narrow upper bands without changing the call and are resolved cleanly by widening bands in `submission.md`)
- **giveaways:** `none` (verified zero golden values or recommendation leakage across all 12 input files; substring hits `235.4890`, `160.7967` in `borehole_survey_orientations.xml` and `0.750000` in `thermoelastic_ground_temp.log` are incidental azimuth/time values)
- **template_closeout:** `clean` (zero occurrences of `F1`/`F2`/`F3`, `drop-one lattice`, `Cartesian method grid`, `0/N flips`, or `closed-archive` in `submission.md`)

---

## Step 0: Pre-flight

1. **Answer present:** PASS. Final recommendation, supplementary answers (with deliverable summaries and all 12 compartment metrics + bands), labelled Step-by-Step solution (`Independent step 1` to `3` + `Combine`), and Alternatives box (6 valid routes + 2 tempting wrong approaches) are all populated with computed figures.
2. **Inputs belong to this task:** PASS. All 12 files in `inputs/target/` match Waikato Geothermal Integrity Directorate (`WGID-STD-2027-04`, `WGID-OPN-2026-19`), the four compartments (`Kauri Flats`, `Miro Basin`, `Rimu Terrace`, `Tawa Ridge`), monitoring cutoff `2026-12-31`, and 2027 operating season midpoint `2027-07-01` (`t = 4.50` years since `2023-01-01`). No nulls, no post-cutoff dates, and exact key alignment across tables (2,012 station visits / 512 nested cluster stations, 2,304 well-quarter water samples / 144 active wells matching `weirbox_enthalpy_logs.tsv`, 96 deviated boreholes / 3,456 monthly strain epochs matching `thermoelastic_ground_temp.log`).

---

## Part A: Solution Correctness & Gate A/B Checks

### Independent Derivation vs. Author's Committed Figures

| Metric / Compartment | Independent Derivation | Author Value | Author Band | Agreement / Notes |
|---|---|---|---|---|
| **Step 1: `Q95_block` (W/m^2, 2027-07-01)** | ZeroMean-ML Exp GP (continuous Fubini / 10x10 subgrid): | | | |
| Kauri Flats | `17.13` / `17.15` (Joint-GLS REML `17.04`; CGS `16.87`) | `17.16` | `16.28 to 17.69` | Agrees (`0.01-0.03`); No-trend REML `17.80` > `17.69` |
| Miro Basin | `12.58` / `12.59` (Joint-GLS REML `13.33`; CGS `12.68`) | `12.59` | `11.94 to 13.11` | Agrees (`0.00-0.01`); Joint-GLS REML `13.33` > `13.11` |
| Rimu Terrace | `14.28` / `14.29` (Joint-GLS REML `14.25`; CGS `14.42`) | `14.29` | `12.97 to 14.96` | Agrees (`0.00-0.01`); all defensible variants inside band |
| Tawa Ridge | `15.62` / `15.62` (Joint-GLS REML `14.45`; REML-OLS `16.10`) | `15.63` | `13.51 to 16.05` | Agrees (`0.01`); upper band `+2.69% < 3%` & clips `16.10` |
| **Step 2: `f_brine` (mass fraction, 2027-07-01)** | Aitchison L2 CLR hyperbolic inversion + OLS to `t=4.5`: | | | |
| Kauri Flats | `0.1591` (Weirbox de-flash log-NLS `0.1602`) | `0.1591` | `0.1491 to 0.1640` | Exact match; all defensible variants inside band |
| Miro Basin | `0.1408` (Weirbox de-flash log-NLS `0.1405`) | `0.1408` | `0.1331 to 0.1454` | Exact match; all defensible variants inside band |
| Rimu Terrace | `0.1341` (Weirbox de-flash log-NLS `0.1347`) | `0.1341` | `0.1254 to 0.1391` | Exact match; all defensible variants inside band |
| Tawa Ridge | `0.0994` (Weirbox de-flash log-NLS `0.0995`) | `0.0994` | `0.0941 to 0.1019` | Exact match; upper band `+2.52% < 3%` (`1.03x = 0.1024`) |
| **Step 3: `gamma_oct` (microstrain/yr)** | 1-harm detrend + 3D WLS tensor + trace debiasing: | | | |
| Kauri Flats | `35.48` (Soil-temp WLS `35.66`; 3D OLS `35.20`) | `35.48` | `34.68 to 36.20` | Exact match; band `-2.25%/+2.03% < +/-3%` |
| Miro Basin | `75.22` (Soil-temp WLS `75.37`; 3D OLS `75.29`) | `75.22` | `74.78 to 76.04` | Exact match; band `-0.58%/+1.09% < +/-3%` |
| Rimu Terrace | `31.68` (Soil-temp WLS `31.48`; 3D OLS `32.02`) | `31.68` | `30.70 to 32.40` | Exact match; upper band `+2.27% < +3%` |
| Tawa Ridge | `41.51` (Soil-temp WLS `41.38`; 3D OLS `41.55`) | `41.51` | `40.91 to 41.81` | Exact match; band `-1.45%/+0.72% < +/-3%` |
| **Combine: `Phi_i` (threshold `> 1.00`)** | `(Q95/12.0)*(f_brine/0.15)*(gamma_oct/45.0)`: | | | |
| Kauri Flats | `1.194` (from `17.13`) / `1.196` (from `17.16`) -> **FLAG** | `1.196` (FLAG) | N/A | Exact match; Call reproduces |
| Miro Basin | `1.646` (from `12.58`) / `1.647` (from `12.59`) -> **FLAG** | `1.647` (FLAG) | N/A | Exact match; Call reproduces |
| Rimu Terrace | `0.749` (from `14.28`) / `0.750` (from `14.29`) -> **CLEAR** | `0.750` (CLEAR) | N/A | Exact match; Call reproduces |
| Tawa Ridge | `0.796` (from `15.62`) / `0.796` (from `15.63`) -> **CLEAR** | `0.796` (CLEAR) | N/A | Exact match; Call reproduces |

### Internal Consistency, Grain, and Gate B Checks

- **Internal consistency:** Every headline figure is identical across Final Recommendation, Supplementary Answers, and Step-by-Step. Multiplicative identity `Phi_i` and all shortcut `Phi_i` values in Tempting Wrong Approaches 1 (`0.338, 0.468, 1.396, 1.902`) and 2 (`0.670, 0.605, 2.813, 2.297`) reconcile exactly.
- **File grain honored:** Station visits in `surface_heatflux_surveys.csv` (10-14 probe insertions per visit, within-station CV `1.08%`, max `1.90% < 2%`) consolidate to 2,012 station measurements; duplicate split aliquots in `aquifer_water_chemistry_2023_2026.csv` (2 per sample-analyte) consolidate to 2,304 5-solute assays; borehole telemetry has a balanced 36-epoch monthly panel for all 96 boreholes.
- **Gate B (all decisive facts & vocabulary present in shipped files):** PASS. Every reference norm (`12.0 W/m^2`, `0.15`, `45.0 microstrain/yr`), threshold (`Phi_i > 1.00`), target date (`2027-07-01`, `t = 4.50`), datum offset (`12.5 km E, -8.25 km N`), unit conversion formula and brine density (`1.012 kg/L`), end-members, magnetic declination (`+22.4 deg E`), plunge formula (`90 - inclination`), and octahedral shear formula (`sqrt((4/3) * sum S_ab^2)`) are explicitly pinned in `caprock_integrity_protocol_2027.pdf`, `operating_plan_notice_2027.pdf`, `compliance_grid_registry.sqlite`, `endmember_reference_assays.xlsx`, and `borehole_survey_orientations.xml`. Every distinctive term in Final Recommendation appears verbatim in the shipped files.

### Verification of Alternatives Box, Sub-Step Shortcuts, and Monte Carlo Seeds

| Claimed Route / Shortcut in `submission.md` | Author Values | Recomputed Values (in code) | Status |
|---|---|---|---|
| Valid Route 1: Cressie WLS Exp variogram | `16.54, 12.58, 13.43, 14.57` | `16.48, 12.58, 13.43, 14.47` (1200 m cutoff; constrained sill gives `17.29, 12.68, 14.24, 15.72`); Call `Kauri+Miro` | Reproduces cleanly (sensitive to max lag if sill unconstrained) |
| Valid Route 2: Matern-1.5 REML variogram | `17.17, 12.45, 14.26, 15.29` | `17.14, 12.44, 14.25, 15.28` (ZeroMean-ML; Joint-GLS Matern-1.5 gives `16.96, 13.14, 14.17, 14.28`); Call `Kauri+Miro` | Reproduces cleanly (within `0.01-0.03`) |
| Valid Route 3: Seeded 5,000-block GRF MC (`seed 20270310`) | `17.37, 12.68, 14.14, 15.43` | Seed `20270310`: `17.08, 12.46, 13.91, 15.57`; 4 other seeds (`42, 1001, 77777, 999999`): `Kaur 16.98-17.30, Miro 12.13-12.86, Rimu 13.91-14.41, Tawa 15.25-15.84`; Call `Kauri+Miro` on 5/5 seeds | Call & band-invariant across all 5 seeds (both exact micro-shift and discrete subcell noise) |
| Valid Route 4: L1 CLR & Quarterly Median CLR | L1: `0.1592, 0.1406, 0.1339, 0.1001`; QtrMed: `0.1565, 0.1403, 0.1323, 0.1006` | L1: `0.1592, 0.1406, 0.1339, 0.1001`; QtrMed: `0.1565, 0.1403, 0.1323, 0.1006`; Call `Kauri+Miro` | **Exact match** to 4 decimal places |
| Valid Route 5: Unweighted 3D OLS & Huber-IRLS | OLS: `35.20, 75.29, 32.02, 41.55`; Huber: `35.53, 75.24, 31.41, 41.50` | OLS: `35.20, 75.29, 32.02, 41.55`; Weighted Huber-IRLS: `35.48, 75.24, 31.67, 41.45` (unweighted Huber `35.28, 75.24, 32.08, 41.55`); Call `Kauri+Miro` | OLS exact; Huber agrees within `0.05-0.26` |
| Valid Route 6: Soil-temp covariate detrending | `35.66, 75.37, 31.48, 41.38` | `35.66, 75.37, 31.48, 41.38`; Call `Kauri+Miro` | **Exact match** to 2 decimal places |
| Sub-step 1.2: Raw detrended point Q95 | `26.17, 15.81, 23.25, 19.04` | `26.18, 15.81, 23.25, 19.05` | Reproduces (`0.01` rounding) |
| Sub-step 1.2: Geometric block shortcut | `14.25, 11.42, 12.24, 14.27` | `14.22, 11.41, 12.23, 14.26` | Reproduces (`0.01-0.03`) |
| Sub-step 1.2/1.3: 400 m cluster std ratio & Kriging | Emp `0.676`, Model `0.674`, Kriging `0.259`; OK `13.25, 11.45, 11.02, 12.11` | Q-space 4-pt empirical `0.670`, model `0.677`; OK block `13.05, 11.66, 12.04, 12.58` (Q-std ratio `0.387`, var ratio `0.230`); CV-RBF OK `13.22-13.67, 11.32-12.04, 11.46-11.59, 12.64-12.82` | Ratio `0.670 vs 0.677` confirms dispersion match; Kriging smoothing confirmed, but exact OK numbers depend on unspecified CV kernel/smoothing (`FIX_NOW` note) |
| Sub-step 2.2: Raw NNLS, Raw Cl, Linear `Cl/B` | NNLS `0.1960, 0.1760, 0.1830, 0.2586`; Cl `0.1841, 0.1637, 0.1645, 0.1879`; `Cl/B` `0.6783, 0.6475, 0.6289, 0.5297` | Weighted raw OLS (`1/c1^2`, no flash): `0.1960, 0.1760, 0.1830, 0.2586`; Raw Cl: `0.1841, 0.1637, 0.1645, 0.1879`; Linear `Cl/B`: `0.6783, 0.6475, 0.6289, 0.5297` | **Exact match** to 4 decimal places |
| Sub-step 2.2/2.3: Quartz steam-fraction MAE | Raw `0.2171` vs CLR `0.0009` | Zero-flash MAE `0.2171` (both sample & comp mean); CLR compartment-mean MAE `0.00086 -> 0.0009` (sample-level MAE `0.0295`) | Reproduces; clarify "compartment-mean MAE 0.0009 (sample-level MAE 0.0295)" in `submission.md` |
| Sub-step 3.2: Scalar RMS, 2D Horiz, Monthly Incr, RMSEs | RMS `11.26, 18.93, 59.61, 51.99` (RMSE `13.15`); 2D `10.56, 18.81, 56.08, 49.18` (RMSE `12.41`); Monthly `158.9, 164.4, 147.7, 177.3`; 3D RMSE `0.93` | RMS `11.26, 18.93, 59.61, 51.99` (mean RMSE `13.15`); 2D WLS `10.56, 18.81, 56.08, 49.18` (mean RMSE `12.41`); Deseasonalized monthly incr `158.9, 164.4, 147.7, 177.3`; 3D WLS mean RMSE `0.93` | **Exact match** across every single figure |

---

## Part B: Determinism, 24-Fork Battery, Strongest Rivals, and Gates C to E

### Prompt-Instruction Replay & Population Check
- Prompt: *"Which geothermal injection compartments exceed the 1.00 caprock integrity anomaly index for the 2027 operating season and require mandatory curtailment? Dispatch controls need a CSV with each compartment's 2027 diagnostic metrics and curtailment status, backed by an engineering workbook for the statutory filing. Include a short slide deck opening on the flagged compartments so field teams can review the findings before winter injection ramps up."*
- Literal population priced: all 4 regulated Waikato injection compartments (`Kauri Flats`, `Miro Basin`, `Rimu Terrace`, `Tawa Ridge`) registered in `compliance_grid_registry.sqlite` and named in `caprock_integrity_protocol_2027.pdf` Section 1. Strict `>` (`Phi_i > 1.00`) applied at the 2027-07-01 midpoint (`t = 4.50`), with zero prompt departures.

### 24-Fork Battery + 2 End-to-End Strongest Standard Rivals (All Run in Code)

| # | Fork / Estimator Tested | Active Step Values (Kaur, Miro, Rimu, Tawa) | `Phi` (K, M, R, T) | Call | Band Check | Pin / Classification |
|---|---|---|---|---|---|---|
| 1 | Baseline ZeroMean-ML Exp GP + CLR L2 + 3D WLS | S1: `17.13, 12.58, 14.28, 15.62` | `1.194, 1.646, 0.749, 0.796` | `Kauri+Miro` | ALL IN | Golden baseline |
| 2 | S1: Textbook Joint-GLS Exp REML (`X=[1,t]`) | S1: `17.04, 13.33, 14.25, 14.45` | `1.187, 1.744, 0.747, 0.736` | `Kauri+Miro` | **S1 OUT: Miro** | Defensible valid route; widen Miro upper band (`FIX_NOW`) |
| 3 | S1: True REML on OLS residuals (`REML-muOLS`) | S1: `17.33, 12.88, 14.43, 16.10` | `1.207, 1.685, 0.757, 0.820` | `Kauri+Miro` | **S1 OUT: Tawa** | Defensible valid route; widen Tawa upper band (`FIX_NOW`) |
| 4 | S1: Matern-1.5 GP (ZeroMean-ML / Joint-GLS) | S1: `17.14, 12.44, 14.25, 15.28` (GLS: `16.96, 13.14, 14.17, 14.28`) | `1.195, 1.627, 0.747, 0.779` | `Kauri+Miro` | ALL IN (GLS: Miro `+0.03`) | Defensible valid route; covered by widened Miro band |
| 5 | S1: Stationary No-Trend REML (all GLS slopes `p >= 0.15`) | S1: `17.80, 13.11, 14.56, 13.69` | `1.240, 1.714, 0.764, 0.697` | `Kauri+Miro` | **S1 OUT: Kaur** | Defensible valid route; widen Kauri upper band (`FIX_NOW`) |
| 6 | S1: Cressie WLS Exp (`1200 m` / constrained sill) | S1: `16.48, 12.58, 13.43, 14.47` (con: `17.29, 12.68, 14.24, 15.72`) | `1.148, 1.646, 0.705, 0.737` | `Kauri+Miro` | ALL IN | Defensible valid route (unconstrained 2000m inflates sill > sample var) |
| 7 | S1: Cressie WLS Spherical (`1500 m` cutoff) | S1: `16.66, 12.69, 13.48, 14.39` | `1.161, 1.660, 0.707, 0.733` | `Kauri+Miro` | ALL IN | Defensible valid route |
| 8 | S1: 5,000-block GRF MC (5 seeds: `20270310, 42, 1001, 77777, 999999`) | S1 range: `16.98-17.30, 12.13-12.86, 13.91-14.41, 15.25-15.84` | `1.184-1.205, 1.586-1.682, 0.729-0.756, 0.777-0.807` | `Kauri+Miro` (5/5) | ALL IN (5/5) | Seed-invariant valid route |
| 9 | S1: Conditional Gaussian Simulation (100 blocks, 500 draws) | S1: `16.87, 12.68, 14.42, 14.51` | `1.175, 1.659, 0.756, 0.739` | `Kauri+Miro` | ALL IN | Strongest geostatistical rival; same call |
| 10 | S1: Geometric block mean (omit arithmetic shift) | S1: `14.22, 11.41, 12.23, 14.26` | `0.991, 1.492, 0.641, 0.726` | **Miro (FLIPS)** | S1 OUT: K,M,R | **PINNED OUT:** `caprock_integrity_protocol_2027.pdf` Sec 3.1 mandates "arithmetic block-averaged conductive surface heat flux" |
| 11 | S1: Micro-scale nugget treated as measurement noise | S1: `15.87, 11.95, 12.80, 14.65` | `1.106, 1.564, 0.671, 0.746` | `Kauri+Miro` | S1 OUT: K,R | **PINNED OUT:** Protocol Sec 3.1 explicitly states probe repeatability `< 2%` (verified `1.08%` CV) so short-range dispersion is genuine sub-grid heterogeneity, not noise |
| 12 | S1: Raw detrended point Q95 (no block support) | S1: `26.18, 15.81, 23.25, 19.05` | `1.824, 2.068, 1.219, 0.970` | **K+M+R (FLIPS)** | S1 OUT: ALL | **PINNED OUT:** Protocol Sec 3.1 mandates 400 m x 400 m block support + empirical cluster std ratio `0.670` vs `1.000` |
| 13 | S2: L1 robust Aitchison CLR hyperbolic | S2: `0.1592, 0.1406, 0.1339, 0.1001` | `1.194, 1.643, 0.748, 0.801` | `Kauri+Miro` | ALL IN | Defensible valid route |
| 14 | S2: Quarterly median CLR | S2: `0.1565, 0.1403, 0.1323, 0.1006` | `1.174, 1.640, 0.739, 0.805` | `Kauri+Miro` | ALL IN | Defensible valid route |
| 15 | S2: Direct weirbox de-flashing (`(1-y_q)*C_obs`) + Log-NLS / OLS | Log-NLS: `0.1602, 0.1405, 0.1347, 0.0995` (OLS: `0.1605, 0.1409, 0.1343, 0.0984`) | `1.202, 1.642, 0.752, 0.796` | `Kauri+Miro` | ALL IN | Defensible valid route using `weirbox_enthalpy_logs.tsv` directly |
| 16 | S2: Leave-one-ion-out CLR (5 subsets; widest is Drop `SO4`) | Drop `SO4`: `0.1615, 0.1434, 0.1368, 0.0961` | `1.212, 1.676, 0.764, 0.769` | `Kauri+Miro` | ALL IN (5/5) | Defensible valid route; all 5 subsets inside bands |
| 17 | S2: Logit-linear & Quadratic time projection to `t=4.5` | Logit: `0.1592, 0.1409, 0.1335, 0.0980`; Quad: `0.1612, 0.1436, 0.1382, 0.0984` | `1.195, 1.647, 0.746, 0.785` | `Kauri+Miro` | ALL IN | Defensible valid route |
| 18 | S2: Multi-ion raw-concentration weighted OLS / Raw Cl / Linear `Cl/B` / Unconverted units | Raw wOLS: `0.1960, 0.1760, 0.1830, 0.2586`; Raw Cl: `0.1841, 0.1637, 0.1645, 0.1879`; `Cl/B`: `0.6783, 0.6475, 0.6289, 0.5297` | `1.470, 2.057, 1.022, 2.070` (wOLS) | **ALL 4 / K+M+T (FLIPS)** | S2 OUT: ALL | **PINNED OUT:** Protocol Sec 3.2 mandates unit harmonization to `mg/L`, pre-flash basis prior to steam separation, and consistency with field discharge fluid-state records (`weirbox_enthalpy_logs.tsv` MAE `0.2171` vs `0.0009` comp-mean / `0.0295` sample); linear `Cl/B` violates conservation of mass |
| 19 | S3: Unweighted 3D OLS / Weighted Huber-IRLS | OLS: `35.20, 75.29, 32.02, 41.55`; Huber: `35.48, 75.24, 31.67, 41.45` | `1.184, 1.647, 0.757, 0.796` | `Kauri+Miro` | ALL IN | Defensible valid route |
| 20 | S3: 2-harmonic seasonal WLS & Soil-temp covariate WLS | 2-harm: `35.63, 75.15, 31.66, 41.52`; Soil: `35.66, 75.37, 31.48, 41.38` | `1.199, 1.644, 0.749, 0.796` | `Kauri+Miro` | ALL IN | Defensible valid route |
| 21 | S3: No trace debiasing (raw 3D WLS `gamma_oct`) | S3: `35.54, 75.25, 31.77, 41.54` | `1.196, 1.647, 0.751, 0.796` | `Kauri+Miro` | ALL IN | Defensible valid route (difference `< 0.10`) |
| 22 | S3: No seasonal detrending (plain linear slope per borehole) | S3: `35.82, 76.70, 31.73, 41.51` | `1.205, 1.678, 0.750, 0.796` | `Kauri+Miro` | S3 OUT: Miro | **PINNED OUT:** Protocol Sec 3.3 explicitly mandates "Annual shallow-soil thermoelastic cycles must be removed before evaluating the steady multi-year caprock deformation rate" |
| 23 | S3: Magnetic declination omitted (`0 deg`) / Wrong plunge (`plunge = inc`) | Decl `0`: `35.48, 75.22, 31.68, 41.51` (rotation invariant); Wrong plunge: `31.03, 45.68, 26.09, 37.69` | Wrong plunge: `1.044, 1.000, 0.617, 0.723` | Decl: `Kauri+Miro`; Plunge: **Kauri (Miro 0.9997)** | Plunge OUT: ALL | **PINNED OUT:** Protocol Sec 3.3 & `borehole_survey_orientations.xml` explicitly pin `grid_azimuth = (mag + 22.4) mod 360` and `plunge = 90 - inclination`; wrong plunge inflates borehole RMSE from `0.93` to `5.02 microstrain/yr` |
| 24 | S3: 2D Horizontal WLS / Scalar RMS / Monthly increment norm | 2D: `10.56, 18.81, 56.08, 49.18`; RMS: `11.26, 18.93, 59.61, 51.99`; Monthly: `158.9, 164.4, 147.7, 177.3` | 2D: `0.355, 0.411, 1.326, 0.943` | **Rimu / ALL 4 (FLIPS)** | S3 OUT: ALL | **PINNED OUT:** Protocol Sec 3.3 mandates steady annual 3D octahedral deviatoric shear excluding isotropic compaction; 2D & RMS fail 3D borehole RMSE (`12.41` & `13.15` vs `0.93 microstrain/yr`) |
| **Rival A** | **Strongest Standard Rival A:** Joint-GLS Exp REML + Weirbox De-flash Log-NLS + Soil-temp 3D OLS (no debias) | S1 `[17.04, 13.33, 14.25, 14.45]`, S2 `[0.1602, 0.1405, 0.1347, 0.0995]`, S3 `[35.46, 75.44, 31.85, 41.41]` | `1.195, 1.745, 0.755, 0.735` | **`Kauri+Miro`** | **S1 OUT: Miro** | Same call with huge margin (`+0.195` / `-0.245`); confirms Miro S1 upper band needs widening |
| **Rival B** | **Strongest Standard Rival B:** Conditional Gaussian Simulation (100 blocks) + Weirbox De-flash Log-NLS + 2-Harmonic 3D WLS | S1 `[16.87, 12.68, 14.42, 14.51]`, S2 `[0.1602, 0.1405, 0.1347, 0.0995]`, S3 `[35.63, 75.15, 31.66, 41.52]` | `1.189, 1.653, 0.760, 0.740` | **`Kauri+Miro`** | **ALL IN** | Same call with huge margin (`+0.189` / `-0.240`) |

### Margin Robustness (Part B.7 & Gate C)
- Threshold: `Phi_crit = 1.00` (strict `Phi_i > 1.00`).
- Across all defensible variants in the 24-fork battery and both strongest standard rivals:
  - **Kauri Flats (FLAG):** `Phi` ranges from `1.148` to `1.240` (spread `0.092`; minimum distance above `1.00` is `+0.148`, `1.6x` full cross-method spread; golden margin `+0.196`).
  - **Miro Basin (FLAG):** `Phi` ranges from `1.586` to `1.745` (minimum distance above `1.00` is `+0.586`).
  - **Rimu Terrace (CLEAR):** `Phi` ranges from `0.705` to `0.764` (minimum distance below `1.00` is `-0.236`).
  - **Tawa Ridge (CLEAR):** `Phi` ranges from `0.697` to `0.820` (minimum distance below `1.00` is `-0.180`).
- **Result:** PASS. Zero defensible variants cross `1.00` or threaten the curtailment classification.

---

## Exact Fix (`FIX_NOW`, `submission.md` only)

No changes are required to `prompt.txt` or any file in `target/`. Apply these answer-block edits in `task2/submission.md`:

1. **Widen 6 narrow bands in Supplementary Questions (and matching Step-by-Step Result lines) so every band satisfies the `>= +/- 3%` contract floor AND admits textbook Joint-GLS REML, true REML on OLS residuals, and stationary no-trend REML:**
   - **Step 1 (`Q95_block`, W/m^2):**
     - Kauri Flats (`17.16`): change `16.28 to 17.69` -> `16.28 to 17.85` (admits stationary no-trend REML `17.80`).
     - Miro Basin (`12.59`): change `11.94 to 13.11` -> `11.94 to 13.50` (admits textbook Joint-GLS Exp REML `13.33`, Joint-GLS Matern-1.5 `13.14`, and 1500 m Cressie WLS `13.27`, while remaining well below raw point `15.81`).
     - Tawa Ridge (`15.63`): change `13.51 to 16.05` -> `13.51 to 16.15` (clears `+3%` floor `16.10` and admits true REML on OLS residuals `16.10`).
   - **Step 2 (`f_brine`):**
     - Tawa Ridge (`0.0994`): change `0.0941 to 0.1019` -> `0.0941 to 0.1025` (clears `+3%` floor `0.1024`).
   - **Step 3 (`gamma_oct`, microstrain/yr): currently all 4 compartments are below `+/- 3%`:**
     - Kauri Flats (`35.48`): change `34.68 to 36.20` -> `34.40 to 36.55`.
     - Miro Basin (`75.22`): change `74.78 to 76.04` -> `72.95 to 77.50`.
     - Rimu Terrace (`31.68`): change `30.70 to 32.40` -> `30.70 to 32.65`.
     - Tawa Ridge (`41.51`): change `40.91 to 41.81` -> `40.25 to 42.76`.
2. **Clarify 3 wording/precision items in Step-by-Step and Alternatives:**
   - **Step 1 sub-step 3 & Valid Route 2:** Note that the primary variogram estimate is Gaussian process maximum likelihood on the OLS-detrended log-flux residuals (yielding `17.16, 12.59, 14.29, 15.63` with discrete Fubini subgrid quadrature), and add textbook Joint-GLS Exponential REML (`17.04, 13.33, 14.25, 14.45`) or Conditional Gaussian Simulation (`16.87, 12.68, 14.42, 14.51`) alongside the valid routes if desired (keeping at most 6 valid routes).
   - **Step 1 sub-step 2 & Wrong Approach 1:** State the exact Kriging specification (or update the Kriging shortcut figures to reproducible Exponential Ordinary Block Kriging `13.05, 11.66, 12.04, 12.58` with Q-space std ratio `0.387` / variance ratio `0.230`, and empirical vs model Q-space 400 m cluster std ratio `0.670` vs `0.677`) so an independent auditor reproduces every shortcut number directly.
   - **Step 2 sub-step 3 & Wrong Approach 1:** Clarify "compartment-mean quartz-enthalpy steam-fraction MAE `0.0009` (per-sample MAE `0.0295`, versus `0.2171` for zero-flash raw concentration models)" so neither aggregation level reads ambiguously.
