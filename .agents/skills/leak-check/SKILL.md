---
name: leak-check
description: "Check a built bundle for anything that hands the solver a result, a method or the author's intent: golden figures in a document, the design note's vocabulary, a sentence announcing a step, a file that describes the data or ranks the candidates, hidden content, toolchain signatures, dates after the setting, a prompt that fails the prompt gate. leak.py runs the mechanical sweeps and writes leak_check_report.md; /leak-check adds one isolated leak reader that never solves the task, at stage 4 beside the determinism judge."
argument-hint: taskNN [--asof YYYY-MM-DD]
---

# Leak check

A leak is the author's text (the answers, the design note's results chain and stump vocabulary, the generator's
library names) turning up in `prompt.txt` or under `target/`. `leak.py` hunts it mechanically; one isolated reader
then reads the pack as a solver would, and never solves it.

## When

- **Stage 4 of `/build`**: the reader is spawned once, beside the determinism judge, both in the background, and both
  finish inside one hour. Every finding from both is fixed in the generator in one pass.
- **`leak.py`** after every rebuild and every edit under `target/` (`gates.py taskNN` runs it with the free gates).
- **The reader again** only when a fix added or reworded a sentence under `target/` or in the prompt; a determinism
  repair that files a sentence counts. A data-only repair is checked by `leak.py` alone.
- `/approve` refuses a build whose last report is LEAK.

## The mechanical half: `leak.py`

```
python3 .agents/skills/leak-check/leak.py taskNN --asof YYYY-MM-DD
```

`--asof` is the fiction's as-of date (`metadata.json` `as_of`, or the note's `## Draw`); without it the dates sweep is
skipped. Exit 2 LEAK, 1 REVIEW, 0 CLEAN. It overwrites `<task>/leak_check_report.md` and carries everything from
`## Solver's-eye read` onward across the rewrite. Figures the prompt states or `metadata.json` lists under
`stated_inputs` are not leaks, nor is a field noun declared under `field_terms` (a mosquito trap).

The sweeps hunt: author nouns in file names, system files, code, a file named as describing the data (1); author and
toolchain vocabulary, em dashes, a sentence saying the pack was built (2); a golden figure from the answer blocks in a
document (3); the design note's stump terms in a document or a prompt sentence (4); announcements such as "make sure"
or "the correct basis" (5); a file naming most candidates beside numbers (6, Gate G); hidden sheets, comments,
tracked changes, embedded files (7); generator column names and Python nulls (8); dates after the as-of (9); the
container gate, `audit_containers.py` (10); the prompt gate, `voice-check.py` (11); a document naming eight or more
of the data's column names, a dictionary whatever its name (12); a graded figure or author vocabulary in
`metadata.json` (13); and the client's Input files check (reported as "12 client quality check").

LEAK stops the ship and is fixed in the generator, never by hand. Each REVIEW line gets one line in the design note
saying why it is harmless, or a fix.

**What `leak.py` cannot see**: a step named in other words, a method taught by example, a file whose presence is the
hint, a column that partitions the candidates on the deciding property, a filed sentence whose literal execution is
the hurried answer. So the builder runs the **single-use test** first: ask what else the organisation uses each file
and each added sentence for; take it out and recompute, and if the answer stays forced it handed over the step.

## The reader: `/leak-check taskNN [--asof YYYY-MM-DD]`

1. Resolve `--asof` from the argument, `metadata.json` `as_of` or the note's `## Draw`; if none, run without it.
2. Run `leak.py <task> --asof <date> --quiet` and read the report.
3. Make a fresh scratch copy: `<scratch>/leak-<task>/prompt.txt` and `<scratch>/leak-<task>/target/` (unzip
   `target.zip` if `target/` is absent), in the session's scratch directory.
4. Spawn one `leak-reader` (`.agents/agents/leak-reader.md`). Its brief names the scratch copy as the only readable
   location and asks its six questions. Hand over the REVIEW lines verbatim, except sweep 4's lines (they carry the
   stump's own words) and sweep 3's numbers (name the flagged files, never the figures); the main thread rules those.
5. Append its answers under `## Solver's-eye read` in the report, and rule each REVIEW line fix or harmless.
6. Report the mechanical verdict, the six answers in one line each, and the fixes. Run alone, it fixes nothing.

Fixed in the generator: a quoted question-1 sentence; a question-2 or question-3 file; a question-5 sentence whose
literal execution is not the golden (a fork on that result, `determinism-check`); realism tells. A question-6 one
thing, or a part that turns on reading one field or following a stated rule rather than analysis, is a banned
finding and sends the build back to design. Spawn one reader only, and never the judge from here.

**Not a leak**: a governing clause that pins a convention once (would the sentence exist without the step?), and a
real-world string in a real dataset.
