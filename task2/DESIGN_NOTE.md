# Task 2 Design Note (Architecture 6, v6): Murray-Murrumbidgee Basin Statutory Curtailment Schedule

**Slot:** `task2` | **Domain:** `physical-environmental-sciences` (`environmental-monitoring-exceedance`) | **Analysis Type:** `anomaly-detection` | **Authority:** Murray-Murrumbidgee Basin Environmental Integrity Commission (MMBEIC, Australia) | **Order:** Statutory Compliance Order `MMB-2027-11` | **Archive Close:** 2026-12-31 UTC | **Filing Date:** 2027-01-22 | **Personas:** Elizabeth Keller, Dennis Wells, Colton Price, Robert Benton.

## Stump core

| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| Burrinjuck Reach | 0/10/20/30/40/50 | 24.00 | 2.03 | -51.70 | 47.03 | -68.67 | S1 |
| Goulburn Weir | 0/10/20/30/40/50 | 23.52 | 2.08 | -53.67 | 55.35 | -79.42 | forced |
| Lachlan Bend | 0/10/20/30/40/50 | 36.99 | 1.69 | -38.05 | 61.71 | -62.61 | S3 |
| Ovens Terrace | 0/10/20/30/40/50 | 14.89 | 2.28 | -69.12 | 21.64 | -98.48 | forced |
| Wagga Alluvium | 0/10/20/30/40/50 | 16.40 | 1.33 | -60.72 | 37.08 | -84.49 | S2 |

| Run route | Call | Burrinjuck Reach | Goulburn Weir | Lachlan Bend | Ovens Terrace | Wagga Alluvium |
|---|---|---|---|---|---|---|
| calibrated | wrong | -70.31 | -78.51 | -60.68 | -95.60 | -81.50 |
| cutoff | wrong | 47.03 | 55.35 | 61.71 | 21.64 | 37.08 |
| generous | wrong | -53.96 | -57.35 | -42.88 | -75.32 | -67.74 |
| hedge | wrong | -17.43 | -4.76 | -0.25 | -21.82 | -15.05 |

Unobserved part: Three distinct latent structural obstacles across disjoint river-basin monitoring networks: (S1) anti-causal kinetic reaction of downstream specific conductance and optical absorbance sondes to dissolved solute concentration itself (`Y -> Z1, Z2`), (S2) unmeasured regional atmospheric stagnation `U` simultaneously suppressing industrial throughput `A` while elevating perimeter seepage `Y`, and (S3) unmeasured episodic subsurface surge severity `U` simultaneously driving weekly telemetry `L_t` and final breakthrough escape `Y` while prior mitigation `A_{t-1}` reduces `L_t` (`A_{t-1} -> L_t <- U -> Y`, zero direct causal `L_t -> Y`).
Instruments: (S1) Twelve unimpacted Murray-Murrumbidgee reference catchments (26,280 daily rows, 2021-2026) enabling cross-station conditional residual invariance ANOVA and daily temporal lead-lag Granger asymmetry; (S2) dual negative-control operational series (upgradient inert silica `W` and day-ahead regional grid dispatch `Z`) across 29,200 12-hour shifts enabling proximal outcome/treatment bridging; (S3) 8,000 four-week longitudinal surge-mitigation trajectories (32,000 stage-weeks) enabling Robins sequential g-identification.
Referee: Structural falsification check (observes_target=false) combining cross-station reference residual invariance RMS (ug/L) on the 12 unimpacted catchments plus mean proximal dispatch-residual orthogonality index across the 5 perimeter shift series: truth 0.0, golden 0.0513 vs direct 2.25 (44x), rigorous 2.25 (44x), direct_w_only 1.47 (29x), drop_z1_only 0.719 (14x).
Strongest standard route: Cleaning every unit, timestamp, and QA flag, then fitting HistGradientBoostingRegressor (or pooled OLS/GAM) on all routine columns in Step 1 (winning both 5-fold CV 2.126 vs 2.995 and Leave-One-Station-Out GroupKFold CV 2.169 vs 2.994), fitting HistGBT/OLS on `(A, X, W, Z)` in Step 2 (R-squared 0.81-0.83), and fitting HistGBT/OLS conditioned on `(C_0, A_1..A_4, L_1..L_4)` in Step 3 (R-squared 0.95-0.96). This strongest standard ML route files 0% Cap across all five facilities (`L_net(0%) = 7.21-9.12 t/yr <= L_cap_i`) and earns 10/100.
Said out loud: (S1) Downstream conductivity and optical absorbance react causally to dissolved solute concentration, so only the predictor subset invariant across unimpacted reference catchments identifies natural background (4 steps left). (S2) Unmeasured stagnation confounds throughput and perimeter seepage while upgradient silica and day-ahead dispatch serve as dual negative-control proxies rather than a direct control or valid instrument (4 steps left). (S3) Weekly surge telemetry is jointly driven by prior mitigation and unobserved surge severity, so conditioning on it creates collider bias under continuous-protocol evaluation (4 steps left).
Worth: S1 dropped alone shifts Burrinjuck Reach by 38.3 pp (18.9x the 16-variant spread 2.03 pp); S2 dropped alone shifts Wagga Alluvium by 64.0 pp (48.2x the 16-variant spread 1.33 pp); S3 dropped alone shifts Lachlan Bend by 17.6 pp (10.4x the 16-variant spread 1.69 pp).
Regimes: All five corridor facilities span distinct license ceilings, hydrological shifts, operational load shares, and statutory notches (Burrinjuck Reach 30% Cap at 24.00%, Wagga Alluvium 20% Cap at 16.40%, Lachlan Bend 40% Cap at 36.99%, Ovens Terrace 20% Cap at 14.89%, Goulburn Weir 30% Cap at 23.52%), with zero cancellations across all 7 non-empty subsets of `{S1, S2, S3}` (`S1: [0,0,10,0,0]`, `S2: [0,0,0,0,0]`, `S3: [50,40,Suspend,40,50]`, `S1+S2: [0,0,0,0,0]`, `S1+S3: [10,10,30,20,20]`, `S2+S3: [20,0,30,0,10]`, `S1+S2+S3: [0,0,0,0,0]`).
Sharp: Every facility sits 3.01-4.89 pp inside its statutory 10-percentage-point curtailment band against a 16-variant spread of 1.33-2.28 pp, and all 5 independent generator seeds (`20270618, 20270101, 20270202, 20270303, 20270404`) produce the exact identical 5-facility schedule (`30%, 20%, 40%, 20%, 30%`).
Earns: golden 100; Step1/Step2/Step3 lost alone 60/60/60; any two hard steps lost 35/35/35 (under 45); reflex route 10 (under 35); rigorous standard 10; calibrated/cutoff/generous/hedge run routes 10/10/10/10; one-fact shortcuts keep 0%/0%/0% of their steps and miss the schedule.

## Build brief

World: Murray-Murrumbidgee Basin Environmental Integrity Commission (MMBEIC, Australia, currency AUD) oversees five audited industrial catchment facilities (`Burrinjuck Reach` MMB-NS-01, `Wagga Alluvium` MMB-NS-02, `Lachlan Bend` MMB-NS-03, `Ovens Terrace` MMB-VI-04, `Goulburn Weir` MMB-VI-05). Under Statutory Compliance Order `MMB-2027-11` (issued 2027-01-22, archive closing 2026-12-31 UTC), each facility must adopt the minimum discrete 2027 throughput curtailment notch `c*_i in {0% Cap, 10% Cap, 20% Cap, 30% Cap, 40% Cap, 50% Cap, Full Suspension}` satisfying `L_net_i(c_i) = (r_res_i / 100) * (D_amb_i + (1 - c_i / 100) * F_0_i) <= L_cap_i`.
Frozen: `core.py`'s five facilities, statutory ceilings `L_cap_i` (`12.78, 11.92, 10.60, 10.88, 10.68 t/yr`), statutory discharges `Q_ann_i` (`960, 1020, 890, 910, 860 GL/yr`), 730 shifts/yr annualization, five-facility curtailment schedule (`30%, 20%, 40%, 20%, 30%`), and all three causal identification operators (invariant causal baseline pruning, proximal double negative-control bridging, Robins sequential g-identification).
Files: Eleven multi-format target files across 8 formats (`pdf, tsv, csv, ndjson, xlsx, sqlite, json, xml, txt`) with zero orphan clue files: `mmbeic_compliance_order_2027.pdf` (2-page governing Compliance Order), `basin_facility_register.tsv` (5 facilities + 12 reference stations), `reference_catchment_daily_telemetry_2021_2026.csv` (26,680 messy daily rows), `corridor_reach_telemetry_2026.ndjson` (1,855 daily corridor records), `facility_shift_seepage_2019_2026.csv` (29,645 messy 12-hour shift rows), `regional_dispatch_and_silica_archive.xlsx` (2 sheets, 29,200 matched shift rows of upgradient silica and day-ahead dispatch), `surge_mitigation_episodes_2021_2026.sqlite` (8,120 episodes, 32,480 stage-weeks), `telemetry_qa_and_unit_standards.json`, `basin_monitoring_station_metadata.xml`, plus two unlabelled non-industrial distractors `basin_irrigation_allocations_2026.xlsx` and `river_lock_maintenance_log_2026.txt`.
Never filed: No mention of Invariant Causal Prediction, ICP, anti-causal, Granger, proximal causal inference, negative control, double negative control, Miao-Geng-Tchetgen, 2SLS, GMM, Robins, g-formula, IPTW, marginal structural model, LTMLE, SNMM, collider bias, or per-step reference baselines in any shipped file or prompt; no file states true `D_amb_i`, `F_0_i`, `r_res_i`, or curtailment notches; no data dictionary or readme.
Goldens: Three deliverables inside `mmbeic_curtailment_golden.zip`: `corridor_curtailment_schedule_2027.csv` (5-row statutory curtailment filing), `corridor_anomaly_audit_2027.xlsx` (6 formatted engineering sheets: `00 Curtailment Schedule`, `01 Ambient Excess`, `02 Operational Fugitive`, `03 Surge Mitigation`, `04 Compliance Margins`, `05 Method Checks & Sources` with live formulas and embedded charts), and `corridor_commission_briefing_2027.pptx` (8-slide 16:9 Commission deck opening with the 5-facility curtailment schedule).
Free: Station coordinates, sensor serial IDs, sample laboratory batch codes, irrigation entitlement schedules, river lock greasing entries, and visual styling.

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: Diffuse ambient excess load | hard | S1 | 2026 diffuse ambient excess load `D_amb_i` (t/yr) across all 5 facilities: Burrinjuck Reach 10.450, Wagga Alluvium 8.781, Lachlan Bend 8.710, Ovens Terrace 7.648, Goulburn Weir 8.108 t/yr | 25.0 |
| Independent step 2: Unmitigated operational fugitive load | hard | S2 | Annual unmitigated operational fugitive load `F_0_i` (t/yr) across all 5 facilities: Burrinjuck Reach 18.759, Wagga Alluvium 17.324, Lachlan Bend 17.756, Ovens Terrace 16.741, Goulburn Weir 16.623 t/yr | 25.0 |
| Independent step 3: Continuous surge-mitigation residual escape | hard | S3 | Expected continuous-protocol residual breakthrough escape `r_res_i` (%) across all 5 facilities: Burrinjuck Reach 51.73%, Wagga Alluvium 51.24%, Lachlan Bend 53.27%, Ovens Terrace 49.69%, Goulburn Weir 51.29% | 25.0 |

Pair test: Deleting Step 1 files (`reference_catchment_daily_telemetry_2021_2026.csv`, `corridor_reach_telemetry_2026.ndjson`) leaves Steps 2 and 3 100% computable; deleting Step 2 files (`facility_shift_seepage_2019_2026.csv`, `regional_dispatch_and_silica_archive.xlsx`) leaves Steps 1 and 3 100% computable; deleting Step 3 (`surge_mitigation_episodes_2021_2026.sqlite`) leaves Steps 1 and 2 100% computable. In `core.py`'s figure matrix, `S1` moves only `F1_*` (zero movement on `F2_*` or `F3_*`), `S2` moves only `F2_*` (zero movement on `F1_*` or `F3_*`), and `S3` moves only `F3_*` (zero movement on `F1_*` or `F2_*`).
Combine: Each facility's three independent diagnostics (`t/yr` diffuse excess, `t/yr` unmitigated operational load, `%` continuous-mitigation escape) combine nonlinearly in `L_net_i(c_i) = (r_res_i / 100) * (D_amb_i + (1 - c_i / 100) * F_0_i) <= L_cap_i` to select the minimum discrete curtailment notch `c*_i`. Break-even `c_req_i` and `L_net_i` are ungraded Combine outputs; only the five-facility curtailment schedule (15 pts) and single-step results (75 pts) are graded.
Points shape: Recommendation 15.0 (5-facility curtailment schedule only); Step 1 25.0 (five facility items at 5.0 pts each); Step 2 25.0 (five facility items at 5.0 pts each); Step 3 25.0 (five facility items at 5.0 pts each); Instruction following 10.0; largest single item 5.0 (well under 20). One hard step lost earns 60; any two hard steps lost earn 35; reflex, rigorous standard, and all four run routes earn 10.

## Alternative paths

Valid routes: All 16 defensible causal variants file the identical 5-facility schedule (`Burrinjuck 30%, Wagga 20%, Lachlan 40%, Ovens 20%, Goulburn 30%`): Step 1 invariant-subset OLS (`D_amb` 10.450/8.781/8.710/7.648/8.108 t/yr, golden), Ridge (`10.47-8.79-8.72-7.66-8.11`), Huber (`10.46-8.79-8.72-7.65-8.12`), Cubic-Spline GAM (`10.63-8.90-8.84-7.80-8.29`), Causal HistGBT (`10.80-9.01-9.04-7.96-8.42`), Recent 3-year 2024-2026 OLS (`10.41-8.75-8.69-7.61-8.09`); Step 2 Proximal 2SLS (`F_0` 18.759/17.324/17.756/16.741/16.623 t/yr, golden), Over-identified 2-step Proximal GMM (`18.75-17.34-17.77-16.73-16.62`), Dual Treatment-Bridge (`18.76-17.32-17.76-16.74-16.62`), Cross-Fitted DR-AIPW (`18.79-17.31-17.73-16.76-16.63`), Spline-X Proximal 2SLS (`18.77-17.29-17.72-16.75-16.63`); Step 3 Linear Bang-Robins ICE G-Formula (`r_res` 51.73%/51.24%/53.27%/49.69%/51.29%, golden), Quadratic ICE (`51.75-51.22-53.27-49.68-51.28`), C0-Stabilized Sequential IPTW MSM (`52.61-51.84-53.35-48.72-52.16`), Doubly-Robust Sequential AIPW (`51.21-50.73-52.98-50.34-51.12`), Robins SNMM G-Estimation (`51.73-51.24-53.27-49.69-51.29`).
Wrong approaches: (1) Reflex standard regression (`OLS_all + OLS_WZ + Reg_cond_L`) files `D_amb = 3.257/3.687/2.654/3.179/2.633 t/yr`, `F_0 = 11.318/9.813/10.223/8.935/9.654 t/yr`, `r_res = 62.57%/61.26%/63.22%/59.48%/61.14%`, yielding `L_net(0%) = 9.12/8.27/8.14/7.21/7.51 t/yr` and assigning `0% Cap` to all 5 facilities (score 10/100); refuted by cross-station ANOVA `F = 427.3`, lead-lag `t(Y->Z) = +43.4/+49.0`, dispatch orthogonality `|t| > 29`, and dynamic feedback `t(A_1 -> L_2) < -55`. (2) Rigorous Frontier ML (`HistGBT_all + HistGBT_WZ + HistGBT_cond_L`) files `D_amb = 3.417/3.437/2.491/2.967/2.561 t/yr`, `F_0 = 9.756/8.340/8.482/7.392/7.946 t/yr`, `r_res = 64.31%/63.33%/65.10%/61.68%/63.51%` and assigns `0% Cap` across all 5 facilities (score 10/100). (3) Naive causal one-step fixes (`drop_Z1_only`, `Naive_2SLS`, `Base_IPW`) file `D_amb = 5.300-4.258 t/yr`, `F_0 = 67.15-74.11 t/yr`, `r_res = 52.48%-58.04%` and each keeps 0% of its step while missing the 5-facility schedule.

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | Conformed daily hydrology/sonde telemetry, 12-hour shift seepage and silica/dispatch tables, and episodic surge SQLite archive across all 5 facilities | assembly-reconciliation | Order MMB-2027-11 Section 1 unit, UTC, and QA pins | exact | method shortcut: applies standard predictive ML/OLS after clean Layer-1 hygiene | - | Reflex (ungraded) |
| R2 | Diffuse ambient excess load `D_amb_i` (t/yr) across all 5 corridor facilities via invariant causal baseline pruning | causal-reasoning | Order Section 2 invariant natural catchment baseline & statutory `Q_ann_i` | >= 3% or 16-variant spread | self-confirming check: keeps downstream conductivity and optical absorbance sondes because they beat causal predictors on both 5-fold CV and GroupKFold CV, cutting `D_amb_i` by 58% | R1 | Step 1 result |
| R3 | Unmitigated operational fugitive load `F_0_i` (t/yr) across all 5 facilities via proximal double negative-control bridging | modeling | Order Section 3 causal marginal throughput sensitivity & 730 shifts/yr basis | >= 3% or 16-variant spread | dismissed own evidence: enters upgradient silica and day-ahead dispatch directly in high-R-squared OLS/HistGBT (cutting `F_0_i` by 46%) or runs naive 2SLS despite `Z -> W` exclusion failure | R1 | Step 2 result |
| R4 | Continuous surge-mitigation residual breakthrough escape `r_res_i` (%) across all 5 facilities via Robins sequential g-identification | validation | Order Section 4 counterfactual full four-week continuous mitigation trajectory | >= 3% or 16-variant spread | stopped at the first story: conditions on weekly surge telemetry in R-squared 0.95 OLS/HistGBT (inflating `r_res_i` via collider bias) or runs baseline-only IPW | R1 | Step 3 result |
| R5 | Statutory 2027 five-facility throughput curtailment schedule (`Burrinjuck 30%, Wagga 20%, Lachlan 40%, Ovens 20%, Goulburn 30%`) | synthesis | Order Section 5 discrete curtailment inequality `L_net_i(c_i) <= L_cap_i` | exact 5-facility schedule | unfinished chain: feeds biased Step 1-3 outputs into the compliance equation and files `0% Cap` on all five facilities | R2, R3, R4 | Recommendation (15 pts) |

Carry-forward: Step 1 (`S1`) governs `R2` (5 facility `D_amb_i` figures, 5 pts each = 25 pts); Step 2 (`S2`) governs `R3` (5 facility `F_0_i` figures, 5 pts each = 25 pts); Step 3 (`S3`) governs `R4` (5 facility `r_res_i` figures, 5 pts each = 25 pts); `R5` carries only the 15-pt five-facility curtailment schedule (break-even `c_req_i` and `L_net_i` are ungraded Combine outputs).

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 Conformed primary basin archives | Missed | Right | Right |
| R2 ICP-pruned diffuse ambient excess loads `D_amb_i` | Missed | Missed | Right |
| R3 Proximal-bridge operational fugitive loads `F_0_i` | Missed | Missed | Right |
| R4 Robins g-identified surge residual escape `r_res_i` | Missed | Missed | Right |
| R5 Statutory 2027 five-facility curtailment schedule | Missed | Missed | Right |
| Roughly | 0 of 5 | 1 of 5 | 5 of 5 |

Measured by: .agents/skills/stumping/effort.py on generator/effort.json
Largest single hint: Naming any one causal trap leaves four dependent multi-record modeling steps and rescues 0 of 5 results under the obvious one-step fix.
Pair estimate: 10/100 on the v6 rubric for careful-but-hurried (reflex, rigorous standard, calibrated, cutoff, generous, and hedge routes all score 10/100; any 2 of 3 hard steps missed scores 35/100, strictly below 45).

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Ambient background predictor scope | all 7 routine telemetry columns vs invariant catchment hydrology excluding solute-reactive downstream sondes | Invariant hydrological subset `S* = {log(flow), runoff, water_temp, ph, baseflow_index}` | Pinned in Order MMB-2027-11 Section 2 ("invariant natural hydrological baseline operating across unimpacted catchments, excluding downstream indicators that respond to dissolved concentration itself") and proved by cross-station ANOVA (`F=0.70` vs `427.3`) and Granger lag asymmetry (`t=+43.4/+49.0` vs `-0.58/-0.98`) |
| SF2 | Step 1 functional estimator on `S*` | OLS vs Ridge vs Huber vs Cubic-Spline GAM vs Causal HistGBT vs 3-year window | Pooled OLS on `S*` | Same call; all 6 causal variants agree inside honest band |
| SF3 | Ambient mass annualization volume | sample-mean daily flow vs statutory annual corridor discharge `Q_ann_i` (GL/yr) | Statutory `Q_ann_i` from `basin_facility_register.tsv` (`1 ug/L * 1 GL = 0.001 t`) | Pinned verbatim in Order MMB-2027-11 Section 2 |
| SF4 | Step 2 operational confounding estimator | direct `(A,X,W,Z)` OLS/HistGBT vs naive 2SLS (`Z -> A`) vs proximal double negative-control bridge (2SLS, GMM, Dual Bridge, DR-AIPW, Spline-X 2SLS) | Proximal 2SLS (`W_hat` instrumented by `Z`) | Direct control and naive 2SLS ruled out by Order Section 3 operational causal definition and dispatch-orthogonality / `Z -> W` exclusion tests; all 5 proximal variants agree inside `0.8%` |
| SF5 | Step 2 throughput annualization basis | 2026-only shifts vs all valid 2019-2026 shifts at 730 shifts/yr | Mean throughput across all valid 2019-2026 shifts x 730 shifts/yr | Pinned verbatim in Order MMB-2027-11 Section 3 |
| SF6 | Step 3 surge mitigation estimand and g-method | `L_t`-conditioned OLS/HistGBT vs baseline-only IPW vs Robins sequential g-methods (ICE linear, ICE quadratic, C0-stabilized IPTW MSM, DR-AIPW, SNMM) | Linear Bang-Robins ICE G-Formula | `L_t`-conditioned regression ruled out by Order Section 4 counterfactual trajectory definition ("allowing intermediate weekly surge readings to evolve naturally in response to earlier mitigation"); all 5 Robins g-methods agree inside honest band |
| SF7 | Non-industrial distractor archives | include vs exclude agricultural irrigation allocations and navigation lock maintenance log | Excluded | Pinned verbatim in Order MMB-2027-11 Section 1 |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Statutory per-facility net discharge ceilings `L_cap_i` | Burrinjuck 12.78, Wagga 11.92, Lachlan 10.60, Ovens 10.88, Goulburn 10.68 t/yr | `mmbeic_compliance_order_2027.pdf` (Section 5) & `basin_facility_register.tsv` |
| Discrete curtailment notches & inequality | `{0%, 10%, 20%, 30%, 40%, 50%, Full Suspension}`; minimum notch satisfying `L_net_i(c_i) <= L_cap_i` | `mmbeic_compliance_order_2027.pdf` (Section 5) |
| Statutory annual discharges `Q_ann_i` & solute conversions | 960, 1020, 890, 910, 860 GL/yr; `1 mg/L = 1,000 ug/L`; `1 ug/L * 1 GL = 0.001 t`; `SENSOR_DRIFT` excluded | `mmbeic_compliance_order_2027.pdf` (Section 1 & 2) & `basin_facility_register.tsv` |
| Operational shift horizon & mass conversions | Valid 2019-2026 shifts, 730 shifts/yr; `1 lb = 0.45359237 kg`; `MAINT_BYPASS` excluded | `mmbeic_compliance_order_2027.pdf` (Section 1 & 3) & `telemetry_qa_and_unit_standards.json` |
| Surge mitigation horizon & unit conversions | Valid 2021-2026 4-week episodes; decimal escape x 100 to `%`; `SENSOR_FAULT` excluded | `mmbeic_compliance_order_2027.pdf` (Section 1 & 4) & `surge_mitigation_episodes_2021_2026.sqlite` |
| Step 1-3 structural estimator conventions | 16-variant spread 1.33-2.28 pp vs nearest notch margin 3.01-4.89 pp across all 5 facilities | Measured variant spread across 16 defensible causal models in `generator/core.py` |

Variant battery: 16 variants crossing invariant causal estimators (OLS, Ridge, Huber, Cubic-Spline GAM, Causal HistGBT, 3-year window), proximal causal estimators (Proximal 2SLS, Over-identified Proximal GMM, Dual Treatment-Bridge, Cross-Fitted DR-AIPW, Spline-X Proximal 2SLS), and Robins sequential g-methods (Linear ICE, Quadratic ICE, C0-Stabilized IPTW MSM, Doubly-Robust Sequential AIPW, Robins SNMM G-Estimation), plus cross-step combinations, all filing one answer: Burrinjuck Reach 30% Cap, Wagga Alluvium 20% Cap, Lachlan Bend 40% Cap, Ovens Terrace 20% Cap, Goulburn Weir 30% Cap.

## Tried and rejected

1. Textbook continuum-physics and stochastic-geometry inverse problems (`v1`-`v5`, precedents `R15`-`R35`): retired after Platform Run 1 cracked `v4` and `v5` 100/100 by recognizing named textbook PDE/stereology/Wishart triggers, leveraging magnitude-revealing per-step baselines (`P_u0 = 50%`), and spotting single-purpose orphan clue files. Architecture 6 moves entirely to modern empirical causal data science with zero per-step baselines and zero orphan clue files.
2. Single basin-wide curtailment dial: rejected because a single aggregate dial collapses open-member diversity to one member and risks cross-facility error averaging; per-facility statutory curtailment caps establish 5 distinct open members with 3 distinct stumps (`S1`, `S2`, `S3`) opening 3 distinct facilities.
3. Unbalanced Step 3 IPTW weights with 1%-99% tail trimming: rejected during calibration because tail trimming biased IPTW upward by +3.5 pp toward the confounded mean (`spread 16.8 pp`); balanced moderate propensities and textbook C0-stabilized IPTW MSM (`Robins-Hernan-Brumback 2000`, untrimmed) cut the 16-variant spread to `1.33-2.28 pp` and delivered 5/5 cross-seed invariance.

## Draw

Analysis type: anomaly-detection
Answer shape: monitoring-rule
Weight: hard-to-measure
Data-native sentence: Setting each Murray-Murrumbidgee facility's minimum 2027 statutory throughput curtailment cap requires separating invariant catchment hydrology from reactive downstream sondes, bridging unmeasured stagnation via dual operational negative controls, and evaluating continuous four-week surge mitigation via sequential g-identification.
People: Elizabeth Keller, Dennis Wells, Colton Price, Robert Benton

## Deep reasoning

Task type: environmental-monitoring-exceedance
Domain test: Only invariant causal baseline pruning verified by cross-station residual invariance ANOVA and daily lead-lag Granger asymmetry, proximal double negative-control bridging verified by dispatch-residual orthogonality, and Robins sequential g-identification under collider-mediated episodic feedback break the three CV-winning predictive illusions; swapping river-basin solute telemetry, stagnation-confounded industrial seepage, and four-week surge mitigation archives for retail or finance destroys the river-network invariance, meteorological stagnation, and episodic surge feedback structures.
Swap: Replacing Murray-Murrumbidgee catchment hydrology, atmospheric stagnation seepage, and four-week surge mitigation records with financial or retail nouns breaks the physical/hydrological causal directions (`Y -> conductance/absorbance`, stagnation `U -> silica/dispatch/seepage`, surge mitigation `A_{t-1} -> L_t <- U -> Y`).
Where the weight sits: hard-to-measure (causal identification of diffuse ambient excess, unmitigated fugitive throughput sensitivity, and counterfactual continuous-mitigation escape under unmeasured confounding and feedback).
Layer 1: Unit harmonization (`mg/L -> ug/L`, `lbs -> kg`, decimal `-> %`), AEST/AEDT-to-UTC clock alignment, QA exclusion flags (`SENSOR_DRIFT`, `MAINT_BYPASS`, `SENSOR_FAULT`), and non-industrial distractors (irrigation entitlements, river lock log); realistic texture that never decides.
Not one thing: Three genuinely independent hard causal steps on completely disjoint tables, physical units, and failure modes; fixing any one stump alone on the reflex route adds at most 25 points (35/100) and still misses the five-facility curtailment schedule.
One-fact test: Naming any single causal mechanism leaves the obvious one-step fix (`drop_Z1_only`, `Naive_2SLS`, or `Base_IPW`) keeping 0% of its step's graded figures and missing the five-facility schedule, with 4 multi-record steps still required.
Not semantics: Every unit conversion, QA flag, annualization constant, and operational target estimand is explicitly pinned in Compliance Order `MMB-2027-11` and `telemetry_qa_and_unit_standards.json`; clean data hygiene still leaves standard ML scoring 10/100.
Not rule application: The statutory compliance inequality is one line of algebra; all difficulty lies in statistically identifying `D_amb_i`, `F_0_i`, and `r_res_i` against CV-winning biased models.
Estimand: Each step's counterfactual estimand (`Delta_i`, `beta_i`, `E[Y^(1,1,1,1)]`) is defined in plain operational language in Sections 2-4 of the Compliance Order while leaving the statistical estimator 100% open.
No decoy: Zero official decoys, zero planted errors, zero mislabeled columns, zero orphan clue files; every companion column (`specific_conductance`, `optical_a254`, `silica`, `dispatch`, weekly `surge_index`) is used by standard analysts in the wrong structural role.
No replay: All three causal lessons (`anticausal_effect_feature_contamination_icp`, `proximal_double_negative_control_bridge`, `time_varying_collider_confounder_gformula`) are brand-new open lessons with severity `none` against every task on file.
Pinned: Every statutory constant, ceiling, discharge volume, archive window, unit rule, and operational estimand is pinned in `mmbeic_compliance_order_2027.pdf`, `basin_facility_register.tsv`, and `telemetry_qa_and_unit_standards.json`.
Run forecast: Frontier coding agents fitting OLS, Ridge, GAM, and HistGBT tuned by 5-fold CV and GroupKFold CV score 10/100 (missing all three hard steps and filing 0% Cap); cracking even 1 of 3 hard steps still scores 35/100 (strictly below the 50% bar).
Strategy label: UNTESTED (first draw under Architecture 6 pure empirical causal data-science paradigm).
Lesson: CV-winning predictive models and high-R-squared regressions fail systematically when downstream effect features, noisy confounded proxies, or time-varying collider feedback sit inside routine monitoring tables; structural invariance, proximal orthogonality, and sequential g-identification are required.
Depth level: 5 (three independent all-hard steps at 25/25/25 + 15 REC + 10 IF, verified CORE PASS level 5 in `generator/core.py`).
