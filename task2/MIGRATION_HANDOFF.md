# Task 2 Migration and Architecture 7 Handoff Instructions

**Created:** 2026-12-18 (after Stage 6 `RUNS` triage and Holistic Audit v6 of Architecture 6)
**Slot:** `task2`
**Assigned Domain:** `physical-environmental-sciences` (subdomain: `environmental-monitoring-exceedance`)
**Assigned Analysis Type:** `anomaly-detection`
**Current Status:** `RUNS` -> routed to **`REDESIGN` (Architecture 7)**
**Goal:** Re-root `task2` to **Architecture 7** and execute the entire pipeline end-to-end (`Stage 0 -> Stage 5 READY`) so Platform Run 1 scores **strictly below 50** (house target `<= 35`, aiming 3/3 hard stumps and at least 2/3, missing the governing call for genuine analytical reasons) while passing **Holistic Audit v6 (`Verdict: DETERMINISTIC`, zero observational equivalence)** and **isolated `leak-reader` (`Overall: CLEAN`)**.

> **How to trigger in a new session after migrating this folder:**
> Tell the agent: *"Read `task2/MIGRATION_HANDOFF.md` and execute the full Architecture 7 redesign and build pipeline from Stage 0 to Stage 5 READY."*

---

## 1. Where Task 2 Stands Right Now (Complete History of Arch 1 to Arch 6)

Every prior architecture of `task2` (`v1` to `v6`) is retired and **MUST NOT** be copied, reskinned, or reused (same worlds, skeletons, lessons, mechanisms, or prompt shells are permanently spent):

| Arch | World / Decision | Platform Run 1 Outcome | Fatal Crack / Lesson Learned |
|---|---|---|---|
| **v1** | Geothermal fields (NZ), `per_unit_diagnosis`, flag set | Landed golden call (33m); cracked Steps 2 & 3 | `R15` (linear 6-param 3D tensor OLS), `R16` (1-to-1 `steam_fraction_quartz` oracle join) |
| **v2** | Skjoldafjord hypoxia (NO), `timing_or_schedule_choice`, `2027-Q3..Q4` | Landed golden call (~75/100, 399 resources); cracked Steps 1 & 2 | `R20` (tide-gauge FFT harmonic OLS), `R21` (linear S/T box-exchange verified on TA), one-sided threshold absorbed Step 3 miss |
| **v3** | Pampa Austral CO2 storage (CL/AR), `banded_call_on_figure`, Tier 2 Hold | Landed golden call (~37.5-50/100, 58m) despite missing Steps 1 & 2 | Wide middle Amber bucket absorbed 10-19% errors; `R22` (drifting BP residuals triggered 1D PDE), `R23` (pre-binned cospectra 4-number lookup), `R24` (flexible ADE stayed in Amber) |
| **v4** | Swiss alpine dams (CH), `ranked_list_under_cap`, top-2 of 5 | **100/100** (all 15 figures in band, exact top-2) | `R28`-`R30`: low-noise (~2%) textbook continuum-physics PDE/Hankel alarms (20x-17,000x chi2) acted as a white-noise oracle; agent ran `pip install empymod` + 20-start differential evolution |
| **v5** | Yukon karst corridor (CA), `rank_n_name_one`, top-1 of 5 | **100/100** (1h, 176 resources, all 15 in band) | `R33`-`R35`: textbook mathematical-physics phrasing (`spherical-equivalent`, `at any instant`, `p=120 > F=64`), magnitude-revealing per-step baselines (`P_u0=50%`), and single-purpose orphan clue files triggered immediate Wicksell, Kolmogorov OU PDE, and Wishart trace identities |
| **v6** | Murray-Murrumbidgee Basin (AU), `dial_or_cap_setting`, 5-facility discrete caps (`30/20/40/20/30%`) | **OFF_CALL (`0% Cap` all 5, `0/15` REC)!** Score **`60/100`** equal-weight (`0.57` intended pinned / `0.72` provisional), 17m, 172 resources | **BREAKTHROUGH:** Step 2 (`Proximal Double Negative-Control Bridge`, `F_0_i`) completely destroyed Run 1 (`0/25`, `-76%` to `-84%`) and flipped the call! **TWO GAPS TO FIX:** (1) Steps 1 and 3 cracked via new reflexes **`R38`** and **`R39`**; (2) Holistic Audit v6 flagged **linear-Gaussian observational equivalence** (`not_pinned`) on just-identified Step 2 (`OLS_WZ` tied Proximal SEM on the 4x4 covariance to `5.68e-14`) + Section 1 silica scope ambiguity. |

### Exact Spent Skeletons and Prompt Shells (NEVER Repeat)

- **Spent Worlds / Geographies:** New Zealand geothermal, Norwegian fjord, Patagonian storage basin, Swiss Alpine dams, Yukon karst corridor, Murray-Murrumbidgee Basin (Australia). Choose a completely fresh geography, currency, authority, facilities, and personas for Architecture 7.
- **Spent `decision_form` / `combination_structure` combinations on `task2`:**
  - `v1`: `per_unit_diagnosis` / `multiplicative_or_ratio_composition`
  - `v2`: `timing_or_schedule_choice` / `multi_period_trajectory_or_timing`
  - `v3`: `banded_call_on_figure` / `counterfactual_or_program_verdict`
  - `v4`: `ranked_list_under_cap` / `constrained_allocation_or_schedule`
  - `v5`: `rank_n_name_one` / `multiplicative_or_ratio_composition`
  - `v6`: `dial_or_cap_setting` / `constrained_allocation_or_schedule`
- **Spent Lessons (permanently closed for `task2`):**
  - `v6` lessons to move into `lineage` before drawing `v7`: `anticausal_effect_feature_contamination_icp`, `proximal_double_negative_control_bridge`, `time_varying_collider_confounder_gformula`
- **Spent Prompt Shells (`lineage_shells`):**
  - `v1`..`v6`: `which/dispatch`, `when/we`, `whether/regulatory`, `where/prepare`, `which/issue`, `what/the` (`what/compile` before final prompt tighten).
- **Important migration check on repo-level files:** If migrating only `task2/` to a new repo, verify whether the destination repo already has:
  1. `.agents/skills/fingerprint/cards/task2.json` (copy it across or recreate its `v1`-`v6` lineage cleanly before registering `v7`).
  2. `.agents/skills/stumping/references/precedents.json` entries **`R38`** and **`R39`** below (append them to `precedents.json` in the new repo if absent!):
     - **`R38` (`causal`):** Drops anti-causal downstream water-quality or post-activity probes (e.g., `specific_conductance`, `optical_a254`) a priori purely from column-name domain semantics without running cross-environment invariance ANOVA or lead-lag Granger tests, then fits plain linear OLS on the remaining hydrological columns.
     - **`R39` (`causal`):** Recognizes explicit multi-week longitudinal stage tables (`stage_week 1..4` with time-varying state `surge_index` and binary action `mitigation_active`) as dynamic treatment-confounder feedback whenever `A_{t-1} -> L_t` shifts strongly (`-21` to `-22` units), and automatically implements forward parametric linear sequential g-computation matching backward linear Bang-Robins ICE to six decimal places.

---

## 2. Core Scientific Discovery from Arch 6 Run 1 + Holistic Audit v6

Read `task2/runs/arch6_run1.md`, `task2/runs/triage.md`, and `task2/runs/holistic_check_v6.md` in full before drawing Architecture 7. Three critical rules emerged:

### Rule A: Why Arch 6 Step 2 Stumped Run 1 While Steps 1 & 3 Cracked
- **What CRACKS in 17 minutes (`R01`-`R39`):**
  1. Any trap solvable by **semantic column screening** (`R38` - dropping columns whose names sound post-treatment/downstream).
  2. Any trap where **all confounding variables are observed** in a clean longitudinal table (`R39` - explicit `stage_week 1..4` -> forward linear parametric g-computation matches backward ICE to 6 dp).
  3. Any **named textbook continuum-physics / stochastic-geometry equation** (`R15`-`R35` - PDEs, Hankel filters, stereology, OU first passage, Wishart traces, FFT compound Poisson, Gaussian mixture EM).
- **What ACTUALLY STUMPS frontier solvers (`0 / 25` + `0 / 15` call):**
  - **Unobserved latent-variable / non-ignorable structural identification on realistic empirical monitoring tables**, where:
    - Every observable supervised model (`OLS`, `Ridge`, `GAM`, `HistGBT`, `RF`, `ExtraTrees`, forward g-computation, naive 2SLS, standard IPW) hits a **plausible, clean `R^2` / 5-fold CV / residual check** while landing far off the true estimand (`-40%` to `-80%` or `+50%` to `+200%`), AND
    - Neither **dropping** the companion columns nor **controlling directly** for them recovers the estimand, AND
    - There are **zero per-step reference baselines** (like `P_u0 = 50%`), **zero textbook physics buzzwords**, and **zero single-purpose orphan clue files**.

### Rule B: Mathematical Uniqueness / ZERO Observational Equivalence (Blocking Holistic Audit v6 Requirement!)
Holistic Audit v6 failed Arch 6 Step 2 (`determinism: not_pinned`) because a **just-identified, strictly linear-Gaussian, homoskedastic, single-regime** 4-variable Proximal SEM (`(Y, A, W, Z | X)`) has the **exact same 10-parameter 4x4 covariance matrix (`5.68e-14`) and Gaussian log-likelihood** as saturated Direct OLS (`Y ~ A + X + W + Z`).

**MANDATORY PROOF IN `generator/core.py` FOR ARCHITECTURE 7:**
Every single hard step in Architecture 7 MUST satisfy **strict empirical identifiability (ZERO observational equivalence)**, verified quantitatively in `core.py`:
1. **Strictly superior observed-data likelihood or over-identified cross-regime invariance (never a circular algebraic identity!):**
   - Never rely on just-identified 2SLS residual orthogonality (`t(e, Z) = 0`), because saturated OLS also gives `t = 0`!
   - Instead, embed **genuine over-identifying empirical refutation** that distinguishes the golden structural model from EVERY direct regression / ML rival on the observed data itself:
     - **Example 1 (Multi-regime / Heteroskedastic / Over-identified Latent Confounding):** Two or more observable operating regimes (e.g., calibration/tariff eras or day/night shift variance regimes) OR multiple independent over-identifying proxies/instruments where the direct OLS slope **shifts incompatibly across regimes (`Chow / cross-regime Wald F >> 50, p < 1e-20`)** and fails **Sargan-Hansen J / multi-regime likelihood ratio (`Delta LL >> 100`)**, whereas the structural causal estimator recovers an **invariant parameter across all regimes (`p > 0.25`)** with **strictly higher multi-regime log-likelihood** under a constant physical law!
     - **Example 2 (MNAR / Non-Ignorable Selection or Missingness with a Shadow Variable / Heckman-Miao Outcome-Dependent Observation Bridge):** Outcome `Y` is observed only under an endogenous sampling/compliance trigger `S = 1` driven directly by `Y` itself (`P(S=1 | X, Y, Z)` depends on `Y`, NOT ignorable given `(X, Z)`!), while a companion archive supplies a **shadow variable `Z`** (`Z _|_ S | (X, Y)`, `Z` predictive of `Y | X`) - OR a **verified audit subsample / dual-frame calibration** - so MAR imputation (`OLS`, `HistGBT`, `IPW(X, Z)`, `MICE`) beats nothing on the observed `S=1` subset (`R^2 ~ 0.85`, 5-fold CV clean on `S=1`!) while **failing catastrophically on the observable full-population marginal distribution of `Z` (`E[Z | S=1]` vs full-population `E[Z]` / shadow-variable moment closure, `Delta LL >> 200`!!)**. Note: verify `state_dependent_observation_intensity` and all 55 OS-55 strategies remain strictly blocked!
     - **Example 3 (Non-Linear / Multi-Level Latent Measurement-Error / Berkson-vs-Classical or Structural Change-of-Support / Unobserved Compositional Attenuation with Over-Identified Third Moments or Multi-Instrument Replicates Across Disjoint Monitoring Grains):** Never side-by-side replicate columns (`R07` cracked!), instead cross-grain / cross-archive latent exposure or **heterogeneous non-separable treatment response / Control Function / Marginal Treatment Effect (MTE) extrapolation** where local OLS / 2SLS / HistGBT fit the observed compliance support (`R^2 ~ 0.90`) cleanly, fail out-of-support policy extrapolation onto the target compliance regime (verified by quadratic/cubic curvature in the propensity-score control function `E[Y | X, P(Z)=p]`, `Delta LL >> 150` against linear-in-`p` 2SLS and direct OLS!), while MTE / LIV / Semiparametric Control Function / Sieve-IV variants all converge tightly inside `< 3%`!
     - **Example 4 (Endogenous Panel Attrition / Unobserved Heterogeneity under Dynamic Selection, or Staggered / Heterogeneous Treatment-Effect Bias in Two-Way Fixed Effects vs Callaway-Sant'Anna / Imputation DiD - wait: check OS-55 first!):** ALWAYS run `python3 .agents/skills/fingerprint/skeleton.py closed` BEFORE committing to ANY candidate mechanism so zero OS-55 closed strategies are ever touched!
2. **Operational causal exclusions stated cleanly in the governing PDF (plain physical WHAT, zero method hints):**
   - Where physical separation exists (e.g., an upgradient background geochemical assay or external market index cannot physically alter facility emissions once facility throughput is fixed), state the **physical measurement location / operational role** plainly in the facility/monitoring register or governing order without naming any statistical estimator or proxy term.

### Rule C: Explicit Section 1 Archive Scope + Zero Surface/Realism Tells
- **Section 1 Scope Guard (from Arch 6 Run 1):** In the governing PDF's Section 1 scope sentence, explicitly name the **domain category of every required monitoring archive** (e.g., if geochemistry assays, regional dispatch, and hydrological telemetry are all required, list all of them cleanly by category so a solver cannot misclassify a required file as an administrative distractor), while still excluding non-industrial distractors via a general non-naming scope clause.
- **Zero Realism/Leak Tells (all verified CLEAN on Arch 6 Pass 3 - preserve every one!):**
  - Symmetric mean-zero jitter across ALL covariates on QA-flagged rows (never positive-only noise on a subset of predictors).
  - Exact shared regional market/weather series for facilities in the same region at identical UTC timestamps.
  - Authentic hemisphere seasonality, leap days, exact DST transition rules, strictly positive physical assays, ISO-week lab batch IDs, non-periodic jittered event intervals, realistic non-sequential firmware revisions, hardware-only JSON configs (zero crib-sheet keys).
- **Prompt Naturalness (0 of 9 signals):**
  - One short plain ASCII paragraph (`350-480` chars, `3` crisp sentences, question first).
  - Zero free-standing order/document ID anchor in Sentence 1 (no `"under Compliance Order XYZ-2027-01"` - let the sole governing PDF in `target/` carry the exact order ID).
  - Zero repeated schedule phrasing; tie each deliverable directly to its operational consumer/purpose (`portal -> CSV`, `technical review -> workbook`, `ratification -> short deck`) with at most 1 deliverable noun in the last sentence and zero stacked imperatives.
  - Zero `&`, HTML entities, em/en dashes, or non-ASCII characters.

---

## 3. Exact Autonomous Execution Checklist (Stage 0 -> Stage 5 READY)

When resuming in the new session after migrating `task2`, execute strictly in order:

### Stage 0: Setup & Negative Screens
1. Verify `precedents.json` has `R38` and `R39` (add them if missing in the new repo).
2. Archive `task2` Arch 6 (`v6`) into `.agents/skills/fingerprint/cards/task2.json` `lineage` (with `fate`, full `v6` skeleton, and `v6` shell `"what"/"the"/"csv+pptx+xlsx"` in `lineage_shells`), and verify `guard.py validate`.
3. Run all mandatory negative screens FIRST:
   - `python3 .agents/skills/fingerprint/skeleton.py closed` (confirm all 55 OS-55 closed strategies and blocked settings)
   - `python3 .agents/skills/fingerprint/guard.py recent`
   - `python3 .agents/skills/fingerprint/guard.py coverage`
   - `python3 .agents/skills/fingerprint/guard.py mechanisms`
   - `python3 .agents/skills/fingerprint/guard.py slots`
   - Read `.agents/skills/stumping/references/precedents.json` (`R01`-`R39`) and `.agents/skills/stumping/references/independent-stumps-playbook.md`.

### Stage 1: Draw & Prove Level 5 Core (`DRAWN`)
1. Brainstorm **3 virgin Architecture 7 candidates** in `physical-environmental-sciences` / `anomaly-detection` (`environmental-monitoring-exceedance`) with a brand-new geography, authority, facility network, non-additive `combination_structure`, and **three genuinely independent ALL-HARD empirical data-science steps** (`25 / 25 / 25 + 15 REC + 10 IF = 100`) that:
   - Have **ZERO overlap** with `R01`-`R39`, OS-55, or `task2` `v1`-`v6`.
   - Have **ZERO textbook-physics keyword triggers**, **ZERO per-step magnitude-revealing baselines**, and **ZERO single-purpose orphan clue files**.
   - Break **every standard ML / OLS / GAM / HistGBT / RF / linear g-computation / naive 2SLS route** (`<= 10/100` reflex & rigorous ML; `<= 35/100` even if any 1 of 3 hard steps cracks!).
   - Have **EXPLICIT MATHEMATICAL PROOF OF ZERO OBSERVATIONAL EQUIVALENCE** inside `task2/generator/core.py` (strictly higher observed-data log-likelihood `Delta LL >> 50` and/or over-identified cross-regime invariance / Sargan-Hansen J / curvature tests refuting every saturated direct regression rival!).
2. Implement `task2/generator/core.py` on `corelib.py` and verify:
   - `CORE PASS level 5`
   - **`5 / 5` cross-seed invariance PASS**
   - **`0` schedule/call flips across the FULL extended 3-step Cartesian grid (`>= 800` combinations including tree models at 3 seeds, regularized/spline/semiparametric rivals, and all step-specific defensible variants!)** - check this AT STAGE 1 so you never discover a joint corner flip in Stage 4!
   - Full `2^3` counterfactual verification proving zero cross-step error cancellations and zero low-exposure free partial credit.
3. Screen names (`guard.py names`), check card (`guard.py check`, `skeleton.py check` -> `severity none`), and register Architecture 7 in `.agents/skills/fingerprint/cards/task2.json`.
4. Update `task2/pipeline.json` (`status: "DRAWN"`, `stage: 1-2`, `architecture: 7`, clearing `runs.files = []` while keeping full `runs.history`).

### Stage 2: Design (`DESIGN_NOTE.md` + `prompt.txt`)
1. Write `task2/DESIGN_NOTE.md` with all required sections (`Stump core`, `Build brief`, `Independent steps`, `Alternative paths`, `Results chain`, `Effort test`, `Semantic fork table`, `Pinning list`, `Tried and rejected`, `Draw`, `Deep reasoning`).
2. Write natural, leak-free `task2/prompt.txt` (`350-480` chars, `0` of 9 signals, no order-code anchor, operational purpose for each deliverable).
3. Verify ALL Stage 2 gates exit `0`:
   - `python3 task2/generator/core.py`
   - `python3 .agents/skills/fingerprint/template_check.py task2` (`0 BLOCK, 0 WARN`)
   - `python3 .agents/skills/guide-to-prompt/references/voice-check.py task2`
   - `python3 .agents/skills/stumping/precut.py task2` (`0 FAIL`)
4. Commit `DRAWN (task2): Arch 7 ...` and push.

### Stage 3: Build (`build.py`, `checks.py`, `verify.py`, Goldens, `submission.md`)
1. Implement `task2/generator/build.py` generating `12+` realistic multi-format files across `4+` categories (`2` large messy CSVs `>= 20,000` rows, domain-native 3rd formats `SQLite`/`XLSX`/`TSV`/`NDJSON`/`JSON`/`XML`, balanced 2-page governing PDF via `officepdf.build`, `2+` unlabelled non-industrial distractors, zero em/en dashes, zero negative assays, symmetric QA jitter, explicit Section 1 category scope for every required companion archive).
2. Build golden deliverables (`CSV` + formatted `XLSX` via `postprocess.normalize_ooxml(..., excel=True)` with live formulas and native Excel charts + `PPTX` via `postprocess.normalize_pptx`), deterministic ZIPs via `postprocess.own_mtimes` + `postprocess.zip_folder`, `metadata.json` (outside ZIP), `generator/figures.json` (with every cited constant/hyperparameter stored in `reference_constants` and outward-rounded `>= +/-3.00%` honest bands), `generator/effort.json`, and `submission.md` (exact Rule 6 hyperparameters/formulas for every valid and wrong route, Rule 8 zero template closeout, authentic analyst voice).
3. Implement `task2/generator/checks.py` and standalone zero-import `task2/generator/verify.py`.
4. Run full Stage 3 gates (always prefix heavy Python runs with `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1`):
   - `python3 -u task2/generator/build.py`
   - `python3 -u .agents/skills/build-pipeline/gates.py task2 --full` (`16/16 gates PASS, 0 FAIL`, including 2 byte-identical rebuilds!)
   - `python3 -u .agents/skills/reduce-house-fixes/scripts/audit_containers.py task2` (`0 FAIL, 0 WARN`)
   - `python3 -u .agents/skills/fingerprint/guard.py validate` & `skeleton.py check .agents/skills/fingerprint/cards/task2.json`

### Stage 4: Isolated Parallel Audits (`leak-reader` + `determinism-judge`)
1. Stage fresh scratch copy `/tmp/leak_audit_task2_arch7/` (`prompt.txt`, all `target/` files, plain-text `_inspect/` extracts including QA covariate symmetry & regional price/grain checks).
2. Run `python3 -u .agents/skills/determinism-check/holistic.py task2 --mode determinism`.
3. Define (if needed) and invoke `leak-reader` (`enable_write_tools: false`) and `determinism-judge` (`enable_write_tools: true`) in parallel (`Model: inherit`, `Workspace: inherit`):
   - `leak-reader` MUST return **`Overall: CLEAN`** (0 leaks, all mechanical `REVIEW` lines ruled `harmless`).
   - `determinism-judge` MUST return **`Verdict: DETERMINISTIC`**, **`Disposition: APPROVE`**, **`0` unpinned forks**, **EXPLICIT verification of ZERO observational equivalence (`Delta LL >> 0` / over-identifying refutation)**, **`0` flips across the full extended 3-step Cartesian grid (`>= 800` combos, 3 seeds)**, Gates A-E PASS, Rules 1-8 PASS.
4. Fix any findings in one clean generator pass, rebuild, re-verify `gates.py --full` & `audit_containers.py`, and re-judge once ONLY if graded outputs or pack moved.

### Stage 5: Finalize `READY`, Clean Up, Commit, and Push
1. Ensure `task2/leak_check_report.md` has a single clean `## Solver's-eye read` ending in `**Overall:** CLEAN`.
2. Ensure zero em/en dashes across all authored files in `task2/` (including `determinism_check_report*.md`), and remove `/tmp/leak_audit_*` and `/tmp/holistic-*` scratch dirs.
3. Update `task2/pipeline.json` to `status: "READY"`, `stage: 5`, `architecture: 7`, recording all gate verdicts and final MD5s (`prompt.txt`, `target.zip`, golden ZIP, `submission.md`).
4. Remove retired Arch 6 golden files via `git rm -f`, stage all Arch 7 files explicitly by name (with `git add -f` on `target.zip`, golden ZIP, and `task2/golden/`), commit `READY (task2): Arch 7 ...`, run `git pull --rebase origin main`, and `git push origin main`.
5. Present the final `prompt.txt`, upload ZIP paths + MD5s, and gate summary to the author for Platform Run 1 upload!
