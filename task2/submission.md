## Tags

Domain: Engineering and Physical Sciences / Physical & Environmental Sciences
Task type: Inverse problems (model calibration, data assimilation, uncertainty propagation)
Analysis type: Anomaly Detection & Diagnostics

## Final Recommendation

The Waikato Geothermal Integrity Directorate should flag Kauri Flats and Miro Basin for mandatory 2027 injection curtailment, clearing Rimu Terrace and Tawa Ridge for normal 2027 operation. Across the four compartments, 2027 400 m arithmetic block-support Q95 conductive surface heat flux reaches 17.16 W/m^2 at Kauri Flats and 12.59 W/m^2 at Miro Basin (versus 14.29 at Rimu Terrace and 15.63 at Tawa Ridge), pre-flash deep-brine aquifer mass intrusion fraction reaches 0.1591 at Kauri Flats and 0.1408 at Miro Basin (versus 0.1341 at Rimu Terrace and 0.0994 at Tawa Ridge), and steady 3D octahedral deviatoric shear strain rate reaches 75.22 microstrain/yr at Miro Basin and 35.48 microstrain/yr at Kauri Flats (versus 31.68 at Rimu Terrace and 41.51 at Tawa Ridge).

## Supplementary Questions

### caprock_anomaly_flags_2027.csv
Dispatch-control CSV carrying each compartment's 2027 400 m block Q95 surface heat flux, pre-flash deep-brine intrusion fraction, 3D octahedral deviatoric shear strain rate, anomaly index Phi, and curtailment status.

### waikato_caprock_integrity_audit.xlsx
Five-sheet statutory engineering workbook opening on the flagged compartments Kauri Flats and Miro Basin, with supporting schedules for thermal flux support, geochemical mixing, caprock strain tensor, and compartment index.

### caprock_integrity_board_brief.pptx
Five-slide pre-winter operational review presentation opening on the flagged compartments Kauri Flats and Miro Basin, followed by one diagnostic slide per physical stream and the 2027 curtailment schedule.

1. 2027 mid-season 400 m by 400 m arithmetic block-support 95th-percentile surface conductive heat flux Q95_block (W/m^2):
a. Kauri Flats: 17.16 W/m^2 (band 16.28 to 17.85 W/m^2).
b. Miro Basin: 12.59 W/m^2 (band 11.94 to 13.50 W/m^2).
c. Rimu Terrace: 14.29 W/m^2 (band 12.97 to 14.96 W/m^2).
d. Tawa Ridge: 15.63 W/m^2 (band 13.51 to 16.15 W/m^2).

2. 2027 mid-season pre-flash deep-brine aquifer mass intrusion fraction f_brine (dimensionless):
a. Kauri Flats: 0.1591 (band 0.1491 to 0.1640).
b. Miro Basin: 0.1408 (band 0.1331 to 0.1454).
c. Rimu Terrace: 0.1341 (band 0.1254 to 0.1391).
d. Tawa Ridge: 0.0994 (band 0.0941 to 0.1025).

3. Steady 3D octahedral deviatoric shear strain rate gamma_oct across the caprock formation (microstrain/yr):
a. Kauri Flats: 35.48 microstrain/yr (band 34.40 to 36.55 microstrain/yr).
b. Miro Basin: 75.22 microstrain/yr (band 72.95 to 77.50 microstrain/yr).
c. Rimu Terrace: 31.68 microstrain/yr (band 30.70 to 32.65 microstrain/yr).
d. Tawa Ridge: 41.51 microstrain/yr (band 40.25 to 42.76 microstrain/yr).

## Step-by-Step

### Independent step 1: 2027 400 m block-support 95th-percentile surface conductive heat flux

1. Aligned all survey coordinates in `surface_heatflux_surveys.csv` to NZTM2000 meters using the contractor offsets in `compliance_grid_registry.sqlite` (`contractor_datum_offsets` and `compartments`), consolidated repeated probe insertions per station visit, and detrended log heat flux linearly to the 2027 mid-season target (`t = 4.5` years per `operating_plan_notice_2027.pdf`).
2. Compared standard plug-in exponential Simple Kriging block maps evaluated on the 4-by-4 subgrid of the 100 compliance blocks from main-survey stations (Kauri Flats 13.25, Miro Basin 11.45, Rimu Terrace 11.02, Tawa Ridge 12.11 W/m^2) and raw detrended point Q95 (26.17, 15.81, 23.25, 19.04 W/m^2) against the empirical 400 m nested probe cluster standard-deviation ratio from `nested_cluster_registry` (empirical ratio 0.676). Kriging smooths out unobserved within-block variance (predicted ratio 0.259), raw point quantiles ignore 400 m block averaging (ratio 1.000), and log-space geometric block shortcuts omit the arithmetic lognormal mean shift (14.25, 11.42, 12.24, 14.27 W/m^2).
3. Fitted an isotropic exponential Gaussian process covariance model via zero-mean profile maximum likelihood on OLS-detrended log-flux residuals per compartment separating micro-scale surface heterogeneity nugget from structured spatial sill and correlation length, then integrated block-to-block covariance over the 400 m by 400 m compliance block support via 8-by-8 discrete Fubini subgrid quadrature (matching the empirical 400 m nested cluster std ratio at 0.674 vs 0.676).
4. Evaluated the 95th percentile of each compartment's 400 m arithmetic block-averaged heat flux distribution under permanence of lognormality at `t = 4.5` years per `caprock_integrity_protocol_2027.pdf` Section 3.1.
5. Result: 2027 400 m block-support Q95 heat flux is Kauri Flats 17.16 W/m^2 (band 16.28 to 17.85), Miro Basin 12.59 W/m^2 (band 11.94 to 13.50), Rimu Terrace 14.29 W/m^2 (band 12.97 to 14.96), and Tawa Ridge 15.63 W/m^2 (band 13.51 to 16.15).

### Independent step 2: 2027 pre-flash deep-brine aquifer mass intrusion fraction

1. Harmonized all laboratory aliquots in `aquifer_water_chemistry_2023_2026.csv` from `mg/L`, `mmol/kg`, and `meq/L` to uniform `mg/L` using the IUPAC molar masses, ionic valences, and reference brine density (`1.012 kg/L`) in `endmember_reference_assays.xlsx` (`Lab_Unit_Conversions`), averaging split duplicate aliquots to one 5-solute (`Cl`, `Li`, `Br`, `B`, `SO4`) assay per well-quarter sample.
2. Tested standard multi-ion raw-concentration NNLS (Kauri Flats 0.1960, Miro Basin 0.1760, Rimu Terrace 0.1830, Tawa Ridge 0.2586), raw Chloride linear mixing (0.1841, 0.1637, 0.1645, 0.1879), and linear `Cl/B` ratio interpolation (0.6783, 0.6475, 0.6289, 0.5297). Raw-concentration models confound variable subsurface steam flashing with brine intrusion (failing independent quartz-enthalpy steam-fraction closure in `weirbox_enthalpy_logs.tsv` at MAE 0.2171), while linear `Cl/B` interpolation misses Langmuir hyperbolic mixing curvature.
3. Applied boiling-invariant centered log-ratio (Aitchison CLR) nonlinear hyperbolic profile likelihood per sample against each compartment's shallow and deep end-members in `endmember_reference_assays.xlsx` (`Compartment_Endmembers`), eliminating the multiplicative flashing factor `1/(1-y)` identically and closing the independent quartz-enthalpy steam-fraction logs at compartment-mean MAE 0.0009 (per-sample MAE 0.0295, vs 0.2171 for zero-flash raw concentration models).
4. Projected each compartment's pre-flash deep-brine mass fraction linearly across the 2023-2026 quarterly record to the 2027 operating season midpoint (`t = 4.5` years) per `caprock_integrity_protocol_2027.pdf` Section 3.2.
5. Result: 2027 pre-flash deep-brine mass intrusion fraction is Kauri Flats 0.1591 (band 0.1491 to 0.1640), Miro Basin 0.1408 (band 0.1331 to 0.1454), Rimu Terrace 0.1341 (band 0.1254 to 0.1391), and Tawa Ridge 0.0994 (band 0.0941 to 0.1025).

### Independent step 3: Steady 3D octahedral deviatoric shear strain rate across the caprock

1. Converted magnetic borehole azimuths and vertical inclinations in `borehole_survey_orientations.xml` to NZTM2000 Grid North (`+22.4` deg East declination) and plunge below horizontal (`90 - inclination`), constructing each borehole's 6-element 3D direction-cosine design row for the symmetric caprock strain-rate tensor.
2. Removed annual shallow-soil thermoelastic seasonality across the 36 monthly epochs in `borehole_strain_telemetry.ndjson` (cross-checked against `thermoelastic_ground_temp.log`) to estimate each borehole's multi-year secular uniaxial strain rate and standard error. Standard scalar gauge RMS (Kauri Flats 11.26, Miro Basin 18.93, Rimu Terrace 59.61, Tawa Ridge 51.99 microstrain/yr) and 2D horizontal-only tensor fits (10.56, 18.81, 56.08, 49.18 microstrain/yr) fail 3D direction-cosine borehole slope residual RMSE (13.15 and 12.41 vs 0.93 microstrain/yr), while epoch-by-epoch monthly tensor norm averaging inflates every compartment via 5-DOF noise bias (158.9, 164.4, 147.7, 177.3 microstrain/yr).
3. Solved the inverse-variance weighted 6-component 3D symmetric caprock strain-rate tensor per compartment from the 24 deviated boreholes (3D borehole residual RMSE 0.93 microstrain/yr).
4. Extracted the deviatoric tensor (excluding isotropic volumetric compaction) and computed the trace-debiased 3D octahedral deviatoric shear strain rate per `caprock_integrity_protocol_2027.pdf` Section 3.3.
5. Result: steady 3D octahedral deviatoric shear strain rate is Kauri Flats 35.48 microstrain/yr (band 34.40 to 36.55), Miro Basin 75.22 microstrain/yr (band 72.95 to 77.50), Rimu Terrace 31.68 microstrain/yr (band 30.70 to 32.65), and Tawa Ridge 41.51 microstrain/yr (band 40.25 to 42.76).

### Combine

Combining the three dimensionless physical ratios via the statutory multiplicative identity `Phi_i = (Q95_block_i / 12.0) * (f_brine_i / 0.15) * (gamma_oct_i / 45.0)` from `caprock_integrity_protocol_2027.pdf` yields Kauri Flats 1.196 (FLAG), Miro Basin 1.647 (FLAG), Rimu Terrace 0.750 (CLEAR), and Tawa Ridge 0.796 (CLEAR). Comparing against the 1.00 mandatory curtailment threshold flags Kauri Flats and Miro Basin while clearing Rimu Terrace and Tawa Ridge, with every compartment at least 0.196 away from 1.00. Regional catchment rainfall normals (`regional_rainfall_normals_2015_2026.xlsx`) and broadband seismometer maintenance tickets (`seismic_station_maintenance_log.txt`) do not enter the caprock integrity index.

## Alternative Answers / Paths

Valid routes:
1. Cressie WLS exponential variogram with exact Fubini block integration produces Q95_block of 16.54, 12.58, 13.43, and 14.57 W/m^2, flagging Kauri Flats and Miro Basin.
2. Matern-1.5 REML variogram with exact Fubini block integration produces Q95_block of 17.17, 12.45, 14.26, and 15.29 W/m^2, flagging Kauri Flats and Miro Basin.
3. Seeded 5,000-block Gaussian random field Monte Carlo simulation (seed 20270310, invariant across seeds) produces Q95_block of 17.37, 12.68, 14.14, and 15.43 W/m^2, flagging Kauri Flats and Miro Basin.
4. L1 robust Aitchison CLR hyperbolic inversion produces f_brine of 0.1592, 0.1406, 0.1339, and 0.1001 (and quarterly median CLR produces 0.1565, 0.1403, 0.1323, and 0.1006), flagging Kauri Flats and Miro Basin.
5. Unweighted 3D secular OLS tensor inversion produces gamma_oct of 35.20, 75.29, 32.02, and 41.55 microstrain/yr (and Huber-IRLS produces 35.53, 75.24, 31.41, and 41.50 microstrain/yr), flagging Kauri Flats and Miro Basin.
6. Explicit shallow-soil temperature covariate detrending using `thermoelastic_ground_temp.log` produces gamma_oct of 35.66, 75.37, 31.48, and 41.38 microstrain/yr, flagging Kauri Flats and Miro Basin.

Tempting wrong approaches:
1. Standard plug-in exponential Kriging block maps on the 4-by-4 block subgrid (13.25, 11.45, 11.02, 12.11 W/m^2), multi-ion raw-concentration NNLS (0.1960, 0.1760, 0.1830, 0.2586), and 2D horizontal borehole tensor fits (10.56, 18.81, 56.08, 49.18 microstrain/yr) produce Phi of 0.338, 0.468, 1.396, and 1.902 and invert the curtailment call to Rimu Terrace and Tawa Ridge. This route is ruled out by three direct data checks pinned to the statutory protocol: Kriging severely understates nested 400 m cluster dispersion (0.259 vs empirical 0.676), raw-concentration NNLS fails quartz-enthalpy steam closure in `weirbox_enthalpy_logs.tsv` (compartment-mean MAE 0.2171 vs 0.0009; per-sample MAE 0.0295), and 2D horizontal fits fail 3D direction-cosine borehole slope residual RMSE (12.41 vs 0.93 microstrain/yr).
2. Direct raw point Q95 (26.17, 15.81, 23.25, 19.04 W/m^2), single-tracer raw Chloride mixing (0.1841, 0.1637, 0.1645, 0.1879), and scalar borehole RMS (11.26, 18.93, 59.61, 51.99 microstrain/yr) produce Phi of 0.670, 0.605, 2.813, and 2.297 and also invert the call to Rimu Terrace and Tawa Ridge. This route is ruled out by the pinned 400 m arithmetic block-support, pre-flash mass fraction, and 3D octahedral deviatoric shear definitions in `caprock_integrity_protocol_2027.pdf` as well as all three physical data checks (point cluster ratio 1.000 vs 0.676, raw Chloride steam closure MAE 0.2171, and isotropic borehole slope RMSE 13.15 vs 0.93 microstrain/yr).
