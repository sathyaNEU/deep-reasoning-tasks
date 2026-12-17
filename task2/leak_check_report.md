# leak check, task2

**Verdict: REVIEW.** 12 files read, 37 golden figures and 4 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: tensor, physical, borehole, flashing, graded, missed, golden, strain, spatial, surface, deviatoric, sqlite, kriging, single, arithmetic, compliance, octahedral, horizontal, nested, closure, leaves, protocol, modeling, microstrain, scalar

## 1 file names (REVIEW 1)
- **REVIEW** `seismic_station_maintenance_log.txt`: a text file in the pack: confirm it is the organisation's own record (a thread, a log, a letter) and does not describe the data

## 4 design-note vocabulary (REVIEW 2)
- **REVIEW** `caprock_integrity_protocol_2027.pdf`: 12 of 25 stump-paragraph terms appear (tensor, physical, borehole, strain, surface, deviatoric); read whether the document names the move
- **REVIEW** `operating_plan_notice_2027.pdf`: 3 of 25 stump-paragraph terms appear (borehole, strain, surface); read whether the document names the move

## 6 ranking artifacts (REVIEW 8)
- **REVIEW** `aquifer_water_chemistry_2023_2026.csv`: names 4 of 4 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `borehole_strain_telemetry.ndjson`: names 4 of 4 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `borehole_survey_orientations.xml`: names 4 of 4 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `caprock_integrity_protocol_2027.pdf`: names 4 of 4 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `compliance_grid_registry.sqlite`: names 4 of 4 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `endmember_reference_assays.xlsx`: names 4 of 4 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `surface_heatflux_surveys.csv`: names 4 of 4 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `weirbox_enthalpy_logs.tsv`: names 4 of 4 answer-set candidates beside numbers; confirm it does not rank them on the decision question

## 8 column names (REVIEW 2)
- **REVIEW** `aquifer_water_chemistry_2023_2026.csv`: columns a generator names and an organisation does not: weir_temp_c
- **REVIEW** `weirbox_enthalpy_logs.tsv`: columns a generator names and an organisation does not: weir_temp_c

## 9 dates after the setting (REVIEW 1)
- **REVIEW** `caprock_integrity_protocol_2027.pdf`: 2 ISO dates after 2026-12-31, e.g. 2027-07-01

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 11 prompt gate (REVIEW 1)
- **REVIEW** `prompt.txt`: shell quota: question form 'which' at 50% of 2 prompts (cap 30%); second-sentence opener 'dispatch' at 50% of 2 prompts (cap 20%); deliverable set 'csv+pptx+xlsx' at 50% of 2 prompts (cap 35%); reword at the role level, not the verb

## 12 client quality check (INFO 2)
- **INFO** `-`: 12 usable files (10 or more required)
- **INFO** `-`: 4 file categories: database, document, spreadsheet, structured (2 or more required)

## 2 author vocabulary (clean)

## 3 answer figures in the pack (clean)

## 5 announcements (clean)

## 7 hidden content (clean)


## Solver's-eye read

### Verdict: CLEAN (no leaks found)

### Questions 1 to 6

1. **A method or step announced:** none. No statistical, geostatistical, geochemical inversion, or regression method is named anywhere. `caprock_integrity_protocol_2027.pdf` pins only operational/metrological WHAT rules (Section 3.1 `<2%` probe repeatability and 400 m arithmetic block support; Section 3.2 physical consistency with field discharge fluid-state records; Section 3.3 removal of annual shallow-soil thermoelastic cycles) and `borehole_survey_orientations.xml`, `compliance_grid_registry.sqlite`, and `endmember_reference_assays.xlsx` pin only coordinate/unit sign conventions.
2. **Candidates already ranked:** none.
3. **A helper-only artifact:** none.
4. **An answer leak:** none.
5. **A filed sentence read literally:** all pinned rules in `caprock_integrity_protocol_2027.pdf` and `operating_plan_notice_2027.pdf` execute literally to the statutory WHAT definitions (400 m block support, pre-flash mass fraction, 3D octahedral deviatoric shear, `Phi_i > 1.00`, `2027-07-01` midpoint).
6. **One thing:** none. Each of the three streams turns on genuine multi-record physical inverse modeling rather than reading a field or following a stated procedure.

### Realism and dates

High authenticity across all 12 files (Waikato NZTM2000 coordinates, `+22.4 deg East` magnetic declination, authentic conservative tracers, realistic NZ labs and contractors). All monitoring records and metadata timestamps sit on or before `2026-12-31`; post-2026 dates refer strictly to the 2027 forward target window.

### REVIEW verdicts

- `seismic_station_maintenance_log.txt`: harmless (authentic surface seismometer field maintenance log; describes no data and hints at no method).
- `caprock_integrity_protocol_2027.pdf` and `operating_plan_notice_2027.pdf`: harmless (statutory WHAT definitions only; post-2026 dates are strictly the 2027 forward season).
- `aquifer_water_chemistry_2023_2026.csv` and `weirbox_enthalpy_logs.tsv`: harmless (`weir_temp_c` is authentic atmospheric weir-box telemetry; zero compartment ranking).
