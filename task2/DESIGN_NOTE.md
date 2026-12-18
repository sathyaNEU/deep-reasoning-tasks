# task2: 2027 Northern Karst-Corridor Stabilization Rig Assignment

## Stump core

| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| Atlin Basin | top-k | 1.186 | 0.109 | 0.9971 | 1.119 | 0.9971 | S3 |
| Cassiar Shelf | top-k | 1.015 | 0.0641 | 0.7476 | 0.9345 | 0.7476 | forced |
| Kluane Crossing | top-k | 1.525 | 0.072 | 0.1208 | 0 | 0.1208 | S1, S2 |
| Liard Bench | top-k | 1.007 | 0.0335 | 0.1441 | 0.1679 | 0.1441 | forced |
| Nahanni Ridge | top-k | 0.9493 | 0.0395 | 0.2239 | 0.3071 | 0.2239 | forced |

| Run route | Call | Atlin Basin | Cassiar Shelf | Kluane Crossing | Liard Bench | Nahanni Ridge |
|---|---|---|---|---|---|---|
| cutoff | wrong | 0.05433 | 0.08589 | 0.01044 | 0.04291 | 0.04586 |
| generous | wrong | 0.746 | 0.623 | 0 | 0.1119 | 0.2047 |
| hedge | wrong | 0.1465 | 0.07625 | 0.02348 | 0.01803 | 0.02695 |

| Figure | Step | Golden | Band (3% floor) | S1 lost | S2 lost | S3 lost | Reflex route |
|---|---|---|---|---|---|---|---|
| F1_Atli | Step1 | 4.332 | 4.141 to 4.429 | moves | - | - | lost |
| F1_Cass | Step1 | 4.288 | 4.069 to 4.464 | moves | - | - | lost |
| F1_Klua | Step1 | 4.949 | 4.814 to 5.241 | moves | - | - | lost |
| F1_Liar | Step1 | 4.309 | 4.174 to 4.366 | moves | - | - | lost |
| F1_Naha | Step1 | 4.906 | 4.776 to 5.177 | moves | - | - | lost |
| F2_Atli | Step2 | 48.71 | 47.48 to 51.19 | - | moves | - | lost |
| F2_Cass | Step2 | 47.08 | 46.72 to 48.08 | - | moves | - | lost |
| F2_Klua | Step2 | 60.97 | 59.7 to 61.39 | - | moves | - | lost |
| F2_Liar | Step2 | 43.88 | 43.56 to 45.41 | - | moves | - | lost |
| F2_Naha | Step2 | 37.59 | 36.89 to 37.91 | - | moves | - | lost |
| F3_Atli | Step3 | 3.371 | 3.291 to 3.76 | - | - | moves | lost |
| F3_Cass | Step3 | 3.017 | 2.991 to 3.098 | - | - | moves | lost |
| F3_Klua | Step3 | 3.031 | 3.017 to 3.104 | - | - | moves | lost |
| F3_Liar | Step3 | 3.195 | 3.189 to 3.199 | - | - | moves | lost |
| F3_Naha | Step3 | 3.089 | 3.065 to 3.137 | - | - | moves | lost |

| Step | Stumps | Share |
|---|---|---|
| Step1 | S1 | 25.0 |
| Step2 | S2 | 25.0 |
| Step3 | S3 | 25.0 |

| Route | Call | v6 rubric |
|---|---|---|
| golden | right | 100 |
| Step1 lost alone | wrong | 60 |
| Step2 lost alone | wrong | 60 |
| Step3 lost alone | wrong | 60 |
| Step1 and Step2 lost | wrong | 35 |
| Step1 and Step3 lost | wrong | 35 |
| Step2 and Step3 lost | wrong | 35 |
| S1 fixed alone | wrong | 35 |
| S2 fixed alone | wrong | 35 |
| S3 fixed alone | wrong | 35 |
| reflex route (every stump lost) | wrong | 10 |
| rigorous standard route | wrong | 10 |
| cutoff run route | wrong | 10 |
| generous run route | wrong | 10 |
| hedge run route | wrong | 10 |

CORE PASS level 5  task2

Unobserved part: None of the field archives directly records (1) the true 3D volumetric fraction V_c of subsurface dissolution cavities exceeding 4.0 m spherical-equivalent diameter (boreholes only pierce 1D random off-center chords), (2) the true continuous-time 90-day spring melt-season foundation uplift-blowout probability P_u (telemetry polls discretely every 12 hours while physical pore pressure diffuses continuously between polls), or (3) the true noise-free coherent common-mode microseismic swarm array energy E_coh (observed only through finite-sample 120-channel matrices with high aspect ratios p/n up to 1.88).
Instruments:
- Step 1: 1D geotechnical karst borehole cavity-intercept logs (`borehole_karst_intercepts_2021_2026.csv`, ~25,000 rows, 50/50 vertical 0 deg and inclined 40 deg holes) plus independent surface microgravity bulk-porosity surveys (`microgravity_porosity_surveys.xlsx`). Blind spot: Delesse's theorem holds exactly on total void fraction (matching microgravity porosity to chi2 ~ 1.0), lulling analysts into truncating linear intercepts directly at ell > 4.0 m and omitting off-center glancing chords from D > 4.0 m spheres; naive Delesse truncation cuts Kluane Crossing by 59%.
- Step 2: Uniform 12-hour operational piezometer uplift telemetry (`piezometer_uplift_2021_2026.csv`, ~22,200 rows) plus embedded 10-day 5-minute calm commissioning bursts (`piezometer_commissioning_bursts.ndjson`, zero threshold exceedances) and statutory blowout thresholds (`piezometer_blowout_thresholds.json`). Blind spot: discrete 12-hour AR(1), GEV, and POT-GPD models fit 6-year telemetry and calm-burst autocorrelations to chi2 ~ 1.0 while missing 88% of continuous-time inter-tick threshold crossings on fast-diffusivity karst bedrock (Kluane Crossing kappa = 2.55/day).
- Step 3: 120-channel microseismic swarm frame matrices across 28 logged episodes per facility (`microseismic_swarm_frames.sqlite`, ~36,700 frame rows) plus array calibration register (`seismic_array_calibration.json`). Blind spot: 1-factor PCA/PPCA leaves pure i.i.d. Gaussian white-noise residuals while inflating high-c Atlin Basin (c = 1.88) by +125% via BBP eigenvalue repulsion, whereas 5-fold CV-PCA and linear Ledoit-Wolf shrinkage crush high-c Kluane Crossing (c = 0.86) by -45% via BBP eigenvector de-alignment.
Referee: Half-episode subsampling relative drift check on Step 3 covering no target directly (truth 0.0; golden BBP 0.0331; naive PCA direct/rigorous 0.252; out-of-sample CV-PCA 0.207), alongside vertical-vs-inclined borehole chord isotropy (KS p > 0.30) and calm 5-minute burst linear Holder-1/2 variogram scaling on Step 2.
Strongest standard route: Truncated Delesse borehole intercept sum `sum(ell > 4.0)/L` verified against total microgravity porosity on Step 1, exact 12-hour AR(1) Monte Carlo / GEV verified against 5-minute burst autocorrelations on Step 2, and 1-factor PPCA MLE (or 5-fold CV-PCA / Ledoit-Wolf) with white-noise residual checks on Step 3. Lands on Atlin Basin (0.9971) or Cassiar Shelf (0.0859) instead of Kluane Crossing (1.525), scoring 10/100; refuted by exact Cahn-Fullman stereological geometry, calm-burst inter-tick Brownian diffusion excursions, and half-episode spectral subsampling drift.
Said out loud:
- S1: "Borehole linear cavity intercepts are 1D random chords through 3D spherical voids, so truncating intercept lengths at 4.0 m omits off-center glancing chords from larger cavities." Still leaves 4 dependent multi-record steps: harmonize imperial/metric logs and drop DRILL_WASH rows, verify 3D isotropy between vertical and inclined holes plus total-porosity microgravity consistency, estimate linear chord density n_L(4.0) (or invert 2-component chord-kernel MLE), and apply the exact Cahn-Fullman volume deconvolution across all 5 facilities.
- S2: "Foundation uplift pore pressure fluctuates continuously as a rough Ornstein-Uhlenbeck diffusion between 12-hour telemetry polls, causing discrete-poll GEV and AR(1) models to miss inter-tick threshold breaches." Still leaves 4 dependent steps: harmonize psi/kPa and MST/UTC clocks while dropping CAL_TEST spikes, verify Holder-1/2 linear short-lag variogram scaling on the calm 5-minute commissioning bursts, fit exact stationary OU parameters (mu, sigma_stat, kappa) per facility, and solve the continuous-time Kolmogorov backward first-passage PDE (or fine-grid Brownian-bridge SDE) integrated over stationary initial states for 90 days.
- S3: "In high-dimensional 120-channel microseismic swarm frames with aspect ratio p/n near 1 to 2, sample PCA top eigenvalues suffer Marchenko-Pastur BBP inflation while out-of-sample CV suffers eigenvector de-alignment." Still leaves 4 dependent steps: harmonize um/s to mm/s and drop CALIB_PULSE frames, assemble per-episode 120-channel demeaned covariance spectra across 140 episodes, invert exact BBP quadratic / Stieltjes / unbiased Frobenius U-statistic coherent energy per episode, and verify zero half-episode subsampling drift.
Worth: S1 worth 0.708 on Kluane Crossing (9.8x family spread 0.072); S2 worth 1.36 on Kluane Crossing (18.9x spread 0.072); S3 worth 1.42 on Atlin Basin (13.0x spread 0.109). Every graded figure's honest band holds all 19 variants with 3% floor.
Regimes: All 5 facilities span distinct physical regimes across all three subsystems (Kluane Crossing carries near-threshold 4.8 m macro-voids, fast karst hydraulic diffusivity kappa = 2.55/d, and moderate-high swarm aspect ratio c = 0.86; Nahanni Ridge carries wide 7.6 m caverns; Cassiar Shelf carries slow clay-till diffusivity kappa = 0.16/d with lower threshold; Atlin Basin carries short high-noise swarms c = 1.88; Liard Bench carries long low-c swarms c = 0.22), so no uniform scaling transfers across facilities.
Sharp:
- S1: (1) Delesse total void fraction matches microgravity bulk porosity to chi2 ~ 1.0 with smooth chord histograms; (2) requires exact Cahn-Fullman / chord-kernel stereological inversion; (3) total bulk porosity lives in a separate XLSX survey; (4) stereological truncation loss varies from -16% (Nahanni) to -59% (Kluane); (5) owns all 5 Step 1 graded void fractions.
- S2: (1) uniform 12-hour polling across all 5 sites fits AR(1)/GEV to white noise and matches 5-min burst autocorrelations to chi2 ~ 1.0; (2) requires exact continuous-time Kolmogorov backward PDE / Brownian-bridge survival; (3) calm 5-min bursts live in NDJSON and thresholds in JSON; (4) inter-tick understatement varies from -36% (Cassiar) to -88% (Kluane); (5) owns all 5 Step 2 graded blowout probabilities.
- S3: (1) 1-factor PCA/PPCA leaves pure Gaussian white-noise residuals across all 120 channels while CV-PCA looks disciplined; (2) requires random-matrix BBP / Stieltjes / unbiased Frobenius U-statistic spectral debiasing; (3) array calibrations live in JSON and multi-episode frames in SQLite; (4) naive PCA inflates +8% (Liard) to +125% (Atlin) while CV-PCA deflates -12% to -85%; (5) owns all 5 Step 3 graded coherent energies.
Earns: golden 100; Step1/Step2/Step3 lost alone 60/60/60; any two hard steps lost 35/35/35 (under 45); reflex route 10 (under 35); rigorous standard 10; cutoff/generous/hedge run routes 10/10/10.

## Build brief

World: Northern Cordillera Geohazard & Infrastructure Safety Directorate (NCGISD, Canada, currency CAD) oversees five karst-underlain northern corridor facilities (Kluane Crossing, Liard Bench, Nahanni Ridge, Cassiar Shelf, Atlin Basin). Under Statutory Standard NCG-2027-08, the lone 2027 emergency deep-grout stabilization rig is assigned to the single highest-risk facility ranked by R_i = (V_{c,i} / 4.0) * (P_{u,i} / 50.0) * (E_{coh,i} / 3.0).
Frozen: core.py's five facilities, statutory constants (D_crit = 4.0 m, melt season T = 90 days, uniform 12-hour polling, 120-channel arrays, reference scales 4.0%, 50.0%, 3.0 (mm/s)^2), single-rig pick (Kluane Crossing #1), and all three stochastic-geometry / statistical-physics operators (Cahn-Fullman stereology, Kolmogorov backward OU PDE, BBP / Stieltjes / Frobenius-U spectral debiasing).
Files:
1. `ncgisd_karst_corridor_standard_2027.pdf` (governing standard, 2-page PDF via officepdf.py): pins all operational WHAT definitions (5 facilities, single-rig assignment rule, R_i formula and reference scales, D_c = 4.0 m spherical-equivalent cavity basis, 90-day melt-season blowout probability, 120-channel coherent array variance, unit/clock/QA cleaning rules, and exclusion of freight-toll and fuel-delivery administrative files). Strictly silent on HOW (zero cross-instrument chi2 hint).
2. `borehole_karst_intercepts_2021_2026.csv` (primary CSV #1, ~14,550 rows): 1D geotechnical borehole cavity-intercept logs across vertical (0 deg) and inclined (40 deg) boreholes; process-native mess: two facilities log feet (`ft`) requiring `0.3048 m/ft` conversion, three log meters, with ~1.5% `DRILL_WASH` flags to exclude.
3. `microgravity_porosity_surveys.xlsx` (Step 1 companion XLSX): surface microgravity / core-density total bulk karst porosity surveys and borehole collar summary by facility.
4. `piezometer_uplift_2021_2026.csv` (primary CSV #2, ~22,200 rows): uniform 12-hour foundation pore-water uplift pressure telemetry (`00:00` and `12:00 UTC` across all 5 facilities); process-native mess: two facilities report `psi` (`6.894757 kPa/psi`) and `MST/MDT` local timestamps, three report `kPa` and `UTC`, with ~1.3% `CAL_TEST` diagnostic spikes to exclude.
5. `piezometer_commissioning_bursts.ndjson` (Step 2 companion NDJSON): embedded 10-day calm 5-minute high-rate baseline bursts whose 12-hour endpoints match the 6-year CSV identically and contain zero blowout exceedances.
6. `piezometer_blowout_thresholds.json` (Step 2 reference JSON): statutory critical uplift blowout threshold P_crit (kPa), foundation lithology class, and piezometer collar metadata per facility.
7. `microseismic_swarm_frames.sqlite` (Step 3 companion SQLite): 28 logged microseismic swarm episodes per facility across 120 geophone channels (`swarm_episodes` metadata table + `swarm_frames` table with ~37,000 frame rows); process-native mess: two facilities store raw velocity in `um/s` (`0.001 mm/s`), three in `mm/s`, with ~1.2% `CALIB_PULSE` test frames to exclude.
8. `seismic_array_calibration.json` (Step 3 reference JSON): geophone array geometry (120 channels per facility), channel gain/unit metadata, and episode catalog timestamps.
9. `corridor_facility_register.tsv` (reference TSV): facility codes (`NCG-YK-01`..`NCG-BC-05`), coordinates, elevation, corridor chainage, and bedrock formation register.
10. `corridor_freight_tonnage_log_2026.xlsx` (unlabelled distractor #1): 2026 northern corridor commercial freight tonnage and CAD toll receipts (excluded by Standard Section 1).
11. `northern_camps_fuel_deliveries_2026.txt` (unlabelled distractor #2): winter diesel and propane camp supply tanker delivery log (excluded by Standard Section 1).
Never filed: No mention of Cahn-Fullman, Wicksell, stereology, glancing chords, Ornstein-Uhlenbeck, Brownian bridge, Kolmogorov backward PDE, inter-tick overshoot, Marchenko-Pastur, Baik-Ben Arous-Peche, Stieltjes transform, or Frobenius U-statistics in any file or prompt; no file directly reports true V_c, P_u, or E_coh; no data dictionary or readme.
Goldens:
- `corridor_rig_assignment_2027.csv`: 5-row machine-readable dispatch schedule sorted by priority rank carrying facility_code, facility_name, rig_assignment (`ASSIGN_RIG` / `SURVEILLANCE`), V_c_pct, P_u_pct, E_coh_mm2_s2, collapse_risk_index, and governing rig-assignment call on every row.
- `corridor_geohazard_audit_2027.xlsx`: 6-sheet audit workbook opening on Rig Assignment (call in A3, priority chart, ranked summary), followed by Karst Macro-Void Analysis, Foundation Uplift Risk, Microseismic Swarm Energy, Risk Index Synthesis, and Method & Data QA.
Free: Borehole IDs, dates, coordinates, CAD toll schedules, winter fuel tanker entries, visual styling.

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: 3D macro-cavity volume fraction | hard | S1 | Critical 3D macro-cavity volume fraction V_c (D > 4.0 m, %) across all 5 facilities: Kluane Crossing 4.95%, Nahanni Ridge 4.91%, Atlin Basin 4.33%, Liard Bench 4.31%, Cassiar Shelf 4.29% | 25.0 |
| Independent step 2: 90-day melt-season uplift blowout probability | hard | S2 | Continuous-time 90-day uplift blowout probability P_u (%) across all 5 facilities: Kluane Crossing 60.97%, Atlin Basin 48.71%, Cassiar Shelf 47.08%, Liard Bench 43.88%, Nahanni Ridge 37.59% | 25.0 |
| Independent step 3: Coherent microseismic swarm energy | hard | S3 | Coherent common-mode microseismic swarm array energy E_coh ((mm/s)^2) across all 5 facilities: Atlin Basin 3.37, Liard Bench 3.20, Nahanni Ridge 3.09, Kluane Crossing 3.03, Cassiar Shelf 3.02 | 25.0 |

Pair test: Deleting Step 1 files leaves Steps 2 and 3 100% computable; deleting Step 2 files leaves Steps 1 and 3 100% computable; deleting Step 3 files leaves Steps 1 and 2 100% computable. In core.py's figure matrix, S1 moves only F1_* (zero movement on F2_* or F3_*), S2 moves only F2_* (zero movement on F1_* or F3_*), and S3 moves only F3_* (zero movement on F1_* or F2_*). Dropping S1 alone flips #1 away from Kluane Crossing; dropping S2 alone flips #1 to Cassiar Shelf; dropping S3 alone flips #1 to Atlin Basin; dropping any two or all three flips away from Kluane Crossing with zero cancellation.
Combine: Each facility's three independent physical diagnostics (%, %, (mm/s)^2) combine multiplicatively into R_i = (V_{c,i}/4.0) * (P_{u,i}/50.0) * (E_{coh,i}/3.0) to assign the lone 2027 emergency stabilization rig to #1 Kluane Crossing. R_i values are ungraded Combine outputs; only the rig-assignment call (15 pts) and single-step results (75 pts) are graded.
Points shape: Recommendation 15.0 (rig-assignment call only); Step 1 25.0 (two criteria of 12.5); Step 2 25.0 (two criteria of 12.5); Step 3 25.0 (two criteria of 12.5); Instruction following 10.0; largest single item 12.5 (under 20). One hard step lost earns 60; any two hard steps lost earn 35; reflex, rigorous standard, and all run routes earn 10.

## Alternative paths

Valid routes:
- Step 1: Exact Cahn-Fullman inversion using Silverman/Scott/0.8x/1.25x Gaussian KDE, local quadratic density estimation, symmetric 0.20 m histogram density, and 2-component parametric LogNormal or Weibull chord-kernel MLE all land inside band and keep Kluane Crossing #1.
- Step 2: Exact Crank-Nicolson Kolmogorov backward PDE (500- or 850-node grids), matrix-exponential generator survival (`expm`), fine-grid Brownian-bridge SDE Monte Carlo, and exact Gaussian MLE vs OLS vs Yule-Walker vs joint 6-yr+burst OU estimation all land inside band and keep Kluane Crossing #1.
- Step 3: Exact iterative BBP spiked-covariance inversion, Benaych-Georges-Nadakuditi empirical Stieltjes transform, finite-sample unbiased Frobenius second-moment U-statistics, 4-fold all-pairs cross-covariance U-statistics, and trimmed BBP mean all land inside band and keep Kluane Crossing #1.
Wrong approaches:
- Truncated Delesse borehole sum `sum(ell > 4.0)/L` or naive `1/ell^2` cross-section weighting on Step 1: drops Kluane Crossing by 59% to 73% while leaving wide-cavern Nahanni Ridge near truth, flipping #1 away from Kluane Crossing; refuted by 3D spherical chord geometry confirmed by vertical-vs-inclined isotropy.
- Discrete 12-hour polling GEV, POT-GPD, empirical block exceedance, or 12-hour AR(1) Monte Carlo on Step 2: drops fast-diffusivity Kluane Crossing by 88% while elevating slow-till Cassiar Shelf, flipping #1 to Cassiar Shelf; refuted by calm 5-minute commissioning bursts exhibiting continuous Holder-1/2 Brownian excursions between 12-hour polls.
- Standard 1-factor PCA/PPCA MLE (inflates high-c Atlin Basin +125%, flipping #1 to Atlin Basin), 5-fold CV-PCA or Ledoit-Wolf shrinkage (deflates high-c Kluane Crossing -45%, flipping #1 to Liard Bench), or pooled multi-episode PCA on Step 3; all refuted by massive half-episode subsampling drift (21% to 25% vs 3% for BBP).

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | Conformed borehole logs, 12-hour piezometer telemetry, and 120-channel swarm matrices across all 5 facilities | assembly-reconciliation | Standard NCG-2027-08 unit, clock, and QA pins | exact | method shortcut: applies standard single-domain estimators after clean hygiene | - | Reflex (ungraded) |
| R2 | 3D critical macro-cavity volume fraction V_c (D > 4.0 m, %) across all 5 facilities | missingness-measurement | Standard D_c = 4.0 m spherical-equivalent cavity basis + borehole isotropy | >= 3% or 19-variant spread | self-confirming check: verifies Delesse total porosity against microgravity and truncates linear intercepts directly at ell > 4.0 m | R1 | Step 1 result |
| R3 | 90-day continuous-time foundation uplift blowout probability P_u (%) across all 5 facilities | modeling | Standard 90-day melt-season blowout basis + P_crit + Holder-1/2 calm bursts | >= 3% or 19-variant spread | stopped at the first story: fits discrete 12-hour GEV/POT/AR(1) matching calm-burst autocorrelations while missing inter-tick diffusion breaches | R1 | Step 2 result |
| R4 | Mean per-episode coherent microseismic swarm energy E_coh ((mm/s)^2) across all 5 facilities | validation | Standard 120-channel coherent variance above local noise + subsampling invariance | >= 3% or 19-variant spread | narrow look at broad data: takes 1-factor PCA/PPCA (white-noise residuals) or 5-fold CV-PCA without correcting high-dimensional p/n BBP bias | R1 | Step 3 result |
| R5 | 2027 Subsurface Collapse Risk Index ranking and lone stabilization rig assignment | synthesis | Standard NCG-2027-08 R_i formula and single-rig cap | exact #1 facility (Kluane Crossing) | unfinished chain: feeds biased Step 1-3 estimates into R_i and assigns the rig to Atlin Basin or Cassiar Shelf | R2, R3, R4 | Recommendation (15 pts) |

Carry-forward: Step 1 (S1) governs R2 (5 macro-cavity fractions, 2 criteria of 12.5 pts); Step 2 (S2) governs R3 (5 blowout probabilities, 2 criteria of 12.5 pts); Step 3 (S3) governs R4 (5 coherent swarm energies, 2 criteria of 12.5 pts); R5 carries only the 15-pt rig-assignment call (R_i values are ungraded Combine outputs).

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 Conformed primary archives | Missed | Right | Right |
| R2 Cahn-Fullman 3D macro-cavity volume fractions | Missed | Missed | Right |
| R3 Continuous-time OU 90-day blowout probabilities | Missed | Missed | Right |
| R4 BBP-debiased coherent microseismic swarm energies | Missed | Missed | Right |
| R5 Single-rig 2027 stabilization assignment call | Missed | Missed | Right |
| Roughly | 0 of 5 | 1 of 5 | 5 of 5 |

Measured by: .agents/skills/stumping/effort.py on generator/effort.json
Largest single hint: Naming any one geometric or stochastic-physics mechanism leaves four dependent multi-record estimation steps and rescues 0 of 5 results under the obvious one-step fix.
Pair estimate: 10/100 on the v6 rubric for careful-but-hurried (reflex and rigorous standard routes both score 10/100; any 2 of 3 hard steps missed scores 35/100, well below 45).

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Subsurface cavity geometry basis | horizontal flat seams vs isotropic 3D spherical-equivalent cavities | Isotropic 3D spherical-equivalent cavities (D > 4.0 m) | Pinned verbatim in Standard NCG-2027-08 Section 2 and confirmed by identical 0 deg vs 40 deg borehole chord distributions |
| SF2 | Stereological chord-density estimator | Silverman/Scott/scaled Gaussian KDE vs local quadratic vs histogram vs parametric LogNormal/Weibull chord-kernel MLE | Exact Cahn-Fullman with Silverman Gaussian KDE | Same call; all 8 stereological variants agree inside honest band |
| SF3 | Continuous vs discrete blowout probability basis | discrete 12-hour polling snapshots vs continuous physical uplift pressure over 90 days | Continuous physical uplift pressure over 90 days | Pinned verbatim in Standard NCG-2027-08 Section 3 ("at any point during the 90-day spring melt season") and confirmed by calm 5-minute burst rough diffusion excursions |
| SF4 | OU continuous-time estimation and PDE solver | Gaussian MLE vs OLS vs Yule-Walker vs joint 6-yr+burst MLE; Crank-Nicolson PDE vs expm vs Brownian-bridge MC | Exact Gaussian MLE + Crank-Nicolson Kolmogorov backward PDE | Same call; all 6 continuous-time OU variants agree inside honest band |
| SF5 | Multi-episode swarm aggregation | pooled single PCA across episodes vs mean per-episode coherent variance | Mean per-episode coherent variance across 28 logged episodes | Pinned verbatim in Standard NCG-2027-08 Section 4 ("mean per-episode coherent common-mode array variance") |
| SF6 | High-dimensional spectral debiasing estimator | iterative BBP vs empirical Stieltjes vs unbiased Frobenius U-statistic vs 4-fold cross-covariance vs trimmed BBP | Iterative BBP spiked-covariance inversion | Same call; all 5 spectral debiasing variants agree inside honest band |
| SF7 | Non-geohazard administrative files | include vs exclude commercial freight tolls and winter camp fuel log | Excluded | Pinned verbatim in Standard NCG-2027-08 Section 1 |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Collapse Risk Index reference scales & unit exponents | V_c0 = 4.0%, P_u0 = 50.0%, E_coh0 = 3.0 (mm/s)^2 (product, unit exponents) | ncgisd_karst_corridor_standard_2027.pdf (Section 5) |
| Emergency stabilization rig cap | Strictly 1 facility (highest R_i) | ncgisd_karst_corridor_standard_2027.pdf (Section 1 & 5) |
| Critical cavity diameter & unit conversions | D_c = 4.0 m (spherical-equivalent); 1 ft = 0.3048 m; DRILL_WASH excluded | ncgisd_karst_corridor_standard_2027.pdf (Section 2) |
| Melt-season horizon & piezometer conversions | T = 90 days; 1 psi = 6.894757 kPa; MST/MDT to UTC; CAL_TEST excluded | ncgisd_karst_corridor_standard_2027.pdf (Section 3) & piezometer_blowout_thresholds.json |
| Microseismic array scope & conversions | 120 channels per facility; 28 episodes; 1 um/s = 0.001 mm/s; CALIB_PULSE excluded | ncgisd_karst_corridor_standard_2027.pdf (Section 4) & seismic_array_calibration.json |
| Step 1-3 structural estimator conventions | 19-variant spread <= 0.109 on R_i across all 5 facilities (margin +0.339 > 3.1x spread) | Measured variant spread across 19 defensible models in generator/core.py |

Variant battery: 19 variants crossing stereological estimators (Silverman, Scott, 0.8x/1.25x KDE, local quadratic, 0.20 m histogram, 2-component LogNormal and Weibull chord-kernel MLE), continuous OU estimators and solvers (500- and 850-node Crank-Nicolson PDE, OLS, Yule-Walker, joint 6-yr+burst MLE, matrix exponential `expm`, fine-grid Brownian-bridge MC), and random-matrix spectral debiasers (BBP quadratic, Benaych-Georges-Nadakuditi Stieltjes, finite-sample unbiased Frobenius U-statistic, 4-fold all-pairs cross-covariance, trimmed BBP), all filing one answer: Kluane Crossing (#1).

## Tried and rejected

- Architecture 1 (Waikato geothermal, NZ): retired after Platform Run 1 (33 min) cracked Steps 2 and 3 via R16 per-sample steam_fraction join and R15 linear 6-component strain tensor OLS.
- Architecture 2 (Skjoldafjord hypoxia, Norway): retired after Platform Run 1 (399 resources) cracked Steps 1 and 2 via R20 tide-gauge FFT harmonic OLS and R21 linear S/T/TA box exchange, while missing Step 3 (+65%, bioturbation) without flipping the one-sided Q3-Q4 threshold.
- Architecture 3 (Pampa Austral CO2 storage, Chile): retired after Platform Run 1 (58 min, 220 resources) landed golden Tier 2 Hold despite -18.8% Step 1 and -9.7% Step 2 misses because a wide middle Amber/Tier-2 bucket absorbed errors and R22-R24 fired.
- Architecture 4 (Swiss Alpine embankment dams, Switzerland): retired after Platform Run 1 scored 100/100 (15/15 figures in band, exact Top-2 deployed pair) because delegated multi-agent subagents with live `pip install empymod` used low-noise (~2%) textbook 1D PDE/Hankel residual alarms (`20x-17,000x` above white noise) as an iterative reverse-engineering oracle (R28-R30).
- Arch 5 Candidate B (Diggle-Menezes-Su geostatistical preferential sampling): rejected on paper as too close to closed OS-55 strategy #8 (MNAR) and retired `state_dependent_observation_intensity`.
- Arch 5 Candidate C (Ogata ETAS/Hawkes self-exciting microseismic declustering): rejected on paper because asking for spontaneous background rate telegraphs declustering and single-stream 1D Hawkes MLE sits below the R06 crack line.

## Draw

Analysis type: anomaly-detection
Answer shape: composite-score
Weight: measurement
Data-native sentence: Assigning the lone 2027 emergency deep-grout stabilization rig to Kluane Crossing requires inverting 1D borehole chord stereology for 3D macro-cavity volume, continuous-time Ornstein-Uhlenbeck first-passage blowout risk, and high-dimensional Baik-Ben Arous-Peche spiked-covariance swarm energy across five karst-corridor facilities.
People: Edward Richard, Susan Cameron, Andrew Ramirez, Deanna Brown

## Deep reasoning

Task type: environmental-monitoring-exceedance
Domain test: Only coupled stochastic geometry (Cahn-Fullman 1D-chord-to-3D-cavity volume deconvolution), continuous-time hydrogeological diffusion first-passage PDEs (Kolmogorov backward survival for rough foundation pore pressure), and high-dimensional random-matrix microseismic array debiasing (BBP/Stieltjes/Frobenius-U inversion) break the three zero-alarm super-confirmation illusions; swapping northern karst geohazard monitoring nouns for retail or finance breaks Delesse's stereological theorem, Holder-1/2 piezometric diffusion, and 120-channel seismic wavefront covariance.
Swap: Replacing karst dissolution cavities, foundation uplift piezometers, and 120-channel geophone swarm arrays with financial or retail nouns destroys the spherical chord kernel, continuous pore-pressure blowout PDE, and spiked sensor-array covariance physics.
One-fact test: Naming any single hidden mathematical bias leaves the obvious one-step shortcut (`1/ell^2` cross-section weighting, 6-hour discrete simulation, or 5-fold CV-PCA) missing both the rig-assignment call and 100% of its step's graded figures, with 4 multi-record steps still required.
