## Tags
Domain: Physical & Environmental Sciences (Environmental Monitoring & Exceedance)
Analysis type: Anomaly Detection & Diagnostics
Standard: NCG-2027-08 (Northern Cordillera Geohazard Directorate)

## Final Recommendation
Assign the lone 2027 emergency deep-grout stabilization rig to Kluane Crossing (#1), keeping Atlin Basin, Cassiar Shelf, Liard Bench, and Nahanni Ridge on routine surveillance. Kluane Crossing records a 3D critical macro-cavity volume fraction of 4.95%, a 90-day spring melt-season uplift blowout probability of 60.97%, and a coherent microseismic swarm energy of 3.03 (mm/s)^2. By comparison, the four surveillance facilities post lower 3D macro-cavity fractions (4.29% to 4.91%) and lower 90-day continuous uplift blowout probabilities (37.59% to 48.71%).

## Supplementary Questions

### corridor_rig_assignment_2027.csv
Five-row machine-readable rig-dispatch schedule sorted by 2027 priority rank with facility code, rig assignment (ASSIGN_RIG or SURVEILLANCE), all three physical hazard diagnostics, and the governing rig-assignment call on every row.

1. Critical 3D macro-cavity volume fraction V_c (cavities with spherical-equivalent diameter exceeding 4.0 m, % of rockmass) across all five northern corridor facilities:
a. Kluane Crossing: 4.95% (band 4.75% to 5.24%).
b. Nahanni Ridge: 4.91% (band 4.71% to 5.18%).
c. Atlin Basin: 4.33% (band 4.14% to 4.51%).
d. Liard Bench: 4.31% (band 4.14% to 4.48%).
e. Cassiar Shelf: 4.29% (band 4.07% to 4.46%).

2. 90-day spring melt-season foundation uplift blowout probability P_u (%) across all five facilities:
a. Kluane Crossing: 60.97% (band 58.53% to 63.41%).
b. Atlin Basin: 48.71% (band 46.76% to 51.19%).
c. Cassiar Shelf: 47.08% (band 45.19% to 48.96%).
d. Liard Bench: 43.88% (band 42.12% to 45.63%).
e. Nahanni Ridge: 37.59% (band 36.08% to 39.09%).

3. Mean per-episode coherent 120-channel microseismic swarm energy E_coh ((mm/s)^2) across all five facilities:
a. Atlin Basin: 3.37 (mm/s)^2 (band 3.00 to 3.76).
b. Liard Bench: 3.20 (mm/s)^2 (band 3.07 to 3.32).
c. Nahanni Ridge: 3.09 (mm/s)^2 (band 2.97 to 3.21).
d. Kluane Crossing: 3.03 (mm/s)^2 (band 2.91 to 3.15).
e. Cassiar Shelf: 3.02 (mm/s)^2 (band 2.90 to 3.14).

### corridor_geohazard_audit_2027.xlsx
Six-sheet engineering audit workbook opening on Rig Assignment with the governing call, priority bar chart, three physical diagnostic tabs, statutory index reconciliation, and data QA notes matching the CSV exactly.

## Step-by-Step

### Independent step 1: 3D critical macro-cavity volume fraction by facility (%)
1. Harmonized `borehole_karst_intercepts_2021_2026.csv` (14578 total rows) by converting imperial ft intervals at Liard Bench and Cassiar Shelf at 0.3048 m per ft, excluding 245 DRILL_WASH rows per Standard NCG-2027-08 Section 2, and summing exact unique borehole lengths from `Borehole_Collar_Register` in `microgravity_porosity_surveys.xlsx`.
2. Checked 3D cavity geometry and bulk porosity: comparing 0 deg vertical against 40 deg inclined borehole intercept distributions gives two-sample KS p-values of at least 0.31 across all five facilities (confirming isotropic 3D spherical cavities rather than flat horizontal seams), and total linear borehole void fraction matches `Porosity_Surveys` microgravity bulk porosity at every site (e.g., Kluane Crossing 6.500% vs 6.514%).
3. Evaluated standard truncated Delesse summation `sum(ell > 4.0 m) / L_total`: this files Kluane Crossing at 2.65% vs Nahanni Ridge at 4.20%, omitting all off-center glancing chords with length <= 4.0 m that pierce 3D cavities with true diameter exceeding 4.0 m.
4. Applied the exact nonparametric Cahn-Fullman stereological volume identity V_V(D > D_c) = int_{D_c}^inf ell n_L(ell) d_ell + (1/3) D_c^2 n_L(D_c) with D_c = 4.0 m and Silverman Gaussian KDE (1.06 * s * n^(-1/5) / scipy silverman rule) for the linear chord density n_L(4.0), cross-checked against local quadratic density estimation, symmetric 0.20 m histogram density, and 2-component LogNormal and Weibull chord-kernel MLE.
5. Result: Critical 3D macro-cavity volume fractions V_c are Kluane Crossing 4.95% (band 4.75% to 5.24%), Atlin Basin 4.33% (band 4.14% to 4.51%), Cassiar Shelf 4.29% (band 4.07% to 4.46%), Liard Bench 4.31% (band 4.14% to 4.48%), Nahanni Ridge 4.91% (band 4.71% to 5.18%).

### Independent step 2: 90-day spring melt-season foundation uplift blowout probability by facility (%)
1. Harmonized `piezometer_uplift_2021_2026.csv` (22215 total rows) by converting gauge psi records at Liard Bench and Atlin Basin to kPa at 6.894757 kPa per psi, aligning MST/MDT local timestamps to UTC, and excluding 315 CAL_TEST spikes per Standard NCG-2027-08 Section 3, alongside exact blowout thresholds in `piezometer_blowout_thresholds.json`.
2. Verified continuous-time rough diffusion dynamics on the embedded 10-day 5-minute calm bursts in `piezometer_commissioning_bursts.ndjson`: all bursts sit strictly below P_crit (e.g., Kluane Crossing max 470.49 kPa vs P_crit 514.08 kPa) and exhibit linear short-lag variogram log-log slopes of 0.96 to 1.01 across lags of 5, 15, 30, and 60 minutes, confirming Holder-1/2 Ornstein-Uhlenbeck diffusion between 12-hour telemetry polls.
3. Audited discrete-polling models: fitting stationary AR(1) to uniform 12-hour logs yields white-noise innovations across all five facilities, yet simulating discrete 12-hour AR(1) paths over 90 days (80,000 stationary paths over 180 12-hour ticks, one seed per facility in register order, seeds 99 to 103) assigns Kluane Crossing only 6.40% vs Cassiar Shelf 33.38% (and 24 non-overlapping 90-day block-maxima GEV gives 1.51% vs 31.24%), missing inter-tick threshold breaches on fast-diffusivity karst bedrock (Kluane kappa = 2.553 per day vs Cassiar 0.134 per day).
4. Fitted exact Gaussian stationary OU parameters (mu, sigma_stat, kappa) per facility and solved the continuous-time Kolmogorov backward first-passage PDE via Crank-Nicolson (500-node grid on [-5.5, z_crit], 180 time steps, absorbing boundary at P_crit, reflecting lower boundary) integrated over the stationary initial distribution across 90 days.
5. Result: 90-day melt-season uplift blowout probabilities P_u are Kluane Crossing 60.97% (band 58.53% to 63.41%), Atlin Basin 48.71% (band 46.76% to 51.19%), Cassiar Shelf 47.08% (band 45.19% to 48.96%), Liard Bench 43.88% (band 42.12% to 45.63%), Nahanni Ridge 37.59% (band 36.08% to 39.09%).

### Independent step 3: Coherent 120-channel microseismic swarm energy by facility ((mm/s)^2)
1. Conformed `microseismic_swarm_frames.sqlite` (37002 total frame rows across 28 episodes per facility) by converting um/s velocity vectors at Nahanni Ridge and Atlin Basin at 0.001 mm/s per um/s using `seismic_array_calibration.json` and excluding 210 CALIB_PULSE test frames per Standard NCG-2027-08 Section 4.
2. Audited standard spectral estimators on per-episode demeaned 120-channel sample covariance matrices S = (1/(n-1)) Y_c^T Y_c with aspect ratio c = p/(n-1): 1-factor sample PCA/PPCA excess variance (lam_1 - sigma_res^2) leaves clean white-noise residuals while inflating high aspect-ratio Atlin Basin (c = 1.905) to 7.41 (mm/s)^2 vs Kluane Crossing 4.27 (mm/s)^2, whereas 5-fold chronological cross-validated PCA deflates Kluane Crossing to 1.91 (mm/s)^2 below Liard Bench 2.90 (mm/s)^2 (and Ledoit-Wolf linear shrinkage excess compresses Kluane to 0.37). First-half (`[:n//2]`) episode subsampling confirms severe finite-aspect-ratio drift of 6.8% to 55.6% under sample PCA.
3. Applied exact iterative Baik-Ben Arous-Peche (BBP) spiked-covariance spectral inversion per episode using S = (1/(n-1)) Y_c^T Y_c and c = p/(n-1), solving lam_1 / sigma^2 = (1 + ell)(1 + c / ell) jointly with the trace identity p * sigma^2 + sigma^2 * ell = tr(S) while flooring negative quadratic discriminants at zero (`ell = max(0, (lam_1/sigma^2 - 1 - c)/2)`) on the 5 Atlin Basin episodes near the Marchenko-Pastur edge, and averaging coherent variance across all 28 episodes per facility; first-half (`[:n//2]`) episode subsampling drift drops to at most 9.6%.
4. Result: Mean per-episode coherent swarm energies E_coh in (mm/s)^2 are Kluane Crossing 3.03 (band 2.91 to 3.15), Atlin Basin 3.37 (band 3.00 to 3.76), Cassiar Shelf 3.02 (band 2.90 to 3.14), Liard Bench 3.20 (band 3.07 to 3.32), Nahanni Ridge 3.09 (band 2.97 to 3.21).

### Combine
Excluded `corridor_freight_tonnage_log_2026.xlsx` and `northern_camps_fuel_deliveries_2026.txt` per Standard NCG-2027-08 Section 1, then combined unrounded physical diagnostics via R_i = (V_c / 4.0) * (P_u / 50.0) * (E_coh / 3.0). This ranks Kluane Crossing #1 (1.525) cleanly ahead of Atlin Basin (1.186), Cassiar Shelf (1.015), Liard Bench (1.007), and Nahanni Ridge (0.949), clearing #2 Atlin Basin by +0.339 index points. Kluane Crossing remains #1 across alternative stereological estimators, continuous OU first-passage solvers, and random-matrix spectral debiasers.

## Alternative Answers / Paths

Valid routes:
1. Replacing Silverman KDE in Cahn-Fullman inversion with Scott KDE, 0.8x/1.25x scaled bandwidths, local quadratic density estimation, symmetric 0.20 m histogram density, or 2-component parametric LogNormal and Weibull chord-kernel MLE shifts Kluane Crossing V_c across 4.88% to 5.17% (all inside band) and preserves Kluane Crossing as #1.
2. Estimating stationary OU parameters via OLS, Yule-Walker, or joint 6-year plus 5-minute burst Gaussian MLE and solving continuous-time survival via refined 850-node Crank-Nicolson PDE, matrix-exponential generator (`expm`), or fine-grid Brownian-bridge Monte Carlo (40,000 paths, 1-hour steps, one seed per facility in register order, seeds 17 to 21) gives Kluane Crossing P_u of 59.98% to 61.11% (all inside band) and keeps Kluane Crossing #1.
3. Replacing iterative BBP inversion with Benaych-Georges-Nadakuditi empirical Stieltjes inversion, pooled unbiased Frobenius second-moment U-statistics (averaging per-episode theta^2 across all 28 episodes before taking the square root, Atlin 3.48), pooled 4-fold all-pairs cross-covariance U-statistics (Atlin 3.68), 10%-trimmed BBP, or per-episode hard-thresholded BBP and per-episode Frobenius U-statistics (Atlin 3.04 to 3.20) spans Atlin Basin 3.04 to 3.68 and Kluane Crossing 3.03 to 3.09 (mm/s)^2 (all inside band) and leaves Kluane Crossing #1.

Tempting wrong approaches:
1. Standard single-domain workflows (truncated Delesse borehole sum `sum(ell > 4.0)/L`, discrete 12-hour AR(1) Monte Carlo or block-maxima GEV, and 1-factor sample PCA/PPCA) file Kluane Crossing at 2.65%, 6.40%, and 4.27 (mm/s)^2 while inflating Atlin Basin to 7.41 (mm/s)^2, assigning the stabilization rig to Atlin Basin (0.997 vs Kluane 0.121); ruled out because truncated chords omit off-center glancing hits on isotropic 3D spheres, discrete 12-hour polling misses Holder-1/2 inter-tick diffusion crossings verified on 5-minute bursts, and sample PCA exhibits 6.8% to 55.6% half-episode subsampling drift.
2. Disciplined out-of-sample cross-validation and shrinkage workflows (truncated Delesse borehole sum, discrete 12-hour AR(1) Monte Carlo, and 5-fold CV-PCA or linear Ledoit-Wolf shrinkage) depress Kluane Crossing coherent swarm energy to 1.91 or 0.37 (mm/s)^2 due to BBP eigenvector de-alignment and linear spike compression, assigning the rig to Cassiar Shelf (0.427 or 0.086); ruled out by continuous inter-tick diffusion and random-matrix subsampling invariance.
