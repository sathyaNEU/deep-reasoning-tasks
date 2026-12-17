# leak check, task3

**Verdict: REVIEW.** 12 files read, 32 golden figures and 6 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: missed, reflex, severity, rigorous, cutoff, target, causal, gaussian, weighting, closure, chains, policy, posterior, statistical, standard, generous, laplace, covariate-shift, log-likelihood, classifier, result, alderbrook, release, linear, bayesian

## 4 design-note vocabulary (REVIEW 1)
- **REVIEW** `alderbrook_q3_2027_release_policy.pdf`: 11 of 25 stump-paragraph terms appear (severity, cutoff, target, closure, policy, posterior); read whether the document names the move

## 9 dates after the setting (REVIEW 2)
- **REVIEW** `cluster_capacity_schedules.tsv`: 12 ISO dates after 2027-06-30, e.g. 2027-09-30
- **REVIEW** `model_registry_metadata.json`: 2 ISO dates after 2027-06-30, e.g. 2027-07-01, 2027-09-30

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 11 prompt gate (REVIEW 1)
- **REVIEW** `prompt.txt`: shell quota: question form 'what' at 33% of 3 prompts (cap 30%); second-sentence opener 'a' at 33% of 3 prompts (cap 20%); reword at the role level, not the verb

## 12 client quality check (INFO 2)
- **INFO** `-`: 12 usable files (10 or more required)
- **INFO** `-`: 4 file categories: database, document, spreadsheet, structured (2 or more required)

## 1 file names (clean)

## 2 author vocabulary (clean)

## 3 answer figures in the pack (clean)

## 5 announcements (clean)

## 6 ranking artifacts (clean)

## 7 hidden content (clean)

## 8 column names (clean)


## Solver's-eye read

### Questions 1 to 6

1. **A method or step announced:** none (no statistical estimation method is announced; `alderbrook_q3_2027_release_policy.pdf` pins only business scope, schema alignment, and operational validity: Section 1 limits certification to active production pipelines `"Pulse-Nowcast, Strata-Batch, and Sentinel-Stream"`, Section 3 pins `America/Los_Angeles` operating-date alignment, pre-2024 scale conversion using the published divisor, and subtraction of the scheduled cluster capacity baseline, Section 4 excludes `"sampler adaptation warmup iterations"`, Section 5 restricts benchmarks to `"ratified checkpoints"` and requires conforming pre-/post-15 June 2027 shadow-stream schemas, and Section 6 states only the general validity criterion `"Every estimator submitted for Q3 2027 SLA certification must demonstrate observable distributional closure across all available operational archives rather than relying solely on single-table summaries or in-sample fit without cross-archive verification."`).
2. **Candidates already ranked:** none
3. **A helper-only artifact:** none
4. **An answer leak:** none
5. **A filed sentence read literally:**
   - `alderbrook_q3_2027_release_policy.pdf`, Section 1: `"Certification applies exclusively to pipelines designated with active production status in the platform registry as of 30 June 2027: Pulse-Nowcast, Strata-Batch, and Sentinel-Stream."` Literal result: restricts all graded outputs to those 3 production pipelines and excludes the 9 staging pipelines.
   - `alderbrook_q3_2027_release_policy.pdf`, Section 2 and Table 1: `"Expected quarterly tail-breach exposure E_m (in USD) for Q3 2027 is defined by the multiplicative identity E_m = P_m x L_m x N_m... Unrounded double precision is carried through the exposure product before tier comparison."` Literal result: fixes the product formula, unrounded tier evaluation, and boundaries (`< 180,000` Tier 1 Standard; `180,000` inclusive to `420,000` exclusive Tier 2 Buffered; `>= 420,000` Tier 3 Dedicated-Failover).
   - `alderbrook_q3_2027_release_policy.pdf`, Section 3: `"P_m is defined as the conditional probability that the daily normalized queue-pressure residual exceeds the pipeline's SLA saturation threshold tau_m on at least one of the five consecutive operating days immediately following the 30 June 2027 cut-off (1 July 2027 through 5 July 2027), conditioned on the observed queue-pressure history through 30 June 2027."` Literal result: fixes the 5-day horizon, `America/Los_Angeles` operating-day alignment, pre-2024 division by `2.5`, baseline subtraction, and thresholds (`3.85`, `3.60`, `3.10`).
   - `alderbrook_q3_2027_release_policy.pdf`, Section 4: `"L_m is defined as the posterior expected direct recovery cost (USD per severe incident) evaluated under the full production base prior (full likelihood weight, scale = 1.0). All sampler adaptation warmup iterations are excluded from posterior calculations; only stationary post-warmup sample iterations represent valid posterior draws. Auxiliary sensitivity runs archived at reduced likelihood scales below 1.0 represent equilibrium sensitivity distributions under attenuated likelihood weight and are not themselves the target production prior."` Literal result: fixes the target estimand as the full-posterior (`beta = 1.0`) expectation of `recovery_cost_usd` excluding `phase = 'adapt'`, with Section 6 requiring cross-archive distributional closure rather than a single-table summary.
   - `alderbrook_q3_2027_release_policy.pdf`, Section 5: `"N_m is defined as the expected Q3 2027 severity-weighted incident equivalent count across the pipeline's forecasted Q3 2027 workload blocks V_q3 (published in the Q3 traffic forecast workbook), computed as V_q3 multiplied by the expected Q3 2027 class-weighted severity per workload block. Governing SLA severity weights are fixed across all production pipelines: Benign = 0.00, Minor = 0.25, Major = 1.00, and Critical = 3.50."` Literal result: fixes `N_m = V_q3 * E[severity_weight]` using `V_q3` from `q3_traffic_forecast.xlsx` (`485`, `830`, `1000`), `checkpoint_state = 'ratified'` only, and the combined v1.0/v2.0 shadow stream.
6. **One thing:** none. No single file, sentence, column, or pattern settles the task or makes it routine. Each of the three graded components turns on substantive multi-record statistical analysis across disjoint archives rather than a lookup, stated procedure, or planted trick.

### Realism and dates

- All previous realism tells resolved: final two operating days of `queue_pressure_telemetry_2023_2027.csv` carry full 6-decimal variation on all three production pipelines; `cluster_capacity_schedules.tsv` varies step increments per pipeline; `model_registry_metadata.json` marks `Rainier-Bench` as `staging` (`v4.0-rc`) and distributes owners across `Dana Turner`, `Jared Reed`, `Renee Fletcher`, and `Julie Poole`.
- All timestamps respect the `2027-06-30` PT cut-off.

### REVIEW verdicts

1. **Sweep 3 (`q3_2027_shadow_stream.jsonl` numeric match):** `harmless` (coincidental 4-decimal match inside 225,000 six-decimal telemetry floats; no answer figures appear).
2. **Sweep 4 (`alderbrook_q3_2027_release_policy.pdf` generic words `severity`, `cutoff`, `target`, `closure`, `policy`, `posterior`):** `harmless` (main-thread ruling: generic statistical/policy vocabulary defining business WHAT only; zero methods or failure modes named after Section 6 trim).
3. **Sweep 9 (`cluster_capacity_schedules.tsv` `2027-09-30`):** `harmless` (pre-approved forward Q3 2027 schedule effective end date).
4. **Sweep 9 (`model_registry_metadata.json` `2027-07-01`, `2027-09-30`):** `harmless` (declared forward Q3 2027 certification window alongside `as_of_date_pt: 2027-06-30`).
5. **Sweep 11 (`prompt.txt` shell quota WARN across 3-prompt corpus):** `harmless` (ordinary function-word opener in a 3-task repository).
