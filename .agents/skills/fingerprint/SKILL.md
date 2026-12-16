---
name: fingerprint
description: "The anti-repeat guard: every build has a fingerprint card under cards/ with the client's skeleton, and guard.py and skeleton.py check a draw against every card, lineage entry, approved build and task the client has shown us, refusing a repeated driver, shell or data structure, a reskin, a re-pointed scaffold or a lesson taught twice. Use at the start of every build and re-root (guard.py recent, coverage, suggest, mechanisms, slots), when the draw is fixed (names, check, register), after the pack is cut (surface, heart), and whenever the author asks whether a build repeats an earlier one."
---

# Fingerprint

The cheapest place to stop a repeat is before the first file exists. Everything here is mechanical and free; it
spawns nothing. A card (`cards/taskNN.json`) records identity, never outcome (status lives in `pipeline.json`),
except `lineage`, which keeps each dead architecture's driver and fate. The approved builds, one row each in
`stumping/references/shipped-ledger.md`, are the already-submitted baseline: a draw that repeats an approved build's
driver, shell or data structure is a duplicate.

## The card

Every enumerated field takes a key from `vocab.json`; `guard.py validate` refuses anything else.

| Fields | Record |
|---|---|
| `domain`, `subdomain`, `client_domain`, `niche`, `objective` | the domain (a house domain names the client domain it sits in), the task type, the sub-function in the build's nouns, the assigned analysis type |
| `shape`, `answer_shape`, `weight`, `chain_signature`, `results` | prompt shape `01` to `18`, `single-figure` or `other`; one of the fourteen answer shapes; where the weight of the work sits; the chain's areas in order (four or more results, three or more areas) and the chain in one line |
| `decision_type`, `answer_unit`, `scoring_unit`, `answer`, `answer_source` | the kind of call, its unit and the unit it is scored on; the committed answer verbatim and its source |
| `gap`, `pattern`, `generators`, `gate_g`, `stump_strategy` | decisive first; the mechanism carrying the stump; the family of the decisive move |
| `stump_class`, `analyst_test`, `domain_test` | only `analytical` passes; what the careful but hurried pass files on the results it loses; the field's own deciding analysis and why a noun swap breaks it |
| `decisive_rule_filed`, `official_decoy`, `validated_decoy`, `calibration_form`, `context_artifact`, `layer1`, `layer2_family`, `layer2_pattern` | the booleans the template rules read; the calibration organ (`none` allowed) and the stakeholder's file type; the pack's Layer 1 techniques and its rigor family and pattern (`own:<name>` allowed) |
| `stakeholder_role`, `role_family`, `forum`, `forcing_event`, `org_family`, `world`, `spine` | the role and its family; who decides, what forces it now, the kind of organisation; geography, currency, invented nouns and `people`; the spine's file, rows, grain and source |
| `deliverables`, `opening_move`, `question_form`, `shell`, `lineage_shells` | the golden's file names; `question-first`; the question's form; the prompt's shell as `register` reads it off `prompt.txt` (question form, second-sentence opener, deliverable set) and the dead architectures' shells |
| `driver`, `driver_concrete`, `stump` | the decisive move with every domain noun stripped; the move in the build's terms; the wrong committed answer and the step that lands it |
| `lineage`, `differentiation`, `architecture_spent`, `skeleton` | earlier architectures with fate, driver and skeleton; `{taskNN: one line}` against a flagged build; `true` once this draw is dead; the client's skeleton (below) |

**The driver catches the reskin.** Strip industry, organisation, metric names and figures; keep what quantity
decides, where it comes from and what it does to the naive answer. Weak: "The analysis has to account for an important
constraint in the data." Strong: "The decisive quantity is a per-unit floor recovered from a corpus of past
determinations, and applying it removes the largest naive candidates from the total."

## The skeleton

The client compares two tasks on their skeleton, not their setting: it swaps one task's nouns into the other and
counts the parts of the analysis that carry across (a change of domain does not reset the count), and it asks whether
its dataset already teaches the lesson. Every card carries `skeleton` in `skeleton_vocab.json` keys: `decision_form`,
`answer_pattern`, `lessons` (the one the call turns on first), `mechanisms` (free slugs), `detection`, `moves` and
`file_roles`. Lineage entries carry theirs, so a re-root meets its own dead architectures.

`skeleton.py` runs inside `guard.py check` (so in `register`, `heart` and `/approve`) against every card, lineage entry
and task the client has shown us (`corpus/client_skeletons.json`: the handbook's 17 examples as `handbook:*`, the
templated-task send-back pairs as `html:*`, the approved review sheet as `review:*`), with no window and **never
cleared by differentiation**:
- **Near copy** (severity 1, BLOCK): every deciding lesson, its resolving move, the mechanism, half the specific file
  roles and a specific decision form or answer pattern carry across.
- **Templated** (severity 2, BLOCK): every deciding lesson and a resolving move carry into the same specific form or
  pattern, one part re-pointed (new physics, another estimator).
- **Variant** (severity 3): the lesson the call turns on is decided inside the same specific form, or the form,
  pattern, move and file roles carry with new lessons; BLOCK against a task that teaches when the chain has two lessons
  or fewer or the pair shares two, else WARN. Common forms and patterns (go or hold on a figure, a forecast with its
  range, rank and name one) identify nothing on their own.
- **The slot's own lineage**: severity 1 or 2 BLOCKs, so a landed scaffold is never re-pointed.
- **The 55 closed Overused Stumping Strategies** (`guidelines/client/overused-stumping-strategies-2026-12-11.md`,
  `corpus/closed_strategies.json`): per James (Handshake AI, 2026-12-11), every independent step feeds the decision, so
  **NO independent step may rely on any of the 55 closed strategies to decide whether that step passes or fails**. Every
  entry in `skeleton.lessons` that maps to the 55 closed strategies BLOCKs (`skeleton.closed_strategy`). A closed
  phenomenon may appear only as non-deciding texture inside a step whose own passing or failing determination comes from
  an open lesson. Closed settings (wind farm direction-sector stops and lost-energy calls) also BLOCK
  (`skeleton.closed_setting`).
- **Own approved, submitted, RUNS, and retired methods (including synonym families)**: reusing a lesson or synonym
  family already used on any approved (`corpus/approved.json`), `SUBMITTED` (`pipeline.json`), or Fellow-ID retired
  (`own_banned_lessons`, including `state_dependent_observation_intensity`) build BLOCKs (`skeleton.own_approved_lesson`),
  and colliding with another live build in `RUNS` also BLOCKs (`skeleton.inflight_collision`).
- **Problem combination structure and house shell**: every draw must declare `skeleton.combination_structure` from
  `skeleton_vocab.json`; `additive_channels_vs_unit_threshold` is permanently retired (`skeleton.banned_house_template`),
  and repeating a `combination_structure` within the last 3 draws BLOCKs (`skeleton.combination_structure_repeat`).
  `set_over_threshold` is non-generic: any non-generic `decision_form` on two approved/submitted builds, one
  approved/submitted plus another live build, or three live builds BLOCKs (`skeleton.house_shell`), as does a specific
  `(decision_form, answer_pattern)` pair on two live builds.
- **A lesson taught twice** (by the client's accepted tasks and our approved builds) BLOCKs as the deciding lesson of a
  one- or two-lesson chain, or in more than half a chain; else it WARNs, as does a synonym family on two non-RUNS live
  builds. A card registered before `skeleton.RULE_FROM` meets these rules as WARN; one with no skeleton BLOCKs.

The commands, all `python3 .agents/skills/fingerprint/skeleton.py ...`: `open` (genuinely open lessons off the
55-strategy closed list, untaught, and unused by approved, submitted, RUNS, or retired builds), `closed` (the 55 closed
strategies, closed settings and synonym families), `check <taskNN or scratch card>` (the element-by-element read),
`lessons --min 2`, `matrix` and `selftest`, which calibrates the client's five pairs (1, 2, 2, 3 and 3), verifies every
approved pair stays apart, and regresses the closed-strategy, retired-lesson, and banned-template blocks; change a rule
only with it passing. Write the skeleton from the design note, never to pass: when two keys fit, take the one a
reviewer holding both would use.

## The procedure

1. **Before choosing**: run `skeleton.py open` (never pick any of the 55 closed strategies or any method family already
   used in approved, submitted, RUNS, or retired builds), `guard.py recent`, `coverage`, `suggest`,
   `mechanisms --objective <o>`, and `guard.py audit-queue`. Then `slots` twice, on the candidate's mechanism nouns and
   setting nouns.
2. **When the draw is fixed**: personas only from `guard.py names --geo <geo> --seed <N>`. Fill a scratch card from
   `guard.py new taskNN` with `drawn` (`YYYY-MM-DD`, required in strict mode) and its honest `skeleton` (including
   `combination_structure`), run `skeleton.py check`, then `guard.py check` and `register`. Clear every BLOCK by
   redrawing its axis and answer each WARN in one note line; commit the card at once with `DRAWN (taskNN)`.
3. **The window moves**: the axis bans run against the last three live cards by filing time and `register` stamps it,
   so `check` the registered card as the draw's last act and again before trusting a clear verdict at design. Keep
   `pipeline.json` statuses (`SUBMITTED`, `APPROVED`, `RETURNED`) and `corpus/approved.json` current immediately so no
   logging lag blinds the next draw.
4. **Re-root**: set `architecture_spent` on the old card the same day, move it into `lineage` with its fate, register.
5. **After the cut**: `guard.py surface taskNN` (clone-check mechanical screen, persona names, and the 8-tell
   house-template structural audit + crosswalk file-role honesty check) and `guard.py heart taskNN` (`driver`,
   `driver_concrete` and `stump` against every driver, stump and ledger row, the full card/skeleton check, and the
   8-tell house-template audit); both run in `gates.py` and `/approve`. At submission, bring `answer`, `answer_source`,
   `spine.rows`, `deliverables`, `opening_move` and `question_form` current; the ledger row and `corpus/approved.json`
   entry are written at `APPROVED` immediately.

## What the guard decides

BLOCK if any rule blocks, else WARN, else PASS; exit 1 on BLOCK. A `differentiation` line clears only the rules
marked so, never an axis ban, a skeleton rule, a house-template frame block or a shell that repeats an approved build.

| Rule | Level | Against |
|---|---|---|
| `card`, `legal.*`, `three_rules.*`, `throughout.*` | BLOCK | missing `drawn` date (`YYYY-MM-DD`); the taxonomy (the task type serves the analysis type); missing `stump_class: analytical`, `analyst_test`, `domain_test`, `answer_shape`, `weight`, or a chain under four results or three areas |
| `ban.pairing`, `.subdomain`, `.pattern`, `.calibration`, `.role`, `.artifact`, `.spine`, `.forum`, `.forcing_event`, `.org_family` | BLOCK | the last three live builds |
| `ban.strategy` | WARN | the same stump strategy in the last three: vary where the hardness sits, never redraw a sound core for it |
| `ban.shape`, `ban.weight`; `ban.answer_shape`; `ban.source` | BLOCK | the last two; the last one; the same real source dataset in the last three (else a WARN) |
| `template.chain`, the decoy templates | BLOCK | the same chain signature, order and answer shape as any card; a withheld-rule or validated decoy too recent or too often |
| `test.same_puzzle`, `test.same_driver` | BLOCK | gap, pattern and decision type (or Gate G) equal to one of the last twelve builds, lineage included |
| `test.same_driver_older`, `test.same_puzzle_older`, `test.own_lineage`, `driver.text` | BLOCK unless differentiated | the same signature on an older build or the slot's lineage, or driver similarity 0.30 and up: each needs a `differentiation` line |
| `shell.template`, `shell.lineage` | BLOCK | the prompt's shell and structural driver repeating an approved or delivered build; a re-root keeping a dead shell |
| `skeleton.closed_strategy`, `skeleton.closed_setting`, `skeleton.own_approved_lesson`, `skeleton.inflight_collision`, `skeleton.banned_house_template`, `skeleton.combination_structure_*`, `skeleton.house_shell`, `skeleton.*` | BLOCK / WARN | any of the 55 closed strategies deciding a step, closed settings, approved/submitted/retired/RUNS lesson collisions, retired additive-channels-vs-threshold template, repeated combination structure, saturated house shell, near copy, templated, variant, own lineage, lesson taught |
| `surface.house_template`, `surface.missing_file_role` | BLOCK | 3 or more of 8 structural/pack/deliverable tells (coded unit grid, standard+charter PDF pair, crosswalk, superseded DRAFT/PRELIM plan XLSX, additive parallel channels vs threshold, uniform F1/F2/F3 closed-archive scaffold, drop-one/Cartesian method-grid closeout in workbook or submission, facilities+energy distractor trio) or additive-channels combined with drop-one/coded-grid/F123; or a shipped crosswalk omitted from `skeleton.file_roles` |
| `people.*`, `tell.names` | BLOCK, else WARN | a reused full name, a first name in three builds, a surname in two, two personas sharing a name, a shared invented name |
| `driver.near`, `shell.repeat`, `template.chain_near`, `overuse.*`, `repeat.*` | WARN | a near driver (0.12 to 0.30), a repeated shell, a near chain, axes spent across the corpus |

## How it goes wrong

- **A PASS read as "not a clone"**: the guard checks the vocabulary, not whether the design earns the label; a
  `gate_g` is honest only when the named mechanism carries the decisive step.
- **A stale or unfiled card**: a spent architecture left live fences off ground nobody occupies, and an unfiled card
  protects nobody. A draw is filed on the day it is drawn.
- **A never-drawn cell read as open ground**: the task type may not serve the objective, so probe with `guard.py check`
  on a probe card, and read a house domain's occupancy off the client task types it inherits (`cards/*.json` filtered
  on `objective` and `subdomain`), never off the pairing count `coverage` prints.
- **A lexical miss**: one insight in another field's nouns scores low on `driver.text`; `slots` on the setting nouns
  is the complement. With `pattern: none`, `generators[0]` is the decisive pattern in the structural tests.

**Maintenance.** `guard.py validate` after editing a card or `vocab.json`; a new vocab value only when none is honest
(reason in `notes`). `guard.py nearest` recalibrates the driver thresholds. The people index and the clone screen keep
caches under `.cache/`, seeded from `corpus/people.json` and `clone/baseline.json`.
