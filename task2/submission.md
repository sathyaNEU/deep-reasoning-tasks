## Final Recommendation

Skjoldafjord Marine Observatory should activate Mandatory Tier-2 deep-basin oxygenation starting **2027-Q3 through 2027-Q4**, keeping oxygenation barges on standby during 2027-Q2 and returning to standby in 2028-Q1. This rejects both premature mobilization in 2027-Q2 and a no-activation hold across the cycle.

The decision is governed by three independent physical diagnostics reconciled from the observatory archives closed on 2026-12-31:

- De-aliased deep-basin baseline oxygen deficit (85 to 160 m compliance stratum): **153.45 umol/kg** in 2027-Q2, **123.06 umol/kg** in 2027-Q3, **113.23 umol/kg** in 2027-Q4, and **124.91 umol/kg** in 2028-Q1. Removing sub-Nyquist internal-tide aliasing removes the apparent spring surge and keeps 2027-Q2 safely in standby.
- True in-situ stagnant biological oxygen consumption: **61.86 umol/kg/yr** in 2027-Q2, **209.90 umol/kg/yr** in 2027-Q3, **178.02 umol/kg/yr** in 2027-Q4, and **48.25 umol/kg/yr** in 2028-Q1. Separating continuous vertical diapycnal diffusion and seasonal sill entrainment via conservative seawater tracers proves summer biological uptake is more than double raw apparent drawdown and pushes 2027-Q3 well past the compliance trigger.
- Bioturbation-deconvolved benthic phosphorus deposition flux: **4.890 g P/m^2/yr** in Inner Trough, **3.733 g P/m^2/yr** in Central Sump, and **3.201 g P/m^2/yr** in Outer Slope at mid-2026, projecting area-weighted basin loading of **4.225 g P/m^2/yr** in 2027-Q2, **4.289 g P/m^2/yr** in 2027-Q3, **4.353 g P/m^2/yr** in 2027-Q4, and **4.417 g P/m^2/yr** in 2028-Q1. Reversing seabed bioturbation dilution confirms autumn loading sustains consecutive-quarter exceedance through 2027-Q4.

All figures are reconciled identically across `oxygenation_schedule_2027_2028.csv`, `skjoldafjord_hypoxia_diagnostics.xlsx`, and `skjoldafjord_oxygenation_brief.pptx`.

## Supplementary Questions

1. **What is the non-tidal deep-basin baseline oxygen deficit (umol/kg) in the 85 to 160 m compliance stratum for each forward quarter from 2027-Q2 through 2028-Q1, and what cross-platform verification confirms tidal independence?**
   - 2027-Q2 (`2027-05-15`): **153.45 umol/kg** (accepted band 148.8 to 158.1)
   - 2027-Q3 (`2027-08-15`): **123.06 umol/kg** (accepted band 117.0 to 129.1)
   - 2027-Q4 (`2027-11-15`): **113.23 umol/kg** (accepted band 109.1 to 117.3)
   - 2028-Q1 (`2028-02-15`): **124.91 umol/kg** (accepted band 117.9 to 131.9)
   - Cross-platform tidal residual invariance across 8 phase bins on irregular-hour underway towed CTD casts yields ANOVA F = **0.42** (M2), **1.72** (S2), **1.34** (K1), and **0.66** (O1) (all passing tidal independence, compared with M2 F = 11.75 for synoptic GAM, F = 12.01 for HistGradientBoosting, and K1 F = 46.98 / S2 F = 10.33 for synoptic-only multi-lag tide regressions).

2. **What is the true stagnant-period in-situ biological oxygen consumption rate (umol/kg/yr) across the four planning quarters after separating vertical diapycnal diffusion and lateral sill entrainment, and how do the inverted transport rates close independent Total Alkalinity mass balance?**
   - 2027-Q2 (spring): **61.86 umol/kg/yr** (accepted band 60.00 to 63.71)
   - 2027-Q3 (summer): **209.90 umol/kg/yr** (accepted band 203.60 to 216.20)
   - 2027-Q4 (autumn): **178.02 umol/kg/yr** (accepted band 172.68 to 183.36)
   - 2028-Q1 (winter): **48.25 umol/kg/yr** (accepted band 45.20 to 49.70)
   - Inverted conservative-tracer transport parameters (K_z = **2.601e-4 m^2/s** and seasonal sill entrainment q_in = 1.152, 0.851, 1.346, and 2.205 yr^-1) close out-of-sample Total Alkalinity conservation at RMS = **1.36 umol/kg/yr** with zero free parameters (vs 11.85 umol/kg/yr without transport).

3. **What are the contemporary (mid-2026) surface benthic phosphorus deposition fluxes (g P/m^2/yr) in each mapped seabed zone and the projected bathymetric area-weighted basin fluxes across 2027-Q2 through 2028-Q1 after correcting for seabed bioturbation?**
   - Mid-2026 seabed zones: Inner Trough **4.890 g P/m^2/yr** (band 4.500 to 5.368), Central Sump **3.733 g P/m^2/yr** (band 3.355 to 4.004), and Outer Slope **3.201 g P/m^2/yr** (band 2.850 to 3.350).
   - Area-weighted basin flux trajectory (weights 0.35, 0.40, 0.25): 2027-Q2 **4.225**, 2027-Q3 **4.289**, 2027-Q4 **4.353**, and 2028-Q1 **4.417 g P/m^2/yr** (bands 3.940 to 4.487, 4.000 to 4.564, 4.060 to 4.642, and 4.110 to 4.719).
   - Out-of-sample validation on historical 137Cs fallout horizons using 210Pb-inverted chronology parameters closes at RMS = **1.26 Bq/kg** (vs 7.32 Bq/kg without bioturbation).

## Step-by-Step

### Independent step 1: De-aliased sub-sill baseline oxygen deficit (2027-Q2 to 2028-Q1)

1. Harmonize `synoptic_ctd_transects_2023_2026.csv` (24,832 depth-binned rows across 776 casts over 97 fortnightly campaigns) by converting Norwegian CET/CEST timestamps to UTC, computing UNESCO EOS-80 potential density from salinity and temperature, converting mL/L (44.6596 umol/mL) and mg/L (31.2512 umol/mg) channels to umol/kg, filtering strictly to the 85 to 160 m compliance stratum, and forming cast-level mean deficit D = 310.0 - O2.
2. Parse `opportunistic_ferrybox_profiles.ndjson` (420 irregular-hour UTC underway towed CTD casts at 52 m nominal depth) into D = 310.0 - O2 and interpolate hourly outer-pier sea level from `outer_pier_tide_gauge_hourly.sqlite` (35,064 rows) to confirm deseasonalized lag-0 correlation with sea level is near zero (-0.0397 on synoptic OLS residuals, 0.0241 on underway towed OLS residuals) due to 90-degree baroclinic phase quadrature.
3. Diagnose fortnightly fixed-hour aliasing by binning irregular-hour underway towed residuals across 8 phase bins per tidal constituent: standard synoptic OLS (M2 F = 17.18), Cubic-Spline GAM (M2 F = 11.75), and HistGradientBoosting (M2 F = 12.01) all leave severe residual tidal structure despite strong synoptic 5-fold CV RMSE (5.015 and 5.562 vs OLS 24.672), and synoptic-only multi-lag sea-level filters fail K1 (F = 46.98) and S2 (F = 10.33).
4. Fit the joint super-Nyquist harmonic model across all 776 synoptic casts and 420 underway towed casts simultaneously, estimating secular drift, annual and semiannual seasonal harmonics, an explicit platform depth-stratum offset (-34.0 umol/kg), and the four principal IHO astronomical constituents (M2 period 12.4206 hr, S2 12.0 hr, K1 23.9345 hr, O1 25.8193 hr; joint standardized design matrix condition number 9.54).
5. Verify cross-platform tidal independence on irregular-hour underway towed residuals across all four principal constituents (8-bin ANOVA F = 0.42 M2, 1.72 S2, 1.34 K1, 0.66 O1) and evaluate the non-tidal baseline at the four forward quarter midpoints at the 85 to 160 m compliance stratum level.
6. **Result:** De-aliased baseline oxygen deficit D_base = **153.45 umol/kg** (2027-Q2), **123.06 umol/kg** (2027-Q3), **113.23 umol/kg** (2027-Q4), and **124.91 umol/kg** (2028-Q1), verified by 4-constituent tidal ANOVA (M2 F = 0.42, S2 1.72, K1 1.34, O1 0.66).

### Independent step 2: Conservative-tracer PDE-inverted seasonal biological oxygen consumption

1. Harmonize `moored_basin_oxygen_profiles_2023_2026.csv` (20,398 daily sensor readings across 208 weeks) by converting mg/L channels to umol/kg via UNESCO EOS-80 potential density, removing semi-annual optode biofouling zero-drift using the calibration table in `observatory_station_registry.json`, and averaging across basin moorings at 72.5, 122.5, and 172.5 m (vertical spacing 50.0 m) and outer-sill moorings at 65.0 m.
2. Exclude the 8 documented episodic sill-overflow renewal weeks from `observatory_station_registry.json`, retaining all 200 stagnant non-flushing weeks assigned to calendar quarters by their mid-week UTC date. Compute Monday-to-Monday week-endpoint tendencies dC/dt using dt = 7.0 / 365.2422 yr, finite-volume vertical curvature D_C = (C_72.5 - 2*C_122.5 + C_172.5) / 50.0^2, and sill-to-basin contrast Del_C = C_65.0 - C_122.5 for dissolved oxygen and for conservative Salinity (S) and Potential Temperature (T) from `sill_boundary_thermohaline_moorings.tsv`.
3. Invert vertical diapycnal diffusivity K_z and four seasonal lateral sill-entrainment rates q_in jointly from the noise-weighted conservative (S, T) advection-diffusion balance dC/dt = K_z * D_C + q_in_s * Del_C (standardized Jacobian condition number 1.85 under RMS column scaling; 1.85 under L2 column scaling), yielding K_z = **2.601e-4 m^2/s** (8208.7 m^2/yr) and q_in = 1.152 (Q2), 0.851 (Q3), 1.346 (Q4), and 2.205 (Q1) yr^-1.
4. Validate the inverted transport parameters out-of-sample with zero free parameters against the 64 independent bottle surveys in `basin_alkalinity_tracer_surveys.xlsx` (assembling opening/closing 122.5 m casts for dTA/dt and mid-survey profile casts at 72.5, 122.5, 172.5, and 65.0 m for D_TA and Del_TA): Total Alkalinity mass-balance residual RMS drops from 11.85 umol/kg/yr (no transport) and 14.97 umol/kg/yr (salinity-only diffusivity) to **1.36 umol/kg/yr** across all 64 surveys (1.36 umol/kg/yr excluding week-8 survey TA-003).
5. Reconstruct true in-situ biological consumption per stagnant week as R_bio(w) = K_z * D_O2(w) + q_in_s * Del_O2(w) - dO2/dt(w) and average by compliance season, avoiding both apparent drawdown understatement and direct O2-gradient regression simultaneity (66.63 umol/kg/yr in Q3).
6. **Result:** True in-situ seasonal biological oxygen consumption R_bio = **61.86 umol/kg/yr** (2027-Q2), **209.90 umol/kg/yr** (2027-Q3), **178.02 umol/kg/yr** (2027-Q4), and **48.25 umol/kg/yr** (2028-Q1), verified by out-of-sample Total Alkalinity closure RMS = 1.36 umol/kg/yr.

### Independent step 3: Bioturbation-deconvolved benthic phosphorus deposition flux

1. Average the three ICP-OES analytical splits per slice in `fjord_sediment_core_geochemistry.csv` (2,250 rows spanning 15 cores x 50 half-cm slices across Inner Trough, Central Sump, and Outer Slope) and extract excess 210Pb_ex = total_pb210 - supported_ra226 alongside 137Cs activity profiles and bathymetric zone weights (0.35, 0.40, 0.25) from `radionuclide_core_chronology.xlsx`.
2. Form the 50-cell finite-volume sediment advection-biodiffusion PDE operator (slice thickness 0.5 cm, step face biodiffusivity D_face = D_b for z_face <= L_b and 0 below, 210Pb half-life 22.23 yr) per seabed zone and invert sedimentation rate w, mixed-layer thickness L_b, and biodiffusivity D_b strictly from excess 210Pb_ex profiles by minimizing relative log-activity sum of squares (scaled by sigma_log = 0.03): Inner Trough (w = 0.462 cm/yr, L_b = 6.07 cm, D_b = 3.50 cm^2/yr), Central Sump (w = 0.394, L_b = 5.60, D_b = 2.54), and Outer Slope (w = 0.351, L_b = 5.16, D_b = 2.43).
3. Validate the 210Pb-inverted chronology out-of-sample against the historical 137Cs fallout horizons (half-life 30.17 yr, fixed 1963-to-1986 fallout pulse ratio 0.25 with one free scale parameter per zone): the bioturbated PDE operator reproduces the broadened 1986 Chernobyl peak and 1963 bomb shoulder at RMS = **1.26 Bq/kg**, versus 7.32 Bq/kg under zero bioturbation.
4. Build each zone's continuous-time matrix-exponential Green's operator G across 76 annual steps (1951 to 2026, labeled at mid-year t = year - 0.5) plus steady pre-1951 background column p_pre using effective areal density 10 * rho_d (dry bulk densities 0.48, 0.52, and 0.58 g/cm^3). Invert the unmixed surface phosphorus flux J_P(t) via second-difference Tikhonov deconvolution on relative-noise-normalized residuals (Aw = A / (0.025 * mean(C_P)), second-difference penalty lambda = 8.0, pre-1951 continuity penalty 50.0), and project the final 8-year linear trend (2018.5 to 2025.5) forward to mid-2026 and the four 2027-Q2 through 2028-Q1 evaluation midpoints.
5. Aggregate the three zone flux projections using the statutory bathymetric area weights (0.35 Inner Trough, 0.40 Central Sump, 0.25 Outer Slope).
6. **Result:** Mid-2026 surface phosphorus fluxes are **4.890** (Inner Trough), **3.733** (Central Sump), and **3.201 g P/m^2/yr** (Outer Slope); area-weighted basin fluxes are **4.225** (2027-Q2), **4.289** (2027-Q3), **4.353** (2027-Q4), and **4.417 g P/m^2/yr** (2028-Q1), verified by 137Cs impulse RMS = 1.26 Bq/kg.

### Combine (ungraded)

Combine the three independent physical outputs via the statutory formula `Psi_q = (D_base_q + tau_res_q * R_bio_q * (J_P(t_q) / 2.50)^0.65) / 190.0` using unrounded intermediates and `tau_res = (0.20, 0.45, 0.38, 0.16)`:

- 2027-Q2: `Psi_2027Q2 = 0.899` (below 1.00 by 0.1008 -> Standby)
- 2027-Q3: `Psi_2027Q3 = 1.354` (exceeds 1.00 by 0.354 -> Breach #1, Activate)
- 2027-Q4: `Psi_2027Q4 = 1.107` (exceeds 1.00 by 0.107 -> Breach #2 consecutive, Activate)
- 2028-Q1: `Psi_2028Q1 = 0.716` (below 1.00 by 0.2837 -> Standby)

Under the strict two-consecutive-quarter rule, Mandatory Tier-2 Deep-Basin Oxygenation activates starting **2027-Q3 through 2027-Q4**.

## Alternative Answers / Paths

### Valid Alternative Routes (All Confirm 2027-Q3 through 2027-Q4 Activation)

All 14 defensible model specifications across the three independent archives land inside every graded band and yield the exact same Mandatory Tier-2 activation window (2027-Q3 through 2027-Q4, minimum margin 4.84x variant spread). Six representative valid routes:

1. **Golden super-Nyquist 4-constituent harmonic + (S,T) PDE budget + Tikhonov lambda=8 deconvolution:** D_2027Q2 = 153.45 umol/kg, R_bio_Q3 = 209.90 umol/kg/yr, J_P_2027Q4 = 4.353 g P/m^2/yr; Psi = [0.899, 1.354, 1.107, 0.716] -> Activate 2027-Q3 through 2027-Q4.
2. **Extended 5-constituent harmonic (+N2) + seasonal K_z PDE budget + Tikhonov lambda=5 deconvolution:** D_2027Q2 = 153.47 umol/kg, R_bio_Q3 = 209.86 umol/kg/yr, J_P_2027Q4 = 4.342 g P/m^2/yr; Psi = [0.899, 1.353, 1.107, 0.716] -> Activate 2027-Q3 through 2027-Q4.
3. **Equal-platform-weighted harmonic + standardized Ridge (S,T) PDE + parametric softplus deconvolution:** D_2027Q2 = 153.42 umol/kg, R_bio_Q3 = 209.10 umol/kg/yr, J_P_2027Q4 = 4.413 g P/m^2/yr; Psi = [0.899, 1.357, 1.109, 0.716] -> Activate 2027-Q3 through 2027-Q4.
4. **Ridge-stabilized harmonic + 3-tracer joint (S+T+TA) PDE + piecewise-linear deconvolution:** D_2027Q2 = 153.41 umol/kg, R_bio_Q3 = 209.96 umol/kg/yr, J_P_2027Q4 = 4.327 g P/m^2/yr; Psi = [0.899, 1.351, 1.104, 0.716] -> Activate 2027-Q3 through 2027-Q4.
5. **Huber-IRLS robust harmonic + stricter +/-1-week flushing buffer PDE + joint 210Pb+137Cs chronology:** D_2027Q2 = 153.44 umol/kg, R_bio_Q3 = 209.90 umol/kg/yr, J_P_2027Q4 = 4.456 g P/m^2/yr; Psi = [0.900, 1.364, 1.116, 0.718] -> Activate 2027-Q3 through 2027-Q4.
6. **Station-FE harmonic + Huber-IRLS (S,T) PDE + logistic-taper bioturbation deconvolution:** D_2027Q2 = 153.44 umol/kg, R_bio_Q3 = 210.09 umol/kg/yr, J_P_2027Q4 = 4.525 g P/m^2/yr; Psi = [0.901, 1.372, 1.120, 0.718] -> Activate 2027-Q3 through 2027-Q4.

### Tempting Wrong Approaches (Ruled Out by Independent Physical Checks)

1. **Cross-validated Cubic-Spline GAM on synoptic transects + Ridge apparent oxygen drawdown + deep-210Pb Cubic-Spline GAM on sediment cores (5-fold CV `random_state = 42`, synoptic `SplineTransformer` 10 knots forecast / 32 knots CV with `Ridge alpha = 1.0`, core `SplineTransformer` 16 knots):** This approach looks compelling on primary-table 5-fold cross-validation (synoptic GAM RMSE 5.015 vs OLS 24.672; apparent oxygen Ridge RMSE 5.047 beating PDE CV 10.638 with R^2 = 0.9785; sediment core GAM RMSE 0.0372 with R^2 = 0.9813). However, it produces D_2027Q2 = 242.99 umol/kg, R_bio_Q3 = 90.89 umol/kg/yr, and J_P_2027Q4 = 2.602 g P/m^2/yr, yielding Psi = [1.309, 0.990, 0.708, 0.931] and wrongly recommending **no Mandatory Tier-2 activation** (isolated 2027-Q2 exceedance only). It is ruled out by three independent data checks pinned in the governing protocol: underway towed tidal ANOVA M2 F = 11.75 (vs 0.42; synoptic multi-lag tide regressions similarly fail K1 F = 46.98 and S2 F = 10.33), Total Alkalinity mass-balance RMS = 11.85 umol/kg/yr (vs 1.36), and 137Cs impulse-response RMS = 7.32 Bq/kg (vs 1.26).
2. **Gradient-boosted trees (`HistGradientBoostingRegressor`, `random_state = 42`, 5-fold CV `random_state = 42`) across all three primary tables:** Trained with standard calendar, sea-level, hydrographic, and depth-age features, boosted trees pass primary-table cross-validation cleanly (synoptic CV 5.562, oxygen CV 4.482, sediment CV 0.0513), yet file D_2027Q2 = 207.66 umol/kg, R_bio_Q3 = 91.03 umol/kg/yr, and J_P_2027Q4 = 2.296 g P/m^2/yr, giving Psi = [1.120, 0.928, 0.730, 0.723] and wrongly recommending **no Mandatory Tier-2 activation**. It is ruled out by the same three physical diagnostics (tidal ANOVA M2 F = 12.01, Total Alkalinity closure RMS = 11.85 umol/kg/yr, and 137Cs fallout profile RMS = 7.32 Bq/kg).
