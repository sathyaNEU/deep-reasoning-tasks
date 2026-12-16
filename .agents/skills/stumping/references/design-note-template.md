# The design note

`precut.py` reads the headings, labels and table columns below exactly, and `effort.py` reads `## Results chain` and
`## Effort test`. The nine required sections come first; precut.py fails a note without them. Write in the build's
own nouns, replace every angle bracket, and take every figure from `generator/core.py` or `effort.py`, never typed.

## Required

```
# taskNN: <the decision in the organisation's words>

## Stump core

<core.py's printed tables (the core, the figure matrix, what each route earns) and its last line: CORE PASS level 4 or 5>

Unobserved part: <the decision's quantity and the part no record holds (units, periods, a state, a selected report)>
Instruments: <each source that sees part of it: the part, its blind spot, the figure it files read raw>
Referee: <the slice that rules between estimators without covering the target, or the falsification check; the
  golden's error on it and each rival's; what it files read raw>
Strongest standard route: <per open member, the most rigorous standard design, its figure, the file that refutes it>
Said out loud: <per stump, the sentence that names its problem, and the dependent steps still left after it>
Worth: <per stump, its worth on its member over the honest family's spread there (three or more), and the band>
Regimes: <the members the correction's assumption is checked on, cannot be checked on, fails on; or `second stump`>
Sharp: <per stump, core-method.md's five answers>
Earns: <core.py's v6 prices: each hard step lost, any two (45 or under), reflex route (35), rigorous and run routes (45)>

## Build brief

World: <the organisation, its systems and the process that writes each file, with the dials core.py fixes>
Frozen: <the core.py switches, effect sizes, margins and estimators the build may not move>
Files: <each shipped file: its system, grain, rows, the mess its process leaves, what it must and must not carry; a
  pin lives in a column, a lookup table or a governing document, never a data dictionary, readme or manifest>
Never filed: <the sentences, columns, labels and file names that would hand a stump over>
Goldens: <each deliverable, the figures it carries from figures.json, the rivals and the routes sheet>
Free: <what the build decides on its own: nouns beyond the people, texture, distractors, document genre>

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: <what it settles> | hard | S1 | <the figures it hands the recommendation, with units> | 27.5 |
| Independent step 2: <what it settles> | hard | S2 | <...> | 27.5 |
| Independent step 3: <what it settles> | demanding | none | <...> | 20 |

Pair test: <from core.py: each step's figures with every other step's stumps lost, all unmoved; each step left out
  alone and in pairs, with the figure and the call>
Combine: <how the step results feed the call; a Combine figure needs two steps right and is never graded>
Points shape: <from core.py's v6 table: each share (20 to 30, about 75 in all), the largest item (under 20), one hard
  step lost, two lost, the reflex route>

## Alternative paths

Valid routes: <up to six reasonable methods, each with the figure it files inside the band, or why it is forced>
Wrong approaches: <one or two tempting wrong approaches, each with its figure, the call it files and the quoted line,
  data check or field practice that rules it out>

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | <a figure, set or table> | <one of the fourteen areas> | <the data or a stated convention> | <exact, or the range defensible methods span> | <deep class: what a careful run in a hurry files instead> | - | Step 1 result |

Carry-forward: <which independent step each graded figure belongs to and which of that step's stumps move it>

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 <name> | Missed | Right | Right |
| Roughly | 1 of 6 | 3 of 6 | 6 of 6 |

Measured by: .agents/skills/stumping/effort.py on generator/effort.json
Largest single hint: <the sentence>; rescues N of M results
Pair estimate: <the careful but hurried pass's score on the v6 rubric, 45 or under>

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | <a term or convention> | <the readings> | <the golden's> | <a filed sentence, `same call`, or named data> |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| <a threshold, exponent, share or time constant the world also holds> | <value> | <the shipped file (.csv, .xlsx, .pdf, .docx) and where in it, or the estimator family and its measured spread> |

Variant battery: <N, twelve or more> variants of every modelled transport (<what varied>), all filing one answer

## Tried and rejected

- <one line per abandoned approach, added when it dies: what was tried and why it died>
```

What precut.py checks: four or more results across three or more areas, each pinned and banded; `Depends on` cites
earlier result ids only (or `-`), each effort row opens with its result's id, `Graded as` names three or more steps;
`Hurried analyst` names a deep class (method shortcut, unfinished chain, first story, narrow look, dismissed own
evidence, self-confirming check), never a holdout, bootstrap or plot alone; quick a third or less, each pass above the
last, thorough all; each hard step names a stump id (`S1`, `J1`), shares 20 to 30 totalling about 75; fork rows open
`SFn` with `Ruled out by` filled; each `Home` names a file by extension or a measured `spread`; core.py prints `CORE
PASS level 4` or `5`, and `effort.py --check-note` agrees with the effort table once `effort.json` exists.

## Optional sections, one line each

Write one when it helps the build; precut.py prints a missing or short one as OPT. Keep these headings and columns.
- `## Draw`: `Analysis type:`, `Answer shape:`, `Weight:`, `Data-native sentence:`, `People:`.
- `## Deep reasoning`: one labelled line per point (`Task type:`, `Domain test:`, `Swap:`, `One-fact test:` ...).
- `## Hidden factor record`: `| Factor | Real or constructed | Only in deciding units | Found by | Fix depth | Verdict |`
- `## Data provenance`: `Source:`, `Behaves like the real thing:`, `Genuine patterns:`, `Problems by process:`, `Breadth:`.
- `## Template check`: `Chain signature:`, `Question form:`, `Nearest build:`.
- `## Closure table`: `| Axis | Closure |`, 22 rows (`determinism-check`).
- `## Literal reader`: the shipped sentences a reader executes word for word, and what each produces.
- `## Prompt contract`: what a voice rewrite may not drop, change or add.
- `## Frontier check`: `Precedents:`, `Shallow path checks:`, `Assumption made false:`, `Forcing:`, `Noun swap:`,
  `Run routes:`, `Validation handles:`, `Forward window:`.
- `## Stump screen` (`stump-screen.md`), one row per candidate:
  `| Candidate trap | The assumption a run waves through (precedent) | The second record that refutes it | Tests failed | Kept |`
- `## Stump factorial`: `Reflex route:` (under profile pairs also `Profile: pairs` and `Dropped in pairs:`) and
  `| Judgment | Kind | Hurried choice | Evidence | Dropped alone from the golden | Fixed alone on the reflex route | One routine step once told |`
- `## Open members`: `Direct route:` and `| Member | Golden margin | Family spread | Reflex route | Direct route | Opened by |`
