# leak check, task2

**Verdict: REVIEW.** 11 files read, 46 golden figures and 6 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: missed, standard, result, channel, facilities, blowout, reflex, volume, variant, spread, continuous-time, foundation, diffusion, coherent, microseismic, rigorous, hurried, graded, conformed, borehole, shortcut, macro-cavity, delesse, uplift, holder-

## 1 file names (REVIEW 1)
- **REVIEW** `northern_camps_fuel_deliveries_2026.txt`: a text file in the pack: confirm it is the organisation's own record (a thread, a log, a letter) and does not describe the data

## 2 author vocabulary (REVIEW 1)
- **REVIEW** `northern_camps_fuel_deliveries_2026.txt`: \bdesign note\b|\bgenerator\b x26: ...| Liard Bench | BC-TNK-207 | 13900 | 3000 | Scheduled generator refill (13900 L diesel + 3000 L LPG) metered on pad at 16:00 MST; roa...

## 3 answer figures in the pack (REVIEW 3)
- **REVIEW** `ncgisd_karst_corridor_standard_2027.pdf`: golden figure 120 appears: ...-mode ground-velocity variance summed across all 120 array channels (in (mm/s)^2) above uncorrelated l...
- **REVIEW** `ncgisd_karst_corridor_standard_2027.pdf`: golden figure 4.0 appears: ...screte subsurface dissolution cavities exceeding 4.0 m in diameter (on a three-dimensional spherical-e...
- **REVIEW** `northern_camps_fuel_deliveries_2026.txt`: candidate 'Atlin Basin' sits beside decision vocabulary: ...0 L propane) verified along km 241-256 at 14:15 MST. 2026-01-13 | Atlin Lake Corridor | Atlin Basin | YT-TNK-104 | 9200 | 0 | Winter ULSD top-up (9200 L) signed off at km 59...

## 4 design-note vocabulary (REVIEW 1)
- **REVIEW** `ncgisd_karst_corridor_standard_2027.pdf`: 11 of 25 stump-paragraph terms appear (standard, channel, facilities, blowout, volume, foundation); read whether the document names the move

## 5 announcements (REVIEW 3)
- **REVIEW** `ncgisd_karst_corridor_standard_2027.pdf`: Borehole interval lengths logged in imperial feet (ft) must be converted to meters at 1 ft = 0.3048 m, and rows flagged as drilling washouts (DRILL_WASH) must be excluded prior to analysis while retaining full drilled exploration lengths recorded in the Boreho
- **REVIEW** `ncgisd_karst_corridor_standard_2027.pdf`: Piezometer records logged in gauge pounds per square inch (psi) must be converted to kilopascals at 1 psi = 6.894757 kPa, local Mountain Standard/Daylight timestamps (MST/MDT) must be aligned to UTC, and flagged instrument calibration checks (CAL_TEST) must be
- **REVIEW** `ncgisd_karst_corridor_standard_2027.pdf`: Array velocity frames stored in micrometers per second (um/s) must be converted to millimeters per second at 1 um/s = 0.001 mm/s, and flagged calibration test pulses (CALIB_PULSE) must be excluded prior to estimation.

## 6 ranking artifacts (REVIEW 9, INFO 2)
- **REVIEW** `borehole_karst_intercepts_2021_2026.csv`: names 5 of 6 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `corridor_facility_register.tsv`: names 5 of 6 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `corridor_freight_tonnage_log_2026.xlsx`: names 5 of 6 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `microgravity_porosity_surveys.xlsx`: names 5 of 6 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `microseismic_swarm_frames.sqlite`: names 5 of 6 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `ncgisd_karst_corridor_standard_2027.pdf`: names 4 of 6 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `northern_camps_fuel_deliveries_2026.txt`: names 5 of 6 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `piezometer_commissioning_bursts.ndjson`: names 5 of 6 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `seismic_array_calibration.json`: names 5 of 6 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **INFO** `piezometer_blowout_thresholds.json`: names 5 of 6 answer-set candidates; confirm it does not rank them on the decision question
- **INFO** `piezometer_uplift_2021_2026.csv`: names 5 of 6 answer-set candidates; confirm it does not rank them on the decision question

## 9 dates after the setting (INFO 1)
- **INFO** `-`: no --asof given, sweep skipped (pass the fiction's as-of date)

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 11 prompt gate (REVIEW 1)
- **REVIEW** `prompt.txt`: shell quota: question form 'which' at 33% of 3 prompts (cap 30%); second-sentence opener 'issue' at 33% of 3 prompts (cap 20%); deliverable set 'csv+xlsx' at 67% of 3 prompts (cap 35%); reword at the role level, not the verb

## 12 client quality check (INFO 2)
- **INFO** `-`: 11 usable files (10 or more required)
- **INFO** `-`: 4 file categories: database, document, spreadsheet, structured (2 or more required)

## 7 hidden content (clean)

## 8 column names (clean)


## Solver's-eye read

Isolated `leak-reader` audit (read-only on staged scratch pack `prompt.txt` + `target/` only; Pass 2 `leak.py` re-verified `0 LEAK` after applying four cosmetic packaging-realism polishes: chronological borehole ID sorting and depth-ordered washout placement, per-site seismic array terrain jitter with realistic `:MM:SS` episode timestamps, variable microgravity SE with actual annual drilled meters, and regional fuel tanker fleets):

### Questions 1 to 6
1. **A method or step announced.** none for analytical methods (HOW). `ncgisd_karst_corridor_standard_2027.pdf` pins only operational WHAT definitions (the 5 audited facilities, single-rig `#1` rule, administrative exclusions, Layer-1 unit/clock/QA-flag rules, and the Section 5 `R_i` combination identity). No file mentions 3D chord unfolding, continuous-time first-passage dynamics, or high-dimensional covariance spectral debiasing.
2. **Candidates already ranked.** none. All facility-indexed tables use static corridor/code order (`NCG-YK-01`..`NCG-BC-05`); `Porosity_Surveys` reports bulk porosity across all void sizes, not `V_c` (`D > 4.0 m`) or `R_i`.
3. **A helper-only artifact.** none. All 11 files serve authentic NCGISD regulatory, register, monitoring, calibration, or administrative functions.
4. **An answer leak.** none. No facility is singled out and no computed diagnostic or index figure appears in prose, headers, comments, or metadata.
5. **A filed sentence read literally.** Standard Sections 1-5 fix each graded quantity and population cleanly (`V_c` 3D spherical-equivalent `D > 4.0 m` over all `Borehole_Collar_Register` drilled lengths; `P_u` continuous-time "at any instant" 90-day exceedance under stationary 2021-2026 dynamics; `E_coh` mean per-episode total coherent variance summed across all 120 channels above local sensor noise; `R_i` multiplicative combination) with no unintended shortcut collapse.
6. **One thing.** none. Every component sits on disjoint primary archives and turns on multi-record quantitative modeling rather than a lookup, code, or planted catch.

### Realism and dates
All monitoring and administrative logs close on or before `2026-12-31 UTC`, workbook timestamps (`2027-01-04`, `2027-01-05`) and Standard issue date (`12 January 2027`) sit cleanly between archive close and filing date (`2027-01-18`), and zero library or template leftovers appear. Four minor cosmetic packaging tells noted on Pass 1 (borehole modulo-6 year/dip alternation and unsorted washouts, identical 120-ch coordinates and `:00:00Z` episode times, constant `0.12` microgravity SE, and round-robin tanker IDs) were polished cleanly in Pass 2 without altering any graded figure.

### REVIEW verdicts
1. `northern_camps_fuel_deliveries_2026.txt`: **harmless** (authentic 2026 winter camp fuel dispatch log; describes zero pack structure or methods).
2. `ncgisd_karst_corridor_standard_2027.pdf` (`120`, `4.0`): **harmless** (statutory array channel count and `4.0 m` diameter / `4.0%` baseline constants, not results).
3. `ncgisd_karst_corridor_standard_2027.pdf` (11 stump-paragraph domain nouns): **harmless** (ordinary geotechnical and regulatory vocabulary; zero analytical moves named).
4. `ncgisd_karst_corridor_standard_2027.pdf` (unit, clock, and QA-flag clauses): **harmless** (pins operational WHAT cleaning rules only; leaves all three Step 1-3 analytical methods silent).
5. Ranking-artifact REVIEW lines across all 9 listed pack files: **harmless** (raw monitoring, calibration, register, regulatory, or administrative records in corridor/code or chronological order; none ranks candidates on the decision).
6. `prompt.txt` (shell quota on `'which'`, `'issue'`, `'csv+xlsx'`): **harmless** (small-sample `N = 3` portfolio alert; zero content, method, or answer leaks).

**Overall: CLEAN**
