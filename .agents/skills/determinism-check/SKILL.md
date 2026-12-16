---
name: determinism-check
description: "The determinism spec, result by result: each result's estimand filed literally with the method left open, bands set by running the rivals, the semantic fork table, the pinning list, the variant battery, seeds, forcing on both sides, figures.json and figures_check.py, and the judge (the platform's Holistic Audit v6 through holistic.py: determinism mode before the runs, holistic mode on them). Invoke while the results chain and the generator are written and on the finished build; the judge thread is spawned only at stage 4, once after a fix (/fix-determinism, /fix-rubric), by /triage-runs or /holistic-check, or when the author asks."
---

# Determinism

A build is deterministic when a reader who follows the shipped sentences word for word, inferring nothing the files
do not say, lands on the golden. The platform's audit reads that way. Builds fail it one way: the golden holds only
under a reading the author supplies while the literal text supports another. So determinism is built, not inspected.

## 0. Per result (every independent step's result, not only the call)

- **Pinned.** Each result's estimand (population, including members not yet observed at the as-of date; outcome;
  window; unit; comparison) is filed so its literal execution is the golden. The method stays open. The population
  the prompt names is the one the golden prices: on it the golden's own steps give the golden's call, and a golden
  that recounts or redefines a group names that group in the prompt (the review guide's Fix and resubmit example).
- **Banded.** Where reasonable methods differ, run every defensible rival on the clean truth and state the band they
  span beside the figure in the answer blocks (the prompt sets no rounding, so the band is what the rubric grades).
  The band is at least 3 per cent of the value each side or the spread of the defensible variants, whichever is
  wider. Every figure is graded against the golden with no follow-through, so a band that excludes a defensible
  rival fails, and one wide enough to absorb a slip in another step or to hold the hurried figure grades nothing:
  `checks.py` asserts the hurried figure outside it by a margin. `generator/effort.json` carries each result's
  golden, band and `figures.json` key; `effort.py` refuses a golden that differs from the blocks.
- **Described as the code runs it.** The blocks name every choice a rebuild makes (the grid and its phase, how end
  terms are filled), because the judge executes the sentence. A setting the blocks' own named check refuses is
  ruled out by its figure; it never widens a band.

## 1. WHAT is filed, HOW stays open

- **The WHAT** (population, outcome, window, unit, comparison, inclusion, threshold) is fixed by the question or one
  filed sentence at authority, stated once, never worded so the literal reading is the easy answer. The comparison
  (whose rates, which pool, which peer group) is WHAT, so a hard step that is a comparison choice cannot be saved.
  A source the golden completes says in its own documentation that it does not hold every member (never how many).
- **The HOW** stays open only when something forces it: the data's structure rules out the other methods
  (preferred), a governing standard's general method, or a filed selection criterion in general terms that never
  names the method (`references/forcing-the-answer.md`). The data separates every reasonable candidate with margin,
  asserted. A filed method makes the step rule application; nothing forcing it leaves two methods standing.
- **Stumps are analytical or methodological**: a method or estimator choice decides each hard step, never a reading.
  If a literal estimand makes the call easy, the stump was a fork: redraw the step (`stumping`), never keep the
  estimand vague. What stays open is a method, not a knob (a tolerance, a cut-off, a rounding, a nearest-k): if
  any value of it is as defensible as another, it is a convention to settle.
- **Forcing traps, checked before data is cut:** convergence by insensitivity (the estimators agree because the
  graded quantity cannot see what they differ on); smooth data (a pack at chi-square per degree of freedom far below
  1 separates nothing, so set the graded precision from the spread on realistic noise); collinear forms (two forms
  that agree to first order over the record's range fit within noise at any volume, so enumerate the forms before
  the routes); one grouping asserted where the records license several (per unit, per parent, shrunk to the pool,
  collapsed to a binary); two corrections of one graded quantity, or a term added to a fitted specification, which
  nothing separates without naming the separating property (the step is the wrong shape: redraw it); a refusal rule
  that lives only in the generator, which is not in the bundle.
- **The golden may not know what the generator knows.** Every constant the golden's estimator shares with the world
  (a threshold, a share, a time constant) is filed at the golden's value in a file a real organisation holds, or
  estimated from the pack with its spread carried into the band. The note's `## Pinning list` names each and its
  home; `checks.py` asserts each filed value (never use a balance point or split threshold that no shipped file holds).
- **The variant battery (internal verification).** Every modelled transport is rebuilt inside `core.py` and
  `checks.py` across every convention the field uses (each base or threshold at the field's values, each alternative
  source, each component in and out, pooled against per group): twelve or more variants, each filing the golden call
  or ruled out by named data in the fork table. The bands come from the battery; the note's `Variant battery:` line
  records the count and result. Keep Cartesian method grids and drop-one factorials strictly inside `core.py` and
  `checks.py`; in `submission.md` `Alternative Answers / Paths`, list up to six clean, domain-native valid routes and
  never paste a Cartesian method grid or drop-one table into `Combine` or golden workbooks (`surface.house_template`).
- **Seeds.** Every random step (a bootstrap, a simulation, a random split, a stochastic fit) has its seed fixed and
  stated in the blocks, and the call is the same at other seeds. A random replay the golden shares with an analyst
  (a corpus filed only by its distribution) is swept over eight seeds or more, the golden converged where its
  figure stops moving, and the band carries an ordinary draw's spread.
- **Pins.** Never file a procedure, basis or formula whose literal application gives another answer, and read every
  new pin's literal execution against every graded quantity, not only the fork it was written for. Before a repair,
  the fork-is-the-stump test: a pin that tells the reader the one question the hurried route was not asking hands
  the step over. After a pin, list the reflexes for what remains: a reflex that reaches the golden spends the step.
  The unpinned definition trap (the review guide): if the runs missed only because they took the other reading of a
  definition never pinned, pinning it removes exactly what made them miss, so the repair pins it and adds or
  strengthens a genuinely hard independent step; with nothing else hard, the verdict is Rebuild.

## 2. The literal reader and the fork table

On paper before data is cut and again on the finished pack: execute the prompt and every filed definition and rule
word for word; where the text is silent, list every option and compute each. It passes only if every literal reading
gives the golden, each differing reading violates a quotable shipped sentence, or the records make them converge
(asserted on figure and counts). The easy answer comes from an easy method on the same literal estimand, never from
another reading. The result is the note's `## Literal reader` line. The `## Semantic fork table` (rows `SF1`, `SF2`
...) writes it down: one row per term of the main ask and per convention the computation needs (as-of, inclusion,
grain, rounding path, tie-break), with the golden reading, each alternative, the call under it, and the sentence that
rules it out or `same call`. The stump is never a reading. `precut.py` refuses an open row; `checks.py` asserts each.

## 3. Close every convention

- Walk the 22 axes of `references/forcing-the-answer.md` into the note's `## Closure table`, one row per axis with
  the reading and the move, axes that cannot move the answer today included (`precut.py` refuses a missing row).
- Close with the strongest move that holds: C1 converge, C2 confirm, C3 corridor, C4 separate. An inert convention is
  settled by showing it inert (every licensed reading prints the same call, asserted) or by one WHAT sentence at
  authority, never by filing a method or a clock. A C3 corridor buys the call and can forfeit the figures: check
  every graded figure across it.
- The deciding configuration is in the record. Where an open method's honest family spreads past a figure's bin,
  grade the unit the decision is made in or the precision the data carry (the set, a band, whole millions); never
  file the method.
- Bins: for a value `v` printed to unit `u` the distance to the edge is `u/2 - abs(v - round(v/u)*u)`. Every graded
  figure sits mid-bin, its flip condition stated as a number; a chained rounding has an edge at every link; the
  verifier recomputes the distance from the shipped figure. In bins, the hard step's own worth exceeds the spread
  across defensible subgroups plus the golden estimator's sampling interval.
- A free parameter in a hard step holds at every value a reader can defend, from the naive one to the field's own,
  or a shipped fact fixes it. The graded term is the governing document's own word. A record-handling rule
  (reopened, amended, re-keyed records) is filed or forced by the data.
- Convergence is proved against a rival's family, never the golden's own, and the call's robustness is not the
  figures' determinacy: measure each graded figure's spread across the surviving candidates against its precision.
  Pin at authority, once (the prompt carries the question and no convention) and sweep the pack for counter-pins.
  No artifact ranks the candidates wrongly, except a declared distractor that a shipped fact rules out.

## 4. Forcing on both sides, and the alternatives box

`effort.json` `forcing` holds the call on both sides: the golden family (three or more defensible rivals run on the
cut pack) on the golden's side of the line, the shortcuts across it, and the call holding when each fitted input
moves by its defensible spread (20 per cent where none is known). `effort.py` prints the nearest distance. Design the
margin in: the call's nearest approach stays beyond twice the spread of the defensible forms of every fitted step.
The note's `## Alternative paths` drafts the Alternative Answers / Paths box from the same runs: each valid route run
in code, reaching the call inside its step's band (these figures set the rubric's ranges), and each tempting wrong
approach with its figure, its call and what rules it out (a quoted line, a data check only the golden's reading
passes, or the field's standard practice; "fits better" rules nothing out unless a shipped document says the method
is chosen that way). A route that reaches another answer with nothing against it is pinned in a document or both
answers are accepted; one across the line is a knife edge and the task is reworked.

## 5. Assert, verify, figures.json

- `checks.py`, and again `verify.py` (reads only the shipped bundle, on a code path sharing nothing with the
  generator), assert: the literal reading's answer is the golden; every C1 equality on figure and counts; every C2,
  C3 and C4 cell; every `SF` row; every pinning-list value; the variant battery; the seeds; every graded figure's
  bin distance; two consecutive builds byte-identical.
- The generator writes `generator/figures.json` (the call, each step's result, every route in the box, every
  deliverable answer), each constant read from its own parameters, and the blocks are drafted from it.
  `python3 .agents/skills/determinism-check/figures_check.py taskNN` exits 0 (1: a number missing; 2: no file).
  Rerun the whole chain before reading a failure: a key written by two scripts fails on a partial rebuild.
- Every graded figure is printed at one precision everywhere, never coarser than its band supports (the gate cannot
  see that). A robustness claim holds over the whole range it names; a clause saying what another method gives is a
  graded claim, so compute it; a figure no ask requests leaves the Supplementary Questions.

## 6. The judge

The `determinism-judge` (one thread, Opus 5.5 at high) replays the platform's Holistic Audit v6
(`guidelines/client/quality-checks/holistic-audit-v6-2026-12-07.md`) word for word, on the workspace `holistic.py
taskNN [--mode determinism]` fills from the prompt, a fresh unzip of `target.zip`, the four answer fields and, in
holistic mode, both responses with their files. It reads nothing else and is never a solver.

- **Determinism mode**, once at stage 4 beside the leak reader (both under one hour): Step 0, Part A and Part B, with
  Gates A to E of `guidelines/determinism_judge_system_prompt.md` beside them. Each deciding figure is derived from
  the files before it is compared; a fork list of twelve or more is run in code; the box's valid routes are run and
  its wrong approaches' pins checked; every figure the blocks claim for a short route (each wrong approach's figure
  and call, each Step-by-Step sub-step's hurried figure) is recomputed from the fresh unzip, since the review checks
  claims about what a shortcut gives; the population the prompt names is priced and gives the golden's call; the
  seeds are checked; a pin is quoted for every decision point that could move the call, or NO PIN FOUND. It never prices difficulty (`precut.py`, `effort.py` and the skeleton guard hold that).
  It writes `determinism_check_report.md`: DETERMINISTIC or NOT_DETERMINISTIC, APPROVE, FIX_NOW or SEND_BACK, fixes.
- **Holistic mode**, from `/triage-runs` and `/holistic-check` once both responses are saved: the whole audit, written
  to `runs/holistic_check_v6.md` with the rubric table, recorded and flagged, never fixed on.
  `references/holistic-calibration.md` compares in-house replays with the platform's audits.
- **The pin is in the prompt or the data, never in the blocks.** A rival that moves the call with NO PIN FOUND is
  SEND_BACK (a WHAT pin in the pack or a wider margin, through `/fix-determinism`, boxed at one hour); one that moves
  a graded figure but not the call is FIX_NOW, settled in the blocks by a band or a refuting figure and shipped
  without a second judge. A verdict covers the md5s in its `manifest.json`: re-judge once only when a fix moved a
  graded figure, the prompt or the pack.
- **The brief.** In determinism mode it may name every Pinning-list convention (never the golden's values) for the
  judge to vary the field's ways; in holistic mode it names the task and the mode only.
