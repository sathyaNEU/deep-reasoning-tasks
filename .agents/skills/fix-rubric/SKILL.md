---
name: fix-rubric
description: Repair a build whose runs lost for analytical reasons but whose two-run average came back at 50 or more (triage FIX_ASKS), by reworking the steps and asks so two or more hard steps carry the points and each run has to miss two hard steps and the call. The steps that held stay frozen; freeze.py and effort.py prove the scope before new runs.
argument-hint: taskNN [nothing if runs/triage.md carries the result]
model: opus
effort: high
---

# /fix-rubric

The build in `$ARGUMENTS` came back from `/triage-runs` with `FIX_ASKS`: analytical losses, yet the average reached
50, because the runs earned steps whose only difficulty was a reflex, a hard step carried too small a share, or the
losses sat on one hard step. A run that misses one step keeps 60 to 75 on the v6 shape, so the pair averages under 50
only when its runs miss two or more hard steps and the call: rework so a careful run does (one run above 50 is fine
when the average holds). Steps both runs lost as the chain predicts stay; boxed at one hour.

**The core is the architect's.** Spawn one `stump-architect` with `runs/triage.md` (the stronger run's earned results
first) to rework `generator/core.py`, the note's `## Stump core` and `## Build brief`; this thread executes the brief
and proves the scope. Invoke `supplemental-stumping`, `stumping` and `build-pipeline` first, and read
`runs/triage.md`, `runs/rubric.md` and both runs (if missing, run `/triage-runs` first and stop).

1. **Freeze before any edit**: `python3 .agents/skills/build-pipeline/freeze.py snapshot taskNN`.
2. **Read where the points went** (the triage's earned map): each criterion the stronger run earned is instruction,
   a figure no stump touches (cut it), a figure a lost stump moved by less than its band (replace it), or a step it
   made (a reflex by the runs' evidence: rebuild it or add an independent step). Surface losses are no lever.
3. **Rebuild the earned steps.**
   - A reflex step is rebuilt around the move beyond it (the same quantity where this world breaks a precondition of
     the textbook method), or replaced by a consequence of a stump the runs lost (the estimate for every member, the
     rejected option on the same footing, the distance to the line). A method or estimator choice decides each hard
     step; none turns on a field reading, a filed rule, a planted row or a built-in factor.
   - Three or more independent steps, two or more hard, each ending on its result in its `Independent step N`
     section, its figures moving with its own stumps only (a figure two steps move is Combine work, never asked for);
     a step whose share passes 30 is split, never padded. One to four hard, multi-faceted asks: a rebuilt result
     joins an existing ask as a facet first.
   - The prompt changes only where a result must be asked differently (unit kept, no rounding added, `leak.py` and
     `voice-check.py` green; the author re-voices it). The steps that held and the Final Recommendation stay.
4. **Assert, rebuild, prove the scope.** `checks.py` asserts each rebuilt result's hurried figure outside its band and
   the rivals inside; `effort.py` shows any two hard steps lost, and the pair estimate, at 45 or under. Rebuild twice
   (byte-identical), redraft the blocks from `figures.json` (`submission-writeup`), run `gates.py taskNN --full`, then
   `freeze.py check taskNN --mode rubric` (exit 1: a step that held moved; undo it); one `determinism-judge` re-judges.
5. **Hand back.** Re-cut both zips, append to `pipeline.json` `returned` (`repair: "rubric"`), set `status` `READY`, add
   a `## Tried and rejected` line per step rebuilt, and commit `RESHIPPED (taskNN): results rebuilt, <which>` with the
   zips and `golden/` force-added (`AGENTS.md`, Git). The author uploads, regenerates the runs and runs `/triage-runs`.

**Report:** the pair estimate before and after (`effort.py`), the steps rebuilt or replaced, the `freeze.py` verdict,
the judge's verdict and the zip paths. No solver.
