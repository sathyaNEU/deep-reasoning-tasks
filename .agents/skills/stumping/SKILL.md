---
name: stumping
description: Design where a task is hard: analytical or methodological stumps (an estimate the field's default or a hurried method gets wrong even on clean data) in three or more independent all-hard steps, proved in generator/core.py through corelib.py, priced on the v6 rubric with effort.py and precedents.json, and written into the design note precut.py reads. Use when drawing, designing, hardening or re-rooting a build, screening a stump, or writing the results chain, the effort test or the stump core.
---

# Stumping

Where a task is hard, proved on paper before any pack exists. The bar, the banned family and the standing rules are
in `AGENTS.md`; the spec is `guidelines/client/guidelines-2026-12-07.md` with its in-task check
`guidelines/client/quality-checks/holistic-audit-v6-2026-12-07.md`. References:
- `references/independent-stumps-playbook.md` (the core engineering playbook for building 3+ genuinely independent,
  crack-resistant, non-templated hard steps),
- `references/client-examples-2026-12-08.md` (depth calibration only, never a menu of moves to copy),
- `references/stump-screen.md` (the 24-point paper screen before any code),
- `references/core-method.md` (proving the core in `generator/core.py`),
- `references/design-note-template.md`,
- `references/precedents.json` (canonical cognitive failure-class archetypes `L01` to `L12` / `N01` to `N06` for
  `effort.py`, and frontier solver reflexes `R01` to `R14` as a strict negative blacklist),
- `references/shipped-ledger.md` and `references/sulfur-record.md` (local approvals and run records for this repo).

No solver runs on any build: the platform's run measures, and `core.py`, `corelib.py`, and `effort.py` are pure
arithmetic.

## 1. A stump is analytical or methodological

Every hard step is a method or estimator choice grounded in the domain's real observation and data-generating process.
- **Real analysis gets it right; the field's default or a hurried method gets it wrong**, even with every fact known
  and the data perfectly clean. Hurried failures include: pooled averages or ensembles validated only on in-file CV,
  face-value rates, cut-offs where structural models are needed, one effect modeled at a time, extrapolating history
  without regime transport, putting an exogenous shifter in as a control instead of an instrument, discarding a flow
  log after a flat static ratio, or applying an audit override locally without systemic calibration.
- **Naming it does not solve it.** Said out loud, the step still needs a fitted or rebuilt estimate across two or more
  records in three or more dependent operations, so one sentence of help leaves the analytical work intact. Complete
  once named (a gross-up by one share, a restated basis, a filter, a join, a re-key) is a catch and never a hard step.
- **Never a planted fact**, a decoy, a hidden subgroup, a constructed confounder, or a rule or field to read correctly
  (the banned family, `AGENTS.md`); mess is texture every careful run cleans alike.
- **Invent freshly from first principles (zero borrowing).** Derive every hard step directly from this assigned
  domain's own observation process (who records what, when, by which route, and what no single record observes). Treat
  `client-examples-2026-12-08.md` strictly as depth calibration, never as a catalog to copy. `skeleton.py check` and
  `template_check.py` refuse copied lessons, closed strategies, or templated structures.
- **Different axes and disjoint records.** The hard steps sit on different observation axes (`who`, `what`, `when`,
  `against`, `unit`) across disjoint primary data streams, so no single sentence exposes two hard steps.

## 2. Achieving 3+ genuinely independent hard steps (the Four Laws and Five Pillars)

Full methodology lives in `references/independent-stumps-playbook.md`. Every draw must satisfy:
- **Level 5 default (`25 / 25 / 25 + 15 REC + 10 IF = 100`).** Build three independent **all-hard** steps by default.
  Frontier multi-agent solvers with JAX/SciPy/LightGBM crack roughly 1 in 3 strong single-stream quantitative steps.
  With 3 all-hard steps, cracking 1 step still leaves the solver at **`35 / 100`** (missing 2 hard steps + 15 REC,
  safely under the `< 40` house target and `< 50` platform gate), and missing all 3 lands at `10 / 100`. A 2-hard +
  1-soft design fails at `60 / 100` if even one hard step cracks. Never pad to 4+ steps with templated channels (an
  even 4-step split puts 2 misses + call at `47` to `48`; only add a 4th step if declared shares keep any 2 hard
  misses + call at `<= 40`).
- **Four Laws of Structural Independence:**
  1. **Disjoint evidence partitions:** every step begins from its own disjoint primary and companion tables; deleting
     Step 1's files leaves Steps 2 and 3 100 percent computable.
  2. **Heterogeneous functional roles and non-additive composition:** decompose the call through a domain-native
     equation (multiplicative risk/economics, discrete policy-dial/Newsvendor payoff, ratio/capital screen,
     counterfactual Go/Hold/Stop, binding-date trajectory, or reconciled bridge) where each step produces a different
     physical or economic unit, never 3 parallel additive same-unit channels summed against a flat unit cap.
  3. **Orthogonal cognitive failure classes and orthogonal refutation diagnostics:** vary both the failure class
     (in-file CV inversion vs cross-grain conservation vs endogenous/regime identification) and the verification mode
     (cross-group invariance F-test, accounting closure, leave-group-out transfer RMSE, exogenous instrument,
     second-moment covariance rotation, pre-trend placebo) across all three steps.
  4. **Anti-cancellation `2^N` lattice and zero free-credit units:** prove in `core.py` that no pair of missed hard
     steps cancels back onto the golden call, and eliminate low-exposure control units where naive shortcuts land
     inside band and leak partial credit.
- **Five Structural Pillars against 2.5-hour multi-agent solvers:**
  1. *In-file CV/RMSE/AIC inversion* (pooled row-level CV favors the wrong ML/statistical model; cross-group invariance
     or out-of-domain transfer decisively proves the golden);
  2. *1D / marginal masking and sign cancellation* (aggregate averages, lag-0 correlations, or pooled totals look flat,
     hiding cross-grain, lagged, directional, or second-moment structure);
  3. *Secondary evidence misuse traps* (exogenous shifter entered as control instead of instrument, flow log discarded
     after flat static ratio instead of cycle conservation, local audit override instead of systemic calibration, or
     nominal schedule instead of realized transitions);
  4. *Zero-prose-hint identifiability* (pin every business WHAT cleanly in the governing PDF; keep the HOW silent with
     zero method hints or signpost columns);
  5. *Mathematical uniqueness* (zero observational equivalence; 12+ defensible variants all land on the golden call with
     nearest margin `>= 2x` honest variant spread).
- **The v6 rubric and paper gates** (`corelib.py` at design, `effort.py` on the cut pack): recommendation 15 (call
  only); steps 75 total (each 20 to 30, never above 30); instruction following 10; no single criterion at 20 or more;
  nothing graded across steps (Combine is ungraded); no follow-through credit. Any two hard steps lost plus the call
  must score `<= 45` (aim `<= 35`); reflex route `<= 35` (aim `10` to `25`); rigorous standard route and all four run
  routes `<= 35`; any single stump fixed alone on the reflex route leaves the call wrong.

## 3. The opponent, and where it loses

The opponent is a frontier agentic solver (up to 2.5 to 3 hours, hundreds of tool calls, often spawning specialist
subagents per stream) with JAX, SciPy, statsmodels, scikit-learn/LightGBM, and PyMuPDF. It cleans every file, reads
every document, executes any written instruction, runs hygiene automatically, and cracks on sight any clean
single-table parametric or nonparametric fit (`precedents.json` `R01` to `R14`: splines/hinges/NLS, visible K-component
mixtures, single-table Weibull/competing-risks/truncated survival, single-stream MMPP/HMM, side-by-side replicate EIV,
signposted 2SLS, explicit benchmark/PC1 stripping, exact convolutions/Poisson-Binomial, CV, holdouts, and bootstraps).

**Six abstract deep cognitive failure classes** (cite canonical IDs `L01` to `L12` / `N01` to `N06` in `core.py` and
`effort.json` matching the result's class):
1. `method shortcut` (`L01`, `L02`, `N01`): field-default or textbook estimator omitting a coupled structural feature.
2. `self-confirming check` (`L03`, `L04`, `N02`): in-file CV/AIC/RMSE passes cleanly on a mis-specified structure
   refuted only by cross-group invariance or out-of-domain diagnostics.
3. `dismissed own evidence` (`L05`, `L06`, `N03`): discrepancy or companion archive noticed and waved away as secondary.
4. `stopped at the first story` (`L07`, `L08`, `N04`): flat 1D/lag-0 check or single headline driver accepted without
   testing lagged, directional, or second-moment structure.
5. `narrow look at broad data` (`L09`, `L10`, `N05`): modeling one table, snapshot, or active slice in isolation when
   identification requires cross-table conservation or off-snapshot cohorts.
6. `unfinished chain` (`L11`, `L12`, `N06`): estimating a historical parameter cleanly but failing to transport or
   propagate it onto the forward decision regime.

## 4. The core, proved before any pack exists

The stump architect (`.agents/agents/stump-architect.md`, or `/draw`) proves the core in `generator/core.py`, ending
on `sys.exit(corelib.run(spec))`: `corelib.py` grades it `CORE PASS level 5`, `level 4`, or `CORE FAIL` and prices
every route on the v6 rubric; `precut.py` runs it. Nothing in the design note is typed that `core.py` did not print.
The core holds:
- **An observation-process estimand:** a target quantity no single record directly holds, observed through partial
  instruments with distinct blind spots.
- **Open members, not passive rows:** two or more members of the call opened by different stumps; every open member's
  margin sits above the honest family's spread and below the stump's worth.
- **Routes, each implemented, each wrong:** hurried, direct (most direct evidence read raw), rigorous standard design,
  and four `run_routes` (`generous`, `calibrated`, `hedge`, `cutoff`), plus `sides` (pushing each stump past its fitted
  value) and a coded `one_fact_shortcut` per stump.
- **No validation handle:** no shipped file scores a stump's own quantity or the target directly (never a total beside
  a tally, a collocated oracle pair, or a filed recording law). Ship the variation that identifies each parameter and
  lets an observable check rule out each wrong route.
- **A referee or falsification check** rules between estimators without covering the target, varied across steps
  (never cloning identical closed-archive `F1`/`F2`/`F3` checks across all three steps).
- **Forcing on both sides and margin designed in:** every defensible rival (`>= 12` variants in the battery) lands on
  the golden's side; every shortcut lands across the line; nearest call approach stays beyond `2x` the spread of every
  fitted step's defensible forms (including extrapolated regimes); each stump worth `>= 3x` the family's spread on its
  member; `effort.json` records it as `forcing`.
- **The profile** (`spec["profile"]`): `each` (every stump dropped alone moves its member's call) or `pairs` (no single
  shortcut crosses the line, with `>= 2x` spread of room, and every pair of hard steps lost flips the call; requires 3+
  hard steps).
- **A forward window and zero construction tells:** the estimand is forward facing (history-mean route files wrong);
  `construction_tells.py` screens out dead bands, zero-variance lags, near-noiseless fits, and artificial cliffs.

## 5. The three tests and the factorial

- **One fact:** the single most helpful sentence a reviewer could hand a solver rescues at most one third of results.
- **Clean data:** with every file complete, de-duplicated, and keyed and every document read, the reflex route still
  files the wrong call by a reasonable but insufficient analysis.
- **Effort:** quick (10 minutes) earns `<= 1/3` of results; careful but hurried (an afternoon, reflex route) earns
  strictly more yet lands `<= 45` (aim `<= 35`); thorough (two days) earns all. `effort.py` verifies this on
  `generator/effort.json`.
- **The factorial:** every judgment is a reflex or a stump. The reflex route gets every reflex right and every stump
  hurried, missing the call. Every stump sits in exactly one independent step.

## 6. The results chain

Four or more checkable results from three or more of the fourteen areas, each with its pin (data or stated business
definition), band (exact for counts/IDs, or `>= 3%` / variant spread for modelled figures), hurried failure (one of the
six deep classes), dependencies, and assigned step. No analytical result carries more than half the others, and
different results fail in different deep ways. Pin the WHAT in plain operational language; leave the HOW open.

## 7. The draw, fast

1. **Card and originality screen:** run `skeleton.py open`, `skeleton.py closed`, `guard.py audit-queue`,
   `guard.py recent`, `coverage`, `mechanisms --objective <analysis type>`, and `slots`. Confirm zero OS-55 closed
   strategies deciding any step, zero retired/used lessons in this repo, and a fresh `skeleton.combination_structure`
   (never `additive_channels_vs_unit_threshold`, never repeating the last 3 draws). Register brand-new domain-native
   lesson keys in `skeleton_vocab.json` rather than picking from any canned list.
2. **Design 3 independent all-hard steps from first principles:** follow `references/independent-stumps-playbook.md`,
   screen three candidates through `references/stump-screen.md`, and build the first Level 5 core whose margin and
   mathematical uniqueness prove cleanly in `generator/core.py`.
3. **Register and gate:** run `skeleton.py check`, `guard.py check`, `guard.py register`, `precut.py taskNN`, and
   `template_check.py taskNN` (all 0 BLOCK) before leaving Stage 2.
4. **Domain-authenticity test:** swap the call sentence's nouns for another field's; if the problem still makes sense,
   the domain is a backdrop and must be redrawn.
5. **Time boxes:** draw and design 2 hours; build 1.5 hours; leak reader and judge under 1 hour; judge repair 1 hour.

## 8. The design note and the gates

Follow `references/design-note-template.md`. Required sections for `precut.py`: Stump core, Build brief, Independent
steps (table, `Pair test:`, `Combine:`, `Points shape:`), Alternative paths (`Valid routes:`, `Wrong approaches:`),
Results chain (table), Effort test (table, `Pair estimate:`), Semantic fork table, Pinning list (table,
`Variant battery:`), and Tried and rejected.

```bash
python3 taskNN/generator/core.py                                  # CORE PASS level 5 (or 4)
python3 .agents/skills/fingerprint/template_check.py taskNN       # 0 BLOCK anti-template gate
python3 .agents/skills/stumping/precut.py taskNN                  # stage 2 exit and final cut
python3 .agents/skills/stumping/effort.py taskNN --check-note     # once generator/effort.json exists
python3 .agents/skills/stumping/construction_tells.py taskNN      # on the cut pack
```

## 9. Diagnosis and re-root

The platform's runs and the judge diagnose; nothing in-house solves. After `/triage-runs`:
- score under 50 (exactly 50 fails), missed the call for analytical reasons across 2+ hard steps: submit;
- score 50 or more with analytical losses: `/fix-rubric` (concentrate points onto hard steps; never plant);
- surface loss: rebuild as analysis or make its trigger texture off every graded path;
- losses concentrated on one step: add a genuinely independent hard step;
- defensible alternative on a graded result: `/fix-determinism` (and if the runs' only miss rested on that unpinned
  reading, pin it and add/strengthen a hard step);
- RETURNED: follow the review verdict (Fix and resubmit, or Rebuild); never resubmit unchanged.

**Re-root rules:** never re-point a landed scaffold. When runs crack an architecture, change the deciding lessons,
observation axes, and decision topology rather than patching one correction inside the same chain. Log every dead end
in `## Tried and rejected` and append any newly observed frontier reflex to `references/precedents.json`.
