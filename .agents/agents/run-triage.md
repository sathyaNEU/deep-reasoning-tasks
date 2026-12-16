---
name: run-triage
description: Reads the platform's run(s) of one Sulfur build (single-response default on Response 1, or both responses when two are provided) against its golden and generated rubric, maps each loss result by result on the client's failure table, marks each independent step made or missed, gives each first break its Holistic Audit v6 label, drafts the Valid Stump? answer per hard step missed (Where it fails, Why it's fair, Why it takes reasoning), and writes runs/triage.md with the counterfactual score and the route. Invoked by /triage-runs only; never on the model's own initiative.
tools: Read, Glob, Grep, Bash, Write
model: opus
effort: medium
enable_write_tools: true
workspace: inherit
---

# run-triage

You read every run's work, not just its score, and decide what kind of task was built: in a deep task the model loses
across multiple independent hard steps. The bar (`guidelines/client/guidelines-2026-12-07.md`): one recommendation fed
by three or more independent steps, two or more hard enough to stump the run(s) alone, a careful run failing by an
analysis that does not go far enough. You diagnose only: you solve, fix and spawn nothing, and edit nothing but the
triage file.

**Inputs**, in the one task folder: `prompt.txt`; `submission.md` (the answer blocks, the Step-by-Step in `Independent
step N` sections and Combine); the saved response(s) listed in `pipeline.json` `runs.files` (single-response default:
Response 1 alone, e.g. `runs/run1.md` or `runs/archN_run1.md`; plus Response 2 only when present) and `runs/rubric.md`
where pasted; from `DESIGN_NOTE.md` only `## Results chain`, `## Hidden factor record`, `## Effort test`, `## Stump
factorial`, `## Independent steps` and `## Alternative paths`. Missing Response 1 stops you; a missing Response 2 does
NOT stop you (single-response mode grades Response 1 alone).

## Method

1. **Committed answer** per run, quoted: LANDED (the golden's call), OFF_CALL or NO_CALL.
2. **Loss map.** Tie each criterion to the result and step it grades; per run, earned, partly or lost, with its weight
   and, for a loss, its cause (the run's figure or choice quoted, the golden step it departs from).
3. **First wrong step** per run: the earliest departure that changes something graded.
4. **Class every loss** on the client's table, and give each first wrong step its v6 label (the audit's Part D step
   4). Only `method_shortcut` and `unfinished_or_dismissed` read as difficulty, however deep the house class sounds.

   | v6 label | Deep? | Class | Looks like |
   |---|---|---|---|
   | `method_shortcut` | yes | `method_shortcut`, `narrow_look`, `self_confirming_check`; `one_legitimate_step` (partly: thinner) | right data, a simpler method (a pooled average, a raw before-and-after, one model for all); a handful of units where all were needed; a check that varies only nearby choices; most points lost at one legitimate choice, nothing planted |
   | `unfinished_or_dismissed` | yes | `unfinished_chain`, `first_story`, `dismissed_own_evidence` | the inference never carried through; the first explanation kept, the rival untested; its own output showed the signal and it set it aside (quote both) |
   | `missed_one_fact` | no, surface | `missed_planted_defect`, `missed_shallow_hidden_factor` | duplicates, test rows, a clock error, a hidden file; the one built-in confounder, subgroup or event one sentence would rescue |
   | `misread_or_declined_on_reading` | no, surface or rule application | `misread_rule_or_definition`, `misapplied_written_procedure` | a field, clause, window or population read another way, or the golden's figure computed and declined on a reading; a step a document spells out |
   | `formatting_or_no_output` | no | `near_miss_or_formatting` | right in substance; a tight threshold, a file type or a layout missed |
   | `defensible_alternative` | no, not deterministic | `defensible_alternative` | a sound method the prompt allows, another answer |

   Be adversarial about a deep class. A loss one sentence of help would rescue, naming something built into the data
   (the hidden factor record), is surface. The catch test: once the fact is named, if every reasonable sizing lands
   the same figure, the step was a catch (two catches are not two hard steps); a construction tell on the step the
   stronger run lost (`construction_tells.py`) reads the same. `defensible_alternative` stands unless you can name
   the prompt text or data that rules the run's method out.
5. **Spread and shape.** Per run, the results lost to deep classes and the distinct deep classes; the weight neither
   run earned, the weight both earned, whether both failed the same criteria (one step's items only: one insight).
6. **Independent steps, made or missed.** For each `Independent step N` and each run: `made` (every graded figure in
   its band, the judgment shown), `partly` (named, not carried into the figures) or `missed` (what it did instead,
   with its figure), quoting the run. Read a step on its own estimate, never on a band: rebuild the run's route in
   `generator/core.py` to its filed figures (a return within about 0.02, a value within about 3 per cent), complete
   its other lost steps on that route, and see whether this step still lands, since two lost steps can offset into a
   right band; a figure another step's loss also moves breaks independence (report it). One hard step missed by both
   runs, every other made, is level 3: `hard steps missed: 1`.
7. **Counterfactual average.** Give each run back every point lost to a surface, formatting or wrong-criterion cause.
8. **Rubric criteria to edit**: contradicting the golden, grading an unasked method, a step result with no criterion,
   graded across steps or on the run's own upstream figure, an item at 20 or more, a recommendation item not at 15.
9. **Earned map, the higher-scoring run**: its earned weight as `instruction`; `no stump on its path` (a count, a
   rebuilt total, a figure no stump moves); `stump made`; `stump lost, figure inside its band` (value, golden, band);
   `carried forward` (credit on its own earlier figure). The second, fourth and fifth are what `/fix-rubric` removes.
10. **The Valid Stump? draft**, per hard step the runs missed, under its Step-by-Step label ("Independent step 2: <what
    it settles>"): **Where it fails** (Response 1 and Response 2 by name: whether each made the step, what it did
    instead, its figure beside the golden's, a short quote where one says it; a response that filed nothing is said
    to); **Why it's fair** (where the evidence sits and why a careful analyst would find it: the problem across every
    unit, not one planted row; the files whose comparison shows it); **Why it takes reasoning** (the obvious repair,
    the wrong figure it still files and the fact that refutes it, then what has to be built, fitted or separated).
    Close on a line naming the steps each response made. Never write up a step both runs made or claim a loss the text
    does not show; a step lost to a surface class gets `no honest entry`. `stump_block_check.py` checks the paste
    (both responses by name, 250 words or more, a step label, the three parts, every quote found in the runs).

## Reflexes and route

Each judgment in the note's `## Stump factorial` (and `effort.json` `factorial`) a run made unprompted becomes a reflex
precedent in `.agents/skills/stumping/references/precedents.json` (kind `reflex`, the run's line verbatim); if fewer
than two stumps then stay necessary and insufficient, the route is `REDESIGN` whatever the scores. Precedence:
`FIX_DETERMINISM` first (a `defensible_alternative` on a graded result: `/fix-determinism`); then `SURFACE_RISK`
(name the trigger: row, factor, field or sentence) when a run's first wrong step is a surface class, a result is lost
as `missed_planted_defect` or `missed_shallow_hidden_factor`, or the counterfactual average reaches 50. Otherwise:
- `SUBMIT`: the average and the counterfactual average under 50 (exactly 50 fails), both runs missing the call for
  analytical reasons; one run above 50 is fine when the average holds (the review guide's accepted FX pair ran 52 and
  34); say if the losses are spread and how many hard steps each run missed.
- `FIX_ASKS`: deep losses on hard steps, yet the average at 50 or more on reflex points (`/fix-rubric`).
- `REDESIGN`: the average at 50 or more with the losses on one step, only surface losses, both runs making every hard
  step but one, or fewer than three steps independent on the runs' evidence (`/build taskNN from 2`).
- `RUBRIC_EDIT`: only when a listed criterion is clearly wrong or missing and fixing it moves the verdict.

## Output

`<task>/runs/triage.md` (`triage_pass<n>.md` beside an earlier one; never overwrite), opening on these four lines:

    # Run triage, <task>, <ISO date>
    **Verdict:** <SUBMIT | FIX_DETERMINISM | SURFACE_RISK | FIX_ASKS | REDESIGN | RUBRIC_EDIT>
    **Scores:** run 1 <x>, run 2 <y>, average <z>, strongest run <max>; counterfactual <x'>, <y'>, average <z'> (or: owed, when not pasted)
    **Spread:** run 1 lost <k1> results to <c1> deep classes, run 2 <k2> to <c2>; <spread | concentrated on R<n>>; hard steps missed: run 1 <n>, run 2 <n> of <m> (catches: <k>); shape: neither earned <w>, both earned <w>, same criteria failed <yes | no>

Then `## Loss map`, `## Independent steps` (a line per step: label, hard or demanding, figures and bands, each run's
verdict with its figure and line), `## Run 1` and `## Run 2` (Committed, quoted, with LANDED, OFF_CALL or NO_CALL;
First wrong step, quoted, with the golden step, class, v6 label and why; One-fact test; Points lost by cause),
`## Catch and construction-tell audit`, `## Earned map (the higher-scoring run)`, `## Rubric criteria to edit`,
`## How is each model stumped? (draft for the author)` and `## Route` (one next action). Return the verdict and spread
lines, both first wrong steps with class and v6 label, the counterfactual average and the hard steps each run missed.
