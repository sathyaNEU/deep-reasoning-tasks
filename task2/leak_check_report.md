# leak check, task2

**Verdict: REVIEW.** 11 files read, 46 golden figures and 1 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: missed, result, directive, reflex, resistivities, variant, spread, missing, zarrouk, hankel, rigorous, standard, hurried, graded, intake, shortcut, primary, closure, layer-, dc-ves, coupled, deployment, lambda, rouse-einstein, sediment

## 1 file names (REVIEW 1)
- **REVIEW** `alpine_access_road_avalanche_log_2026.txt`: a text file in the pack: confirm it is the organisation's own record (a thread, a log, a letter) and does not describe the data

## 3 answer figures in the pack (REVIEW 4)
- **REVIEW** `cantonal_alpine_dam_anomaly_directive_2027.pdf`: golden figure 0.02 appears: ...the statutory suspended-load lower boundary z_a = 0.02 H to the water surface H, evaluated across the 3...
- **REVIEW** `crest_dc_ves_soundings_2021_2026.csv`: golden figure 157.92 appears: ...1,Gomsgrat,2022-09-16,197.7,17.147,1.715,266.6097,157.92,136.5436,,RAW_VI_QUADRIPOLE VES-429-0623-R1,Gomsg...
- **REVIEW** `crest_dc_ves_soundings_2021_2026.csv`: golden figure 109.36 appears: ...,Turtmannalp,2023-06-04,230.6,3.379,0.338,52.5315,109.36,203.0220,97.521,DIRECT_OHM_M VES-412-0884-R3,Turt...
- **REVIEW** `crest_dc_ves_soundings_2021_2026.csv`: golden figure 172.79 appears: ...omsgrat,2025-05-24,245.3,130.600,13.060,2030.9609,172.79,6.9756,,RAW_VI_QUADRIPOLE VES-429-1604-R5,Gomsgra...

## 4 design-note vocabulary (REVIEW 1)
- **REVIEW** `cantonal_alpine_dam_anomaly_directive_2027.pdf`: 7 of 25 stump-paragraph terms appear (directive, standard, intake, coupled, deployment, lambda); read whether the document names the move

## 5 announcements (REVIEW 1)
- **REVIEW** `cantonal_alpine_dam_anomaly_directive_2027.pdf`: Continuous optical-backscatter stations reporting in FNU must be converted to gravimetric concentration (mg/L) via C_mg_L = slope * FNU + intercept using station calibration certificates, local Swiss CET/CEST timestamps must be harmonized to UTC, and flagged f

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 11 prompt gate (REVIEW 1)
- **REVIEW** `prompt.txt`: shell quota: question form 'where' at 50% of 2 prompts (cap 30%); second-sentence opener 'prepare' at 50% of 2 prompts (cap 20%); deliverable set 'csv+pptx+xlsx' at 50% of 2 prompts (cap 35%); reword at the role level, not the verb

## 12 client quality check (INFO 2)
- **INFO** `-`: 11 usable files (10 or more required)
- **INFO** `-`: 4 file categories: database, document, spreadsheet, structured (2 or more required)

## 2 author vocabulary (clean)

## 6 ranking artifacts (clean)

## 7 hidden content (clean)

## 8 column names (clean)

## 9 dates after the setting (clean)

## Solver's-eye read

Isolated `leak-reader` audit (`Overall: CLEAN`, read-only on staged scratch pack `prompt.txt` + `target/` only; Pass 2 `leak.py` re-verified `0 LEAK` after 6 domain-realism improvements):

- `1 file names`: `alpine_access_road_avalanche_log_2026.txt` -> **harmless** (authentic cantonal winter road-clearance and avalanche-control log; describes zero dataset structure, methods, or answers; explicitly excluded under Directive Section 1).
- `3 answer figures in the pack`: `0.02` in `cantonal_alpine_dam_anomaly_directive_2027.pdf` (`z_a = 0.02 H` statutory lower integration boundary) and coincidental current/voltage values (`157.92`, `109.36`, `172.79`) in `crest_dc_ves_soundings_2021_2026.csv` -> **harmless** (pinned physical boundary constant and unrelated raw instrument readings on non-matching facilities).
- `4 design-note vocabulary`: ordinary domain nouns (`directive`, `standard`, `intake`, `coupled`, `deployment`, `lambda`) in `cantonal_alpine_dam_anomaly_directive_2027.pdf` -> **harmless** (zero methodology or analytical-move names appear anywhere in the pack).
- `5 announcements`: unit-conversion and timestamp-alignment clauses in `cantonal_alpine_dam_anomaly_directive_2027.pdf` -> **harmless** (pins operational WHAT cleaning rules only; leaves all three Step 1-3 analytical methods 100% silent).
- `11 prompt gate`: shell-quota `WARN` at small corpus count (`N = 2` prompts) -> **harmless** (no leaks, no method tells, plain 399-char ASCII question-first prompt).

**Overall: CLEAN**
