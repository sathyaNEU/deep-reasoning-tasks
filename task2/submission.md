## Tags
Domain: Physical & Environmental Sciences (Geophysical Retrieval & Remote Sensing)
Analysis type: Anomaly Detection & Diagnostics
Directive: AATS-2027-04 (Amt fuer Alpinen Talsperrenschutz)

## Final Recommendation
Deploy the two 2027 emergency stabilization crews to Turtmannalp (#1) and Gomsgrat (#2), holding Aversjoch, Binnental, and Dischmawand on standby monitoring. Turtmannalp carries a 2027 intake suspended-sediment load of 253.58 kt/yr, a full-supply headrace leak rate of 196.91 L/s, and an embedded core resistivity of 2928.9 Ohm.m. Gomsgrat carries a 2027 intake suspended-sediment load of 211.55 kt/yr, a full-supply headrace leak rate of 248.82 L/s, and an embedded core resistivity of 2582.2 Ohm.m. All three standby facilities post substantially lower embedded core resistivities (1067.8 to 1317.2 Ohm.m) and lower full-supply headrace leak rates (106.17 to 178.13 L/s).

## Supplementary Questions

### alpine_dam_crew_allocation_2027.csv
Five-row machine-readable crew-allocation schedule sorted by 2027 priority rank with crew assignment, all three physical diagnostic figures, and the governing recommendation on every row.

1. 2027 intake suspended-sediment load Q_s_2027 across all five Alpine embankment dams (kt/yr, integrated from z_a = 0.02 H to H over the pinned 2027 annual hydrograph):
a. Turtmannalp: 253.58 kt/yr (band 233.61 to 277.24 kt/yr).
b. Gomsgrat: 211.55 kt/yr (band 200.86 to 225.09 kt/yr).
c. Aversjoch: 506.89 kt/yr (band 491.69 to 522.10 kt/yr).
d. Binnental: 308.33 kt/yr (band 294.79 to 327.48 kt/yr).
e. Dischmawand: 195.15 kt/yr (band 189.06 to 202.71 kt/yr).

2. 2027 peak full-supply pressurized headrace tunnel leak rate Q_L_2027 across all five dams (L/s):
a. Turtmannalp: 196.91 L/s (band 191.00 to 202.81 L/s).
b. Gomsgrat: 248.82 L/s (band 241.36 to 256.29 L/s).
c. Aversjoch: 167.12 L/s (band 157.92 to 175.47 L/s).
d. Binnental: 178.13 L/s (band 172.79 to 183.47 L/s).
e. Dischmawand: 106.17 L/s (band 93.43 to 109.36 L/s).

3. Embedded embankment core electrical resistivity rho_2 across all five dams (Ohm.m):
a. Turtmannalp: 2928.9 Ohm.m (band 2797.1 to 3031.4 Ohm.m).
b. Gomsgrat: 2582.2 Ohm.m (band 2466.0 to 2672.6 Ohm.m).
c. Aversjoch: 1119.6 Ohm.m (band 1069.2 to 1158.8 Ohm.m).
d. Binnental: 1317.2 Ohm.m (band 1257.9 to 1363.3 Ohm.m).
e. Dischmawand: 1067.8 Ohm.m (band 1019.8 to 1105.2 Ohm.m).

### alpine_dam_anomaly_diagnostics_2027.xlsx
Six-sheet engineering audit workbook opening on Executive Allocation with the call, priority chart, three physical diagnostic tabs, statutory index reconciliation, and data QA notes matching the CSV exactly.

### alpine_dam_priority_briefing_2027.pptx
Six-slide executive briefing deck opening with the Turtmannalp and Gomsgrat crew deployment call and supporting diagnostic charts matching the CSV and workbook at identical rounding.

## Step-by-Step

### Independent step 1: 2027 intake suspended-sediment load by facility (kt/yr)
1. Harmonized `intake_turbidity_and_discharge_2021_2026.csv` by converting optical-backscatter FNU logs at VAL-IN-01 and VAL-IN-05 to gravimetric mg/L using `turbidity_sensor_calibrations` in `river_adcp_and_sieve_transects.sqlite`, aligning CET/CEST clocks to UTC, and excluding 384 MAINT_FLUSH rows per Directive AATS-2027-04 Section 2.
2. Fitted power-law mid-depth sediment rating curves at z_ref = 0.68 H with Ferguson bias correction and inverted Prandtl-von Karman log-law friction velocities and roughness lengths z_0 from `adcp_velocity_profiles`, pooling constant energy slope S and z_0 per river so u_*(H) = sqrt(g * H * S) across the 2027 hydrograph and normalizing suspended water flux over [z_a, H].
3. Tested standard surface-only estimation against `sieve_grain_distributions`: direct mid-depth rating integration yields 101.91 kt/yr at Turtmannalp (HistGBT ML reaches 5-fold CV R^2 = 0.9993 at 101.79 kt/yr), and fitting a bulk single-class Rouse exponent to total concentration at 0.32 H vs 0.75 H yields 124.85 kt/yr; both fail the observed coarse-sand (>= 320 um) 0.32 H to 0.75 H vertical enrichment ratio of 12.17x at Turtmannalp (ranging 7.47x to 12.17x across facilities).
4. Regressed vertical sieve log-ratios across the 7 sand and coarse-silt classes (75 to 820 um) of the 10-bin sieve series with Ferguson-Church settling velocities to fit each river's turbulent Schmidt parameter beta_s (1.038 at Turtmannalp; model coarse-sand ratio 11.25x), and integrated the class-resolved Rouse-Einstein flux from z_a = 0.02 H to H across all 365 days of `hydrograph_2027_design`.
5. Result: 2027 intake suspended-sediment loads Q_s_2027 in kt/yr are Turtmannalp 253.58 (band 233.61 to 277.24), Gomsgrat 211.55 (band 200.86 to 225.09), Aversjoch 506.89 (band 491.69 to 522.10), Binnental 308.33 (band 294.79 to 327.48), Dischmawand 195.15 (band 189.06 to 202.71).

### Independent step 2: 2027 peak full-supply pressurized headrace leak rate by facility (L/s)
1. Conformed `headrace_scada_transients_2021_2026.csv` by converting bar_g logs at Gomsgrat and Dischmawand to meters water column at 10.19716 m H2O per bar and trimming PRE_TRIGGER_DEADBAND rows per Directive AATS-2027-04 Section 3, alongside exact tunnel parameters in `headrace_tunnel_specs.json`.
2. Audited standard fundamental-mode transient extraction: routine 2 Hz slow-closure traces fit a single-mode damped sinusoid to minimum per-dam mean R^2 = 0.9994 (0.9992 across individual traces), and steady-friction subtraction at n = 1 assigns Dischmawand 512.49 L/s and Aversjoch 419.21 L/s while burying Gomsgrat at 116.15 L/s (subtracting a smooth-pipe skin-effect reference gamma_u = 0.010 at n = 1 further depresses Gomsgrat to 55.81 L/s); complex impedance fits across +/-4.5% odd-harmonic passbands normalized by median |Z| rule out monotonic valve-end damping (relative RMS 0.3150 vs 0.0208 at Gomsgrat).
3. Computed average empirical complex valve impedance Z(omega) = FFT(dH) / FFT(dq) from the 10 Hz fast-impulse commissioning waveforms in `powerhouse_fast_impulse_waveforms.ndjson` across odd standing-wave harmonics n = 1, 3, 5, 7, 9, 11.
4. Inverted the exact 1D hydraulic Transfer Matrix (Vardy-Brown skin-effect unsteady friction gamma_u plus localized orifice admittance at fractional position xi_L) via multi-start nonlinear least squares, uncovering large upstream-node leaks at Gomsgrat (xi_L = 0.215) and Turtmannalp (xi_L = 0.270), then scaled orifice discharge to 2027 peak full-supply head H_FSL via Q_L(H) = K_L * sqrt(2 * g * H).
5. Result: 2027 peak full-supply headrace leak rates Q_L_2027 in L/s are Turtmannalp 196.91 (band 191.00 to 202.81), Gomsgrat 248.82 (band 241.36 to 256.29), Aversjoch 167.12 (band 157.92 to 175.47), Binnental 178.13 (band 172.79 to 183.47), Dischmawand 106.17 (band 93.43 to 109.36).

### Independent step 3: Embedded embankment core electrical resistivity by facility (Ohm.m)
1. Conformed `crest_dc_ves_soundings_2021_2026.csv` by computing rho_a = K_S * (delta_V / I) on RAW_VI_QUADRIPOLE rows at Gomsgrat and Dischmawand, and conformed `crest_fem_induction_soundings.ndjson` by converting GeoPulse-EM40 SECONDARY_PPM rows to total Z/Z0 = 1 + ppm * 1e-6 using `crest_geophysical_arrays.xlsx` per Directive AATS-2027-04 Section 4.
2. Evaluated single-instrument geophysical inversions: DC-VES alone with nominal 10.0 m core thickness hits 0.31% RMS at Turtmannalp while assigning 1032.0 Ohm.m to Turtmannalp and 2875.6 Ohm.m to Binnental (Occam smooth DC-VES gives 1394.9 and 1271.7 Ohm.m), and FEM-only smooth inversion corroborates mild values (798.4 Ohm.m at Turtmannalp); however, evaluating multi-frequency HCP FEM Z/Z0 on DC-VES-only models yields reduced chi-squared of 1274.2 (nominal) and 553.1 (Occam) at Turtmannalp, refuting single-instrument fits.
3. Implemented exact Bessel-zero Gauss-Legendre Hankel integration with Euler alternating-series summation on the tail lobes for both 1D layered galvanic Stefanesco apparent resistivity (J_1) and 1D layered Wait TE-mode inductive mutual impedance (J_0 at 15 m and 25 m coil spacings), pooling stationary 2021-2026 soundings in a multi-start joint nonlinear inversion for (rho_1, h_1, rho_2, h_2, rho_3), achieving joint FEM reduced chi-squared of 0.73 to 1.38 across all five embankments and identifying thin desiccated seams at Turtmannalp (h_2 = 3.49 m) and Gomsgrat (h_2 = 3.90 m) versus wide intact cores at Binnental (23.08 m), Aversjoch (16.49 m), and Dischmawand (15.87 m).
4. Result: Embedded core electrical resistivities rho_2 in Ohm.m are Turtmannalp 2928.9 (band 2797.1 to 3031.4), Gomsgrat 2582.2 (band 2466.0 to 2672.6), Aversjoch 1119.6 (band 1069.2 to 1158.8), Binnental 1317.2 (band 1257.9 to 1363.3), Dischmawand 1067.8 (band 1019.8 to 1105.2).

### Combine
Excluded `cantonal_turbine_dispatch_ledger_2026.xlsx` and `alpine_access_road_avalanche_log_2026.txt` per Directive AATS-2027-04 Section 1, then combined the unrounded physical estimates into the statutory Coupled Instability Index Lambda_i = (Q_s_2027 / 160.0)^0.35 * (Q_L_2027 / 140.0)^0.35 * (rho_2 / 1500.0)^0.30. This ranks Turtmannalp #1 (1.618) and Gomsgrat #2 (1.587) cleanly ahead of Aversjoch (1.459), Binnental (1.316), and Dischmawand (0.879), with #2 Gomsgrat clearing #3 Aversjoch by +0.128 index points. The Turtmannalp (#1) and Gomsgrat (#2) deployment order holds across alternative natural-quartz settling laws, depth quadratures, hydraulic transfer-matrix objectives, and joint galvanic-inductive inversion weightings.

## Alternative Answers / Paths

Valid routes:
1. Replacing Ferguson-Church (2004) with Soulsby (1997), Cheng (1997), or Dietrich (1982) natural-quartz settling velocities shifts Turtmannalp sediment load across 240.89 to 269.97 kt/yr (inside band) because fitted beta_s absorbs uniform settling-law scale shifts, preserving Turtmannalp (#1) and Gomsgrat (#2).
2. Using 64-node log-Gauss-Legendre quadrature, fleet-pooled beta_s, Duan smearing, or direct nonlinear rating curves gives Turtmannalp 246.92 to 253.61 kt/yr and leaves the Top-2 allocation unchanged.
3. Fitting exact 1D Transfer Matrix inversion with Huber soft-L1 loss, magnitude-only impedance, 5-harmonic windows (n = 1..9), or Lee et al. (2005) analytical FWHM perturbation gives Gomsgrat 247.05 to 248.85 L/s and preserves the exact deployment order.
4. Refining Bessel-zero Hankel quadrature from 32 to 44 lobes, applying Huber soft-L1 joint loss, re-weighting FEM terms (0.7x to 1.5x), using linear relative DC-VES residuals, or inverting 25 m coils jointly with DC-VES yields Turtmannalp 2909.3 to 2936.9 Ohm.m (and an exact 4-electrode finite-MN Schlumberger kernel also stays well inside band), keeping Turtmannalp #1 and Gomsgrat #2.

Tempting wrong approaches:
1. Standard single-domain surface modeling (bulk single-class Rouse sediment load, fundamental-mode n = 1 SCADA or smooth-pipe unsteady-friction leakage, and nominal 10.0 m or Occam smooth DC-VES core resistivity) files Turtmannalp at 124.85 kt/yr, Gomsgrat at 55.81 L/s, and Binnental at 2875.6 Ohm.m, selecting Aversjoch and Binnental (neither priority dam); ruled out by Directive AATS-2027-04 Section 5's cross-instrument consistency standard because bulk Rouse misses observed 7.47x to 12.17x coarse-sand sieve ratios, n = 1 damping misses odd-harmonic complex impedance closure across n = 1..11, and DC-VES-only inversions produce multi-frequency FEM reduced chi-squared of 309.5 to 1297.1 vs 0.73 to 1.38 for joint Hankel inversion.
2. Primary-table machine learning (HistGBT on 6-hourly intake hydrology hitting 5-fold CV R^2 = 0.9993) combined with routine SCADA n = 1 decay and DC-VES Occam inversion files Turtmannalp at 101.79 kt/yr and selects Aversjoch and Binnental; ruled out because row-level CV on fixed-height 0.68 H sensors cannot extrapolate unmeasured near-bed coarse sand stratification, upstream standing-wave pressure nodes, or Dar Zarrouk core thickness decoupling.
