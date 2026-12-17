# task2: Skjoldafjord Deep-Basin Hypoxia Compliance Timing (2027-Q2 to 2028-Q1)

## Stump core

```
| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| 2027-Q2 | 1 | 0.8992 | 0.0199 | 1.309 | 1.207 | 1.309 | S1 |
| 2027-Q3 | 1 | 1.354 | 0.0313 | 0.9897 | 0.9555 | 0.9897 | S2 |
| 2027-Q4 | 1 | 1.107 | 0.0221 | 0.708 | 0.7029 | 0.708 | S3 |
| 2028-Q1 | 1 | 0.7163 | 0.0369 | 0.9307 | 0.859 | 0.9307 | forced |

| Run route | Call | 2027-Q2 | 2027-Q3 | 2027-Q4 | 2028-Q1 |
|---|---|---|---|---|---|
| calibrated | wrong | 0.7367 | 0.7641 | 0.6644 | 0.5572 |
| cutoff | wrong | 1.158 | 0.9617 | 0.7914 | 0.8677 |
| generous | wrong | 1.396 | 3.98 | 3.055 | 1.099 |
| hedge | wrong | 1.206 | 1.078 | 0.8057 | 0.8764 |

| Figure | Step | Golden | Band (3% floor) | S1 lost | S2 lost | S3 lost | Reflex route |
|---|---|---|---|---|---|---|---|
| D_2027Q2 | R1 | 153.5 | 148.7 to 154.5 | moves | - | - | lost |
| D_2027Q3 | R1 | 123.1 | 121.2 to 130.7 | moves | - | - | lost |
| D_2027Q4 | R1 | 113.2 | 108.1 to 114.5 | moves | - | - | lost |
| D_2028Q1 | R1 | 124.9 | 122.8 to 133.8 | moves | - | - | lost |
| Rbio_Q1 | R2 | 48.25 | 47.57 to 49.19 | - | moves | - | lost |
| Rbio_Q2 | R2 | 61.86 | 60.57 to 62.99 | - | moves | - | lost |
| Rbio_Q3 | R2 | 209.9 | 208 to 210.5 | - | moves | - | lost |
| Rbio_Q4 | R2 | 178 | 176.7 to 179.1 | - | moves | - | lost |
| Jp2026_Central | R3 | 3.733 | 3.355 to 3.998 | - | - | moves | lost |
| Jp2026_Inner | R3 | 4.89 | 4.718 to 5.368 | - | - | moves | lost |
| Jp2026_Outer | R3 | 3.201 | 3.048 to 3.334 | - | - | moves | lost |
| Jp_2027Q2 | R3 | 4.225 | 4.14 to 4.487 | - | - | moves | lost |
| Jp_2027Q3 | R3 | 4.289 | 4.198 to 4.564 | - | - | moves | lost |
| Jp_2027Q4 | R3 | 4.353 | 4.256 to 4.642 | - | - | moves | lost |
| Jp_2028Q1 | R3 | 4.417 | 4.314 to 4.719 | - | - | moves | lost |

| Step | Stumps | Share |
|---|---|---|
| R1 | S1 | 25.0 |
| R2 | S2 | 25.0 |
| R3 | S3 | 25.0 |

| Route | Call | v6 rubric |
|---|---|---|
| golden | right | 100 |
| R1 lost alone | wrong | 60 |
| R2 lost alone | wrong | 60 |
| R3 lost alone | wrong | 60 |
| R1 and R2 lost | wrong | 35 |
| R1 and R3 lost | wrong | 35 |
| R2 and R3 lost | wrong | 35 |
| S1 fixed alone | wrong | 35 |
| S2 fixed alone | wrong | 35 |
| S3 fixed alone | wrong | 35 |
| reflex route (every stump lost) | wrong | 10 |
| rigorous standard route | wrong | 10 |
| calibrated run route | wrong | 10 |
| cutoff run route | wrong | 10 |
| generous run route | wrong | 10 |
| hedge run route | wrong | 10 |

CORE PASS level 5  task2
```

Unobserved part: The forward four-quarter Hypoxic-Stress Exceedance Ratio `Psi_q = (D_base_q + tau_res_q * R_bio_q * (J_P(t_q) / J_ref)^0.65) / O_crit` for Skjoldafjord's deep compliance stratum (85 to 160 m) across `2027-Q2` through `2028-Q1` depends on three physically unobserved structural quantities no column directly holds: (1) the true tidally unaliased sub-sill baseline oxygen deficit `D_base_q` (`umol/kg`), (2) the true in-situ seasonal biological oxygen consumption rate `R_bio_q` (`umol/kg/yr`) stripped of continuous vertical diapycnal diffusion and lateral sill entrainment, and (3) the true unmixed contemporary surface phosphorus deposition flux `J_P(t_q)` (`g P/m^2/yr`) before benthic bioturbation dilution.

Instruments: (1) `synoptic_ctd_transects_2023_2026.csv` samples the deep basin every 15 days at nominal 10:00 UTC, aliasing the four principal IHO internal-tide harmonics (`M2` into a 943.65-day multi-year rising wave, `S2` into a positive +25 umol/kg DC offset, `K1` into a 365.24-day wave peaking in spring `Q2` and troughing in late autumn, and `O1` into a 263.32-day wave); read raw by OLS, GAM, or HistGBT it files `D_2027Q2 = 207.7 to 243.0 umol/kg` (vs golden `153.5`), flagging `2027-Q2` falsely. Companion irregular-hour casts in `opportunistic_ferrybox_profiles.ndjson` sample across all 24 hours of UTC but sit in the mid-depth transit layer (`-34.0 umol/kg` offset), so read raw they understate deep-basin deficit; companion hourly surface sea level in `outer_pier_tide_gauge_hourly.sqlite` sits in exact 90-degree baroclinic phase quadrature with deep-basin internal-tide displacement, yielding `lag-0 corr = -0.040` on synoptic casts and `+0.001` on ferrybox casts. (2) `moored_basin_oxygen_profiles_2023_2026.csv` records weekly sub-sill oxygen drawdown (`-dO2/dt`) while weekly respiration fluctuations simultaneously steepen oxygen gradients (`D_O2`, `Del_O2`); read raw or via Ridge, HistGBT, or direct O2-gradient OLS it achieves `R^2 = 0.979` and 5-fold CV RMSE `4.35 to 5.05` (beating the PDE budget's `10.64`) while understating `R_bio_Q3` at `66.6 to 92.6` (vs golden `209.9`). Companion conservative hydrography in `sill_boundary_thermohaline_moorings.tsv` provides non-collinear Salinity `S` and Potential Temperature `T` (`cond = 1.85`) free of biological consumption to invert `K_z = 2.601e-4 m^2/s` and seasonal `q_in = [1.152, 0.851, 1.346, 2.205] yr^-1`. (3) `fjord_sediment_core_geochemistry.csv` records depth-sliced buried phosphorus across 15 cores in 3 seabed zones while `radionuclide_core_chronology.xlsx` records excess `210Pb` and `137Cs` activity profiles; depth-age mapping and Cubic-Spline GAM (`R^2 = 0.981`, 5-fold core-CV RMSE `0.0372` vs PDE `0.0356`) read `J_P_2027Q4 = 2.49 to 2.79` (vs golden `4.353 g P/m^2/yr`) because active benthic bioturbation (`L_b = 5.2 to 6.1 cm`, `D_b = 2.4 to 3.5 cm^2/yr`) smears recent 2016 to 2026 phosphorus loading downward.

Referee: Three distinct, non-overlapping out-of-sample physical diagnostics, none of which touches the forward target window or uses uniform template scaffolds: (a) Step 2 independent 3rd-tracer Total Alkalinity (`TA`) conservation closure RMS across 64 quarterly surveys in `basin_alkalinity_tracer_surveys.xlsx`, where golden `(K_z, q_in)` achieves `1.36 umol/kg/yr` with zero free parameters vs `11.85` for no-transport rivals (`direct`, `rigorous`) and `14.97` for the salinity-only shortcut; (b) Step 1 cross-platform lunar-phase residual invariance across 8 `M2` phase bins on irregular-hour ferrybox casts, where golden achieves `F = 0.42` vs `11.75` for GAM, `12.01` for HistGBT, and `17.18` for OLS; (c) Step 3 independent 1986 Chernobyl `137Cs` impulse-response RMS using `(w, L_b, D_b)` fitted strictly to `210Pb_ex`, where golden achieves `1.26 Bq/kg` vs `7.32 Bq/kg` under zero bioturbation (`D_b = 0`).

Strongest standard route: Every frontier standard route fails all three open members (`2027-Q2`, `2027-Q3`, `2027-Q4`) and lands on breach vector `(1, 0, 0, 0)` (isolated Q2 breach -> no mandatory activation) earning `10/100` on v6: (1) on `2027-Q2`, Cubic-Spline GAM (which crushes OLS 5x on synoptic 5-fold CV: `5.02` vs `24.67`) predicts `D_2027Q2 = 243.0` (`Psi_2027Q2 = 1.309`), and HistGradientBoosting (LightGBM) predicts `207.7` (`Psi_2027Q2 = 1.120`), both refuted by lunar-phase `F = 11.75 to 12.01` on `opportunistic_ferrybox_profiles.ndjson`; (2) on `2027-Q3`, Ridge and HistGBT apparent oxygen drawdown (which beat the PDE budget more than 2x on primary O2 5-fold CV: `4.48 to 5.05` vs `10.64`, `R^2 = 0.979`) predict `R_bio_Q3 = 90.9 to 91.0` (`Psi_2027Q3 = 0.928 to 0.990`), and direct O2-gradient OLS suffers oxycline simultaneity predicting `66.6`, all refuted by `TA` closure RMS `11.85` on `basin_alkalinity_tracer_surveys.xlsx`; (3) on `2027-Q4`, deep-`210Pb` Cubic-Spline GAM (`R^2 = 0.981`, 5-fold core-CV RMSE `0.0372`) and HistGBT predict `J_P_2027Q4 = 2.30 to 2.60` (`Psi_2027Q4 = 0.708 to 0.730`), refuted by 1986 `137Cs` impulse RMS `7.32 Bq/kg` on `radionuclide_core_chronology.xlsx`.

Said out loud: (S1) "The 15-day fixed-hour synoptic CTD transects alias lunar semidiurnal M2 and diurnal O1/K1/S2 internal tides into multi-year and seasonal waves in 90-degree phase quadrature with outer-pier sea level" still leaves 4 dependent multi-record steps (aligning UTC clocks across transects and ferrybox casts, specifying exact IHO astronomical frequencies, jointly estimating the mid-depth platform offset alongside secular and seasonal harmonics, and verifying lunar-phase invariance across platforms); a one-step fix (adding a 3-hour lagged sea-level control) files `D_2027Q2 = 195.7` (`Psi_2027Q2 = 1.122`), misses the call, and keeps `0%` of Step 1. (S2) "Apparent deep-basin oxygen drawdown during stagnant weeks understates true in-situ biological consumption by continuous vertical diapycnal diffusion and lateral sill entrainment resupply" still leaves 4 dependent multi-record steps (screening flushing-event weeks, forming finite-volume vertical curvature and sill contrast for both Salinity and Temperature, jointly inverting `K_z` and four seasonal `q_in_s` coefficients, and closing independent Total Alkalinity before reconstructing oxygen resupply); a one-step fix (salinity-only `K_z` with `q_in = 0`) files `R_bio_Q3 = 118.3` (`TA` RMS `14.97`), misses the call, and keeps `0%` of Step 2. (S3) "Active seabed bioturbation mixes recent surface phosphorus deposition downward into older sediment, diluting top-core concentrations and broadening the 1986 137Cs horizon" still leaves 4 dependent multi-record steps (constructing the finite-volume advection-biodiffusion PDE operator per seabed zone, inverting `(w_m, L_b_m, D_b_m)` from `210Pb_ex`, validating 1986 `137Cs` impulse broadening without tuning, and performing regularized Fredholm deconvolution and area-weighted forward projection); a one-step fix (discarding the top 6 cm mixed layer and extrapolating from deeper slices) files `J_P_2027Q4 = 1.548`, misses the call, and keeps `0%` of Step 3.

Worth: S1 on `2027-Q2` moves `Psi_2027Q2` by `0.471` (`23.7` times the 14-variant family spread `0.0199`; golden `0.8992`, margin `0.1008 = 5.07x` spread); S2 on `2027-Q3` moves `Psi_2027Q3` by `0.400` (`12.8` times the family spread `0.0313`; golden `1.354`, margin `0.354 = 11.31x` spread); S3 on `2027-Q4` moves `Psi_2027Q4` by `0.145` (`6.6` times the family spread `0.0221`; golden `1.107`, margin `0.107 = 4.84x` spread). All 15 graded figures have bands `max(3%, 14-variant spread)` holding all 14 variants.

Regimes: `2027-Q2` (spring snowmelt flushing, short residence `tau_res = 0.20`, dominated by Step 1 baseline aliasing), `2027-Q3` (summer pycnocline lock, `tau_res = 0.45`, peak biological consumption dominated by Step 2 PDE resupply), `2027-Q4` (autumn pre-renewal stagnation, `tau_res = 0.38`, consecutive-breach persistence dominated by Step 3 benthic phosphorus deconvolution), and `2028-Q1` (winter coastal ventilation, `tau_res = 0.16`, forced below `1.00` under all honest models at `0.7163`, `7.69x` spread margin). Every stump operates across the full multi-year physical archive and cannot be checked on a single isolated quarter.

Sharp: (S1) What makes the easy answer wrong: fixed-hour 15-day sampling aliases M2/S2/K1/O1 internal tides while 90-degree baroclinic quadrature hides them at lag-0; what gives the right answer away: cross-platform lunar-phase residual invariance (`F = 0.42` vs `11.75 to 17.18`); what stops a quick patch: single-lag sea-level regression keeps `0%` of Step 1 because barotropic-to-baroclinic gain ratios differ across constituents; what stops over-correction: stripping uncalibrated tide amplitude pushes `2027-Q4` below `1.00` (`(0, 1, 0, 0)`); zero observational equivalence: joint design matrix `cond = 9.54`. (S2) What makes the easy answer wrong: continuous vertical diapycnal diffusion and lateral sill entrainment mask 56% of biological oxygen uptake while oxycline simultaneity biases direct O2-gradient regressions downward; what gives the right answer away: out-of-sample Total Alkalinity conservation closure (`RMS = 1.36` vs `11.85`); what stops a quick patch: salinity-only diffusivity (`q_in = 0`) fails `TA` closure (`14.97`) and keeps `0%` of Step 2; what stops over-correction: open-ocean diffusivity pushes `2027-Q2` over `1.00` (`(1, 1, 1, 0)`); zero observational equivalence: `(S, T)` Jacobian `cond = 1.85`. (S3) What makes the easy answer wrong: seabed bioturbation (`L_b = 5.2 to 6.1 cm`) smears post-2016 phosphorus surges downward; what gives the right answer away: 1986 Chernobyl `137Cs` impulse broadening (`RMS = 1.26` vs `7.32 Bq/kg`); what stops a quick patch: truncating the top 6 cm destroys post-2013 loading history and keeps `0%` of Step 3; what stops over-correction: excessive mixed-layer thickness inflates `2027-Q2` above `1.00` (`(1, 1, 1, 0)`); zero observational equivalence: `210Pb_ex` curvature plus `137Cs` impulse pins `(w, L_b, D_b)` uniquely per zone.

Earns: Golden `100`; any 1 hard step lost alone + missed call = `60` (`R1`, `R2`, `R3` each `60`); any 2 hard steps lost + missed call = `35` (`R1+R2`, `R1+R3`, `R2+R3` each `35`, well under the `<= 45` target and `< 50` bar); any single stump fixed alone on the reflex route = `35`; reflex route (`S1+S2+S3` lost) = `10`; direct naive OLS = `10`; naive hurried (pooled+eta) = `10`; rigorous frontier GAM/Ridge = `10`; frontier HistGBT/LightGBM = `10`; all four run routes (`calibrated`, `cutoff`, `generous`, `hedge`) = `10`. Every single graded figure (`0/15`) is missed by the reflex, direct, and rigorous routes.

## Build brief

World: Vestland Fjord Environmental Directorate operates the Skjoldafjord Marine Observatory on the western coast of Norway (currency NOK; outer sill depth 65 m, deep basin 190 m, statutory compliance stratum 85 to 160 m, three seabed depositional zones: Inner Trough 35%, Central Sump 40%, Outer Slope 25%). Director of Coastal Hydrography Operations Harald Kristoffersen oversees the 2027-Q2 through 2028-Q1 diffuser-barge oxygenation schedule, supported by oceanographers Martine Helland, Kjetil Johansen, and Laila Danielsen. The observatory archives data from four physically distinct monitoring systems: 15-day daytime synoptic CTD vessel transects, opportunistic commercial-ferry mid-depth sensor casts, an outer-pier hourly sea-level tide gauge, moored sub-sill thermohaline/oxygen strings plus quarterly bottle alkalinity surveys, and triennial multi-core seabed geochemistry and radiometric dating campaigns.

Frozen: Exact `core.py` physical parameters, statutory constants (`O_crit = 190.0 umol/kg`, `J_ref = 2.50 g P/m^2/yr`, `gamma = 0.65`, `tau_res = (0.20, 0.45, 0.38, 0.16)`, threshold `Psi_q > 1.00` for 2+ consecutive quarters), astronomical frequencies (`M2`, `S2`, `K1`, `O1`, `N2`), radionuclide decay constants (`210Pb` half-life `22.23 yr`, `137Cs` half-life `30.17 yr`), seeds `(202711, 202722, 202733)`, all 15 golden figures and bands, the full `2^3` counterfactual flip behavior across all 7 non-empty error subsets, and the golden call: Activate Mandatory Tier-2 Deep-Basin Oxygenation starting `2027-Q3` through `2027-Q4`.

Files: 12 usable files across 4 categories (tabular CSV/TSV, structured database/JSON/Excel, governing policy PDF, and operational logs), with zero README/manifest/data-dictionary files and zero 1-to-1 per-record companion oracles:
1. `skjoldafjord_hypoxia_compliance_protocol_2027.pdf` (governing standard, pure WHAT): pins the statutory compliance stratum (`85 to 160 m`), the forward evaluation cycle (`2027-Q2` through `2028-Q1`), `O_crit = 190.0 umol/kg`, `J_ref = 2.50 g P/m^2/yr`, `gamma = 0.65`, quarterly `tau_res`, seabed zone area weights (`0.35, 0.40, 0.25`), the `Psi_q` identity, the consecutive-quarter Mandatory Tier-2 Oxygenation activation rule (`Psi_q > 1.00` for 2+ consecutive quarters), and plain-language physical consistency standards (residuals independent of tidal cycle, transport parameters closing conservative chemical mass balance, and seabed chronology reproducing historical nuclear fallout horizons) while leaving all estimation methods 100% silent.
2. `synoptic_ctd_transects_2023_2026.csv` (large messy CSV #1, ~24,800 rows): depth-binned CTD casts across 8 transect stations over 97 fixed-hour 15-day campaigns (2023 to 2026); process-native hygiene includes mixed `mL/L` and `mg/L` dissolved-oxygen optical/Winkler channels requiring UNESCO EOS-80 potential-density conversion to `umol/kg` and Norwegian CET/CEST local timestamps with daylight-saving offsets reconciled to UTC.
3. `opportunistic_ferrybox_profiles.ndjson` (domain-native JSON lines, 420 irregular-hour casts): commercial coastal ferry mid-depth profiling casts spanning all 24 hours of UTC across 2023 to 2026, carrying seawater temperature, salinity, and dissolved oxygen from the mid-depth transit layer (constant physical offset `-34.0 umol/kg` relative to the deep compliance stratum).
4. `outer_pier_tide_gauge_hourly.sqlite` (domain-native SQLite database, ~35,064 hourly rows across 2023 to 2026): independent outer-fjord barotropic sea-level elevation `eta_cm` in exact 90-degree phase quadrature with deep-basin internal-tide displacement.
5. `moored_basin_oxygen_profiles_2023_2026.csv` (large messy CSV #2, ~21,600 rows across 208 weekly deployments x depth levels x 3 basin moorings): deep-basin dissolved-oxygen concentration profiles and vertical gradients (`85 to 160 m`) plus sill-overflow renewal weeks; process-native hygiene includes optode biofouling drift calibration coefficients applied per servicing cruise and mixed `mg/L` vs `umol/kg` sensor exports.
6. `sill_boundary_thermohaline_moorings.tsv` (domain-native TSV, ~4,160 rows): weekly conservative Salinity (`PSU`) and Potential Temperature (`deg C`) profiles inside the deep basin, across the upper pycnocline interface, and outside the 65 m sill boundary (for computing `dS/dt`, `D_S`, `Del_S`, `dT/dt`, `D_T`, `Del_T`).
7. `basin_alkalinity_tracer_surveys.xlsx` (domain-native multi-sheet workbook, 64 quarterly-cadence bottle surveys): independent Total Alkalinity (`TA`, `umol/kg`) basin-interior, upper-pycnocline, and outer-sill measurements plus laboratory seawater-density and bottle-calibration reference sheets.
8. `fjord_sediment_core_geochemistry.csv` (large geochemistry CSV, ~22,500 rows: 15 cores x 50 half-cm slices x 3 analytical splits across Inner Trough, Central Sump, and Outer Slope): dry-weight total phosphorus concentration (`mg P/g dry`), dry bulk density (`g/cm^3`), porosity, and compaction thickness per slice.
9. `radionuclide_core_chronology.xlsx` (multi-sheet radiometry workbook): gamma-spectrometry excess `210Pb` (`Bq/kg`), supported `226Ra`, and `137Cs` (`Bq/kg`) depth profiles across the three seabed depositional zones plus seabed bathymetric zone area weights.
10. `observatory_station_registry.json` (structured station metadata): coordinates, depths, seabed zone assignments, mooring servicing dates, and optode zero-drift calibration tables (no hints or method notes).
11. `vestland_precipitation_runoff_normals.xlsx` (unlabelled domain-native distractor #1): 2015 to 2026 monthly regional catchment rainfall and glacial snowmelt discharge climatology (unused by any compliance quantity).
12. `vessel_acoustic_maintenance_log.txt` (unlabelled domain-native distractor #2): research vessel multibeam sonar servicing and dry-dock log (unused by any compliance quantity).

Never filed: Any mention of tidal aliasing, Nyquist limits, lunar phase quadrature, IHO harmonic frequencies (`M2/S2/K1/O1`), oxycline simultaneity, Fickian advection-diffusion PDE inversion, Fredholm integral equations, Tikhonov regularization, bioturbation mixed-layer thickness `L_b` or biodiffusivity `D_b`, or 1986 Chernobyl peak broadening formulas; any 1-to-1 per-cast tidal correction column, per-week oxygen resupply column, or per-slice de-mixed phosphorus column; any README or manifest explaining which file solves which step; any memo ranking quarters or naming an incumbent forecast.

Goldens: Three domain-native deliverables holding one exact reconciled set of numbers from `figures.json`:
- `oxygenation_schedule_2027_2028.csv`: operational diffuser-barge dispatch table listing `2027-Q2` through `2028-Q1` with `D_base_umol_kg`, `R_bio_umol_kg_yr`, `J_P_g_m2_yr`, `Psi_exceedance_ratio`, `breach_flag`, and `tier2_oxygenation_status` (`Standby`, `Activate`, `Activate`, `Standby`).
- `skjoldafjord_hypoxia_diagnostics.xlsx`: authentic observatory workbook opening on `Intervention Call` (the `2027-Q3` through `2027-Q4` recommendation and quarterly compliance trajectory), followed by `CTD Harmonic Dealiasing`, `Basin Oxygen Budget`, `Sediment Phosphorus Flux`, `Compliance Trajectory`, and `Sensitivity Summary` (concise operational sensitivity notes across the 14 model variants and standard-method comparison).
- `skjoldafjord_oxygenation_brief.pptx`: concise 6-slide operations briefing opening on Slide 1 with the `2027-Q3` through `2027-Q4` Mandatory Tier-2 Oxygenation activation call, followed by quarterly baseline hydrography, deep-basin oxygen resupply budget, seabed phosphorus loading chronology, and barge mobilization schedule.

Free: Specific station codes, vessel cruise identifiers, realistic optode servicing dates, precipitation climatology series, sonar maintenance notes, chart color palettes, and slide typography, provided all containers are generated via `officepdf.py` and scrubbed via `postprocess.py`.

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: De-aliased sub-sill baseline oxygen deficit (`2027-Q2` to `2028-Q1`) | hard | S1 | `D_2027Q2 = 153.5`, `D_2027Q3 = 123.1`, `D_2027Q4 = 113.2`, `D_2028Q1 = 124.9 umol/kg` | 25.0 |
| Independent step 2: Conservative-tracer PDE-inverted seasonal biological oxygen consumption | hard | S2 | `Rbio_Q2 = 61.86`, `Rbio_Q3 = 209.9`, `Rbio_Q4 = 178.0`, `Rbio_Q1 = 48.25 umol/kg/yr` | 25.0 |
| Independent step 3: Bioturbation-deconvolved benthic phosphorus deposition flux | hard | S3 | 2026 zones `4.890, 3.733, 3.201` and quarterly basin flux `4.225, 4.289, 4.353, 4.417 g P/m^2/yr` | 25.0 |

Pair test: Verified in `generator/core.py` (`PASS steps independent`): zero graded figures move when another step's stump is lost (`R1` moves only with `S1`, `R2` moves only with `S2`, `R3` moves only with `S3`). Dropping each step alone flips the call to a distinct wrong vector: `S1` alone -> `(1, 1, 1, 0)` (premature activation in `2027-Q2`, `Psi_2027Q2 = 1.370`), `S2` alone -> `(0, 0, 0, 0)` (no activation, `Psi_2027Q3 = 0.953`), `S3` alone -> `(0, 1, 0, 0)` (isolated Q3 spike only, `Psi_2027Q4 = 0.961`). Dropping any pair also flips the call with zero cancellation: `S1+S2` -> `(1, 1, 0, 0)`, `S1+S3` -> `(1, 1, 0, 0)`, `S2+S3` -> `(0, 0, 0, 0)`, and all three `S1+S2+S3` -> `(1, 0, 0, 0)`.

Combine: The three heterogeneous physical outputs (`umol/kg`, `umol/kg/yr`, and `g P/m^2/yr`) combine nonlinearly via `Psi_q = (D_base_q + tau_res_q * R_bio_q * (J_P(t_q) / 2.50)^0.65) / 190.0` for `q in {2027-Q2, 2027-Q3, 2027-Q4, 2028-Q1}`. Mandatory Tier-2 Oxygenation activates at the start of any run of 2+ consecutive quarters with `Psi_q > 1.00`: golden `Psi = [0.899, 1.354, 1.107, 0.716]` -> `(0, 1, 1, 0)` -> Activate `2027-Q3` through `2027-Q4`. Combine `Psi_q` figures require all three steps and are strictly ungraded; only the Recommendation (`15`) and each step's own standalone figures (`25` each) carry points.

Points shape: Level 5 all-hard shape (`25.0 / 25.0 / 25.0` across 3 independent hard steps = `75.0`, plus `15` Recommendation and `10` Instruction Following = `100`; largest single criterion `12.5 < 20`). One hard step lost alone earns `60`; any two hard steps lost earn `35` (`<= 45` target, strictly below `50` bar); reflex route and every standard/frontier ML rival earn `10`.

## Alternative paths

Valid routes: All 14 defensible physical-model variants across the three steps land inside every graded figure's band and hold the exact golden call `(0, 1, 1, 0)` (Activate `2027-Q3` through `2027-Q4`), including: (1) adding minor IHO tidal constituents `N2`, `P1`, `K2`, dropping semiannual terms, inverse-variance or equal-platform weighting, Huber IRLS, station fixed effects, or campaign-level averaging in Step 1 (`D_2027Q2` stays in `148.7 to 154.5 umol/kg`); (2) seasonal vs constant `K_z`, alternative `S/T` noise weights, joint 3-tracer `S+T+TA` inversion, standardized Ridge, +/-1-week flushing buffers, trimmed/median seasonal aggregation, or Huber IRLS in Step 2 (`Rbio_Q3` stays in `208.0 to 210.5 umol/kg/yr`); (3) Tikhonov smoothing `lambda in [5, 14]`, 7 to 10 year trend projection windows, parametric softplus ramp or piecewise-linear forward deconvolution, joint `210Pb + 137Cs` chronology fit, or smooth logistic bioturbation cutoff in Step 3 (`Jp_2027Q4` stays in `4.256 to 4.642 g P/m^2/yr`).

Wrong approaches: (1) Frontier nonparametric ML / GAM / Ridge route (`Cubic-Spline GAM` on synoptic CTD transects + `Ridge` apparent oxygen drawdown + deep-`210Pb` `Cubic-Spline GAM` on sediment cores): wins or matches primary-table 5-fold CV on all three steps (`Step 1 GAM 5.02` vs `OLS 24.67`; `Step 2 Ridge 5.05` vs `PDE 10.64`; `Step 3 GAM 0.0372` vs `PDE 0.0356`) yet predicts `Psi = [1.309, 0.990, 0.708, 0.931]` -> `(1, 0, 0, 0)` (isolated `2027-Q2` breach, no mandatory activation, `10/100`), refuted decisively by lunar-phase invariance (`F = 11.75` vs `0.42`), Total Alkalinity conservation (`RMS = 11.85` vs `1.36 umol/kg/yr`), and 1986 `137Cs` impulse broadening (`RMS = 7.32` vs `1.26 Bq/kg`). (2) Frontier HistGradientBoosting (LightGBM) route across all three primary tables predicts `Psi = [1.120, 0.928, 0.730, 0.723]` -> `(1, 0, 0, 0)` (no activation, `10/100`), refuted by the same three physical diagnostics (`F = 12.01`, `TA RMS = 11.85`, `137Cs RMS = 7.32`). (3) Direct naive OLS / apparent-drawdown / whole-core `210Pb` route predicts `Psi = [1.207, 0.955, 0.703, 0.859]` -> `(1, 0, 0, 0)` (`10/100`), failing every physical diagnostic.

## Draw

Analysis type: Anomaly Detection & Diagnostics (`anomaly-detection`)
Answer shape: A timeline of what went wrong and when (`timeline`, shape `17`: `periods-around-a-change-point`)
Weight: Validation (`validation`: proving each physical inverse model holds on independent cross-platform, 3rd-tracer, and fallout-horizon diagnostics while primary-table CV favors wrong models)
Data-native sentence: Stratified fjord deep-basin hypoxia compliance timing across 2027-Q2 through 2028-Q1, governed by super-Nyquist internal-tide harmonic separation, conservative-tracer advection-diffusion oxygen budgeting, and radionuclide-constrained sediment bioturbation deconvolution.
People: Harald Kristoffersen (Director of Coastal Hydrography Operations), Martine Helland (Senior Physical Oceanographer), Kjetil Johansen (Hydrographic Monitoring Lead), Laila Danielsen (Marine Geochemist), drawn via `guard.py names --geo Norway --seed 2027`.

## Deep reasoning

Task type: `physical-environmental-sciences / environmental-monitoring-exceedance` (official client domain and task type serving `anomaly-detection`)
Domain test: Only physical-oceanographic and radiogeochemical inverse modeling across astronomical internal-tide quadrature aliasing, finite-volume Fickian conservative-tracer conservation (`S`, `T`, `TA`), and `210Pb`/`137Cs` advection-biodiffusion Fredholm deconvolution recovers the true `2027-Q3` through `2027-Q4` activation window; swapping marine hydrography nouns for retail, finance, or HR breaks baroclinic quadrature, seawater conservation laws, and radioactive half-life physics.
Swap: Replacing fjord basins with retail stores or loan books destroys the exact astronomical periods (`M2`, `S2`, `K1`, `O1`), 90-degree tidal phase quadrature, conservative seawater tracer PDE closure, and 1986 Chernobyl `137Cs` fallout horizon; the math is native to coastal physical oceanography.
Where the weight sits: Validation and inverse physical modeling across three independent multi-record monitoring archives where in-file 5-fold CV and lag-0 correlations systematically favor the wrong models.
Layer 1: Process-native oceanographic data cleaning: UNESCO EOS-80 oxygen unit harmonization (`mL/L` and `mg/L` to `umol/kg`), Norwegian CET/CEST-to-UTC daylight-saving reconciliation, optode servicing biofouling drift correction, and core-slice dry-bulk-density reconciliation, plus two unlabelled non-CSV domain distractors (`vestland_precipitation_runoff_normals.xlsx`, `vessel_acoustic_maintenance_log.txt`).
Not one thing: Three completely disjoint physical archives (`synoptic CTD + ferrybox + tide gauge`, `moored O2 + sill S/T + TA surveys`, and `sediment P cores + 210Pb/137Cs radiometry`), three distinct physical dimensions (`umol/kg`, `umol/kg/yr`, `g P/m^2/yr`), three distinct failure axes (`when`, `what`, `unit`), and all 7 non-empty subsets of errors flip the call.
One-fact test: Naming any single mechanism still leaves 4 dependent multi-record estimation steps and rescues 0% of its step under a one-step fix (`one_fact_shortcut` keeps `0%` on `S1`, `S2`, `S3` in `core.py`) and at most `2 of 6` chain results even if solved fully.
Not semantics: Every unit, stratum depth (`85 to 160 m`), window, and statutory formula is stated plainly in the governing PDF; cleaning every column and applying every definition literally still leaves standard models at `10/100`.
Not rule application: The consecutive-quarter activation rule (`Psi_q > 1.00` for 2+ quarters) is one line; the difficulty sits entirely in recovering the three unobserved physical inputs to `Psi_q`.
Estimand: Exact forward four-quarter trajectory `(D_base_q, R_bio_q, J_P(t_q))` feeding `Psi_q` and the Mandatory Tier-2 Oxygenation activation window (`2027-Q3` through `2027-Q4`).
No decoy: Zero planted defects, zero hidden rules, zero incumbent memos or pre-ranked tables; every archive simulates real Norwegian fjord oceanography across all observations.
No replay: Forward-facing `2027-Q2` through `2028-Q1` operational schedule beyond the 2023 to 2026 historical record (`2026` core top); nothing replays a historical alert rule.
Pinned: Every operational WHAT constant, depth stratum, zone weight, formula, and physical consistency standard is pinned in `skjoldafjord_hypoxia_compliance_protocol_2027.pdf`; all 14 defensible model variants and 3 independent random seeds hold the exact golden call with `>= 4.8x` spread margin.
Run forecast: Frontier 33-minute multi-agent solvers run EDA, clean EOS-80 units and UTC clocks, inspect lag-0 tide correlations (`~0.00`), run 5-fold CV choosing GAM/HistGBT on CTD transects (`RMSE 5.02`), Ridge/HistGBT on moored O2 drawdown (`R^2 = 0.979`, beating PDE 2x on CV), and deep-`210Pb` GAM on sediment cores (`R^2 = 0.981`), landing on `(1, 0, 0, 0)` and scoring `10/100` (or `35/100` even if one hard step cracks).
Strategy label: `UNTESTED` (brand-new Architecture 2 with three newly registered lessons; zero closed OS-55 strategies, zero closed reflexes).
Depth level: 5 (three genuinely independent all-hard steps; every non-empty error subset flips the call across 5 distinct wrong answers).
Lesson: `sub_nyquist_tidal_aliasing_bias`, `conservative_tracer_pde_budget_inversion`, and `sediment_bioturbation_pde_deconvolution`.

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | Harmonized UTC multi-sensor dataset (EOS-80 oxygen conversion, CET/CEST alignment, flushing-week flag, dry-bulk-density table) | assembly-reconciliation | Governing protocol units and station servicing registry | Exact on cleaned schema | narrow look: skips EOS-80 density conversion or leaves CET/CEST shift unaligned | - | Foundation (ungraded) |
| R2 | De-aliased sub-sill baseline oxygen deficit (`D_2027Q2 = 153.5`, `D_2027Q3 = 123.1`, `D_2027Q4 = 113.2`, `D_2028Q1 = 124.9 umol/kg`) | missingness-measurement | Joint super-Nyquist harmonic + seasonal + secular fit across synoptic CTD and irregular ferrybox casts | `148.7-154.5`, `121.2-130.7`, `108.1-114.5`, `122.8-133.8` (`max(3%, 14-variant spread)`) | self-confirming check: fits Cubic-Spline GAM or HistGBT on synoptic CTD after flat lag-0 tide check (`207.7 to 243.0` in Q2) | R1 | Step 1 result |
| R3 | Cross-platform lunar-phase residual invariance check (8-bin M2 `F = 0.42` vs GAM `11.75`, HistGBT `12.01`, OLS `17.18`) | validation | Irregular-hour ferrybox cast residuals binned by astronomical M2 phase | `F < 2.0` (p > 0.05) for valid model vs `F > 10.0` for rivals | dismissed own evidence: checks only synoptic 5-fold CV and lag-0 sea-level correlation, never testing lunar-phase invariance | R2 | Step 1 verification (ungraded) |
| R4 | Conservative-tracer PDE-inverted seasonal biological oxygen consumption (`Rbio_Q2 = 61.86`, `Q3 = 209.9`, `Q4 = 178.0`, `Q1 = 48.25 umol/kg/yr`) verified by 3rd-tracer TA closure (`RMS = 1.36` vs `11.85`) | modeling | Joint `(S, T)` finite-volume advection-diffusion inversion (`K_z = 2.601e-4 m^2/s`, seasonal `q_in`) verified out-of-sample on Total Alkalinity | `60.57-62.99`, `208.0-210.5`, `176.7-179.1`, `47.57-49.19` (`max(3%, 14-variant spread)`) | method shortcut: uses Ridge/HistGBT apparent drawdown (`R^2 = 0.979`, CV `4.48-5.05`) or direct O2-gradient OLS (`66.6-91.2` in Q3) | R1 | Step 2 result |
| R5 | Bioturbation-deconvolved benthic phosphorus flux (`2026` zones `4.890, 3.733, 3.201`; quarterly `4.225, 4.289, 4.353, 4.417 g P/m^2/yr`) verified by 1986 `137Cs` impulse RMS (`1.26` vs `7.32 Bq/kg`) | forecasting | Zone-specific `210Pb_ex` advection-biodiffusion PDE chronology validated on `137Cs` plus regularized Fredholm deconvolution | Zones `4.718-5.368`, `3.355-3.998`, `3.048-3.334`; quarters `4.140-4.487`, `4.198-4.564`, `4.256-4.642`, `4.314-4.719` | unfinished chain: reads deep `210Pb` sedimentation rate `w` and fits depth-age spline GAM (`R^2 = 0.981`) without bioturbation deconvolution (`2.30-2.60` in Q4) | R1 | Step 3 result |
| R6 | Quarterly Hypoxic-Stress Exceedance Ratio (`Psi = [0.899, 1.354, 1.107, 0.716]`) and Mandatory Tier-2 Oxygenation window (`2027-Q3` through `2027-Q4`) | synthesis | Statutory `Psi_q` identity and 2-consecutive-quarter breach trigger in governing protocol PDF | Call `(0, 1, 1, 0)` holds across all 14 variants and 3 seeds (`>= 4.8x` spread margin) | first story: flags `2027-Q2` as an isolated breach `(1, 0, 0, 0)` and recommends no mandatory oxygenation activation | R2, R4, R5 | Combine (ungraded; Recommendation) |

Carry-forward: Step 1 (`R2`, 25 pts) owns all four `D_2027Q2..D_2028Q1` figures, moved strictly by `S1`; Step 2 (`R4`, 25 pts) owns all four `Rbio_Q1..Rbio_Q4` figures, moved strictly by `S2`; Step 3 (`R5`, 25 pts) owns all three 2026 zone fluxes `Jp2026_*` and all four quarterly basin fluxes `Jp_2027Q2..Jp_2028Q1`, moved strictly by `S3`; Recommendation (`15` pts) grades the activation window call `2027-Q3` through `2027-Q4` only, and `Psi_q` Combine values are never graded.

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 Harmonized UTC multi-sensor dataset | Missed | Right | Right |
| R2 De-aliased sub-sill baseline oxygen deficit | Missed | Missed | Right |
| R3 Cross-platform lunar-phase invariance check | Missed | Missed | Right |
| R4 Conservative-tracer PDE biological O2 consumption | Missed | Missed | Right |
| R5 Bioturbation-deconvolved benthic phosphorus flux | Missed | Missed | Right |
| R6 Exceedance trajectory and activation window call | Missed | Missed | Right |
| Roughly | 0 of 6 | 1 of 6 | 6 of 6 |

Measured by: .agents/skills/stumping/effort.py on generator/effort.json (paper estimate proved in generator/core.py)
Largest single hint: Naming the sub-Nyquist tidal aliasing mechanism in Step 1 rescues 2 of 6 results (`R2` and `R3`) only if the solver then executes all 4 harmonic modeling steps, while leaving `R4`, `R5`, and `R6` missed (and a one-step patch rescues 0 of 6).
Pair estimate: 10 (every naive and frontier ML/GAM/Ridge/HistGBT careful-but-hurried pass earns 10/100 on v6; even if a 2.5-hour multi-agent run cracks one hard step completely, losing two hard steps plus the call earns 35/100, strictly under the 45 target and 50 bar).

## Hidden factor record

| Factor | Real or constructed | Only in deciding units | Found by | Fix depth | Verdict |
|---|---|---|---|---|---|
| Sub-Nyquist internal-tide aliasing (M2/S2/K1/O1) in 90-deg baroclinic quadrature | Real (standard physical oceanography of fortnightly coastal vessel transects) | No (present across all 97 campaigns, all 8 stations, all 4 years, and all 420 ferrybox casts) | Cross-platform lunar-phase residual ANOVA (`F = 11.75` vs `0.42`) after flat lag-0 tide check | Deep (4-step super-Nyquist harmonic + platform offset joint inversion) | Keep |
| Continuous vertical diapycnal diffusion and lateral sill entrainment under oxycline simultaneity | Real (standard sub-sill fjord advection-diffusion oxygen budget) | No (present across all 208 weeks, all 4 seasons, and all 3 moorings) | Independent 3rd-tracer Total Alkalinity conservation closure (`RMS = 1.36` vs `11.85`) | Deep (4-step coupled `(S, T)` finite-volume PDE inversion and oxygen-resupply reconstruction) | Keep |
| Active benthic bioturbation mixing across seabed depositional zones | Real (standard marine radiogeochemistry of bioturbated fjord cores) | No (present across all 15 cores, all 50 slices, and all 3 seabed zones) | Independent 1986 Chernobyl `137Cs` impulse broadening (`RMS = 1.26` vs `7.32 Bq/kg`) | Deep (4-step zone-specific `210Pb` PDE chronology plus regularized Fredholm deconvolution) | Keep |

## Data provenance

Source: Fully synthetic physical-oceanographic and radiogeochemical process simulation generated deterministically in Python (`generator/core.py` and Stage-3 `generator/build.py`), calibrated to real Western Norwegian stratified-fjord hydrography (UNESCO EOS-80 seawater density, exact IHO astronomical tidal frequencies, realistic fjord diapycnal diffusivities `~2.6e-4 m^2/s`, and documented 1986 Chernobyl `137Cs` fallout levels in Vestland sediments).
Behaves like the real thing: Every physical table obeys exact forward conservation equations (astronomical tidal phase propagation, 1D finite-volume Fickian advection-diffusion across `S`, `T`, `TA`, and `O2`, and continuous-time matrix-exponential sediment advection-biodiffusion with exact radioactive decay half-lives) plus realistic sensor noise across all observations.
Genuine patterns: Spring snowmelt stratification vs summer pycnocline lock vs winter coastal ventilation, 90-degree baroclinic sill-velocity quadrature, weekly biological-oxycline covariation, realistic eight-event deep-water sill flushing episodes, and post-2016 watershed phosphorus eutrophication ramp across inner-to-outer bathymetric zones.
Problems by process: Realistic field-monitoring artifacts that mirror Norwegian coastal observatories (mixed Winkler `mL/L` and optode `mg/L` exports requiring EOS-80 conversion, CET/CEST daylight-saving clock shifts across shore and vessel instruments, optode servicing zero-drift tables, and downcore sediment compaction dry-bulk-density profiles) with zero planted traps or row-level oracle columns.
Breadth: 12 usable files spanning 4 format families (`.csv`, `.tsv`, `.sqlite`, `.ndjson`, `.xlsx`, `.json`, `.pdf`, `.txt`), including two large messy CSVs over 20,000 rows (`synoptic_ctd_transects_2023_2026.csv` ~24,800 rows, `moored_basin_oxygen_profiles_2023_2026.csv` ~21,600 rows, plus `fjord_sediment_core_geochemistry.csv` ~22,500 rows) and two unlabelled non-CSV domain distractors.

## Template check

Chain signature: `assembly-reconciliation -> missingness-measurement -> validation -> modeling -> forecasting -> synthesis`
Question form: `when`
Nearest build: `task2 (v1, lineage)` at driver similarity `0.07` and `task1` at driver similarity `0.01`; `skeleton.py check` reports `severity none` against every build, handbook case, and guide case on file, with brand-new `combination_structure` (`multi_period_trajectory_or_timing`), `decision_form` (`timing_or_schedule_choice`), `answer_pattern` (`naive_choice_wrong_window`), and three brand-new lessons.

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Compliance depth stratum | Whole water column (0 to 190 m) vs sub-sill deep compliance stratum (85 to 160 m) | Sub-sill deep compliance stratum (85 to 160 m) | Governing protocol PDF Section 2 pins compliance stratum at 85 to 160 m |
| SF2 | Dissolved oxygen reporting unit | `mg/L`, `mL/L (STP)`, or `umol/kg` seawater | `umol/kg` converted via UNESCO EOS-80 potential density | Governing protocol PDF Section 2 pins `umol/kg` and `O_crit = 190.0 umol/kg` |
| SF3 | Mandatory Tier-2 activation trigger | Any single quarter `Psi_q > 1.00` vs first quarter of 2+ consecutive quarters with `Psi_q > 1.00` | First quarter of any run of 2+ consecutive quarters with `Psi_q > 1.00` (`2027-Q3` through `2027-Q4`) | Governing protocol PDF Section 3 states strict consecutive-quarter activation rule |
| SF4 | Forward quarter evaluation midpoints | Start-of-quarter vs calendar quarter midpoints (`May 15, Aug 15, Nov 15, Feb 15`) | Exact calendar quarter midpoints (`2027-05-15`, `2027-08-15`, `2027-11-15`, `2028-02-15`) | Governing protocol PDF Section 3 pins quarterly midpoint evaluation dates; same call under quarter-average integration |
| SF5 | Synoptic vs ferrybox depth alignment | Pool raw without offset vs allow platform stratum offset (`delta_ferry`) in joint fit | Joint fit with explicit mid-depth ferrybox platform offset evaluated at the deep compliance stratum | Station registry and ferrybox metadata record mid-depth transit intake vs 85 to 160 m deep compliance stratum; raw pooling fails lunar-phase and depth-stratum balance |
| SF6 | Minor tidal constituents and weighting in Step 1 | Principal 4 (`M2, S2, K1, O1`) vs adding `N2, P1, K2`, Huber IRLS, station FE, or WLS | Principal 4 (`M2, S2, K1, O1`) unweighted joint fit | Same call and inside band across all 14 variants (`D_2027Q2` spread `+/-3.76`, margin `5.07x` spread) |
| SF7 | Flushing-event week screening in Step 2 | Include episodic sill-overflow flushing weeks vs exclude renewal-spike weeks from stagnant-period budget | Exclude episodic sill-overflow flushing weeks (`8` documented renewal episodes) | Governing protocol PDF Section 4 defines stagnant-regime biological uptake excluding sill-overflow flushing episodes; same call under +/-1-week exclusion buffer (Variant V11) |
| SF8 | Diffusivity specification and tracer weighting in Step 2 | Constant `K_z` vs seasonal `K_z`, `(S, T)` vs joint `(S, T, TA)`, WLS vs Huber IRLS | Constant `K_z` inverted from `(S, T)` and validated out-of-sample on `TA` | Same call and inside band across all 14 variants (`Rbio_Q3` spread `+/-1.48`, `TA RMS = 1.36`) |
| SF9 | Seabed zone aggregation weights in Step 3 | Equal core count vs bathymetric depositional zone area weights (`0.35, 0.40, 0.25`) | Bathymetric depositional zone area weights (`Inner Trough 0.35`, `Central Sump 0.40`, `Outer Slope 0.25`) | Governing protocol PDF Section 5 and `radionuclide_core_chronology.xlsx` bathymetry sheet pin exact area weights |
| SF10 | Bioturbation depth-profile taper and deconvolution regularizer in Step 3 | Step cutoff vs smooth logistic taper; Tikhonov `lambda in [5, 14]` vs parametric ramp vs piecewise linear | Step mixed layer + Tikhonov `lambda = 8.0` with 8-year linear trend projection | Same call and inside band across all 14 variants (`Jp_2027Q4` spread `+/-0.224`, `Psi_2027Q4` margin `4.84x` spread) |
| SF11 | Threshold boundary equality | `Psi_q >= 1.00` vs strict `Psi_q > 1.00` | Strict `Psi_q > 1.00` | Governing protocol PDF Section 3 pins strict exceedance (`> 1.00`); nearest golden quarter sits `0.1008` away from `1.00` (same call) |
| SF12 | Timestamp reference zone across instruments | Local Norwegian CET/CEST vs UTC | UTC across all sensor streams | Governing protocol PDF Section 2 and observatory metadata pin UTC alignment |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Statutory hypoxia deficit ceiling `O_crit` | `190.0 umol/kg` | `skjoldafjord_hypoxia_compliance_protocol_2027.pdf`, Section 3 |
| Statutory reference benthic phosphorus flux `J_ref` | `2.50 g P/m^2/yr` | `skjoldafjord_hypoxia_compliance_protocol_2027.pdf`, Section 3 |
| Statutory benthic-respiration exponent `gamma` | `0.65` | `skjoldafjord_hypoxia_compliance_protocol_2027.pdf`, Section 3 |
| Quarterly hydraulic residence factor `tau_res` (`Q2, Q3, Q4, Q1`) | `0.20, 0.45, 0.38, 0.16 yr` | `skjoldafjord_hypoxia_compliance_protocol_2027.pdf`, Section 3 |
| Compliance exceedance threshold and consecutive rule | `Psi_q > 1.00` for `>= 2` consecutive quarters | `skjoldafjord_hypoxia_compliance_protocol_2027.pdf`, Section 3 |
| Deep-basin compliance stratum | `85 to 160 m` | `skjoldafjord_hypoxia_compliance_protocol_2027.pdf`, Section 2 |
| Seabed depositional zone area weights | `Inner Trough 0.35, Central Sump 0.40, Outer Slope 0.25` | `skjoldafjord_hypoxia_compliance_protocol_2027.pdf`, Section 5 and `radionuclide_core_chronology.xlsx` |
| IHO astronomical frequencies (`M2, S2, K1, O1, N2`) | Exact physical astronomical constants (`24/12.4206012`, `24/12.0`, `24/23.9344696`, `24/25.8193417`, `24/12.6583482` cpd) | Standard IHO oceanographic physics (14-variant spread `+/-3.76 to 7.03 umol/kg`) |
| Radionuclide decay constants (`210Pb`, `137Cs`) | `ln(2)/22.23 yr^-1`, `ln(2)/30.17 yr^-1` | Standard nuclear physics constants (14-variant spread `+/-0.204 to 0.235 g P/m^2/yr`) |
| De-aliased baseline oxygen deficit `D_base_q` | `153.5, 123.1, 113.2, 124.9 umol/kg` | Super-Nyquist harmonic estimator family (14-variant spread `+/-3.76, 6.06, 4.09, 7.03`) |
| PDE-inverted biological oxygen consumption `R_bio_q` | `61.86, 209.9, 178.0, 48.25 umol/kg/yr` | Conservative-tracer `(S, T)` PDE estimator family (14-variant spread `+/-0.88, 1.48, 0.91, 0.67`) |
| Bioturbation-deconvolved phosphorus flux `J_P(t_q)` | `4.225, 4.289, 4.353, 4.417 g P/m^2/yr` | Radionuclide-constrained Fredholm deconvolution family (14-variant spread `+/-0.204, 0.214, 0.224, 0.235`) |

Variant battery: 14 variants of every modelled component (Step 1: constituent sets `M2+S2+K1+O1` through `+N2+P1+K2`, semiannual toggle, WLS, Huber IRLS, Ridge, trimming, campaign averaging, station FE; Step 2: constant vs seasonal `K_z`, tracer weights, standardized Ridge, 3-tracer `S+T+TA`, sub-windows, +/-1-wk flushing exclusion, median/trimmed means, Huber IRLS; Step 3: Tikhonov `lambda in [5, 14]`, 7 to 10 yr windows, parametric softplus ramp, piecewise linear, joint `210Pb+137Cs`, logistic bioturbation taper), all filing one answer `(0, 1, 1, 0)` (Activate `2027-Q3` through `2027-Q4`) with nearest quarter margin `4.84x` the variant spread and confirmed identically across 3 independent random seeds.

## Closure table

| Axis | Closure |
|---|---|
| 1. Target population | Skjoldafjord deep-basin compliance stratum (`85 to 160 m`) and three named seabed depositional zones (`Inner Trough`, `Central Sump`, `Outer Slope`) pinned in governing protocol PDF Section 2 and 5 |
| 2. Evaluation window | Four consecutive planning quarters: `2027-Q2`, `2027-Q3`, `2027-Q4`, `2028-Q1` (evaluated at calendar midpoints) |
| 3. Primary decision rule | Activate Mandatory Tier-2 Deep-Basin Oxygenation at the first quarter of any run of 2+ consecutive quarters with `Psi_q > 1.00` |
| 4. Threshold and boundary | Strict `Psi_q > 1.00`; nearest golden quarter sits `0.1008` from `1.00` (`5.07x` spread) |
| 5. Combination identity | `Psi_q = (D_base_q + tau_res_q * R_bio_q * (J_P(t_q) / J_ref)^gamma) / O_crit` pinned verbatim in protocol PDF Section 3 |
| 6. Physical units | `D_base` in `umol/kg`, `R_bio` in `umol/kg/yr`, `J_P` in `g P/m^2/yr`, `tau_res` in `yr`, `Psi_q` dimensionless |
| 7. Timezone convention | UTC across all vessel, ferrybox, mooring, and tide-gauge streams (CET/CEST offsets reconciled via registry) |
| 8. Oxygen unit harmonization | UNESCO EOS-80 potential density conversion from `mL/L (STP)` and `mg/L` to `umol/kg` |
| 9. Flushing-event exclusion | Episodic sill-overflow renewal weeks excluded from stagnant-regime biological uptake (`SF7`; +/-1-wk buffer holds same call) |
| 10. Platform stratum offset | Ferrybox mid-depth transit casts carry physical stratum offset relative to 85 to 160 m deep compliance stratum (`SF5`) |
| 11. Seabed zone weighting | Bathymetric area weights `0.35, 0.40, 0.25` pinned in protocol PDF Section 5 and radiometry workbook |
| 12. Historical baseline window | Complete 4-year hydrographic archive (`2023-01-01` to `2026-12-31`) and 1951 to 2026 sediment core horizons |
| 13. Operational physical consistency (Step 1) | Baseline deficit residuals must be statistically independent of the tidal cycle across monitoring platforms (protocol PDF Section 4) |
| 14. Operational physical consistency (Step 2) | Deep-basin transport parameters must close conservation balance on independent chemically conservative seawater tracers (protocol PDF Section 4) |
| 15. Operational physical consistency (Step 3) | Seabed age-mixing chronology must reproduce independent historical nuclear fallout depth profiles (protocol PDF Section 5) |
| 16. Mathematical uniqueness (Step 1) | Joint super-Nyquist harmonic design matrix `cond = 9.54`; zero observationally equivalent non-harmonic model passes lunar-phase invariance |
| 17. Mathematical uniqueness (Step 2) | Conservative `(S, T)` finite-volume Jacobian `cond = 1.85`; zero non-transport model closes independent Total Alkalinity (`RMS 1.36` vs `11.85`) |
| 18. Mathematical uniqueness (Step 3) | Zone-specific `210Pb_ex` + `137Cs` constraints uniquely identify `(w_m, L_b_m, D_b_m)`; zero non-bioturbated model reproduces 1986 `137Cs` broadening (`1.26` vs `7.32 Bq/kg`) |
| 19. Defensible variant spread | 14 variants across all three steps land inside every band and keep golden call `(0, 1, 1, 0)` with nearest margin `4.84x` spread |
| 20. Seed stability | Three independent simulation seeds `(202711, 202722, 202733)`, `(202811, 202822, 202833)`, `(202911, 202922, 202933)` all produce `(0, 1, 1, 0)` |
| 21. Deliverable reconciliation | One exact set of rounded figures shared identically across `oxygenation_schedule_2027_2028.csv`, `skjoldafjord_hypoxia_diagnostics.xlsx`, `skjoldafjord_oxygenation_brief.pptx`, and `submission.md` |
| 22. Gate G (no wrong ranked artifact) | Zero shipped files rank quarters, propose an oxygenation window, or state an incumbent forecast |

## Literal reader

1. Protocol Section 2 ("All compliance dissolved-oxygen metrics apply to the 85 to 160 m deep compliance stratum, expressed in micromoles per kilogram using UNESCO EOS-80 seawater potential density and aligned to UTC.") -> standardizes all oxygen series to `umol/kg` in UTC and identifies the ferrybox mid-depth transit offset.
2. Protocol Section 3 ("For each forward quarter midpoint from 2027-Q2 through 2028-Q1, compute the Hypoxic-Stress Exceedance Ratio Psi_q = (D_base_q + tau_res_q * R_bio_q * (J_P(t_q) / 2.50)^0.65) / 190.0 using residence factors 0.20, 0.45, 0.38, and 0.16 yr. Mandatory Tier-2 Deep-Basin Oxygenation activates at the opening quarter of any run of two or more consecutive quarters where Psi_q strictly exceeds 1.00.") -> yields golden `Psi = [0.899, 1.354, 1.107, 0.716]` -> `(0, 1, 1, 0)` -> Activate `2027-Q3` through `2027-Q4`.
3. Protocol Section 4 ("Baseline deficit estimates must show no residual dependence on tidal cycles across platforms, and stagnant-period biological oxygen consumption must account for physical resupply consistent with conservative seawater tracer mass balance.") -> disqualifies aliased synoptic splines (`F = 11.75`) and apparent O2 drawdown (`TA RMS = 11.85`) without naming any estimation method.
4. Protocol Section 5 ("Basin benthic phosphorus deposition flux weights Inner Trough (0.35), Central Sump (0.40), and Outer Slope (0.25) and must derive from a seabed chronology consistent with historical nuclear fallout tracer profiles.") -> pins zone area weights and disqualifies un-deconvolved depth-age splines (`137Cs RMS = 7.32 Bq/kg`) without naming Fredholm deconvolution.

## Prompt contract

A voice rewrite of `prompt.txt` must keep: (1) the single plain timing question opening on `When` for Skjoldafjord Tier-2 oxygenation across `2027-Q2` through `2028-Q1`; (2) the high-level quarterly and seabed-zone backup ask (leaving the exact `Psi_q` formula, `1.00` threshold, consecutive-quarter trigger, and three diagnostic names strictly inside `skjoldafjord_hypoxia_compliance_protocol_2027.pdf` so the prompt never spells out methodology); and (3) the three deliverable types (`CSV`, `Excel workbook`, `short deck` opening with the call) tied naturally to operational use. It may never add: any method name (`harmonic`, `Nyquist`, `PDE`, `deconvolution`, `bioturbation`, `210Pb`, `137Cs`, `alkalinity`), any formula walkthrough, any file name, any persona/title, any data count, any rounding instruction, any em dash, any `&`, or any non-ASCII character.

## Frontier check

Precedents: Zero reliance on any closed reflex in `precedents.json` or any `OS-01` to `OS-55` closed strategy; modeled explicitly on `L01`, `L03`, `L05`, `L07`, `L09`, `L11`, `N01`, `N02`, `N03` (in-file CV/marginal inversion, cross-grain conservation closure, and forward-impulse validation).
Shallow path checks: Primary-table 5-fold CV fails to flag ANY of the three steps (`Step 1`: GAM `5.02` crushes OLS `24.67` and sits near Harmonic `4.57` with lag-0 tide corr `-0.040`; `Step 2`: OLS `4.35`, HistGBT `4.48`, and Ridge `5.05` beat PDE transport `10.64` by more than 2x with `R^2 = 0.979`; `Step 3`: GAM `0.0372` matches PDE `0.0356` with `R^2 = 0.981`).
Assumption made false: (S1) fixed-hour 15-day transects plus flat lag-0 sea-level correlation imply negligible tidal contamination; (S2) stagnant-week apparent O2 drawdown and direct O2-gradient regressions capture biological oxygen uptake; (S3) deep-core `210Pb` sedimentation rates map buried phosphorus depth directly to contemporary surface loading.
Forcing: Full `2^3` lattice proves all 7 non-empty subsets flip the call (`5` distinct wrong calls across the lattice, `3` among single drops), all 3 stumps are two-sided (under- and over-correction both flip), all 14 variants agree (`>= 4.84x` spread margin), and all 3 random seeds match `(0, 1, 1, 0)`.
Noun swap: Swapping fjord oceanography nouns into another domain breaks IHO astronomical tidal periods, baroclinic phase quadrature, Fickian conservative-tracer PDEs, and `210Pb`/`137Cs` radioactive decay physics.
Run routes: All four run routes implemented in `core.py` (`calibrated`, `cutoff`, `generous`, `hedge`) plus 3 hedge blends and 4 standard/frontier rivals (`direct`, `naive_hurried`, `rigorous`, `frontier_gbt`) all file wrong calls and earn `10/100` on v6 (`calibrated` `(0,0,0,0)`, `cutoff` `(1,0,0,0)`, `generous` `(1,1,1,1)`, `hedge` `(1,1,0,0)`).
Validation handles: `opportunistic_ferrybox_profiles.ndjson` carries `-34 umol/kg` stratum offset so reading it raw fails (`calibrated` `(0,0,0,0)`); `outer_pier_tide_gauge_hourly.sqlite` sits in 90-degree quadrature so lag-0 and single-lag regressions fail (`0%` of Step 1); `basin_alkalinity_tracer_surveys.xlsx` has no biological consumption (`R_TA = 0`) so regressing O2 on `dTA/dt` fails (`calibrated` `(0,0,0,0)`); `radionuclide_core_chronology.xlsx` gives `w` directly from deep `210Pb` and `137Cs` peak depth, which tricks hurried solvers into skipping deconvolution (`R^2 = 0.981` GAM fails Step 3 completely).
Forward window: `2027-Q2` through `2028-Q1` sits strictly beyond the 2023 to 2026 record; `D_base_q` drifts secularly (`+2.80 umol/kg/yr`) while aliased `M2` surges at end-2026, and `J_P(t_q)` continues the post-2016 ramp (`4.225` to `4.417` vs 1951 to 2026 core mean `~1.75 g P/m^2/yr`), so historical record means miss `2027-Q3` and `2027-Q4` cleanly.

## Stump screen

| Candidate trap | The assumption a run waves through (precedent) | The second record that refutes it | Tests failed | Kept |
|---|---|---|---|---|
| Sub-Nyquist internal-tide aliasing in 90-deg quadrature (S1) | Flat lag-0 sea-level correlation and strong synoptic GAM/HistGBT 5-fold CV imply no tidal bias (`L03`, `L07`, `N02`) | Irregular-hour ferrybox profiles (`opportunistic_ferrybox_profiles.ndjson`) showing lunar-phase `F = 11.75` vs `0.42` | None | Yes |
| Conservative-tracer PDE oxygen resupply under oxycline simultaneity (S2) | High `R^2 = 0.979` apparent drawdown and O2-gradient Ridge/HistGBT CV beat physical transport (`L01`, `L09`, `N01`) | Independent Total Alkalinity surveys (`basin_alkalinity_tracer_surveys.xlsx`) closing at `RMS 1.36` vs `11.85` | None | Yes |
| Seabed bioturbation PDE Fredholm deconvolution (S3) | Deep-`210Pb` sedimentation rate and core-CV winning GAM (`R^2 = 0.981`) recover contemporary surface flux (`L05`, `L11`, `N03`) | Independent 1986 Chernobyl `137Cs` profile broadening (`radionuclide_core_chronology.xlsx`) closing at `RMS 1.26` vs `7.32 Bq/kg` | None | Yes |
| ADCP two-way acoustic backscatter extinction calibrated against sediment traps | Single-frequency backscatter scales linearly with suspended sediment concentration | Monthly sediment-trap calibration archive | Adjacent to `OS-36` (`source_bias_calibrated_on_checked_cases`) and dual-frequency visual flare | No |
| Freshwater runoff vs Nordic hydropower dispatch collider-control IV | Entering hydro-dispatch directly controls riverine inflow | Disjoint grid dispatch schedule | Adjacent to `OS-02` / `endogenous_supply_instrument` | No |
| Compound wave-surge zero-correlation tail-dependence copula | Zero Pearson correlation implies independent joint extreme surges | Joint storm-surge hindcast archive | Adjacent to `OS-53` and vulnerable to 1-line empirical joint tail counting | No |
| Extremal-index storm declustering / circular wind-vector averaging | Scalar averages and unclustered block maxima estimate extreme loading | Hourly buoy wave-direction archive | Below Crack Line (frontier solvers routinely apply declustering and circular trig) | No |

## Stump factorial

Reflex route: Frontier standard ML/GAM/Ridge route (`Cubic-Spline GAM` on synoptic CTD transects, `Ridge` apparent oxygen drawdown on moored O2, and deep-`210Pb` `Cubic-Spline GAM` on sediment cores) lands `Psi = [1.309, 0.990, 0.708, 0.931]` -> `(1, 0, 0, 0)` (no mandatory activation) and earns `10/100` on v6 (`0/15` graded figures earned).

| Judgment | Kind | Hurried choice | Evidence | Dropped alone from the golden | Fixed alone on the reflex route | One routine step once told |
|---|---|---|---|---|---|---|
| S1 Super-Nyquist internal-tide harmonic separation | stump | Synoptic Cubic-Spline GAM / HistGBT after flat lag-0 tide check | `L03`, `L07`, `N02` | `Psi = [1.370, 1.476, 1.060, 0.975]` -> `(1, 1, 1, 0)` (flips `2027-Q2`) | `Psi = [0.837, 0.867, 0.755, 0.672]` -> `(0, 0, 0, 0)` (still misses; earns `35/100`) | Single 3-hr lagged sea-level control files `D_2027Q2 = 195.7`, misses call, keeps `0%` of Step 1 |
| S2 Conservative-tracer `(S, T)` PDE oxygen-budget inversion | stump | Ridge / HistGBT apparent drawdown or direct O2-gradient OLS | `L01`, `L09`, `N01` | `Psi = [0.849, 0.953, 0.818, 0.678]` -> `(0, 0, 0, 0)` (flips `2027-Q3`) | `Psi = [1.345, 1.277, 0.915, 0.958]` -> `(1, 1, 0, 0)` (still misses; earns `35/100`) | Salinity-only `K_z` (`q_in = 0`) files `Rbio_Q3 = 118.3` (`TA RMS 14.97`), misses call, keeps `0%` of Step 2 |
| S3 Radionuclide-constrained seabed bioturbation PDE deconvolution | stump | Deep-`210Pb` depth-age Cubic-Spline GAM / HistGBT | `L05`, `L11`, `N03` | `Psi = [0.874, 1.155, 0.961, 0.699]` -> `(0, 1, 0, 0)` (flips `2027-Q4`) | `Psi = [1.320, 1.076, 0.771, 0.937]` -> `(1, 1, 0, 0)` (still misses; earns `35/100`) | Dropping top 6 cm mixed layer files `Jp_2027Q4 = 1.548`, misses call, keeps `0%` of Step 3 |

## Open members

Direct route: Naive OLS on synoptic CTD transects + stagnant-week mean apparent O2 drawdown + whole-core `210Pb` depth-age phosphorus regression lands `Psi = [1.207, 0.955, 0.703, 0.859]` -> `(1, 0, 0, 0)` (misses all 3 open members, earns `10/100`).

| Member | Golden margin | Family spread | Reflex route | Direct route | Opened by |
|---|---|---|---|---|---|
| 2027-Q2 | `0.1008` below `1.00` (`5.07x` spread) | `0.0199` | `1.309` (breach, wrong) | `1.207` (breach, wrong) | S1 |
| 2027-Q3 | `0.3540` above `1.00` (`11.31x` spread) | `0.0313` | `0.9897` (below, wrong) | `0.9555` (below, wrong) | S2 |
| 2027-Q4 | `0.1070` above `1.00` (`4.84x` spread) | `0.0221` | `0.708` (below, wrong) | `0.7029` (below, wrong) | S3 |
| 2028-Q1 | `0.2837` below `1.00` (`7.69x` spread) | `0.0369` | `0.9307` (below, forced) | `0.859` (below, forced) | forced |

## Tried and rejected

- Architecture 1 (`task2` v1, Waikato geothermal caprock integrity, New Zealand): RETIRED after Platform Run 1 (33 min) landed the exact golden call (flagging Kauri Flats and Miro Basin) and cracked Step 2 via a 1-to-1 per-sample `steam_fraction_quartz` companion column (`R16`) and Step 3 via a telegraphed 6-parameter linear tensor OLS (`R15`, 14x residual RMSE drop). Replaced by Architecture 2 enforcing Iron Laws 1 to 3 (strict in-file CV/marginal inversion on all 3 steps, zero per-record companion oracles, zero telegraphed linear formulas, and full `2^3` anti-cancellation).
- ADCP two-way acoustic backscatter extinction calibrated against monthly sediment traps (screened v2 candidate): rejected to stay strictly clear of `OS-36` (`source_bias_calibrated_on_checked_cases`) and because dual-frequency attenuation produces an immediate residual flare visible in exploratory EDA.
- Nordic hydro-dispatch collider-control instrumental variable for fjord freshwater inflow (screened v2 candidate): rejected to maintain zero adjacency to `OS-02` (`endogenous_supply_instrument`).
- Zero-correlation compound wave-surge tail-dependence copula (screened v2 candidate): rejected as adjacent to `OS-53` and vulnerable to empirical joint tail counting in Pandas.
- Extremal-index storm declustering and circular wind-direction averaging (screened v2 candidate): rejected as sitting below the frontier solver Crack Line.
