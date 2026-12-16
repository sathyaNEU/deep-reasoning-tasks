# Playbook: Architecting 3+ Genuinely Independent Hard Stumps

This reference codifies the first-principles structural craft of designing deep-reasoning analytical tasks with three
or more genuinely independent hard steps that defeat frontier multi-agent solvers (running up to 2.5 to 3 hours with
JAX, SciPy, statsmodels, gradient boosting, and PyMuPDF) while staying 100 percent deterministic, fair, and
non-templated.

Every principle here is strictly domain-agnostic and mechanism-agnostic: never copy a mechanism, narrative, or skeleton
from any previous build. Invent each hard step freshly from the assigned domain's real observation and data-generating
process.

## 1. Why 3 All-Hard Independent Steps (Level 5) Is the Reliable Architecture

Under the active v6 rubric shape (`15` Recommendation call only + `75` independent steps + `10` instruction following,
where `< 50` passes and `50` fails, and our house target is `<= 35`):

- **The empirical crack rate.** Even carefully engineered quantitative steps face a capable multi-agent opponent that
  regularly cracks roughly 1 in 3 strong analytical steps (particularly any step solvable by a clean single-table
  custom likelihood, mixture EM, or survival fit).
- **Level 5 crack insurance (`25 / 25 / 25 + 15 REC + 10 IF`).** When all three independent steps are genuinely hard:
  - Missing all 3 hard steps + call scores **`10 / 100`** (decisive pass).
  - Even if a frontier solver cracks 1 hard step unprompted, missing the other 2 hard steps + call still scores
    **`35 / 100`** (safely under both the `< 40` house target and `< 50` platform gate).
- **Why weaker shapes fail unexpectedly:**
  - **2 hard + 1 soft (Level 4, `27.5 / 27.5 / 20`):** leaves zero safety margin. If the solver cracks even one hard
    step, the score jumps to `57.5` to `60+` (FAIL). Only use a demanding (non-hard) 3rd step as a disciplined last
    resort rather than bolting on a templated or closed-strategy 3rd channel.
  - **4 or 5 evenly split steps:** reviewers often apply an even split across steps (`19 / 19 / 19 / 18` for 4 steps,
    `15` each for 5). On 4 steps, missing 2 steps + call lands at `47` to `48` (dangerously thin); on 5 steps it lands
    at `55` (FAIL). Add a 4th step only when at least 3 steps are all-hard and the declared step shares keep any two
    hard misses + call at `<= 40`.

## 2. The Four Structural Laws of True Multi-Step Independence

Passing the v6 pair test ("for every pair of steps, a realistic solver gets one right and the other wrong") is an
architectural property built before a single row of CSV is cut. Enforce all four laws simultaneously:

### Law 1: Disjoint Evidence Partitions (Zero Upstream Chaining)
- Every independent step must originate from its own disjoint primary operational table(s) and its own disjoint
  companion evidence source(s).
- **The deletion test:** if you delete Step 1's source tables from `target/`, a solver must still be able to compute
  every graded figure of Step 2 and Step 3 to full precision.
- Never grade Step 2 on an input table produced by Step 1, and never build two steps that read two facets of the same
  event table or share one primary entity-time spine.

### Law 2: Heterogeneous Functional Roles and Dimensions (Non-Additive Composition)
- Never decompose a decision into 3 parallel additive same-unit channels (`C1 + C2 + C3`) summed per coded unit against
  a flat threshold or cap. That skeleton is permanently retired as a house template (`anti-templating-audit-2026-12-13`).
- Decompose the governing business decision through a **domain-native structural equation** where each independent step
  produces a **distinct physical, statistical, or economic dimension**:
  - *Multiplicative risk or value composition:* `Occurrence / Hazard Rate (Step 1)` x `Unit Economic Severity or
    Margin (Step 2)` x `Tail / Simultaneous Escalation Factor (Step 3)` against an operational ceiling.
  - *Discrete policy-dial or Newsvendor optimization:* `Effective Physical Capacity (Step 1)`, `Endogenous Market
    Clearing Margin (Step 2)`, and `Joint System Penalty / Curtailment Rate (Step 3)` feeding one discrete tier or
    threshold objective `V(K)`.
  - *Ratio or capital-efficiency ranking:* `Numerator Return / Lift (Step 1)`, `Extensive + Intensive Exposure
    Elasticity (Step 2)`, and `Downside Offset / Recovery Basis (Step 3)`.
  - *Single macro estimate + design-based uncertainty bound*, *multi-period binding-date trajectory*, *counterfactual
    Go/Hold/Stop certification*, *reconciled root-cause bridge*, or *entity conformance audit*.

### Law 3: Orthogonal Failure Modes and Orthogonal Refutation Diagnostics
- Assign **three distinct cognitive failure classes** and **three distinct observation axes** (`who`, `what`, `when`,
  `against`, `unit`) across the three steps.
- Assign **three distinct verification / refutation mechanics** rather than cloning a uniform closed-archive holdout
  check across every step. Mix diagnostics such as:
  - Cross-group / cross-environment conditional invariance (`F`-test or residual heterogeneity across domains),
  - Physical, demographic, or accounting conservation closure across linked tables,
  - Out-of-domain / leave-group-out aggregate transfer accuracy vs pooled row-level CV,
  - Exogenous shifter / instrumental-variable identification vs direct-control bias,
  - Second-moment / pairwise covariance rotation or higher-order transition consistency (Chapman-Kolmogorov / balance),
  - Lagged impulse asymmetry or pre-trend placebo invariance.
- **The One-Sentence Anti-Collapse Test:** write the single strongest sentence that exposes Step 1's blind spot. Verify
  that reading that sentence gives a solver zero leverage on Step 2 and zero leverage on Step 3 (rescuing at most 1/3
  of graded results).

### Law 4: Full `2^N` Counterfactual Lattice and Anti-Cancellation Geometry
- Prove the full `2^3 = 8` (or `2^N`) truth table in `generator/core.py` before cutting data:
  - **All steps right:** golden call lands with nearest margin `>= 2x` the spread of all 12+ defensible variants.
  - **Any single hard step missed:** moves its own step's graded figures outside their honest bands (stretched by 1.5x)
    and moves the decision metric cleanly. Under profile `each`, each hard step alone flips the call (ideally in
    distinct or opposing directions, e.g., Step 1 creates false positives while Step 2 creates false negatives). Under
    profile `pairs`, no single shortcut crosses the line (staying `>= 2x` spread from the line), while every pair of
    hard steps missed flips the call.
  - **Anti-cancellation check:** verify that when *any two* hard steps fail simultaneously, their errors NEVER
    accidentally cancel back onto the golden call!
  - **Zero free-credit control units:** never include low-exposure or untouched units whose naive shortcut figures fall
    inside the golden band, leaking free partial credit inside a missed hard step. Every graded unit or figure in a
    hard step must genuinely separate the right estimator from the hurried estimator.

## 3. The Frontier Solver Boundary: What Cracks vs. What Holds

### The Crack Line (NEVER Build a Hard Step Solely Around These)
A frontier multi-agent solver running 25 to 180 minutes with full Python scientific tooling cracks the following on
sight (`precedents.json` `R01` to `R14`):
1. **Single-table parametric or nonparametric curve fitting:** 1D/2D saturation, hinges, cubic splines, logistic ramps,
   piecewise discontinuities, and gradient-boosted ensembles on cleanly joined columns.
2. **Single-table visible mixture or survival likelihoods:** K-component Gaussian or scale mixtures on visible bimodal
   histograms, Weibull/Log-Normal/NHPP left-truncated or right-censored survival, Aalen-Johansen competing risks,
   2-state MMPP/HMM on one event stream, and covariate-adjusted shared-frailty empirical Bayes models.
3. **Signposted econometric/statistical fixes:** Gauss-Hermite or split-half EIV when replicate noise sits side by side,
   textbook 2SLS when an obvious wrong-signed OLS sits next to a labeled instrument, explicit benchmark stripping, PC1
   common-mode stripping, and exact Poisson-Binomial or numerical convolutions once single-table parameters are fit.
4. **All Layer-1 hygiene and written rules:** duplicates, superseded versions, test rows, mixed dates, time-zone
   alignment, schema re-keying, explicit formulas, and distractor filtering.

### The Five Structural Pillars of Undefeated Hard Stumps
Hard steps that consistently hold against frontier solvers (without planting hidden facts, hiding rules, or leaving
ambiguity) rest on one or more of these five domain-agnostic pillars:

#### Pillar 1: In-File CV / RMSE / AIC Inversion (The Self-Confirming Diagnostic Trap)
- Engineer the observable data-generating process so that the strongest standard predictive model (LightGBM, random
  forest, spline regression, pooled OLS, or pooled MLE) achieves **strictly better** in-sample fit, 5-fold CV, and
  row-level out-of-fold RMSE / R-squared / AUC than simpler baselines, and may even match or slightly beat the true
  structural estimator on pooled row-level CV!
- A rigorous solver naturally runs 5-fold CV (and may even test a structural alternative), sees pooled OOF RMSE favor
  the standard ensemble, and **explicitly rejects the structural model on parsimony**.
- What uniquely pins the golden: the standard model fails catastrophically on the **decision-relevant observable
  diagnostic** (for example, cross-group residual invariance F-test, leave-group-out aggregate transfer RMSE,
  chronological regime transfer, or target-domain covariate-structure shift) where the true structural model passes
  cleanly.

#### Pillar 2: First-Order / 1D Marginal Masking and Sign Cancellation
- Construct the real process so that **first-order 1D summaries look completely benign or flat**:
  - Zero contemporaneous (lag-0) residual correlation masking a strong lagged cross-unit transmission;
  - Balanced aggregate or book-level averages masking opposing unit-level directional elasticities that cancel in the
    pool;
  - Aggregate audit differences that cancel across units (`sum(audit - raw) ~ 0`), tricking a solver into treating
    measurement bias as zero-mean noise;
  - Marginal distributions that appear smooth or stationary until conditioned jointly across two distinct record grains
    or checked via second-moment covariance rotation.
- Because the 1D check looks clean, standard exploratory plots and summary tables give the solver false confidence and
  halt deeper inquiry.

#### Pillar 3: Secondary Evidence Misuse Traps (Wrong Structural Role)
- Ship authentic companion operational archives (never helper files or synthetic sidecars) where a capable analyst
  plausibly inspects the file and plugs it into the **wrong structural role**:
  - **Control vs. Instrument:** entering an exogenous operational shifter directly as an OLS control instead of using
    it to identify an endogenous structural slope (causing severe bias when the shifter affects the endogenous
    regressor, not the outcome directly).
  - **Static Aggregate Ratio vs. Per-Unit Cycle Conservation:** computing static ratios or summary counts on a
    companion flow/transaction log, observing near-zero pooled `R^2`, and discarding the table on parsimony instead of
    rebuilding exact accrued state since each unit's own clearing or service date.
  - **Local Audit Override vs. Systemic Calibration Inversion:** substituting an independent audit sample's readings
    literally for the small audited subset only, while ignoring that the discrepancy between audited and routine
    readings identifies systematic measurement distortion across all unaudited units.
  - **Nominal Policy Schedule vs. Realized Transition Records:** projecting standing cohorts on nominal scheduled dates
    while ignoring settled deferral and early-action event histories recorded in another system.
  - **Active Snapshot vs. Off-Snapshot Cohort Dynamics:** modeling only active rows in a snapshot while missing
    inactive, stopped, or previously exited units tracked in a companion roster whose re-entry or survival hazard
    drives the forward window.

#### Pillar 4: Zero-Prose-Hint Identifiability and Operational Pinning
- Pin every **WHAT** in plain operational business language inside the governing document (target population, exact
  decision rule and threshold, forward window, units, exclusions, combination identity, and the operational accuracy or
  structural-validity criterion for selecting among valid methods).
- Leave the **HOW** 100 percent silent:
  - Zero method names, estimator hints, or diagnostic keywords in the prompt or governing PDF;
  - Zero signpost column names (`instrument_z`, `bias_flag`, `true_regime`);
  - Authentic process-wide presence across all historical groups/periods at realistic noise levels (never isolated to
    only the deciding units, and never near-noiseless).

#### Pillar 5: Mathematical Uniqueness (Zero Observational Equivalence)
- Prove explicitly inside `generator/core.py` that the observable archives + governing specification **uniquely
  identify** every graded parameter:
  - No observationally equivalent latent-variable model, SEM specification (e.g., cross-sensor error covariance vs
    idiosyncratic target noise), unanchored location/scale shift, or collinear forecast-support model achieves equal or
    better observed-data likelihood while flipping the call.
  - Every defensible variant inside the valid structural family (12+ variants in the battery: alternative functional
    forms, regularization, pooling levels, error distributions, time windows) lands on the exact same call with nearest
    margin `>= 2x` the variant spread.
  - Every naive, direct, standard-ML, and hurried route fails an unambiguous, code-reproducible observable check on the
    shipped data.

## 4. Non-Templated Multi-Step Topologies and Authentic Pack Design

Every build must choose a `skeleton.combination_structure` distinct from the last 3 draws (never
`additive_channels_vs_unit_threshold`). Pair the topology with authentic domain file formats and process-native
hygiene:

| Combination structure | How 3 independent steps feed one call | Authentic non-boilerplate hygiene ideas |
|---|---|---|
| `multiplicative_or_ratio_composition` | `Rate (S1) x Unit Cost/Margin (S2) x Tail/Scale Multiplier (S3)` vs ceiling or RoAC bar | Firmware calibration cutovers, basis/unit restatements, fiscal-vs-calendar alignment |
| `policy_dial_or_rule_optimization` | `Effective Capacity (S1)`, `Endogenous Marginal Value (S2)`, `Joint Penalty Hazard (S3)` into discrete tier/dial `V(K)` | Telemetry SQLite archives, JSON dispatch schedules, irregular SCADA/event timestamps |
| `counterfactual_or_program_verdict` | Three orthogonal risk/impact multipliers or counterfactual legs deciding Go / Hold / Stop or Deploy / Shadow | Multi-hub schema migrations, provisional vs ratified JSON notices, sensor version offsets |
| `constrained_allocation_or_schedule` | Three distinct eligibility, marginal yield, and capacity/queue constraints feeding a binding schedule or cap | Multi-sheet agency XLSX tables, staggered cohort extracts, partial-period cutoffs |
| `single_figure_and_uncertainty_bound` | One macro target estimate + design/cluster variance structure + coverage/bias correction against a statutory cap | Unaligned reporting calendars, vintage revisions, semi-structured text/XML filings |
| `multi_period_trajectory_or_timing` | Three independent forward-dynamics drivers (baseline drift, regime activation, cohort turnover) fixing a binding date | Overlapping extract vintages, key transitions across legacy systems, log-file event parsing |
| `root_cause_reconciled_bridge` | Three distinct structural attribution mechanisms reconciled into an operational escalation or remediation priority | Multi-source operational logs, unaligned audit cycles, heterogeneous unit conventions |

Always include at least one domain-native third format (SQLite `.db`/`.sqlite`, JSON/NDJSON, multi-sheet `.xlsx`, TSV,
XML, or structured text logs) alongside the two required large messy CSVs, and never recycle the retired boilerplate
cleaning quartet (mixed ISO/DMY dates + exact batch-retry dupes + `TEST`/`CANCELLED` rows + two generic admin CSVs).

## 5. Pre-Cut 8-Point Stress Test (Run Before Leaving Stage 2)

Before committing `DRAWN` or entering Stage 3 build, confirm all 8 items in `generator/core.py` and `DESIGN_NOTE.md`:
1. **Level 5 default:** 3 independent all-hard steps (`25/25/25 + 15 REC + 10 IF`), so even cracking 1 step lands at
   `<= 35`.
2. **Disjoint tables:** zero shared primary source tables or upstream result dependencies across Steps 1, 2, and 3.
3. **Heterogeneous dimensions:** steps differ in units/functional roles and combine via a non-additive domain equation
   (zero parallel additive channels).
4. **Crack-line survival:** ask for EACH hard step independently, *"If a solver spawns specialist subagents for 2.5
   hours with JAX/SciPy/LightGBM and sweeps splines, mixtures, survival, MMPP, and CV grids, why does it STILL miss
   this step?"* If the answer is "because the curve is complex", kill and redesign that step.
5. **Self-confirming or 1D-masked:** at least two hard steps pass standard in-file CV / 1D marginal checks cleanly on
   the wrong model, failing only on cross-group invariance, conservation closure, lagged/second-moment structure, or
   out-of-domain transfer.
6. **Full `2^3` anti-cancellation:** every pair of hard steps lost flips the call, with zero error cancellation and
   zero low-exposure control units leaking free partial credit inside naive bands.
7. **Mathematical uniqueness:** zero observational equivalence, `>= 12` defensible variants all on the golden call, and
   nearest call margin `>= 2x` honest variant spread.
8. **Zero template & zero closed strategies:** `skeleton.py check` exits 0 (no OS-55 closed strategy deciding any step),
   `template_check.py` exits 0 (0 BLOCK), and `precut.py` exits 0.
