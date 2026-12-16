---
name: supplemental-stumping
description: Turn the results chain into one to four hard, multi-faceted asks and price the rubric on the client's v6 shape (recommendation 15, independent steps about 75 at 20 to 30 each, instruction following about 10, nothing graded across steps, no follow-through credit), so any two hard steps lost land at 45 or under and the reflex route at 35 or under. Use after stumping fixes the core and the steps and before data is cut, and in /fix-rubric.
---

# The ask layer

The asks are the results chain, asked for. The rubric is built from the prompt and the answer blocks, so every figure
sentence becomes a criterion a run earns when its figure lands. The asks cannot make a run lose a judgment (that is
the core's work, `stumping`); they decide what each lost judgment costs and what costs a run nothing.

## 1. The arithmetic

**The v6 shape** (`guidelines/client/guidelines-2026-12-07.md`; the Holistic Audit v6, C1): the recommendation one
rubric item of exactly 15, graded on the call and what it rejects and never on a figure (the block's text may state the
steps' figures); the independent steps about 75, each step with all that fails with it 20 to 30, never above 30 (a
demanding step at the low end); instruction following (1 point each) and small asks about 10, assumed passed; no item at
20 or more; no zero, negative or method items. Bands: exact only for a count, identity, file name or id; a modelled
figure at least 3 per cent each side or the variants' spread, whichever is wider; sets and orders on "at least N of M".
Grade once: no criterion for arithmetic on a graded figure, a cascade inside a step graded against the correct value,
nothing across steps, no own-basis or follow-through credit.

**What a run keeps** (the client's table, on 25 / 25 / 25):

| What the run gets wrong | Points lost | Score | Under 50? |
|---|---|---|---|
| One step only | 25 | 0.75 | no |
| One step and the call | 40 | 0.60 | no |
| Two steps, the call still right | 50 | 0.50 | no (exactly 50 fails) |
| Two steps and the call | 65 | 0.35 | yes |
| All three and the call | 90 | 0.10 | yes |

The reviewers' calculator (`guidelines/client/review-guide-2026-12-08.md`, section 2) splits the 75 evenly: four
steps 19, 19, 19, 18, so two misses and the call earn 47 to 48; five steps 15 each, so they earn 55 and fail. A
fourth or fifth step is priced only with declared shares that carry the hard steps, and the review still reads the
even split. So losing two hard steps must move the call and cost both steps' full shares. The gates (`corelib.py` in
`generator/core.py` at design, `effort.py` on the cut pack): any two hard steps lost 45 or under, aimed at 35; the
reflex route 35 or under; the rigorous standard and run routes 45 or under; a stump fixed alone earns a third at most.
Paper came back 40 to 60 points high where a priced loss was a reflex: only the platform's runs measure.

## 2. What the auditor does to a rubric
- **No silent figure in a hard step**: each hard step loses half its points or more with its own stumps lost.
- **No rollup as a criterion**: a total of graded parts, a share of a graded total or the same quantity in another
  unit gets none; a figure that needs two steps right is Combine work, and only the call it feeds is graded.
- **Merged entities**: many members' figures from one step are one or two criteria; each step keeps two or more.
- **The catch test**: a hard step whose obvious shortcut lands the band and the call is not hard; every stump carries
  a coded `one_fact_shortcut`. One mechanism is one hard step at most, so hard steps sit in different records.
- **Construction tells** (near-noiseless relations, round values, identical parameters, clean switches, empty bands)
  are screened by `construction_tells.py`.

## 3. The ask doctrine
1. **Every stated figure belongs to one step**, and a hard step's figures sit downstream of its own stumps: the reflex
   route files each outside its band. An ask on quantities no stump touches is collected by every run, the ones that
   missed the call included, and lifts the pair's average.
2. **Block-diagonal by step**: each stump moves its own step's figures across every member it touches and no figure of
   another step; a figure that moves with two steps' stumps is not graded.
3. **Ask for what the estimate is used for**: the figure for every member (the whole column), carried one step further
   (the next period, the money), the rejected or incumbent option on the golden's footing, each member's distance to
   its line, the size of what the record does not hold. **Each step's result is asked in the decision's words**: a
   hurried analyst answers the sentence with the hurried figure and learns nothing ("the hours a case of each kind
   will take under the new agreement", never "the hours corrected for the queue").
4. **Reflex work is done, never stated as a graded figure.** Counts, joined totals, rebuilt series, cleaned bases and
   reconciliations go in the Step-by-Step's sub-steps, never in a result line or an ask.
5. **Bands come from the battery** (twelve or more variants, the 3 per cent floor), and a figure is stated only where
   every stump claimed on it moves it outside its band stretched by half again. A figure whose honest band swallows
   the stump is cut, never narrowed; a band that leaves a defensible variant outside is a fork (`determinism-check`).
6. **A committed figure for every member**, so a run that names the problem and declines is wrong on every row.
7. **Grade once**: figures that fail together are one criterion and share a `sentence` id in core.py; each file's
   look in one line, every described feature a point of instruction following.
8. **No ask won or lost on a surface cause**: a field reading, a filed rule, a planted row or a format.
9. **One to four asks, each hard and multi-faceted**, each resolving to many gradable figures with its unit inside the
   asking sentence and no rounding instruction; five asks, or an ask that is one lookup, is a redraw.

## 4. What models execute (binding on every ask)
- **Anything written down is executed.** A filed sentence, helper note or pin that names a step, clock, window,
  grouping or population hands that result over. Write each ask with the pins a judge will force (basis, grain,
  unit, source, window) and the WHAT every document files, then check its difficulty still bites; the WHAT is filed
  in the organisation's own form, the HOW stays open.
- **The hygiene battery is run by reflex and prices nothing**: duplicates and re-sent batches; a check meter one
  interval early; UTC against local clocks; records re-keyed across two systems; spells merged across a gap; reversals
  and withdrawn corrections; codes re-derived from a finer key; payment halves paired; a state walked back through a
  change log; a latest-version rule; a remittance reconciled to its schedule; warehouse versions, re-issued keys and
  duplicate or missing snapshot months.
- **A device whose discovery is its remedy is a work order.** After the notice there must be work left that can be
  done wrong: an estimator across records ruled on by a referee, never a reconstruction the battery performs.
- **No marker, no oracle, no narration**: no flag or batch id isolates the rows a step turns on; no control ties only
  under the golden; nothing filed adjudicates.
- **A fork is not a difficulty.** If filing what the call must file resolves an ask, the ask grades nothing: replace
  it with a consequence the filed sentence does not settle. Mess is texture, cleaned alike by every careful run.

## 5. The returned-task revision (`/fix-rubric`)
The losses were analytical but the average reached 50. Read which criteria the higher-scoring run earned and why. A
figure with no stump on its path leaves the prompt and the blocks (its work stays in the Step-by-Step); a figure a lost
stump moved by less than its band is replaced by a consequence that stump moves further; a step's result earned though
its stumps were lost is a reflex priced as a stump, a core repair for the architect; a criterion graded across steps or
on the run's own upstream figure is a rubric edit; most lost points on one step means a thin task, so add an
independent step that needs its own work. Prove the scope with `freeze.py check taskNN --mode rubric` and `effort.py`.
Never harden by planting.

## 6. The effort sheet
The note's `## Results chain` and `## Effort test` (`../stumping/references/design-note-template.md`) are the ledger
the generator builds against and `precut.py` and `effort.py` read. Each result's stops (quick, careful but hurried,
over-corrected, the right method on the wrong population, the answer) are complete pipelines at distinct values the
generator computes on the cut pack; re-run `effort.py` after every change.
