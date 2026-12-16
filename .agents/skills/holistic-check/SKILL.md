---
name: holistic-check
description: Replay the platform's Holistic Audit v6 in-house through the determinism-judge, in holistic mode on a build whose platform response is saved (single-response default on Response 1 per v6 No-output rule, or both responses when a pair is present: correctness, determinism, the step map, its own rubric grading against 0.50, the independent-steps test) or, with "determinism", the pre-platform pass (Step 0, Part A and Part B). Records the predicted verdict, score and must_fix list in pipeline.json and flags them to the author; fixes nothing.
argument-hint: taskNN [determinism]
effort: medium
---

# /holistic-check

The platform runs its Holistic Audit v6 once Response 1 is back (single-response default; no Run 2 is required), and a
fail blocks the submission. This command runs the same audit here first, on the same inputs, through one
`determinism-judge` that follows the client's text word for word. It licenses that one pass. No solver runs here.

1. **Inputs.** The build in `$ARGUMENTS` has `prompt.txt`, `target.zip` and the four answer blocks in `submission.md`.
   Holistic mode needs Response 1 (`runs/run1.md`, or the file(s) named in `pipeline.json` `runs.files`) and, where
   the author has them, `runs/run1_files/` (plus `runs/run2.md` and `runs/run2_files/` only if a second response was
   produced); without run files each run is graded from its response alone. In single-response mode `holistic.py` fills
   Run 2 under the v6 Unusable runs -> No output rule so the gate is graded on Run 1 alone. Missing Response 1: ask once
   and stop. With `determinism`, no runs are needed.
2. **Check before spending the pass**: `python3 .agents/skills/determinism-check/holistic.py taskNN --check` (add
   `--mode determinism` for the pre-platform pass). A non-zero exit stops here with its line. A WARN that
   `pipeline.json` does not record the prompt's rewrite goes into the report: the audit reads `prompt.txt`, so if the
   uploaded prompt differs, the author says so and the pass runs again on it.
3. **Spawn one `determinism-judge`** (its definition sets the model and effort) with the absolute task folder and the
   mode, and nothing else.
4. **Record it.** Read the report (`runs/holistic_check_v6.md` or `determinism_check_report.md`, each `_pass<n>`
   beside an earlier one) and append one entry to `pipeline.json` `holistic`: `date`, `mode`, `report`, `verdict`,
   `score`, `failed_checks`, `rubric` (`run1`, `run2` or `null`, `mean`, `stumped`), `correctness`, `determinism`,
   `steps` (`independent`, `hard`, `labels`, `heaviest_share`, `largest_item`), `first_break` (`run1`, `run2` or
   `null`), `must_fix` and the md5s of `prompt.txt`, `target.zip` and `submission.md` from the report's opening line.
   Where `runs/triage.md` exists, say in one line each where the two disagree.
5. **Nothing is fixed on it.** Fixes wait for the platform's audit or the author's word, and the answer blocks stay
   byte-identical. Flag to the author, on top of the hand-over: a failed audit with its must_fix list and `Routes:`
   line; a score/mean from 0.45 up (one rollout from failing); fewer than three independent steps or two hard; a step
   share over 30 or an item at 20 or more; a one-insight sentence with half the points behind it; Response 1 failing
   only one step's items; a hard step read as a catch or a construction tell.
6. **Commit and push** the report and `pipeline.json`, staged by name, under the build's status:
   `RUNS (taskNN): in-house Holistic Audit v6 <passed | failed>, score <n>` (`AGENTS.md`, Git).

**Report:** the audit's five-line summary, the score and failed checks, the must_fix list, the feedback with its
rubric table, the `Routes:` line, and where the audit and the triage disagree.
