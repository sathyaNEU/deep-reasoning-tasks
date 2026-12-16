---
name: fix-determinism
description: Repair a build where a run took a defensible alternative (triage FIX_DETERMINISM), the determinism judge found a fork, or a reviewer returned it as not deterministic. Closes the fork so the literal reading is the golden without moving the call or any graded figure, proves the scope with freeze.py, re-judges once and re-ships.
argument-hint: "taskNN <the finding: the run's alternative method, the judge's fork or the reviewer's note>"
model: opus
effort: high
---

# /fix-determinism

The build in `$ARGUMENTS` has an open reading: a run took a sound method the prompt allows to another answer, or a
judge or reviewer found two defensible answers. Make the shipped text, read literally, land on the golden it already
has, without touching the steps or the rubric; boxed at one hour. Invoke `determinism-check` and `build-pipeline`
first. A finding not in `$ARGUMENTS` is read from `runs/triage.md` or `pipeline.json`, or asked for once.

1. **Freeze before any edit**: `python3 .agents/skills/build-pipeline/freeze.py snapshot taskNN`. Read the note's
   `## Semantic fork table`, `## Closure table`, `## Literal reader` and `## Tried and rejected`.
2. **Classify the finding** as a new fork-table row `SFn` (the term, the golden reading, each reading the judges took,
   the call or figure under each): an open reading (`semantic_fork`, `underspecified_objective`,
   `competing_defensible_answer`), an ask worded two ways (`prompt_ambiguity`), or a figure that does not recompute or
   a fact no file carries (`solution_incorrect`, `missing_input_data`, `answer_contradicts_files`).
3. **The fork-is-the-step test, first.** Close the WHAT, never the HOW: a filed method makes the step rule
   application. If closing the fork either way puts the hurried figure inside the step's band, the difficulty lived in
   the fork: stop, add the `## Tried and rejected` line, set `status` `DESIGN`, report the step for `/build taskNN from
   2`. Where the only closure would name what the step recognises, spawn one `stump-architect` with the finding to
   give the step a referee slice or redraw it in `generator/core.py`, then rebuild. A band widened to what the honest
   family spans is re-run through `effort.py`; one that now holds the hurried figure means redesign. The unpinned
   definition trap (`guidelines/client/review-guide-2026-12-08.md`): if the runs missed only because they took the
   other reading of this fork, the pin removes exactly what made them miss, so the repair also adds or strengthens a
   genuinely hard independent step through the `stump-architect`; with nothing else hard, it is a Rebuild (`status`
   `DESIGN`, `/build taskNN from 2`).
4. **Close it with the strongest move that holds** (the closure moves in `determinism-check`): C1 converge (every
   reading selects the same rows and figure, asserted on figure and counts; preferred, as it adds no sentence), then C2,
   C3, C4; or one pin at authority in the governing document, never the prompt, fixing the WHAT in business wording,
   read as the runs would read it so it names no step's quantity. A figure that does not recompute is fixed in the
   generator and the write-up redrafted from `figures.json`. A `prompt_ambiguity` tightens that ask's wording only (its
   unit kept, no rounding added, `voice-check.py` green); the call sentence is frozen.
5. **Assert, rebuild, prove the scope.** The `SFn` row goes into `checks.py` and `verify.py`; rebuild twice
   (byte-identical); `python3 .agents/skills/build-pipeline/gates.py taskNN --full`; then `python3
   .agents/skills/build-pipeline/freeze.py check taskNN --mode determinism`. Exit 1 means a frozen item moved: undo it.
   Only a golden that was itself the non-literal figure may move, with `--allow <figures.json key>` and the reason.
6. **Re-judge once when the fix moved the prompt or the pack**: one `determinism-judge` in determinism mode (this
   command licenses it). APPROVE: go on. FIX_NOW: make the answer-block edits and ship. SEND_BACK: stop and report.
7. **Re-ship.** Re-cut both zips (`audit_containers.py taskNN` exit 0), append to `pipeline.json` `returned` (`repair:
   "determinism"`), set `status` `READY`, add a `## Tried and rejected` line, commit `RESHIPPED (taskNN): determinism,
   <the fork and the move>` with the zips and `golden/` force-added (`AGENTS.md`, Git); the author re-uploads.

**Report:** the fork in one line, the move, the `freeze.py` verdict, the judge's verdict, the zip path. No leak reader
unless a document's wording changed near a hard step; no solver.
