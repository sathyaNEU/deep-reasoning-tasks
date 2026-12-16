---
name: guide-to-prompt
description: Decide what to ask and write prompt.txt. Fit the assigned Sulfur domain (one of 27), a task type in it, the assigned analysis type (one of nine) and one of the fourteen answer shapes, then write a short, leak-free prompt that pins the question, each result and the deliverables by type, gated by voice-check.py on the draft and again on the author's own voice rewrite.
---

# Choosing what to ask, and writing it

This skill makes `prompt.txt` correct and leak-free; the voice is the author's, who rewrites every prompt in their own
words before upload (the project lead runs a three-strike policy on LLM-sounding prompts). A prompt is reviewed against
`guidelines/client/guidelines-2026-12-07.md`, and the Holistic Audit v6 reads every instruction sentence literally.

**The client's examples.** The 17 end-to-end client examples and two review-guide accepted examples are summarized for
depth calibration in `stumping/references/client-examples-2026-12-08.md`. They ask for each hard step's result as a
quantity the decision uses and never name a method. Calibrate depth only, never copy a move or template.

## 1. The fit

- **One of 27 domains**: the 21 subdomains (`guidelines/client/domains.txt`, indexed with their vocab keys in
  `references/domains/README.md`) or the six Business Operations and Finance domains of 2026-12-07 (Supply Chain &
  Logistics; Accounting, Audit & Compliance; Property & Real Estate Management; Purchasing & Procurement; Project &
  Administrative Operations; Retail Store Operations), or a Tasking Hub starter kit's, each kit used once.
- **One task type** in it that serves the assigned analysis type (the card's `subdomain`; `guard.py check` refuses one
  that does not). The client's two lines per domain decide fit: what makes it deep (where the results come from) and
  domain fit (what the deciding step must be).
- **The swap test**: put another field's nouns in the call sentence; if it still reads, the domain is a backdrop. The
  card's `domain_test` holds the field's own deciding analysis and why the swap breaks it. A stated score, an
  eligibility check, a sort or a filter deciding the call is a backdrop at any depth.
- **The call faces forward** by default (a figure booked, ordered or staffed for a window not yet over); a
  retrospective call needs its reason in the design note.

**The nine analysis types**, assigned by the client like the domain (`vocab.json` `objectives` holds each in the
client's words): Descriptive & Distribution Analysis; Comparative Analysis & Explanation; Anomaly Detection &
Diagnostics; Root-Cause Analysis; Experiment & Causal Analysis (over-represented, so give the others a turn);
Forecasting & Predictive Modeling; Opportunity Sizing & Decision Support; Data Extraction & Conformation (ETL /
Pipeline Build); Data Quality, Monitoring & Alerting. Any answer shape can serve any type. Conforming never decides a
task on its own: an ETL draw names the results after the conformation (the matching rule with its estimated error
rate, the gap to a published total, the analysis on top) before any world is drawn.

## 2. The answer shape and the deliverables

- **One of the fourteen answer shapes** (`vocab.json` `answer_shapes`): ranked causes with their contributions; a
  timeline; a forecast path with bands and drivers; a bridge that reconciles two totals; a flagged set with the
  evidence and the false-alarm rate; a reconciled table plus findings; an allocation with its sensitivity; a ranked list
  under a cap; a schedule under capacity; a monitoring rule with its expected alert count; scenarios with the flip
  point; a distribution and where it is cut; a composite score; a defined metric with its properties. Not the last
  build's (`guard.py` blocks it). The results sit in its cells, and the results the runs lose sit in different cells.
- **The prompt shape**, `01` to `18`, goes on the card (`references/shapes/README.md`); a replay (08), a scorecard
  (10) or a conformation (15) never decides a task on its own.
- **The deliverables**: one to three files; the house set is a CSV (a table another system loads), a workbook and at
  most a deck (for a meeting), the call on the workbook's first sheet or the deck's first slide. A written document is
  the rare exception, only where the reader could not use a workbook or a deck (a filing, a signed determination, a
  notice that leaves the organisation), reason in the note. A call needing a recommendation never ships as a CSV alone.

## 3. The prompt contract

Write it last, against the golden and the governing document: one plain paragraph under 700 characters (aim for 300 to
600 characters, 3 to 4 short sentences, 55 to 110 words; 1,000 characters is the hard ceiling). Lead with a direct
decision question in plain desk-spoken English, ask for the breakdown and why each output is needed, and stop. A prompt
that over-contextualizes or inventories sub-components both fails the platform's 9-signal templating and AI-writing
checks and hands the model the task's structure instead of stumping it.

**Split the pins cleanly between `prompt.txt` and the governing document in `target/`** (an unpinned definition or a
figure that does not reproduce is 49 per cent of returns, so every definition stays pinned, never dropped):
- **In `prompt.txt` (short, natural, decision-first):**
  - **The decision and threshold:** the core choice, the dollar or physical bar where there is one, and the short period
    label (`FY2027/28`, `Winter 2027/28`). Let the governing document carry the full day-to-day calendar span, the unit
    conversion rate, and any emergency/hold fallback clause unless the question itself makes no sense without it (do not
    tack pre-emptive scope-guards like `, or should X trigger an emergency throttle if none qualifies?` or parenthetical
    exact date ranges onto the opener).
  - **The high-level asks without dictating sub-streams:** ask for the decision and the breakdown/drivers behind it in
    plain business words (`each proposal's 2027 cost breakdown and ranking`, `which periods hit the threshold and the
    period breakdown behind each call`, `each rule's FY2027/28 outflow breakdown`). Do **not** enumerate all three
    prescribed exposure categories, dictating exact column inventories inside the prompt, or write `"showing how you get
    from the records to every figure"`: the governing document defines the exact streams, formulas, and output schema,
    forcing the solver to read the pack and derive the decomposition itself.
  - **The deliverables by type, tied to operational use:** weave each output (one to three files from CSV, workbook,
    deck) into a sentence explaining why the team or system needs it (`The operations desk needs a CSV for dispatch
    loading and a spreadsheet backing up each call`, `Put together a short slide deck opening on the recommended rule
    and the numbers behind it`). Never close with a trailing two-sentence list of documents, never inventory CSV columns
    in the prompt, and never write `"Compliance systems load a CSV containing A, B, C, and D. A brief slide deck opening
    with..."`.
- **In the governing document inside `target/` (exact, complete, literal):**
  - The full decision rule and tie-break or fallback (`Pass`, `leave uncontracted`, `emergency throttle`), exact calendar
    dates and as-of date, exact population and exclusions, unit rates (`GBP 17,000 per MWh`), additive combination
    identity, exact per-stream business definitions (WHAT each stream is, never HOW to model it), exact output table
    columns, and the accuracy standard in plain operational wording (never the canned phrase `"tightest figures the
    records honestly support"` in `prompt.txt`).

**It never says**:
- **a method, comparison, adjustment or step**: no difference-in-differences, control group, shrinkage, back-test, out
  of sample, stratify, reweight, standardise, deduplicate, adjust or control for, censoring, regression to the mean,
  mix effects, "compare A against B"; no methodology chain ("so we can see how A, B and C drive D"), no formula
  walkthrough ("That burden combines A, B, and C"), no prescribed multi-stream decomposition listing all three sub-parts
  by name, no `"showing how you get/got from the records to every figure"`, and no parallel three-factor inventory;
- **a deliverable column inventory or trailing list of documents**: never write `"loads a CSV containing/holding [field
  list]"` or `"That table also carries [columns]"` and never end with back-to-back deliverable sentences (imperative or
  declarative) that list files instead of tying each output to why the reader needs it;
- **over-contextualized governing-doc boilerplate or pre-emptive scoping**: do not pack exact parenthetical date windows
  `(1 July 2027 to 30 June 2028)`, unit rates, as-of dates, fallback clauses (`if none qualifies`), and named exposure
  categories into `prompt.txt` when the governing document already pins them;
- **AI-writing tells and elevated puffery**: never write `"tightest figures the records honestly support"`, `"as tight
  as the record can honestly support"`, `"safeguarding ceiling"`, `"least-disruptive"`, `"commit to the tightest"`, or
  stacked coinages (`"conformed"`, `"efficiency screen"`, `"burden schedule"`, `"modernization slate"`); use plain,
  direct desk English;
- **a warning** (be careful, note that, make sure to account for, at face value, misleading);
- **who is asking**: no name, title, role, sign-off, meeting or reader;
- **an attached file**: no file name, no "in the ZIP" or "see the attached ZIP", no sentence explaining what a file is
  or how a field is coded, and no explanation of why the data need estimating (a metering gap, "nobody counts");
- **a rounding instruction**: each graded figure's precision and band live in the answer blocks (`submission-writeup`);
- **a count the data hold** ("which four of the eight", "our twelve zones") or stacked cuts of one quantity;
- **a claim made only to be rejected**. An incumbent figure that is the right computation of a shallower quantity may
  stay as the stakeholder's position when an ask prices it on the same footing as the golden;
- **ampersands, HTML entities, or special characters**: never use `&`, `&amp;`, angle brackets, math/currency symbols,
  or non-ASCII characters (curly quotes, em/en dashes, pound/euro signs) in `prompt.txt`; always write `"and"` and ISO
  currency codes (`USD`, `CAD`, `NZD`, `GBP`) in plain ASCII prose so platform rendering never escapes entities.

**Read it against the answer and governing document.** Follow `prompt.txt` together with the governing document literally
to every figure (window, population, unit, threshold, fallback, deliverables); if any literal reading lands anywhere but
the golden, tighten the pin in the governing document (or add a single plain phrase to `prompt.txt` only where no file
can pin it). Every hard step stays reachable from the prompt, data, and governing document, and the population named
matches what the golden prices.

**Vary the shell with the world**: the question's form from the decision (how many, which, whether, how much, when),
the second sentence led by the deliverable, the rule, the date or the use. The platform's templating checker counts
nine signals (files listed up front; "First... Then... Finally"; three or more stacked questions; a closing list of
documents or back-to-back deliverable sentences; a dictated method, column inventory, or prescribed stream checklist;
lists or sequenced requests inside the prompt; excessively wordy/over-contextualized restatement; naming out files or
file inventories; UK spelling); `voice-check.py` fails at two templating signals or any methodology chain, column
inventory, working instruction, coinage cluster, or canned AI-hedging phrase. Its AI-writing scan also flags run-on
sentences, stacked asks, elevated puffery, pre-emptive scope-guards, and unnaturally polished structure; `voice-check.py`
gates all of these directly so drafts pass cleanly on the first run.

## 4. The rewrite and the gate

Hand the author the draft with what a rewrite may not drop (the question, the threshold and hold option, every result
with its unit, each independent step's result marked as such, every deliverable by type, the as-of date) and what it
may never add (a rounding instruction, a method, a warning, a file name, a role, a count the data hold, an ampersand or
special character). The rewrite replaces `prompt.txt`, `pipeline.json` gets `"prompt_rewritten": true`, and the gate
runs in rewrite mode; then `leak.py` again and the answer blocks re-read against the new wording.

```
python3 .agents/skills/guide-to-prompt/references/voice-check.py taskNN             # the draft: exit 1 on any FAIL
python3 .agents/skills/guide-to-prompt/references/voice-check.py taskNN --rewrite   # the author's rewrite
python3 .agents/skills/guide-to-prompt/references/voice-check.py --file <draft> --task taskNN
```

**Draft mode fails** on any rule. **Rewrite mode** keeps the leak and encoding rules as FAILs (markdown, an em dash,
ampersands, HTML entities or special/non-ASCII characters, a method or methodology chain named, a warning, a count the
data hold, an attached file named, a stated role, the deliverables, the templating signals) and turns the voice rules
into WARNs (one paragraph, question first, length, persona, sequencing, LLM tells, roll call, a rounding instruction, a
data-gap explanation, ZIP filler, the shell quota). Both warn on a method hint word, a parallel triplet and a written
document. `precut.py` and `leak.py` run the same gate.
