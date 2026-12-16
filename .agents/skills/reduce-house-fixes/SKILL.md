---
name: reduce-house-fixes
description: The register of defects the author has fixed by hand after a build was called finished, each as its general form and the check that catches it; run it as the last pass before a bundle is declared ready and when a house fix comes back from review. It owns the container gate, scripts/audit_containers.py (PDFs from a word processor, workbooks with shared strings, no library templates, distinct per-file stamps and zip times), which exits 0 before any READY, RESHIPPED or upload.
---

# House fixes

A house fix is a defect found after the build was called finished: cheap to prevent, invisible to the build's own
checks, and sitting in an artifact not being what it claims to be rather than in the analysis.
- Run this register as the last block of the build stage, beside `golden-realism`.
- Wire every check into `checks.py`, the verifier or a gate script; an eye check lapses.
- A check that shares the defect's blind spot (a tolerant reader, a regex missing a unit class) certifies it.

## H1. The container gate

No bundle is READY, RESHIPPED or uploaded until this exits 0 on the final cut (the pack, the golden and both zips):

```
python3 .agents/skills/reduce-house-fixes/scripts/audit_containers.py taskNN
```

The client's Input files check reads Creator and Producer, the workbook's string table, `docProps` and the zip
entries first, and returns the pack on any one of them, however sound the analysis.
- **Every PDF is exported by a word processor** through `scripts/writers/officepdf.py` (`officepdf.build`: a Word
  document LibreOffice Writer exports, so Creator and Producer are what the application wrote), with the issuing
  person or team as Author and the issue date as CreationDate. Never FPDF, ReportLab, matplotlib, WeasyPrint or
  headless Chrome; never a relabelled library PDF, the organisation in Producer, or a release newer than the document.
- **Every workbook, document and deck passes through `scripts/writers/postprocess.py`** after the library saves it
  (`normalize_ooxml(..., excel=True, company=...)`, `normalize_docx`, `normalize_pptx`): shared strings, the
  application's part order and dialect, a style table holding every format a cell points at, and none of openpyxl's
  dialect or the python-docx and python-pptx templates (Steve Canny, the 2013 template dates).
- **Every file has its own stamps** from its issuer's calendar: no two files share a created or modified stamp; the
  pack's fall before the as-of and the golden's after it, never after the ship day. `own_mtimes` sets each mtime to
  the file's last save, and `zip_folder` cuts `target.zip` and the golden ZIP with distinct entry times.
- **Check**: the gate at stage 3 and again after the zips are cut at stage 5; `leak.py` sweep 10 runs it and reports
  each FAIL as LEAK. A golden with styled cells is also read back cell by cell and opened once as printed pages.
- **Repair** in the generator, never on the shipped file (`scripts/scrub_producer_metadata.py` is OOXML-only).

## The register: each defect's general form and the check that catches it

**Write-up and golden**
- **H2.** A figure whose derivation is not on disk (a scratch search, not the verifier). Check: every numeric claim in
  every document and the design note recomputes from a script on disk; otherwise restate it weaker, never rebuild it.
- **H3.** Verified digits in drifting prose (count word, comparator, population, unit, rounding path). Check: ask of
  each figure sentence how many, against what, of whom, in what unit; emit the words from the objects that made it.
- **H6.** A rule stated in the golden that the record does not obey (a missing start date, regime or precedence).
  Check: run every stated rule over every observation, to zero mispredictions.
- **H8.** A citation that outlived its clause, file or field. Check: after any rename, resolve every reference in the
  goldens, the submission and shipped scripts against the documents, the archive and the headers.
- **H11.** A superseded write-up left readable in the task tree. Check: exactly one `submission.md` and one
  `prompt.txt` under the task folder; a dead build lives as one line in `## Tried and rejected`.
- **H29.** A bound rounded to nearest, so the write-up claims a margin no row holds. Check: floor a lower bound,
  ceiling an upper one, and assert the printed bound against the recomputed extremum over every licensed method.

**Shipped assets**
- **H4.** What ships is not the declared list (an extra copy, an enclosing folder, OS entries, content only in
  stdout). Check: archive members equal the declared list by name; open every visual.
- **H7.** An archive that disagrees with its tree (a stale zip, a nondeterministic writer). Check: compare by
  content, not mtime; two generator runs byte-identical; cut the archive last.
- **H19.** A sibling build's archive attached under this build's name. Check: print each archive's size, member
  count and digest at READY and compare with the upload.
- **H25.** A document readable only by the lenient reader that wrote it (bytes patched in place). Check: the
  decisive sentences found by a lenient reader, a strict one and a text extractor; re-serialise, never patch.
- **H37.** A generator's pattern left visible (ids at a fixed step, times rising by a fixed increment, one stamp
  across documents, a workbook modified before created, a cell clipped at a PDF's edge). Check: difference every id
  and timestamp column, and read every PDF back with `pdftotext -layout`.

**The pack**
- **H9.** A file whose job is to describe the pack (a dictionary, field notes, a manifest, a readme, a notes sheet).
  Check: the generator asserts none under `target/` by name or content (`leak.py` sweeps 1 and 12).
- **H16.** Record dates running ahead of the documents and extracts that cite them. Check: each extract column's max
  on or before its pull date; forward-looking files on a file-by-file allow-list; shift offsets, never clamp.
- **H21.** An invented name a few letters from a real organisation, school or place. Check: normalised names fail
  at edit distance two or less, or on containing a real name's distinctive word.
- **H22.** Constructed records inside a file presented as a real download. Check: compare each "used as published"
  file with the kept raw download; fail unless the provenance declares the additions.
- **H24.** A provenance record that steps outside the fiction ("constructed for this exercise", "are fictional").
  Check: `leak.py` sweep 2; such statements belong in the design note and the card, never under `target/`.

**Determinism and the asks**
- **H5.** An ask that licenses two readings (a denominator, a term count, a date convention), or a criterion the
  golden fails. Check: per ask, every reading and its value; pin one or accept both.
- **H10.** A rival refuted only by misses a filed discretion rule can excuse. Check: score each rival under the most
  charitable reading of every discretion; at least one inexcusable miss per rival, asserted by case.
- **H14.** An estimation grain the golden picked silently that a finer cut contradicts. Check: each rate at every
  grain the data allow; a different call is an open fork; no subgroup with a degenerate outcome rate.
- **H15.** A referee that only arbitrates after a hazard is solved. Check: compute every claimed corroboration on the
  raw population too; every governing rule reachable from the file that raises the question, stated once.
- **H18.** A supporting ask that is a second decision (another window, owner or decision). Check: each ask names how
  its answer enters the call: a component, a qualifier or the call's audit trail.
- **H23.** An ask whose wording presupposes what the data hold ("how many of them and what they cost"). Check: read
  every ask about a subset with "none" as its answer, and make "none" grammatical without moving a figure.

**The prompt**
- **H12.** A rounding instruction in the prompt. Check: `voice-check.py`'s no-rounding rule; precision and bands
  live in the answer blocks.
- **H13.** The call buried among outputs. Check: `voice-check.py`'s question-first rule, the call a direct question
  in the first two sentences.
- **H17.** A batch of prompts that is collectively one prompt. Check: `voice-check.py` over the window (no repeated
  six-word phrase, varied forms); fix the skill text that taught the skeleton.
- **H20.** Domain fit everywhere except the prompt. Check: read the prompt cold and name the domain from its
  institutional nouns, with no ban-list phrase.
- **H38.** An ampersand, HTML entity (`&amp;`), or special/non-ASCII symbol in the prompt that platform escaping
  corrupts or flags. Check: `voice-check.py`'s `no special chars` rule; always write "and" and plain ASCII prose.

**Gates and measurements**
- **H26.** A gate whose "nothing found" and "nothing to look at" print the same. Check: an inapplicable gate says so
  and exits non-zero, naming what it looked for.
- **H27.** A draw-time gate re-run on a drawn build reports later cards as collisions. Check: read the colliding
  cards' `drawn` dates; a collision with a later card is recorded, not acted on.
- **H28.** A score whose denominator is whatever the generator filed. Check: state the denominator first, print what
  was excluded, and read one case by hand.
- **H30.** A scope gate whose "nothing moved" cannot tell a clean repair from none. Check: read the forcing
  measurement (the hurried read against the golden on the cut pack) beside it.
- **H31.** A corpus gate cleared, then the corpus moved before the push. Check: re-run every `guard.py` gate after
  the final pull, just before the push, and record each verdict with its date.
- **H32.** A gate that reads a block's form, never its content. Check: WARN on a labelled line opening on a failure
  verdict (FAILS, dead, none); read the note before trusting the exit status.
- **H33.** A second generator entry point that writes `figures.json`. Check: run every entry point with a `__main__`
  guard, in order; after a full rebuild `git status` is empty for the task folder.
- **H34.** A rate over an empty denominator reported as a pass. Check: refuse a verdict on an empty denominator and
  say which empty it was.
- **H35.** An isolated thread's brief that names the answer. Check: brief the leak reader with the prompt and the
  pack only, never figure keys, figures or identifiers whose parts name the answer.
- **H36.** A tolerant comparison placed ahead of the exact one. Check: exact branches first, tolerant last and gated
  on content, with a table of cases run both ways as a kept test.

## Adding an entry

Only after hand-over. An entry is a class a future build could repeat with other nouns: its general form and a
wireable check, in two lines, with no dates, file names or incident numbers. Anything else goes in the design note.
