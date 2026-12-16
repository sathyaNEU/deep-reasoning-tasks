# Project Sulfur guidelines (12/07), read 2026-12-07

Kept verbatim as the client's own page ("Project Sulfur guidelines (12/07)", the Guidelines page under "What changed
on December 7, 2026"), pasted by the author on 2026-12-07 with the Batch 5 announcement
(`batch-5-announcement-2026-12-07.md`), the new Deep reasoning page (`deep-reasoning-2026-12-07.md`), the Holistic
audit v6 (`quality-checks/holistic-audit-v6-2026-12-07.md`) and the Input files check
(`quality-checks/input-files-2026-12-07.md`). It supersedes `guidelines-2026-11-20.md` and governs where it is newer
than a skill. What it changes against the page of 11/20: the bar is 50% (exactly 50% fails); one main recommendation
fed by three or more independent steps, at least two of them hard enough to stump on their own, each step's result
stated in the Step-by-Step block under "Independent step N" labels with an optional "Combine"; the Critical
Components block removed; a new Alternative Answers / Paths box; the rubric split (steps about 75, each 20 to 30 and
never above 30, recommendation 15, instruction following and small asks about 10, no item at 20 or more, no penalty
items, no cross-step grading); level 3 goes back; the in-task check is the Holistic audit v6. Section 2's diagram
was a screenshot; its content is typed in below the section's text (the image itself sits outside the repo's
reach).

---

Guidelines

The main thing we are looking for is real analytical, deep-reasoning stumps.

**The bar.** Two model runs are generated from your prompt and graded against the rubric. Their average must be below
50% (exactly 50% does not pass), and the runs must lose for a genuine analytical reason, not formatting, trivia or
one hidden detail. The bar drops from 60% to 50% for Batch 5.

## 1. What changed for Batch 5 (December 2026)

These rules apply to every task you submit from December 7, 2026. The bar is now 50%, and the banned stumps are
unchanged. The rest of this page already follows the new rules.

**The bar is now 50%.** The two model runs must average below 50% against the rubric. Exactly 50% does not pass. The
runs must still lose for a genuine analytical reason.

**One main recommendation fed by three or more independent steps.** Your task has one main recommendation, not two
separate ones. It rests on three or more independent steps (chains of analysis), and at least two of them must be
hard enough to stump the model runs on their own. Each hard step takes real, non-trivial analysis. A count, dedup,
join, format, a rule the documents spell out, or a figure restated from another step does not count as a hard step.
A planted or hidden fact counts once, however many figures depend on it.

**What independent means.** A step's result does not depend on another step's result: getting step A wrong never
makes step B wrong. Example: a store asks whether to change a price. One step estimates the sales lift (the demand
side) and another projects the margin under the new price (the cost side). A run that misses the lift can still get
the margin right. Pair test: for each pair of steps, picture a realistic solver who gets one wrong and the other
right. If getting the first wrong makes the second wrong too, they are one step.

**Label your steps in the Step-by-Step block.** Write sections labeled "Independent step 1", "Independent step 2",
"Independent step 3" (and more if you have them). Each has numbered sub-steps giving the method and the figure, and
ends in the step's result. No step uses another step's result.

Then add an optional "Combine" section on how the results come together. There is no Recommendation section, since
the recommendation and the supplementary answers have their own blocks.

A format check runs on this block: it fails with fewer than three labeled steps that each end in a result, or if a
step uses another step's result. The section "Step-by-Step: your independent steps" below has the details.

**The Critical Components block is gone.** The block has been removed from the task. The rubric is now built from
your prompt, your final recommendation, your supplementary answers and your step-by-step solution, so each
independent step's result has to be stated plainly in the Step-by-Step block.

**No single insight carries the task.** If one sentence of hint would make the rest of the task routine, the task is
one insight and goes back. A sentence that flips the decision while other hard steps still have to be done is fine.

**The decision survives every defensible method.** Fill in the Alternative Answers / Paths box. List any other valid
ways a competent analyst could answer your hard steps and still reach your answer (up to 6), such as a different
denominator, time window, outlier rule, model or reading of a prompt sentence, with the figure each gives. If there
are none, say in one line why the method is forced.

Then list 1 or 2 tempting approaches that would be wrong, with the figure and decision each produces and what rules
it out: a quoted line from the prompt or files, a data check only your reading passes, or the field's standard
practice. "It fits better" rules nothing out unless a shipped document says that is how the method is chosen.

If a valid-looking route reaches a different answer and nothing rules it out, pin the definition in the prompt or an
input document, or accept both answers.

**Reproducible.** Fix the seed for anything random (a bootstrap, a simulation, a random split). A rerun must reach
the same call.

**How the rubric is built now.** The independent steps share about 75% of the points. Each step, with everything that
fails with it, is worth about 20% to 30%, and no step may carry more than 30%. The final recommendation is one item
worth 15%, never stacked with its figures. About 10% goes to instruction following (1 point each) and small
supporting asks. For example: steps 25 / 25 / 25, recommendation 15, instruction following and small asks 10. This
way a run that misses one step still scores about 60% to 75%, and it has to miss two steps to fall under the bar. No
single item is worth 20% or more of the points, and there are no negative (penalty) items. Number ranges admit every
reasonable method that keeps the same decision. Sets and rankings get partial credit. There are no method items
unless the prompt asks how the work was done, and nothing is graded twice.

**The in-task check is now Holistic audit v6.** It replaces v5 and checks the rules above. See Holistic audit v6.

## 2. How the points are shaped

Three or more independent steps feed one final recommendation, and basic instruction following sits on its own. The
runs have to miss at least two steps (and the call they feed) to land under 50%.

The diagram on the page (a screenshot the author pasted, typed in here):

> **How the points are shaped.** Three or more independent steps feed one final recommendation. Instruction following
> sits on its own. To get under the 50% bar, the runs have to miss at least two of the steps.
>
> Independent step 1, 25%, stumped. Independent step 2, 25%, stumped. Independent step 3, 25%, solved. Each feeds the
> Final recommendation, 15%. Instruction following, 10%, basic, stands apart. "No step may use another step's
> result, so missing one step never costs the others." (Dashed line: step the runs got wrong. Solid line: step the
> runs got right.)
>
> | What the run gets wrong | Points lost | Score | Under 50%? |
> |---|---|---|---|
> | One step only | 25 | 0.75 | No |
> | One step and the final call | 25 + 15 = 40 | 0.60 | No |
> | Two steps, final call still right | 25 + 25 = 50 | 0.50 | No (exactly 50% does not pass) |
> | Two steps and the final call | 25 + 25 + 15 = 65 | 0.35 | Yes |
> | All three steps and the final call | 90 | 0.10 | Yes |
>
> **The target:** a task where a careful model still gets at least two independent steps wrong, and that pulls its
> final call off. Steps can be worth 20% to 30% each (never more than 30%), so the exact numbers move a little, but
> one missed step is never enough on its own.

## 3. The basics every task needs

**A realistic request in your domain.** A real stakeholder asking for a set of results, usually with one decision on
top, written in natural prose the way you would type to a colleague. Tailored to your assigned domain, not a generic
prompt. LLM-generated prompts are rejected.

**One deterministic recommendation.** One main recommendation, not two separate ones. It does not have to be binary,
but the final conclusion must be the only one the prompt and data support, under every defensible method you list in
the Alternative Answers / Paths box.

**Three or more independent steps, at least two of them hard.** The recommendation is fed by three or more
independent steps, and at least two of them are hard enough to stump the model runs on their own. Each pair passes
the pair test above, and no single insight makes the rest routine. Ask for the result of each step so each can be
graded on its own.

**1 to 3 deliverables.** The files a real analyst would produce, with 1 to 4 hard, multi-faceted supplementary asks
rather than a long list of easy ones.

**Real, messy input files.** At least 10 usable files in at least 2 file categories, including at least 2 large,
messy files and at least 2 distractors. Build on data where the difficulty already exists. No LLM-generated files
and no file that reveals how the task was built. See Input files.

**Method left open.** The prompt pins the question, the decision, the deciding outcome or threshold, the definitions
and the deliverables. It never names the method, the trap or the adjustment. Every sentence in the prompt must agree
with your answer.

Pin what a term means, which denominator, how missing values are treated and how a method is chosen when several are
valid.

**No contradictions, nothing only in your head.** No two documents may contradict each other on a deciding point,
and no deciding fact may live only in your head.

**A real golden solution.** A ZIP with the same number of files the prompt requests, business-realistic and not
LLM-looking. Every asked answer appears as text in one of those files, and nothing decisive sits only in an image.

**Original.** Don't template examples or your own earlier tasks. Examples show the qualities we want, not a scaffold,
prompt wording or trap to reuse. One task per lesson: if a task already in the set turns on the same mechanism and
the same kind of fix, yours repeats it, even with a new domain and new numbers. Reusing data another task used is
allowed only when your question, your deciding lesson and the variables you analyse are all very different. See
Overused stumping strategies.

## 4. What the stumps shouldn't be

**A planted defect or decoy.** Something wrong was put into the data (or a misleading file was added) and the whole
answer depends on noticing it. Once the model suspects it, one query finds it and one obvious correction fixes it.

Example: A clinic network asks which site has the longest wait times. One site's export contains every appointment
twice because the file was re-sent. Remove the duplicates and that site drops from first to fourth; leave them in and
it "wins".

Why it's sent back: the difficulty is noticing, not solving. Tell the solver "one file is duplicated" and the rest is
routine.

**Rule application.** A document already contains the procedure or definition that decides the answer, so the work
is finding the right sentence and following it. Finding a sentence is not reasoning.

Example: A foundation asks which of five grant applicants to fund. A "scoring standard" in the inputs lists the
scoring steps, the weights and a tie-break rule. Apply the steps as written and the winner falls out; there is no
method choice left to make.

Why it's sent back: a careful reader gets it right and a hurried one gets it wrong, but no analysis separates them.

**The shallow hidden factor.** The author builds one hidden cause into the data (a confounder, a special subgroup, a
one-off event) that sits only in the units that decide the answer, or shows up in a single table. One sentence gives
it away and one routine step (a filter, a split, one extra term) fixes it.

Example: A lender asks whether loans from 2024 default more than loans from 2022. The author edits the file so one
dealer group, present only in the 2024 loans, defaults at three times the normal rate. Told "one dealer group is
driving it", the solver filters it out and the gap disappears.

Why it's sent back: it looks like analysis, but it is a planted defect with a story attached. Real hidden factors run
through the whole dataset and need modelling to measure, not one filter.

**Data semantics.** The answer flips on reading one field, definition or time window a particular way. There is no
analysis to do once the reading is settled.

Example: A subscription app asks whether churn rose last quarter. "Active" in the data dictionary means a payment in
the last 30 days, not a login. Count logins and churn looks flat; count payments and it rose. Everything else is the
same simple count.

Why it's sent back: the task tests reading, not reasoning, and if the field is ambiguous it is not deterministic
either.

**Replay.** The task asks the solver to reproduce a number someone has already produced, by working backwards to
their unwritten method and reapplying it. Once the method is recovered, the answer is arithmetic. A close cousin:
the only twist is that a figure quoted in the brief is wrong, and spotting the mismatch decides the call.

Example: A city publishes a "neighbourhood need score" every year but never prints the formula. The task gives the
2019 to 2023 scores and asks for the 2024 ranking. The solver recovers the weights by fitting past scores, applies
them to 2024, and is done. (Cousin: a memo says the default rate is 4.1%, the files give 3.6%, and catching the gap
is the whole task.)

Why it's sent back: recovering someone else's formula, or spotting a wrong number, is a single step. There is no new
analysis that could make a careful answer better than a lucky one.

**Only one hard step.** Even when the deciding step is real analysis, if it is the only challenging part of the task,
catching it gives the whole answer and missing it gives none. This is level 3 on the Depth scale, and it now goes
back. Tasks need three or more independent steps, at least two of them hard.

Example: A hospital asks whether to keep an overflow staffing agency. The one insight is that busy weeks cluster
together rather than arriving independently. Once that is modelled, the answer is a direct count of past quarters
with five or more overflow weeks; nothing else in the task is hard.

Why it's sent back: the answer is all or nothing on one step. Add more independent steps with their own checkable
figures, at least one more of them hard, such as a cost-side projection that does not use the deciding step's
result, an exact reconciliation, or a second estimate that needs the right method.

## 5. What the stumps should be

One hard step is not enough. If it is the only challenging part of the whole task, a model that gets it gets
everything, and a model that misses it misses everything.

Three or more independent steps, at least two of them hard enough to stump on their own. There should be several
challenging, realistic ways for the model to go wrong, and missing one step should not sink the others. In a pricing
change, for example, the demand-side lift and the cost-side margin are separate chains, so a run that misses the lift
can still get the margin. The other steps can be demanding, fully specified work. The model should fail by doing a
reasonable analysis that does not go far enough, not by missing one hidden detail.

Specific lessons that have already decided many accepted tasks are closed. Check Overused stumping strategies before
you pick one.

## 6. Step-by-Step: your independent steps

In the Updated Step-by-Step block, label three or more independent steps, at least two of them hard. Give numbered
sub-steps showing the method and figures, and end each step with its result. No step uses another step's result.

Add an optional Combine section to bring the results together. Keep the recommendation in Final Recommendation and
the other answers in Supplementary Questions.

Example

Independent step 1: Sales lift from the price change

1. Join the store-week sales file to the price change log on store ID and week. Drop the 14 stores that changed
   format mid-year (store_changes.csv).
2. Compare the 40 test stores with the 60 control stores over the 12 weeks before and after the change (difference
   in differences).
3. Adjust for the holiday shift: Thanksgiving fell in week 47 one year and week 48 the next.
4. Result: unit sales fell 3.2% (90% range 2.6% to 3.8%).

Independent step 2: Margin per unit under the new price

1. Rebuild unit cost from the supplier invoices, not the standard-cost sheet, which hasn't been updated since March.
2. Add the freight surcharge that started in July (freight_rates.pdf, section 4).
3. Result: margin per unit rises from $1.84 to $2.31.

Independent step 3: Competitor response

1. From the competitor price scrape, find the 22 overlapping stores where the competitor matched within four weeks.
2. Result: 30% of test stores were matched, and the lift there is no different from unmatched stores (p = 0.41).

Combine

1. Weekly margin change = (1 − 0.032) × $2.31 − $1.84 = +$0.40 per baseline unit, or +$1.21M a year across the chain.
2. The competitor response doesn't change the result, because matched stores show the same lift.

## 7. Also keep in mind

**Realistic mess is not the stump.** Messy data is required for realism, but cleaning it or reading it correctly
must never decide the answer. Keep most of the rubric's points on the reasoning steps.

**No unstated conventions.** If a graded figure depends on a choice the prompt and files do not settle (what
"engagement" or "active" means, which denominator, which window, how missing values are filled, how a method is
chosen when several are valid), pin the business definition in the prompt or an input document, never the method.
Two documents must never disagree on a deciding point.

**The prompt must not point the other way.** Read your prompt against your answer before you submit. Every
instruction sentence in the prompt is something your golden follows literally, and a model that follows your
prompt's own words must not be marked wrong.

**Every hard step is reachable.** A careful analyst should reach the right answer from the prompt, the data and the
docs, with no rule nobody wrote down and no source nothing points to.

**Vary your tasks.** Spread your tasks across the nine analysis types and vary where the hardness sits, the answer
shape and the kind of data. A reused chain of steps, question template or answer shape is templating, whatever the
topic. See Deep reasoning.

## 8. Filling in "Valid Stump?"

Answer three things for each hard step the runs missed:

- **Where it fails:** which step the run got wrong, and what it did instead.
- **Why it's fair:** where the evidence sits in the data or docs, and why a careful analyst would find it.
- **Why it takes reasoning:** the analysis needed to get it right, and why it stays hard even once you know what to
  look for.

Example

Both runs costed the relief scheme from survey answers at face value. The evidence is in the fieldwork data:
households interviewed close to the deadline and in long interviews report fewer bills in arrears, and the banded
questions anchor on the random starting amount. Getting it right means separating the interview-length effect from
the deadline effect in one model, correcting the banded amounts for anchoring, and showing the corrected cost against
the budget. Knowing that misreporting exists doesn't give the answer; each correction has to be estimated and shown
to change the total.

## 9. Filling in "Alternative Answers / Paths"

List any valid alternatives for your hard steps (up to 6):

- **The alternative:** another valid way a competent analyst could answer a hard step and still reach your answer (a
  different denominator, time window, outlier rule, model, or reading of a prompt sentence).
- **What it gives:** the figure it leads to. These figures set how wide the rubric's ranges are, so a run that takes
  a valid route is not marked wrong.
- If there are none, say in one line why the method is forced.

Then list 1 or 2 tempting approaches that would be wrong:

- **The approach:** a route a solver could plausibly take that gives a different answer.
- **What it gives:** the figure and decision it produces.
- **What rules it out:** a quoted line from the prompt or files, a data check only your reading passes, or the
  field's standard practice.

If a valid-looking route reaches a different answer and nothing rules it out, pin the definition in the prompt or an
input document, or accept both answers. If it lands on the other side of the threshold, the task is on a knife edge
and needs rework.
