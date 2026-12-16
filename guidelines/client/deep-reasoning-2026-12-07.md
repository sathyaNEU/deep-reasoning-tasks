# Deep reasoning (the client's page as of 12/07), read 2026-12-07

Kept verbatim as the author pasted it on 2026-12-07 (the site's navigation chrome left out: the page sits under
Guidelines, after "Begin here: Starter kits", "Overview" and "Examples", with "Depth scale" and "Overused stumping
strategies" under it). It supersedes `deep-reasoning.md` (the page of 2026-11-09, kept for the record) and governs
where it is newer than a skill. What it changes: one main recommendation fed by three or more independent steps, at
least two of them hard; the pair test; the points split; levels 1 to 3 all go back (level 3 is no longer a judgment
call); the worked illustration regrouped into three independent chains and a Combine step; "Example prompts: natural
prompts for all 27 domains" (the six new Business Operations and Finance domains of the Batch 5 announcement). The
section's diagram ("How the points are shaped") is the one typed into `guidelines-2026-12-07.md` section 2; the
seven-design quiz's answers were not shown on the page.

---

Deep reasoning

One main recommendation fed by three or more independent steps, and how to tell a deep task from a surface one

Two model runs averaging below 50% is only half the bar. Reviewers also read the design. A strong task makes the solver do many pieces of real analytical work, each of which can go wrong for a careful analyst in a hurry, and each of which produces a result that can be checked. Every task ends in one main recommendation fed by three or more independent steps, and at least two of those steps must be hard enough to stump a strong model on their own. What is sent back however low it scores is a task with only one or two independent steps, or a task where one hidden or planted thing, once caught, flips the whole answer: a planted defect or decoy, a written procedure to follow (rule application) or a shallow hidden factor.

## The standard in one line

A deep task asks for one main recommendation fed by three or more independent steps, at least two of them hard enough to stump a strong model, each ending in a figure or call that can be checked, and more careful work keeps earning more. No single insight carries more than half the task, and it is never won or lost on one hidden or planted thing that, once caught, flips the whole answer.

## Difficulty throughout

Real analysis is hard almost everywhere. Framing the question, finding which of many files matter, joining sources that disagree, handling what is missing, testing one explanation against another, choosing and checking a model, and pulling the pieces into one account can each go wrong. A good task makes the solver do many of these, and each one ends in a result we can check.

## Spread across the nine analysis types

Any of the nine analysis types listed under Vary where the hardness sits can carry this kind of task. Aim for a good spread across all of them, not a cluster in one or two.

## One recommendation, three or more independent steps

This is the structure every task has to meet. The task ends in one main recommendation, and that recommendation is fed by three or more independent steps. A step is its own chain of analysis that ends in a figure or call that can be checked. At least two of the steps must be hard enough to stump a strong model on their own. The others can be demanding, fully specified steps: an exact reconciliation across many rows, a second-stage estimate that needs the right method, or a sensitivity check that must hold.

- Independent means no step uses another step's result: getting one step wrong never makes another step wrong.
- An example: a store is weighing a price change. One step estimates the sales lift (the demand side). Another projects the margin under the new price (the cost side). A run that misses the lift can still get the margin right, so the two steps are independent.
- Cascades inside a step are fine: if a run goes wrong early in a step, it loses that step's points.
- Never across steps: nothing in one step is graded against another step's result, and there is no follow-through credit.
- These do not count as a step: a count, a dedup, a join, a format, a rule the documents spell out, or a figure restated from another step.
- A planted or hidden fact counts once: however many figures depend on it, it is part of one step.
- Label the steps in your Step-by-Step block: "Independent step 1", "Independent step 2", "Independent step 3" (and more if you have them), each with numbered sub-steps that end in the step's result, then an optional "Combine" section. There is no Recommendation section, and a format check fails the block with fewer than three labeled steps that each end in a result.

**The pair test.** For each pair of independent steps, describe a realistic solver who gets one right and the other wrong. If you can, they are independent. If getting the first right makes the second automatic, or the second uses the first one's figure, they are one step.

## How the points split

The independent steps share about 75% of the points. Each step, with everything that fails with it, is worth about 20% to 30%, and never more than 30%. The final recommendation is one item worth 15%, never stacked with its figures. About 10% goes to instruction following and small supporting asks. A typical split is 25 / 25 / 25 for three steps, 15 for the recommendation and 10 for the rest. No single item is worth 20% or more. A run that misses one step still scores about 60% to 75%, so it has to miss two steps to fall below 50%.

## No single insight carries more than half the task

If one sentence of hint would make the rest of the task routine, the task is one insight and goes back. A sentence that flips the decision while other independent steps still have to be done is fine. See the one-insight test below.

On the depth scale, levels 1 and 2 are one fact, level 3 is one real method step, and all three go back. Level 3 is not a judgment call: one genuine insight is still only one step. A task with only two independent steps is also below the bar. Levels 4 and 5 have three or more independent steps, at least two of them hard, and pass.

## How the points are shaped

Three or more independent steps feed one final recommendation, and basic instruction following sits on its own. The runs have to miss at least two steps (and the call they feed) to land under 50%.

## Fourteen places analysis gets hard

A strong task usually draws on several of these. A solver who skips any one of them should lose the results that depend on it, and only those.

- **Framing.** Turning a loose question into precise quantities, populations, units, time windows and success criteria, and noticing when the obvious metric does not answer the question.
- **Data discovery.** Working out which of many files, tables, metrics or logs matter, how they relate, what each field really records, and what is missing.
- **Assembly and reconciliation.** Imperfect join keys, duplicates, record linkage, schema drift across versions, unit and calendar changes, revised vintages, reconciling to published control totals, and deciding what to trust when sources disagree.
- **Missingness and measurement.** Censoring, truncation, immature cohorts, nonresponse, sampling designs and weights, measurement error, instrument changes, top-coding, rounding and suppression.
- **Exploration and triage at breadth.** Hundreds or thousands of series, segments or metrics: separating signal from noise, handling many comparisons at once, deciding what to look at first, and noticing the one pattern that matters among many that do not.
- **Investigation loops.** Forming a hypothesis, testing it, ruling out alternatives, following the next lead and revising when the evidence contradicts the first story. Separating cause from symptom and triangulating across sources. This is the heart of debugging and root cause work.
- **Modeling.** Specification, assumptions and diagnostics; heterogeneity and interactions; nonlinearity; dependence such as clustering, autocorrelation and spillover; regularization and pooling; comparing and choosing between models.
- **Validation.** Out-of-sample tests, backtests, holdouts, cross-checks against independent data, and sanity checks against physical, accounting or business constraints.
- **Causal reasoning.** Identification, confounding, selection, interference and whether an effect carries over to a new population. One tool among many, not the default shape of a task.
- **Forecasting.** Seasonality, regime changes, leading indicators, honest uncertainty bands, scenarios, and evaluating the forecast itself.
- **Decomposition and attribution.** Contribution analysis, mix versus rate, bridges that reconcile to the total, allocating interactions, and how sensitive the attribution is to the method.
- **Uncertainty.** Quantifying it at each step, carrying it through to the answer, testing how robust the answer is, and saying how sure.
- **Synthesis.** Combining many intermediate results into one coherent conclusion, ranking findings by importance, reconciling results that seem to conflict, and stating confidence and limits.
- **Self-verification.** Checking that one's own numbers add up, reproducing a figure two ways, and catching one's own errors before anyone else does.

## A worked illustration

This is one example among many shapes, an investigation-heavy diagnostic task, and not a template to copy. A research team ran 40 fine-tuning runs over six weeks. Evaluation scores fell in the later runs, three changes landed in that window (a new learning-rate schedule, a new data mix and a new version of the reward model), and one run is still training. The team asks what went wrong and when, which changes are responsible and by how much, and where the live run will finish. The inputs are per-step logs from every run, about 30 metrics each, plus the run configs, the change log and the cluster's incident notes. The task asks for six results grouped into three independent chains that feed one recommendation. Chain 1, the diagnosis, is results 1 to 3 (when and where it went wrong). Chain 2, the attribution, is result 4 (which changes are responsible and by how much). Chain 3, the forecast, is result 5 (where the live run will finish). Result 6 is the Combine step, and the recommendation is the account the team acts on. Chains 2 and 3 also compare runs at matched points in training, so each one lines up the runs it uses as part of its own work.

1. **Chain 1. Put every run on one axis.** The logger changed partway through the six weeks: early runs log every tenth optimizer step, later ones every step, and two runs were resumed from checkpoints, so their step counters restart. The solver lines every run up on tokens seen and sets aside what cannot be aligned. Checkable result: the set of usable runs, and the point in training where each evaluation was taken.
   Tip: A hurried analyst compares raw step numbers and reads runs at the wrong point in training.
2. **Chain 1. Separate real degradation from seed noise.** Several configs were run with more than one seed, which shows how much final scores vary by chance alone. The solver uses that spread to decide which runs genuinely degraded. Checkable result: the list of degraded runs.
   Tip: Flagging every run below the earlier average marks noisy runs as failures and misses a real one.
3. **Chain 1. Date the onset and separate cause from symptom.** In the degraded runs the gradient norm starts spiking well before KL divergence climbs, and the KL climb comes before the evaluation drop. The solver dates each onset from the earliest reliable signal and works out which signals are causes and which are consequences. Checkable result: the onset point for each degraded run and the leading indicator.
   Tip: Dating the problem from the evaluation drop puts it thousands of steps late and points at the wrong change.
4. **Chain 2. Attribute the drop across the three changes.** The changes did not land together. Some runs have only the new schedule, some only the new data mix, some both, and the reward model changed for a subset. Using the runs with partial overlap, the solver estimates how much of the drop each change explains, how much comes from two changes together, and how much the split moves under another reasonable method. Checkable result: each change's share of the drop, with the interaction shown, adding up to the total.
   Tip: Comparing averages before and after each change date gives every change credit for the others.
5. **Chain 3. Forecast the live run.** The solver fits learning curves on finished runs with comparable configs, tests the method by cutting those runs off at the live run's current point and forecasting their ends, and then projects the live run with a band. Checkable result: the projected final score with its band, and the backtest error behind it.
   Tip: Extending the recent trend in a straight line gives a confident number with no honest band.
6. **Combine and recommend. Pull it together and check it.** The answer is a timeline, the ranked causes with their contributions, the forecast and how sure the team should be of each. The solver checks that the contributions add back to the observed drop and that the timeline agrees with the change log. Checkable result: one coherent account whose numbers reconcile.
   Tip: Reporting each piece on its own leaves contradictions a careful reader catches at once.

Each of the six results is checked on its own, so the score climbs with the care that went into the work. Cascades happen only inside a chain: a run that reads runs at the wrong point in training loses the later diagnosis results that build on that reading, but the attribution and the forecast are never graded against the diagnosis chain's figures.

### How three passes at this task score

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| Runs on one axis | Missed | Right | Right |
| Degraded runs against seed noise | Missed | Partly | Right |
| Onset and leading indicator | Missed | Right | Right |
| Share of the drop per change | Missed: all blamed on the data mix | Partly: shares double count | Right |
| Forecast with a band | Partly: a number, no band | Partly: a band, no backtest | Right |
| Reconciled account | Missed | Missed | Right |
| Roughly | 1 of 6 | 3 to 4 of 6 | 6 of 6 |

No single insight moves a run from the first column to the third. Each step to the right takes more time and more checking of one's own work, and each earns more.

## More effort, more progress

Researchers who study AI systems call this test-time scaling: when a model is allowed to think longer about a problem, it should make measurably more progress. A task can only show that if the extra effort has somewhere to go. In a task where one hidden or planted thing flips the answer, extra thinking barely helps, because the solver either sees the one thing or does not. In a task with difficulty throughout, a quick pass earns some credit, a thorough investigation earns more, and only sustained, self-checking work earns all of it.

## The effort test

Picture three solvers: one with ten minutes, one with an afternoon, and one with two days who checks every number twice. If each would score clearly higher than the last, the difficulty runs throughout. If all three would score about the same, check that the task really has three or more independent steps. If they would either fail or ace it depending on one hidden or planted thing, it is a one-thing flip and is sent back.

## Vary where the hardness sits

Difficulty throughout is not a template. If every task became the same investigation (what happened, when, why, how much, how sure), we would have swapped one pattern for another. Most deep tasks touch several of the fourteen areas; what should change from task to task is where the weight sits. The six tasks below are all deep, and their difficulty lives in very different places.

- **Assembly-heavy: building one dataset you can trust.** A state wants this year's licensed childcare places by county from eleven licensing extracts that changed format three times, overlap at the edges and identify providers in different ways. Most of the work is linking records under uncertainty, reconciling to the published statewide total and deciding which source wins when they disagree. The analysis on top is light. Answer: a reconciled county table, the matching rule with its estimated error rate, and the gap to the published total that remains unexplained.
- **Measurement-heavy: survey microdata with a design.** A housing agency asks how the share of renters paying more than half their income on rent changed by region over a decade, using public survey microdata with strata, clusters and replicate weights. A question about rent changed wording partway through and high incomes are top-coded. The weight sits in design-based variance, bridging the wording change and handling the top codes. Answer: a regional series with intervals and the size of the bridge adjustment.
- **Triage-heavy: thousands of series.** Daily health statistics for every drive in a large storage fleet, dozens of counters per drive over two years. Maintenance can replace 200 drives this quarter. The weight is in separating real deterioration from noise across hundreds of thousands of series, with drive models of very different ages and many comparisons at once. Answer: a flagged set under the cap, the rule behind it, and how many flags it will raise by chance.
- **Validation-heavy: proving a forecast holds.** A hospital network wants weekly respiratory admissions for the coming season to staff its wards. Fitting a model takes an hour. The work is proving it holds: rolling-origin backtests across past seasons, one season where the pattern broke, and bands that actually cover at the rate they claim. Answer: a forecast path with bands, a backtest scorecard against simpler methods, and the coverage the bands achieved.
- **Attribution-heavy: a bridge between two years.** A retailer's gross margin fell three points year over year across 40 categories and 300 stores. The weight is in the bridge: separating mix from rate, price from cost, allocating the interactions, and showing how much the split moves under another reasonable allocation. Answer: a bridge that reconciles to the total, the leading contributors, and the range each one spans across methods.
- **Metric design: building the measure itself.** An evaluation team wants one regression signal to gate releases, built from scores on 150 benchmark subtasks across past checkpoints. Subtasks differ wildly in size and noise, and correlated subtasks double count. The prompt pins the false-alarm budget on past releases that were fine. Answer: the signal's definition, its false-alarm and detection rates on history, and which past releases it would have stopped.

The worked illustration above is investigation-heavy. Synthesis-heavy tasks, allocation under constraints and estimates of a quantity that is hard to measure are just as welcome. Vary the other dimensions too: the analysis type, the answer shape, the kind of data, the scale and the form of the request.

## The nine analysis types

Every one of these can carry a deep task, and we want a good spread across all nine. Causal-effect tasks are already common, so give the others a turn too.

- **Descriptive & Distribution Analysis.** Where a total really sits, once immature periods or design weights are handled.
- **Comparative Analysis & Explanation.** Why two groups or two periods differ, with the gap decomposed.
- **Anomaly Detection & Diagnostics.** Which units are genuinely unusual once real variance beyond noise is modelled, with a stated rule and false-alarm rate.
- **Root-Cause Analysis.** The chain from a symptom back to its cause, with rival explanations ruled out by the data.
- **Experiment & Causal Analysis.** What a change did, against a comparison the design supports.
- **Forecasting & Predictive Modeling.** A path with a band, chosen because it wins out of sample.
- **Opportunity Sizing & Decision Support.** How large an opportunity is and where a dial should be set.
- **Data Extraction & Conformation (ETL / Pipeline Build).** Messy sources linked and conformed to one schema, with a computed, checkable result.
- **Data Quality, Monitoring & Alerting.** A monitoring rule tuned on history, with the alert load it will produce.

## Answer shapes: a structured set of results

The answer is a set of results, not one call. A recommendation can sit on top of it.

- Ranked causes with their contributions
- A timeline of what went wrong and when
- A forecast path with bands, plus its drivers
- A bridge that reconciles two totals
- A flagged set with the evidence and the false-alarm rate
- A reconciled table plus findings
- An allocation plus its sensitivity
- A ranked list under a cap
- A schedule under capacity
- A monitoring rule with its expected alert count
- Scenarios with the point where the call flips
- A distribution and where it is cut
- A composite score
- A defined metric with its properties

Worked prompts for these shapes, across domains, are on Key Requirements and Example prompts.

## Kinds of data

Event logs and traces; training and experiment logs; telemetry and sensor streams; panels and longitudinal records; survey microdata with designs; administrative registers; text or semi-structured records; networks and relationships; geospatial units; hierarchical and multi-level data; transaction ledgers.

## Scale, readers and the request itself

A few rich files or thousands of series; one system or many units. A memo, a workbook, a script, a table, a slide or a monitoring spec, each for a reader who will use it. Prompts should read like the different real requests they are, not like one question skeleton with the nouns swapped.

A lesson can come back in a new task. A structure cannot.

## A reused structure is templating

If two of your tasks follow the same chain of steps in the same order, ask the same question template or land on the same answer shape, the second is a template, even when the topic and the data differ. That includes the worked illustration on this page: copying its six steps onto a new topic is a reskin.

## Tools you will use inside an investigation

The methods below have decided strong tasks. Each usually solves one part of an investigation, and a strong task often uses several. Look for them in genuine public data rather than writing them into a file.

### Tools, and where a hurried analyst stops

| Tool | Where a hurried analyst stops | What the thorough analyst does |
|---|---|---|
| A comparison that is actually clean | Compares treated units with all others, or with their own history | Shows the obvious comparison was touched by the change or already on a different trend, and builds one that was not |
| Heterogeneity that pooling hides | Reports one pooled effect | Estimates effects by subgroup and weights them to the population the decision serves |
| Competing risks | Treats payoffs, deaths or other exits as censored, which overstates the loss | Models the exits as competing events |
| Left truncation and immature cohorts | Reads outcomes off cohorts that have not finished, or history that starts partway through | Estimates the missing part from cohorts that have finished, and compares at matched age |
| Variance beyond sampling noise | Uses a binomial or Poisson test on every unit | Estimates the extra variance and calibrates the test to it |
| Uncertainty that matches the design | Treats every row as independent | Clusters by the real sampling unit and carries the design effect into the answer |
| Persistence | Runs standard tests on an autocorrelated series or overlapping windows | Corrects for the autocorrelation and the overlap, and counts the independent episodes |
| Measurement error | Regresses on a noisy predictor at face value | Corrects for reliability, or finds an instrument break by comparing neighbouring sites |
| Simulation checked out of sample | Uses a closed-form formula that assumes independence | Simulates the system and chooses the model by back-testing on held-out units |
| Risk adjustment with partial pooling | Ranks units of very different size and case mix on raw rates | Adjusts for case mix and shrinks small units toward the mean |
| Error that grows with level | Carries a constant error to a new level | Models the error as scaling with level and propagates it |
| Spillover read from structure | Assumes untreated neighbours are clean controls | Detects spillover from geography or networks across the whole dataset and models it |
| Forecasts and regime breaks | Fits the history and projects it | Dates the break in the real series, then picks the forecast that wins out of sample |
| Record linkage and conformance | Joins on an exact key | Links records under uncertainty, conforms messy sources to one schema, and checks the result against a known total |
| Decomposition and attribution | Reports the change in the total | Bridges the two totals, or drills down to the leaf that explains the change |

## Why difficulty throughout makes a stronger task

When the work runs through the whole analysis, every step a solver takes with care shows up in the result, and a run that slips at one step still earns what it did right elsewhere. That is what lets the task separate a quick pass from a thorough one. A task can be legitimate at every step and still lean on one piece of work, such as one method choice. That is one hard step, level 3 on the depth scale, and it goes back. Asking for independent steps alongside it is what makes it pass. Make each step checkable on its own: a solver who got one step wrong can still earn every other step, because no step uses another step's figure.

**Stronger.** A utility asks for next summer's peak with a band, how much of last summer's forecast miss came from weather, from rooftop solar and from new large loads, and which feeders will reach their limits. The inputs are hourly load for 400 feeders, readings from several weather stations, connection records and last year's forecast. The solver has to line up feeder load across metering changes, estimate the solar output that hides load behind the meter, model how demand bends upward on the hottest days, split last summer's miss across its causes, and test the forecast on past summers. Each step ends in a result that is checked.

**One hard result: sent back.** A utility asks for next summer's peak demand to size a capacity contract. The hourly load and weather files are clean, and the main hard step is seeing that demand rises much faster with temperature on the hottest days, so a straight-line weather model understates the peak. The method is legitimate and nothing is planted, but the whole task sits in one choice. Told "demand curves upward on the hottest days", a solver finds the rest routine, so it goes back.

The curved temperature response appears in both. In the sent-back version it is the whole task. In the stronger one it is one of several independent steps, and a run that misses it still earns the rest.

## Banned: The shallow hidden factor

The shallow hidden factor belongs to the same family as the planted defect and rule application, one hidden or planted thing that, once caught, flips the whole answer. It is a confounder, a subgroup, a contaminating event, a timing break or a measurement change that the author put into the data and no document mentions. The runs miss it and score low, but the task teaches the same lesson every time: do not trust the aggregate, find the driver that was planted.

### Send it back when all three hold

- **It was constructed.** You authored or altered the data to create it. A pattern present in genuine public data, used as is, is not constructed.
- **It fails the one-insight test.** Told the factor in one sentence, a solver finishes with one routine step: one stratification, one extra term, one filter or one reweight.
- **It is easy to see once looked for.** It sits only in the units that decide the answer, or a single cross-tab or plot shows it.

A hidden factor is fine when finding or correcting it is itself analysis (the data are real, detecting it takes modelling or diagnostics, rival explanations have to be separated, or the correction is a genuine modelling judgment). It is strongest as one of several pieces of work the task asks for.

Here is the same request built both ways.

**Good. Deep.** An auto lender asks whether loans booked after a cutoff change are worse, how much of the gap between new and old vintages comes from the cutoff, from borrower mix and from the economy, and how sure that split is. The data are a public loan-level performance file, used as is. The newer vintages look better, but they are younger and have not reached their loss peak, payoffs remove loans before they can default, and unemployment moved during the window. The solver has to project immature vintages from mature ones, treat payoffs as competing exits, separate age, vintage and macro effects, and carry the uncertainty into the split. Told any one of these facts, a solver still has the other results to produce.

**Bad. Shallow.** An auto lender asks whether loans booked after a cutoff change are worse. The author edits the loan file so that one dealer group, present only in the post-change vintages, defaults at three times the usual rate. Pooled, the new vintages look worse; drop that dealer group and they do not. Tell a solver "one dealer group is driving it" and the rest is one filter.

Both tasks turn on something the runs did not see at first. In the shallow version the thing was built into the deciding units, and one sentence gives it away. In the deep version the features are how real loan data behave, and handling them is several pieces of work.

Keep a short record for every hidden factor in your task before you submit.

### Check your own hidden factors

For every hidden factor in your task, write down what it is, whether the data are real or constructed, whether it appears only in the units that decide the answer, how it is found (one look, a targeted query, or modelling) and how deep the fix is (routine or modelling). Constructed, found with one look and fixed with a routine step means the task will come back.

## The one-insight test

Run it before you submit. If you told the solver one sentence ("that file is a sample", "exclude the test rows", "use fiscal quarters", "five of the stores also had a price cut", "treat payoffs as competing exits"), would the rest be routine? Then the task is one insight and goes back. When the sentence names something hidden or planted, it is a surface stump. When it names a legitimate method choice, nothing was planted, but the task still has only one hard step (level 3). A sentence that flips the decision while other independent steps still have to be done passes. The design decides this, not where the runs happened to stumble first. Try the test on seven designs.

Context: A hidden factor fails only when all three conditions hold: constructed, fails the one-insight test, and easy to see once looked for. A legitimate method choice is fine as one of three or more independent steps. When it is the only hard step, the task goes back.

Decide whether each design would be sent back, because one hidden or planted thing flips the answer or because it has only one hard step, or whether it can stay. (Keep / Send back.)

1. A store sales file where the author added a 12% sales dip to the four stores in the comparison group during the launch month. Excluding those four stores makes the program look effective.
2. A public hospital discharge file used as is. The task asks for a ranking of hospitals, how much of the system's change in readmissions comes from case mix rather than care, and which hospitals are credibly worse than expected. Small hospitals swing widely from year to year, so the solver has to risk-adjust, shrink small hospitals toward the mean, decompose the system change and carry intervals into the ranking.
3. A subscription file where the author recoded one region's churn flag to count paused accounts as churned, starting in the month the decision is about. A plot of churn by region shows the jump at once.
4. Public river gauge records used as is. One gauge was replaced mid-series and reads systematically high afterwards. Finding it takes comparing the gauge against its upstream and downstream neighbours, and the task goes on to ask for a flood-frequency estimate at every gauge, a trend test that allows for persistence, and the return level for one design flood with its band.
5. An experiment file where the author made the treatment work only for users on one app version, which exists only in the treatment arm's last two weeks. Splitting by app version reveals it.
6. A public loan-level performance file used as is. The task asks whether newer vintages will lose more over their life. Every step is routine except treating payoffs as competing exits; runs that see it score near full marks and runs that do not score near zero.
7. Public survey microdata with replicate weights. The task asks how a hardship rate changed by region over ten years. The solver has to bridge a question wording change, compute intervals that match the design, handle top-coded incomes, and split each region's change into population mix and changing rates. The runs lose points at three different steps.

## Reading the run

Read the run's work, not just its score. Where the run lost its points tells you what kind of task you built, and in a deep task the run loses points across different results.

### How the run loses points, and which losses count

**Banned and failed stump types.** The task cannot be won or lost on any of these, alone or several side by side.

1. a planted defect or decoy
2. rule application: a procedure the documents spell out
3. the shallow hidden factor: one confounder, subgroup, event or measurement change built into the data that one sentence gives away and one routine step fixes
4. data semantics: reading one field, clause, definition or window a particular way
5. replay: re-deriving a published figure, or a stated number that is simply wrong

Items 1, 2 and 3 are one family: one hidden or planted thing that, once caught, flips the whole answer. If telling the solver one fact makes the rest routine, the task is in this family.

Messy data is still required. Real files have duplicates, inconsistent codes and gaps, and solvers should have to clean them. Cleaning can be one of several checkable results, but it must never be what decides the task on its own. See Two-layer task design and Data messiness.

**Not deterministic.** Two defensible readings or methods give different answers. Can you point to the prompt text or the data that rules out every rival? List the rivals for the deciding step in the Alternative Answers / Paths box, each with the figure and decision it gives and the quoted line or data check that rules it out. If you cannot rule one out, pin the definition in the prompt or an input document, or accept both answers. No defensible alternative may land on the other side of the decision threshold.

## Same setting, surface versus deep

Each pair keeps the setting and changes where the difficulty sits. The surface version is what gets sent back. The deep version asks for several independent results, each of which can be checked. The linked examples are approved tasks. Where a version leans on a single step, the note says what it would need to pass.

(The pairs were collapsed on the page as pasted: A retail loyalty launch; A drop in plant yield; Choosing schools for a reading partnership; Choosing a proposal for a representation study; Crediting a place-based tax incentive; Winning back bus riders; Choosing a workload forecast for a retailer; Deciding whether to open a funnel incident.)

## How to build a deep task

Work through each item.

1. **Start from real data where the difficulty already exists.** Public datasets, real logs, real telemetry, real registries. If you have to assemble or simulate data, such as a realistic dump of training logs, it must behave like the real thing throughout, with many genuine patterns and noise, not one effect added for the solver to find.
2. **Decide where the weight of the task sits.** Assembly, measurement, triage, investigation, modeling, validation, attribution, synthesis, allocation, a hard-to-measure quantity, or a metric or rule to design. Pick one you have not leaned on in your recent tasks.
3. **List the checkable results the analysis produces.** One main recommendation fed by three or more independent steps, at least two of them hard enough to stump a strong model, across different areas of the fourteen. Run the pair test on each pair of steps. Each one should be pinned by the data or by a stated convention, with a band where reasonable methods differ.
4. **Make sure no hidden or planted thing flips the whole answer.** If catching one planted defect, one written procedure or one constructed factor would carry a run from failing to passing, rebuild that part of the task on real analysis. No single insight should carry more than half the task.
5. **Give the inputs real breadth where it is natural.** Many runs, machines, units, series or files, so that deciding what to look at is real work.
6. **Run the one-insight test on every hidden factor.** If a factor was constructed, sits only in the deciding units or shows in one cross-tab, and one sentence about it leaves a routine step, rebuild that part of the task on real data.
7. **Pin the question, the outputs and the baseline.** Never the method or the traps. Run the rival methods yourself, list them in the Alternative Answers / Paths box, and where reasonable methods differ, use a band.
8. **Ask for a structured set of results.** Ranked causes with contributions, a timeline, a forecast path with bands and drivers, a bridge that reconciles, a flagged set with evidence. A recommendation can sit on top.
9. **Keep the prompt quiet about the method.** Never name the comparison, the confounder or the adjustment, and never warn the solver to watch out for something.
10. **Check it against your own recent tasks.** The same chain of steps in the same order, the same question template or the same answer shape makes it a template, even on new data.
11. **Read where the run lost its points.** Losses spread across several results, from method shortcuts, unfinished chains, dismissed evidence or self-confirming checks, mean the task works. Losses from a missed planted detail, a misread clause or a misapplied rule mean it does not, even under 50%.

## Where to go next

- Examples: full tasks that stumped frontier models for reasoning reasons, with the prompt, the answer and where the runs went wrong.
- Stumping strategies: deep strategies and banned look-alikes for every domain.
- Example prompts: natural prompts for all 27 domains, each with the reasoning chain behind it.
- Prompt writing: how to ask for the work without giving the method away.
