# leak check, task2

**Verdict: REVIEW.** 11 files read, 53 golden figures and 9 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: missed, histgbt, distinct, domain, chloride, disposition, borehole, transient, three-barrier, reflex, standard, frontier, routes, porewater, equilibrium, conversion, loading, result, rigorous, calibrated, cutoff, single, graded, advection-conduction, mobile-immobile

## 1 file names (REVIEW 1)
- **REVIEW** `compressor_acoustic_telemetry_log.txt`: a text file in the pack: confirm it is the organisation's own record (a thread, a log, a letter) and does not describe the data

## 3 answer figures in the pack (REVIEW 3)
- **REVIEW** `eddy_covariance_30min_fluxes_2022_2026.csv`: golden figure 0.1246 appears: ...30:00,UTC,EC-North,14.7659,114.97,10.5657,0.9111,-0.1246,0.534677,umol_CO2_m2_s ECF-F016E9CACB,2023-01-04T...
- **REVIEW** `eddy_covariance_30min_fluxes_2022_2026.csv`: golden figure 0.0205 appears: ...9:30:00,UTC,EC-North,6.3795,254.47,7.0693,0.5468,-0.0205,-0.394833,umol_CO2_m2_s ECF-EABD124BB0,2024-09-16...
- **REVIEW** `pampa_austral_storage_integrity_protocol_2027.pdf`: carries 7 of 7 distinctive words of the committed call: 'Tier 2: Hold at Phase-1 Injection Cap with Full Three-Barrier Remediation'

## 4 design-note vocabulary (REVIEW 1)
- **REVIEW** `pampa_austral_storage_integrity_protocol_2027.pdf`: 8 of 25 stump-paragraph terms appear (chloride, disposition, borehole, three-barrier, standard, porewater); read whether the document names the move

## 6 ranking artifacts (REVIEW 4)
- **REVIEW** `aquitard_borehole_thermometry_2018_2026.csv`: names 3 of 9 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `core_lithology_thermal_properties.xlsx`: names 3 of 9 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `pampa_austral_storage_integrity_protocol_2027.pdf`: names 6 of 9 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `surface_tower_metadata.json`: names 3 of 9 answer-set candidates beside numbers; confirm it does not rank them on the decision question

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 11 prompt gate (REVIEW 1)
- **REVIEW** `prompt.txt`: shell quota: question form 'whether' at 50% of 2 prompts (cap 30%); second-sentence opener 'regulatory' at 50% of 2 prompts (cap 20%); deliverable set 'csv+pptx+xlsx' at 50% of 2 prompts (cap 35%); reword at the role level, not the verb

## 12 client quality check (INFO 2)
- **INFO** `-`: 11 usable files (10 or more required)
- **INFO** `-`: 4 file categories: database, document, spreadsheet, structured (2 or more required)

## 2 author vocabulary (clean)

## 5 announcements (clean)

## 7 hidden content (clean)

## 8 column names (clean)

## 9 dates after the setting (clean)

## Solver's-eye read

Isolated `leak-reader` audit (read-only scratch copy of `prompt.txt` and `target/`, zero access to generator or answer): **CLEAN** across all six leak questions (zero methods or mechanisms announced, zero candidates ranked or favored, zero helper/README artifacts, zero answer leaks, zero single-fact shortcuts, zero hidden content or post-setting dates).

Review rulings on all mechanical `REVIEW` lines:
- `compressor_acoustic_telemetry_log.txt`: **harmless** (authentic injection-pad mechanical maintenance log; contains no dataset descriptions or containment metrics).
- `eddy_covariance_30min_fluxes_2022_2026.csv` (`0.0205`, `0.1246`): **harmless** (coincidental 4-decimal `stability_z_over_l` sensor values across 9,600 rows).
- `pampa_austral_storage_integrity_protocol_2027.pdf` (tier text and domain nouns): **harmless** (statutory four-tier disposition schedule listing all four tiers symmetrically and standard geological nouns; leaves every estimation method, physical mechanism, and diagnostic check 100% silent).
- `aquitard_borehole_thermometry_2018_2026.csv`, `core_lithology_thermal_properties.xlsx`, `pampa_austral_storage_integrity_protocol_2027.pdf`, `surface_tower_metadata.json` (candidate names beside numbers): **harmless** (raw sensor logs, stratigraphic tables, statutory weights/areas, and tower metadata; zero ranking on the decision question).
- `prompt.txt` (`shell quota`): **harmless** (repo-level small-sample denominator of 2 prompts; prompt passes voice, length, ASCII, and zero-method checks).

All physical realism improvements noted by the reader (Austral summer soil-temperature phase, astronomical CLST/UTC daylight alignment, zero duplicate timestamps or ID collisions, unclipped chloride and wind tails, staggered campaign dates, varied well screens, and `20 m to 225 m` TVD wording) were implemented in the final rebuild and verified in `generator/checks.py` (`30/30 PASS`).
