# task2: 2027 Waikato Geothermal Caprock Integrity Anomaly Certification

## Stump core

| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| Kauri Flats | 1 | 1.196 | 0.0819 | 0.3609 | 0.6697 | 0.3384 | S1 |
| Miro Basin | 1 | 1.647 | 0.0675 | 0.4712 | 0.605 | 0.4681 | S3 |
| Rimu Terrace | 1 | 0.7495 | 0.0718 | 1.484 | 2.813 | 1.396 | forced |
| Tawa Ridge | 1 | 0.7962 | 0.0919 | 2.011 | 2.297 | 1.902 | S2 |

| Run route | Call | Kauri Flats | Miro Basin | Rimu Terrace | Tawa Ridge |
|---|---|---|---|---|---|
| cutoff | wrong | 0.5338 | 0.4542 | 1.742 | 1.697 |
| generous | wrong | 34.83 | 20.78 | 26.65 | 22.09 |
| hedge | wrong | 0.5931 | 0.838 | 1.292 | 1.698 |

| Figure | Step | Golden | Band (3% floor) | S1 lost | S2 lost | S3 lost | Reflex route |
|---|---|---|---|---|---|---|---|
| Q95_kauri | R1 | 17.16 | 16.28 to 17.69 | moves | - | - | lost |
| Q95_miro | R1 | 12.59 | 11.94 to 13.11 | moves | - | - | lost |
| Q95_rimu | R1 | 14.29 | 12.97 to 14.96 | moves | - | - | lost |
| Q95_tawa | R1 | 15.63 | 13.51 to 16.05 | moves | - | - | lost |
| Fbrine_kauri | R2 | 0.1591 | 0.1491 to 0.164 | - | moves | - | lost |
| Fbrine_miro | R2 | 0.1408 | 0.1331 to 0.1454 | - | moves | - | lost |
| Fbrine_rimu | R2 | 0.1341 | 0.1254 to 0.1391 | - | moves | - | lost |
| Fbrine_tawa | R2 | 0.09941 | 0.09414 to 0.1019 | - | moves | - | lost |
| Goct_kauri | R3 | 35.48 | 34.68 to 36.2 | - | - | moves | lost |
| Goct_miro | R3 | 75.22 | 74.78 to 76.04 | - | - | moves | lost |
| Goct_rimu | R3 | 31.68 | 30.7 to 32.4 | - | - | moves | lost |
| Goct_tawa | R3 | 41.51 | 40.91 to 41.81 | - | - | moves | lost |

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
| cutoff run route | wrong | 29 |
| generous run route | wrong | 10 |
| hedge run route | wrong | 22 |

`CORE PASS level 5  task2`

Unobserved part: Each compartment's 2027 Caprock Integrity Anomaly Index Phi_i multiplies three physical quantities that no single shipped table directly observes: (1) the 95th percentile of 400m x 400m arithmetic block-averaged conductive surface heat flux Q95_block (W/m^2) across the full compliance grid, observed only through irregular point-probe surveys; (2) the pre-flash deep-brine aquifer mass intrusion fraction f_brine, observed only in post-flash surface water assays after unknown well-varying steam flashing 1/(1-y); and (3) the 3D octahedral deviatoric shear strain rate gamma_oct (microstrain/yr) of the caprock formation, observed only as 1D uniaxial strain projections along deviated 3D boreholes.
Instruments: Step 1 uses surface_heatflux_surveys.csv and compliance_grid_registry.sqlite (blind spot: point probes carry micro-scale spatial nugget and within-block dispersion, filing direct raw point Q95 at 26.17, 15.81, 23.25, 19.04 W/m^2, while smoothed Kriging maps drop to 13.25, 11.45, 11.02, 12.11 W/m^2). Step 2 uses aquifer_water_chemistry_2023_2026.csv, endmember_reference_assays.xlsx, and weirbox_enthalpy_logs.tsv (blind spot: subsurface steam flashing inflates every solute by 1/(1-y), filing raw Chloride mixing at 0.1841, 0.1637, 0.1645, 0.1879 and raw multi-ion NNLS at 0.1960, 0.1760, 0.1830, 0.2586). Step 3 uses borehole_strain_telemetry.ndjson, borehole_survey_orientations.xml, and thermoelastic_ground_temp.log (blind spot: each gauge projects the 3D tensor along its own direction cosines, filing scalar gauge RMS at 11.26, 18.93, 59.61, 51.99 microstrain/yr and 2D horizontal tensor at 10.56, 18.81, 56.08, 49.18 microstrain/yr).
Referee: Three orthogonal, target-blind physical diagnostics separate golden from every rival without observing any target quantity. Step 1 checks the nested 400m multi-scale probe cluster std ratio against point std: empirical 0.676, golden change-of-support 0.674 (error 0.003), point model 1.000 (error 0.324), smoothed Kriging 0.259 (error 0.417). Step 2 checks thermodynamic steam-fraction closure MAE against independent weir-box quartz-enthalpy logs (never observing f_brine): golden 0.0009, raw-concentration NNLS/Cl 0.2171 (240x worse), linear Cl/B ratio 1.8697. Step 3 checks 3D direction-cosine borehole slope residual RMSE (microstrain/yr): golden 3D tensor 0.93, 2D horizontal tensor 12.41 (13x worse), scalar isotropic model 13.15 (14x worse); plus temporal increment-length scaling invariance refutes monthly-increment 3D tensor averaging (158.9 to 177.3 microstrain/yr vs secular 31.7 to 75.2).
Strongest standard route: Combines 5-fold-CV-optimal Ordinary Kriging / ML spatial block predictions for Step 1, 5-fold-CV-optimal 5-ion raw-concentration NNLS for Step 2, and 2D azimuth-only horizontal tensor regression for Step 3, filing Kauri Flats 0.338 (Clear, wrong), Miro Basin 0.468 (Clear, wrong), Rimu Terrace 1.396 (Flag, wrong), and Tawa Ridge 1.902 (Flag, wrong) for 10/100 on the v6 rubric; refuted by nested 400m cluster dispersion in compliance_grid_registry.sqlite, quartz-enthalpy closure in weirbox_enthalpy_logs.tsv, and 3D direction-cosine residual RMSE in borehole_survey_orientations.xml.
Said out loud: S1 ("statutory compliance is defined on 400m x 400m block-averaged conductive heat flux rather than point probes, so both raw point quantiles and smoothed Kriging/ML maps misstate block tail variance") still leaves 4 dependent operations: NZTM coordinate alignment and temporal detrending to 2027, isotropic semivariogram estimation separating nugget c0/sill c1/range a, exact Fubini arithmetic block-covariance integration or fine-grid Gaussian simulation, and lognormal arithmetic support quantile evaluation. S2 ("subsurface steam flashing concentrates all non-volatile solutes by an unknown well-varying factor 1/(1-y), so raw concentrations confound boiling with deep-brine mixing while ion ratios mix hyperbolically") still leaves 4 dependent operations: multi-lab mmol/kg and meq/L unit harmonization to mg/L, compartment end-member linkage, per-sample boiling-invariant Aitchison CLR nonlinear hyperbolic profile-likelihood inversion across 5 solutes, and 2027 projection with quartz-enthalpy closure verification. S3 ("each deviated borehole gauge projects the 3D symmetric caprock strain-rate tensor along its 3D direction cosines, while epoch-by-epoch tensor norms suffer 5-DOF non-central noise inflation") still leaves 4 dependent operations: magnetic declination (+22.4 deg) and plunge conversion to 3D direction-cosine quadratic forms, seasonal thermoelastic removal and multi-year per-gauge secular slope/variance estimation, weighted 6-component 3D symmetric tensor inversion, and trace-debiased 3D octahedral deviatoric shear computation.
Worth: S1 on Kauri Flats moves Phi by 0.273 (3.3x family spread 0.0819; Step 1 Q95 band 16.28 to 17.69 W/m^2 vs Kriging 13.25). S2 on Tawa Ridge moves Phi by 1.280 (13.9x family spread 0.0919; Step 2 f_brine band 0.0941 to 0.1019 vs NNLS 0.2586). S3 on Miro Basin moves Phi by 1.232 (18.3x family spread 0.0675; Step 3 gamma_oct band 74.78 to 76.04 vs scalar RMS 18.93 and 2D horizontal 18.81).
Regimes: Every mechanism runs physically across all four compartments at realistic field intensity (no control-only or planted compartment): Step 1 range varies 145m to 350m across compartments; Step 2 mean steam flashing varies 0.12 to 0.45 across compartments; Step 3 strain regime spans pure oblique/dipping shear (Kauri Flats, Miro Basin) to compaction-dominated shear (Rimu Terrace, Tawa Ridge). Every shortcut misses every compartment's graded band in its own step.
Sharp: S1: (1) Ordinary Kriging/LightGBM passes 5-fold point CV best while hiding block smoothing bias; (2) requires fitting spatial covariance and Fubini arithmetic block integration; (3) compliance grid and nested clusters sit in SQLite alongside CSV surveys; (4) correction differs across compartments by correlation range and nugget; (5) owns 4 graded Q95_block figures in Step 1. S2: (1) 5-ion raw NNLS/ML passes 5-fold CV at R^2 > 0.96 because boiling scales all ions together; (2) requires Aitchison CLR hyperbolic nonlinear inversion; (3) end-members sit in multi-sheet XLSX and enthalpy closure in TSV; (4) boiling bias varies from +16% (Miro) to +160% (Tawa); (5) owns 4 graded f_brine figures in Step 2. S3: (1) scalar RMS and 2D horizontal fits look clean in 1D plots because plunge masks azimuth harmonics; (2) requires full 6-component 3D secular tensor inversion with trace debiasing; (3) borehole orientations sit in XML and thermal cycles in a text log alongside NDJSON telemetry; (4) flips sign across compartments (-75% on Miro pure shear vs +88% on Rimu compaction); (5) owns 4 graded gamma_oct figures in Step 3.
Earns: Golden 100; R1 lost alone 60; R2 lost alone 60; R3 lost alone 60; any two hard steps lost (R1+R2, R1+R3, R2+R3) 35; any one stump fixed alone on reflex 35; reflex route (all three lost) 10; rigorous standard route 10; generous run route 10; hedge run route 22; cutoff run route 29.

## Build brief

World: The Waikato Geothermal Integrity Directorate (New Zealand, NZD) conducts annual statutory caprock integrity certification for four named geothermal injection compartments (Kauri Flats, Miro Basin, Rimu Terrace, Tawa Ridge) ahead of the 2027 Operating Season (1 January 2027 to 31 December 2027, as-of date 31 December 2026). Four Directorate staff drawn from guard.py names (Patrick Shailer, Kaia Turner, Rachel Simonsen, Blake Muir) author the governing protocol and technical field metadata. Each compartment is monitored by three physically and organisationally disjoint telemetry systems: (A) surface thermal-probe campaign surveys stored in CSV + SQLite spatial compliance registry; (B) shallow-aquifer water-chemistry laboratory assays in CSV + multi-sheet XLSX end-member archive + TSV weir-box enthalpy logs; (C) deviated-borehole optical-fiber strain telemetry in NDJSON + XML directional borehole survey registry + plain-text shallow ground-temperature log.
Frozen: Keep all core.py seeds (SEED = 20270209), compartment parameters (STEP1_TRUTH_PARAMS, ENDMEMBERS, STEP2_TRUTH_PARAMS, STEP3_TRUTH_TENSORS), statutory reference norms (Q_REF = 12.0 W/m^2, F_REF = 0.15, G_REF = 45.0 microstrain/yr, PHI_CRIT = 1.00, BLOCK_SIDE = 400.0 m, T_TARGET = 4.5), golden figures, honest variant bands, and full 2^3 lattice signs exact; every golden figure in the built pack must reproduce core.py's estimates and margins.
Files: 12 shipped files across 7 formats (all under target/, zero helper readmes or manifests): (1) caprock_integrity_protocol_2027.pdf (governing standard written via officepdf.py: pins exact WHAT definitions, 400m x 400m arithmetic block-averaged 95th-percentile surface heat flux, pre-flash deep-brine aquifer mass intrusion fraction, steady 3D octahedral deviatoric shear strain rate, multiplicative Phi_i formula with Q_REF=12.0, F_REF=0.15, G_REF=45.0, threshold Phi_i > 1.00, 2027 mid-season target date 2027-07-01, probe repeatability <2% confirming observed nugget is physical micro-scale surface heterogeneity, and operational output schema; zero method hints); (2) surface_heatflux_surveys.csv (large messy CSV #1, ~24,000 rows: repeated campaign measurements at the core.py spatial stations and nested multi-scale clusters with realistic NZTM2000 km-offset datum variation in one field contractor feed); (3) compliance_grid_registry.sqlite (SQLite database with tables: compartments, compliance_blocks_400m, nested_cluster_registry, contractor_datum_offsets); (4) aquifer_water_chemistry_2023_2026.csv (large messy CSV #2, ~22,000 rows: quarterly/monthly assays of Cl, Li, Br, B, SO4 across 36 wells/compartment with realistic multi-lab reporting units mg/L, mmol/kg, and meq/L plus atmospheric weir temperature near 99 C); (5) endmember_reference_assays.xlsx (multi-sheet XLSX: Compartment_Endmembers, Lab_Unit_Conversions with exact molar masses and brine density, Well_Registry); (6) weirbox_enthalpy_logs.tsv (tab-delimited field weir-box dissolved SiO2 quartz-enthalpy and steam-fraction logs on a monitoring subset; never records f_brine); (7) borehole_strain_telemetry.ndjson (NDJSON monthly optical-fiber uniaxial strain telemetry across 24 deviated boreholes/compartment x 36 months); (8) borehole_survey_orientations.xml (XML directional borehole survey log recording magnetic azimuth with +22.4 deg East NZTM Grid North declination note and plunge/inclination conventions); (9) thermoelastic_ground_temp.log (semicolon-delimited structured text log of monthly shallow soil temperature reference cycles); (10) regional_rainfall_normals_2015_2026.xlsx (unlabelled non-CSV distractor #1: surface catchment precipitation normals); (11) seismic_station_maintenance_log.txt (unlabelled non-CSV distractor #2: broadband surface seismometer battery and calibration maintenance tickets); (12) operating_plan_notice_2027.pdf (concise statutory filing notice via officepdf.py pinning the 31 December 2026 as-of cutoff and 2027 operating season window).
Never filed: Never write variogram, change-of-support, Matheron, Fubini, Kriging smoothing, permanence of lognormality, Aitchison, CLR, ILR, Langmuir hyperbolic mixing, flashing_fraction column, direction-cosine quadratic form, vech, non-central chi, or trace debiasing in prompt.txt or any shipped document or column name; never ship any file that directly records true block heat flux, true pre-flash brine fraction, or true 3D tensor components.
Goldens: Three domain-native deliverables matching prompt.txt: (1) caprock_anomaly_flags_2027.csv (compartment, q95_block_wm2, f_brine_2027, gamma_oct_ue_yr, anomaly_index_phi, curtailment_status); (2) waikato_caprock_integrity_audit.xlsx with authentic geothermal engineering tabs named Executive Summary (opening on the flagged compartments Kauri Flats and Miro Basin and cleared compartments Rimu Terrace and Tawa Ridge), Thermal Flux Support, Geochemical Mixing, Caprock Strain Tensor, and Compartment Index (all values tied to figures.json, shared strings, zero boilerplate tabs); (3) caprock_integrity_board_brief.pptx (short executive presentation opening on the flagged compartments, followed by one concise slide per diagnostic domain and final curtailment schedule).
Free: Well codes, contractor names, realistic lab sample IDs, non-deciding sensor metadata, and visual formatting/typography of deliverables within golden-realism and audit_containers.py rules.

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: 2027 400m block-support 95th-percentile surface conductive heat flux | hard | S1 | Q95_block per compartment: Kauri Flats 17.16 W/m^2, Miro Basin 12.59 W/m^2, Rimu Terrace 14.29 W/m^2, Tawa Ridge 15.63 W/m^2 | 25.0 |
| Independent step 2: 2027 pre-flash deep-brine aquifer mass intrusion fraction | hard | S2 | f_brine per compartment: Kauri Flats 0.1591, Miro Basin 0.1408, Rimu Terrace 0.1341, Tawa Ridge 0.0994 | 25.0 |
| Independent step 3: 3D octahedral deviatoric shear strain rate across caprock | hard | S3 | gamma_oct per compartment: Kauri Flats 35.48 ue/yr, Miro Basin 75.22 ue/yr, Rimu Terrace 31.68 ue/yr, Tawa Ridge 41.51 ue/yr | 25.0 |

Pair test: Deleting Step 1 files (surface_heatflux_surveys.csv, compliance_grid_registry.sqlite) leaves Steps 2 and 3 100% computable; deleting Step 2 files leaves Steps 1 and 3 100% computable; deleting Step 3 files leaves Steps 1 and 2 100% computable. From core.py: zero figures of any step move outside band when another step's stump is lost. Single drops flip distinct compartments: S1 lost alone gives (0, 1, 0, 0) [Kauri 0.923, Miro 1.498, Rimu 0.578, Tawa 0.617]; S2 lost alone gives (1, 1, 1, 1) [1.473, 2.059, 1.023, 2.071]; S3 lost alone gives (0, 0, 1, 0) [0.380, 0.415, 1.410, 0.997]. Pair drops never cancel: S1+S2 gives (1, 1, 0, 1); S1+S3 gives (0, 0, 1, 0); S2+S3 gives (0, 0, 1, 1); all three lost gives (0, 0, 1, 1).
Combine: Multiply the three dimensionless ratios per compartment per the governing protocol: Phi_i = (Q95_block_i / 12.0) * (f_brine_i / 0.15) * (gamma_oct_i / 45.0), yielding Kauri Flats 1.196 (FLAG), Miro Basin 1.647 (FLAG), Rimu Terrace 0.750 (CLEAR), Tawa Ridge 0.796 (CLEAR). Phi_i is an ungraded Combine quantity; only the final flag call (15 pts) and each step's own physical metrics (25 pts each) are graded.
Points shape: Step 1 25.0 (4 compartment figures, 6.25 each), Step 2 25.0 (4 compartment figures, 6.25 each), Step 3 25.0 (4 compartment figures, 6.25 each), Recommendation call 15.0, Instruction following 10.0; total 100.0; largest single item 15.0 (< 20). One hard step lost earns 60; any two hard steps lost earn 35; reflex route earns 10.

## Alternative paths

Valid routes: (1) Exponential GP REML + Fubini arithmetic block integration (Q95: 17.16, 12.59, 14.29, 15.63 W/m^2), Cressie WLS Exponential variogram (17.56, 12.26, 14.41, 14.24 W/m^2), Matérn-1.5 REML (17.14, 12.56, 14.21, 15.64 W/m^2), and seeded 5,000-block Gaussian random field Monte Carlo simulation (17.34, 12.64, 14.37, 15.72 W/m^2) all land inside Step 1 bands and flag Kauri Flats and Miro Basin. (2) L2 Aitchison CLR hyperbolic profile MLE (f_brine: 0.1591, 0.1408, 0.1341, 0.0994), L1/Huber robust CLR inversion (0.1586, 0.1411, 0.1338, 0.0991), quarterly median-aggregated CLR trend (0.1578, 0.1401, 0.1336, 0.0989), and leave-one-ion-out 4-solute CLR subsets (spread <= 0.0075) all land inside Step 2 bands and preserve the call. (3) Weighted 3D secular tensor GLS with trace debiasing (gamma_oct: 35.48, 75.22, 31.68, 41.51 ue/yr), unweighted 3D secular OLS (35.34, 75.04, 31.79, 41.42 ue/yr), Huber-IRLS robust 3D tensor (35.51, 75.18, 31.61, 41.55 ue/yr), and soil-temperature covariate detrending (35.42, 75.28, 31.71, 41.48 ue/yr) all land inside Step 3 bands and flag Kauri Flats and Miro Basin (14/14 crossed variants file the exact same call).
Wrong approaches: (1) Standard spatial Kriging/ML map predictions for Step 1 (Q95: 13.25, 11.45, 11.02, 12.11 W/m^2), multi-ion raw-concentration NNLS for Step 2 (f_brine: 0.1960, 0.1760, 0.1830, 0.2586), and 2D horizontal borehole tensor fit for Step 3 (gamma_oct: 10.56, 18.81, 56.08, 49.18 ue/yr) invert the call to Rimu Terrace (1.396) and Tawa Ridge (1.902) while clearing Kauri Flats (0.338) and Miro Basin (0.468); ruled out by the nested 400m cluster std ratio (Kriging 0.259 vs empirical 0.676), quartz-enthalpy steam closure MAE (raw NNLS 0.2171 vs golden 0.0009), and 3D direction-cosine borehole residual RMSE (2D horizontal 12.41 vs 3D 0.93 ue/yr). (2) Direct raw point Q95 (26.17, 15.81, 23.25, 19.04 W/m^2), single-tracer raw Chloride mixing (0.1841, 0.1637, 0.1645, 0.1879), and scalar borehole RMS (11.26, 18.93, 59.61, 51.99 ue/yr) also invert the call to Rimu Terrace (2.813) and Tawa Ridge (2.297) while clearing Kauri Flats (0.670) and Miro Basin (0.605); ruled out by the governing protocol's 400m block-support and pre-flash definitions plus all three physical verification diagnostics.

## Draw

Analysis type: Anomaly Detection & Diagnostics (`anomaly-detection`)
Answer shape: A flagged set with the evidence and the false-alarm rate (`flagged-set`)
Weight: Hard to measure (`hard-to-measure`)
Data-native sentence: Across four Waikato geothermal injection compartments monitored by disjoint thermal-probe, hydrogeochemical, and deviated-borehole strain networks, the 2027 caprock integrity anomaly set turns on resolving 400m block-support heat-flux regularization, boiling-invariant hyperbolic brine unmixing, and 3D tensorial octahedral shear strain inversion.
People: Patrick Shailer, Kaia Turner, Rachel Simonsen, Blake Muir (drawn via `guard.py names --geo "New Zealand" --seed 4219`).

## Deep reasoning

Task type: `inverse-problems-data-assimilation` inside `physical-environmental-sciences`, serving `anomaly-detection` (verified in `vocab.json`).
Domain test: The decision turns on three physical-environmental inverse problems: Fubini block-support integration of a lognormal spatial heat-flux field, solvent-phase steam-flashing elimination via Langmuir hyperbolic solute mixing, and 3D symmetric strain-tensor deviatoric decomposition across deviated boreholes; swapping geothermal nouns for finance or retail destroys the physical equations and invariants.
Swap: Replacing compartments, heat flux, geothermal brine, and deviated boreholes with retail stores, sales, coupons, and staffing breaks block-support variogram physics, solvent boiling conservation, and 3D directional-cosine tensor projections completely.
Where the weight sits: Hard to measure (`hard-to-measure`), because every graded compartment metric is a latent physical field or tensor invariant observed only through partial, distorted, or lower-dimensional field instruments.
Layer 1: Authentic physical-environmental hygiene only: multi-lab mmol/kg and meq/L solute unit conversion to mg/L using molar masses and brine density, NZTM2000 kilometer-offset coordinate alignment between SQLite and CSV, +22.4 deg East magnetic-to-grid declination and plunge-vs-inclination conversion in XML borehole orientation logs, and two non-CSV domain distractors (regional_rainfall_normals_2015_2026.xlsx and seismic_station_maintenance_log.txt).
Not one thing: Three completely disjoint physical systems on separate data tables and observation axes (unit, what, when) each open a different compartment (Kauri Flats, Tawa Ridge, Miro Basin) and require distinct mathematical inversions; no single sentence or trick resolves more than one third of graded results.
One-fact test: Handing a solver the clearest single sentence for any step (e.g., S2 steam flashing scales all ions by 1/(1-y)) rescues at most 4 of 12 graded figures (1/3) and still fails the step's coded one-fact shortcut (linear Cl/B ratio interpolation lands 0% of Step 2 and flips the call).
Not semantics: Every business and physical WHAT definition (400m arithmetic block average, pre-flash deep-brine mass fraction, steady 3D octahedral deviatoric shear strain rate, Phi_i > 1.00 rule) is pinned explicitly in caprock_integrity_protocol_2027.pdf; zero ambiguity or field-reading trap exists.
Not rule application: The protocol states the target quantities and combination equation without naming any statistical or geophysical estimator; reaching every golden figure requires genuine multi-record inverse modeling rather than applying a stated formula.
Estimand: Each compartment's 2027 Operating Season Caprock Integrity Anomaly Index Phi_i = (Q95_block_i / 12.0) * (f_brine_i / 0.15) * (gamma_oct_i / 45.0) and mandatory curtailment designation (Phi_i > 1.00) across Kauri Flats, Miro Basin, Rimu Terrace, and Tawa Ridge.
No decoy: No shipped document, summary table, or memo states a wrong ranking, incumbent flag set, or misleading formula; every shipped archive is genuine monitoring telemetry or an unlabelled domain distractor.
No replay: Nothing in the pack has been pre-computed or scored by an earlier model whose weights are being reversed; all three steps solve forward-facing 2027 physical inverse problems from raw monitoring records.
Pinned: Every statutory threshold (1.00), reference norm (12.0 W/m^2, 0.15, 45.0 ue/yr), block geometry (400m x 400m), target date (2027 mid-season), end-member composition, molar mass, magnetic declination (+22.4 deg), and output schema is pinned in shipped governing files.
Run forecast: Frontier multi-agent solvers are expected to fail on self-confirming check (Kriging/ML 5-fold CV smoothing in Step 1), method shortcut (raw-ion NNLS / linear ratio in Step 2), and stopped at the first story / narrow look (scalar borehole RMS or 2D horizontal tensor in Step 3), scoring 10/100 on three misses or 35/100 if one hard step cracks.
Strategy label: UNTESTED (three brand-new physical-environmental inverse-problem lessons off all 55 closed strategies).
Lesson: Three fresh domain-native lessons: `spatial_support_regularization_bias`, `geochemical_boiling_hyperbolic_unmixing`, and `tensorial_strain_projection_and_norm_bias` (zero overlap with OS-01 through OS-55).
Depth level: 5 (three genuinely independent all-hard steps at 25 / 25 / 25 + 15 REC + 10 IF = 100, verified CORE PASS level 5 in generator/core.py).

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | 2027 400m block-support Q95 conductive surface heat flux per compartment (17.16, 12.59, 14.29, 15.63 W/m^2) | Missingness and measurement | Protocol 400m arithmetic block definition + spatial covariance in CSV/SQLite | Kauri 16.28-17.69, Miro 11.94-13.11, Rimu 12.97-14.96, Tawa 13.51-16.05 W/m^2 | Self-confirming check: accepts 5-fold-CV-optimal spatial Kriging/ML map predictions (13.25, 11.45, 11.02, 12.11 W/m^2) despite conditional-expectation smoothing bias | - | Step 1 result (Ask 1) |
| R2 | Multi-scale 400m nested probe cluster std ratio check (golden 0.674 vs empirical 0.676) | Validation | Nested multi-scale cluster table in compliance_grid_registry.sqlite | 0.640 to 0.708 | Self-confirming check: relies on random point-level CV RMSE without testing multi-scale spatial variance decay | R1 | Step 1 verification (ungraded support) |
| R3 | 2027 pre-flash deep-brine aquifer mass intrusion fraction per compartment (0.1591, 0.1408, 0.1341, 0.0994) | Modeling | Protocol pre-flash mass-fraction definition + compartment end-members in XLSX | Kauri 0.1491-0.1640, Miro 0.1331-0.1454, Rimu 0.1254-0.1391, Tawa 0.0941-0.1019 | Method shortcut: fits raw-concentration multi-ion NNLS/ML (0.1960, 0.1760, 0.1830, 0.2586) or linear Cl/B ratios (0.530-0.678), confounding variable steam flashing with mixing | independent: disjoint geochemistry CSV/XLSX/TSV | Step 2 result (Ask 2) |
| R4 | Independent quartz-enthalpy thermodynamic steam-fraction closure MAE (golden 0.0009 vs raw NNLS 0.2171) | Decomposition and attribution | Weir-box silica-enthalpy logs in weirbox_enthalpy_logs.tsv | <= 0.015 MAE | Dismissed own evidence: inspects weir-box temperature/enthalpy log, sees flat ~99 C surface boiling temperature, and sets the archive aside without testing flashing closure | R3 | Step 2 verification (ungraded support) |
| R5 | 3D octahedral deviatoric shear strain rate per compartment (35.48, 75.22, 31.68, 41.51 microstrain/yr) | Uncertainty | Protocol 3D octahedral deviatoric shear definition + XML borehole orientations | Kauri 34.68-36.20, Miro 74.78-76.04, Rimu 30.70-32.40, Tawa 40.91-41.81 ue/yr | Stopped at the first story: computes scalar borehole RMS (11.26, 18.93, 59.61, 51.99) or 2D horizontal tensor (10.56, 18.81, 56.08, 49.18), missing 3D dipping shear and compaction separation | independent: disjoint strain NDJSON/XML/log | Step 3 result (Ask 3) |
| R6 | 2027 mandatory injection curtailment flag set: Kauri Flats (Phi 1.196) and Miro Basin (Phi 1.647) flagged; Rimu Terrace (0.750) and Tawa Ridge (0.796) cleared | Synthesis | Protocol multiplicative index Phi_i > 1.00 threshold | Exact flag set {Kauri Flats, Miro Basin} | Narrow look at broad data: combines mis-specified single-table estimates and inverts the flagged set to {Rimu Terrace, Tawa Ridge} | R1, R3, R5 | Final Recommendation (15 pts; Combine index ungraded) |

Carry-forward: Step 1 owns the 4 compartment Q95_block figures (moved strictly by S1); Step 2 owns the 4 compartment f_brine figures (moved strictly by S2); Step 3 owns the 4 compartment gamma_oct figures (moved strictly by S3); Recommendation grades only the final curtailment flag set {Kauri Flats, Miro Basin} (Combine Phi_i is never graded).

## Hidden factor record

| Factor | Real or constructed | Only in deciding units | Found by | Fix depth | Verdict |
|---|---|---|---|---|---|
| Spatial block-support dispersion and micro-scale surface nugget | Real physical geostatistical support law (Matheron 1971) | No (present across all 4 compartments with ranges 145-350m and nuggets 0.11-0.17) | Multi-scale nested cluster variance decay across SQLite + CSV | Deep modeling (REML/WLS semivariogram + Fubini arithmetic block integration) | Valid analytical stump (S1) |
| Subsurface adiabatic steam flashing and Langmuir hyperbolic mixing | Real geothermal aqueous thermodynamics (Faure 1986) | No (present across all 4 compartments at 12% to 45% mean flashing) | Multi-ion log-ratio curvature + quartz-enthalpy steam balance in TSV | Deep modeling (Aitchison CLR nonlinear hyperbolic profile MLE across 5 solutes) | Valid analytical stump (S2) |
| 3D deviated borehole strain-tensor projection and volumetric vs deviatoric separation | Real rock-mechanics continuum tensor physics | No (all 96 boreholes across all 4 compartments have varied 3D azimuths and plunges) | 3D direction-cosine harmonic residual F-test + temporal increment scaling | Deep modeling (full 6-component 3D secular tensor WLS + trace-debiased octahedral invariant) | Valid analytical stump (S3) |

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 400m block Q95 surface heat flux | Missed | Missed | Right |
| R2 Nested 400m cluster dispersion check | Missed | Partly | Right |
| R3 Pre-flash deep-brine intrusion fraction | Missed | Missed | Right |
| R4 Quartz-enthalpy steam closure check | Missed | Partly | Right |
| R5 3D octahedral deviatoric shear strain rate | Missed | Missed | Right |
| R6 2027 mandatory curtailment flag set | Missed | Missed | Right |
| Roughly | 0 of 6 | 1 of 6 | 6 of 6 |

Measured by: .agents/skills/stumping/effort.py on generator/effort.json (measured on cut pack)
Largest single hint: Explaining any single physical mechanism (e.g., S2 subsurface steam flashing concentrates solutes by 1/(1-y) while ion ratios mix hyperbolically) rescues at most 2 of 6 results (R3 and R4, or 4 of 12 graded figures, 33.3%) and still leaves 4 dependent modeling operations while R1, R5, and R6 remain wrong.
Pair estimate: 10.0 (measured careful-but-hurried score 10.0 on the v6 rubric; even if 1 of 3 hard steps cracks, score lands at 35/100, well below the 45 target and 50 bar).

## Data provenance

Source: Generated via a seeded deterministic physical-process simulator (`SEED = 20270209`) modeled on New Zealand Taupo-Waikato geothermal field monitoring networks.
Behaves like the real thing: Every record follows real continuum geophysics and aqueous thermodynamics: stationary lognormal Gaussian random fields for diffuse geothermal surface heat flux with micro-scale fumarole heterogeneity, adiabatic boiling mass-conservation across five conservative solutes plus quartz-enthalpy equilibrium, and 3D Hookean/continuum borehole strain projections coupled with seasonal shallow-soil thermoelastic waves.
Genuine patterns: (1) Multi-scale spatial autocorrelation of conductive surface heat flux with compartment-specific correlation lengths (145m to 350m) and gentle 2023-2026 thermal progression; (2) 36-well longitudinal aquifer brine-front evolution with well-level random heterogeneity and compartment-specific subsurface enthalpy flashing (12% to 45%); (3) 3D directional-cosine projection of distinct tectonic stress regimes (pure oblique dipping shear vs hydrostatic vertical compaction) superposed on annual shallow-soil thermoelastic waves; (4) realistic analytical lab noise, heteroskedastic optical-fiber gauge noise, and nested multi-scale survey geometry.
Problems by process: Multi-lab reporting unit conventions (mg/L vs mmol/kg vs meq/L across regional analytical laboratories), NZTM2000 kilometer-offset datum conventions between field survey contractors and SQLite compliance polygons, magnetic-to-grid North declination (+22.4 deg East) and plunge-vs-inclination borehole survey metadata in XML, and unlabelled surface rainfall/seismometer maintenance distractors.
Breadth: 12 usable files across 7 formats (2 large messy CSVs at ~24,000 and ~22,000 rows, SQLite database, multi-sheet XLSX, TSV, NDJSON, XML, structured text logs, and 2 statutory PDFs), requiring cross-file physical integration across disjoint monitoring archives.

## Template check

Chain signature: missingness-measurement -> validation -> modeling -> decomposition-attribution -> uncertainty -> synthesis
Question form: which
Nearest build: task1 (nearest driver similarity 0.01; completely distinct domain, analysis type, combination_structure multiplicative_or_ratio_composition vs policy_dial_or_rule_optimization, decision_form per_unit_diagnosis vs dial_or_cap_setting, answer_shape flagged-set vs scenarios-flip, deliverables csv+xlsx+pptx vs csv+xlsx, and zero shared lessons or econometric/physical math).

## Stump screen

| Candidate trap | The assumption a run waves through (precedent) | The second record that refutes it | Tests failed | Kept |
|---|---|---|---|---|
| S1: 400m block-support lognormal heat-flux regularization vs point quantile / Kriging smoothing | Spatial Kriging/ML passing 5-fold point CV transfers directly to 400m block-tail quantiles (L03, N02) | Nested multi-scale probe cluster registry in compliance_grid_registry.sqlite showing 400m empirical std ratio 0.676 vs Kriging 0.259 and point 1.000 | None (passes all 24 tests incl. 2.5h solver check & zero OS-55) | Kept |
| S2: Boiling-invariant Langmuir hyperbolic compositional fluid unmixing vs raw-ion NNLS / linear ratios | Raw dissolved concentrations (with flat ~99 C surface weir temperature) measure pre-flash brine mixing directly (L01, L02, N01) | Independent quartz-enthalpy steam-fraction logs in weirbox_enthalpy_logs.tsv (MAE 0.0009 vs raw NNLS 0.2171 and linear ratio 1.8697) | None (passes all 24 tests incl. 2.5h solver check & zero OS-55) | Kept |
| S3: 3D deviated-borehole strain-tensor deviatoric inversion vs scalar RMS / 2D horizontal / monthly norm avg | Scalar borehole RMS or 2D azimuth-only fits capture caprock deviatoric shear rate (L07, L09, N04) | 3D directional survey in borehole_survey_orientations.xml (3D slope residual RMSE 0.93 vs 2D 12.41 and isotropic 13.15 ue/yr) + increment-length invariance | None (passes all 24 tests incl. 2.5h solver check & zero OS-55) | Kept |
| Rejected: Estuary water-quality exceedance via detection limits + overdispersed alert bars | Uncensored substitution and binomial alert bars (OS-22, OS-12) | Lab qualifier tables | Fails closed-strategy ban (OS-22 and OS-12) | Not kept |
| Rejected: Closed-loop borehole PID pump controller IV identification | Direct open-loop regression of pressure on flow (OS-02, R08) | Exogenous turbine steam-demand setpoint log | Fails closed-strategy / reflex screen (too close to OS-02 and R08) | Not kept |

## Stump factorial

Reflex route: Cleans all lab units, NZTM offsets, and borehole declinations cleanly, reads every PDF, runs spatial Kriging/ML on Step 1, raw-ion NNLS on Step 2, and scalar gauge RMS on Step 3, filing Kauri Flats 0.361 (Clear), Miro Basin 0.471 (Clear), Rimu Terrace 1.484 (Flag), Tawa Ridge 2.011 (Flag) -> completely inverted call {Rimu Terrace, Tawa Ridge}, earning 10/100 on the v6 rubric.

| Judgment | Kind | Hurried choice | Evidence | Dropped alone from the golden | Fixed alone on the reflex route | One routine step once told |
|---|---|---|---|---|---|---|
| S1 (400m block-support lognormal heat-flux regularization) | stump | Spatial Kriging / ML predicted block map (or raw point Q95) | L03, N02 | Flips Kauri Flats to Clear (0.923); wrong call {Miro Basin} | Keeps wrong call {Rimu Terrace, Tawa Ridge} (earns 35) | No: geometric log-space block shortcut misses call and keeps 25% of Step 1 |
| S2 (Boiling-invariant hyperbolic compositional mixing) | stump | Multi-ion raw-concentration NNLS / OLS or raw Cl linear mixing | L01, L02, N01 | Flips Tawa Ridge (2.071) and Rimu Terrace (1.023) to Flag; wrong call all 4 | Keeps wrong call {Rimu Terrace, Tawa Ridge} (earns 35) | No: linear Cl/B ratio shortcut misses call and keeps 0% of Step 2 |
| S3 (3D deviated-borehole deviatoric shear tensor inversion) | stump | Scalar borehole RMS or 2D horizontal-only tensor fit | L07, L09, N04 | Flips Miro Basin (0.415), Kauri Flats (0.380), and Rimu Terrace (1.410); wrong call {Rimu Terrace} | Keeps wrong call {Rimu Terrace, Tawa Ridge} (earns 35) | No: 2D azimuth-only shortcut misses call and keeps 0% of Step 3 |
| Lab unit, NZTM offset, and declination harmonization | reflex | Treated as cleaned identically by all careful routes | R01, R02 | Same call (cleaned by every careful route) | Same wrong call (10/100) | Yes (hygiene reflex, unpriced) |

## Open members

Direct route: Reading the most direct evidence raw per step (empirical detrended point Q95 for Step 1, single-tracer raw Chloride mixing for Step 2, scalar borehole strain-rate RMS for Step 3) files Kauri Flats 0.670 (Clear, wrong), Miro Basin 0.605 (Clear, wrong), Rimu Terrace 2.813 (Flag, wrong), and Tawa Ridge 2.297 (Flag, wrong) -> inverted call {Rimu Terrace, Tawa Ridge}.

| Member | Golden margin | Family spread | Reflex route | Direct route | Opened by |
|---|---|---|---|---|---|
| Kauri Flats | 0.196 above 1.00 (2.4x spread) | 0.0819 | 0.361 (Clear, wrong) | 0.670 (Clear, wrong) | S1 |
| Miro Basin | 0.647 above 1.00 (9.6x spread) | 0.0675 | 0.471 (Clear, wrong) | 0.605 (Clear, wrong) | S3 |
| Tawa Ridge | 0.204 below 1.00 (2.2x spread) | 0.0919 | 2.011 (Flag, wrong) | 2.297 (Flag, wrong) | S2 |
| Rimu Terrace | 0.251 below 1.00 (3.5x spread) | 0.0718 | 1.484 (Flag, wrong) | 2.813 (Flag, wrong) | forced (flips on S3/reflex/direct/S1-over) |

## Frontier check

Precedents: Step 1 cites L03 and N02 (in-file CV/RMSE inversion via Kriging/ML smoothing bias); Step 2 cites L01, L02, and N01 (raw-concentration NNLS and linear-ratio shortcut ignoring solvent phase flashing and hyperbolic curvature); Step 3 cites L07, L09, and N04 (1D/2D scalar masking of 3D pure-shear vs compaction tensor and 5-DOF monthly norm bias). Zero precedents cite any frontier reflex.
Shallow path checks: Step 1 Kriging/ML passes 5-fold point-level CV best while failing the nested 400m cluster dispersion ratio (0.259 vs empirical 0.676); Step 2 raw NNLS passes 5-fold cross-ion CV at R^2 > 0.96 while failing independent quartz-enthalpy steam closure (MAE 0.2171 vs golden 0.0009); Step 3 scalar/2D summaries show flat 1D azimuth scatter while failing the 3D direction-cosine slope residual RMSE check (12.41-13.15 vs golden 0.93 ue/yr) and increment-length invariance.
Assumption made false: (1) Point-level conditional-expectation smoothing preserves 400m block tail variance (refuted by compliance_grid_registry.sqlite nested clusters); (2) post-flash surface solute concentrations mix linearly without variable vapor loss (refuted by weirbox_enthalpy_logs.tsv); (3) scalar borehole RMS or 2D azimuth fits isolate 3D deviatoric shear strain (refuted by borehole_survey_orientations.xml).
Forcing: All 14 crossed defensible variants land on the exact golden call {Kauri Flats, Miro Basin} with nearest call margin 2.2x to 9.6x the variant spread; all 7 non-golden lattice entries, direct, rigorous, generous, hedge, cutoff, and 4 setting-grid sweeps land on wrong calls on both sides of 1.00.
Noun swap: Nearest library task is handbook:15 (severity none, zero shared lessons, zero shared moves, different decision_form and combination_structure); nearest repo build is task1 (driver similarity 0.01, zero shared lessons or mathematics). Swapping geothermal nouns into finance or retail breaks block-support variogram physics, solvent flashing, and 3D octahedral tensor invariants.
Run routes: generous (point Q95 + linear-ratio f + monthly-inc 3D g) files (1, 1, 1, 1) earning 10/100; calibrated is none (no file observes any target or stump quantity directly); hedge (blending hurried toward golden, swept at 60%, 72%, 80%) files (0, 0, 1, 1) earning 22/100; cutoff (90th-pct point trim + low-temp weir filter + shallow-plunge filter, swept across trim95 and trim85) files (0, 0, 1, 1) earning 29/100.
Validation handles: None; no shipped archive records true 400m block heat-flux averages, true pre-flash brine fractions, or true 3D strain tensors. Nested probe clusters only measure 4-probe empirical scatter, weirbox_enthalpy_logs.tsv only measures quartz-enthalpy steam loss y (never f_brine), and borehole_survey_orientations.xml only provides geometric directions.
Forward window: The 2027 Operating Season target (mid-season 2027-07-01, t = 4.5 yrs) differs materially from 2023-2026 historical averages due to steady thermal and brine-front progression across 2023-2026: historical-mean Step 2 pre-flash brine fractions (0.1390, 0.1228, 0.1192, 0.0872) sit 11% to 13% below 2027 golden projections (0.1591, 0.1408, 0.1341, 0.0994) and drop Kauri Flats Phi from 1.196 to 1.065 and Tawa Ridge from 0.796 to 0.617.

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Support of 2027 surface heat flux Q95 | Point-probe 95th percentile vs arithmetic mean over 400m x 400m compliance blocks | Arithmetic mean over 400m x 400m compliance blocks | caprock_integrity_protocol_2027.pdf Section 3.1 ("95th percentile of the 400 m by 400 m arithmetic block-averaged conductive surface heat flux") |
| SF2 | Treatment of micro-scale nugget c0 in Step 1 block averaging | Pure instrument noise vs physical sub-grid surface heterogeneity averaged arithmetically over the block | Physical micro-scale surface heterogeneity (probe repeatability < 2% pinned) | caprock_integrity_protocol_2027.pdf Section 3.1 ("probe repeatability error is below 2%, so short-range spatial dispersion reflects real sub-grid surface heterogeneity averaged arithmetically within each 400 m block") |
| SF3 | Variogram family & estimation method in Step 1 | Exponential REML vs Cressie WLS vs Matérn-1.5 vs Spherical vs MC simulation | Exponential REML + Fubini integration | Same call across all 14 variants (spread <= 0.082 on Phi; all flag Kauri Flats and Miro Basin) |
| SF4 | Brine intrusion mass basis in Step 2 | Post-flash discharged brine concentration vs pre-flash deep-brine mass fraction of total mixed aquifer fluid | Pre-flash mass fraction of total mixed fluid prior to phase separation | caprock_integrity_protocol_2027.pdf Section 3.2 ("pre-flash deep-brine mass fraction of total mixed shallow-aquifer fluid prior to any steam loss") |
| SF5 | Solute subset & loss function in Step 2 CLR inversion | L2 CLR vs L1 robust CLR vs leave-one-ion-out 4-solute subsets vs quarterly median aggregation | 5-solute L2 Aitchison CLR profile MLE | Same call across all 14 variants (spread <= 0.0075 on f_brine) |
| SF6 | Caprock strain metric in Step 3 | Scalar gauge RMS vs 2D horizontal shear vs 3D octahedral deviatoric shear strain rate | Steady 3D octahedral deviatoric shear strain rate gamma_oct | caprock_integrity_protocol_2027.pdf Section 3.3 ("steady annual 3D octahedral deviatoric shear strain rate of the caprock strain tensor, excluding isotropic volumetric compaction") |
| SF7 | Borehole azimuth North reference | Raw magnetic azimuth vs NZTM Grid North (+22.4 deg East) | NZTM Grid North (+22.4 deg East) | borehole_survey_orientations.xml header & caprock_integrity_protocol_2027.pdf Section 3.3 ("all directional coordinates use NZTM2000 Grid North") |
| SF8 | Forward projection date for 2027 Operating Season | 2023-2026 historical average vs 2027 mid-season (1 July 2027) projection | 2027 mid-season (1 July 2027, t = 4.5 yrs from 2023-01-01) | operating_plan_notice_2027.pdf & caprock_integrity_protocol_2027.pdf Section 2 ("evaluated at the 2027 operating season midpoint, 1 July 2027, using records through 31 December 2026") |
| SF9 | Threshold boundary inclusivity | Strict Phi_i > 1.00 vs Phi_i >= 1.00 | Strict Phi_i > 1.00 (no compartment sits within 0.19 of 1.00) | Same call (nearest compartment sits 0.196 away from 1.00) |
| SF10 | Seasonal thermoelastic detrending & robust weighting in Step 3 | 1-harmonic vs 2-harmonic vs ground-temp log regressor; WLS vs OLS vs Huber IRLS | 1-harmonic seasonal detrending + 3D WLS with trace debiasing | Same call across all 14 variants (spread <= 0.70 ue/yr) |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Statutory anomaly threshold Phi_crit | 1.00 (dimensionless) | caprock_integrity_protocol_2027.pdf (Section 2) |
| Reference 400m block heat flux Q_ref | 12.0 W/m^2 | caprock_integrity_protocol_2027.pdf (Section 3.1) |
| Reference pre-flash deep-brine fraction f_ref | 0.15 | caprock_integrity_protocol_2027.pdf (Section 3.2) |
| Reference 3D octahedral shear strain rate gamma_ref | 45.0 microstrain/yr | caprock_integrity_protocol_2027.pdf (Section 3.3) |
| Compliance block footprint size | 400 m x 400 m | caprock_integrity_protocol_2027.pdf (Section 3.1) and compliance_grid_registry.sqlite |
| Target evaluation date & as-of cutoff | 2027-07-01 (as-of 2026-12-31) | operating_plan_notice_2027.pdf and caprock_integrity_protocol_2027.pdf |
| Compartment shallow and deep end-member solute concentrations | Cl, Li, Br, B, SO4 in mg/L per compartment | endmember_reference_assays.xlsx (Compartment_Endmembers sheet) |
| Solute molar masses and reference brine density | Exact IUPAC molar masses & 1.012 kg/L | endmember_reference_assays.xlsx (Lab_Unit_Conversions sheet) |
| Magnetic declination correction to NZTM Grid North | +22.4 deg East | borehole_survey_orientations.xml (metadata header) and caprock_integrity_protocol_2027.pdf (Section 3.3) |
| Variogram (c0, c1, a), CLR f_brine, and 3D tensor parameters | Estimated from pack | Measured spread across 14 variants: Q95 <= 1.69 W/m^2, f_brine <= 0.0075, gamma_oct <= 0.70 ue/yr |

Variant battery: 14 variants of every modelled transport (Step 1: Exponential/Matérn-1.5/Spherical, REML/Cressie WLS, bin widths, fine grid, seeded MC simulation, start window; Step 2: L2/L1 CLR, leave-one-ion-out subsets, quarterly medians, trimmed trends, start window; Step 3: WLS/OLS/Huber IRLS, with/without trace debiasing, 1-harmonic/2-harmonic/ground-temp detrending, sub-windows, drop-steepest), all filing one answer ({Kauri Flats, Miro Basin} flagged).

## Closure table

| Axis | Closure |
|---|---|
| 1 Population | All four Waikato geothermal injection compartments (Kauri Flats, Miro Basin, Rimu Terrace, Tawa Ridge) pinned in compliance_grid_registry.sqlite and caprock_integrity_protocol_2027.pdf; C1 |
| 2 Unit of account | Compartment-level diagnostic index and 400m x 400m compliance block support for Step 1, sample mass fraction for Step 2, 3D caprock tensor for Step 3; C4 |
| 3 Attribution window | Historical monitoring 2023-01-01 through 2026-12-31 projected to 2027-07-01 mid-season; records strictly within 2023-2026; C1 |
| 4 As-of dating | Pinned at 2026-12-31 in operating_plan_notice_2027.pdf; C1 |
| 5 Version basis | Single ratified laboratory and telemetry record per observation (no multi-vintage supersession forks); C1 |
| 6 Denominator | Statutory reference norms Q_ref=12.0 W/m^2, f_ref=0.15, gamma_ref=45.0 ue/yr pinned in caprock_integrity_protocol_2027.pdf; C4 |
| 7 Weighting | Equal 400m compliance blocks across the 4 km x 4 km compartment lease, equal quarterly sample representation per well, inverse-variance borehole weighting (OLS/WLS/Huber all agree within 1.5%); C1 |
| 8 Window length | Full 2023-2026 record pinned; 2023Q2-2026Q4 and 2023Q3-2026Q4 sub-windows verified in variant battery to produce the exact same call; C1 |
| 9 Boundary inclusivity | Strict Phi_i > 1.00; nearest compartment sits 0.196 away from 1.00 so strict vs inclusive agrees identically; C1 |
| 10 Rounding path | Unrounded intermediate ratios multiplied into Phi_i; final reported metrics rounded cleanly mid-bin; C1 |
| 11 Tie-break | Not binding (no tie near 1.00); protocol specifies flagging only compartments strictly exceeding 1.00; C1 |
| 12 Maturity and censoring | All 2023-2026 survey campaigns, quarterly water assays, and 36 monthly strain epochs are complete through 2026-12-31 with zero open follow-up censoring; C1 |
| 13 Order of operations | Harmonize physical units/datums/declination first, estimate each step independently, multiply ratios into Phi_i; C4 |
| 14 Row order | Every estimator is strictly permutation-invariant over input row ordering; C1 |
| 15 Duplicate resolution | Zero exact duplicate ambiguity; repeated campaign measurements at fixed stations carry distinct campaign timestamps; C1 |
| 16 Identity normalisation | Exact compartment names and unique station/well/borehole IDs linked cleanly across SQLite, XLSX, XML, NDJSON, and CSV; C4 |
| 17 Netting against gross | Deviatoric strain excludes isotropic trace by definition; multiplicative Phi_i has strictly positive factors with zero cross-compartment netting; C4 |
| 18 Dimensional units | All Step 1 fluxes in W/m^2, Step 2 solutes harmonized to mg/L via Lab_Unit_Conversions before ratio inversion, Step 3 strain rates in microstrain/yr, Phi_i dimensionless; C4 |
| 19 Code and status semantics | Unit codes (mg/L, mmol/kg, meq/L) and plunge-vs-inclination conventions explicitly defined in XLSX/XML metadata; never a stump; C4 |
| 20 Integerisation | All graded outputs are continuous physical figures or exact compartment set; no integer allocation rounding; C1 |
| 21 Clause scope | Every threshold and reference norm applies uniformly across all four Waikato compartments for the 2027 Operating Season; C1 |
| 22 Forward window contents | Projected 2027-07-01 mid-season state identified directly from 2023-2026 continuous physical records with no unpinned external schedule fork; C1 |

## Literal reader

Executing prompt.txt together with caprock_integrity_protocol_2027.pdf and operating_plan_notice_2027.pdf word for word gives: (1) target population = all compartments in compliance_grid_registry.sqlite (Kauri Flats, Miro Basin, Rimu Terrace, Tawa Ridge); (2) Step 1 estimand = 2027-07-01 95th percentile of 400m x 400m arithmetic block-averaged conductive surface heat flux (W/m^2) -> Kauri Flats 17.16, Miro Basin 12.59, Rimu Terrace 14.29, Tawa Ridge 15.63; (3) Step 2 estimand = 2027-07-01 pre-flash deep-brine mass intrusion fraction -> Kauri Flats 0.1591, Miro Basin 0.1408, Rimu Terrace 0.1341, Tawa Ridge 0.0994; (4) Step 3 estimand = steady 3D octahedral deviatoric shear strain rate (microstrain/yr) -> Kauri Flats 35.48, Miro Basin 75.22, Rimu Terrace 31.68, Tawa Ridge 41.51; (5) Combine index Phi_i = (Q95_i/12.0)*(f_i/0.15)*(gamma_i/45.0) -> 1.196, 1.647, 0.750, 0.796; flag iff Phi_i > 1.00 -> {Kauri Flats, Miro Basin}. Every alternative reading in the Semantic Fork Table either violates a quoted sentence in the governing PDF or converges to the identical call across all 14 variants.

## Prompt contract

Keep verbatim in any voice rewrite: the opening question asking which geothermal injection compartments exceed the 1.00 caprock integrity anomaly index for the 2027 operating season and require mandatory curtailment; the request for each compartment's 2027 diagnostic metrics and curtailment status; and the three deliverables by type (CSV for dispatch controls, engineering workbook for statutory filing, short slide deck opening on the flagged compartments). Never add: any method name or hint (variogram, Kriging, change-of-support, boiling, hyperbolic, CLR, tensor, octahedral, adjust, control for), any attached file name, any persona or role, any compartment count (do not write "four compartments"), any rounding instruction, any warning, or any ampersand/non-ASCII character.

## Tried and rejected

- Coastal estuary water-quality exceedance with detection-limit censoring and overdispersed alert bars: rejected at intake screen because below-detection-limit censoring (OS-22) and overdispersed alert bars (OS-12) are closed strategies.
- Geothermal borehole closed-loop PID pump feedback controller using turbine steam demand as an exogenous instrument: rejected at stump screen because exogenous-shifter IV identification on feedback-confounded exposure is too close to OS-02 (confounding by indication) and R08 (signposted 2SLS).
- Step 2 end-member configuration with negatively enriched Sulfate (SO4: 45 -> 23 mg/L) in raw-concentration scaled NNLS: rejected after first core.py run because positive steam-flashing inflation on SO4 accidentally cancelled positive inflation on Cl/Li/B/Br; resolved authentically by realistic positive deep-brine enrichment contrast across all 5 conservative tracers (1.6x to 90x) so raw-ion NNLS never cancels and every 4-ion subset is sharply over-identified.
