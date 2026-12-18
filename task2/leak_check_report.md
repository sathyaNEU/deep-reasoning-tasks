# leak check, task2

**Verdict: REVIEW.** 12 files read, 67 golden figures and 7 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: causal, missed, operational, standard, facilities, statutory, schedule, dissolved, seepage, mitigation, silica, dispatch, shifts, proximal, spread, stagnation, telemetry, residual, invariance, independent, histgbt, result, section, structural, downstream

## 1 file names (REVIEW 1)
- **REVIEW** `river_lock_maintenance_log_2026.txt`: a text file in the pack: confirm it is the organisation's own record (a thread, a log, a letter) and does not describe the data

## 3 answer figures in the pack (REVIEW 5)
- **REVIEW** `reference_catchment_daily_telemetry_2021_2026.csv`: golden figure 10.6379 appears: ...ASS REFREC-007773,REF-04,2023-12-15 17:00:00,AEDT,10.6379,1.1030,22.177,6.8922,0.4771,619.889,28.0963,29.55...
- **REVIEW** `reference_catchment_daily_telemetry_2021_2026.csv`: golden figure 17.3029 appears: ...ASS REFREC-003927,REF-02,2025-08-04 16:00:00,AEST,17.3029,5.5898,9.965,7.5448,0.3370,478.556,27.8817,0.0265...
- **REVIEW** `reference_catchment_daily_telemetry_2021_2026.csv`: golden figure 16.8239 appears: ...ASS REFREC-013534,REF-07,2021-06-30 16:00:00,AEST,16.8239,3.2679,12.389,7.1853,0.4234,429.426,28.2390,22.37...
- **REVIEW** `reference_catchment_daily_telemetry_2021_2026.csv`: golden figure 8.6004 appears: ...PASS REFREC-005741,REF-03,2024-06-24 06:00:00,UTC,8.6004,2.5787,11.752,7.7554,0.5247,425.636,24.9033,22.11...
- **REVIEW** `mmbeic_compliance_order_2027.pdf`: carries 4 of 4 distinctive words of the committed call: 'Diffuse ambient excess load (`D_amb_i`, t/yr):'

## 4 design-note vocabulary (REVIEW 1)
- **REVIEW** `mmbeic_compliance_order_2027.pdf`: 14 of 25 stump-paragraph terms appear (causal, operational, standard, facilities, statutory, schedule); read whether the document names the move

## 5 announcements (REVIEW 1)
- **REVIEW** `mmbeic_compliance_order_2027.pdf`: Quality-assurance flagged records marked SENSOR_DRIFT, MAINT_BYPASS, or SENSOR_FAULT must be excluded prior to calculation.

## 6 ranking artifacts (REVIEW 4, INFO 1)
- **REVIEW** `basin_facility_register.tsv`: names 5 of 7 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `corridor_reach_telemetry_2026.ndjson`: names 5 of 7 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `mmbeic_compliance_order_2027.pdf`: names 6 of 7 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `surge_mitigation_episodes_2021_2026.sqlite`: names 5 of 7 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **INFO** `basin_monitoring_station_metadata.xml`: names 5 of 7 answer-set candidates; confirm it does not rank them on the decision question

## 8 column names (REVIEW 2)
- **REVIEW** `facility_shift_seepage_2019_2026.csv`: columns a generator names and an organisation does not: ambient_temp_c, qa_flag
- **REVIEW** `reference_catchment_daily_telemetry_2021_2026.csv`: columns a generator names and an organisation does not: water_temp_c, qa_flag

## 9 dates after the setting (INFO 1)
- **INFO** `-`: no --asof given, sweep skipped (pass the fiction's as-of date)

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 11 prompt gate (REVIEW 1)
- **REVIEW** `prompt.txt`: shell quota: question form 'what' at 33% of 3 prompts (cap 30%); second-sentence opener 'the' at 33% of 3 prompts (cap 20%); deliverable set 'csv+pptx+xlsx' at 67% of 3 prompts (cap 35%); reword at the role level, not the verb

## 12 client quality check (INFO 2)
- **INFO** `-`: 12 usable files (10 or more required)
- **INFO** `-`: 4 file categories: database, document, spreadsheet, structured (2 or more required)

## 2 author vocabulary (clean)

## 7 hidden content (clean)


## Solver's-eye read

### Questions 1 to 6

1. **A method or step announced:** No analytical or statistical estimation method is announced anywhere in `prompt.txt` or the 12 shipped files. Only statutory data standardization, QA exclusion, record scope, windows, populations, and algebraic definitions are stated in `mmbeic_compliance_order_2027.pdf`:
   - Section 1 (p. 1): `"Prior to compliance estimation, monitoring records must be aligned to UTC (converting AEST as UTC+10 and AEDT as UTC+11), trace dissolved solute concentrations reported in mg/L must be converted to ug/L (1 mg/L = 1,000 ug/L), perimeter seepage loads reported in pounds (lbs) must be converted to kilograms (1 lb = 0.45359237 kg), and breakthrough escape values reported as decimal fractions must be expressed as percentages (fraction x 100). Quality-assurance flagged records marked SENSOR_DRIFT, MAINT_BYPASS, or SENSOR_FAULT must be excluded prior to calculation."`
   - Section 1 (p. 1): `"Only industrial corridor and basin water-quality, operational seepage, energy-dispatch, and surge-mitigation monitoring records enter compliance calculations; unrelated administrative and non-industrial basin records are outside the scope of this Order."` (Note: naming `"energy-dispatch"` clarifies admissibility of `nem_regional_dispatch_2019_2026.tsv` while excluding non-industrial irrigation and navigation-lock files, without hinting at how energy-dispatch or geochemistry records enter estimation.)
   - Sections 2 to 4 (p. 1) state target windows and business estimands only (`2026` corridor vs `2021-2026` reference catchments; `2019-2026` shifts standardized to `730` shifts/year; `2021-2026` four-week surge episodes under continuous weeks 1 to 4 mitigation) while leaving all modeling choices silent.
2. **Candidates already ranked:** none. Every file referencing the five audited facilities lists them in canonical station-code order (`MMB-NS-01` through `MMB-VI-05`) beside statutory constants or raw observations, with no scores or curtailment rankings.
3. **A helper-only artifact:** none. All 12 files match plausible MMBEIC regulatory, monitoring, geochemistry, NEM dispatch, logger-fleet configuration (`monitoring_logger_config_2026.json`), asset-calibration (`basin_monitoring_station_metadata.xml`), irrigation, or navigation-lock records; none is an analyst README, data dictionary, or cheat sheet.
4. **An answer leak:** none. No curtailment cap determination, break-even percentage, component load (`D_amb_i`, `F_0_i`), residual escape (`r_res_i`), net discharge, or headroom figure appears in any shipped file.
5. **A filed sentence read literally:** All statutory formulas and population pins in `mmbeic_compliance_order_2027.pdf` read cleanly with no literal-reading trap:
   - Section 1 (p. 1): `"All basin monitoring archives close at 2026-12-31 23:59:59 UTC."` and `"Quality-assurance flagged records marked SENSOR_DRIFT, MAINT_BYPASS, or SENSOR_FAULT must be excluded prior to calculation."` Literal result: restricts every table to `<= 2026-12-31 23:59:59 UTC` and `qa_flag == 'PASS'` after UTC and unit harmonization.
   - Section 2 (p. 1): `"For each audited corridor reach i, diffuse ambient excess load is defined as D_amb_i = Delta_i * Q_ann_i * 0.001 (tonnes/year), where Q_ann_i (GL/year) is the facility's statutory annual corridor discharge recorded in the basin facility register (1 ug/L over 1 GL equals 0.001 tonnes), and Delta_i (ug/L) is the 2026 calendar-year mean excess dissolved solute concentration attributable to corridor activity above the natural catchment background expected under that reach's observed 2026 catchment hydrology and ambient stream conditions, referenced to the twelve unimpacted basin monitoring catchments (2021-2026)."` Literal result: fixes `Delta_i` over valid 2026 corridor observations relative to natural background expected under those observed 2026 reach conditions, scaled by register `Q_ann_i * 0.001`.
   - Section 3 (p. 1): `"For each audited facility i, annual unmitigated operational fugitive load is defined as F_0_i = beta_i * A_bar_i * 730 / 1000 (tonnes/year), where A_bar_i (tonnes/shift) is the facility's mean industrial throughput across all valid 2019-2026 twelve-hour shifts standardized to 730 shifts per 365-day year, and beta_i (kg/tonne) is the causal marginal perimeter seepage load generated per additional tonne of facility throughput across the 2019-2026 archive, isolated from concurrent regional meteorological and ambient environmental conditions."` Literal result: fixes `A_bar_i` as mean valid 2019 to 2026 shift throughput scaled by `730 / 1000` (365-day standardization) and `beta_i` as the causal marginal seepage slope over 2019 to 2026.
   - Section 4 (p. 1): `"For each audited facility i, r_res_i (%) is defined as the expected post-episode breakthrough escape percentage across the facility's 2021-2026 four-week surge-episode population under a statutory operating policy enforcing continuous surge mitigation across weeks 1, 2, 3, and 4 of each episode."` Literal result: fixes `r_res_i` as the counterfactual population mean escape (%) under continuous mitigation `(1, 1, 1, 1)` across each facility's valid 2021 to 2026 episodes.
   - Section 5 (p. 2): `"L_net_i(c_i) = (r_res_i / 100) * (D_amb_i + (1 - c_i / 100) * F_0_i) <= L_cap_i"`, `"c_req_i = 100 * (1 - ((L_cap_i / (r_res_i / 100)) - D_amb_i) / F_0_i)"`, `"Each facility shall be assigned the minimum discrete statutory curtailment notch from the ordered schedule {0% Cap, 10% Cap, 20% Cap, 30% Cap, 40% Cap, 50% Cap, Full Suspension} satisfying L_net_i(c*_i) <= L_cap_i (assigning Full Suspension only if L_net_i(50%) strictly exceeds L_cap_i). Post-curtailment compliance headroom is defined as headroom_i = L_cap_i - L_net_i(c*_i) (tonnes/year)."` Literal result: fixes unrounded algebraic combination, unclipped `c_req_i`, discrete notch `c*_i`, and `headroom_i`.
6. **One thing:** None. No single file, sentence, column, or built-in pattern makes most of the prompt routine. Each of the three upstream components (`D_amb_i` on reference/corridor hydrology and water chemistry, `F_0_i` on shift seepage with NEM dispatch and silica geochemistry, and `r_res_i` on four-week longitudinal surge episodes) turns on multi-record statistical/causal analysis rather than reading a single field, unit, QA code, or planted trick. Only the final statutory combination against `L_cap_i` follows Section 5's stated algebraic schedule, and its discrete curtailment calls depend entirely on the three independent analytical estimates.

### Realism and dates

Pass 3 fixes verified clean with no impossible timestamps, no post-close dates (all telemetry, dispatch, silica, calibration, and lock-log timestamps are `<= 2026-12-31`, preceding the `22 January 2027` Order issue date), no negative physical quantities, and no template leftovers:
- **QA symmetry:** In `reference_catchment_daily_telemetry_2021_2026.csv`, `SENSOR_DRIFT` (`n=400`) matches `PASS` (`n=26,292`) closely across all 7 hydrological/ambient covariates (`flow_m3s` 19.28 vs 18.56, `water_temp_c` 16.46 vs 16.52, `specific_conductance_us_cm` 519.11 vs 519.24, `optical_a254_abs` 29.66 vs 29.70) while spiking only `solute_conc` (93.96 vs 27.64 ug/L).
- **NEM spot-price coherence:** `nem_regional_dispatch_2019_2026.tsv` shares identical `regional_spot_aud_mwh` across all facilities in the same `(nem_region, dispatch_utc)` (`NSW1` across `MMB-NS-01/02/03`, `VIC1` across `MMB-VI-04/05`; 0 mismatches) while facility `scheduled_dispatch_mw` varies individually.
- **SQLite onset spacing:** `surge_mitigation_episodes_2021_2026.sqlite` has strictly non-overlapping intra-subcell onset gaps of `{29, 30, 31, 32}` days across `2021-01-04` to `2026-10-28`, so every 4-week episode completes prior to `2026-12-31`.
- **Silica assays and logger metadata:** `basin_silica_geochemistry_2019_2026.xlsx` uses ISO-week batch IDs (`GEO-2019-W01`, etc.) with strictly positive values (`6.54` to `56.18` mg/L); `monitoring_logger_config_2026.json` firmware revisions vary monotonically with `install_year` (`2018: 4.2.5`, `2019: 4.2.8`, `2020: 4.3.1`); `basin_monitoring_station_metadata.xml` uses real instruments (`YSI EXO3 Multi-Parameter`, `s::can spectro::lyser V3`) and H2 2026 calibration dates (`2026-07-12` to `2026-12-04`).
- **Australian water-year and Southern Hemisphere realism:** `basin_irrigation_allocations_2026.xlsx` uses authentic July-to-June water-year quarters (`2025-26 Q3/Q4`, `2026-27 Q1/Q2`), July 1 seasonal determination resets, and state-accurate entitlement classes (NSW General/High Security vs VIC High/Low Reliability); stream/air temperatures, winter-spring high flows, Murray River lockage traffic (`Locks 7 to 11, 15`), coordinates, and first-Sunday-of-April/October AEST/AEDT DST transitions across 2019, 2021, and 2026 are all consistent with southeastern Australia.
- **Minor non-blocking synthetic texture notes:** (a) Victorian facilities `MMB-VI-04` and `MMB-VI-05` report `seepage_unit = lbs` in metric Australia (plausible only as legacy US-vendor integrator defaults for Layer-1 unit conversion); (b) all 5 facilities have identically `30` subcells and `2,100` `PASS` episodes (`70` per subcell) with onset gaps strictly uniform on `{29, 30, 31, 32}` days ending `2026-10-28`, and `basin_silica_geochemistry_2019_2026.xlsx` has unbroken 12-hour sampling (`29,220` rows, zero gaps) across 8 years. None of these leaks a method or creates an impossible value.

### REVIEW verdicts

- `river_lock_maintenance_log_2026.txt` (navigation lock register): **harmless** (routine MMBEIC navigation-assets maintenance log for Murray River Locks 7 to 11 and 15; never references the 5 audited facilities or describes any compliance dataset).
- `reference_catchment_daily_telemetry_2021_2026.csv` (4 incidental float collisions `10.6379`, `16.8239`, `17.3029`, `8.6004` in `flow_m3s`): **harmless** (ordinary daily streamflow values in m^3/s inside a 26,692-row unimpacted catchment telemetry table; purely coincidental float matches with unrelated physical units).
- `mmbeic_compliance_order_2027.pdf` (phrase `'Diffuse ambient excess load (D_amb_i, tonnes/year)'` and 12 general domain terms): **harmless** (standard regulatory nomenclature in MMBEIC's governing compliance order needed to define statutory discharge terms and estimands without revealing any estimation method).
- `mmbeic_compliance_order_2027.pdf` (`'Quality-assurance flagged records marked SENSOR_DRIFT, MAINT_BYPASS, or SENSOR_FAULT must be excluded prior to calculation.'`): **harmless** (routine statutory data-hygiene rule in Section 1 pinning exclusion of logged sensor/maintenance fault codes prior to calculation).
- `basin_facility_register.tsv`, `corridor_reach_telemetry_2026.ndjson`, `mmbeic_compliance_order_2027.pdf`, `surge_mitigation_episodes_2021_2026.sqlite` (naming the 5 facilities beside numbers): **harmless** (core operational and statutory records ordered strictly by station code `MMB-NS-01` to `MMB-VI-05` beside permit constants, coordinates, hardware years, or raw observations; none ranks or scores facilities on the curtailment decision).
- `facility_shift_seepage_2019_2026.csv` and `reference_catchment_daily_telemetry_2021_2026.csv` (column names `ambient_temp_c`, `water_temp_c`, `qa_flag`): **harmless** (standard environmental telemetry schema names for air temperature, water temperature, and automated QA status).
- `prompt.txt` (shell quota notice): **harmless** (the 425-character prompt states only the 2027 throughput curtailment question and operational use of each deliverable; it leaks no method, step, column, file, or answer).

**Overall:** CLEAN
