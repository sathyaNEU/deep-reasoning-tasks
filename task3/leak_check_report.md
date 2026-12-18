# leak check, task3

**Verdict: REVIEW.** 12 files read, 75 golden figures and 5 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: missed, compound-poisson, reflex, linear, incident, severity, statistical, cutoff, sentinel-stream, excess, rotated, validation, refuted, rigorous, standard, generous, result, alderbrook, policy, noncausal, sqlite, shortcut, manova, rd-cumulant, invariant

## 3 answer figures in the pack (REVIEW 2)
- **REVIEW** `legacy_feature_drift_notes.tsv`: golden figure 0.0097 appears: ...0.0119 0.44 v24-retired 2024-Q2 v24_tok_8 0.0553 0.0097 0.23 v24-retired 2024-Q2 v24_tok_9 0.0267 0.1010...
- **REVIEW** `legacy_feature_drift_notes.tsv`: golden figure 0.0051 appears: ...0.0673 0.31 v24-retired 2024-Q1 v24_tok_1 0.0538 0.0051 0.38 v24-retired 2024-Q1 v24_tok_2 0.0385 0.0111...

## 4 design-note vocabulary (REVIEW 1)
- **REVIEW** `alderbrook_q3_2027_release_policy.pdf`: 9 of 25 stump-paragraph terms appear (incident, severity, statistical, cutoff, sentinel-stream, excess); read whether the document names the move

## 9 dates after the setting (REVIEW 2)
- **REVIEW** `cluster_capacity_schedules.tsv`: 12 ISO dates after 2027-06-30, e.g. 2027-09-30
- **REVIEW** `model_registry_metadata.json`: 2 ISO dates after 2027-06-30, e.g. 2027-07-01, 2027-09-30

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 11 prompt gate (REVIEW 1)
- **REVIEW** `prompt.txt`: shell quota: question form 'which' at 67% of 3 prompts (cap 30%); second-sentence opener 'the' at 33% of 3 prompts (cap 20%); deliverable set 'csv+xlsx' at 67% of 3 prompts (cap 35%); reword at the role level, not the verb

## 12 client quality check (INFO 2)
- **INFO** `-`: 12 usable files (10 or more required)
- **INFO** `-`: 4 file categories: database, document, spreadsheet, structured (2 or more required)

## 1 file names (clean)

## 2 author vocabulary (clean)

## 5 announcements (clean)

## 6 ranking artifacts (clean)

## 7 hidden content (clean)

## 8 column names (clean)

## Solver's-eye read

### Questions 1 to 6

1. **A method or step announced.** No statistical or analytical modeling method is announced anywhere in `prompt.txt` or `target/`. The governing policy pins only scope, target estimands, record-eligibility/hygiene rules, and a general validity standard:
   - `alderbrook_q3_2027_release_policy.pdf` (§1): "Certification applies exclusively to pipelines designated with active production status in the platform registry as of 30 June 2027: Pulse-Nowcast, Strata-Batch, and Sentinel-Stream."
   - `alderbrook_q3_2027_release_policy.pdf` (§2): "Each production pipeline is evaluated independently with no cross-pipeline pooling or netting. Expected quarterly tail-breach exposure E_m (in USD) for Q3 2027 is defined by the multiplicative identity E_m = P_m x L_m x N_m... Unrounded double precision is carried through the exposure product before tier comparison."
   - `alderbrook_q3_2027_release_policy.pdf` (§3): "Queue-pressure telemetry is archived in UTC epoch timestamps and must be aligned to Pacific Time (America/Los_Angeles) operating dates prior to modeling. On 1 January 2024 the telemetry collector changed its reporting unit scale; all pre-2024 observations must be converted to the uniform post-2024 scale using the published registry divisor and adjusted by subtracting each pipeline's scheduled cluster capacity baseline for the corresponding operating date."
   - `alderbrook_q3_2027_release_policy.pdf` (§4): "Only finalized settled billing records (excluding voided reversals) matched to the current ratified shift arrival-rate schedule are eligible for certification."
   - `alderbrook_q3_2027_release_policy.pdf` (§5): "only ratified checkpoints are eligible for certification. The pre-release Q3 2027 unlabeled shadow workload stream underwent an object payload schema upgrade on 15 June 2027; records captured before and after the schema upgrade must be conformed into a single unified feature and score stream prior to estimating Q3 2027 workload composition."
   - `alderbrook_q3_2027_release_policy.pdf` (§6): "Every estimator submitted for Q3 2027 SLA certification must demonstrate observable distributional closure across all available operational archives rather than relying solely on single-table summaries or in-sample fit without cross-archive verification."
   - None of these passages names a model family, estimator, or statistical procedure.

2. **Candidates already ranked.** none

3. **A helper-only artifact.** none (`model_registry_metadata.json` consolidates the archive eligibility and migration flags alongside pipeline statuses, thresholds, and deductibles, functioning as the platform registry explicitly referenced by `Policy-OPS-2027-04`).

4. **An answer leak.** none

5. **A filed sentence read literally.** Five definitional passages in `alderbrook_q3_2027_release_policy.pdf` fix scope and target estimands literally without leaking any modeling shortcut:
   - §1: restricts graded tier assignments to the 3 active production pipelines (`Pulse-Nowcast`, `Strata-Batch`, `Sentinel-Stream`) and excludes staging pipelines.
   - §2 and Table 1: fixes per-pipeline multiplicative combination `E_m = P_m x L_m x N_m` in unrounded double precision and exact half-open tier intervals (`< 180,000`, `180,000 inclusive to 420,000 exclusive`, `>= 420,000`).
   - §3: fixes the 5-day Pacific Time window (`1 July 2027 through 5 July 2027`), exact saturation thresholds (`3.85`, `3.60`, `3.90`), UTC-to-PT alignment, and `(raw_queue_pressure / divisor) - scheduled_capacity_baseline` normalization.
   - §4: fixes the single-incident excess-loss estimand `E[max(X_m - d_m, 0)]`, exact per-incident deductibles (`USD 2,000`, `USD 2,250`, `USD 8,050`), and filtering to `settlement_status = 'settled'` joined to `rate_version = 'ratified_v2'`.
   - §5: fixes `V_q3 * sum(w_k * pi_k)` with weights `(0.00, 0.25, 1.00, 3.50)` on `ratified` historical benchmarks (`2024-H1` through `2026-H2`) and conformed v1/v2 shadow stream payloads.

6. **One thing.** none. No single file, sentence, column, or planted pattern makes the task routine. Each component turns on substantive statistical analysis across disjoint archives rather than a lookup, code catch, or stated recipe.

### Realism and dates

- **As-of cut-off compliance:** All historical observations respect the `2027-06-30` PT cut-off across all 12 files (`queue_pressure_telemetry_2023_2027.csv` ends `2027-06-30` PT, `recovery_settlement_batches.csv` ends `2027-06-30T19:22:30Z`, `shift_incident_rates.sqlite` ends `2027-06-30T23:15:00Z`, `classifier_benchmark_history.csv` ends `2026-12-30`, `q3_2027_shadow_stream.jsonl` ends `2027-06-30T22:47:33Z`, distractors all on or before `2027-06-28`).
- **Minor archive texture notes:** `queue_pressure_telemetry_2023_2027.csv` begins `2022-01-06` PT (matching the `2022-01-01` capacity schedule start), and automated settlement batch windows total `12,000` settled shifts per production pipeline; neither is a leak or impossibility.
- **Formatting and visual realism:** `alderbrook_q3_2027_release_policy.pdf` renders cleanly as a two-page operational policy with no template leftovers or hidden text; distractor archives have realistic operational values and date ranges.

### REVIEW verdicts

1. `legacy_feature_drift_notes.tsv` (`0.0051` in `ks_stat`, `2024-Q1 v24_tok_1`): **harmless**. Incidental 4-decimal KS statistic for a retired legacy feature in a non-pipeline monitoring table.
2. `legacy_feature_drift_notes.tsv` (`0.0097` in `ks_stat`, `2024-Q2 v24_tok_8`): **harmless**. Incidental 4-decimal KS statistic for a retired legacy feature with no link to any production pipeline or Q3 2027 figure.
3. `alderbrook_q3_2027_release_policy.pdf` (9 of 25 design-note vocabulary terms): **harmless**. Ordinary domain and policy terms (`incident`, `severity`, `statistical`, `cutoff`, `sentinel-stream`, `excess`); zero analytical methods or moves are named.
4. `cluster_capacity_schedules.tsv` (12 ISO dates after `2027-06-30`, e.g., `2027-09-30`): **harmless**. Forward-published capacity schedule `effective_end_pt` dates covering Q3 2027.
5. `model_registry_metadata.json` (2 ISO dates after `2027-06-30`, e.g., `2027-07-01`, `2027-09-30`): **harmless**. Explicit declaration of the forward Q3 2027 certification window (`q3_2027_window_pt`).
6. `prompt.txt` (shell quota WARN): **harmless**. Purely a corpus-variety shell warning; the 387-character prompt leaks nothing analytical.
