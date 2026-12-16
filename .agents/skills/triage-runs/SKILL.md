---
name: triage-runs
description: After the platform's run (single response by default, or two responses when both are provided), save the response verbatim and set RUNS, have run-triage map each loss result by result while the determinism-judge replays the Holistic Audit v6 in holistic mode, write the Valid Stump? answer (How is each model stumped?) into submission.md directly after the Final Recommendation, record the score, and route the build (submit, fix determinism, fix the asks, rebuild a surface trigger, redesign).
argument-hint: taskNN [the score(s), or nothing if runs/rubric.md carries them]
effort: medium
---

# /triage-runs

The build in `$ARGUMENTS` is on the platform and its response is back (the platform now produces Response 1 only; if two
responses are supplied, both are handled). Invoke `build-pipeline` first. No solver runs here: the platform's saved
response(s) are the only evidence.

1. **Save the evidence verbatim**: save Response 1 as `runs/run1.md` (or a versioned name recorded in `pipeline.json`
   `runs.files`, e.g. `runs/archN_run1.md`), plus `runs/run2.md` only if a second response was provided; save the rubric
   (criteria, weights, pass or fail) as `runs/rubric.md` when given, and any run files in `runs/run1_files/` (and
   `run2_files/` if present). Archive any earlier cut's runs into `runs.void` first. Missing Response 1: ask once and
   stop; scores missing: ask, go on. Do NOT wait for Run 2 when the platform only produced Response 1.
2. **Record the run(s)**, set `runs.single_response: true` (when only Response 1 exists), record the score(s) when given
   in `pipeline.json` `runs`, and set `status` `RUNS` immediately once Response 1 is saved (the `stump` gate binds from
   there). The bar is under 50 (on Response 1 alone in single-response mode, or the pair average when two exist);
   exactly 50 fails. A run is re-run only for a reason written into `runs.history`, never to draw a lower score.
3. **Spawn two agents in one message, in the background**, each with the absolute task folder: `run-triage` (writes
   `runs/triage.md`) and the `determinism-judge` in holistic mode (writes `runs/holistic_check_v6.md`). This command
   licenses both. First `python3 .agents/skills/determinism-check/holistic.py taskNN --check` must exit 0.
4. **Read both against the design note.** Losses where the `## Effort test` priced them are the design working; a
   result a run earned that was priced lost is a reflex (its line goes to `precedents.json`). Response 1 (or the pair
   average when two exist) should land under 50 while missing the call for analytical reasons across two or more hard
   steps. Record the audit in `pipeline.json` `holistic` (the entry `/holistic-check` gives) and say in one line each
   where it and the triage disagree. Nothing is fixed on the in-house audit: a failed one goes on top of the hand-over
   with its must_fix list and `Routes:` line, and the author decides.
5. **Write the stump answer into `submission.md` now**, mandatory, before the scores and whatever the route:
   `## How is each model stumped?` directly after `## Final Recommendation`, from the triage's draft, per hard step
   missed under its `Independent step N` label, with **Where it fails**, **Why it's fair** and **Why it takes
   reasoning** from `Response 1`'s own text (and `Response 2` if a second response exists) (`submission-writeup`). Emit
   it from the generator, every figure and quote asserted against the saved response(s) and `figures.json`, and rebuild
   the blocks only; then `python3 .agents/skills/submission-writeup/stump_block_check.py taskNN` and
   `python3 .agents/skills/determinism-check/figures_check.py taskNN` must both exit 0 before anything is handed over.
6. **Route** on the verdict. `SUBMIT`: the paste in order (Final Recommendation, the stump answer, Supplementary
   Questions, Step-by-Step, Alternative Answers / Paths) with the Reward block filled; once the author confirms, set
   `SUBMITTED` and commit `SUBMITTED (taskNN): <call>, run 1 <x>` (or pair average). `FIX_DETERMINISM`:
   `/fix-determinism taskNN <the run's method and why it is defensible>`. `SURFACE_RISK`: the named trigger rebuilt as
   analysis or made texture in the generator, the free gates re-run, the pack re-cut, new run. `FIX_ASKS`:
   `/fix-rubric taskNN`. `REDESIGN`: a `## Tried and rejected` line, `status` `DESIGN`, `/build taskNN from 2`.
   `RUBRIC_EDIT`: the criterion and its corrected text to the author, who re-runs the evaluation; then run this again.
7. **Record the lesson** (the spread, the classes, the score(s), the route) in `runs.history`, and commit and push under
   the build's status (`AGENTS.md`, Git).

**Report:** score (or that it is owed), the counterfactual score, Response 1's losses and first wrong step (class and v6
label; plus Response 2 when present), each independent step made or missed, the audit's five-line summary, score and
must_fix list (and where it disagrees), the stump answer with the `stump` gate's verdict, and the route.
