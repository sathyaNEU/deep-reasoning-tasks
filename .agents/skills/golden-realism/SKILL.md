---
name: golden-realism
description: Make every golden deliverable read as a real analyst's work product, because a golden that looks LLM-generated is sent back even when every figure recomputes. Use after the golden's figures are asserted and before READY, on any deliverable an LLM drafted, and when a submission comes back for looking machine-made.
---

# Golden realism

An editing pass over a golden whose figures are already correct and asserted. Drafting with an LLM is fine;
shipping its first draft is not.

**The hard line.** Realism is presentation. No edit moves a graded figure, answers or contradicts an ask, or opens a
second reading; when a realism move and a determinism gate collide, the gate wins.

## The tells a reviewer reads at a glance

1. **Uniform precision.** Vary it by quantity: headcounts whole, money to the cent at invoice scale and the
   thousand at budget scale, rates to one decimal.
2. **Default styling**: the library's first colour, default column widths, the stock template.
3. **The four-heading spine** (Executive Summary, Key Findings, Recommendations, Next Steps). Take the shape from
   the genre: a determination has a standard and a finding, a reconciliation a bridge.
4. **Equal sections and everything in threes.** Real work is lopsided toward the decision; lists run as long as the
   world makes them.
5. **Bullets and prose inverted.** The argument is prose; the enumerable (candidates, periods, exceptions) is a table.
6. **No trace of use**: no footnote on a definition, no noted exclusion, no stated rounding convention.
7. **The hedge register**: "it is important to note", comprehensive, robust, leverage, key insights, actionable.
8. **Titles that restate the task, and generic file names.** The finding is the title; the file is named for the
   decision in the organisation's vocabulary, never `analysis_report`.

## Per format

- **Workbook.** Named domain-native sheets (never internal scaffold tabs like `Step1/2/3`, `Falsification`,
  `Method Grid`, `Drop-One`, or `Robustness & Routes`); a frozen header; widths set to content; number formats per
  column, never a fourteen-decimal float; totals computed from unrounded source that tie to every file citing them; a
  notes sheet with definitions, the as-of date and exclusions; the call as one sentence on the first sheet.
- **Deck.** Slide titles as finding sentences; the chart is the slide; slide numbers and a source strip; the call on
  the first slide.
- **CSV.** Column names in the source systems' vocabulary; a stated, stable sort; one precision per column; ISO dates.
- **Charts.** Load `dataviz` first. Units on axes, readable ticks, a finding as title, the threshold labelled with
  its value, the recommended item distinguished.
- **Written document (the rare exception).** The genre's identifying block (addressee, author, date, subject), page
  numbers, lopsided sections in prose, a source line under every table.
- **Code.** Constants at the top, read from the pack; assertions on control totals; each step's result printed with
  its units.

## Honest texture only

Every piece of texture is true of the pack: a definition, exclusion or tolerance from a governing document, cited in
a footnote; a dispute the pack holds; the analysis's own pinned conventions (rounding, as-of, population, grain).
Never a fabricated caveat, a fake revision history, invented initials, a data-quality note about a problem the pack
lacks, or a value made scruffy.

## The container and the pass

Golden files go through the same house writers as the pack (the container gate, `reduce-house-fixes`), each with its
own stamps after the as-of date, and the golden ZIP is cut with `zip_folder`; never relabel or re-save a file by
hand. Then:
1. Read the draft once at speed as a reviewer and note the tells before fixing anything.
2. Run each format's pass; add texture from the pack only, checking each addition against every ask.
3. Re-run the generator's checks, `figures_check.py` and `audit_containers.py taskNN`: every graded figure is
   unchanged in every file at the same rounding.
4. Read once more cold; a draft still reading as a template has a structure problem (tell 3).
