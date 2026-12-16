---
name: submission-writeup
description: Draft or revise submission.md, the answer blocks the author pastes into the platform (Final Recommendation, How is each model stumped?, Supplementary Questions, Step-by-Step, Alternative Answers / Paths), and every golden deliverable in the golden ZIP. Invoke whenever a submission.md is written, rewritten or reviewed ("write the submission", "draft the answer", "do the golden for taskNN") or a review says a block is thin.
---

# Writing the answer blocks

`submission.md` holds the blocks the author pastes into the platform's fields. The platform builds the rubric from
the prompt, the Final Recommendation, the Supplementary Questions and the Step-by-Step, on the v6 shape (AGENTS.md,
`supplemental-stumping`); the Alternative Answers / Paths box sets the bands and is checked for real pins. So each
step's result is stated plainly in its own section, and the prompt asks for it. Write the blocks after the build and
`determinism-check`, then run `golden-realism` on the files.

## Every figure is emitted, never typed

- The generator writes `generator/figures.json` (the call, each step's results, each supplementary answer, each
  route in the box, the hurried pass's figures) and the blocks are drafted from it. Every figure recomputes from
  `target/`; `python3 .agents/skills/determinism-check/figures_check.py taskNN` fails any number absent from it.
- The Supplementary Questions and the result lines state the core's graded figures (`generator/core.py`'s
  `figures`) and no others. The Final Recommendation states only figures a single step's result line states, at the
  same rounding, in the sentences after the call sentence and never inside it: every figure in the blocks becomes
  rubric evidence, and a Combine figure (two steps) would invite a criterion graded across steps. Counts, rebuilt
  totals and bases every route reaches sit in the numbered sub-steps, where no criterion is generated.
- A step names the file and method behind each result, never walking arithmetic or narrating cleaning. An estimated
  clock time is never graded, only what the data force (the owner, the order); shared figures share one rounding.

## The blocks, in order

`python3 .agents/skills/submission-writeup/steps_block_check.py taskNN` (gates.py's `steps` gate) checks the order,
the labels, the result lines and the box.

0. `## Tags` (not pasted): the domain and subdomain in the client's wording (`guidelines/client/domains.txt`, or the
   Batch 5 domain's name), the task type and the analysis type, in two or three lines.
1. `## Final Recommendation`: the first sentence is the call and the alternative it rejects, the sentence the
   rubric's one recommendation item grades (the call only), with no figure in it; then, as every client example
   does, one to three sentences giving the deciding figures, each from one step's result line as `figures.json`
   states it (the guide's FX: which portfolios move, to what, and what the cuts cost a year), never a Combine figure.
   No band, condition or "subject to"; a hold is a call.
2. `## How is each model stumped?`: once Response 1 is saved (single-response default, or both responses when a pair exists), directly after the Final Recommendation (below).
3. `## Supplementary Questions`: one numbered entry per ask, one to four, in the prompt's order.
4. `## Step-by-Step`: `Independent step 1` to `Independent step N`, three or more, then an optional `Combine`.
5. `## Alternative Answers / Paths`: the valid routes, then the tempting wrong approaches.

Nothing else: no `## Critical Components`, no Recommendation section inside the Step-by-Step, no key assumptions, AI
disclaimer, placeholder or TODO; no markdown table and no filler (robust, leverage, seamless), both LLM tells.

### Supplementary Questions

- Group the entries by file under `### <file.ext>` (the golden file's own name), each file described in one line
  (its rows and figures); every described feature becomes a one-point criterion, so keep the line short.
- Under each ask number, one line per member, period or option as `a.`, `b.`, `c.`, in the exact unit asked, at one
  precision, with its band where reasonable methods differ (at least 3 per cent each side for a modelled figure).
- Every figure belongs to exactly one independent step; none needs two steps right (that is Combine work, never
  asked). An ask owing a row set gets every row.

### Step-by-Step

- Each section opens on the quantity it produces, in the deliverable's words (`Independent step 2: Onsets in the
  last three weeks once every report is in`), then three to five numbered sub-steps of one or two sentences naming
  the shipped file, the method and the figure.
- The sub-step that makes the hard judgment states the hurried method and its figure from `figures.json` beside the
  golden's, and why the data rule it out.
- The step ends on `Result:` with the answer, its unit and band, never a method; it owns two or more asked figures.
- No step names or reads another: the gate fails "step N", "stepN" or "RN" for another step inside a section (write
  R^2, never R2). Only Combine joins results.
- Every random step states its seed, and the call holds across seeds. Cite a pinned convention ("per the
  surveillance protocol"), never restate it; name only files the pack ships.
- **Combine** (ungraded): how the independent results assemble into the final recommendation in plain domain language
  (never recite internal generator scaffolding such as "drop-one lattice", "Cartesian method grid", "0/N flips", or
  "F1/F2/F3 closed-archive falsification"), why the main shortcut or alternative changes the decision, the pins that
  anchor the estimand, and the decision margin.
- **Golden deliverables** use authentic domain-native sheet names and structures (never `Step1/2/3`, `Falsification`,
  `Method Grid`, `Drop-One`, or `Robustness & Routes` boilerplate tabs). Internal variant batteries and factorial checks
  belong only in `generator/core.py`, `checks.py`, and `DESIGN_NOTE.md`.

> Independent step 1: Testing-adjusted excess cases a week by district
> 1. Ranked districts on raw weekly cases in `case_line_list.csv`: Brenton leads at 63 a week (the hurried read).
> 2. Joined `lab_testing_volumes.xlsx`: Brenton's tests doubled while positivity held; fitted weekly cases on tests
>    and season per district and took the excess over the fit.
> 3. Result: excess cases a week, Harlow 41 (90 per cent interval 33 to 49), Brenton 9 (2 to 16).

### Alternative Answers / Paths

Drafted from the note's `## Alternative paths` and `core.py`'s family and shortcuts, figures from `figures.json`,
one numbered line per route under a `Valid routes:` line and a `Tempting wrong approaches:` line:
- **Valid routes**, up to six: another way a competent analyst could answer a hard step and still reach the call (a
  different denominator, window, outlier rule, model or reading of a prompt sentence), with the figure it gives,
  inside its step's band (or the band widens). Where the method is forced, one line saying why.
- **Tempting wrong approaches**, one or two: the route, its figure, the call it produces and what rules it out (a
  quoted line from the prompt or a file, a data check only the golden's reading passes, or the field's standard
  practice). "It fits better" rules nothing out unless a shipped document says so.
- A valid-looking route that reaches another answer with nothing ruling it out is a fork: pin it through
  `/fix-determinism` or accept both answers. One across the line is a knife edge and goes back to the architect.

## How is each model stumped?

The form's Valid Stump? question, mandatory once Response 1 is saved (single-response default: `runs/run1.md` or the
file listed in `pipeline.json` `runs.files`, plus `runs/run2.md` only when a second response exists):
`/triage-runs` saves Response 1, sets `status` `RUNS` and writes this block in the same pass, before the scores and
whatever the route. It is never written before Response 1 arrives. Its gate is
`python3 .agents/skills/submission-writeup/stump_block_check.py taskNN` (gates.py's `stump` gate).
- Exactly one `## How is each model stumped?`, directly after `## Final Recommendation`, 250 words or more, taking
  `Response 1` by name (and `Response 2` as well only when a second response is on file).
- One section per hard step missed, in step order, headed by its Step-by-Step label, with three labelled paragraphs:
  - **Where it fails.** What `Response 1` (and `Response 2` if present) filed for the step (its figure beside the
    golden's and the band) and what it did instead, quoted verbatim where it names the choice (a sensitivity kept,
    counter-evidence set aside). A response that made the step is said to have made it.
  - **Why it's fair.** Where the evidence sits (the files and the figure), that the definitions were read as
    written, and why a careful analyst would find it: not a planted defect (its footprint outside the deciding
    units) and not one sentence buried in the files.
  - **Why it takes reasoning.** The obvious repair, the wrong figure it still files and the fact that refutes it;
    then what the estimate takes instead, and why it stays hard once you know where to look.
- A closing line on the independence: which steps `Response 1` made and lost, what it filed (its figure and its call),
  and that it missed for an analytical reason, not a misread or a planted detail (the guide's "How the test responses
  missed").
- Every quote is verbatim from the saved response(s) (the gate fails one it cannot find); every golden-side figure
  comes from `figures.json`. A route a response defends is ruled on with a figure; if it moves the call with the other
  steps right, it is a fork for `/fix-determinism` before submission.
- A hard step landed cleanly gets no section. Whether the build is submitted is the triage's call on the score under 50
  with the call missed (`build-pipeline`), never this block's.

## The golden ZIP

- `golden.zip`, built from `golden/` by the generator, holds exactly the files the prompt requests in the requested
  formats: a CSV, a workbook and at most a deck; a written document only as the rare exception the prompt asks for
  with a reason. A missing, extra or mismatched file blocks confirmation.
- Every asked answer appears as text in one of those files; nothing decisive sits only in an image.
- One set of numbers everywhere: the blocks, the files, the tables and the charts agree at the same rounding.
- The call is one sentence on the workbook's first sheet or the deck's first slide, naming what it rejects. Where
  the file allows, a routes sheet shows what each tempting shortcut gives beside the golden's figure.
