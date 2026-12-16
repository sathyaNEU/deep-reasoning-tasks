---
name: dataset-generation
description: Build the input pack under target/ from a generator that simulates the real process, to the client's input gates (10+ usable files in 2+ categories, two large messy CSVs, 2+ unlabelled distractors, source, pull date and license in metadata.json, nothing LLM-generated or broken on purpose), with Layer 1 mess, the realism sweep, governing documents, the bar block R1 to R7, effort.json, the independent verifier and byte-identical rebuilds. Use at the build stage once precut.py passes the design note, when repairing a pack, or when a number does not reproduce.
---

# Building the input pack

The prompt names the decision; the pack is the task. Every graded figure reproduces from the bundle at zero drift,
and every defensible rival lands in its band or is ruled out by a shipped fact.

**Before you start.** The card is registered clear of BLOCK, `DESIGN_NOTE.md` passes `stumping/precut.py` and its
`## Tried and rejected` is read. The build is boxed at 1.5 hours: fix every finding in one generator pass, re-run
only what a fix touched, and run every free gate at once with `python3 .agents/skills/build-pipeline/gates.py taskNN`.

## 1. Scope

One domain, one task type, the assigned analysis type. The pack ships the raw material the field's own analysis runs
on, at row level (both groups and the totals a bridge reconciles to; a baseline and an ops log; assignment records
and the confounder as a column; history to hold out; disagreeing sources with crosswalks; a pipeline's own records).
A deciding computation that is a sort, filter, join or stated score over shipped columns goes back to design.

## 2. Sourcing: data that behaves like the real thing throughout

Generated (the house route: the generator simulates the organisation's systems and the people and physics behind
them) or public, used as is, with its publisher's own documentation. Asserted in the generator:
1. **Process first.** How each file's rows come to exist (who records them, when, by which route, what they cannot
   see) is simulated; difficulty falls out of the process, never out of an effect placed for a result.
2. **Many genuine patterns and noise** (seasonality, trend, overdispersion, unit heterogeneity, correlated shocks):
   three or more, named in the note's `Genuine patterns:` line, across the whole dataset.
3. **Several genuine problems of different kinds**, each from a process step (a meter swap, a schema change, a late
   fact, a revised vintage), plus benign oddities that decide nothing.
4. **Nothing only where it decides.** Every factor a result needs sits across the units the way its process would
   put it; `checks.py` asserts its footprint outside the deciding units. Breadth is real: many units or series.
5. **No generator setting in sight.** Effects ramp and vary by unit; physical limits hold in every row; a recording
   window cuts and never clamps. `construction_tells.py taskNN` screens the pack for the coded tells.
6. **Never fabricate, corrupt, pad or truncate** to make difficulty. A constructed document runs two to four pages;
   AI writes simulators and transforms, never the empirical records.

## 3. Roles and the input gates

A spine (near raw, a natural key, 10^3 to 10^6 rows); operating extracts with a pull-date column; small lookups that
force joins; one or two governing documents; a context artifact or calibration corpus only where the core needs it.

**No shipped file describes the data.** A dictionary, field notes, a readme, a manifest, a schema or a notes sheet
hands over the structure the analyst is paid to find. Each file carries its conventions the way its system writes
them (`day_utc`, `amount_eur_thousands`, a crosswalk with no glosses); what the organisation defines (an estimand, a
window) goes in a governing document. A real public source may carry its publisher's own codebook.

**The input gates** (the client's Input files check, `guidelines/client/quality-checks/input-files-2026-12-07.md`),
asserted in the generator and replayed on the cut pack by `leak.py` and `audit_containers.py`:
- 10 or more usable files (archives and system files do not count; files inside an archive do) in 2 or more
  categories (spreadsheet, database, text, image, code); three or more formats is the house target.
- Two large messy CSVs: one of 20,000 rows or more, and one that runs 10 to 20 printed pages or more.
- Cross-file reasoning required; every file does work.
- Two or more distractors (section 8), never labelled in a file name or anywhere inside the ZIP.
- Nothing LLM-generated, fabricated, padded or broken on purpose; no file whose only job is to carry a trap.
- File names as real exports (`settlement_extract_fy24.csv`), never after a step (`known_issues.txt`).
- No authoring traces: no system junk, build residue (golden, solution, answer, `figures.json`), seed file, build log
  or stray copy (`_v1`, `_old`, `_draft`, " copy"); no library, AI tool, placeholder author or codename in any
  file's metadata; no "synthetic", "fictional", "generated by", golden, ground truth, rubric, planted, decoy, trap,
  `seed=42`, `random_state`, placeholder text or `example.com` in any file.

## 4. Calibration corpus

Only where the core needs it: settled outcomes the method must explain. It confirms a filed criterion, never
recovers an unfiled rule; records first, every outcome computed from them, with realistic noise; never in the prompt.

## 5. The context artifact

Never ship a file that computes the naive answer to the decision question (Gate G). A context artifact answers
another question correctly, is computed from the shipped files, and names its question, version and owner.

## 6. Exactness

Compute forward: data first, then every result, band, rival and graded figure by script. Margins are designed in
`core.py` (`stumping`); the generator re-asserts each graded figure's distance to its band edge after every
parameter change. A disagreement two fields must show (date against label) is built per unit, asserted both ways.

## 7. Mess and realism (Layer 1)

`references/layer1-messiness.md` is the library; the card's `layer1` lists what the pack carries. Mess is texture,
never the decider: each hard step turns on a method or estimator choice, never on catching a planted fact or a
decoy. Test: would the export look exactly like this if nobody had designed a task?
- A messy choice that could move a graded figure beyond its own assembly result is cut. Clean-data test: with every
  file clean, the task is still hard.
- **Good mess:** re-pulls with a later `pull_date`, catch-up transfers, mixed date formats, dated schema drift,
  visible sentinels. **Bad mess:** corruption, unreadable files, filler, decorative documents.
- **Vary the pack architecture AND cleaning role across tasks (`template_check.py` enforces this as a BLOCK).** Never
  default to the client-banned boilerplate opening (mixed ISO/day-first dates + exact batch-retry duplicate rows +
  `TEST`/`CANCELLED`/`SANDBOX` status rows + two generic fleet/fuel/vegetation/facilities CSV distractors) or the
  old boilerplate kit (5 to 8 hyphenated unit codes + legacy crosswalk CSV + `DRAFT_2026` plan XLSX + Standard/Charter
  PDF pair). Let the pack look like the actual domain's real exports: include a 3rd domain-native format (SQLite `.db`,
  JSON/NDJSON, multi-sheet `.xlsx` agency tables, semicolon/TSV exports, XML/HTML, or plain-text operational logs)
  alongside the two required large messy CSVs, and use varied process-native hygiene (schema cutovers, vintage
  restatements, unaligned fiscal/reporting calendars, partial-period extracts, unit/basis transitions, irregular
  timestamps, or natural-language log notes). `template_check.py` and `surface.house_template` BLOCK boilerplate packs.
- **A governing definition says what a row is, never what it explains.**
- **Two files that observe one event stream need two detection logics**; no two producers share a bound set.
- **The file a hard step reads carries its genre's spread**, and the rows the step uses are a minority of it.
- **Reproduce a reader's or judge's structural finding before repairing anything**, at the coarsest grain where both
  sides measure the same thing, on the bundle the finder saw.

**The realism sweep**, asserted in `checks.py` before any reader sees the pack: no identical counts across periods or
entities; no round totals, shares or rates; no repeated block or recurring free text; personas from `guard.py names`
and real vocabularies, never placeholders; no record after its export stamp or the as-of (`metadata.json` `as_of`);
each quantity at a physical scale in its header's unit; no id column with a constant step, no alphabetical ordering,
entity names in more than two shapes, no attribute dealt round-robin; no document dated before what it describes.

### 7.1 The bar, executed

One block in `checks.py`, labels `R1` to `R7`, run on the clean truth on every build and repair:
- **R1 raw material.** Each result's golden computation reads the field's raw rows; no shipped column holds a result.
- **R2 neutral mess.** Each mess item mishandled moves only the assembly result that grades it, if any.
- **R3 hurried figures.** Each result the careful but hurried pass loses files a figure outside its band by a stated
  margin; each it earns lands inside.
- **R4 no plant.** No copied block, swapped series, hidden year-to-date column or decoy memo.
- **R5 no one thing.** Each hidden factor shows outside the deciding units; correcting it alone rescues no more than
  a third of the results the hurried pass lost.
- **R6 one-fact test.** Each hint in `effort.json`, executed literally, rescues the results it lists and no others.
- **R7 rivals.** Every defensible rival lands inside its band or is ruled out by a named shipped fact.

A failing R assertion is a design failure: back to `stumping`, never patched in the data. The generator writes
`effort.json` from the objects that write `figures.json`; then `python3 .agents/skills/stumping/effort.py taskNN`.

## 8. Governing documents and distractors

- **The pin**: one sentence, a filed fact, in the highest-authority document that carries it, never repeated. No
  document endorses a wrong basis; a rival arrives as the analyst's shortcut.
- **Distractors**: two or more files the golden never reads that look relevant (same organisation, keys or period).
  Assert the golden and every ask unchanged with each deleted; name them only in `metadata.json`.
- **Voices**: at most two people holding beliefs, as real correspondence; nobody ranks the candidates.

## 9. Provenance

`metadata.json` sits in the task folder, outside `target/`: per file its source, pull date, license and how it was
made, beside `distractor_files`, `as_of`, `stated_inputs` and `field_terms`. It names the decision, the deliverables,
the distractors and the provenance, never the method or a graded figure (`leak.py` sweep 13). Each file's mtime is
its own last save; identifiers are structured, never `id_001`; no answer-key column (`is_correct`).

## 10. Build order

Spine, extracts and lookups; every golden and hurried figure with the bar block, `figures.json` and `effort.json`
from the same objects; context artifact, distractors, documents; mess, then the figures again (nothing moves);
`metadata.json` and the verifier. After any data edit, re-run the figures in full.

## 11. Verification

- **`checks.py`, 40 or more assertions**: the bar block; each result's golden, hurried figures and band distance;
  every fork-table row; mess neutrality; the input gates; the realism sweep; each distractor's deletion test.
- **The independent verifier** (`generator/verify.py`) reads only the bundle, on its own code path, recomputes every
  graded figure, and reads back every shipped format that carries a filed sentence or a graded figure.
- **An assertion measures what its name claims** (for a lift, the difference, not the level), and **every absence
  assertion carries a positive control**: a sentence known to be there, found through the same extractor first.
- **Containers and rebuilds**: every PDF from `officepdf.py` and every workbook, document and deck through
  `postprocess.py`, each file with its own stamps (the container gate, `reduce-house-fixes`). Two runs give identical
  `target/` bytes (fixed seeds); run every entry point that writes `figures.json`, and afterwards `git status` is
  empty for the task folder. A pack that does not rebuild has a broken generator.
- **After the cut**: `python3 .agents/skills/fingerprint/guard.py surface taskNN`; a promoted pair is regenerated.
- **Repairs** go in the generator, never on a shipped file or by noise; a core repair goes back to the architect.
