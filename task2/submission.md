## Tags

- Domain: physical-environmental-sciences
- Subdomain: inverse-problems-data-assimilation
- Analysis Type: anomaly-detection
- Geography: Magallanes Basin, Chile

## Final Recommendation

**Tier 2: Hold at Phase-1 Injection Cap with Full Three-Barrier Remediation**, rejecting both Phase-2 injection expansion (Tier 0 and Tier 1) and mandatory reservoir depressurization (Tier 3).

All three independent statutory containment barriers sit firmly inside their Amber operating bands on the archive closed on 31 December 2026:

- Confining aquitard basin-weighted upward Darcy brine seepage (`G1`): **62.04 mm/yr** (band 53.98 to 70.10 mm/yr; Amber band 35.0 to 105.0 mm/yr), led by North Dome at 75.98 mm/yr, Central Crest at 62.10 mm/yr, and South Flank at 45.20 mm/yr.
- Shallow alluvial aquifer projected 2027 deep-brine chloride source loading (`G2`): **168.70 t Cl/yr** (band 163.63 to 173.76 t Cl/yr; Amber band 110.0 to 220.0 t Cl/yr), up from 150.71 t Cl/yr in 2026, with 634.4 t Cl cumulative excess chloride entered over 2021-2026 and 55.07 mg/L end-2026 reach-mean bulk porewater excess chloride.
- Dome-total net geogenic surface CO2 emission (`G3`): **27.76 t CO2/day** (band 26.17 to 29.35 t CO2/day; Amber band 18.0 to 38.0 t CO2/day), summed across EC-North (8.35 t CO2/day), EC-Central (11.59 t CO2/day), and EC-South (7.82 t CO2/day).

## Supplementary Questions

### pampa_austral_integrity_filing_2027.csv

1. Confining aquitard upward Darcy brine seepage velocities across 20 to 225 m true vertical depth (Barrier 1, `G1`, Amber status 35.0 to 105.0 mm/yr): North Dome 75.98 mm/yr (band 69.11 to 82.85), Central Crest 62.10 mm/yr (band 54.07 to 70.14), South Flank 45.20 mm/yr (band 35.69 to 54.72), and statutory area-weighted basin mean 62.04 mm/yr (band 53.98 to 70.10).
2. Shallow alluvial aquifer excess chloride loading and compliance-reach mass balance across the 30,000 m^2 fault-contact plane (Barrier 2, `G2`, Amber status 110.0 to 220.0 t Cl/yr): calendar year 2026 source loading 150.71 t Cl/yr (band 146.18 to 155.23), projected calendar year 2027 source loading 168.70 t Cl/yr (band 163.63 to 173.76), cumulative 2021-2026 excess chloride mass entered 634.4 t Cl (band 615.4 to 653.4), and end-2026 reach-mean bulk porewater excess chloride 55.07 mg/L (band 53.41 to 56.72).
3. Net geogenic surface CO2 emissions across the 18.0 km^2 dome footprint (Barrier 3, `G3`, Amber status 18.0 to 38.0 t CO2/day): EC-North 8.35 t CO2/day (band 7.95 to 8.75), EC-Central 11.59 t CO2/day (band 10.76 to 12.43), EC-South 7.82 t CO2/day (band 7.46 to 8.17), and dome total 27.76 t CO2/day (band 26.17 to 29.35).
4. Governing statutory disposition filed identically across all deliverables: **Tier 2: Hold at Phase-1 Injection Cap with Full Three-Barrier Remediation**.

### pampa_austral_containment_audit_2027.xlsx

1. Opening `Integrity Disposition` sheet states the governing Tier 2 call and links directly via live formulas to `Caprock Thermometry`, `Aquifer Brine Balance`, and `Surface CO2 Fluxes`, confirming all three barriers in Amber and composite index Omega = 1.575 inside the 1.30 to 1.85 Tier 2 band.
2. Each barrier tab reconciles its sector or reach metrics against discretization, baseline-window, loss-function, flux-ramp, and biogenic-response sensitivity ranges alongside independent archive closure checks (2018-2026 warming RMS 0.0205 C vs 0.1246 C steady state; 2023/2025 bulk-core porewater RMS 1.43 mg/L vs 17.76 mg/L equilibrium ADE; mean per-tower nocturnal wind-speed ANOVA F = 0.87 vs 176.1 uncorrected).

### pampa_austral_integrity_briefing_2027.pptx

1. Slide 1 opens directly with **Tier 2: Hold at Phase-1 Injection Cap with Full Three-Barrier Remediation**, presenting all three Amber barrier values (62.04 mm/yr, 168.70 t Cl/yr, 27.76 t CO2/day) and composite Omega = 1.575, while explicitly rejecting Phase-2 expansion and mandatory depressurization.
2. Slides 2 through 6 present the three independent physical inversions, threshold margins across all modeling sensitivities, and the 2027-2028 three-barrier remediation plan.

## Step-by-Step

Independent step 1: Confining aquitard transient advection-conduction borehole thermometry
1. Harmonize all 24,480 rows in `aquitard_borehole_thermometry_2018_2026.csv` by converting Geotermia Sur Ltda. degF records to degC, projecting measured depth to true vertical depth via cos(inclination_deg) from `Borehole_Survey` in `core_lithology_thermal_properties.xlsx`, and averaging the 8 replicate logging passes per borehole, biennial campaign (2018, 2020, 2022, 2024, 2026), and depth (21 to 221 m TVD inside the 20 to 225 m statutory interval).
2. Extract the 29,950 daily records (1945 to 2026) from `magallanes_meteorology_1945_2026.sqlite`, verifying 1:1 annual ground-air warming coupling on the 2015-2026 50 cm soil probe (+1.35 C constant surface insulation offset), subtracting the 1945-1950 six-year mean air temperature baseline (5.48 C, mapped onto annual calendar nodes 1945 to 2026), and confirming +2.45 C multi-decadal regional surface warming over 82 years.
3. Assemble the 4-layer thermal conductivity (2.25 to 3.35 W/m/K) and volumetric heat capacity profile alongside brine heat capacity 4.184 MJ/(m^3 K), and invert the 1D layered Crank-Nicolson transient advection-conduction PDE across all 5 logging campaigns per sector for upward Darcy seepage velocity v_z, initial 1945 surface temperature, and basal heat flux (alternative 10-year 1945-1954, 20-year 1945-1964, and linear-1945 baselines or a baseline-free 4-parameter joint fit all remain inside the reported bands).
4. Verify physical closure against observed 2018-2026 subsurface warming over 20 to 100 m TVD (RMS 0.0205 C and full 5-epoch RMS 0.0137 C vs 0.1246 C and 0.0820 C under steady-state Bredehoeft-Papadopulos).
5. Combine sector velocities using statutory area weights (0.30, 0.45, 0.25).
6. Result: upward Darcy seepage velocities are North Dome 75.98 mm/yr (band 69.11 to 82.85), Central Crest 62.10 mm/yr (band 54.07 to 70.14), South Flank 45.20 mm/yr (band 35.69 to 54.72), and basin-weighted 62.04 mm/yr (band 53.98 to 70.10, Barrier 1 Amber).

Independent step 2: Shallow alluvial aquifer dual-domain mobile-immobile brine chloride inversion
1. Harmonize all 21,980 rows in `shallow_aquifer_well_chemistry_2021_2026.csv` by filtering chloride records, converting LabQuim Austral meq/L splits using 35.453 g/mol, and subtracting the 42.0 mg/L regional background established by upgradient wells BG-01 and BG-02 across all 157 biweekly surveys.
2. Extract seasonal Darcy flux (mean 15.0 m/yr across the 30,000 m^2 fault-contact plane), well distances (120 to 945 m), gravimetric total porosity (0.32), and all 36 sediment bulk-core centrifuge porewater excess chloride extracts (2023 and 2025) from `aquifer_hydrogeology_and_cores.xlsx`.
3. Note that bulk-core porewater excess chloride sits systematically below pumped mobile well concentrations at identical locations and dates, evidencing finite-rate diffusive sequestration into low-permeability immobile clay lenses.
4. Jointly invert the coupled 1D dual-domain mobile-immobile (Coats-Smith) advection-dispersion PDE with Robin fault-plane flux boundary and exact spatial interpolation to literal well and core coordinates across the biweekly well breakthrough curves and 2023/2025 bulk-core extracts, recovering mobile porosity 0.102 (immobile 0.218), exchange rate 0.116 yr^-1, dispersion 3653 m^2/yr, and 371.5 t Cl stored in immobile clay by end-2026.
5. Verify bulk-core closure across both coring campaigns (RMS 1.43 mg/L vs 17.76 mg/L for 1-domain equilibrium ADE and 13.83 mg/L for constant linear partitioning).
6. Result: deep-brine chloride source loading is 150.71 t Cl/yr in 2026 (band 146.18 to 155.23) and projected 168.70 t Cl/yr in 2027 (band 163.63 to 173.76, Barrier 2 Amber), with cumulative 2021-2026 entered mass 634.4 t Cl (band 615.4 to 653.4) and end-2026 reach-mean bulk porewater excess chloride 55.07 mg/L (band 53.41 to 56.72).

Independent step 3: Eddy-covariance closed-path cospectral attenuation deconvolution and biogenic partitioning
1. Harmonize all 9,600 half-hourly intervals in `eddy_covariance_30min_fluxes_2022_2026.csv` by dividing EC-Central and EC-South mg CO2/(m^2 s) fluxes by 0.04401 to obtain umol CO2/(m^2 s) and aligning CLST (UTC-3) timestamps to UTC using `surface_tower_metadata.json`.
2. Load all 192 frequency-band cospectral records in `tower_cospectral_band_summaries.ndjson` across all four towers and four wind-stability regimes, fitting the stability-dependent sonic peak-frequency curve and tower-specific closed-path first-order cutoff time constants tau_c: EC-North 0.475 s, EC-Central 0.648 s, EC-South 0.819 s, and EC-Ref 0.583 s (cospectral RMS 0.0187 vs 0.5810 flat).
3. Integrate the spectral transfer attenuation factor A(U, z/L; tau_c) over log-frequency quadrature for every half-hourly interval across all four towers, showing strong attenuation during windy stable nocturnal regimes.
4. Fit the joint forward-operator maximum-likelihood ecosystem model (constant dome geogenic emission plus shared steppe soil respiration and photosynthesis anchored at zero geogenic emission on EC-Ref), converting umol/(m^2 s) to t CO2/day using 3.802464 t/(km^2 day) and sector areas (5.5, 7.0, 5.5 km^2).
5. Verify nighttime wind-speed residual invariance via the per-tower mean ANOVA F-statistic across 6 nocturnal wind-speed bins (mean per-tower F = 0.87 vs 176.1 uncorrected and 79.8 under FLUXNET u*-filtering).
6. Result: net geogenic surface CO2 emissions are EC-North 8.35 t CO2/day (band 7.95 to 8.75), EC-Central 11.59 t CO2/day (band 10.76 to 12.43), EC-South 7.82 t CO2/day (band 7.46 to 8.17), and dome total 27.76 t CO2/day (band 26.17 to 29.35, Barrier 3 Amber).

Combine
1. Evaluate each barrier result against Directive SMA-MAG-2027-09 bands: Step 1 yields 62.04 mm/yr (Amber, 35.0 to 105.0), Step 2 yields 168.70 t Cl/yr (Amber, 110.0 to 220.0), and Step 3 yields 27.76 t CO2/day (Amber, 18.0 to 38.0).
2. Compute the ungraded Composite Containment Integrity Index: Omega = (62.04 / 38.0)^0.40 * (168.70 / 110.0)^0.35 * (27.76 / 18.0)^0.25 = 1.575 (inside the Tier 2 range 1.30 to 1.85, with headroom 0.275 above 1.30 and 0.275 below 1.85).
3. Because all three barriers are Amber, zero barriers are Red, and Omega sits within 1.30 to 1.85, the statutory operating disposition is **Tier 2: Hold at Phase-1 Injection Cap with Full Three-Barrier Remediation**.

## Alternative Answers / Paths

Valid routes that reach the same answer:
1. Implicit Euler discretization of the layered 1D transient advection-conduction PDE in Step 1 gives basin seepage 61.96 mm/yr (Amber), holding Tier 2.
2. Huber robust loss on the 5-epoch borehole transient inversion gives basin seepage 62.01 mm/yr (across discretization, baseline-window, robust-loss, and jackknife sensitivities: 55.26 to 69.05 mm/yr), holding Tier 2.
3. Upwind finite-volume discretization of the coupled dual-domain aquifer PDE in Step 2 gives projected 2027 brine loading 168.71 t Cl/yr (Amber), holding Tier 2.
4. Allowing a quadratic time ramp J(t) in the coupled dual-domain aquifer inversion gives projected 2027 brine loading 170.41 t Cl/yr (across discretization, core-weight, constant-flux, robust-loss, and well-subset sensitivities: 165.69 to 170.41 t Cl/yr), holding Tier 2.
5. Replacing Lloyd-Taylor biogenic soil respiration with a Q10 temperature response inside the cospectrally deconvolved Step 3 model gives dome geogenic emission 27.26 t CO2/day (Amber), holding Tier 2.
6. Using nonparametric cubic splines for steppe biological exchange inside the cospectrally deconvolved Step 3 model gives dome geogenic emission 27.77 t CO2/day (across biogenic-response, robust-loss, nighttime-only, and quadrature sensitivities: 26.38 to 27.83 t CO2/day; composite Omega across sensitivities: 1.509 to 1.644), holding Tier 2.

Tempting wrong approaches:
1. Textbook steady-state and equilibrium workflow (truncating the upper 60 m of borehole logs for steady-state Bredehoeft-Papadopulos, fitting a 1-domain equilibrium ADE with free effective porosity theta_eff = 0.463 to biweekly wells, and applying FLUXNET u* >= 0.45 m/s filtering without cospectral deconvolution): fits 2026 borehole logs to R^2 = 0.9976 and biweekly wells to R^2 = 0.9948, yet files 23.46 mm/yr (Green), 252.23 t Cl/yr (False Red, cumulative 1183.1 t Cl), and 10.94 t CO2/day (Green), with Omega = 0.973, wrongly recommending **Tier 3: Mandatory Reservoir Depressurization** via the False Red aquifer (fixing total porosity at 0.32 inside the linear-ramp 1-domain ADE instead yields 179.41 t Cl/yr Amber and 811.5 t Cl cumulative at R^2 = 0.9932, still mis-specifying the call as Tier 1 alongside Green G1 and G3); ruled out by three independent data checks required for archive consistency: 2018-2026 subsurface warming (RMS 0.1246 vs 0.0205 C), 2023/2025 bulk-core porewater closure (RMS 17.76 free-porosity and 17.84 fixed-0.32 vs 1.43 mg/L), and per-tower nocturnal wind-speed residual invariance (F = 79.8 vs 0.87).
2. Direct control-plane and gradient-boosted ML workflow (per-sector 2026 borehole-profile HistGradientBoosting denoising feeding steady-state Bredehoeft-Papadopulos over 65 to 221 m, biweekly well HistGBT on time, distance, and annual harmonics evaluated at the 120 m control plane, and half-hourly eddy-covariance HistGBT on soil temperature, PAR, wind speed, friction velocity, stability, and tower indicators): achieves clean 5-fold cross-validation on every primary table (0.0978 C, 3.70 mg/L, 0.0614 umol/m^2/s), yet files 26.76 mm/yr (Green), 100.90 t Cl/yr (Green; direct linear control-plane 100.27 t Cl/yr), and 13.96 t CO2/day (Green; raw uncorrected parametric 13.88 t CO2/day), with Omega = 0.791, wrongly recommending **Tier 0: Approve Phase-2 Full-Scale Expansion**; ruled out by the same three physical archive data checks (2018-2026 warming closure, 2023/2025 bulk-core porewater closure, and nighttime wind-speed cospectral invariance).
