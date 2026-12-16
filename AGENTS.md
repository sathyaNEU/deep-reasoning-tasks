# AGENTS.md: Deep Reasoning Task Builds

Every `taskNN/` folder (`task1` up) is one deterministic deep-reasoning analytical task: `prompt.txt`, the input pack
under `target/` (shipped as `target.zip`), the golden deliverables under `golden/` (one golden ZIP), the answer blocks
in `submission.md`, and after the platform run, `runs/`. The goal is one thing: tasks that clear the client's bar on
the first submission and survive review because frontier runs miss two or more genuinely independent hard steps, and
the governing call they feed, for analytical reasons.

Everything in this agentic setup lives natively under `.agents/` (no `.claude/` directory and no symlinks). Keep the
harness lightweight: this rulebook for the high-level contract, `.agents/skills/` for stage procedures and gates, and
`.agents/agents/` for subagent roles.

## STOP: no in-house solver

No in-house solver runs on any build under any name (no scored reader, no probe, no "cold" reader that solves the
prompt). Difficulty is proved on paper (`generator/core.py` on `corelib.py`, `precut.py`) and computed by `effort.py`
from the generator's own golden and hurried methods (pure arithmetic; nothing reads the prompt). Real difficulty is
measured only by the platform's run (single-response default: Response 1 only; no Run 2 required). The `leak-reader`
reads only for leaks and never solves. The `determinism-judge` replays the client's Holistic Audit v6: determinism mode
(Step 0, Parts A and B) before the platform run, and holistic mode once Response 1 is saved (grading Response 1 alone
under the v6 No-output rule when Run 2 is absent).

## The client's bar (spec of 2026-12-07 and later)

Active client specifications live in `guidelines/client/` (`guidelines-2026-12-07.md`,
`batch-5-announcement-2026-12-07.md`, `deep-reasoning-2026-12-07.md`, `quality-checks/holistic-audit-v6-2026-12-07.md`,
`quality-checks/input-files-2026-12-07.md`, `review-guide-2026-12-08.md`, `overused-stumping-strategies-2026-12-11.md`,
and `anti-templating-audit-2026-12-13.md`), with depth calibration in
`.agents/skills/stumping/references/client-examples-2026-12-08.md` (calibration only, never a menu of moves to copy).
Client text always wins over any skill.

- **The bar:** Response 1 scores strictly below 50 percent (or pair average below 50 when two responses exist; exactly
  50 fails) and misses the call for analytical reasons across two or more hard steps. **House target: strictly under
  40** (design to `<= 35` even if one hard step is cracked, with zero free partial-credit leaks).
- **Depth and Level 5 default:** One main recommendation fed by **three or more genuinely independent steps**, at least
  two hard. **Default to Level 5 (three independent ALL-HARD steps at `25 / 25 / 25 + 15 REC + 10 IF = 100`)**:
  frontier multi-agent solvers crack roughly 1 in 3 strong single-stream quantitative steps, so 3 all-hard steps keep a
  1-step crack at `35 / 100` (PASS) and 3 misses at `10 / 100`, whereas 2 hard + 1 soft fails at `60 / 100` if 1 hard
  step cracks. Independent means the pair test: every step sits on disjoint primary tables, distinct physical/economic
  dimensions, and distinct cognitive failure modes so a realistic solver can get one right and another wrong; lookups,
  counts, and stated procedures are not steps.
- **The v6 rubric shape:** Recommendation `15` (call only); independent steps `75` total (`20` to `30` each, never
  above `30`); instruction following and small asks `10` (assumed passed). No single criterion at `20` or more; no
  penalty items; nothing graded across steps (Combine figures are ungraded); no follow-through credit. Bands are at
  least `3%` each side or the defensible variants' spread, whichever is wider.
- **Paper gates (`corelib.py` at design, `effort.py` on the cut pack):** any two hard steps lost + call `<= 45` (aim
  `<= 35`); reflex route `<= 35` (aim `10` to `25`); rigorous standard route and all four run routes `<= 35`.
- **Every definition pinned, method left silent:** Pin every business **WHAT** in a shipped governing PDF (decision
  rule and threshold, target population, forward window, units, combination identity, conventions, exclusions, and the
  operational accuracy/validity criterion in plain business words), leaving the **HOW** 100 percent silent. Every
  figure in the answer blocks, shortcuts included, must reproduce from `target/`. Every random step is seeded and holds
  the same call across seeds.
- **Mathematical uniqueness (zero observational equivalence):** Prove in `core.py` that no observationally equivalent
  latent-variable, SEM, unanchored shift/scale, or collinear forecast-support model achieves equal or better
  observed-data likelihood while flipping the call. All 12+ defensible variants in the battery must land on the golden
  call with nearest margin `>= 2x` the variant spread.
- **Holistic Audit v6:** Fails any non-reproducible figure, unpinned fork or non-robust decision, prompt departure,
  fewer than 3 independent steps or 2 hard steps, single-insight collapse, a shortcut landing its band (Part D), or a
  mean of `0.50` or above.

## What works vs. what fails (high-level design doctrine)

Full architectural engineering guide: `.agents/skills/stumping/references/independent-stumps-playbook.md`.

- **What works (the Five Structural Pillars of undefeated hard steps):**
  1. **Analytical or methodological choice on clean data:** real analysis gets it right while the field's default or
     standard ML/statistical model gets it wrong even with every file cleaned and every document read. Saying the
     mechanism out loud still leaves an afternoon of multi-record modeling (never a catch or one-step fix).
  2. **In-file CV/RMSE/AIC inversion (self-confirming diagnostic trap):** the wrong pooled/standard model passes its
     own 5-fold CV, RMSE, or AIC cleanly (often prompting the solver to reject the structural model on parsimony),
     while failing catastrophically on the decision-relevant observable diagnostic (cross-group conditional invariance,
     out-of-domain transfer accuracy, or accounting closure).
  3. **First-order / 1D marginal masking and sign cancellation:** lag-0 correlations, aggregate totals, or pooled
     averages look flat/benign, hiding a strong cross-grain, lagged, directional, or second-moment structure across
     disjoint tables.
  4. **Secondary evidence misuse traps:** real companion archives where hurried solvers apply the wrong structural role
     (entering an exogenous shifter as a direct control instead of an instrument; discarding a flow log after a flat
     static ratio instead of enforcing per-unit cycle conservation; overriding only an audited slice instead of
     calibrating unaudited units; using nominal schedules instead of realized deferral/early-action records).
  5. **True 3+ step independence and anti-cancellation:** disjoint primary source tables per step; heterogeneous
     physical/economic units combined via a non-additive domain equation; distinct failure classes and verification
     modes per step; full `2^3` counterfactual verification proving no pair of errors cancels onto the golden call and
     zero low-exposure units leak free partial credit.
- **What fails against frontier 2.5-hour multi-agent solvers (the Crack Line, `precedents.json` `R01` to `R14`):**
  Single-table nonlinear curves (splines, hinges, saturation NLS), visible K-component mixture EM, single-table
  Weibull/competing-risks/truncated survival, single-stream MMPP/HMM, side-by-side replicate EIV, signposted 2SLS,
  explicit benchmark or PC1 stripping, exact discrete convolutions/Poisson-Binomial on single-table fits, and all
  Layer-1 data hygiene. Never build a hard step whose only difficulty sits below the Crack Line.
- **Hard bans (instant rejection or return):**
  - **Planted defects or surface traps:** no decoys, hidden subgroups, constructed confounders, shifted clocks,
    mislabeled columns, rule application, or single-fact catches. Mess is realistic texture and never decides.
  - **All 55 closed Overused Stumping Strategies** (`guidelines/client/overused-stumping-strategies-2026-12-11.md`,
    `skeleton.py closed`): NO independent step may rely on any closed strategy to decide pass or fail. Closed settings
    (wind farm direction-sector stops) and `state_dependent_observation_intensity` are also blocked.
  - **The retired house template** (`guidelines/client/anti-templating-audit-2026-12-13.md`, `template_check.py`):
    permanently banned to combine coded unit grids + boilerplate cleaning opening (mixed ISO/day-first dates + exact
    batch-retry dupes + `TEST`/`CANCELLED` rows + two generic admin CSV distractors) + 3 to 4 parallel additive
    same-unit channels summed against a threshold/cap/rank + uniform `F1`/`F2`/`F3` closed-archive checks + drop-one
    lattice and Cartesian method grids in workbooks or `submission.md`. Every draw must choose a fresh non-additive
    `skeleton.combination_structure` (varying across draws), domain-native third file formats (SQLite, JSON/NDJSON,
    multi-sheet XLSX, TSV, XML, logs), process-native hygiene, and authentic domain-native deliverables.
  - **Strict cross-task isolation:** NEVER read, copy, or port stumps, narratives, or skeletons from any other build in
    this repo or elsewhere. Use `guard.py`, `skeleton.py`, `template_check.py`, and `precedents.json` reflexes strictly
    as a negative blocklist.

## Data, deliverables, asks, answer blocks, and prompt

- **Data (`dataset-generation`):** Simulate the real domain process with realistic noise across all records (never
  isolated to deciding units). 10+ usable files across 2+ categories; 2 large messy CSVs (one `>= 20,000` rows, one
  `>= 10` to `20` printed pages); 2+ unlabelled distractors; at least one domain-native 3rd format; cross-file
  reasoning; source, pull date, and license in `metadata.json` (outside the ZIP); nothing LLM-generated or padded.
- **Deliverables:** A CSV, a workbook, and at most a deck (a written document only when tabular outputs cannot serve
  the reader); the governing call opens the workbook's first sheet or deck's first slide. The golden ZIP holds strictly
  the requested files with one exact set of numbers everywhere.
- **Asks (`supplemental-stumping`):** 1 to 4 hard, multi-faceted supplementary asks in the decision's operational
  words; every graded figure moves with its own step's stumps only; never ask for a reflex count or cross-step Combine.
- **Answer blocks (`submission-writeup`, then `golden-realism`), in paste order:** Final Recommendation (the call and
  what it rejects first, then deciding single-step figures, never a Combine figure); How is each model stumped? (after
  the run, mandatory: per hard step missed, Where it fails, Why it's fair, Why it takes reasoning, from verbatim run
  text); Supplementary Questions; Step-by-Step (`Independent step 1` to `Independent step N`, numbered sub-steps ending
  in the result, optional Combine); Alternative Answers / Paths (up to 6 valid routes or why forced; 1 to 2 tempting
  wrong approaches with reproducible figures and refutation).
- **Prompt (`guide-to-prompt`):** One short plain paragraph (aim 300 to 600 chars, hard ceiling 1,000), question first;
  states decision, threshold, high-level breakdown, and deliverables by type tied to operational use, leaving exact
  date spans, rates, fallback clauses, column inventories, and accuracy criteria inside the governing PDF in `target/`.
  Never names a method, step, attached file, or persona; no working instruction, trailing file list, AI-hedging tells,
  rounding instructions, ampersands (`&`), HTML entities, or non-ASCII characters. Author rewrites for natural voice,
  gated by `voice-check.py --rewrite` and `leak.py`.
- **Domains and analysis types:** The 27 official domains (`guidelines/client/domains.txt` and 6 Batch-5 domains) and
  9 analysis types (avoid over-using Experiment & Causal Analysis). Forward-facing call by default. Gate G: no shipped
  artifact ranks candidates and gets it wrong.

## Skills (`.agents/skills/<name>/SKILL.md`)

Read the governing skill before executing its work; when two apply, follow both in pipeline order.

| Doing this | Invoke first |
|---|---|
| Starting or re-rooting a build, or checking originality/templates | `fingerprint` |
| Domain fit, answer shape, recommendation, `prompt.txt` | `guide-to-prompt` |
| Stumps, 3+ independent hard steps, core proof, effort test | `stumping` |
| Supplementary asks and v6 rubric arithmetic | `supplemental-stumping` |
| Bands, rivals, forks, pins, judge gates | `determinism-check` |
| Building or repairing the input pack under `target/` | `dataset-generation` |
| Writing `submission.md` or golden deliverables | `submission-writeup`, then `golden-realism` |
| Declaring a pack ready or auditing containers/house fixes | `reduce-house-fixes` |
| Checking a cut pack and prompt for leaks | `leak-check` |
| Orchestrating stages, resuming, reading runs, repairing | `build-pipeline` |

Command skills: `draw`, `build`, `leak-check`, `approve`, `holistic-check`, `triage-runs`, `fix-determinism`,
`fix-rubric`.

## Subagents (`.agents/agents/`)

Register each from `.agents/agents/<name>.md` with `define_subagent` and launch with `invoke_subagent`, using
**`Model: inherit`** and **`Workspace: inherit`**. Never spawn an isolated thread on the model's own initiative.

| Subagent | `enable_write_tools` | Role |
|---|---|---|
| `stump-architect` | `true` | stages 0 to 2: prove Level 5 core in `generator/core.py`, register card, write `DESIGN_NOTE.md` and `prompt.txt` |
| `determinism-judge` | `true` | Holistic Audit v6 via `holistic.py`: determinism mode at stage 4, holistic mode on saved runs |
| `leak-reader` | `false` | stage 4 and `/leak-check`: reads only a scratch copy of `prompt.txt` and `target/` |
| `run-triage` | `true` | stage 6: maps losses result by result, drafts Valid Stump? answer, routes the build |

## Workflow and mandatory gates

```
0 INTAKE  assigned domain and analysis type; status.py new                              pipeline.json DRAWING
1 DRAW    fingerprint negative screens; 3 virgin candidates screened; Level 5 core
          proved in generator/core.py; card checked and registered                      COMMIT "DRAWN (taskNN)"
2 DESIGN  DESIGN_NOTE.md required sections, prompt.txt;
          gates: core.py, template_check.py, precut.py all exit 0
3 BUILD   generator around core.py, pack, goldens, effort.json, submission.md;
          gate: gates.py taskNN --full (checks, verify, 2 byte-identical rebuilds,
          effort, figures, leak, surface, heart, template, containers)
4 CHECK   leak-reader + determinism-judge (determinism mode) in parallel; fix all
          findings in one generator pass; re-judge once only if graded outputs moved
5 READY   final gates.py; target.zip and golden ZIP from final rebuild;
          audit_containers.py exit 0; author voice rewrite and upload                   COMMIT "READY (taskNN): <call>"
6 RUNS    /triage-runs: Response 1 saved, holistic audit + Valid Stump? written, routed
7 SUBMIT  /approve checklist; paste blocks in order; later APPROVED or RETURNED         COMMIT "SUBMITTED"/"APPROVED"/"RETURNED"
```

Mandatory gates run in every session:

```bash
python3 .agents/skills/fingerprint/template_check.py taskNN   # immediately after Stage 2 (0 BLOCK)
python3 .agents/skills/build-pipeline/gates.py taskNN --full  # every free gate in one pass
python3 .agents/skills/build-pipeline/status.py               # task board
```

Time boxes: draw and design 2 hours, build 1.5 hours, leak reader and judge under 1 hour, send-back repair 1 hour.

## Git: `main`, always pushed

- Repository: `https://github.com/sathyaNEU/deep-reasoning-tasks.git`, branch `main` (no pull requests). Always
  `git pull --rebase origin main` before pushing; never force-push or rewrite history.
- Stage paths by name (never `git add -A`); from READY on, force-add `target.zip`, the golden ZIP, and `golden/` with
  `git add -f`. Never commit `.cache/` or uncommitted files from other sessions.
- Status commits: `DRAWN`, `READY`, `SUBMITTED`, `APPROVED`, `RETURNED`, `RESHIPPED`, `PAUSED`, `RETIRED`;
  intermediate work uses `BUILD (taskNN): ...`; skill edits use `SKILLS: ...`.
- Only `APPROVED` appends rows to `.agents/skills/stumping/references/shipped-ledger.md`,
  `.agents/skills/stumping/references/sulfur-record.md`, and `.agents/skills/fingerprint/corpus/approved.json`.

## Standing rules

- No em dashes anywhere in the repo; use commas, colons, or parentheses. No dollar sign before a digit (`$0` to `$9`)
  in skill bodies (write currency in words). Never put `&`, `&amp;`, HTML entities, or non-ASCII characters in
  `prompt.txt`.
- Containers are scrubbed by construction: PDFs only via `.agents/skills/reduce-house-fixes/scripts/writers/officepdf.py`,
  all workbooks/docs/decks via `writers/postprocess.py`, distinct per-file timestamps; `audit_containers.py taskNN`
  must exit 0 before READY, RESHIPPED, or upload.
- Every figure in `submission.md` recomputes from `target/`, and shared figures across deliverables agree to the same
  rounding.
- No biosecurity, pathogen, infectious-agent, or biological-hazard worlds or narratives on any draw or build.
- Keep skills concise and current-spec only (no changelogs). Deliver before bookkeeping.
