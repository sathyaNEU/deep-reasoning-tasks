# task2: 2027 Alpine Embankment Dam Stabilization Crew Allocation

## Stump core

| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| Aversjoch | top-k | 1.461 | 0.0202 | 2.236 | 2.205 | 2.179 | forced |
| Binnental | top-k | 1.314 | 0.0311 | 1.85 | 1.787 | 1.753 | S3 |
| Dischmawand | top-k | 0.8726 | 0.104 | 1.556 | 1.513 | 1.547 | forced |
| Gomsgrat | top-k | 1.593 | 0.0436 | 0.7897 | 0.7576 | 0.61 | S2 |
| Turtmannalp | top-k | 1.629 | 0.0639 | 0.8238 | 0.7685 | 0.7071 | S1 |

| Run route | Call | Aversjoch | Binnental | Dischmawand | Gomsgrat | Turtmannalp |
|---|---|---|---|---|---|---|
| cutoff | wrong | 1.482 | 1.217 | 1.396 | 0.4803 | 0.4645 |
| generous | wrong | 3.751 | 3.061 | 2.656 | 1.001 | 1.13 |
| hedge | wrong | 1.917 | 1.478 | 1.24 | 0.9166 | 0.7414 |

| Figure | Step | Golden | Band (3% floor) | S1 lost | S2 lost | S3 lost | Reflex route |
|---|---|---|---|---|---|---|---|
| F1_Aver | Step1 | 505.9 | 503.7 to 513.7 | moves | - | - | lost |
| F1_Binn | Step1 | 306.6 | 288.5 to 335.7 | moves | - | - | lost |
| F1_Disc | Step1 | 194 | 186.6 to 206.2 | moves | - | - | lost |
| F1_Goms | Step1 | 212.5 | 197.9 to 235.9 | moves | - | - | lost |
| F1_Turt | Step1 | 254.5 | 228.8 to 295.1 | moves | - | - | lost |
| F2_Aver | Step2 | 168 | 165.8 to 176.5 | - | moves | - | lost |
| F2_Binn | Step2 | 177.6 | 176.7 to 182.2 | - | moves | - | lost |
| F2_Disc | Step2 | 105.7 | 65.43 to 113.8 | - | moves | - | lost |
| F2_Goms | Step2 | 247.5 | 238.6 to 249.3 | - | moves | - | lost |
| F2_Turt | Step2 | 196.6 | 187.9 to 198.4 | - | moves | - | lost |
| F3_Aver | Step3 | 1121 | 1120 to 1122 | - | - | moves | lost |
| F3_Binn | Step3 | 1323 | 1322 to 1326 | - | - | moves | lost |
| F3_Disc | Step3 | 1055 | 1052 to 1057 | - | - | moves | lost |
| F3_Goms | Step3 | 2616 | 2605 to 2627 | - | - | moves | lost |
| F3_Turt | Step3 | 2991 | 2967 to 3044 | - | - | moves | lost |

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

Unobserved part: None of the monitoring archives directly records (1) true depth-integrated 2027 suspended-sediment load from z_a = 0.02 H to H across coarse near-bed sand classes, (2) true pressurized headrace tunnel leak discharge Q_{L,2027} at full supply level separated from rough-wall Vardy-Brown unsteady friction and standing-wave pressure-node attenuation, or (3) true embedded embankment core electrical resistivity rho_2 decoupled from core thickness h_2 under Dar Zarrouk transverse-resistance equivalence.
Instruments:
- Step 1: 6-hourly fixed-height intake turbidity/discharge logs at z_ref = 0.68 H (intake_turbidity_and_discharge_2021_2026.csv) plus ADCP velocity profiles and paired 10-bin sieve grabs at 0.75 H and 0.32 H (river_adcp_and_sieve_transects.sqlite). Blind spot: fixed-height gauges miss exponential near-bed coarse-sand enrichment; raw rating curves file Turtmannalp at 102.0 vs 254.5 kt/yr and Aversjoch at 436.7 vs 505.9 kt/yr.
- Step 2: 2 Hz slow-closure SCADA pressure transients (headrace_scada_transients_2021_2026.csv) plus 10 Hz fast-impulse commissioning pressure waveforms (powerhouse_fast_impulse_waveforms.ndjson) and tunnel hydraulic specs (headrace_tunnel_specs.json). Blind spot: routine slow closures excite only n=1 where upstream leaks at xi_L = 0.215-0.270 lose 83-88% visibility while rough rock walls inflate Dischmawand; raw n=1 steady subtraction files Dischmawand at 500.8 vs 105.7 L/s and Gomsgrat at 116.1 vs 247.5 L/s.
- Step 3: Crest Schlumberger DC vertical electrical soundings (crest_dc_ves_soundings_2021_2026.csv) plus multi-frequency HCP inductive loop soundings at 15 m and 25 m coil spacings (crest_fem_induction_soundings.ndjson) and array specs (crest_geophysical_arrays.xlsx). Blind spot: DC VES obeys Dar Zarrouk equivalence T2 = h2 * rho2 and FEM alone is insensitive to high resistivity; nominal 10 m DC inversion files Turtmannalp at 1025 vs 2991 Ohm.m and Binnental at 2923 vs 1323 Ohm.m.
Referee: Cross-archive physical falsification checks covering no target directly: (a) mean reduced chi-squared of multi-frequency HCP inductive FEM Z/Z0 predicted from the embankment resistivity model (truth 1.00; golden 1.046, off by 0.0461; direct/reflex 586, off by 585; rigorous Occam 300, off by 299); (b) Step 1 coarse-sand (>= 320 um) 0.32 H / 0.75 H enrichment ratio (obs 7.12-11.86 vs golden 6.98-11.56, whereas bulk 1-class Rouse predicts 1.15-1.45); (c) Step 2 multi-harmonic odd-mode standing-wave complex impedance closure (golden chi2_red ~ 1.0 vs monotonic unsteady friction chi2_red > 45 on Turtmannalp and Gomsgrat).
Strongest standard route: Bulk 1-class Rouse exponent fitted to total concentration C_tot(0.32 H)/C_tot(0.75 H) on Step 1 (Turtmannalp 124.4 vs 254.5 kt/yr; Aversjoch 454.8 vs 505.9 kt/yr), smooth-pipe Vardy-Brown unsteady friction subtracted from n=1 damping on Step 2 (Gomsgrat 55.7 vs 247.5 L/s; Dischmawand 563.0 vs 105.7 L/s), and Occam/nominal 3-layer DC-VES inversion on Step 3 (Turtmannalp 1025-1279 vs 2991 Ohm.m; Binnental 1334-2923 vs 1323 Ohm.m). Lands on Aversjoch (2.179) and Binnental (1.753) instead of Turtmannalp (1.629) and Gomsgrat (1.593), scoring 10/100; refuted by coarse-bin sieve ratios, multi-harmonic complex transfer-function residuals, and FEM Z/Z0 chi-squared > 299.
Said out loud:
- S1: "Mid-depth suspended-sediment turbidity understates near-bed coarse quartz sand transport according to grain-size-specific Rouse stratification." Still leaves 4 dependent multi-record steps: fit rating curves on cleaned 6-hourly logs, invert ADCP log-law u_* and z_0, regress 10-bin sieve vertical ratios to pin beta_s, and integrate class-by-class Rouse-Einstein flux over 365 days of the 2027 design hydrograph.
- S2: "Upstream headrace tunnel leaks sit near a fundamental-mode standing-wave pressure node while unsteady wall friction inflates rough-tunnel damping." Still leaves 4 dependent steps: convert 10 Hz commissioning waveforms to complex transfer functions Z(omega), construct the exact 1D Transfer Matrix with Vardy-Brown skin-effect friction and point orifice admittance, run multi-start nonlinear inversion for (gamma_u, xi_L, K_L) across odd harmonics n = 1..11, and project Torricelli orifice discharge to 2027 full-supply head H_FSL.
- S3: "Surface DC vertical electrical soundings suffer Dar Zarrouk transverse-resistance equivalence on the embedded core layer and must be constrained by inductive EM soundings." Still leaves 4 dependent steps: compute exact 1D Stefanesco J_1 Hankel apparent resistivity, compute exact 1D Wait TE-mode J_0 complex mutual impedance at 15 m and 25 m coil spacings, perform multi-start joint nonlinear inversion for (rho_1, h_1, rho_2, h_2, rho_3), and verify joint chi-squared closure across both instruments.
Worth: S1 worth 0.361 on Turtmannalp (5.7x family spread 0.0639); S2 worth 0.371 on Gomsgrat (8.5x spread 0.0436); S3 worth 0.353 on Binnental (11.3x spread 0.0311). Every graded figure's honest band holds all 19 variants with 3% floor.
Regimes: All 5 dams exhibit distinct physical parameter regimes across every step (Turtmannalp and Gomsgrat carry coarse sand tails, upstream-node leaks, and thin ultra-resistive desiccated core seams; Aversjoch carries fine glacial silt; Dischmawand carries rough unlined rock walls and a valve-end small leak; Binnental carries a thick benign 23 m core), so no uniform constant or single-dam calibration transfers across dams.
Sharp:
- S1: (1) rating curves & bulk Rouse hit R^2 > 0.995 and d50 = 19-23 um suggests uniform wash-load; (2) requires inverting 10-class Rouse-Einstein PDE verified by coarse-bin vertical ratios; (3) ADCP & sieve profiles live in a separate SQLite archive; (4) multiplier varies from 1.15x (Aversjoch) to 2.49x (Turtmannalp); (5) owns all 5 Step 1 graded loads.
- S2: (1) 2 Hz SCADA slow closures fit 1-mode damped sinusoid to R^2 > 0.996 and 10 Hz time-domain decay confirms Dischmawand > Gomsgrat; (2) requires exact 1D complex TMM harmonic inversion across n = 1..11; (3) fast-impulse waveforms live in NDJSON and tunnel geometry in JSON; (4) attenuation varies in opposite directions across dams (-53% to +374%); (5) owns all 5 Step 2 graded leak rates.
- S3: (1) DC-VES Occam and nominal 10 m inversions hit 0.5-0.8% RMS and separate FEM smooth inversion corroborates mild core resistivity; (2) requires exact joint Stefanesco + Wait TE-mode Hankel inversion; (3) FEM mutual impedances live in NDJSON and array geometry in XLSX; (4) shifts range from -66% (Turtmannalp) to +121% (Binnental); (5) owns all 5 Step 3 graded core resistivities.
Earns: golden 100; Step1/Step2/Step3 lost alone 60/60/60; any two hard steps lost 35/35/35 (under 45); reflex route 10 (under 35); rigorous standard 10; cutoff/generous/hedge run routes 10/10/10.

## Build brief

World: Amt fuer Alpinen Talsperrenschutz (Valais-Graubuenden Hydropower Safety Board, Switzerland, currency CHF) oversees five high-Alpine embankment hydropower dams (Turtmannalp, Gomsgrat, Aversjoch, Dischmawand, Binnental). Under Directive AATS-2027-04, two emergency engineering stabilization crews are allocated for the 2027 summer melt season to the Top-2 dams ranked by the statutory Coupled Instability Index Lambda_i = (Q_{s,2027,i}/160)^0.35 * (Q_{L,2027,i}/140)^0.35 * (rho_{2,i}/1500)^0.30.
Frozen: core.py's five dams, physical constants (g = 9.80665 m/s^2, kappa = 0.41, rho_s = 2650 kg/m^3, z_ref = 0.68 H, z_a = 0.02 H, reference scales 160 kt/yr, 140 L/s, 1500 Ohm.m, exponents 0.35/0.35/0.30), Top-2 cap call (Turtmannalp #1, Gomsgrat #2), and all three continuum-physics forward models (Rouse-Einstein 10-class PDE, exact 1D TMM wave PDE, exact Bessel-zero Stefanesco + Wait-TE Hankel transforms).
Files:
1. `cantonal_alpine_dam_anomaly_directive_2027.pdf` (governing standard, 2-page PDF via officepdf.py): pins all operational WHAT definitions (5 dams, 2-crew Top-2 cap, Lambda_i formula and reference scales/exponents, z_a = 0.02 H suspended-load lower integration boundary, 2027 FSL orifice projection basis, embedded Layer-2 core resistivity scope, physical consistency standard, required deliverable formats, and exclusion of power-market/road logs). Strictly silent on HOW.
2. `intake_turbidity_and_discharge_2021_2026.csv` (primary CSV #1, ~26,000 rows): 6-hourly dam intake discharge Q (m^3/s), depth H (m), water temperature T_w (C), and fixed-height turbidity/SSC at z_ref = 0.68 H; process-native mess: two dams report optical backscatter FNU requiring lab gravimetric slope in SQLite, three report mg/L; Swiss CET/CEST timestamps on two stations vs UTC on three.
3. `river_adcp_and_sieve_transects.sqlite` (Step 1 companion SQLite): four tables (`adcp_velocity_profiles`, `sieve_grain_distributions` at 0.68 H, 0.75 H, and 0.32 H across 10 quartz sieve bins 12-820 um, `turbidity_sensor_calibrations`, and `hydrograph_2027_design` giving the pinned 365-day 2027 planned melt hydrograph).
4. `headrace_scada_transients_2021_2026.csv` (primary CSV #2, ~24,000 rows): 2 Hz routine slow-closure turbine load-rejection pressure traces at all 5 dams; process-native mess: two stations log pressure in bar gauge (requiring conversion to meters water column), three in m H2O, with minor turbine governor pre-trigger deadband rows.
5. `powerhouse_fast_impulse_waveforms.ndjson` (Step 2 companion NDJSON): 30 high-rate 10 Hz fast-impulse commissioning pressure and valve-flow waveforms (6 tests per dam, 120 s each) recorded during off-peak commissioning at measured heads H_test.
6. `headrace_tunnel_specs.json` (Step 2 reference JSON): exact tunnel length L, diameter D, acoustic wave speed a, steady Darcy friction factor f_d, nominal base flow Q0, test heads H_test, and 2027 peak full-supply heads H_FSL.
7. `crest_dc_ves_soundings_2021_2026.csv` (primary CSV #3, ~18,000 rows): multi-campaign Schlumberger vertical electrical sounding raw current/voltage and apparent resistivity readings across 24 AB/2 spacings (1.5-160 m); process-native mess: two dams report raw delta-V (mV) and injected current I (mA) alongside geometric factor K_S rather than precomputed Ohm.m.
8. `crest_fem_induction_soundings.ndjson` (Step 3 companion NDJSON): multi-frequency horizontal-coplanar (HCP) loop-loop mutual impedance ratios Z/Z0 (in-phase and quadrature) across 12 frequencies (250 Hz to 45 kHz) and 2 coil spacings (15 m and 25 m).
9. `crest_geophysical_arrays.xlsx` (Step 3 reference XLSX): dam crest elevation, electrode array geometry, nominal design core thickness (10.0 m), coil radii, and sounding campaign metadata.
10. `cantonal_turbine_dispatch_ledger_2026.xlsx` (unlabelled distractor #1): 2026 Swiss electricity market dispatch MWh and CHF tariff revenue by plant (excluded by directive scope).
11. `alpine_access_road_avalanche_log_2026.txt` (unlabelled distractor #2): winter access-road snow clearance and avalanche-control blasting log (excluded by directive scope).
Never filed: No hint of Rouse stratification, multi-class vs bulk, standing-wave pressure nodes, Vardy-Brown unsteady friction, Transfer Matrix Method, Dar Zarrouk equivalence, Stefanesco, Wait TE-mode, or Hankel inversion in any file or prompt; no file directly reports true Q_s_2027, Q_L_2027, or rho_2; no data dictionary or readme.
Goldens:
- `alpine_dam_crew_allocation_2027.csv`: 5-row machine-readable dispatch schedule carrying rank, crew_assignment (DEPLOY / STANDBY), Q_s_2027_kt_yr, Q_L_2027_L_s, rho2_core_ohm_m, coupled_instability_index_lambda, and governing recommendation call on every row.
- `alpine_dam_anomaly_diagnostics_2027.xlsx`: 6-sheet audit workbook opening on Executive Allocation (call in A3, Top-2 summary, bar chart), followed by Intake Sediment Load, Headrace Tunnel Leakage, Embankment Core Resistivity, Priority Index Audit, and Method & Data QA (authentic Swiss cantonal engineering register).
- `alpine_dam_priority_briefing_2027.pptx`: 6-slide 16:9 briefing opening on slide 1 with the exact Top-2 crew deployment call (Turtmannalp #1, Gomsgrat #2) and priority bar chart, followed by three physical diagnostic slides, index synthesis, and field execution handover.
Free: Station codes, campaign dates, instrument serial numbers, realistic CHF dispatch tariff figures, avalanche log entries, visual theme styling.

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: 2027 intake suspended-sediment load | hard | S1 | 2027 depth-integrated suspended-sediment loads Q_{s,2027} for all 5 dams (kt/yr): Turtmannalp 254.5, Gomsgrat 212.5, Aversjoch 505.9, Dischmawand 194.0, Binnental 306.6 | 25.0 |
| Independent step 2: 2027 full-supply headrace leak rate | hard | S2 | 2027 peak full-supply pressurized tunnel leak rates Q_{L,2027} for all 5 dams (L/s): Turtmannalp 196.6, Gomsgrat 247.5, Aversjoch 168.0, Dischmawand 105.7, Binnental 177.6 | 25.0 |
| Independent step 3: Embankment core electrical resistivity | hard | S3 | Embedded Layer-2 core electrical resistivity rho_2 for all 5 dams (Ohm.m): Turtmannalp 2991, Gomsgrat 2616, Aversjoch 1121, Dischmawand 1055, Binnental 1323 | 25.0 |

Pair test: Deleting Step 1 files leaves Steps 2 and 3 100% computable; deleting Step 2 files leaves Steps 1 and 3 100% computable; deleting Step 3 files leaves Steps 1 and 2 100% computable. In core.py's figure matrix, S1 moves only F1_* (zero movement on F2_* or F3_*), S2 moves only F2_* (zero movement on F1_* or F3_*), and S3 moves only F3_* (zero movement on F1_* or F2_*). Dropping S1 alone flips the Top-2 call to (Aversjoch, Gomsgrat); dropping S2 alone flips to (Aversjoch, Binnental); dropping S3 alone flips to (Aversjoch, Binnental); dropping any two or all three flips away from (Turtmannalp, Gomsgrat) with zero cancellation.
Combine: Each dam's three independent physical diagnostics (kt/yr, L/s, Ohm.m) combine multiplicatively into Lambda_i = (Q_{s,2027,i}/160)^0.35 * (Q_{L,2027,i}/140)^0.35 * (rho_{2,i}/1500)^0.30 to select the Top-2 dams under the hard 2-crew cap. Lambda_i values are ungraded Combine figures; only the Top-2 deployment call (15 pts) and single-step results (75 pts) are graded.
Points shape: Recommendation 15.0 (Top-2 call only); Step 1 25.0 (two criteria of 12.5); Step 2 25.0 (two criteria of 12.5); Step 3 25.0 (two criteria of 12.5); Instruction following 10.0; largest single item 12.5 (under 20). One hard step lost earns 60; any two hard steps lost earn 35; reflex, rigorous standard, and all run routes earn 10.

## Alternative paths

Valid routes:
- Step 1: Four modern natural-quartz settling laws (Ferguson-Church 2004, Soulsby 1997, Cheng 1997, Dietrich 1982), geometric trapezoidal vs 64-node log-Gauss-Legendre quadrature, dam-specific vs fleet-pooled beta_s, and OLS Ferguson smearing vs Duan smearing vs direct NLS rating curves all land inside band and keep (Turtmannalp, Gomsgrat) #1 and #2.
- Step 2: Exact 1D complex Transfer Matrix inversion (L2 or Huber soft-L1), magnitude-only TMM inversion, 5-harmonic vs 6-harmonic odd-mode windows, and Lee et al. (2005) analytical standing-wave FWHM perturbation inversion all land inside band and hold the exact call.
- Step 3: Exact Bessel-zero Gauss-Legendre Hankel integration (32-lobe Grid A vs 44-lobe Grid B), Huber soft-L1 vs L2 joint misfit, log vs relative linear DC-VES residuals, FEM weighting 0.7x-1.5x, and 25 m coil-only joint inversion all agree within 1.5% and hold the exact call.
Wrong approaches:
- Fixed-height rating curve or bulk 1-class Rouse on Step 1: files Turtmannalp at 102.0-124.4 kt/yr (vs 254.5) and Aversjoch at 436.7-454.8 kt/yr (vs 505.9), elevating Aversjoch ahead of Turtmannalp; ruled out by coarse-sand (>= 320 um) 0.32 H / 0.75 H vertical enrichment ratios of 7.1-11.9x vs bulk-Rouse prediction of 1.2-1.5x.
- Fundamental-mode n=1 SCADA damping or smooth-pipe unsteady friction on Step 2: files Dischmawand at 500.8-563.0 L/s (vs 105.7) and Gomsgrat at 55.7-116.1 L/s (vs 247.5), inverting Dischmawand and Aversjoch ahead of Gomsgrat; ruled out by odd-harmonic (n = 1..11) standing-wave complex impedance residuals (chi2_red > 45 vs ~1.0).
- Nominal 10 m or Occam smooth DC-VES-only inversion on Step 3: hits 0.5-0.8% DC voltage RMS while collapsing Turtmannalp to 1025-1279 Ohm.m (vs 2991) and inflating Binnental to 2923 Ohm.m (vs 1323), putting Aversjoch and Binnental on top; ruled out by multi-frequency HCP FEM mutual-impedance chi-squared of 299-586 vs 1.05 for joint Hankel inversion.

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | Cleaned 6-hourly intake hydrology, 2 Hz SCADA pressure heads, and Schlumberger apparent resistivities across all 5 dams | assembly-reconciliation | Directive AATS-2027-04 unit and UTC pins | exact | method shortcut: skips companion multi-grain files after clean primary hygiene | - | Reflex (ungraded) |
| R2 | 2027 depth-integrated intake suspended-sediment loads Q_{s,2027} for all 5 dams (kt/yr) | missingness-measurement | Directive z_a = 0.02 H boundary + 2027 hydrograph + 10-bin sieve closure | >= 3% or 19-variant spread (228.8-295.1 Turt; 197.9-235.9 Goms; 490.7-521.0 Aver; 186.6-206.2 Disc; 288.5-335.7 Binn) | self-confirming check: fits rating curve or bulk 1-class Rouse on C_tot(0.32H)/C_tot(0.75H) after seeing d50 ~ 21 um | R1 | Step 1 result |
| R3 | 2027 full-supply pressurized headrace tunnel leak rates Q_{L,2027} for all 5 dams (L/s) | modeling | Directive H_FSL Torricelli orifice basis + odd-harmonic TMM closure | >= 3% or 19-variant spread (187.9-202.5 Turt; 238.6-254.9 Goms; 163.0-176.5 Aver; 65.4-113.8 Disc; 172.3-183.0 Binn) | stopped at the first story: extracts n=1 SCADA log-decrement or smooth-pipe damping, missing upstream node xi_L | R1 | Step 2 result |
| R4 | Embedded Layer-2 embankment core electrical resistivities rho_2 for all 5 dams (Ohm.m) | validation | Directive Layer-2 geophysical consistency across DC-VES and FEM | >= 3% or 19-variant spread (2901-3081 Turt; 2538-2695 Goms; 1088-1155 Aver; 1023-1087 Disc; 1284-1363 Binn) | narrow look at broad data: fits DC-VES Occam/nominal thickness (0.6% RMS) and FEM separately, missing Dar Zarrouk joint coupling | R1 | Step 3 result |
| R5 | 2027 Coupled Instability Index ranking and Top-2 crew deployment call | synthesis | Directive Lambda_i formula and 2-crew cap | exact Top-2 set (Turtmannalp #1, Gomsgrat #2) | unfinished chain: feeds biased Step 1-3 estimates into Lambda_i and deploys crews to Aversjoch and Binnental | R2, R3, R4 | Recommendation (15 pts) |

Carry-forward: Step 1 (S1) governs R2 (5 dam sediment loads, 2 criteria of 12.5 pts); Step 2 (S2) governs R3 (5 dam headrace leak rates, 2 criteria of 12.5 pts); Step 3 (S3) governs R4 (5 dam core resistivities, 2 criteria of 12.5 pts); R5 carries only the 15-pt Top-2 deployment call (Lambda_i values are ungraded Combine outputs).

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 Conformed primary archives | Missed | Right | Right |
| R2 Multi-class Rouse-Einstein 2027 sediment loads | Missed | Missed | Right |
| R3 Transfer-matrix multi-harmonic 2027 leak rates | Missed | Missed | Right |
| R4 Joint galvanic-inductive Dar Zarrouk core resistivities | Missed | Missed | Right |
| R5 Top-2 stabilization crew deployment call | Missed | Missed | Right |
| Roughly | 0 of 5 | 1 of 5 | 5 of 5 |

Measured by: .agents/skills/stumping/effort.py on generator/effort.json
Largest single hint: Naming any one physical inverse mechanism leaves four dependent multi-record PDE or Hankel steps; rescues 0 of 5 results under the obvious one-step fix (1 of 5 at most if fully solved on that stream alone).
Pair estimate: 10/100 on the v6 rubric for careful-but-hurried (reflex and rigorous standard routes both score 10/100; any 2 of 3 hard steps missed scores 35/100, well below 45).

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Lower boundary of suspended-sediment integration | bedload interface z_a = 0.02 H vs 0.05 H vs 2*d90 | z_a = 0.02 H | Pinned verbatim in Directive AATS-2027-04 Section 2 |
| SF2 | Quartz settling-velocity correlation | Ferguson-Church 2004 vs Soulsby 1997 vs Cheng 1997 vs Dietrich 1982 | Ferguson-Church 2004 | Same call; all 4 correlations sit within honest band (beta_s self-compensates) |
| SF3 | 2027 discharge projection basis | historical 2021-2026 mean vs pinned 2027 melt-season hydrograph | Pinned 365-day 2027 hydrograph | Pinned verbatim in Directive AATS-2027-04 Section 2 and SQLite hydrograph_2027_design |
| SF4 | Headrace leak head-projection basis | off-peak test head H_test vs 2027 peak full-supply head H_FSL | Peak full-supply head H_FSL via Torricelli orifice law | Pinned verbatim in Directive AATS-2027-04 Section 3 and headrace_tunnel_specs.json |
| SF5 | Harmonic estimation objective | complex TMM impedance vs magnitude-only TMM vs Lee-2005 FWHM | Complex TMM across odd harmonics n = 1..11 | Same call; all 4 variants agree inside honest band |
| SF6 | Hankel transform numerical quadrature | 32-lobe vs 44-lobe Bessel-zero Gauss-Legendre, Huber vs L2, log vs linear VES | 32-lobe Bessel-zero Gauss-Legendre, L2 log-VES + weighted FEM | Same call; all 6 joint-inversion variants agree to <= 1.5% |
| SF7 | Non-structural operational files | include vs exclude turbine dispatch ledger and road avalanche log | Excluded | Pinned verbatim in Directive AATS-2027-04 Section 1 |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Coupled Instability Index reference scales & exponents | Q_s0 = 160 kt/yr (0.35), Q_L0 = 140 L/s (0.35), rho_20 = 1500 Ohm.m (0.30) | cantonal_alpine_dam_anomaly_directive_2027.pdf (Section 5) |
| Stabilization crew deployment cap | Exactly 2 dams (ranked #1 and #2) | cantonal_alpine_dam_anomaly_directive_2027.pdf (Section 1 & 5) |
| Suspended-sediment integration bounds & quartz density | z_a = 0.02 H to H; z_ref = 0.68 H; rho_s = 2650 kg/m^3; kappa = 0.41 | cantonal_alpine_dam_anomaly_directive_2027.pdf (Section 2) & river_adcp_and_sieve_transects.sqlite |
| 2027 melt-season daily design hydrograph | 365 daily Q, H, T_w values per dam | cantonal_alpine_dam_anomaly_directive_2027.pdf (Section 2) & river_adcp_and_sieve_transects.sqlite (`hydrograph_2027_design`) |
| Headrace tunnel geometry, wave speed, Darcy f, H_test, H_FSL | Exact per-dam parameters | headrace_tunnel_specs.json & cantonal_alpine_dam_anomaly_directive_2027.pdf (Section 3) |
| Embankment geophysical array geometry & coil spacings | 24 Schlumberger AB/2 (1.5-160 m); 12 FEM freqs (250 Hz-45 kHz); HCP coils 15 m & 25 m | crest_geophysical_arrays.xlsx |
| Step 1-3 structural estimator conventions | 19-variant spread <= 0.064 on Lambda_i for Top-2 dams | Measured variant spread across 19 defensible models in generator/core.py |

Variant battery: 19 variants crossing settling velocity laws (Ferguson-Church, Soulsby, Cheng, Dietrich), Rouse quadrature (geometric trapezoid vs 64-node log-Gauss-Legendre), beta_s pooling, rating-curve bias correction (Ferguson vs Duan vs NLS), TMM objective (complex L2, complex Huber, magnitude, 5-harmonic, Lee-2005 FWHM), and joint Hankel quadrature/weighting (32- vs 44-lobe Bessel-zero GL, Huber, linear VES, FEM weights 0.7-1.5x, 25 m coil only), all filing one answer: Turtmannalp (#1) and Gomsgrat (#2).

## Tried and rejected

- Architecture 1 (Waikato geothermal, NZ): retired after Platform Run 1 (33 min) cracked Steps 2 and 3 via R16 per-sample steam_fraction join and R15 linear 6-component strain tensor OLS.
- Architecture 2 (Skjoldafjord hypoxia, Norway): retired after Platform Run 1 (399 resources) cracked Steps 1 and 2 via R20 tide-gauge FFT harmonic OLS and R21 linear S/T/TA box exchange, while missing Step 3 (+65%, bioturbation) without flipping the one-sided Q3-Q4 threshold.
- Architecture 3 (Pampa Austral CO2 storage, Chile): retired after Platform Run 1 (58 min, 220 resources) landed golden Tier 2 Hold despite -18.8% Step 1 and -9.7% Step 2 misses because a wide middle Amber/Tier-2 bucket absorbed double-digit errors, drifting BP residuals triggered automated 1D PDE coding (R22), pre-binned 4-regime cospectra allowed a 4-number lookup ratio (R23), and Dirichlet step+ramp ADE + post-hoc core-lag ODE stayed inside Amber (R24).
- Arch 4 Candidate B (Chandrasekhar-Hapke intimate vs areal snow-dust radiative transfer): rejected in numerical prototype because Hapke-1981 vs Hapke-2002 vs Exact Chandrasekhar H-function approximations differed by +4.1% to +46% on radiative forcing, creating an unacceptable unpinned radiative-transfer approximation fork.
- Arch 4 Candidate C (Tsang-Neretnieks cubic-law fracture channeling with critical aperture threshold b > b_crit): rejected on paper because naming an aperture threshold in the directive telegraphs inverting the dye breakthrough curve into an aperture distribution.

## Draw

Analysis type: anomaly-detection
Answer shape: ranked-list-cap
Weight: hard-to-measure
Data-native sentence: Deploying the two 2027 emergency stabilization crews to Turtmannalp and Gomsgrat requires inverting near-bed coarse-sand Rouse stratification, upstream-node hydraulic transfer-matrix leak harmonics, and joint galvanic-inductive Dar Zarrouk core resistivities across five Alpine dams.
People: Luca Weber, Denis Schnyder, Florian Bolliger, Matilde Brun

## Deep reasoning

Task type: geophysical-retrieval-remote-sensing
Domain test: Only coupled continuum-physics inversion across 10-class Rouse-Einstein sediment mechanics, 1D hydraulic wave transfer matrices, and joint Stefanesco-Wait Maxwell Hankel transforms breaks the three noise-floor illusions; swapping nouns to business or finance breaks Rouse numbers, standing-wave nodes, and Dar Zarrouk equivalence.
Swap: Replacing Alpine embankment dam hydraulics and electromagnetic soundings with retail or financial nouns makes Rouse settling numbers, Vardy-Brown acoustic skin friction, and transverse resistance physically meaningless.
One-fact test: Naming any single hidden physical mechanism leaves the obvious one-step shortcut missing both the Top-2 call and 100% of its step's graded figures, with 4 multi-record PDE or Hankel inversion steps remaining.
