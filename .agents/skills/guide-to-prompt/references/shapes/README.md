# Prompt shapes

A prompt shape is named for where the rubric's criteria come from: the structure of the answer, never a stack of asks.
Pick the shape the data and the decision already have, and size it on paper in the design note. Each shape's file here
(`01-` to `18-`) carries its sizing, its hard seam and worked asks from the client's paid tasks, read as idea seeds and
never copied (no scenario, entity, metric, file name or wording). A structure outside the eighteen is legal (card
`shape: other`) with its arithmetic written out. `fingerprint/vocab.json` keys the shapes `01` to `18`, and `guard.py`
(`SHAPE_OBJECTIVE`, `SHAPE_DECISIONS`) mirrors the objective column below.

**The shape is not the stump.** It decides where the criteria come from; `stumping` decides why the task is hard. Each
row's hard seam is where the two meet: worked without it, the shape is wide and easy and the whole field answers it.
A filed rule may set a test, but the hard step is analysis the rule leaves open, never applying the rule. Reusing a
shape is legitimate; reusing a driver is a clone.

**Size.** The criteria come from the repeated unit (10 to 20 candidates, periods, buckets, stages or cells), a second
figure on the same unit (a rank, verdict, range or cost), the call with its runner-up, gap or flip, and the chart's
named parts. A thin structure is made denser (more units, a second figure per unit), never padded with asks, and every
graded figure belongs to one independent step (`supplemental-stumping`).

**Drift.** Nine shapes default to Descriptive & Distribution, so check `guard.py recent` before drawing. Forecasting
is carried natively by 02 and 13, and by 04 and 06 over an open window or a pinned run rate. No shape defaults to
Opportunity Sizing or Data Quality Monitoring; those tags come from the objective's own test.

| # | Shape | Criteria from | Objective | Hard seam |
|---|---|---|---|---|
| 01 | Ranked list under a cap | each candidate's score, in or out, the first below the line | DD (F if the score is predicted) | the score is built, not read; screen and cap in different files; the cap runs out mid-list |
| 02 | Forecast across many periods | each period's forecast | F | the commit rule is built from prices in the pack; peak versus mean moves every downstream figure |
| 03 | Bridge between two totals | each reconciling item, both sides | ETL (DD for a growth walk) | both bridges built before a source is named; the items discoverable in the pack, never listed |
| 04 | Setting one dial | the outcome at every allowed setting | DD (F over an open window) | the bar is a worst case, not an average; a second axis (cost to hold) stops "set it to maximum" |
| 05 | Allocation to a fixed total | each bucket's amount and what it buys | DD | a floor and a cap make it non-linear, so the residual is redistributed and the rate re-struck |
| 06 | Sequenced schedule under capacity | each item's finish period, running total | DD (F on a pinned run rate) | greedy by value fails: blackouts, a dependency that inverts a pair, a binding horizon |
| 07 | Grid of cells | every cell | EC (DD for observed rates) | a two-gate rule (effect floor, cost cap) makes one cell binding; a plain maximum is solved by everyone |
| 08 | Rule replayed on history | each period's four outcome cells | DD (AD for breaches) | distinct populations per cell; a breach suspends the rule; the netting; never decides a task alone |
| 09 | Funnel or chain of stages | each stage's volume, rate, unit cost | DD (RC for a fall) | downstream pass-through discounts early recoveries; hours per item differ by stage |
| 10 | Scorecard against thresholds | each metric-threshold check per segment | DD | different denominators and windows per metric, a compound pass test; never decides a task alone |
| 11 | Before and after with a control | each unit's effects and pre-period check | EC | the owner's weighting, the pre-period check as a gate, a three-way call on tolerances |
| 12 | Drill-down to one leaf | the movement's piece at each level | RC | mix versus rate; skipping the mix term at level one sends every level below wrong |
| 13 | Scenarios and the flip point | each scenario cell, earliest failure, flip | F | the flip point solved by inversion, not read; the two axes move different mechanisms |
| 14 | Cuts of a distribution | each percentile cut in each segment | DD | weighted percentiles, boundaries solved backwards from coverage |
| 15 | Fields conformed to one schema | each target field's source and transform | ETL | every candidate rule built in full, a two-part test that punishes over-merging; never decides a task alone |
| 16 | Indicators into one score | each indicator as it enters | DD | screen before scaling; inverted indicators; a top two close enough that one mis-scaled indicator flips them |
| 17 | Periods around a change point | each period around the change | AD | the baseline is constructed, not observed; a run-length trigger, so one dip breaks the run |
| 18 | Hypotheses versus evidence | each cause-by-evidence cell | RC | every verdict rests on a computed figure; each rival dies on a different line |

Objectives: F forecasting, RC root cause, AD anomaly detection, EC experiment and causal, DD descriptive and
distribution, ETL extraction and conformation.
