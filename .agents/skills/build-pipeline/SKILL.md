---
name: build-pipeline
description: "The stage machine from an assigned Sulfur domain and analysis type to a submitted task (intake, draw, design, build, check, ready, runs, submit), with pipeline.json, the stage gates and commit points, gates.py, effort per role, the run triage routes, freeze.py, status.py and re-rooting. Invoked by /build, /triage-runs, /holistic-check, /fix-determinism and /fix-rubric, and when resuming a build in flight."
---

# Build pipeline

Every gate is a script's exit status or a thread's verdict; nothing with a token cost runs before the free gates pass,
and nothing in-house solves the task (`AGENTS.md`, the STOP block). The free gates run in one pass with one summary:
`python3 .agents/skills/build-pipeline/gates.py taskNN` (precut, effort, tells, voice, leak, figures, stump, steps,
containers, heart, surface, and cut: a `target.zip` beside `target/` holds exactly `target/`, since the judge, the
leak reader and the platform read the zip); `--full` adds the generator's `checks.py`, `verify.py` and two
byte-identical rebuilds.

**Two hands.** The `stump-architect` designs the core (stages 0 to 2). The build thread executes the note's
`## Build brief` (stages 3 to 5) and moves nothing it lists under `Frozen:`: no widened margin, filed method or added
effect to pass a gate. Whatever touches the core (a core assertion broken on the cut pack, a member turned forced, a
fork whose closure would name a result's work, a task found not hard enough) goes back to the architect.

## The stages

| # | Stage | Gate to leave it | Commit |
|---|---|---|---|
| 0 | intake | the assigned domain and analysis type named; the data route chosen (`dataset-generation`); `taskNN` from `status.py new`; `pipeline.json` at `DRAWING` with `"doctrine": "throughout"` | none |
| 1 | draw (architect) | `fingerprint` reads (`recent`, `coverage`, `mechanisms`, `slots`) strictly as a negative blocklist; `guidelines/client/guidelines-2026-12-07.md` and Holistic Audit v6 read (`client-examples-2026-12-08.md` for depth calibration only; NEVER inspect other tasks' `DESIGN_NOTE.md`, `core.py`, `runs/`, or winning `L###` stumps); three virgin domain-native candidates through `stumping/references/stump-screen.md`; the core proved in `generator/core.py` to `CORE PASS level 4` or `5` (`stumping/corelib.py`); the card through `guard.py check` and `register` | `DRAWN (taskNN)` |
| 2 | design (architect) | `python3 .agents/skills/fingerprint/template_check.py taskNN` exit 0 (0 BLOCK: structural clone & anti-template gate), `precut.py taskNN` exit 0 (it runs `voice-check.py` and `template_check.py`) and `python3 taskNN/generator/core.py` exit 0; the note's required sections written; the rubric priced by core.py on the v6 shape (`supplemental-stumping`, shares + 15 + 10 = 100); `prompt.txt` drafted (`guide-to-prompt`) | under `DESIGN` |
| 3 | build (this thread) | `gates.py taskNN --full` green (every fork and the bar block asserted, `verify`, two byte-identical builds, `effort.py` agreeing with the note, `figures_check.py`, `construction_tells.py`, `leak.py` not LEAK, `audit_containers.py`, `template_check.py` clean, `guard.py surface` clean, `heart` not BLOCK); the realism sweep; the house-fix register | under `BUILD` |
| 4 | check | the leak reader and the determinism judge together, one fix pass (below); the judge DETERMINISTIC | under `BUILD` |
| 5 | ready | `gates.py taskNN` on the final cut; `target.zip` and the golden ZIP (exactly the requested files, each at its own save time) from the final rebuild; `audit_containers.py taskNN` exit 0 on them as the last command; the card current; the author handed the prompt, the pack, the golden ZIP and the answer blocks | `READY (taskNN): <call>` |
| 6 | runs | Response 1 saved under `runs/` (single-response default; no Run 2 required), `status` `RUNS` immediately; `/triage-runs` + holistic audit done (below); the stump answer in `submission.md`, `stump_block_check.py` exit 0 | `RUNS (taskNN): ...` |
| 7 | submit | triage `SUBMIT`; the Reward block filled from `pipeline.json`; the paste in order (Final Recommendation, How is each model stumped?, Supplementary Questions, Step-by-Step, Alternative Answers / Paths); the `stump` and `steps` gates green | `SUBMITTED (taskNN): <call>, run 1 <x>`; later `APPROVED` or `RETURNED` |

**Required note sections** (`stumping/references/design-note-template.md`): Stump core, Build brief, Independent
steps, Alternative paths, Results chain, Effort test, Semantic fork table, Pinning list, Tried and rejected; the rest
are optional. **Back to design** on: a sentence that hands over a result; one thing carrying most of the results; a
`construction_tells.py` FAIL; a coded one-fact shortcut that lands the call; a v6 row over its bar; a triage
`REDESIGN`; a return saying the task hinges on one thing, a factor was planted, or the domain is a backdrop.

## Effort per role

| Role | Where | Model, effort |
|---|---|---|
| `stump-architect`: the core, the card, the note, the brief | stages 0 to 2 of `/build`; `/draw` in the main thread; design judgments in the fix commands | Fable 5.2, xhigh (no other role runs on it) |
| the build: the generator around `core.py`, the pack, the goldens, the blocks | `/build` from stage 3, `/fix-determinism`, `/fix-rubric` | Opus 5.5, high |
| `determinism-judge`: the platform's Holistic Audit v6 | determinism mode at stage 4 and in `/fix-determinism`; holistic mode in `/triage-runs`, `/holistic-check` | Opus 5.5, high |
| `leak-reader` | stage 4, `/leak-check` | Sonnet 5.5, medium |
| `run-triage` | stage 6, `/triage-runs` | Opus 5.5, medium |
| `/approve` | the author's sign-off before upload | medium |

## Speed

- **Start from the domain's real decision and data-generating process (zero cross-task borrowing).** Design a fresh
  non-templated decision topology (`skeleton.combination_structure` distinct from the last 3 builds), with each hard
  step invented from first principles out of this world's own observation process -- never copied from
  `client-examples-2026-12-08.md` or ported from another build's `runs/` or `L###` stumps. Consult `guard.py`,
  `skeleton.py`, and `precedents.json` `R###` reflexes strictly as a negative blocklist.
- **Three candidates, not more.** The stump screen kills weak ideas on paper before the card exists. The first core
  that clears level 4 (three independent steps, two hard) with its margin designed in is the one built.
- **Design the margin in.** The call's nearest approach stays beyond twice the spread of the defensible forms of every
  fitted step; a figure read where no row observes it is run across its alternative forms in core.py. Each step's
  population, outcome, window, unit and comparison are filed the first time and the fork table is settled before
  hand-over. The generator imports `core.py`, so the pack and the goldens are written once.
- **Time boxes.** Draw and design 2 hours to `precut.py` exit 0; the build 1.5 hours to `gates.py` clean; the leak
  reader and the judge together under 1 hour; a judge send-back repair 1 hour. A design over its box hands back its
  best candidate with figures. No author checkpoint before READY: the draw is shown in ten lines and the build goes on.

**Stage 4, one review pass.** Spawn `leak-reader` and `determinism-judge` (determinism mode: the audit's Step 0, Part
A and Part B, through `determinism-check/holistic.py`) in one message, in the background; meanwhile bring the card
current and write the pre-ship check. Fix every finding from both in one generator pass and re-run the stage 3 gates.
Re-judge once only when a fix moved a graded figure, the prompt or the pack; re-read only when a document or the
prompt changed. The judge settles what a sentence licenses. A SEND_BACK goes to `/fix-determinism`.

## Stage 6: reading the runs

The platform produces Response 1 only (single-response default; no Run 2 required); if two responses exist, both are
read. The bar is in `AGENTS.md`. An unchanged submission is re-run only for a reason written into `runs.history` (a
rollout failed, stopped early or was cut short), never spammed and never to draw a lower score. `/triage-runs` saves
Response 1 and spawns `run-triage`: the loss map result by result, Response 1's first wrong step classed
(`guidelines/client/deep-reasoning-2026-12-07.md`, Reading the run), each independent step made or missed, and the
stump answer drafted. Beside it the judge replays Holistic Audit v6 on Response 1 (`runs/holistic_check_v6.md`,
omitting Run 2 under the v6 No-output rule); its verdict goes to `pipeline.json` `holistic`, flagged, and fixes nothing
alone.

| Verdict | When | Route |
|---|---|---|
| `SUBMIT` | Response 1 score (or pair average when two exist) and counterfactual score under 50 (exactly 50 fails); no first wrong step a surface class; missed the call for analytical reasons across two or more hard steps | refresh `submission.md` with `## How is each model stumped?`, run `/approve`, submit |
| `FIX_DETERMINISM` | a run took a sound method the prompt allows to another answer | `/fix-determinism`, new run |
| `SURFACE_RISK` | a first wrong step is a missed plant, a misread field or clause, a misapplied written procedure or a formatting slip | the trigger made texture in the generator, new run |
| `FIX_ASKS` | losses analytical, but score 50 or more on figures no stump touches or a step that carries too little | `/fix-rubric`, new run |
| `REDESIGN` | 50 or more with the losses on one step, only surface losses, or missed fewer than two hard steps | a `## Tried and rejected` line, `DESIGN`, `/build taskNN from 2` |
| `RUBRIC_EDIT` | a generated criterion clearly wrong or missing, and fixing it moves the verdict | the author edits it and re-runs the evaluation |

Each step is read on its own figure on the run's own inputs, never on a band. A result Response 1 earned was a reflex:
it goes to `stumping/references/precedents.json` and is rebuilt around a move beyond it.

## Commits and returns

- Status commits and pushes follow `AGENTS.md` (Git); from READY on, `target.zip`, `golden.zip` and `golden/` are
  force-added. Only `APPROVED` writes the build's rows in `stumping/references/shipped-ledger.md`,
  `stumping/references/sulfur-record.md` and `fingerprint/corpus/approved.json`.
- A return is routed on the verdict its feedback opens with (`guidelines/client/review-guide-2026-12-08.md`):
  **Fix and resubmit** (a figure that does not reproduce, a missing seed, file or Alternatives box, step labels, a
  close miss one more hard step on the shipped data would carry) gets one targeted fix per problem, each with the check
  the feedback names; **Rebuild** (the runs reach the call, a one-thing flip with no second hard step, fewer than three
  independent steps, a repeat) goes back to stage 2 keeping what the feedback says to keep. The unpinned definition
  trap: if the runs missed only on a reading never pinned, the pin comes with a hard step added or strengthened, or it
  is a Rebuild. A resubmission with no changes is returned with the same result.
- A return re-ships on the regular checks only (the generator fix, the free gates, the judge, the leak and duplicate
  checks, new runs); each repair proves its scope with `freeze.py`, adds a `## Tried and rejected` line, re-cuts both
  zips, appends to `returned` and commits `RESHIPPED`.
- **The fork-is-the-result test**, before any determinism repair: if the sentence that would settle the fork names what
  a result's work recognises, the fork is that result's difficulty, and the result is redesigned at stage 2.
- **Spent and re-rooted**: an architecture is spent when a fork can only be settled that way, two triage rounds return
  `REDESIGN`, or `precut.py` fails twice on the chain. A re-root is a new draw at stage 1 in the same client domain and
  number, on new evidence, `architecture` incremented, `loops` reset, the old card `architecture_spent`. One
  architecture per world. A landed scaffold is never re-pointed: a re-root changes the deciding lessons and the
  decision form, never one more correction in the same chain. **Retired** only on the author's word.

## `freeze.py`, `status.py`, `pipeline.json`

- `freeze.py snapshot taskNN` before a fix's first edit, `freeze.py check taskNN --mode determinism|rubric` after the
  rebuild: both freeze the call's numbers, each step's result line, the card's stump and driver and the prompt's call
  sentence; determinism mode also every ask's number. Never edit `freeze.py` or retake a snapshot to force a pass.
- `status.py` prints the board; `next` the build to work next (returned, paused and in-runs first); `new` the next
  free number; `status.py taskNN` one build. The tier sets how many builds run at once.
- `pipeline.json` holds where the build is, never why: `status` (`DRAWING`, `DESIGN`, `BUILD`, `READY`, `RUNS`,
  `SUBMITTED`, `APPROVED`, `RETURNED`, `PAUSED` for a session ended mid-stage, `RETIRED`), `stage`, `resume`, `call`,
  `chain`, `architecture`, `loops`, the gate records (`precut`, `leak`, `duplicate_check`, `judge`, `holistic`,
  `effort`), `runs` with its `history`, `returned`, `prompt_rewritten`, `approved`, `submitted`, `portal`.
- **Resuming**: `/build resume taskNN` (a skill's frontmatter holds only for its own turn, so never a bare reply) reads
  `pipeline.json`, the note's `## Tried and rejected` and `runs/`, and re-checks that stage's gate first. A session
  stopping mid-stage writes `resume` and commits `PAUSED`; a `RETURNED`, `PAUSED` or `RUNS` build goes before a new one.
